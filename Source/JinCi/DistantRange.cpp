#include "DistantRange.h"
#include "Engine/Texture2D.h"
#include "Math/Float16Color.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
    constexpr int32 RidgeColumns=1280, RidgeRows=7, RidgeLayers=3;

    void Vertex(FProcMeshSection& S,const FVector& P,const FVector2D& UV,const FLinearColor& Colour)
    {
        auto& V=S.ProcVertexBuffer.AddDefaulted_GetRef();
        V.Position=P;
        V.Color=Colour.ToFColor(false);
        V.UV0=UV;
        V.Normal=FVector::UpVector;
        V.Tangent.TangentX=FVector::ForwardVector;
        S.SectionLocalBox+=P;
    }

    void Quad(FProcMeshSection& S,int32 A,int32 B,int32 C,int32 D)
    {
        S.ProcIndexBuffer.Append({uint32(A),uint32(B),uint32(C),uint32(A),uint32(C),uint32(D)});
    }

    // The route rises 36 m above the court. Keep the east end open and
    // let each western crest descend towards the plain at a different rate.
    template<class F>
    void ForEachCrest(int32 Layer,F Emit)
    {
        const double Range=41600.+Layer*23100.;
        const double Phase=7.21*Layer;
        for (int32 I=0;I<=RidgeColumns;++I)
        {
            const double A=5.52*(double(I)/RidgeColumns-.5);
            const double C=FMath::Cos(A);
            const double West=FMath::SmoothStep(-.66,.97,C);
            const double Fade=FMath::SmoothStep(-.92,-.34,C);
            const double B=A*(.79+.161*Layer)+.17*Layer+.035*FMath::Sin(A*8.1+Phase);
            const double Broad=.031*FMath::Sin(B*5.+Phase)+.018*FMath::Sin(B*13.4-.8*Phase);
            const double Spine=.012*FMath::Sin(27.*B-Phase)+.006*FMath::Cos(63.*B+Phase)+
                .003*FMath::Cos(127.*B)+.0017*FMath::Sin(I*2.41+Phase);
            const double Slope=.051+.034*Layer+(.069+.01*Layer)*West+Broad*.81+Spine*.78;
            const double Depth=Range*(1.+.034*FMath::Cos(9.*B)+.022*FMath::Sin(21.*B+Phase));
            const double Summit=FMath::Lerp(-2650.,3510.+Depth*Slope,Fade);
            Emit(I,Range,Phase,A,B,Depth,Summit);
        }
    }

    void RaiseRidge(FProcMeshSection& S,int32 Layer)
    {
        const FLinearColor Shade[]={FLinearColor(.058,.101,.077),FLinearColor(.098,.157,.183),FLinearColor(.152,.217,.274)};
        ForEachCrest(Layer,[&](int32 I,double Range,double Phase,double A,double B,double Depth,double Summit)
        {
            const double C=FMath::Cos(A), D=FMath::Sin(A);
            for (int32 J=0;J<=RidgeRows;++J)
            {
                const double T=double(J)/RidgeRows;
                const double Fold=FMath::Sin(43.*B+Phase+T*2.3)+.43*FMath::Cos(126.*B-T*4.8);
                const double R=Depth-Range*(1.-T)*(.136+.027*Fold);
                const double Z=FMath::Lerp(-6000.,Summit,1.-FMath::Square(1.-T))+
                    Range*.021*T*(1.-T)*Fold;
                const FVector Point(-11700.+C*R,D*R,Z);
                // Parameterise by crest arc length and altitude. Projecting the
                // whole range onto a single plane streaks the side slopes.
                const FVector2D UV(A*Range/5420.+Layer*.34,Z/4820.+.07*Fold);
                const double Sun=FMath::Clamp(.46+.26*FMath::Cos(43.*B+Phase+T*2.3)+
                    .16*FMath::Sin(19.*B+Phase)+.12*Fold,0.,1.);
                const auto Lit=Shade[Layer]+FLinearColor(.117,.097,.058)*float(Sun*(1.-Layer*.31));
                Vertex(S,Point,UV,FMath::Lerp(Lit,FLinearColor(.236,.307,.353),float(.42*(1.-T))));
                if (I && J)
                {
                    const int32 V=S.ProcVertexBuffer.Num()-1;
                    Quad(S,V-RidgeRows-2,V-1,V,V-RidgeRows-1);
                }
            }
        });
    }

    UProceduralMeshComponent* RegisterRange(AActor* Owner,FProcMeshSection& S,UMaterialInterface* Surface,bool Cloud)
    {
        auto* Mesh=NewObject<UProceduralMeshComponent>(Owner);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCastShadow(false);
        Mesh->SetAffectDistanceFieldLighting(false);
        Mesh->SetReceivesDecals(false);
        if (Cloud) Mesh->SetTranslucentSortPriority(-50);
        Mesh->SetMaterial(0,Surface);
        Mesh->SetProcMeshSection(0,S);
        Mesh->RegisterComponent();
        return Mesh;
    }
}

