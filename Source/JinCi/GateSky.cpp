#include "Daylight.h"
#if WITH_EDITOR && PLATFORM_MAC
#include "Components/SkyLightComponent.h"
#include "Engine/TextureCube.h"
#include "HAL/IConsoleManager.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RenderingThread.h"
#include "RHICommandList.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
#include "TextureResource.h"

namespace GateSky
{
    // Independent of FSHVector's SIMD alignment. Specular levels follow in
    // descending size, six RGBA16F faces per mip in ECubeFace order.
    constexpr uint32 Signature=0x4A430501;
    // Paired with the authored detail map and the morning approach look.
    // Any map edit invalidates the cache until a fresh capture is reviewed.
    constexpr uint32 DetailCRC=0x8124a255, SkyCRC=0x15b65fea;
    constexpr uint32 CourtCRC=0x75a4dbe6;
    constexpr int32 Header=8+28*4;
    int32 Payload(int32 N)
    {
        int32 Bytes=0;
        for (;N;N>>=1) Bytes+=6*N*N*sizeof(FFloat16Color);
        return Bytes;
    }
    void Light(FArchive& Ar, FSHVectorRGB3& SH, float& Brightness)
    {
        Ar<<Brightness;
        for (auto* Band:{&SH.R,&SH.G,&SH.B})
            for (int32 I=0;I<9;++I) Ar<<Band->V[I];
    }
}

// Offline only. Read UE's finished convolution, never the raw scene or a
// tone-mapped screenshot. Nothing in the normal game performs GPU readback.
void FJinCiDaylight::BakeGateSky()
{
    if (!Sky.IsValid() || Sky->UsesPreFilteredSky() || USkyLightComponent::HasSkyCapturesToUpdate()) return;
    const auto State=Sky->GetComponentInstanceData();
    const auto* Capture=static_cast<const FPrecomputedSkyLightInstanceData*>(State.Get());
    const FTexture* Resource=Sky->GetProcessedSkyTexture();
    if (!Capture || !Resource || !Resource->TextureRHI.IsValid()) return;
    FTextureRHIRef Texture=Resource->TextureRHI;
    const auto& Desc=Texture->GetDesc();
    int32 N=Sky->CubemapResolution;
    UE_LOG(LogTemp,Display,TEXT("JC_GATE_SKY capture=%d mips=%d format=%d brightness=%.6f"),N,
        int32(Desc.NumMips),int32(Desc.Format),Capture->AverageBrightness);
    if (N<16 || N>512 || Desc.Extent.X!=N || Desc.Extent.Y!=N || Desc.Format!=PF_FloatRGBA ||
        Desc.NumMips!=FMath::CeilLogTwo(N)+1 || Capture->AverageBrightness<=0.f) return;
    TArray<uint8> Bytes;
    FMemoryWriter Out(Bytes);
    uint32 Magic=GateSky::Signature;
    float Average=Capture->AverageBrightness;
    FSHVectorRGB3 SH=Capture->IrradianceEnvironmentMap;
    Out<<Magic<<N;
    GateSky::Light(Out,SH,Average);
    ENQUEUE_RENDER_COMMAND(JinCiReadGateSky)([Texture,N,&Bytes](FRHICommandListImmediate& RHICmdList)
    {
        int32 Size=N;
        for (int32 Level=0;Size;++Level,Size>>=1)
            for (int32 Face=0;Face<6;++Face)
            {
                TArray<FFloat16Color> Pixels;
                RHICmdList.ReadSurfaceFloatData(Texture,FIntRect(0,0,Size,Size),Pixels,ECubeFace(Face),0,Level);
                if (Pixels.Num()!=Size*Size) return;
                Bytes.Append(reinterpret_cast<const uint8*>(Pixels.GetData()),Pixels.Num()*sizeof(FFloat16Color));
            }
    });
    FlushRenderingCommands();
    if (Bytes.Num()!=GateSky::Header+GateSky::Payload(N)) return;
    const uint32 Sum=FCrc::MemCrc32(Bytes.GetData(),Bytes.Num());
    const FString Path=FPaths::ProjectSavedDir()/TEXT("GateSky/Capture.jcsky");
    if (FFileHelper::SaveArrayToFile(Bytes,*Path))
        UE_LOG(LogTemp,Display,TEXT("JC_GATE_SKY saved=%d crc=%08x"),Bytes.Num(),Sum);
}

void FJinCiDaylight::TryGateSky(bool Court)
{
    if (!Sky.IsValid() || Sky->IsRealTimeCaptureEnabled() || Sky->SourceType!=SLS_CapturedScene) return;
    TArray<uint8> Bytes;
    const FString Path=FPaths::ProjectDir()/(Court ? TEXT("Art/Lighting/CourtSky.jcsky") :
                                                     TEXT("Art/Lighting/GateSky.jcsky"));
    const int32 Expected=Sky->CubemapResolution;
    IConsoleVariable* Switch=IConsoleManager::Get().FindConsoleVariable(TEXT("r.SkyLight.UsePreFiltered"));
    if (!Switch || !Switch->GetInt()) return;
    const FString Map=FPaths::ProjectContentDir()/TEXT("Maps/L_JinCi_Detail.umap");
    if (Expected!=128 || IFileManager::Get().FileSize(*Path)!=GateSky::Header+GateSky::Payload(Expected) ||
        !FFileHelper::LoadFileToArray(Bytes,*Map) || FCrc::MemCrc32(Bytes.GetData(),Bytes.Num())!=GateSky::DetailCRC ||
        !FFileHelper::LoadFileToArray(Bytes,*Path) || Bytes.Num()!=GateSky::Header+GateSky::Payload(Expected)) return;
    const uint32 Sum=FCrc::MemCrc32(Bytes.GetData(),Bytes.Num());
    if (Sum!=(Court ? GateSky::CourtCRC : GateSky::SkyCRC)) return;
    FMemoryReader In(Bytes);
    uint32 Magic=0;
    int32 N=0;
    float Average=0;
    FSHVectorRGB3 SH;
    In<<Magic<<N;
    if (Magic!=GateSky::Signature || N!=Expected) return;
    GateSky::Light(In,SH,Average);
    if (!FMath::IsFinite(Average) || Average<=0.f) return;
    UTextureCube* Cube=UTextureCube::CreateTransient(N,N,PF_FloatRGBA);
    if (!Cube) return;
    Cube->SRGB=false;
    Cube->NeverStream=true;
    auto& Mips=Cube->GetPlatformData()->Mips;
    int32 Size=N;
    for (int32 Level=0;Size;++Level,Size>>=1)
    {
        if (Level) Mips.Add(new FTexture2DMipMap(Size,Size,1));
        auto& Bulk=Mips[Level].BulkData;
        Bulk.Lock(LOCK_READ_WRITE);
        const int32 Count=6*Size*Size*sizeof(FFloat16Color);
        In.Serialize(Bulk.Realloc(Count),Count);
        Bulk.Unlock();
    }
    if (In.IsError() || !In.AtEnd()) return;
    Cube->UpdateResource();
    Sky->SetPreFilteredSky(Cube,SH,Average);
    UE_LOG(LogTemp,Display,TEXT("%s active=%d size=%d mips=%d crc=%08x"),
        Court ? TEXT("JC_COURT_SKY") : TEXT("JC_GATE_SKY"),
        int32(Sky->UsesPreFilteredSky()),N,Cube->GetNumMips(),Sum);
}
#endif
