#include "Daylight.h"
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

void FJinCiDaylight::Apply(UWorld* World,bool Enabled,bool Approach,bool Fast,bool Theatre,bool Sanctuary)
{
    const ELook Next=!Enabled || !World ? ELook::Original : Sanctuary ? ELook::Sanctuary : Theatre ? ELook::Loft : Approach ? ELook::Avenue : ELook::Court;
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
    if (Next==ELook::Sanctuary)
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
    }
    else if (Next==ELook::Loft)
    {
        // The upper room has shutters and a ceiling. Keep some cool sky
        // seepage for the outer rail. Local lamps model the figure.
        V.SkyPower*=.33f;
        V.BouncePower*=.43f;
        V.KeyPower*=.54f;
        V.AORadius=59.f;
        V.AOPower=1.89f;
        V.Vignette=.31f;
    }
    else if (Next!=ELook::Original)
    {
        // More oblique light across the front elevation and through the
        // colonnade. Match horizontal irradiance to the original pavement:
        // 7.60 * sin(24 deg) ~= 6.78 * sin(27 deg). Keep one sun direction.
        V.Direction=FRotator(-24,43,0);
        V.KeyPower=7.60f;
        V.KeyColor=FLinearColor(1,.865f,.725f).ToFColor(true);
        V.BouncePower=Approach ? .64f : .72f;
        V.BounceColor=FLinearColor(.98f,.92f,.84f).ToFColor(true);
        V.SkyPower=Approach ? 2.04f : 2.21f;

        // The authored four cascades are restored for interiors.
        V.Cascades=FMath::Min(Original.Cascades,Fast ? 2 : 3);
        V.ShadowRange=FMath::Min(Original.ShadowRange,Approach ? 14600.f : 13800.f);
        if (Fast) V.ShadowRange=FMath::Min(V.ShadowRange,9800.f);
        V.Distribution=Fast ? 1.85f : 2.36f;
        V.Fade=.14f;

        // The avenue stands 36 m above the pond. Keep the stonework clear,
        // letting the distant court recede beyond the stage.
        V.FogDensity=Approach ? .034f : .026f;
        V.FogStart=Approach ? 2750.f : 3680.f;
        V.FogColor=FLinearColor(.253f,.319f,.386f);

        // Stay below the 70/75 quality cutoffs of UE's desktop SSAO path.
        // No extra light, screen pass, bloom or exposure override.
        V.AOQuality=FMath::Min(Original.AOQuality,68.f);
        V.AORadius=64.f;
        V.AOPower=1.94f;
        V.ShadowGain=FVector4(.997,1.006,1.018,1.018);
        V.Vignette=.215f;
    }
    Install(V);
    UE_LOG(LogTemp,Display,TEXT("JC_LIGHT region=%s sun=%.2f yaw=%.1f csm=%.0f ao=%.0f"),
        Next==ELook::Original ? TEXT("original") : Next==ELook::Sanctuary ? TEXT("sanctuary") : Next==ELook::Loft ? TEXT("loft") : Approach ? TEXT("approach") : TEXT("court"),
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
