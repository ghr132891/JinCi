#include "Daylight.h"
#include "GardenEdition.h"
#include "Liangyin.h"
#include "AltarView.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"

bool FJinCiDaylight::Bind(UWorld* World)
{
    // Map names in PIE have a session prefix. Actor labels are editor-only.
    if (!World->IsGameWorld() || !World->GetMapName().EndsWith(TEXT("L_JinCi_Detail")))
        return false;

    for (TActorIterator<ADirectionalLight> It(World);It;++It)
    {
        auto* D=Cast<UDirectionalLightComponent>(It->GetLightComponent());
        if (!D || D->GetMobility()!=EComponentMobility::Movable) continue;
        if (D->CastShadows && D->GetForwardVector().Z<0) Sun=D;
        if (!D->CastShadows && D->GetForwardVector().Z>0) Bounce=D;
    }
    for (TActorIterator<ASkyLight> It(World);It;++It)
    {
        auto* S=It->GetLightComponent();
        if (S && S->GetMobility()!=EComponentMobility::Static) { Sky=S; break; }
    }
    if (TActorIterator<AExponentialHeightFog> Fog{World};Fog)
        Mist=Fog->GetComponent();
    for (TActorIterator<APostProcessVolume> It(World);It;++It)
    {
        // Modify only the existing unbound Court_Daylight overrides.
        const auto& P=It->Settings;
        if (It->bEnabled && It->bUnbound && P.bOverride_AmbientOcclusionQuality &&
            P.bOverride_AmbientOcclusionRadiusInWS && P.AmbientOcclusionRadiusInWS &&
            P.bOverride_AmbientOcclusionRadius && P.bOverride_AmbientOcclusionPower &&
            P.bOverride_ColorGainShadows && P.bOverride_VignetteIntensity)
        {
            Grade=*It;
            break;
        }
    }
    if (!Sun.IsValid() || !Bounce.IsValid() || !Sky.IsValid() || !Mist.IsValid() || !Grade.IsValid())
    {
        UE_LOG(LogTemp,Warning,TEXT("JC_LIGHT retaining authored lighting: sun=%d bounce=%d sky=%d fog=%d grade=%d"),
            int(Sun.IsValid()),int(Bounce.IsValid()),int(Sky.IsValid()),int(Mist.IsValid()),int(Grade.IsValid()));
        return false;
    }

    Original.Direction=Sun->GetComponentRotation();
    Original.KeyPower=Sun->Intensity;
    Original.KeyColor=Sun->LightColor;
    Original.BouncePower=Bounce->Intensity;
    Original.BounceColor=Bounce->LightColor;
    Original.SkyPower=Sky->Intensity;
    Original.Cascades=Sun->DynamicShadowCascades;
    Original.ShadowRange=Sun->DynamicShadowDistanceMovableLight;
    Original.Distribution=Sun->CascadeDistributionExponent;
    Original.Fade=Sun->ShadowDistanceFadeoutFraction;
    Original.FogDensity=Mist->FogDensity;
    Original.FogStart=Mist->StartDistance;
    Original.FogColor=Mist->FogInscatteringLuminance;
    const auto& P=Grade->Settings;
    Original.AOQuality=P.AmbientOcclusionQuality;
    Original.AORadius=P.AmbientOcclusionRadius;
    Original.AOPower=P.AmbientOcclusionPower;
    Original.Vignette=P.VignetteIntensity;
    Original.ShadowGain=P.ColorGainShadows;
    return true;
}

