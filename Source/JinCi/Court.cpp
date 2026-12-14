#include "Court.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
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

    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Ball(TEXT("/Engine/BasicShapes/Sphere"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Coat(TEXT("/Game/Blockout/MI_Red"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Trim(TEXT("/Game/Blockout/MI_Gold"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Dark(TEXT("/Game/Blockout/MI_Ink"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Face(TEXT("/Game/Blockout/MI_Chalk"));
    auto Part = [&](FName Name, FVector Location, FVector Size, UMaterialInterface* Mat, bool Round=false)
    {
        auto* C = CreateDefaultSubobject<UStaticMeshComponent>(Name);
        C->SetupAttachment(RootComponent);
        C->SetStaticMesh(Round ? Ball.Object : Cube.Object);
        C->SetMaterial(0,Mat);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetRelativeLocation(Location);
        C->SetRelativeScale3D(Size/100);
        return C;
    };
    Part(TEXT("Tunic"),{0,0,6},{33,47,65},Coat.Object);
    Part(TEXT("Belt"),{0,0,-16},{35,49,10},Dark.Object);
    Part(TEXT("Face"),{0,0,54},{36,36,40},Face.Object,true);
    Part(TEXT("Hair"),{-4,0,63},{41,41,36},Dark.Object,true);
    Part(TEXT("Knot"),{-6,0,80},{19,19,19},Dark.Object,true);
    Part(TEXT("Sash"),{-1,0,38},{41,54,12},Trim.Object);
    Part(TEXT("Scarf"),{-19,10,18},{5,12,45},Trim.Object);
    Limbs.Add(Part(TEXT("LegL"),{0,-12,-57},{21,18,64},Dark.Object));
    Limbs.Add(Part(TEXT("LegR"),{0,12,-57},{21,18,64},Dark.Object));
    Limbs.Add(Part(TEXT("SleeveL"),{0,-31,6},{21,14,58},Coat.Object));
    Limbs.Add(Part(TEXT("SleeveR"),{0,31,6},{21,14,58},Coat.Object));
}

void ACourtRunner::BeginPlay()
{
    Super::BeginPlay();
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
        if (It->ActorHasTag("Water") || It->ActorHasTag("Door") || It->ActorHasTag("Crosswalk") || It->ActorHasTag("Vent"))
            Linked.Add(*It);
    UE_LOG(LogTemp, Display, TEXT("JC_READY %d linked pieces"),Linked.Num());
    Sync();
    if (Controller) Controller->SetControlRotation(FRotator(-10,0,0));
#if !UE_BUILD_SHIPPING
    Testing = FParse::Param(FCommandLine::Get(), TEXT("JinCiTest"));
    Capturing = FParse::Param(FCommandLine::Get(), TEXT("JinCiProof"));
#endif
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
                          (R.CrossCourt && !R.MainGate);
        A->SetActorHiddenInGame(!Show);
        A->SetActorEnableCollision(Show && !IsVent);
    }
}

void ACourtRunner::ReturnToStart(bool Reset)
{
    if (Reset)
    {
        Progress = {};
        Drain = 0;
        Won = false;
        Sync();
    }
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
    if (InGust || !GetCharacterMovement()->IsMovingOnGround()) return Action::None;
    const FVector Feet = GetActorLocation()-FVector(0,0,90);
    auto Near = [Feet](FVector At) { return FVector::Dist2D(Feet,At)<240 && FMath::Abs(Feet.Z-At.Z)<120; };
    if (Near(Wind)) return Action::Lift;
    if (Near(South) && Progress.Phase==PondPhase::Flooded) return Action::Switch;
    if (Near(North) && Progress.Phase==PondPhase::CrossingOpen) return Action::Lower;
    if (Routes(Progress).MainGate)
    {
        if (Near(Vent)) return Action::Up;
        if (Near(Wedge) && !Progress.HasWedge) return Action::Wedge;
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
    case Action::Wedge: Apply(Progress,PondAction::CollectWedge); break;
    case Action::Pillar: Apply(Progress,PondAction::ArmPillar); break;
    case Action::Enter: Won=true; break;
    default: return;
    }
    Sync();
    UE_LOG(LogTemp,Display,TEXT("JC_USE action=%d phase=%d pos=%s"), int32(Act),int32(Progress.Phase),*GetActorLocation().ToString());
}

void ACourtRunner::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* PC = Cast<APlayerController>(GetController());
    if (!PC) return;
    auto* Move = GetCharacterMovement();
    const FVector Pos = GetActorLocation();
    const bool InPond = FMath::Abs(Pos.X)<3000 && FMath::Abs(Pos.Y)<3000;
    Wet = InPond && Pos.Z<210 && !Routes(Progress).MainGate ? Wet+Dt : 0;
    Move->MaxWalkSpeed = Wet>0 ? 240 : (InPond && Pos.Z<-550 ? 420 : 600);
    if (IsDeepWaterFatal(Progress,int32(Wet*1000)) || Pos.Z<-1750) ReturnToStart(false);
    if (Progress.Phase==PondPhase::Draining)
    {
        Drain = FMath::Min(Duration, Drain+Dt);
        if (Drain>=Duration)
        {
            Apply(Progress,PondAction::FinishDrain);
            UE_LOG(LogTemp,Display,TEXT("JC_DRAINED"));
        }
        Sync();
    }

    const float Speed = GetVelocity().Size2D();
    Stride += Dt*Speed*.022;
    for (int i=0;i<Limbs.Num();++i)
    {
        const float Swing = (Move->IsFalling()?26.f:FMath::Sin(Stride)*FMath::Min(1.,Speed/500.)*32.f)
                           *((i==0 || i==3)?1:-1);
        auto* Limb = Limbs[i].Get();
        FVector Offset = Limb->GetRelativeLocation();
        Offset.X = -25*FMath::Sin(FMath::DegreesToRadians(Swing));
        Limb->SetRelativeLocationAndRotation(Offset,FRotator(Swing,0,0));
    }
    if (Testing) { Drive(Dt); return; }
    if (Capturing) { TakeProof(Dt); return; }
    if (PC->WasInputKeyJustPressed(EKeys::R)) ReturnToStart(false);
    if (PC->WasInputKeyJustPressed(EKeys::P)) ReturnToStart(true);
    if (PC->WasInputKeyJustPressed(EKeys::E)) Use();
    if (InGust) return;
    float X,Y;
    PC->GetInputMouseDelta(X,Y);
    FRotator Look = PC->GetControlRotation();
    Look.Yaw += X*.17f;
    Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch)+Y*.17f,-68.f,55.f);
    PC->SetControlRotation(Look);
    const auto Basis = FRotationMatrix(FRotator(0,Look.Yaw,0));
    AddMovementInput(Basis.GetUnitAxis(EAxis::X),int(PC->IsInputKeyDown(EKeys::W))-int(PC->IsInputKeyDown(EKeys::S)));
    AddMovementInput(Basis.GetUnitAxis(EAxis::Y),int(PC->IsInputKeyDown(EKeys::D))-int(PC->IsInputKeyDown(EKeys::A)));
    if (PC->WasInputKeyJustPressed(EKeys::SpaceBar)) Jump();
    if (PC->WasInputKeyJustReleased(EKeys::SpaceBar)) StopJumping();
}

FString ACourtRunner::Prompt() const
{
    if (Wet>0) return FString::Printf(TEXT("深水  ·  %.1f s"), FMath::Max(0.f,3.f-Wet));
    switch (Nearby())
    {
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
    if (Won) return TEXT("抵达正殿   /   白盒路线完成");
    switch (Progress.Phase)
    {
    case PondPhase::Flooded:
        return Target()==Wind ? TEXT("从左侧青色风场上廊") : TEXT("沿屋面助跑跳跃，启动南机关");
    case PondPhase::CrossingOpen: return TEXT("沿木桥过天井，到北钟楼放水");
    case PondPhase::Draining: return TEXT("飞梁出水");
    default:
        if (GetActorLocation().Z<-200) return Progress.HasWedge ? TEXT("原路折返桥心") : TEXT("沿暗道寻找镇水铜楔");
        if (GetActorLocation().Z>1390) return Progress.PillarReady ? TEXT("从平台返回桥面") : TEXT("在平台尽头布置盘龙柱");
        return TEXT("过桥入殿   /   左下水宫   /   右乘风");
    }
}

void ACourtHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Runner = Cast<ACourtRunner>(GetOwningPawn());
    if (!Runner || !Canvas) return;
    const float W=Canvas->SizeX, H=Canvas->SizeY;
    const float S=FMath::Clamp(W/1300.f,.75f,1.5f);
    const FLinearColor Deep(.014,.033,.043,.88), Gold(1,.68,.24), Paper(.95,.95,.83), Mint(.20,.92,.80);
    auto Label = [&](const FString& Text, float X, float Y, FLinearColor C, float Size)
    {
        DrawText(Text,C,X,Y,GEngine->GetMediumFont(),S*Size);
    };
    bool Low = Routes(Runner->Progress).MainGate;
    DrawRect(Deep,26*S,24*S,396*S,84*S);
    DrawRect(Low ? Mint : Gold,26*S,24*S,4*S,84*S);
    Label(Low ? TEXT("鱼沼飞梁    /    低水位") : TEXT("鱼沼飞梁    /    高水位"),46*S,35*S,Low ? Mint : Gold,1.14f);
    Label(Runner->Objective(),46*S,66*S,Paper,1.38f);
    if (Low)
    {
        DrawRect(Deep,W-233*S,24*S,207*S,52*S);
        Label(Runner->Progress.HasWedge ? TEXT("铜楔  1") : TEXT("铜楔  0"), W-216*S,39*S,Mint,1.24f);
        Label(Runner->Progress.PillarReady ? TEXT("龙柱  1") : TEXT("龙柱  0"), W-123*S,39*S,Gold,1.24f);
    }
    const auto Msg = Runner->Prompt();
    if (!Msg.IsEmpty())
    {
        float TW,TH;
        GetTextSize(Msg,TW,TH,GEngine->GetMediumFont(),1.6f*S);
        DrawRect(Deep,(W-TW)*.5f-22*S,H*.73f-12*S,TW+44*S,TH+24*S);
        Label(Msg,(W-TW)*.5f,H*.73f,Gold,1.6f);
    }
    DrawRect(Deep,26*S,H-62*S,590*S,38*S);
    Label(TEXT("WASD  移动     鼠标  视角     空格  跳跃     E  交互     R  返回     P  重开"),40*S,H-53*S,Paper,1.1f);
}

// QA uses the same movement component, jumps, wind and actions as a player.
void ACourtRunner::Drive(float Dt)
{
    StageTime += Dt;
    const auto Loc = GetActorLocation();
    auto Next = [&]()
    {
        UE_LOG(LogTemp,Display,TEXT("JC_STEP %d %s"),Stage,*Loc.ToString());
        Stage++;
        StageTime=0;
    };
    auto Walk = [&](double X, double Y)
    {
        FVector D(X-Loc.X,Y-Loc.Y,0);
        if (D.Size()<52) { Next(); return; }
        AddMovementInput(D.GetSafeNormal());
    };
    auto Activate = [&](Action Expected)
    {
        if (Nearby()==Expected) { Use(); Next(); }
    };
    if ((Stage>13 && Loc.X<-4000) || StageTime>18)
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL stage=%d pos=%s"),Stage,*Loc.ToString());
        FPlatformMisc::RequestExit(false);
        return;
    }
    switch (Stage)
    {
    case 0: if (StageTime>.6f && Linked.Num()==13) Next(); break;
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
    case 10: Walk(300,3500); break;
    case 11: Activate(Action::Lower); break;
    case 12: if (Routes(Progress).MainGate) { ReturnToStart(false); Next(); } break;
    case 13: Walk(0,0); break;
    case 14: Walk(0,-4970); break;
    case 15: Activate(Action::Wedge); break;
    case 16: Walk(0,2180); break;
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
        if (Won && Progress.PillarReady && Progress.HasWedge)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_PASS full court traversal"));
            FPlatformMisc::RequestExit(false);
        }
        break;
    }
}

void ACourtRunner::TakeProof(float Dt)
{
    StageTime += Dt;
    if (StageTime< (Stage==0?6.f:2.f)) return;
    StageTime=0;
    auto Shot = [](FString Name) {
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/Name+TEXT(".png"),false,false);
    };
    switch(Stage++)
    {
    case 0: Shot(TEXT("JinCi_Start")); break;
    case 1:
        for (TActorIterator<AActor> It(GetWorld());It;++It)
            if (It->IsA<ACameraActor>() && It->GetActorLocation().Z<4000)
                CastChecked<APlayerController>(Controller)->SetViewTarget(*It);
        break;
    case 2: Shot(TEXT("JinCi_High")); break;
    case 3: Apply(Progress,PondAction::SouthMechanism); Apply(Progress,PondAction::NorthWinch); break;
    case 4: break;
    case 5: Shot(TEXT("JinCi_Low")); break;
    case 6:
        for (TActorIterator<AActor> It(GetWorld());It;++It)
            if (It->IsA<ACameraActor>() && It->GetActorLocation().Z>4000)
                CastChecked<APlayerController>(Controller)->SetViewTarget(*It);
        break;
    case 7: Shot(TEXT("JinCi_Overview")); break;
    default: FPlatformMisc::RequestExit(false);
    }
}
