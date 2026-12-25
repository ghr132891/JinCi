#include "Court.h"
#include "Components/BoxComponent.h"
#include "WaterPalace.h"
#include "GateProcession.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"

using namespace JinCi;

void ACourtRunner::DeepTest(float Dt)
{
#if !UE_BUILD_SHIPPING
    DiveTime+=Dt;
    const auto At=GetActorLocation();
    const auto I=Sense();
    const int Room=I.Floor;
    auto Next=[&]()
    {
        UE_LOG(LogTemp,Display,TEXT("JC_DEPTH %d room=%d p=%s life=%d t=%.2f"),
            DiveStep,Room,*At.ToString(),Spirit.Life,DiveTime);
        DiveStep++;
        DiveTime=0;
        LeverHeld=false;
    };
    auto Fail=[&]()
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL depth=%d floor=%d pos=%s life=%d air=%d action=%d level=%d mist=%d"),
            DiveStep,Room,*At.ToString(),Spirit.Life,PlungeArmed,int(Nearby()),Below.Level,Below.Foes[5].Mist);
        FPlatformMisc::RequestExit(false);
    };
    constexpr int ObstructionPending=4, ObstructionPassed=8;
    const FName ObstacleTag(TEXT("JC_ReturnLiftObstruction"));
    if (LoftFirst && DiveStep==14 && !Riding && (LiftCalls & ObstructionPending))
    {
        auto* Block=PalaceActor->FindComponentByTag<UBoxComponent>(ObstacleTag);
        if (!Block || Room!=3 || Passage<.95f || !Hoist.CanBoard(false) || Nearby()!=Action::None ||
            FVector::Dist(At,Palace::Third+Palace::Lift+FVector(0,0,95))>6.) { Fail(); return; }
        Block->DestroyComponent();
        LiftCalls=(LiftCalls & ~ObstructionPending) | ObstructionPassed;
        --LiftVisits;
        return;
    }
    if (DiveTime>29) { Fail(); return; }
    if (Riding && LoftFirst && Nearby()!=Action::None) { Fail(); return; }
    if (LoftFirst && DiveStep==14 && Riding && RideTime>.55f && LiftVisits>LiftRetries)
    {
        const bool Top=Riding<0;
        const bool HadLotus=LotusRest;
        const FString OldJournal=Journal;
        Journal=FString(TEXT("JinCi_Lift_"))+FGuid::NewGuid().ToString();
        const bool Saved=Remember(true) && Recover();
        Journal=OldJournal;
        const FVector Dock=Top ? Palace::Landing : Palace::Third+Palace::Lift;
        if (!Saved || Riding || !Hoist.CanBoard(Top) || Depth()!=(Top ? 0 : 3) || !Below.Won() || Progress.HasWedge ||
            !Progress.PillarReady || !Sluice || HadLotus!=LotusRest ||
            FVector::Dist(GetActorLocation(),Dock+FVector(0,0,95))>6.) { Fail(); return; }
        ++LiftRetries;
        --LiftVisits;
        UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_RESTORE dock=%d wedge=0 lift=0 pos=%s"),Depth(),*GetActorLocation().ToString());
        return;
    }
    if (Passage>0 || Riding) return;
    auto Reach=[&](double X,double Y,float Range=49)
    {
        const FVector D=Room ? FVector(X-I.X,Y-I.Y,0) : FVector(X-At.X,Y-At.Y,0);
        if (D.Size()<Range) return true;
        AddMovementInput(D.GetSafeNormal());
        return false;
    };
    auto Walk=[&](double X,double Y) { if (Reach(X,Y)) Next(); };
    auto UseAt=[&](double X,double Y,Action A)
    {
        if (Reach(X,Y) && Nearby()==A) { Use(); Next(); }
    };
    auto Drop=[&](int Id)
    {
        if (I.Grounded && !PlungeArmed && !Below.Foes[Id].Mist) { Next(); return; }
        if (I.Grounded && DiveTime>.25f && (Id==4 || (Below.Open() && Below.Foes[5].Recover>1.25f)))
        {
            JumpFromStone();
            if (!PlungeArmed) { Fail(); return; }
        }
        if (PlungeArmed)
        {
            if (Nearby()==Action::Plunge) Use();
            else AddMovementInput(FVector(0,-1,0));
        }
    };
    switch (DiveStep)
    {
    case 0:
        if (Room!=2) { Fail(); return; }
        if (SneakTest) Walk(0,374);
        else Walk(996,1060);
        break;
    case 1:
        if (SneakTest) Drop(4);
        else Walk(996,-1020);
        break;
    case 2: UseAt(0,-1070,Action::Cups); break;
    case 3:
        {
            constexpr int Solution[]={1,5,4,5,1,5};
            if (CupMenu.Stream.Active())
            {
                if (Puzzle.Solved() || GalleryFlow>0 || !Measuring) Fail();
                break;
            }
            if (TestInput<14 && Measuring)
            {
                const int Expected=Solution[TestInput-8];
                if (SneakTest)
                {
                    CupMenu.Hint(Puzzle);
                    if (!CupMenu.Suggested || CupMenu.Selection!=Expected) { Fail(); return; }
                    if (!CupMenu.Stream.Start(Puzzle,CupMenu.Accept())) { Fail(); return; }
                }
                else if (!CupMenu.Stream.Start(Puzzle,Expected)) { Fail(); return; }
                ++TestInput;
                break;
            }
            if (!Puzzle.Solved() || (SneakTest && Below.Foes[4].Mist)) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_SHRINE 8 turns, cups %d/%d"),Puzzle.Large,Puzzle.Small);
            Next();
        }
        break;
    case 4: UseAt(826,-1180,Action::SecondDown); break;
    case 5: Walk(1240,1150); break;
    case 6:
        if (Reach(1240,699)) LeverHeld=true;
        if (Below.Level==1) Next();
        break;
    case 7: Walk(1240,1160); break;
    case 8: Walk(-1240,1160); break;
    case 9:
        if (Reach(-1240,675)) LeverHeld=true;
        if (Below.Level==2) Next();
        break;
    case 10: Walk(-1240,1130); break;
    case 11: Walk(SneakTest ? 0 : -680,1110); break;
    case 12:
        if (SneakTest) Walk(0,493);
        else Walk(-680,195);
        break;
    case 13:
        if (SneakTest) Drop(5);
        else if (Below.Won()) Next();
        else if (Reach(-265,0) && Spirit.Ready())
        {
            Locked=7;
            if (Below.Open() && Below.Foes[5].Recover>.16f)
                BeginMotion(MoveKind::Seal,FVector::ZeroVector);
            else if (Below.Foes[5].Warning>0 && Below.Foes[5].Warning<.115f)
                BeginMotion(MoveKind::Echo,FVector::ZeroVector);
        }
        break;
    case 14:
        // Deliberately leave the reward, take the lift and come back on E.
        if (LoftFirst && LiftVisits<2)
        {
            if (!Below.Won() || !Sluice || !Progress.PillarReady || Progress.HasWedge ||
                Cloak || Room!=(LiftVisits ? 0 : 3)) { Fail(); return; }
            if (!LiftVisits && !Reach(0,-1260)) return;
            // Test fixture: the empty car was left at the opposite dock.
            if (!(LiftCalls & (1<<LiftVisits)))
            {
                Hoist.Upper=LiftVisits==0;
                LiftCalls|=1<<LiftVisits;
            }
            if (Hoist.Calling>0)
            {
                if (Nearby()!=Action::None || Riding) { Fail(); return; }
                const int Retap=16<<LiftVisits;
                if (!(LiftCalls & Retap) && Hoist.Calling<1.f)
                {
                    auto* PC=CastChecked<APlayerController>(Controller);
                    if (!PC->WasInputKeyJustPressed(EKeys::E))
                    {
                        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Pressed,1.f));
                        return;
                    }
                    const float Left=Hoist.Calling;
                    Controls(*PC,Dt);
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Released,0.f));
                    if (Riding || Hoist.Calling!=Left) { Fail(); return; }
                    LiftCalls|=Retap;
                    UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_RETAP dock=%d ignored=1"),Room);
                }
                return;
            }
            const bool Recall=!Hoist.CanBoard(LiftVisits!=0);
            if (Nearby()!=(LiftVisits ? Action::Descend : Action::Raise)) return;
            if (!Prompt().Contains(Recall ? TEXT("召回") : TEXT("铜楔"))) { Fail(); return; }
            auto* PC=CastChecked<APlayerController>(Controller);
            if (!PC->WasInputKeyJustPressed(EKeys::E))
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Pressed,1.f));
                return;
            }
            Controls(*PC,Dt);
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Released,0.f));
            if (Recall)
            {
                if (Riding || Hoist.Calling<=0 || Nearby()!=Action::None) Fail();
                return;
            }
            if (Riding!=(LiftVisits ? -1 : 1) || Nearby()!=Action::None) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_E from=%d dir=%d wedge=0 locked=1 pos=%s"),Room,Riding,*At.ToString());
            if (!LiftVisits && LiftRetries==1 && !(LiftCalls & ObstructionPassed))
            {
                // Temporarily obstruct the actual pawn capsule at the bridge.
                auto* Block=NewObject<UBoxComponent>(PalaceActor.Get());
                Block->ComponentTags.Add(ObstacleTag);
                Block->InitBoxExtent(FVector(60));
                Block->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
                Block->SetCollisionResponseToAllChannels(ECR_Ignore);
                Block->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
                Block->SetWorldLocation(Palace::Landing+FVector(0,0,95));
                Block->RegisterComponent();
                LiftCalls|=ObstructionPending;
            }
            ++LiftVisits;
            return;
        }
        UseAt(0,-490,Action::Wedge);
        break;
    case 15:
        if (!Cloak || !Progress.HasWedge || !Below.Won()) { Fail(); return; }
        Journal=FString(TEXT("JinCi_Temporary_"))+FGuid::NewGuid().ToString();
        Remember(true);
        Remember(true);
        // Simulate a torn write in the newer copy, then reload the older journal.
        UGameplayStatics::SaveDataToSlot(TArray<uint8>{1,2,3},Journal+TEXT("_B"),0);
        ReturnToStart(true);
        Recover();
        for (const auto* Suffix : {TEXT("_A"),TEXT("_B")}) UGameplayStatics::DeleteGameInSlot(Journal+Suffix,0);
        if (!Below.Won() || !Cloak || !Progress.HasWedge || !Puzzle.Solved() || Depth()!=3) { Fail(); return; }
        if (LoftFirst)
        {
            if (!Sluice || !Crown.Won() || !Progress.PillarReady || !Equipped ||
                !Routes(Progress).MainGate || Remaining() || LiftVisits!=2 || LiftRetries!=2) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_LOAD pillar=1 latch=1 wedge=1 cloak=1 drained=1 bells=0"));
        }
        UE_LOG(LogTemp,Display,TEXT("JC_JOURNAL verified damaged-save fallback"));
        Next();
        break;
    case 16: Walk(680,1130); break;
    case 17: Walk(680,120); break;
    case 18: UseAt(0,-1260,Action::Raise); break;
    case 19:
        if (Room) { Fail(); return; }
        Walk(0,0);
        break;
    case 20:
        if (LoftFirst) { Walk(1450,0); break; }
        if (Reach(0,2180))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_PALACE_COMPLETE plunge=%d"),SneakTest);
            ++Stage; StageTime=0;
        }
        break;
    case 21:
        if (!LoftFirst || !Surface->BypassOpen() || !Cloak || !Visual.WearingCloak()) { Fail(); return; }
        if (Reach(1450,570))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_PALACE_COMPLETE plunge=1 loftfirst=1"));
            GateStage=1;
            Stage=23;
            StageTime=0;
        }
        break;
    }
#endif
}
