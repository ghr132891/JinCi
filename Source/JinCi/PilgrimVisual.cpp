#include "PilgrimVisual.h"
#include "Animation/AnimSequence.h"
#include "Animation/MorphTarget.h"
#include "Animation/Skeleton.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "CollisionQueryParams.h"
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

    const TCHAR* BodyPath=TEXT("/Game/Mingche/SK_ShenTingMingche.SK_ShenTingMingche");
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldYanqing")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiYanqingReel")))
        BodyPath=TEXT("/Game/Yanqing/SK_ShenTingYanqing.SK_ShenTingYanqing");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldZhaolin")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiZhaolinReel")))
        BodyPath=TEXT("/Game/Zhaolin/SK_ShenTingZhaolin.SK_ShenTingZhaolin");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldQingheng")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiQinghengReel")))
        BodyPath=TEXT("/Game/Qingheng/SK_ShenTingQingheng.SK_ShenTingQingheng");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLingxiao")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiLingxiaoReel")))
        BodyPath=TEXT("/Game/Lingxiao/SK_ShenTingLingxiao.SK_ShenTingLingxiao");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldHuaijin")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiHuaijinReel")))
        BodyPath=TEXT("/Game/Huaijin/SK_ShenTingHuaijin.SK_ShenTingHuaijin");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLangyu")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyuReel")))
        BodyPath=TEXT("/Game/Langyu/SK_ShenTingLangyu.SK_ShenTingLangyu");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldJiyue")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiJiyueReel")))
        BodyPath=TEXT("/Game/Jiyue/SK_ShenTingJiyue.SK_ShenTingJiyue");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldHeng")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiHengReel")))
        BodyPath=TEXT("/Game/Heng/SK_ShenTingHeng.SK_ShenTingHeng");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLan")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiLanReel")))
        BodyPath=TEXT("/Game/Lan/SK_ShenTingLan.SK_ShenTingLan");
    else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldYun")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiYunReel")))
        BodyPath=TEXT("/Game/Yun/SK_ShenTingYun.SK_ShenTingYun");
#endif
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Rig(BodyPath);
    Body->SetSkinnedAssetAndUpdate(Rig.Object);
#if !UE_BUILD_SHIPPING
    UE_LOG(LogTemp,Display,TEXT("JC_PILGRIM mesh=%s collision=%d"),*GetNameSafe(Rig.Object),
        Body->GetCollisionEnabled()!=ECollisionEnabled::NoCollision);
#endif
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
    if (!Mesh || !Mesh->GetSkeleton() || Mesh->GetMorphTargets().Num()!=2 ||
        Body->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) return false;
    const auto& Bones=Mesh->GetRefSkeleton();
    const auto& Source=Mesh->GetSkeleton()->GetReferenceSkeleton();
    if (Bones.GetNum()!=21 || Source.GetNum()!=21 || Body->BoneSpaceTransforms.Num()!=21) return false;
    for (int32 I=0;I<Bones.GetNum();++I)
    {
        if (Source.GetBoneName(I)!=Bones.GetBoneName(I) ||
            Source.GetParentIndex(I)!=Bones.GetParentIndex(I)) return false;
    }
    for (const TCHAR* Name : {TEXT("Root"),TEXT("Waist"),TEXT("Head"),TEXT("HandL"),
                             TEXT("HandR"),TEXT("FootL"),TEXT("FootR"),TEXT("Scarf"),
                             TEXT("Ribbon"),TEXT("Hem"),TEXT("Chest"),TEXT("ThighL"),
                             TEXT("ThighR"),TEXT("ShinL"),TEXT("ShinR")})
        if (Body->GetBoneIndex(FName(Name))==INDEX_NONE) return false;
    auto ChildOf=[&](const TCHAR* Child,const TCHAR* Parent)
    {
        return Bones.GetParentIndex(Body->GetBoneIndex(FName(Child)))==Body->GetBoneIndex(FName(Parent));
    };
    if (!ChildOf(TEXT("Waist"),TEXT("Root")) || !ChildOf(TEXT("Chest"),TEXT("Waist")) ||
        !ChildOf(TEXT("Spine"),TEXT("Chest")) || !ChildOf(TEXT("Scarf"),TEXT("Spine")) ||
        !ChildOf(TEXT("Ribbon"),TEXT("Scarf")) || !ChildOf(TEXT("Hem"),TEXT("Ribbon")) ||
        !ChildOf(TEXT("FootL"),TEXT("ShinL")) || !ChildOf(TEXT("FootR"),TEXT("ShinR")) ||
        !ChildOf(TEXT("ShinL"),TEXT("ThighL")) || !ChildOf(TEXT("ShinR"),TEXT("ThighR")) ||
        !ChildOf(TEXT("ThighL"),TEXT("Waist")) || !ChildOf(TEXT("ThighR"),TEXT("Waist"))) return false;
    for (const auto& Clip : Sequences)
        if (!Clip || Clip->GetSkeleton()!=Mesh->GetSkeleton() || Clip->GetPlayLength()<=0) return false;
    return true;
}

