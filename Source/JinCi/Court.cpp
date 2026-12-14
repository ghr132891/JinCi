#include "Court.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "UnrealClient.h"
#include "Misc/Paths.h"

using namespace JinCi;

namespace Court
{
const FVector Wind(-3210,-910,150), South(300,-3500,900), North(300,3500,900);
const FVector Vent(0,2180,0), Pillar(3510,2330,1400), Wedge(0,-4970,-700), Altar(4750,0,230);
constexpr float Duration = 3.5f;
const FVector Guardian[2]={{90,3400,900},{510,3400,900}};
const FVector Columns[4]={{-500,-5030,-700},{0,-5530,-700},{500,-5030,-700},{0,-4530,-700}};
const TCHAR* const Side[4]={TEXT("东"),TEXT("南"),TEXT("西"),TEXT("北")};
const TCHAR* const Facing[4]={TEXT("北"),TEXT("东"),TEXT("南"),TEXT("西")};
const TCHAR* const Clue[4]={TEXT("东首望北钟"),TEXT("南首与东首相背"),TEXT("西首随南首，右转一刻"),TEXT("北首向东镜")};
}
using namespace Court;

AJinCiMode::AJinCiMode()
{
    DefaultPawnClass = ACourtRunner::StaticClass();
    HUDClass = ACourtHUD::StaticClass();
}

ACourtRunner::ACourtRunner()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(35,90);
    bUseControllerRotationYaw = false;
    UCharacterMovementComponent* Move = GetCharacterMovement();
    Move->bOrientRotationToMovement = true;
    Move->RotationRate = FRotator(0,640,0);
    Move->MaxWalkSpeed = 600;
    Move->AirControl = .35f;
    Move->JumpZVelocity = 500;
    Move->MaxStepHeight = 45;
    Move->SetWalkableFloorAngle(44.76f);
    auto* Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
    Boom->SetupAttachment(RootComponent);
    Boom->TargetArmLength = 400;
    Boom->TargetOffset = FVector(0,0,102);
    Boom->SocketOffset = FVector(0,84,0);
    Boom->bUsePawnControlRotation = true;
    Boom->bDoCollisionTest = true;
    auto* Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
    Eye->SetupAttachment(Boom, USpringArmComponent::SocketName);
    Eye->FieldOfView = 90;
    Eye->AspectRatio = 1.7f;

    Visual.Create(this);
    RitualPieces();
}

void ACourtRunner::BeginPlay()
{
    Super::BeginPlay();
    for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag("Water") || It->ActorHasTag("Door") || It->ActorHasTag("Crosswalk") || It->ActorHasTag("Vent"))
            Linked.Add(*It);
        // Replace only the six sets of floating debug cubes. Preserve the ground
        // discs and the original map, including all of the vent's progress tags.
        auto* Part=It->GetStaticMeshComponent();
        if (!Part->GetStaticMesh() || Part->GetStaticMesh()->GetPathName()!=TEXT("/Engine/BasicShapes/Cube.Cube")) continue;
        const auto At=It->GetActorLocation();
        for (const auto& Center : {Wind,South,North,Vent,Wedge,Pillar})
            if (FVector::Dist2D(At,Center)<1 && At.Z-Center.Z>=79 && At.Z-Center.Z<=209
                && It->GetActorScale3D().Equals(FVector(.38),.001))
                Part->SetVisibility(false);
        // Last whitebox arch was in the middle of the new 16 m shrine.
        if (FMath::Abs(At.Y+5100)<1 && ((FMath::Abs(At.Z+400)<1 &&
            (FMath::Abs(FMath::Abs(At.X)-285)<1 || FMath::Abs(FMath::Abs(At.X)-260)<1))
            || (FMath::Abs(At.Z+105)<1 && FMath::Abs(At.X)<1)))
        {
            It->SetActorHiddenInGame(true);
            It->SetActorEnableCollision(false);
        }
    }
    // Separate blockers are required because character movement ignores its own components.
    for (int I=0; I<6; ++I)
    {
        auto* Post=GetWorld()->SpawnActor<AActor>();
        auto* Obstacle=NewObject<UCapsuleComponent>(Post);
        Post->SetRootComponent(Obstacle);
        Obstacle->InitCapsuleSize(I<2 ? 35.f : 43.f,86);
        Obstacle->SetCanEverAffectNavigation(false);
        Obstacle->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Obstacle->SetCollisionResponseToAllChannels(ECR_Ignore);
        Obstacle->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Obstacle->SetGenerateOverlapEvents(false);
        Obstacle->CanCharacterStepUpOn=ECB_No;
        Obstacle->RegisterComponent();
        Post->SetActorLocation((I<2 ? Guardian[I] : Columns[I-2])+FVector(0,0,86));
        CollisionPosts.Add(Post);
    }
    UE_LOG(LogTemp, Display, TEXT("JC_READY %d linked pieces"),Linked.Num());
    Sync();
    UpdatePieces();
    if (Controller) Controller->SetControlRotation(FRotator(-10,0,0));
#if !UE_BUILD_SHIPPING
    Testing = FParse::Param(FCommandLine::Get(), TEXT("JinCiTest"));
    SneakTest = Testing && FParse::Param(FCommandLine::Get(), TEXT("JinCiSneak"));
    Capturing = FParse::Param(FCommandLine::Get(), TEXT("JinCiProof"));
#endif
}

void ACourtRunner::EndPlay(const EEndPlayReason::Type Reason)
{
    for (auto Post : CollisionPosts) if (Post.IsValid()) Post->Destroy();
    Super::EndPlay(Reason);
}

void ACourtRunner::Sync()
{
    const auto R = Routes(Progress);
    for (auto Ref : Linked)
    {
        AActor* A = Ref.Get();
        if (!A) continue;
        if (A->ActorHasTag("Water"))
        {
            const float T = FMath::SmoothStep(0.f,Duration,Drain);
            A->SetActorLocation(FVector(0,0,113-955*T));
            A->SetActorEnableCollision(false);
            continue;
        }
        const bool IsVent = A->ActorHasTag("Vent");
        const bool Show = IsVent ? R.UpperVent : A->ActorHasTag("Door") ? !R.MainGate :
                          (R.CrossCourt && (!R.MainGate || HoldCrossing));
        A->SetActorHiddenInGame(!Show);
        A->SetActorEnableCollision(Show && !IsVent);
    }
}

