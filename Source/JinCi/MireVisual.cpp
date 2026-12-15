#include "MireVisual.h"
#include "NewtMotion.h"
#include "NewtStroke.h"
#include "Undercurrent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Rendering/SkeletalMeshRenderData.h"

bool FMireVisual::Bind(UPoseableMeshComponent* Mesh)
{
    if (!Mesh || !Mesh->IsRegistered() || !Mesh->GetSkinnedAsset() ||
        Mesh->BoneSpaceTransforms.Num()!=25 || Mesh->GetCollisionEnabled()!=ECollisionEnabled::NoCollision)
        return false;
    const FName Creature=Mesh->GetSkinnedAsset()->GetFName();
    bDeepSwim=Creature==TEXT("SK_Deep") || Creature==TEXT("SK_Chenyuan") || Creature==TEXT("SK_Futan");
    const auto& Rig=Mesh->GetSkinnedAsset()->GetRefSkeleton();
    if (Rig.GetNum()!=25 || Rig.GetBoneName(0)!=TEXT("Root")) return false;
    auto Find=[&](Joint& Link,FName Name,int32 Parent=0)
    {
        Link.Index=Mesh->GetBoneIndex(Name);
        if (Link.Index<=0 || Rig.GetParentIndex(Link.Index)!=Parent) return false;
        FTransform Rest=FTransform::Identity;
        for (int32 I=Link.Index;I!=INDEX_NONE;I=Rig.GetParentIndex(I))
            Rest*=Rig.GetRefBonePose()[I];
        Link.Axis=Rest.GetRotation().GetNormalized();
        return true;
    };
    if (!Find(Chest,TEXT("Chest")) || !Find(Head,TEXT("Head")) || !Find(Jaw,TEXT("Jaw")) ||
        !Find(Feel[0],TEXT("FeelL"),Head.Index) || !Find(Feel[1],TEXT("FeelR"),Head.Index) ||
        !Find(Tail[0],TEXT("TailA")) || !Find(Tail[1],TEXT("TailB"),Tail[0].Index) ||
        !Find(Tail[2],TEXT("TailC"),Tail[1].Index)) return false;
    const TCHAR* Labels[]={TEXT("FrontL"),TEXT("FrontR"),TEXT("RearL"),TEXT("RearR")};
    const TCHAR* Endings[]={TEXT(""),TEXT("B"),TEXT("C"),TEXT("D")};
    for (int32 I=0;I<4;++I)
        for (int32 J=0;J<4;++J)
            if (!Find(Limb[I][J],FName(*(FString(Labels[I])+Endings[J])),J ? Limb[I][J-1].Index : 0))
                return false;
#if !UE_BUILD_SHIPPING
    const auto* Data=Mesh->GetSkinnedAsset()->GetResourceForRendering();
    const int32 Faces=Data && Data->LODRenderData.Num() ? Data->LODRenderData[0].GetTotalFaces() : 0;
    UE_LOG(LogTemp,Display,TEXT("JC_MIRE mesh=%s bones=25 limbs=4 collision=0 faces=%d"),
        *GetNameSafe(Mesh->GetSkinnedAsset()),Faces);
#endif
    return true;
}

void FMireVisual::Animate(UPoseableMeshComponent* Mesh,const JinCi::UnderFoe& F,
                          FVector Origin,double Time,double Surface) const
{
    const auto Pose=JinCi::NewtPose::Sample(Time,Surface,F.Warning,F.Duration,F.Recover);
    const double DisplayZ=bDeepSwim ? Pose.DiveHeight(Surface) : Pose.Height;
    Mesh->SetWorldTransform(FTransform(FRotator(0,F.Yaw,0),Origin+FVector(F.X,F.Y,DisplayZ)));
    auto& Local=Mesh->BoneSpaceTransforms;
    const auto& Ref=Mesh->GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose();
    // Convert anatomical rotations to the imported local bind axes. Start from
    // the reference every frame so a full drain restores all feet exactly.
    auto Rotate=[&](const Joint& Bone,double Pitch,double Yaw,double Roll)
    {
        const FQuat Delta=Bone.Axis.Inverse()*FRotator(Pitch,Yaw,Roll).Quaternion()*Bone.Axis;
        auto& Frame=Local[Bone.Index];
        Frame=Ref[Bone.Index];
        Frame.SetRotation((Frame.GetRotation()*Delta).GetNormalized());
    };
    const double Lift=FMath::SmoothStep(1.35,5.,-Pose.JawPitch);
    const double Swim=FMath::SmoothStep(58.,102.,Surface);
    const double Breath=.5+.5*FMath::Sin(3.45*Time-.8);
    Local[Chest.Index]=Ref[Chest.Index];
    Local[Chest.Index].AddToTranslation(FVector(0,0,1.55*Breath+1.23*Lift));
    Rotate(Head,.62*Breath+4.05*Lift,-.22*Pose.TailYaw,0.);
    Rotate(Jaw,Pose.JawPitch,0.,0.);
    for (int32 I=0;I<2;++I)
        Rotate(Feel[I],1.7*FMath::Cos(Time*3.45+I*.48)-4.2*Lift,
               (I ? 1. : -1.)*(.65+2.3*Swim)*FMath::Sin(Time*3.25+.24),0.);
    Rotate(Tail[0],0.,Pose.TailYaw,0.);
    for (int32 I=1;I<3;++I)
    {
        const auto Follow=JinCi::NewtPose::Sample(Time-.137*I,Surface,F.Warning,F.Duration,F.Recover);
        Rotate(Tail[I],Swim*1.32*FMath::Sin(Time*3.25-.63*I),Follow.TailYaw*(I==1 ? 1.38 : 1.57),0.);
    }
    for (int32 I=0;I<4;++I)
    {
        const auto Stroke=JinCi::NewtStroke::Sample(Time,Surface,F.Warning,F.Duration,F.Recover,
                                                    I%2 ? 1 : -1,I<2);
        int32 J=0;
        for (const auto& Delta:{Stroke.Upper,Stroke.Elbow,Stroke.Palm,Stroke.Toes})
            Rotate(Limb[I][J++],Delta.Pitch,Delta.Yaw,Delta.Roll);
    }
    Mesh->MarkRefreshTransformDirty();
}