bool FPilgrimVisual::BindPose()
{
    if (!Ready()) return false;
    // The poseable mesh has no AnimInstance to initialize morph curves.
    // GPU weights use asset order, which is not guaranteed to be alphabetical.
    const auto& Targets=Body->GetSkinnedAsset()->GetMorphTargets();
    for (int32 I=0;I<Targets.Num();++I)
    {
        if (!Targets[I] || !Targets[I]->HasDataForLOD(0)) return false;
        const FString Name=Targets[I]->GetName();
        if (Name.EndsWith(TEXT("Blink"))) BlinkIndex=I;
        if (Name.EndsWith(TEXT("Resolve"))) ResolveIndex=I;
    }
    if (BlinkIndex==INDEX_NONE || ResolveIndex==INDEX_NONE) return false;
    Body->MorphTargetWeights.SetNumZeroed(Targets.Num());
    Body->ActiveMorphTargets.Reset();
    for (int32 I=0;I<Targets.Num();++I)
        Body->ActiveMorphTargets.Add(Targets[I].Get(),I);
    const auto& Skeleton=Body->GetSkinnedAsset()->GetRefSkeleton();
    Waist=Body->GetBoneIndex(TEXT("Waist"));
    Chest=Body->GetBoneIndex(TEXT("Chest"));
    Spine=Body->GetBoneIndex(TEXT("Spine"));
    Cloth[0]=Body->GetBoneIndex(TEXT("Scarf"));
    Cloth[1]=Body->GetBoneIndex(TEXT("Ribbon"));
    Cloth[2]=Body->GetBoneIndex(TEXT("Hem"));
    for (int32 I=0;I<2;++I)
    {
        FootState& Leg=Feet[I];
        Leg.Ankle=Body->GetBoneIndex(I==0 ? TEXT("FootR") : TEXT("FootL"));
        Leg.Knee=Skeleton.GetParentIndex(Leg.Ankle);
        Leg.Hip=Skeleton.GetParentIndex(Leg.Knee);
        FTransform Rest=FTransform::Identity;
        for (int32 Bone=Leg.Ankle;Bone!=INDEX_NONE;Bone=Skeleton.GetParentIndex(Bone))
            Rest*=Skeleton.GetRefBonePose()[Bone];
        Leg.InverseRest=Rest.GetRotation().Inverse();
    }
    SpineRest=FTransform::Identity;
    for (int32 I=Spine;I!=INDEX_NONE;I=Skeleton.GetParentIndex(I))
        SpineRest*=Skeleton.GetRefBonePose()[I];
#if !UE_BUILD_SHIPPING
    UE_LOG(LogTemp,Display,TEXT("JC_HERON morphs=%d bones=%d collision=%d"),
        Body->ActiveMorphTargets.Num(),Skeleton.GetNum(),Body->GetCollisionEnabled()!=ECollisionEnabled::NoCollision);
#endif
    return true;
}

void FPilgrimVisual::ApplyExpression()
{
    auto& Weights=Body->MorphTargetWeights;
    if (Weights.Num()!=2) return;
    Weights[BlinkIndex]=float(Expression.Blink);
    Weights[ResolveIndex]=float(Expression.Resolve);
#if !UE_BUILD_SHIPPING
    if (StudyBlink>=0 && StudyResolve>=0)
    {
        Weights[BlinkIndex]=StudyBlink;
        Weights[ResolveIndex]=StudyResolve;
    }
#endif
}

#if !UE_BUILD_SHIPPING
void FPilgrimVisual::StudyExpression(float Blink,float Resolve)
{
    StudyBlink=FMath::Min(Blink,1.f);
    StudyResolve=FMath::Min(Resolve,1.f);
    if (!Body || (Waist==INDEX_NONE && !BindPose())) return;
    ApplyExpression();
    Body->MarkRenderDynamicDataDirty();
}
#endif

