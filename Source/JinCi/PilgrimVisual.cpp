#include "PilgrimVisual.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Character.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UObject/ConstructorHelpers.h"

namespace ShenTing
{
    enum Clip { Idle, Walk, Run, Jump, DodgeStep, SealCast, Echo, Recoil, Sip, NumClips };
    static constexpr const TCHAR* Labels[] = {
        TEXT("Idle"), TEXT("Walk"), TEXT("Run"), TEXT("Jump"), TEXT("Dodge"),
        TEXT("Seal"), TEXT("Echo"), TEXT("Hurt"), TEXT("Drink")
    };
    static_assert(UE_ARRAY_COUNT(Labels)==NumClips);
}

void FPilgrimVisual::Create(ACharacter* Owner)
{
    Body=Owner->CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("ShenTing"));
    Body->SetupAttachment(Owner->GetRootComponent());
    Body->SetMobility(EComponentMobility::Movable);
    Body->SetCanEverAffectNavigation(false);
    Body->SetGenerateOverlapEvents(false);
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body->SetBoundsScale(1.35f);
    if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim"))) return;

    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Rig(
        TEXT("/Game/PilgrimRig/SK_ShenTing.SK_ShenTing"));
    Body->SetSkinnedAssetAndUpdate(Rig.Object);
    USceneComponent* Parent=Body;
    for (const TCHAR* Name : {TEXT("Yoke"),TEXT("Mantle"),TEXT("Fringe")})
    {
        auto* C=Owner->CreateDefaultSubobject<UStaticMeshComponent>(FName(*FString::Printf(TEXT("Cloak_%s"),Name)));
        C->SetupAttachment(Parent);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetCanEverAffectNavigation(false);
        C->SetGenerateOverlapEvents(false);
        C->SetVisibility(false);
        const FString Path=FString::Printf(TEXT("/Game/Cloak/SM_%s"),Name);
        ConstructorHelpers::FObjectFinder<UStaticMesh> Mesh(*Path);
        C->SetStaticMesh(Mesh.Object);
        Scales.Add(C);
        Parent=C;
    }
    Scales[1]->SetRelativeLocation(FVector(-8,0,-17));
    Scales[2]->SetRelativeLocation(FVector(-5,0,-22));
    for (const TCHAR* Tag : ShenTing::Labels)
    {
        const FString Path=FString::Printf(TEXT("/Game/PilgrimRig/A_ST_%s.A_ST_%s"),Tag,Tag);
        ConstructorHelpers::FObjectFinder<UAnimSequence> Found(*Path);
        Sequences.Add(Found.Object);
    }
}

void FPilgrimVisual::SetCloak(bool Show)
{
    if (Scales.Num()==3 && Scales[0]->IsVisible()!=Show) Scales[0]->SetVisibility(Show,true);
}

bool FPilgrimVisual::WearingCloak() const
{
    return Scales.Num()==3 && Scales[0]->IsVisible() && Scales[1]->IsVisible() && Scales[2]->IsVisible();
}

bool FPilgrimVisual::Ready() const
{
    if (!Body || Sequences.Num()!=ShenTing::NumClips) return false;
    if (Scales.Num()!=3 || Body->GetBoneIndex(TEXT("Spine"))==INDEX_NONE) return false;
    for (const auto& Piece:Scales) if (!Piece || !Piece->GetStaticMesh()) return false;
    const auto* Mesh=Cast<USkeletalMesh>(Body->GetSkinnedAsset());
    if (!Mesh || !Mesh->GetSkeleton()) return false;
    const auto& Bones=Mesh->GetRefSkeleton();
    const auto& Source=Mesh->GetSkeleton()->GetReferenceSkeleton();
    if (Bones.GetNum()!=21 || Source.GetNum()!=21 || Body->BoneSpaceTransforms.Num()!=21) return false;
    for (int32 I=0;I<Bones.GetNum();++I)
    {
        if (Source.GetBoneName(I)!=Bones.GetBoneName(I) ||
            Source.GetParentIndex(I)!=Bones.GetParentIndex(I)) return false;
    }
    for (const TCHAR* Name : {TEXT("Root"),TEXT("Waist"),TEXT("Head"),TEXT("HandL"),
                             TEXT("HandR"),TEXT("FootL"),TEXT("FootR"),TEXT("Hem")})
        if (Body->GetBoneIndex(FName(Name))==INDEX_NONE) return false;
    for (const auto& Clip : Sequences)
        if (!Clip || Clip->GetSkeleton()!=Mesh->GetSkeleton() || Clip->GetPlayLength()<=0) return false;
    return true;
}