void FJinCiDaylight::Apply(UWorld* World,bool Enabled,bool Approach,bool Fast,bool Theatre,bool Sanctuary,bool Cistern,const FVector* Upper)
{
    // Stay in the upper profile through the first turn. Leave a margin at
    // the edges so that a small jump or a pause on a riser cannot toggle it.
    const double Margin=Look==ELook::Deck ? 110. : 0.;
    const bool OnDeck=Upper && Upper->Z>1100.-Margin && Upper->Z<1820.+Margin &&
        Upper->X>850.-Margin && Upper->X<3890.+Margin && Upper->Y>1900.-Margin && Upper->Y<2780.+Margin;
    const ELook Next=!Enabled || !World ? ELook::Original : Cistern ? ELook::Cistern : Sanctuary ? ELook::Sanctuary : Theatre ? ELook::Loft : Approach ? ELook::Avenue : OnDeck ? ELook::Deck : ELook::Court;
    if (Next==ELook::Original && Look==ELook::Original) return;
    if (Scene.Get()!=World)
    {
        Reset();
        if (Next==ELook::Original) return;
        Scene=World;
        Bound=Bind(World);
    }
    if ((Look==Next && Fast==FastLook) || !Bound) return;
    FastLook=Fast;
    Look=Next;
    FValues V=Original;
    if (Next==ELook::Cistern)
    {
        V.SkyPower*=.284f;
        V.BouncePower*=.36f;
        V.BounceColor=FLinearColor(.50,.77,1.).ToFColor(true);
        V.KeyPower*=.30f;
        V.AOQuality=FMath::Min(Original.AOQuality,68.f);
        V.AORadius=64.f;
        V.AOPower=2.16f;
        V.ShadowGain=FVector4(.865,.96,1.085,1.);
        V.Vignette=.32f;
    }
    else if (Next==ELook::Sanctuary)
    {
        // Leave the altar to the two local lights. Suppress exterior sky
        // on the painted rear wall without dimming the UI or action rings.
        V.SkyPower*=.236f;
        V.KeyPower*=.245f;
        V.BouncePower*=.285f;
        V.BounceColor=FLinearColor(.58,.77,.93).ToFColor(true);
        V.AORadius=49.f;
        V.AOPower=2.13f;
        V.Vignette=.36f;
        V.ShadowGain=FVector4(.92,.962,1.03,1.);
        if (AltarView::Zhaoying())
        {
            V.SkyPower*=1.08f;
            V.KeyPower*=1.13f;
            V.BouncePower*=1.36f;
            V.BounceColor=FLinearColor(.63,.78,.93).ToFColor(true);
            V.AORadius=67.f;
            V.AOPower=2.39f;
            V.Vignette=.245f;
            if (AltarView::Qiguang())
            {
                V.AORadius=43.f;
                V.AOPower=2.13f;
                V.Vignette=.209f;
                V.SkyPower*=1.09f;
            }
        }
        else if (!AltarView::Original())
        {
            V.SkyPower*=1.14f;
            V.BouncePower*=1.31f;
            V.AORadius=62.f;
            V.AOPower=2.35f;
            V.Vignette=.273f;
        }
    }
    else if (Next==ELook::Loft)
    {
        // The upper room has shutters and a ceiling. Keep some cool sky
        // seepage for the outer rail. Local lamps model the figure.
        if (JinCiGarden::Variant().Liangyin)
        {
            const auto Profile=JinCi::Liangyin::Loft(Fast);
            V.Cascades=FMath::Min(Original.Cascades,Profile.Cascades);
            V.ShadowRange=FMath::Min(Original.ShadowRange,Profile.Range);
            V.Distribution=Profile.Exponent;
            V.Fade=.12f;
        }
        V.SkyPower*=.33f;
        V.BouncePower*=.43f;
        V.KeyPower*=.54f;
        V.AORadius=59.f;
        V.AOPower=1.89f;
        V.Vignette=.31f;
    }
    else if (Next!=ELook::Original)
    {
        // A low warm key picks out the bark, panels and worn stone edges.
        // Keep horizontal illumination near 3.1 as the shadows lengthen.
        V.Direction=FRotator(-20,34,0);
        V.KeyPower=9.05f;
        V.KeyColor=FLinearColor(1,.807f,.609f).ToFColor(true);
        V.BouncePower=Approach ? .68f : .76f;
        V.BounceColor=FLinearColor(.94f,.88f,.75f).ToFColor(true);
        V.SkyPower=Approach ? 1.72f : 1.91f;

        // The authored four cascades are restored for interiors.
        V.Cascades=FMath::Min(Original.Cascades,Fast ? 2 : 3);
        V.ShadowRange=FMath::Min(Original.ShadowRange,Approach ? 14600.f : 13800.f);
        if (Fast) V.ShadowRange=FMath::Min(V.ShadowRange,9800.f);
        // Keep the full avenue range. Concentrate the two inner splits
        // on the runner, lamp line and cypress shadows by the near pool.
        const bool NearBank=Next==ELook::Avenue && JinCiGarden::Variant().Shuguang && V.Cascades==3;
        V.Distribution=Fast ? 1.85f : NearBank ? 3.18f : 2.36f;
        V.Fade=.14f;
        if (Next==ELook::Deck && !Fast)
        {
            V.Cascades=FMath::Min(Original.Cascades,2);
            V.ShadowRange=FMath::Min(Original.ShadowRange,9400.f);
            V.Distribution=3.4f;
        }

        // The avenue stands 36 m above the pond. Keep the stonework clear,
        // letting the distant court recede beyond the stage.
        V.FogDensity=Approach ? .043f : .032f;
        V.FogStart=Approach ? 2480.f : 3290.f;
        V.FogColor=FLinearColor(.278f,.352f,.415f);

        // Stay below the 70/75 quality cutoffs of UE's desktop SSAO path.
        // No extra light, screen pass, bloom or exposure override.
        V.AOQuality=FMath::Min(Original.AOQuality,68.f);
        V.AORadius=58.f;
        V.AOPower=2.16f;
        V.ShadowGain=FVector4(.974,1.004,1.058,1.022);
        V.Vignette=.252f;
    }
    Install(V);
#if !UE_BUILD_SHIPPING
    if (Next==ELook::Avenue && Sun.IsValid())
        UE_LOG(LogTemp,Display,TEXT("JC_SHUGUANG cascades=%d range=%.0f exponent=%.2f fast=%d"),
            Sun->DynamicShadowCascades,Sun->DynamicShadowDistanceMovableLight,
            Sun->CascadeDistributionExponent,int(Fast));
    if (Next==ELook::Loft && Sun.IsValid())
        UE_LOG(LogTemp,Display,TEXT("JC_LIANGYIN cascades=%d range=%.0f fast=%d"),
            Sun->DynamicShadowCascades,Sun->DynamicShadowDistanceMovableLight,int(Fast));
#endif
    UE_LOG(LogTemp,Display,TEXT("JC_LIGHT region=%s sun=%.2f yaw=%.1f csm=%.0f ao=%.0f"),
        Next==ELook::Cistern ? TEXT("cistern") : Next==ELook::Original ? TEXT("original") : Next==ELook::Sanctuary ? TEXT("sanctuary") : Next==ELook::Loft ? TEXT("loft") : Approach ? TEXT("approach") : OnDeck ? TEXT("deck") : TEXT("court"),
        V.KeyPower,V.Direction.Yaw,V.ShadowRange,V.AOQuality);
}

