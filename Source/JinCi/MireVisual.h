#pragma once
#include "CoreMinimal.h"

class UPoseableMeshComponent;
namespace JinCi { struct UnderFoe; }

// Cached bind frames for a single skinned animal. The palace owns the component.
struct FMireVisual
{
    bool Bind(UPoseableMeshComponent* Mesh);
    void Animate(UPoseableMeshComponent* Mesh,const JinCi::UnderFoe& F,
                 FVector Origin,double Time,double Surface) const;

private:
    bool bDeepSwim=false;
    struct Joint { int32 Index=INDEX_NONE; FQuat Axis=FQuat::Identity; };
    Joint Chest,Head,Jaw,Tail[3],Feel[2],Limb[4][4];
};