void ACourtRunner::ReturnToStart(bool Reset)
{
    if (Reset)
    {
        Progress = {};
        Bells[0]={};
        Bells[1]={};
        Puzzle={};
        Turning=0;
        HoldCrossing=false;
        Drain = 0;
        Won = false;
        Sync();
    }
    Spirit={};
    Spirit.Invulnerable=1;
    for (Bell& B : Bells) B.ResetEncounter();
    WaveGap=FlashFor=MessageFor=0;
    Locked=-1;
    Reading=Quiet=Measuring=false;
    InGust = false;
    Wet = 0;
    GetCharacterMovement()->StopMovementImmediately();
    const bool Mid = Progress.Phase==PondPhase::CrossingOpen;
    SetActorLocationAndRotation(Mid ? South+FVector(0,0,100) : FVector(-4200,0,520),
        FRotator(0,Mid ? 90 : 0,0),false,nullptr,ETeleportType::TeleportPhysics);
    Controller->SetControlRotation(FRotator(-14,Mid ? 90 : 0,0));
    UE_LOG(LogTemp,Display,TEXT("JC_RETURN phase=%d"),int32(Progress.Phase));
}

ACourtRunner::Action ACourtRunner::Nearby() const
{
    if (InGust || !Spirit.Ready() || Reading || Measuring || !GetCharacterMovement()->IsMovingOnGround()) return Action::None;
    if (QuietBell()>=0) return Action::Unbind;
    const FVector Feet = GetActorLocation()-FVector(0,0,90);
    auto Near = [Feet](FVector At) { return FVector::Dist2D(Feet,At)<240 && FMath::Abs(Feet.Z-At.Z)<120; };
    if (Near(Wind)) return Action::Lift;
    if (Near(South) && Progress.Phase==PondPhase::Flooded) return Action::Switch;
    if (Near(North) && Progress.Phase==PondPhase::CrossingOpen && !Remaining()) return Action::Lower;
    if (Routes(Progress).MainGate)
    {
        if (Near(Vent)) return Action::Up;
        if (!Puzzle.Aligned() && NearHead()>=0 && Turning<=0) return Action::Rotate;
        if (Near(Wedge) && Puzzle.Aligned() && !Progress.HasWedge && Turning<=0)
            return Puzzle.Solved() ? Action::Wedge : Action::Cups;
        if (Near(Pillar) && !Progress.PillarReady) return Action::Pillar;
        if (Near(Altar) && !Won) return Action::Enter;
    }
    return Action::None;
}

void ACourtRunner::Gust(FVector Dest, float Seconds)
{
    FVector VelocityNeeded = (Dest+FVector(0,0,100)-GetActorLocation())/Seconds;
    VelocityNeeded.Z -= GetCharacterMovement()->GetGravityZ()*Seconds*.5;
    InGust = true;
    Locked=-1;
    Controller->SetControlRotation(FRotator(-16,VelocityNeeded.Rotation().Yaw,0));
    LaunchCharacter(VelocityNeeded,true,true);
}

void ACourtRunner::Landed(const FHitResult& Hit)
{
    Super::Landed(Hit);
    if (InGust)
    {
        InGust = false;
        GetCharacterMovement()->StopMovementImmediately();
        Controller->SetControlRotation(FRotator(-10,0,0));
    }
}

void ACourtRunner::Use()
{
    const Action Act = Nearby();
    switch (Act)
    {
    case Action::Lift: Gust({-3300,-3150,900},2.25f); break;
    case Action::Switch:
        Apply(Progress,PondAction::SouthMechanism);
        Controller->SetControlRotation(FRotator(-12,90,0));
        break;
    case Action::Lower:
        Apply(Progress,PondAction::NorthWinch);
        Controller->SetControlRotation(FRotator(-24,-90,0));
        break;
    case Action::Up: Gust({2200,2350,1400},2.65f); break;
    case Action::Unbind:
        Bells[QuietBell()].Clean(100);
        Flash(TEXT("铜铃归静  ·  已解缚"));
        break;
    case Action::Rotate:
        TurningIndex=NearHead();
        if (Puzzle.Turn(TurningIndex))
        {
            Turning=.28f;
            if (Puzzle.Aligned()) Flash(TEXT("四首归流  ·  前往中央祭坛"),2);
        }
        break;
    case Action::Cups: Measuring=true; GetCharacterMovement()->StopMovementImmediately(); break;
    case Action::Wedge: Apply(Progress,PondAction::CollectWedge); Flash(TEXT("取得镇水铜楔  ·  原路返回桥心")); break;
    case Action::Pillar: Apply(Progress,PondAction::ArmPillar); Flash(TEXT("主柱就绪  ·  回桥入殿")); break;
    case Action::Enter: Won=true; break;
    default: return;
    }
    Sync();
    UE_LOG(LogTemp,Display,TEXT("JC_USE action=%d phase=%d pos=%s"), int32(Act),int32(Progress.Phase),*GetActorLocation().ToString());
}

FString ACourtRunner::Prompt() const
{
    if (Wet>0) return FString::Printf(TEXT("深水  ·  %.1f s"), FMath::Max(0.f,3.f-Wet));
    switch (Nearby())
    {
    case Action::Rotate:
    {
        const int I=NearHead();
        return FString::Printf(TEXT("E    转动%s柱    /    朝%s"), Side[I], Facing[Puzzle.Faces[I]]);
    }
    case Action::Unbind: return TEXT("E    解开阵卫封结");
    case Action::Cups: return TEXT("E    双杯引水");
    case Action::Lift: return TEXT("E    乘风上廊");
    case Action::Switch: return TEXT("E    开启南侧机关");
    case Action::Lower: return TEXT("E    转动绞盘");
    case Action::Up: return TEXT("E    乘风登上三层");
    case Action::Wedge: return TEXT("E    取镇水铜楔");
    case Action::Pillar: return TEXT("E    布置盘龙柱");
    case Action::Enter: return TEXT("E    确认抵达正殿");
    default: return {};
    }
}