bool FPilgrimVisual::PlantedFoot(int32 Side,FVector& Point,float& Yaw) const
{
    if (!Body || Side<0 || Side>1 || !Feet[Side].Anchored) return false;
    const auto& Leg=Feet[Side];
    Point=Leg.Anchor;
    const FQuat Shoe=Body->GetBoneQuaternion(Body->GetBoneName(Leg.Ankle))*Leg.InverseRest;
    const FVector Direction=Shoe.RotateVector(FVector::ForwardVector);
    Yaw=float(FMath::Atan2(Direction.Y,Direction.X));
    return true;
}

FLinearColor FPilgrimVisual::BootWaterline(int32 Side,double Centre,double Level) const
{
    if (!Body || Side<0 || Side>1 || !Body->GetSkinnedAsset()) return FLinearColor::Transparent;
    const auto& Leg=Feet[Side];
    const auto& Bones=Body->BoneSpaceTransforms;
    if (!Bones.IsValidIndex(Waist) || !Bones.IsValidIndex(Leg.Hip) ||
        !Bones.IsValidIndex(Leg.Knee) || !Bones.IsValidIndex(Leg.Ankle)) return FLinearColor::Transparent;
    const int Root=Body->GetSkinnedAsset()->GetRefSkeleton().GetParentIndex(Waist);
    if (!Bones.IsValidIndex(Root)) return FLinearColor::Transparent;
    const FTransform Trunk=Bones[Waist]*Bones[Root];
    const FTransform Knee=Bones[Leg.Knee]*(Bones[Leg.Hip]*Trunk);
    const FTransform Shoe=Bones[Leg.Ankle]*Knee;
    const auto& World=Body->GetComponentTransform();
    const FVector A=World.TransformPosition(Shoe.GetLocation()),K=World.TransformPosition(Knee.GetLocation());
    const double Depth=Level-A.Z;
    const FVector Intersection=FMath::Lerp(A,K,FMath::Clamp(Depth/FMath::Max(1.,K.Z-A.Z),0.,1.));
    return FLinearColor(Intersection.X-Centre,Intersection.Y,FMath::Clamp((Depth+9.)/10.,0.,1.),0.);
}

