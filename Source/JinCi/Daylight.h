#pragma once

#include "CoreMinimal.h"

class UWorld;
class UDirectionalLightComponent;
class USkyLightComponent;
class UExponentialHeightFogComponent;
class APostProcessVolume;

// One owner per game world. No actor, tick, recapture or world setting of its own.
struct FJinCiDaylight
{
    void Apply(UWorld* World,bool Enabled,bool Approach,bool Fast,bool Theatre,bool Sanctuary,bool Cistern,const FVector* Upper=nullptr);
    void Reset();
#if WITH_EDITOR && PLATFORM_MAC
    void BakeGateSky();
    void TryGateSky(bool Court);
#endif

private:
    enum class ELook : uint8 { Original, Avenue, Court, Deck, Loft, Sanctuary, Cistern };
    ELook Look=ELook::Original;
    TWeakObjectPtr<UWorld> Scene;
    TWeakObjectPtr<UDirectionalLightComponent> Sun, Bounce;
    TWeakObjectPtr<USkyLightComponent> Sky;
    TWeakObjectPtr<UExponentialHeightFogComponent> Mist;
    TWeakObjectPtr<APostProcessVolume> Grade;
    bool Bound=false,FastLook=false;

    // Save only fields this helper owns, including the exact encoded lamp colors.
    struct FValues
    {
        FRotator Direction=FRotator::ZeroRotator;
        FColor KeyColor=FColor::White, BounceColor=FColor::White;
        float KeyPower=0, BouncePower=0, SkyPower=0;
        int32 Cascades=4;
        float ShadowRange=0, Distribution=0, Fade=0;
        float FogDensity=0, FogStart=0;
        FLinearColor FogColor=FLinearColor::Black;
        float AOQuality=0, AORadius=0, AOPower=0, Vignette=0;
        FVector4 ShadowGain=FVector4(1,1,1,1);
    };
    FValues Original;
    bool Bind(UWorld* World);
    void Install(const FValues& V);
};