void JinCi::InstallDistantRange(AActor* Hills)
{
    auto* Pine=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanxiu/M_LanxiuHills.M_LanxiuHills"));
    auto* Veil=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lanxiu/M_LanxiuVeil.M_LanxiuVeil"));
    if (!Pine || !Veil)
    {
        UE_LOG(LogTemp,Warning,TEXT("JC_LANXIU missing landscape materials"));
        return;
    }
    FProcMeshSection Land,Cloud;
    Land.ProcVertexBuffer.Reserve(RidgeLayers*(RidgeColumns+1)*(RidgeRows+1));
    Land.ProcIndexBuffer.Reserve(RidgeLayers*RidgeColumns*RidgeRows*6);
    for (int32 Layer=0;Layer<RidgeLayers;++Layer) RaiseRidge(Land,Layer);
    // At the edge the elevation is below the veil's fade threshold.
    for (int32 J=0;J<4;++J)
        Vertex(Cloud,FVector((J==1 || J==2) ? 840000. : -840000.,J>=2 ? 840000. : -840000.,46000.),
            FVector2D::ZeroVector,FLinearColor::White);
    Quad(Cloud,0,1,2,3);
    auto* Range=RegisterRange(Hills,Land,Pine,false);
    auto* Sky=RegisterRange(Hills,Cloud,Veil,true);
    const bool Ready=Range->IsRegistered() && Sky->IsRegistered() &&
        !Range->IsCollisionEnabled() && !Sky->IsCollisionEnabled() &&
        Range->GetMaterial(0)==Pine && Sky->GetMaterial(0)==Veil;
    UE_LOG(LogTemp,Display,TEXT("JC_LANXIU ridges=%d triangles=%d cloud=%s ready=%d"),
        RidgeLayers,Land.ProcIndexBuffer.Num()/3,*Veil->GetName(),int(Ready));
}

// One bilinear lookup table shared by all nine pool instances. These are the
// exact J=RidgeRows radii and elevations, normalised before packing to half floats.
UTexture2D* JinCi::CreateRangeProfile()
{
    TArray<FFloat16Color> Profile;
    Profile.Reserve((RidgeColumns+1)*RidgeLayers);
    for (int32 Layer=0;Layer<RidgeLayers;++Layer)
        ForEachCrest(Layer,[&](int32,double Range,double Phase,double,double B,double Depth,double Summit)
        {
            const double Fold=FMath::Sin(43.*B+Phase+2.3)+.43*FMath::Cos(126.*B-4.8);
            const double Sun=FMath::Clamp(.46+.26*FMath::Cos(43.*B+Phase+2.3)+
                .16*FMath::Sin(19.*B+Phase)+.12*Fold,0.,1.);
            Profile.Emplace(FLinearColor(float(Depth/Range),float(Summit/Range),float(Sun),1.f));
        });
    const TConstArrayView64<uint8> Bytes(reinterpret_cast<const uint8*>(Profile.GetData()),
        Profile.Num()*sizeof(FFloat16Color));
    auto* Texture=UTexture2D::CreateTransient(RidgeColumns+1,RidgeLayers,PF_FloatRGBA,NAME_None,Bytes);
    if (!Texture) return nullptr;
    Texture->SRGB=false;
    Texture->NeverStream=true;
    Texture->Filter=TF_Bilinear;
    Texture->AddressX=TA_Clamp;
    Texture->AddressY=TA_Clamp;
    Texture->UpdateResource();
    return Texture;
}