FVector ACourtRunner::Target() const
{
    switch (Progress.Phase)
    {
    case PondPhase::Flooded: return GetActorLocation().Z>800 ? South : Wind;
    case PondPhase::CrossingOpen: return North;
    default: return Altar;
    }
}

FString ACourtRunner::Objective() const
{
    if (Won) return TEXT("抵达正殿   /   核心段完成");
    switch (Progress.Phase)
    {
    case PondPhase::Flooded:
        return Target()==Wind ? TEXT("从左侧青色风场上廊") : TEXT("沿屋面助跑跳跃，启动南机关");
    case PondPhase::CrossingOpen:
        if (!Remaining()) return TEXT("靠近钟楼绞盘放水");
        return FString::Printf(TEXT("北钟楼  ·  解开两座阵卫    %d / 2"),2-Remaining());
    case PondPhase::Draining: return TEXT("飞梁出水");
    default:
        if (GetActorLocation().Z<-200)
        {
            if (Progress.HasWedge) return TEXT("原路折返桥心");
            if (!Puzzle.Aligned()) return TEXT("依壁画转动四尊兽首");
            return Puzzle.Solved() ? TEXT("在祭坛取镇水铜楔") : TEXT("到中央祭坛引水");
        }
        if (GetActorLocation().Z>1390) return Progress.PillarReady ? TEXT("从平台返回桥面") : TEXT("在平台尽头布置盘龙柱");
        return TEXT("过桥入殿   /   左下水宫   /   右乘风");
    }
}

// World-space components owned by this single-player pawn. Absolute transforms
// let the same gameplay objects work in all four art variants without map edits.
void ACourtRunner::RitualPieces()
{
    auto Part=[&](const TCHAR* Label)
    {
        FString Stem=FString(TEXT("SM_"))+Label;
        auto* Mesh=CreateDefaultSubobject<UStaticMeshComponent>(
            FName(*FString::Printf(TEXT("Ritual_%d"),Pieces.Num())));
        Pieces.Add(Mesh);
        Mesh->SetupAttachment(RootComponent);
        Mesh->SetAbsolute(true,true,true);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetVisibility(false);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCastShadow(Stem!=TEXT("SM_Tide") && Stem!=TEXT("SM_Halo"));
        if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim"))) return;
        ConstructorHelpers::FObjectFinder<UStaticMesh> Found(*(TEXT("/Game/Pilgrim/")+Stem+TEXT(".")+Stem));
        Mesh->SetStaticMesh(Found.Object);
    };
    for (int I=0;I<2;I++) { Part(TEXT("BellWarden")); Part(TEXT("Halo")); Part(TEXT("Halo")); }
    for (int I=0;I<4;I++) { Part(TEXT("SealPlinth")); Part(TEXT("BeastHead")); }
    Part(TEXT("Tide"));
    Part(TEXT("Tide"));
    Part(TEXT("Halo"));
    for (int I=0;I<2;I++)
    {
        Part(TEXT("Tide"));
        Part(TEXT("Tide"));
    }
    for (int I=0;I<3;I++)
    {
        Part(TEXT("SealPlinth"));
        Part(TEXT("Halo"));
        Part(TEXT("Tide"));
    }
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Cinnabar(TEXT("/Game/Blockout/MI_Red"));
    for (int I : {1,4}) Pieces[I]->SetMaterial(0,Cinnabar.Object);
}

void ACourtRunner::UpdatePieces()
{
    auto Place=[&](int Id,bool Show,FVector At,double Yaw=0,double Scale=1,double Pitch=0)
    {
        auto* Part=Pieces[Id].Get();
        if (Show) Part->SetWorldTransform(FTransform(FRotator(Pitch,Yaw,0),At,FVector(Scale)));
        if (Show!=Part->IsVisible()) Part->SetVisibility(Show);
    };
    for (int I=0;I<2;++I)
    {
        const auto& B=Bells[I];
        const bool Visible=Progress.Phase==PondPhase::CrossingOpen && !B.Cleared();
        const auto Base=Guardian[I];
        Place(3*I,Visible,Base+FVector(0,0,118+7*FMath::Sin(3*Time+I)),-90);
        Place(3*I+1,Visible && B.Warning>0, Base+FVector(0,0,21),0,3.2);
        Place(3*I+2,Visible && B.Warning>0, Base+FVector(0,0,24),0,.25+2.95*B.Warning/1.20);
    }
    const bool Low=Routes(Progress).MainGate;
    for (int I=0;I<4;++I)
    {
        const float T=I==TurningIndex ? FMath::SmoothStep(0.f,.28f,Turning) : 0;
        Place(6+2*I,Low,Columns[I]);
        Place(7+2*I,Low,Columns[I]+FVector(0,0,102),90*(1+Puzzle.Faces[I]-T));
    }
    Place(14,FlashFor>0,EffectLocation,0,.24+(.36-FlashFor)*3,90);
    const bool Cast=Spirit.Motion==MoveKind::Seal || Spirit.Motion==MoveKind::Echo;
    const float Pct=Cast ? Spirit.Phase(Spirit.Motion) : 0;
    Place(15,Cast,GetActorLocation()+GetActorForwardVector()*(40+30*Pct)+FVector(0,0,27),GetActorRotation().Yaw,
          .11+.65*FMath::Sin(PI*Pct),90);
    for (int I=0;I<2;I++)
    {
        const FVector Source=I==0 ? Wind : Vent;
        for (int J=0;J<2;J++)
        {
            const float T=FMath::Frac(Time*.53f+.5f*J);
            Place(17+2*I+J,!I || Low,Source+FVector(0,0,26+T*158),Time*60,.45+.82*(1-T));
        }
    }
    for (int I=0;I<3;I++)
    {
        const auto Base=I==0 ? South : I==1 ? North : Pillar;
        const bool Open=I==0 ? Progress.Phase!=PondPhase::Flooded :
            I==1 ? Progress.Phase==PondPhase::Draining || Low : Progress.PillarReady;
        Place(21+3*I,true,Base+FVector(0,0,10),0,.74);
        Place(22+3*I,!Open,Base+FVector(0,0,87),Time*25,.56);
        Place(23+3*I,Open,Base+FVector(0,0,87),-Time*25,.57);
    }
    for (int I=0;I<CollisionPosts.Num();I++)
    {
        const bool Active=I<2 ? Progress.Phase==PondPhase::CrossingOpen && !Bells[I].Cleared() : Low;
        if (auto* Post=CollisionPosts[I].Get(); Post && Post->GetActorEnableCollision()!=Active)
            Post->SetActorEnableCollision(Active);
    }
    Place(16,Low && Puzzle.Aligned() && !Progress.HasWedge,Wedge+FVector(0,0,30),0,1.37+.09*FMath::Sin(3*Time));
}

