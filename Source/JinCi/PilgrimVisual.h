#pragma once

#include "CoreMinimal.h"
#include "PilgrimMotion.h"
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

    struct FootState
    {
        int32 Hip=INDEX_NONE, Knee=INDEX_NONE, Ankle=INDEX_NONE;
        FQuat InverseRest=FQuat::Identity;
        FVector Normal=FVector::UpVector;
        FVector Anchor=FVector::ZeroVector;
        JinCi::Pilgrim::Plant Plant;
        bool Anchored=false;
    };
    FootState Feet[2];
    int32 Waist=INDEX_NONE, Chest=INDEX_NONE, Spine=INDEX_NONE, Cloth[3]={};
    JinCi::Pilgrim::Gait Gait;
    FTransform SpineRest=FTransform::Identity;
    FVector Previous=FVector::ZeroVector;
    double LastYaw=0, Breath=0, JumpPhase=0;
    int32 LastAction=-1, ReleaseAction=-1;
    double LastPhase=0, LastWeight=0;
    double ReleasePhase=0, ReleaseWeight=0;
    bool Tracking=false;

    bool BindPose();
    void FitFeet(double Dt,double Weight);
};
