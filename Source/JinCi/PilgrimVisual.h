#pragma once

#include "CoreMinimal.h"
#include "PilgrimVisual.generated.h"

class ACharacter;
class UAnimSequence;
class UPoseableMeshComponent;

// GC-visible references keep the skinned character and source sequences in
// cooked builds. The character owns the root transform and gameplay clocks.
USTRUCT()
struct FPilgrimVisual
{
    GENERATED_BODY()

    void Create(ACharacter* Owner);
    bool Ready() const;
    void SetCloak(bool Show);
    bool WearingCloak() const;
    // Negative means inactive. An active action traverses [0,1].
    void Animate(float Dt, float Speed, bool Airborne, float Dodge, float Seal, float Guard,
                 float Hit, float Drink=-1.f);

private:
    UPROPERTY()
    TObjectPtr<UPoseableMeshComponent> Body;

    UPROPERTY()
    TArray<TObjectPtr<UAnimSequence>> Sequences;

    UPROPERTY()
    TArray<TObjectPtr<class UStaticMeshComponent>> Scales;

    float Cycle=0, Breath=0, Cadence=0, Lift=0, AirTime=0;
    bool WasAirborne=false;
};
