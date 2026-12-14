#pragma once

#include "CoreMinimal.h"

class ACharacter;
class UStaticMeshComponent;

// Default subobjects are owned and referenced by the character. This struct
// stores only the transient pose and non-owning joint handles.
struct FPilgrimVisual
{
    void Create(ACharacter* Owner);
    // Negative means inactive. An active action traverses [0,1].
    void Animate(float Dt, float Speed, bool Airborne, float Dodge, float Seal, float Guard, float Hit);
private:
    using FJoint = TWeakObjectPtr<UStaticMeshComponent>;
    struct FSide { FJoint Thigh, Shin, Foot, Arm, Forearm; };
    FSide Left, Right;
    FJoint Waist, Chest, Head, Scarf;
    float Cycle = 0, Breath = 0, Motion = 0, Lift = 0;
};