void ACourtRunner::Flash(const FString& Message,float Seconds)
{
    Notice=Message;
    MessageFor=Seconds;
}

bool ACourtRunner::CanSee(int Id,float Range,float Height) const
{
    if (Id<0 || Id>=2 || Progress.Phase!=PondPhase::CrossingOpen || Bells[Id].Cleared()) return false;
    const auto At=GetActorLocation();
    if (FVector::Dist2D(At,Guardian[Id])>Range || FMath::Abs(At.Z-90-Guardian[Id].Z)>Height) return false;
    return !GetWorld()->LineTraceTestByChannel(At+FVector(0,0,30),Guardian[Id]+FVector(0,0,110),
        ECC_Visibility,FCollisionQueryParams(NAME_None,false,this));
}

int ACourtRunner::ChooseBell(float Range) const
{
    if (Locked>=0) return CanSee(Locked,Range) ? Locked : -1;
    const auto Forward=GetControlRotation().Vector().GetSafeNormal2D();
    double Best=-1;
    int Id=-1;
    for (int I=0;I<2;++I)
    {
        if (!CanSee(I,Range)) continue;
        const auto Delta=Guardian[I]-GetActorLocation();
        const double Angle=FVector::DotProduct(Forward,Delta.GetSafeNormal2D());
        const double Score=Angle-.28*Delta.Size2D()/Range;
        if (Angle>0 && Score>Best) { Best=Score; Id=I; }
    }
    return Id;
}

int ACourtRunner::QuietBell() const
{
    if (Quiet)
        for (int I=0;I<2;++I)
            if (CanSee(I,175,110) && Bells[I].Warning<=0 && GetActorLocation().Y>Guardian[I].Y) return I;
    return -1;
}

int ACourtRunner::NearHead() const
{
    const auto At=GetActorLocation();
    for (int I=0;I<4;++I)
        if (FMath::Abs(At.Z-90-Columns[I].Z)<110 && FVector::Dist2D(At,Columns[I])<180) return I;
    return -1;
}

void ACourtRunner::Pour(int Key)
{
    if (!Measuring) return;
    if (!Puzzle.Pour(Key)) { Flash(TEXT("杯量未变")); return; }
    if (Puzzle.Solved())
    {
        Measuring=false;
        Flash(TEXT("双杯归衡  ·  铜楔已显现"));
    }
}

void ACourtRunner::BeginMotion(MoveKind K,FVector Heading)
{
    if (!Spirit.Ready() || InGust || Wet>0 || !GetCharacterMovement()->IsMovingOnGround()) return;
    const int Aim=K==MoveKind::Seal ? ChooseBell(460) : -1;
    if (!Spirit.Start(K,Aim))
    {
        Flash(K==MoveKind::Drink ? TEXT("泉囊已空，或生命已满") : TEXT("气力不足"),.8f);
        return;
    }
    if (K==MoveKind::Dodge)
        DodgeDirection=Heading.IsNearlyZero() ? GetActorForwardVector() : Heading.GetSafeNormal2D();
    if (Aim>=0) SetActorRotation(FRotator(0,(Guardian[Aim]-GetActorLocation()).Rotation().Yaw,0));
    UE_LOG(LogTemp,Display,TEXT("JC_MOTION %d aim=%d"),int(K),Aim);
}

void ACourtRunner::Advance(float Dt)
{
    Time+=Dt;
    auto Reduce=[Dt](float& Clock){ Clock=FMath::Max(0.f,Clock-Dt); };
    Reduce(FlashFor); Reduce(Turning); Reduce(WaveGap);
    const auto Pos=GetActorLocation();
    const bool InPond=FMath::Abs(Pos.X)<3000 && FMath::Abs(Pos.Y)<3000;
    Wet=InPond && Pos.Z<210 && !Routes(Progress).MainGate ? Wet+Dt : 0;
    if (IsDeepWaterFatal(Progress,int32(Wet*1000)) || Pos.Z<-1750)
    {
        ReturnToStart(false);
        Flash(TEXT("水声渐远  ·  回到安全处"));
        return;
    }
    // The bridge is 510 x 6000 at z=900. Keep the deck through a jump
    // and retract it only when the 35 cm capsule has cleared the edges.
    const bool AboveDeck=FMath::Abs(Pos.X-300)<290 && FMath::Abs(Pos.Y)<3035 && Pos.Z>880;
    if (HoldCrossing && !AboveDeck)
    {
        HoldCrossing=false;
        Sync();
        UE_LOG(LogTemp,Display,TEXT("JC_BRIDGE retracted after exit"));
    }
    if (Progress.Phase==PondPhase::Draining)
    {
        Drain=FMath::Min(Duration,Drain+Dt);
        if (Drain>=Duration)
        {
            HoldCrossing=AboveDeck;
            Apply(Progress,PondAction::FinishDrain);
            Wet=0;
            UE_LOG(LogTemp,Display,TEXT("JC_DRAINED"));
        }
        Sync();
    }
    auto* Move=GetCharacterMovement();
    const bool Sliding=Spirit.Motion==MoveKind::Dodge && Move->IsMovingOnGround();
    Move->MaxWalkSpeed=Sliding ? 890 : (Wet>0 || Quiet) ? 240 : (InPond && Pos.Z<-550 ? 420 : 600);
    if (Sliding)
    {
        Move->Velocity=DodgeDirection*890;
        AddMovementInput(DodgeDirection);
    }
    if (Spirit.Step(Dt) && CanSee(Spirit.Aim,460))
    {
        auto& B=Bells[Spirit.Aim];
        B.Clean(25);
        FlashFor=.36f;
        EffectLocation=Guardian[Spirit.Aim]+FVector(0,0,118);
        if (B.Cleared()) Flash(TEXT("阵卫归静"));
        UE_LOG(LogTemp,Display,TEXT("JC_SEAL bell=%d mist=%d"),Spirit.Aim,B.Mist);
    }
    if (Sliding && Spirit.Ready()) Move->StopMovementImmediately();
    for (int I=0;I<2;++I)
    {
        auto& B=Bells[I];
        if (B.Cleared()) continue;
        const bool Close=CanSee(I,320,110);
        Reduce(B.Recover);
        if (B.Warning>0)
        {
            Reduce(B.Warning);
            if (B.Warning>0) continue;
            B.Recover=1.5f;
            const auto Result=Spirit.Wave(B,Close);
            UE_LOG(LogTemp,Display,TEXT("JC_WAVE bell=%d result=%d life=%d mist=%d"),I,int(Result),Spirit.Life,B.Mist);
            if (Result==WaveResult::Reflected)
            {
                Flash(TEXT("回响  ·  反冲成功"),.9f);
                FlashFor=.36f;
                EffectLocation=Guardian[I]+FVector(0,0,118);
            }
            else if (Result==WaveResult::Evaded) Flash(TEXT("避开钟波"),.7f);
            else if (Result==WaveResult::Hurt) Flash(TEXT("钟波    −20"),.8f);
            if (!Spirit.Life)
            {
                ReturnToStart(false);
                Flash(TEXT("退回南台  ·  已解开的阵卫保持归静"));
                return;
            }
        }
        else if (Close && !WaveGap && !B.Recover && (!Quiet || Pos.Y<=Guardian[I].Y))
        {
            B.Warning=1.20f;
            WaveGap=.81f;
        }
    }
    if (Locked>=0 && !CanSee(Locked,850)) Locked=-1;
}