void FJinCiDaylight::Install(const FValues& V)
{
    if (auto* D=Sun.Get())
    {
        D->SetWorldRotation(V.Direction);
        D->SetIntensity(V.KeyPower);
        D->SetLightFColor(V.KeyColor);
        D->SetDynamicShadowCascades(V.Cascades);
        D->SetDynamicShadowDistanceMovableLight(V.ShadowRange);
        D->SetCascadeDistributionExponent(V.Distribution);
        D->SetShadowDistanceFadeoutFraction(V.Fade);
    }
    if (auto* B=Bounce.Get())
    {
        B->SetIntensity(V.BouncePower);
        B->SetLightFColor(V.BounceColor);
    }
    if (auto* S=Sky.Get()) S->SetIntensity(V.SkyPower);
    if (auto* H=Mist.Get())
    {
        H->SetFogDensity(V.FogDensity);
        H->SetStartDistance(V.FogStart);
        H->SetFogInscatteringColor(V.FogColor);
    }
    if (auto* Volume=Grade.Get())
    {
        auto& P=Volume->Settings;
        P.AmbientOcclusionQuality=V.AOQuality;
        P.AmbientOcclusionRadius=V.AORadius;
        P.AmbientOcclusionPower=V.AOPower;
        P.VignetteIntensity=V.Vignette;
        P.ColorGainShadows=V.ShadowGain;
    }
}

void FJinCiDaylight::Reset()
{
    if (Look!=ELook::Original) Install(Original);
    *this=FJinCiDaylight{};
}