void FPilgrimVisual::FitFeet(double Dt,double Weight)
{
    // Component space is +X forward, +Y right. Solve on the original lengths
    // using the authored bend plane instead of guessing imported bone axes.
    auto& Bones=Body->BoneSpaceTransforms;
    const auto& Skeleton=Body->GetSkinnedAsset()->GetRefSkeleton();
    const FTransform& World=Body->GetComponentTransform();
    const FTransform& Root=Bones[Skeleton.GetParentIndex(Waist)];
    const FTransform Trunk=Bones[Waist]*Root;
    const FVector Up=FVector::UpVector;
    struct LegPose
    {
        FTransform Hip,Knee,Foot;
        FVector Target;
        FQuat Tilt;
    } Legs[2];
    const FCollisionQueryParams Query(NAME_None,false,Body->GetOwner());
    JinCi::Pilgrim::Pelvis Hips;
    for (int I=0;I<2;++I)
    {
        FootState& State=Feet[I];
        auto& P=Legs[I];
        P.Hip=Bones[State.Hip]*Trunk;
        P.Knee=Bones[State.Knee]*P.Hip;
        P.Foot=Bones[State.Ankle]*P.Knee;
        const FVector Ankle=P.Foot.GetTranslation();
        const double Contact=Gait.Support(I==1)*Weight;
        // Keep a planted shoe from drifting laterally as the pelvis twists.
        // Ignore large changes of direction, slides and the swing interval.
        FVector Shift=FVector::ZeroVector;
        if (Contact>.52 && Gait.Move>.5)
        {
            if (!State.Anchored)
            {
                State.Anchor=World.TransformPosition(Ankle);
                State.Anchored=true;
            }
            Shift=World.InverseTransformPosition(State.Anchor)-Ankle;
            Shift.Z=0;
            if (Shift.SizeSquared()>18.*18.)
            {
                State.Anchored=false;
                Shift=FVector::ZeroVector;
            }
            Shift=Shift.GetClampedToMaxSize(5.)*JinCi::Pilgrim::Ease(.52,.95,Contact);
        }
        else State.Anchored=false;

        using namespace JinCi::Pilgrim;
        FVector Normal=Up, ShoeUp=Up;
        double Lift=0;
        bool Supported=false;
        const int Probes=SoleProbes(Contact,Ankle.Z);
        if (Probes)
        {
            // Remove the imported foot joint's bind rotation. The actual
            // shoe turns outwards in the clips and has a pitched swing.
            const FQuat Shoe=(P.Foot.GetRotation()*State.InverseRest).GetNormalized();
            const FVector Forward=Shoe.RotateVector(FVector::ForwardVector).GetSafeNormal2D();
            const FVector Right=FVector::CrossProduct(Up,Forward);
            auto Probe=[&](const FVector& Delta) -> Tread
            {
                const FVector Point=World.TransformPosition(Ankle+Shift+Delta);
                FHitResult Hit;
                if (!Body->GetWorld()->LineTraceSingleByChannel(Hit,Point+Up*42,Point-Up*46,ECC_Visibility,Query)
                    || Hit.bStartPenetrating || Hit.ImpactNormal.Z<=.70) return {};
                const FVector N=World.InverseTransformVectorNoScale(Hit.ImpactNormal);
                return {Hit.ImpactPoint.Z-Point.Z,-FVector::DotProduct(N,Forward)/N.Z,
                        -FVector::DotProduct(N,Right)/N.Z,true};
            };
            if (Probes==2)
            {
                const auto Plane=FitSole(Probe(Forward*HeelX-Up*SoleDepth),Probe(Forward*ToeX-Up*SoleDepth),
                                         Ankle.Z-SoleDepth+90.);
                if (Plane.Valid)
                {
                    Supported=Contact>.95;
                    Lift=Plane.Lift;
                    const FVector N=(Up-Forward*Plane.Along-Right*Plane.Across).GetSafeNormal();
                    Normal=(Up+(N-Up)*Contact).GetSafeNormal();
                    ShoeUp=(Up+(Shoe.RotateVector(Up)-Up)*Contact).GetSafeNormal();
                }
            }
            else
            {
                // Keep the authored toe roll during swing. Only correct the
                // clearance of its leading edge, without flattening the boot.
                const auto Toe=Probe(Shoe.RotateVector(FVector(ToeX,0,-SoleDepth)));
                if (Toe.Hit) Lift=Toe.Z;
            }
        }
        const double Height=State.Plant.Step(World.TransformPosition(Ankle).Z,Lift,Supported,Dt,Contact,Weight);
        State.Normal=(Normal+(State.Normal-Normal)*FMath::Exp(-34.*Dt)).GetSafeNormal();
        P.Target=Ankle+Shift+Up*Height;
        P.Tilt=FQuat::FindBetweenNormals(ShoeUp,State.Normal);
        // Near full extension, share any remaining reach error with the
        // pelvis rather than scaling either leg bone to get to the floor.
        const FVector ToSole=P.Target-P.Hip.GetTranslation();
        const double Length=(P.Hip.GetLocation()-P.Knee.GetLocation()).Size()+
                            (P.Knee.GetLocation()-Ankle).Size();
        Hips.Include(Height,Contact,ToSole.Z,ToSole.SizeSquared2D(),Length);
    }
    const FVector Sink=Up*Hips.Sink(Gait.Compression);
    Bones[Waist].AddToTranslation(Root.InverseTransformVector(Sink));
    for (int I=0;I<2;++I)
    {
        const auto& State=Feet[I];
        const auto& P=Legs[I];
        const FVector H=P.Hip.GetTranslation(), K=P.Knee.GetTranslation(), A=P.Foot.GetTranslation();
        if (Sink.IsNearlyZero(.01) && (P.Target-A).IsNearlyZero(.01) && P.Tilt.IsIdentity(.00001)) continue;
        const FVector D=P.Target-H-Sink;
        const FVector Axis=D.GetSafeNormal();
        const auto Arc=JinCi::Pilgrim::Knee((K-H).Size(),(A-K).Size(),D.Size());
        FVector Bend=FVector::VectorPlaneProject(K-H,(A-H).GetSafeNormal());
        if (Bend.SizeSquared()<.25 || Bend.X<0) Bend=FVector::ForwardVector;
        Bend=FVector::VectorPlaneProject(Bend,Axis).GetSafeNormal();
        const FVector Upper=Axis*Arc.Along+Bend*Arc.Bend;
        const FVector Lower=Axis*Arc.Reach-Upper;
        const FQuat Hip=FQuat::FindBetweenNormals((K-H).GetSafeNormal(),Upper.GetSafeNormal())*P.Hip.GetRotation();
        const FQuat Shin=FQuat::FindBetweenNormals((A-K).GetSafeNormal(),Lower.GetSafeNormal())*P.Knee.GetRotation();
        const FQuat Shoe=P.Tilt*P.Foot.GetRotation();
        Bones[State.Hip].SetRotation((Trunk.GetRotation().Inverse()*Hip).GetNormalized());
        Bones[State.Knee].SetRotation((Hip.Inverse()*Shin).GetNormalized());
        Bones[State.Ankle].SetRotation((Shin.Inverse()*Shoe).GetNormalized());
    }
}