void ACourtRunner::Controls(APlayerController& PC,float Dt)
{
    auto Tap=[&](FKey K){ return PC.WasInputKeyJustPressed(K); };
    if (Measuring)
    {
        if (Tap(EKeys::E) || Tap(EKeys::Tab)) { Measuring=false; return; }
        const FKey Keys[]={EKeys::Zero,EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six};
        for (int I=0;I<7;++I) if (Tap(Keys[I])) { Pour(I); break; }
        return;
    }
    if (Tap(EKeys::Tab) && !InGust && GetCharacterMovement()->IsMovingOnGround() && !Wet)
    {
        Reading=!Reading;
        GetCharacterMovement()->StopMovementImmediately();
        return;
    }
    if (Reading) return;
    if (Tap(EKeys::P)) { ReturnToStart(true); return; }
    if (Tap(EKeys::R)) { ReturnToStart(false); return; }
    if (InGust) return;
    Quiet=PC.IsInputKeyDown(EKeys::LeftControl) || PC.IsInputKeyDown(EKeys::RightControl);
    if (Tap(EKeys::F))
    {
        Locked=Locked>=0 ? -1 : ChooseBell(850);
        if (Locked<0) Flash(TEXT("自由视角"),.65f);
    }
    if (Locked>=0 && (Tap(EKeys::MouseScrollUp) || Tap(EKeys::MouseScrollDown)) && CanSee(1-Locked,850))
        Locked=1-Locked;
    float X,Y;
    PC.GetInputMouseDelta(X,Y);
    FRotator Look=PC.GetControlRotation();
    if (Locked>=0)
    {
        const auto Aim=Guardian[Locked]-GetActorLocation();
        Look=FMath::RInterpTo(Look,FRotator(-13,Aim.Rotation().Yaw,0),Dt,10.f);
    }
    else
    {
        Look.Yaw+=X*.17f;
        Look.Pitch=FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch)+Y*.17f,-68.f,55.f);
    }
    PC.SetControlRotation(Look);
    const auto Basis=FRotationMatrix(FRotator(0,Look.Yaw,0));
    const FVector Heading=Basis.GetUnitAxis(EAxis::X)*(int(PC.IsInputKeyDown(EKeys::W))-int(PC.IsInputKeyDown(EKeys::S)))
        +Basis.GetUnitAxis(EAxis::Y)*(int(PC.IsInputKeyDown(EKeys::D))-int(PC.IsInputKeyDown(EKeys::A)));
    if (Tap(EKeys::LeftShift) || Tap(EKeys::RightShift)) BeginMotion(MoveKind::Dodge,Heading);
    else if (Tap(EKeys::RightMouseButton)) BeginMotion(MoveKind::Echo,Heading);
    else if (Tap(EKeys::LeftMouseButton)) BeginMotion(MoveKind::Seal,Heading);
    else if (Tap(EKeys::One)) BeginMotion(MoveKind::Drink,Heading);
    else if (Tap(EKeys::E)) Use();
    else if (Tap(EKeys::SpaceBar) && Spirit.Ready()) Jump();
    if (PC.WasInputKeyJustReleased(EKeys::SpaceBar)) StopJumping();
    if (!InGust && !Measuring && Spirit.Motion!=MoveKind::Dodge && Spirit.Motion!=MoveKind::Drink && Spirit.Recoil<=0)
        AddMovementInput(Heading.GetSafeNormal2D());
}

void ACourtRunner::Pose(float Dt)
{
    Visual.Animate(Dt,GetVelocity().Size2D(),GetCharacterMovement()->IsFalling(),
        Spirit.Phase(MoveKind::Dodge),Spirit.Phase(MoveKind::Seal),Spirit.Phase(MoveKind::Echo),
        Spirit.Recoil>0 ? 1-Spirit.Recoil/.24f : -1);
    UpdatePieces();
}

void ACourtRunner::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC=Cast<APlayerController>(GetController());
    if (!PC) return;
    MessageFor=FMath::Max(0.f,MessageFor-Dt);
    if (!Testing && !Capturing) Controls(*PC,Dt);
    if (!Reading && !Measuring) Advance(Dt);
    if (Testing) Drive(Dt);
    else if (Capturing) TakeProof(Dt);
    Pose(Reading || Measuring ? 0 : Dt);
}

