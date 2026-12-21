#pragma once

#include "CoreMinimal.h"
#include "HeronExpression.h"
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
    // Read the existing IK anchor without moving the rig or adding traces.
    bool PlantedFoot(int32 Side,FVector& Point,float& Yaw) const;
    // Read-only intersection of the current boot and lower leg with water.
    FLinearColor BootWaterline(int32 Side,double Centre,double Level) const;
    void SetCloak(bool Show);
    bool WearingCloak() const;
    // Negative means inactive. An active action traverses [0,1].
    void Animate(float Dt, float Speed, bool Airborne, float Dodge, float Seal, float Guard,
                 float Hit, float Drink=-1.f);
#if !UE_BUILD_SHIPPING
    // Pass either value below zero to return to simulation-driven weights.
    void StudyExpression(float Blink,float Resolve);
#endif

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
    JinCi::Pilgrim::HeronExpression Expression;
    int32 BlinkIndex=INDEX_NONE, ResolveIndex=INDEX_NONE;
#if !UE_BUILD_SHIPPING
    float StudyBlink=-1.f, StudyResolve=-1.f;
#endif
    FTransform SpineRest=FTransform::Identity;
    FVector Previous=FVector::ZeroVector;
    double LastYaw=0, Breath=0, JumpPhase=0;
    int32 LastAction=-1, ReleaseAction=-1;
    double LastPhase=0, LastWeight=0;
    double ReleasePhase=0, ReleaseWeight=0;
    bool Tracking=false;

    bool BindPose();
    void ApplyExpression();
    void FitFeet(double Dt,double Weight);
};