void FPilgrimVisual::Animate(float Dt,float Speed,bool Airborne,float Dodge,float Seal,
                             float Guard,float Hit,float Drink)
{
    using namespace ShenTing;
    using JinCi::Pilgrim::Ease;
    if (Dt<=0 || !Body || !Body->GetWorld() || Body->BoneSpaceTransforms.Num()!=21) return;
    if (Waist==INDEX_NONE && !BindPose()) return;
    const auto& Skeleton=Body->GetSkinnedAsset()->GetRefSkeleton();
    const auto& Ref=Skeleton.GetRefBonePose();
    auto& Bones=Body->BoneSpaceTransforms;
    const FVector Position=Body->GetComponentLocation();
    const double Yaw=Body->GetComponentRotation().Yaw;
    const double Vertical=Body->GetOwner()->GetVelocity().Z;
    const FVector Delta=Position-Previous;
    const double Distance=Delta.Size2D();
    const bool Warp=!Tracking || Dt>.25f || Distance>60.+1100.*Dt || FMath::Abs(Delta.Z)>115.+3000.*Dt;
    const double Turning=Warp ? 0. : FMath::FindDeltaAngleDegrees(LastYaw,Yaw)/Dt;
    Previous=Position;
    LastYaw=Yaw;
    Tracking=true;
    if (Warp)
    {
        Gait={};
        JumpPhase=0;
        LastAction=ReleaseAction=-1;
        LastWeight=ReleaseWeight=0;
    }
    if (Warp || Airborne)
    {
        for (auto& State : Feet)
        {
            State.Normal=FVector::UpVector;
            State.Plant={};
            State.Anchored=false;
        }
    }
    const double Step=FMath::Min(.1,double(Dt));
    const bool Takeoff=Airborne && !Gait.WasFlying;
    const double Travel=Warp || Dodge>=0 ? 0. : Distance;
    const double Velocity=Warp || Airborne ? Speed : Travel/Dt;
    Gait.Step(Step,Travel,Velocity,Airborne,Vertical,Turning);
    Breath=FMath::Frac(Breath+Step/3.);
    Expression.Step(Step,Seal,Guard,Hit,Drink);
    ApplyExpression();
    if (Takeoff) JumpPhase=0;
    if (Airborne)
    {
        // The middle pose is held during a long gust. On descent, unfold
        // the legs according to the actual remaining distance to the floor.
        double Goal=.5;
        if (Vertical<0)
        {
            FHitResult Floor;
            const FVector Sole=Position-FVector(0,0,90);
            if (Body->GetWorld()->LineTraceSingleByChannel(Floor,Sole+FVector(0,0,9),Sole-FVector(0,0,430),
                ECC_Visibility,FCollisionQueryParams(NAME_None,false,Body->GetOwner())) && Floor.ImpactNormal.Z>.70)
            {
                const double Height=FMath::Max(0.,Sole.Z-Floor.ImpactPoint.Z);
                const double Gravity=FMath::Max(1.,-double(Body->GetWorld()->GetGravityZ()));
                const double Remaining=JinCi::Pilgrim::Touchdown(Height,-Vertical,Gravity);
                Goal=1.-.5*Ease(0,.36,Remaining);
            }
        }
        JumpPhase=FMath::Min(Goal,JumpPhase+Step*(Goal>.5 ? 3.5 : 1.58));
    }

    auto Mix=[&](int32 Id,double Phase,double Alpha)
    {
        if (Alpha<=.0001 || Id<0) return;
        const UAnimSequence* Sequence=Sequences[Id].Get();
        const FAnimExtractContext Context(double(Sequence->GetPlayLength())*FMath::Clamp(Phase,0.,1.));
        const bool MovingCast=(Id==SealCast || Id==Echo) && Gait.Move>.01;
        for (int32 I=0;I<Ref.Num();++I)
        {
            // Keep the locomotion leg chain during moving casts, leaving
            // shoulder, arm, head and hand timing on the gameplay clock.
            const bool Lower=MovingCast && (I==Waist || I==Feet[0].Hip || I==Feet[1].Hip ||
                I==Feet[0].Knee || I==Feet[1].Knee || I==Feet[0].Ankle || I==Feet[1].Ankle);
            FTransform Sample=Ref[I];
            Sequence->GetBoneTransform(Sample,FSkeletonPoseBoneIndex(I),Context,false);
            const double Blend=Lower ? Alpha*(1.-Gait.Move) : Alpha;
            if (Blend>=.9999) Bones[I]=Sample;
            else Bones[I].BlendWith(Sample,Blend);
        }
    };
    if (Gait.Move<.9999) Mix(Idle,Breath,1);
    if (Gait.Run<.9999) Mix(Walk,Gait.Phase,Gait.Move);
    Mix(Run,Gait.Phase,Gait.Run);
    Mix(Jump,JumpPhase,Gait.Air);

    int32 Active=-1;
    double Phase=0;
    auto Select=[&](Clip Id,float P){ if (P>=0) { Active=Id; Phase=P; } };
    Select(DodgeStep,Dodge);
    Select(SealCast,Seal);
    Select(Echo,Guard);
    Select(Sip,Drink);
    Select(Recoil,Hit);
    if (Active!=LastAction && LastWeight>.015)
    {
        ReleaseAction=LastAction;
        ReleasePhase=LastPhase;
        ReleaseWeight=LastWeight;
    }
    ReleaseWeight*=FMath::Exp(-34.*Step);
    if (ReleaseWeight>.005) Mix(ReleaseAction,ReleasePhase,ReleaseWeight);
    LastWeight=Ease(0,.12,Phase)*(1.-Ease(.77,1.,Phase));
    LastAction=Active;
    LastPhase=Phase;
    Mix(Active,Phase,LastWeight);

    if (!Airborne) FitFeet(Step,Dodge>=0 ? .18 : 1.);
    // Transform the secondary motion into the parent frame before applying
    // it. Imported scarf joints have different local axes at every link.
    const FTransform WaistPose=Bones[Waist]*Bones[Skeleton.GetParentIndex(Waist)];
    auto Sway=[&](int32 Id,const FTransform& Parent,double Pitch,double YawDelta,double Roll)
    {
        const FQuat Frame=Parent.GetRotation();
        const FQuat Local=Frame.Inverse()*FRotator(Pitch,YawDelta,Roll).Quaternion()*Frame;
        Bones[Id].SetRotation((Local*Bones[Id].GetRotation()).GetNormalized());
        return Bones[Id]*Parent;
    };
    const FTransform ChestPose=Sway(Chest,WaistPose,-6.*Gait.Compression,0,0);
    const FTransform Back=Bones[Spine]*ChestPose;
    const double Drag=Gait.Trail.Angle-Gait.Speed/600.;
    const double Lag=Gait.Tail.Angle-Gait.Trail.Angle;
    const double Swing=Gait.Turn.Angle, Tip=Gait.Twist.Angle;
    const double Flutter=FMath::Sin(4.*UE_DOUBLE_PI*Breath)*(.5+Gait.Tail.Angle);
    const FTransform Scarf=Sway(Cloth[0],Back,-2.*Drag,-4.*Swing,1.6*Swing);
    const FTransform Ribbon=Sway(Cloth[1],Scarf,-7.*Drag-2.*Gait.Compression,-7.*Swing,3.*Swing);
    Sway(Cloth[2],Ribbon,-8.*Lag+Flutter,-9.*Tip,5.*Tip);
    if (WearingCloak())
    {
        Scales[0]->SetRelativeTransform(FTransform(FVector(-13,6,51))*SpineRest.Inverse()*Back);
        const double Slide=Dodge<0 ? 0. : FMath::Sin(Dodge*UE_DOUBLE_PI);
        const double Hurt=Hit<0 ? 0. : Ease(0,.13,Hit)*(1.-Ease(.25,1.,Hit));
        const double Wind=FMath::Max3(Gait.Trail.Angle,Gait.Air,Slide);
        Scales[1]->SetRelativeRotation(FRotator(-2-10*Wind-16*Hurt,-4*Swing,3*Swing));
        Scales[2]->SetRelativeRotation(FRotator(-2-8*Gait.Tail.Angle-8*Hurt-3*Slide-1.8*Flutter,-6*Tip,4*Tip));
    }
    Body->MarkRefreshTransformDirty();
}
