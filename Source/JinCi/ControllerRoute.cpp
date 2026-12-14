#include "Court.h"
#include "RiverNotes.h"
#include "TempleWalk.h"
#include "WaterPalace.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"

using namespace JinCi;

// Buttons and axes travel through the player controller. System interruptions
// use the gameplay callbacks without changing the OS or global device mapper.
void ACourtRunner::PadRoute(APlayerController& PC)
{
#if !UE_BUILD_SHIPPING
    if (!Testing || !GamepadTest || !Profile.StartsWith(TEXT("JinCi_PadTest_"))) return;
    const int F=++TestFrame;
    auto End=[&](bool PassTest)
    {
        if (!PassTest)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL pad frame=%d position=%s motion=%d lessons=%d input=%d stick=(%.2f,%.2f) menu=%d lock=%d row=%d frozen=%d held=%d rt=%d time=%.3f snapshot=%.3f"),
                F,*GetActorLocation().ToString(),int(Spirit.Motion),Intro.Lessons,Pad.UsingPad,Pad.Left.X,Pad.Left.Y,
                Intermission,Locked,PauseItem,MovementFrozen,LeverHeld,Pad.Trigger,Time,StageTime);
        }
        else { UE_LOG(LogTemp,Display,TEXT("JC_PAD_PASS journal=1 sticks=2 lesson=15 jump=1 pause=1 cups=1 hall=3 keys=1 settings=5 hold=1 resume=1 exit=1 tower=7 focus=1 device=1 release=1 fallback=1")); }
        for (int J=0;J<3;J++)
            for (const auto* Suffix:{TEXT("_A"),TEXT("_B"),TEXT("_M"),TEXT("_N")})
            {
                const FString Slot=JournalName(J)+Suffix;
                if (UGameplayStatics::DoesSaveGameExist(Slot,0)) UGameplayStatics::DeleteGameInSlot(Slot,0);
            }
        FPlatformMisc::RequestExit(false);
    };
    if (SimulatedKey.IsValid())
    {
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(SimulatedKey,IE_Released,0.f));
        SimulatedKey=FKey();
    }
    auto Push=[&](FKey Key)
    {
        SimulatedKey=Key;
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
    };
    auto Axis=[&](FKey Key,float V){PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Axis,V));};
    const FKey A=EKeys::Gamepad_FaceButton_Bottom,B=EKeys::Gamepad_FaceButton_Right,
        X=EKeys::Gamepad_FaceButton_Left,Y=EKeys::Gamepad_FaceButton_Top;
    const FKey Book=EKeys::Gamepad_Special_Left,Menu=EKeys::Gamepad_Special_Right;
    if (F>=61 && F<=110) Axis(EKeys::Gamepad_LeftY,F<70 ? .16f : F<110 ? .65f : 0.f);
    if (F>=70 && F<=110) Axis(EKeys::Gamepad_LeftTriggerAxis,F<110 ? .86f : 0.f);
    if (F>=111 && F<=128) Axis(EKeys::Gamepad_RightX,F<128 ? .7f : 0.f);
    if (F>=309 && F<=360) Axis(EKeys::Gamepad_RightTriggerAxis,F<360 ? .79f : 0.f);
    if (F>=840 && F<=872) Axis(EKeys::Gamepad_RightTriggerAxis,F<872 ? .82f : 0.f);
    // Send continuous samples even during the interruption. X stays down
    // independently of Push(), so tapping a menu key cannot release it.
    auto HoldX=[&](bool Down)
    {
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(X,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
    };
    if ((F>=1041 && F<=1059) || (F>=1135 && F<=1160))
    {
        const bool Held=F!=1059 && F!=1160;
        Axis(EKeys::Gamepad_LeftY,Held ? -.85f : 0.f);
        Axis(EKeys::Gamepad_RightTriggerAxis,Held ? .87f : 0.f);
    }
    if (F>=1166 && F<=1171) Axis(EKeys::Gamepad_RightTriggerAxis,F<1171 ? .88f : 0.f);
    if ((F>=716 && F<=722) || (F>=1046 && F<=1064) || (F>=1136 && F<=1154))
    {
        if (!Intermission || !MovementFrozen || StageTime!=Time || PauseItem!=0 || Spirit.Life!=100)
            return End(false);
    }
    if (F>=1047 && F<=1064 && TestInput!=FMath::RoundToInt(GetActorLocation().Z)) return End(false);
    if (F>=1155 && F<=1166 && (Intermission || MovementFrozen || LeverHeld || !Spirit.Ready() ||
        TestInput!=FMath::RoundToInt(GetActorLocation().X))) return End(false);
    // Deliberately outside the normal 0.20 s window, inside the optional 0.35 s.
    const float Window=F>362 && F<480 ? Intro.Warning : F>=883 && F<961 ? Bells[0].Warning : 0;
    if (Window>.26f && Window<.30f && Spirit.Ready())
        Push(EKeys::Gamepad_LeftShoulder);
    switch (F)
    {
    case 4: Push(EKeys::Gamepad_DPad_Down); break;
    case 8:
        if (!Pad.UsingPad || Cursor!=1) return End(false);
        Push(A); break;
    case 60:
        if (CurrentBook!=1 || !AtRest() || ContinueMenu) return End(false);
        Push(EKeys::Gamepad_DPad_Down); break;
    case 69: if (Pad.Left.Active() || FMath::Abs(GetActorLocation().X-River::Gate.X)>2) return End(false); break;
    case 104:
        if (!Quiet || Pad.Left.Y<.52f || Pad.Left.Y>.61f ||
            GetActorLocation().X<River::Gate.X+37 || GetVelocity().Size2D()>244) return End(false);
        UE_LOG(LogTemp,Display,TEXT("JC_PAD move=%.2f speed=%.1f"),Pad.Left.Y,GetVelocity().Size2D());
        break;
    case 131:
        if (PC.GetControlRotation().Yaw<12 || Quiet) return End(false);
        Push(A); break;
    case 139:
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(X,IE_Pressed,1.f)); break;
    case 141:
        if (!GetCharacterMovement()->IsFalling()) return End(false);
        Push(Menu); break;
    case 144:
        if (!Intermission) return End(false);
        TestInput=FMath::RoundToInt(GetActorLocation().Z);
        Push(EKeys::Gamepad_DPad_Down); break;
    case 146: Push(EKeys::Gamepad_DPad_Right); break;
    case 148: Push(EKeys::Gamepad_DPad_Down); break;
    case 150: Push(A); break;
    case 152: Push(EKeys::Gamepad_DPad_Down); break;
    case 154: Push(EKeys::Gamepad_DPad_Left); break;
    case 156: Push(EKeys::Gamepad_DPad_Down); break;
    case 158: Push(EKeys::Gamepad_DPad_Right); break;
    case 160: Push(EKeys::Gamepad_DPad_Down); break;
    case 162: Push(A); break;
    case 164:
        if (TestInput!=FMath::RoundToInt(GetActorLocation().Z) || !ExtendedEcho || !FlipVertical || !PerformanceMode ||
            !FMath::IsNearlyEqual(LookSpeed,1.1f) || !FMath::IsNearlyEqual(Volume,.9f)) return End(false);
        Push(B); break;
    case 165:
        if (!LeverHeld || Intermission || MovementFrozen) return End(false);
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(X,IE_Released,0.f)); break;
    case 217:
        if (!GetCharacterMovement()->IsMovingOnGround() || !Visual.Ready()) return End(false);
        Practice=true;
        Push(Menu); break;
    case 220: Push(X); break;
    case 226:
        if (Intermission || !WalkIn || FMath::Abs(GetActorLocation().X-River::Gate.X)>2) return End(false);
        Practice=false; break;
    case 233:
        if (Intermission || !GetCharacterMovement()->IsMovingOnGround()) return End(false);
        Pass(River::Paper-FVector(350,0,0),0,TEXT("试印"));
        break;
    case 290: Push(EKeys::Gamepad_RightThumbstick); break;
    case 300: if (Locked!=23 || Intro.Lessons!=1) return End(false); break;
    case 358: if (Intro.Lessons!=3 || !Spirit.Ready()) return End(false); break;
    case 471:
        if (Intro.Lessons!=7) return End(false);
        Push(B); break;
    case 505:
        if (Intro.Lessons!=15) return End(false);
        Pass(River::Pages[1]-FVector(95,0,0),0,TEXT("拓片"));
        break;
    case 550: Push(X); break;
    case 555:
        if (!Intro.Has(1)) return End(false);
        Push(Book); break;
    case 560:
        if (!Reading || !ShowPages) return End(false);
        Push(EKeys::Gamepad_DPad_Right); break;
    case 565:
        if (!Reading || ShowPages) return End(false);
        Push(B); break;
    case 572:
        if (Reading) return End(false);
        CloseApproach();
        Progress.Phase=PondPhase::Exposed;
        Bells[0].Clean(100); Bells[1].Clean(100); Drain=3.5f; Sync();
        Puzzle.Faces={0,2,3,1};
        Pass(Palace::Second+Palace::Cups+FVector(0,100,0),-90,TEXT("量水"));
        break;
    case 622: Push(X); break;
    case 627:
        if (!Measuring) return End(false);
        Push(EKeys::Gamepad_DPad_Right); break;
    case 633: Push(A); break;
    case 638:
        if (Puzzle.Small!=3) return End(false);
        Push(Y); break;
    case 642:
        if (Puzzle.Small!=0) return End(false);
        Push(B); break;
    case 650:
        if (Measuring) return End(false);
        ReturnToStart(false);
        Progress.PillarReady=Progress.HasWedge=Cloak=Equipped=true;
        Puzzle.Large=4; Puzzle.Small=3; Crown.Restore(0,true);
        Below.Level=2; Below.Foes[5].Mist=0;
        ConfirmHall();
        break;
    case 692: Push(A); break;
    case 700:
        if (!Boss.Fighting()) return End(false);
        Push(EKeys::Gamepad_DPad_Left); break;
    case 705: Push(EKeys::Gamepad_DPad_Right); break;
    case 715:
        if (Boss.UsedMask()!=3) return End(false);
        StageTime=Time;
        HandleDevice(false,PC.GetPlatformUserId());
        break;
    case 722:
        if (!Intermission) return End(false);
        Push(EKeys::F10); break;
    case 724:
        if (Intermission || MovementFrozen || StageTime>=Time) return End(false);
        UE_LOG(LogTemp,Display,TEXT("JC_PAD_DISCONNECTED fight=1 keyboard=1"));
        HandleDevice(true,PC.GetPlatformUserId());
        break;
    case 728:
        if (Intermission) return End(false);
        Push(A); break; // Skip phase transition.
    case 738:
        if (!Boss.Fighting()) return End(false);
        Push(A); break;
    case 746:
        if (!GetCharacterMovement()->IsFalling()) return End(false);
        Push(Menu); break;
    case 749:
        if (!Intermission) return End(false);
        TestInput=FMath::RoundToInt(GetActorLocation().Z);
        StageTime=Time;
        Push(EKeys::Gamepad_DPad_Up); break;
    case 752: Push(A); break;
    case 766:
        if (Intermission || !AskExit || !MovementFrozen || StageTime!=Time ||
            TestInput!=FMath::RoundToInt(GetActorLocation().Z)) return End(false);
        Push(B); break;
    case 771:
        if (AskExit || MovementFrozen || StageTime>=Time) return End(false);
        Push(EKeys::F); break;
    case 778:
        if (Pad.UsingPad) return End(false);
        ReturnToStart(true);
        Apply(Progress,PondAction::SouthMechanism);
        Sync();
        Pass({90,2990,900},90,TEXT("跳过纸偶"));
        break;
    case 830: Push(EKeys::Gamepad_RightThumbstick); break;
    case 836:
        if (Locked!=0 || Intro.Lessons!=1) return End(false);
        break;
    case 880:
        if (Intro.Lessons!=3 || Bells[0].Mist!=75) return End(false);
        Pass({90,3160,900},90,TEXT("阵卫回响"));
        break;
    case 975:
        if (Intro.Lessons!=7 || Bells[0].Mist!=25 || Spirit.Life!=100 || !ExtendedEcho) return End(false);
        ReturnToStart(true);
        break;
    case 1035:
        if (!GetCharacterMovement()->IsMovingOnGround()) return End(false);
        Push(A); break;
    case 1041: HoldX(true); break;
    case 1045:
        if (!GetCharacterMovement()->IsFalling() || !LeverHeld || !Pad.Left.Active() || !Pad.Trigger)
            return End(false);
        StageTime=Time;
        HandleActivation(false);
        break;
    case 1046:
        TestInput=FMath::RoundToInt(GetActorLocation().Z);
        break;
    case 1048: Push(Menu); break;
    case 1050: Push(EKeys::F10); break;
    case 1052:
        HandleActivation(true);
        Push(EKeys::F10); break; // First foreground sample must be consumed.
    case 1053: HoldX(true); break;
    case 1056: Push(Menu); break;
    case 1059: HoldX(false); break;
    case 1064: Push(Menu); break;
    case 1066:
        if (Intermission || MovementFrozen || StageTime>=Time || LeverHeld || !Spirit.Ready()) return End(false);
        UE_LOG(LogTemp,Display,TEXT("JC_PAD_FOCUS airborne=1 inactive=1 explicit=1"));
        break;
    case 1135:
        if (!GetCharacterMovement()->IsMovingOnGround() || !Pad.UsingPad || !Spirit.Ready()) return End(false);
        StageTime=Time;
        TestInput=FMath::RoundToInt(GetActorLocation().X);
        HoldX(true);
        HandleDevice(false,PC.GetPlatformUserId());
        break;
    case 1140:
        HandleDevice(true,PC.GetPlatformUserId());
        break;
    case 1141: HoldX(true); break;
    case 1144: Push(Menu); break;
    case 1147: Push(EKeys::Gamepad_DPad_Down); break;
    case 1154: Push(EKeys::F10); break; // Gameplay resumes, stale pad samples stay muted.
    case 1160: HoldX(false); break;
    case 1165:
        if (StageTime>=Time || Spirit.Life!=100) return End(false);
        break;
    case 1174:
        if (Spirit.Motion!=MoveKind::Seal || Spirit.Aim!=-1 || Spirit.Breath!=88) return End(false);
        UE_LOG(LogTemp,Display,TEXT("JC_PAD_DEVICE reconnected=1 neutral=1 fallback=1 seal=1"));
        End(true);
        break;
    }
#endif
}