// Fixed-step QA exercises the same movement, prompts, pose and wave clock as play.
void ACourtRunner::Drive(float Dt)
{
    StageTime+=Dt;
    const auto Loc=GetActorLocation();
    auto Next=[&]()
    {
        UE_LOG(LogTemp,Display,TEXT("JC_STEP %d %s"),Stage,*Loc.ToString());
        ++Stage;
        StageTime=0;
    };
    auto Approach=[&](double X,double Y)
    {
        const FVector D(X-Loc.X,Y-Loc.Y,0);
        if (D.Size()<52) return true;
        AddMovementInput(D.GetSafeNormal());
        return false;
    };
    auto Walk=[&](double X,double Y){ if (Approach(X,Y)) Next(); };
    auto Activate=[&](Action Expected){ if (Nearby()==Expected) { Use(); Next(); } };
    auto Fail=[&]()
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL stage=%d input=%d pos=%s life=%d guards=%d nearby=%d"),
               Stage,TestInput,*Loc.ToString(),Spirit.Life,Remaining(),int(Nearby()));
        FPlatformMisc::RequestExit(false);
    };
    if ((Stage>13 && Loc.X<-4000) || StageTime>18) { Fail(); return; }
    switch (Stage)
    {
    case 0:
        if (StageTime>.6f && Linked.Num()==13)
        {
            TArray<UStaticMeshComponent*> Parts;
            GetComponents(Parts);
            int Count=0;
            for (auto* C : Parts) if (C->GetStaticMesh() && C->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Game/Pilgrim/"))) ++Count;
            UE_LOG(LogTemp,Display,TEXT("JC_PARTS %d"),Count);
            if (Count!=14+Pieces.Num() || Pieces.Num()!=30) { Fail(); return; }
            Next();
        }
        break;
    case 1: Walk(-2450,0); break;
    case 2: if (Loc.X<-4000 && Wet==0) Next(); break;
    case 3: Walk(-3290,0); break;
    case 4: Walk(-3210,-910); break;
    case 5: Activate(Action::Lift); break;
    case 6: if (!InGust && Loc.Z>940) Next(); break;
    case 7: Walk(-3300,-3500); break;
    case 8:
        if (Loc.X>-2410 && Loc.X<-2220 && GetCharacterMovement()->IsMovingOnGround()) Jump();
        Walk(300,-3500); break;
    case 9: Activate(Action::Switch); break;
    case 10:
        if (!SneakTest) Walk(300,3300);
        else if (Approach(300,3770) && !Bells[0].Warning && !Bells[1].Warning)
        {
            Quiet=true;
            Next();
        }
        break;
    case 11:
        if (SneakTest)
        {
            if (!Remaining())
            {
                Quiet=false;
                if (Approach(300,3530))
                {
                    if (Spirit.Life!=100) { Fail(); return; }
                    UE_LOG(LogTemp,Display,TEXT("JC_STEALTH two seals removed from behind, life=100"));
                    Activate(Action::Lower);
                }
                return;
            }
            const int I=Bells[0].Cleared() ? 1 : 0;
            if (Approach(Guardian[I].X,3505) && QuietBell()==I && Nearby()==Action::Unbind) Use();
            return;
        }
        if (Remaining() && Nearby()==Action::Lower) { Fail(); return; }
        if (TestInput==0 && Bells[0].Warning>0 && Bells[0].Warning<.11f)
        {
            BeginMotion(MoveKind::Echo,FVector::ZeroVector);
            TestInput=1;
        }
        if (TestInput==1 && Spirit.Ready() && Bells[0].Mist==50 && Spirit.Life==80)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_DUEL echo and hit confirmed"));
            TestInput=2;
        }
        if (TestInput==2 && Spirit.Ready())
        {
            if (Remaining())
            {
                Locked=ChooseBell(850);
                BeginMotion(MoveKind::Seal,FVector::ZeroVector);
            }
            else { TestInput=0; Activate(Action::Lower); }
        }
        break;
    case 12:
        if (SneakTest && (!Routes(Progress).MainGate || StageTime<Duration+.5f))
        {
            Approach(300,1900);
            if (StageTime>Duration+.25f && (!HoldCrossing || Loc.Z<980)) { Fail(); return; }
            break;
        }
        if (Routes(Progress).MainGate)
        {
            if (SneakTest) UE_LOG(LogTemp,Display,TEXT("JC_BRIDGE safe at low water"));
            ReturnToStart(false);
            Next();
        }
        break;
    case 13: Walk(0,0); break;
    case 14: Walk(136,-4900); break;
    case 15:
        {
            constexpr int Sequence[]={0,1,1,2,2,3,3,3};
            constexpr int Solution[]={1,5,4,5,1,5};
            if (TestInput<8)
            {
                const int Index=Sequence[TestInput];
                const auto To=FMath::Lerp(FVector(0,-5030,-700),Columns[Index],.84);
                if (Approach(To.X,To.Y) && Nearby()==Action::Rotate && NearHead()==Index)
                {
                    Use(); ++TestInput;
                }
                return;
            }
            if (!Approach(Wedge.X,Wedge.Y)) return;
            if (Nearby()==Action::Cups) Use();
            if (Measuring && TestInput<14) { Pour(Solution[TestInput-8]); ++TestInput; return; }
            if (TestInput==14 && Puzzle.Solved() && Nearby()==Action::Wedge)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_SHRINE 8 turns, cups %d/%d"),Puzzle.Large,Puzzle.Small);
                Activate(Action::Wedge);
            }
        }
        break;
    case 16:
        if (Loc.Y<-4280) Approach(196,-4180);
        else Walk(0,2180);
        break;
    case 17: Activate(Action::Up); break;
    case 18: if (!InGust && Loc.Z>1450) Next(); break;
    case 19: Walk(3510,2330); break;
    case 20: Activate(Action::Pillar); break;
    case 21: Walk(2070,2340); break;
    case 22: Walk(1450,1030); break;
    case 23: Walk(1450,0); break;
    case 24: Walk(4610,0); break;
    case 25: Activate(Action::Enter); break;
    case 26:
        if (Won && Progress.PillarReady && Progress.HasWedge && !Remaining() && Puzzle.Solved())
        {
            UE_LOG(LogTemp,Display,TEXT("JC_PASS full court traversal"));
            FPlatformMisc::RequestExit(false);
        }
        break;
    }
}