void FPilgrimVisual::Animate(float Dt,float Speed,bool Airborne,float Dodge,float Seal,
                             float Guard,float Hit,float Drink)
{
    using namespace ShenTing;
    if (Dt<=0 || !Ready()) return;
    const auto& Ref=Body->GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose();
    auto& Bones=Body->BoneSpaceTransforms;
    // Travel distance selects stance phase. Walk and run share footfall phase
    // and can crossfade continuously when entering water or holding Ctrl.
    Cadence=FMath::FInterpTo(Cadence,Speed,Dt,16.f);
    const float Moving=FMath::SmoothStep(1.f,200.f,Cadence);
    const float Running=FMath::SmoothStep(240.f,590.f,Cadence);
    const float Stride=FMath::Lerp(168.f,258.f,Running);
    Cycle=FMath::Frac(Cycle+Dt*FMath::Min(Speed,650.f)/Stride);
    Breath=FMath::Frac(Breath+Dt/3.f);
    Lift=FMath::FInterpTo(Lift,Airborne ? 1.f : 0.f,Dt,15.f);
    if (Airborne)
    {
        if (!WasAirborne) AirTime=0;
        // Hold a tucked pose rather than restarting the jump on a longer gust.
        AirTime=FMath::Min(.72f,AirTime+Dt);
    }
    WasAirborne=Airborne;

    // Mesh and sequences use the same ordered, unretargeted skeleton. Their
    // parent-relative transforms already include each bone's imported axes.
    auto Mix=[&](Clip Id,float Phase,float Alpha)
    {
        if (Alpha<=.0001f) return;
        const UAnimSequence* Sequence=Sequences[Id].Get();
        const FAnimExtractContext Context(double(Sequence->GetPlayLength())*FMath::Clamp(Phase,0.f,1.f));
        for (int32 I=0;I<Ref.Num();++I)
        {
            FTransform Sample=Ref[I];
            Sequence->GetBoneTransform(Sample,FSkeletonPoseBoneIndex(I),Context,false);
            Bones[I].BlendWith(Sample,Alpha);
        }
    };
    Mix(Idle,Breath,1.f);
    Mix(Walk,Cycle,Moving);
    Mix(Run,Cycle,Running);
    Mix(Jump,AirTime,Lift);
    auto Action=[&](Clip Id,float Phase)
    {
        if (Phase<0) return;
        // Keep the pose peak aligned with the gameplay impact, never the reverse.
        const float Fade=FMath::Min(Phase*10.f,(1.f-Phase)*6.f);
        Mix(Id,Phase,FMath::Clamp(Fade,0.f,1.f));
    };
    Action(DodgeStep,Dodge);
    Action(SealCast,Seal);
    Action(Echo,Guard);
    Action(Sip,Drink);
    Action(Recoil,Hit);
    if (WearingCloak())
    {
        const auto& Skeleton=Body->GetSkinnedAsset()->GetRefSkeleton();
        FTransform Rest=FTransform::Identity,Pose=FTransform::Identity;
        for (int32 I=Body->GetBoneIndex(TEXT("Spine"));I!=INDEX_NONE;I=Skeleton.GetParentIndex(I))
        {
            Rest*=Ref[I];
            Pose*=Bones[I];
        }
        Scales[0]->SetRelativeTransform(FTransform(FVector(-13,6,51))*Rest.Inverse()*Pose);
        const float Roll=Dodge<0 ? 0.f : FMath::Sin(Dodge*UE_PI);
        const float Wind=FMath::Max3(.33f*Moving+.67f*Running,Lift,Roll);
        const float Hurt=Hit<0 ? 0.f : FMath::Clamp(FMath::Min(Hit/.13f,(1-Hit)/.6f),0.f,1.f);
        Scales[1]->SetRelativeRotation(FRotator(-2-10*Wind-16*Hurt,0,0));
        Scales[2]->SetRelativeRotation(FRotator(-2-8*Wind-8*Hurt-1.6*FMath::Sin(2*UE_PI*Breath),0,0));
    }
    Body->MarkRefreshTransformDirty();
}