void ACourtRunner::TakeProof(float Dt)
{
    StageTime+=Dt;
    const float Wait=Stage==0 ? 6.f : Stage==5 ? 2.6f : Stage==9 ? .93f : Stage==10 ? .19f : 1.5f;
    if (StageTime<Wait) return;
    StageTime=0;
    auto Shot=[](FString Name) {
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/Name+TEXT(".png"),false,false);
    };
    auto* PC=CastChecked<APlayerController>(Controller);
    auto Place=[&](FVector Location,double Yaw,double Pitch)
    {
        GetCharacterMovement()->StopMovementImmediately();
        SetActorLocationAndRotation(Location,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetViewTarget(this);
        PC->SetControlRotation(FRotator(Pitch,Yaw,0));
    };
    switch(Stage++)
    {
    case 0: Shot(TEXT("JinCi_Start")); break;
    case 1:
        for (TActorIterator<AActor> It(GetWorld());It;++It)
            if (It->IsA<ACameraActor>() && It->GetActorLocation().Z<4000)
                PC->SetViewTarget(*It);
        break;
    case 2: Shot(TEXT("JinCi_High")); break;
    case 3: Apply(Progress,PondAction::SouthMechanism); Apply(Progress,PondAction::NorthWinch); break;
    case 4: break;
    case 5: Shot(TEXT("JinCi_Low")); break;
    case 6:
        for (TActorIterator<AActor> It(GetWorld());It;++It)
            if (It->IsA<ACameraActor>() && It->GetActorLocation().Z>4000)
                PC->SetViewTarget(*It);
        break;
    case 7: Shot(TEXT("JinCi_Overview")); break;
    case 8:
        ReturnToStart(true);
        Apply(Progress,PondAction::SouthMechanism);
        Sync();
        Place({300,3210,1000},90,-15);
        Locked=0;
        break;
    case 9: Shot(TEXT("JinCi_Wardens")); BeginMotion(MoveKind::Seal,FVector::ZeroVector); break;
    case 10: Shot(TEXT("JinCi_Seal")); break;
    case 11:
        Bells[0].Clean(100); Bells[1].Clean(100);
        Apply(Progress,PondAction::NorthWinch); Drain=Duration;
        Place({-375,-5130,-606},157,-16);
        break;
    case 12: Shot(TEXT("JinCi_Shrine")); break;
    case 13:
        for (int Id : {0,1,1,2,2,3,3,3}) Puzzle.Turn(Id);
        Place({0,-4850,-600},-90,-16);
        Measuring=true;
        Pour(1); Pour(5);
        break;
    case 14: Shot(TEXT("JinCi_Cups")); break;
    case 15:
        Measuring=false;
        Place({0,0,100},0,-9);
        break;
    case 16: Shot(TEXT("JinCi_Bridge")); break;
    default: FPlatformMisc::RequestExit(false);
    }
}

void ACourtHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* R=Cast<ACourtRunner>(GetOwningPawn());
    if (!R || !Canvas) return;
    const float S=FMath::Max(.35f,FMath::Min(Canvas->SizeX/1300.f,Canvas->SizeY/720.f));
    const float W=Canvas->SizeX/S,H=Canvas->SizeY/S;
    const FLinearColor Ink(.008,.024,.029,.89),Gold(.99,.68,.24),Paper(.98,.95,.82),
        Jade(.16,.89,.72),Red(1,.28,.15),Faint(.60,.74,.72),Track(.08,.14,.14);
    auto Box=[&](float X,float Y,float Width,float Height,FLinearColor Color)
    {
        DrawRect(Color,X*S,Y*S,Width*S,Height*S);
    };
    auto Text=[&](const FString& Str,float X,float Y,FLinearColor Color,float Scale=1.15f,bool Center=false)
    {
        float TW=0,TH=0;
        if (Center) GetTextSize(Str,TW,TH,GEngine->GetMediumFont(),S*Scale);
        DrawText(Str,Color,X*S-TW*.5f,Y*S,GEngine->GetMediumFont(),Scale*S);
    };
    auto Gauge=[&](float X,float Y,float Width,float Percent,FLinearColor C)
    {
        Box(X,Y,Width,5,Track);
        Box(X,Y,Width*FMath::Clamp(Percent,0.f,1.f),5,C);
    };
    const auto& P=R->Spirit;
    const auto& Puzzle=R->Puzzle;
    const auto At=R->GetActorLocation();
    const bool Low=Routes(R->Progress).MainGate;
    const bool InHall=Low && At.Z<-200 && At.Y<-3000;
    const bool OnTower=R->Progress.Phase==PondPhase::CrossingOpen && At.Y>2350 && At.Z>760;
    Box(26,24,322,105,Ink);
    Box(26,24,3,105,Gold);
    Text(TEXT("行 泉 使    沈 汀"),44,34,Gold,1.30f);
    Text(FString::Printf(TEXT("泉囊   %d / 2"),P.Drinks),242,36,Paper,1.02f);
    Text(TEXT("生命"),44,66,Paper);
    Text(TEXT("气力"),44,94,Paper);
    Gauge(93,74,192,P.Life/100.f,FLinearColor(.89,.24,.14));
    Gauge(93,102,192,P.Breath/100.f,Jade);
    Text(FString::FromInt(P.Life),296,65,Paper);
    Text(FString::FromInt(int(P.Breath)),296,93,Paper);
    const FString Zone=InHall ? TEXT("镇水前殿") : OnTower ? TEXT("北钟楼") : TEXT("鱼沼飞梁");
    Box(W-383,24,357,Low ? 110 : 80,Ink);
    Box(W-29,24,3,Low ? 110 : 80,Low ? Jade : Gold);
    Text(Zone+(Low ? TEXT("    /    低水位") : TEXT("    /    高水位")),W-362,36,Low ? Jade : Gold);
    Text(R->Objective(),W-362,64,Paper,1.22f);
    if (Low)
    {
        Text(R->Progress.HasWedge ? TEXT("铜楔  已取得") : TEXT("铜楔  未取得"),W-362,99,R->Progress.HasWedge ? Jade : Faint);
        Text(R->Progress.PillarReady ? TEXT("龙柱  已布置") : TEXT("龙柱  未布置"),W-194,99,R->Progress.PillarReady ? Gold : Faint);
    }
    for (int I=0;I<2;++I)
    {
        if (!R->CanSee(I,950,150)) continue;
        const auto Mark=Project(Guardian[I]+FVector(0,0,222));
        if (Mark.Z<=0 || Mark.X<96*S || Mark.X>Canvas->SizeX-96*S) continue;
        const float X=Mark.X/S,Y=FMath::Max(144.f,float(Mark.Y/S)-33);
        const auto& B=R->Bells[I];
        Box(X-85,Y-4,170,48,Ink);
        const bool Active=R->Locked==I;
        Text(Active ? TEXT("【 铜铃阵卫 】") : TEXT("铜铃阵卫"),X,Y,Active ? Gold : Paper,1.07f,true);
        Gauge(X-72,Y+23,144,B.Mist/100.f,Gold);
        if (B.Warning>0)
        {
            Gauge(X-72,Y+32,144,1-B.Warning/1.2f,Red);
            Box(X-66,Y+44,132,24,Ink);
            Text(FString::Printf(TEXT("钟波   %.1f 秒"),B.Warning),X,Y+46,Red,1.04f,true);
        }
    }
    if (InHall && !Puzzle.Aligned())
    {
        Box(26,143,336,169,Ink);
        Text(TEXT("四首归流     /     壁画残文"),45,155,Gold,1.15f);
        for (int I=0;I<4;++I)
        {
            const auto C=R->NearHead()==I ? Jade : Paper;
            Text(Clue[I],45,187+28*I,C,1.04f);
            Text(FString::Printf(TEXT("%s柱  朝%s"),Side[I],Facing[Puzzle.Faces[I]]),252,187+28*I,C,1.04f);
        }
    }
    if (R->MessageFor>0)
    {
        Box(W/2-191,138,382,38,Ink);
        Text(R->Notice,W/2,146,Gold,1.24f,true);
    }
    const FString Prompt=R->Prompt();
    if (!Prompt.IsEmpty())
    {
        Box(W/2-174,H*.755f,348,48,Ink);
        Text(Prompt,W/2,H*.755f+10,R->Wet>0 ? Red : Gold,1.43f,true);
    }
    if (OnTower && R->Remaining())
    {
        Box(W/2-310,H-119,620,39,Ink);
        Text(TEXT("双环将合时按右键回响    ·    或按住 Ctrl 绕至背面，按 E 解缚"),W/2,H-110,Gold,1.10f,true);
    }
    Box(26,H-64,930,39,Ink);
    Text(TEXT("WASD  移动     空格  跳跃     E  交互     左键  施印     右键  回响     Shift  闪避     F  锁定     1  饮泉     Tab  手记     Ctrl  缓行     R  返回     P  重开"),43,H-54,Paper,1.06f);
    if (R->Reading || R->Measuring)
    {
        Box(0,0,W,H,FLinearColor(.002,.012,.018,.62));
        const float X=W/2-330,Y=H/2-220;
        Box(X,Y,660,440,Ink);
        Box(X,Y,660,3,Gold);
        if (R->Measuring)
        {
            Text(TEXT("双 杯 引 水"),W/2,Y+26,Gold,1.9f,true);
            Text(TEXT("大留四，小盈盏    ·    倒水至一杯空或另一杯满"),W/2,Y+75,Paper,1.15f,true);
            for (int I=0;I<2;++I)
            {
                int Cap=I ? 3 : 5,Now=I ? Puzzle.Small : Puzzle.Large;
                float CX=X+200+260*I;
                Box(CX-62,Y+253-Cap*26,124,Cap*26+3,Gold);
                for (int J=0;J<Cap;++J)
                    Box(CX-59,Y+254-(J+1)*26,118,25,J<Now ? Jade : Track);
                Text(FString::Printf(TEXT("%s杯   %d / %d"),I ? TEXT("小") : TEXT("大"),Now,Cap),CX,Y+267,Paper,1.22f,true);
            }
            Text(TEXT("1  满大杯      2  满小杯      3  空大杯      4  空小杯"),W/2,Y+316,Paper,1.16f,true);
            Text(TEXT("5  大倒小      6  小倒大      0  重置          E  离开"),W/2,Y+351,Gold,1.16f,true);
            Text(R->MessageFor>0 ? R->Notice : TEXT("目标    大杯 4 格    ·    小杯 3 格"),W/2,Y+397,Jade,1.10f,true);
        }
        else
        {
            Text(TEXT("行 泉 手 记"),X+40,Y+28,Gold,1.8f);
            Text(TEXT("浊 水 掩 古 桥"),X+42,Y+87,Jade,1.2f);
            Text(TEXT("循风上廊，助跑越过金边缺口。开南台，再过横桥到北钟楼。"),X+42,Y+124,Paper);
            Text(TEXT("阵卫双环将合时回响，或施印消浊。缓行可从背面解缚。"),X+42,Y+160,Paper);
            Text(TEXT("退水后按 R 回献殿。桥左下水宫，桥右乘风，直行入殿。"),X+42,Y+196,Paper);
            Text(TEXT("四首归流    北钟  ·  东镜  ·  南羽  ·  西莲"),X+42,Y+249,Jade);
            Text(TEXT("兽首顺时针转动。双杯归衡后回祭坛，按 E 取得铜楔。"),X+42,Y+284,Paper);
            Text(TEXT("R  返回安全点      P  重开本局      Ctrl  缓行      滚轮  切换锁定"),X+42,Y+337,Faint,1.04f);
            Text(TEXT("Tab    合上手记"),X+42,Y+388,Gold,1.18f);
        }
    }
}
