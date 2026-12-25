#include "Court.h"
#include "WaterPalace.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"

using namespace JinCi;

void ACourtRunner::ShrineTest(float Dt)
{
#if !UE_BUILD_SHIPPING
    const FVector Here=GetActorLocation();
    auto Fail=[&]()
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL guiliu=%d floor=%d at=%s action=%d life=%d faces=%d%d%d%d cups=%d/%d measuring=%d"),
            GuiliuStep,Depth(),*Here.ToString(),int(Nearby()),Spirit.Life,
            Puzzle.Faces[0],Puzzle.Faces[1],Puzzle.Faces[2],Puzzle.Faces[3],Puzzle.Large,Puzzle.Small,int(Measuring));
        FPlatformMisc::RequestExit(false);
    };
    if (StageTime>16.f || Remaining() || !Routes(Progress).Underground ||
        Below.Level!=0 || Progress.HasWedge || GalleryFlow>0) { Fail(); return; }
    if (Passage>0 || Turning>0) return;
    auto Next=[&]()
    {
        UE_LOG(LogTemp,Display,TEXT("JC_GUILIU step=%d floor=%d faces=%d%d%d%d cups=%d/%d at=%s"),
            GuiliuStep,Depth(),Puzzle.Faces[0],Puzzle.Faces[1],Puzzle.Faces[2],Puzzle.Faces[3],
            Puzzle.Large,Puzzle.Small,*GetActorLocation().ToString());
        ++GuiliuStep;
        StageTime=DiveTime=0;
    };
    auto Reach=[&](double X,double Y)
    {
        const FVector D(X-Here.X,Y-Here.Y,0);
        if (D.Size()>32.)
        {
            AddMovementInput(D.GetSafeNormal(),FMath::Min(1.,D.Size()/70.));
            return false;
        }
        GetCharacterMovement()->StopMovementImmediately();
        return GetCharacterMovement()->IsMovingOnGround();
    };
    auto Tap=[&](FKey Key)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        if (!PC->WasInputKeyJustPressed(Key))
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
            return false;
        }
        Controls(*PC,Dt);
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
        return true;
    };
    auto Reload=[&]()
    {
        const FString Old=Journal;
        Journal=FString(TEXT("JinCi_Guiliu_"))+FGuid::NewGuid().ToString();
        const bool OK=Remember(true) && Recover();
        Journal=Old;
        return OK;
    };
    const FVector Canal=PalaceActor->CanalEntry();
    const FVector Exit=Palace::First+Palace::Branch;
    const std::array<int,4> Three={0,2,3,2};
    if (GuiliuStep>=30 && (Depth()!=2 || !Puzzle.Aligned() || Puzzle.Solved())) { Fail(); return; }
    if (CupMenu.Stream.Active() && GuiliuStep!=32) return;
    switch (GuiliuStep)
    {
    case 1: case 5: if (Reach(Canal.X,0)) Next(); break;
    case 2: case 21: if (Reach(Canal.X,Canal.Y)) Next(); break;
    case 3: case 22:
        if (Nearby()!=Action::SideDoor || !Prompt().Contains(TEXT("侧洞"))) { Fail(); return; }
        if (!Tap(EKeys::E)) break;
        if (Depth()!=1 || Puzzle.Aligned()) { Fail(); return; }
        Next();
        break;
    case 4: case 20:
        if (!Reach(Exit.X,Exit.Y)) break;
        if (Nearby()!=Action::LeaveSide || !Prompt().Contains(TEXT("返回桥下"))) { Fail(); return; }
        if (!Tap(EKeys::E)) break;
        if (Depth()!=0 || FVector::Dist2D(GetActorLocation(),Canal)<=PalaceActor->CanalRange()) { Fail(); return; }
        Next();
        break;
    case 6: if (Reach(0,0)) Next(); break;
    case 7: case 9:
        if (Reach(136,-4900))
        {
            if (Depth()!=1 || Nearby()==Action::FirstDown) { Fail(); return; }
            Next();
        }
        break;
    case 8:
        if (Reach(136,-850))
        {
            if (Depth() || Here.Z<65.) { Fail(); return; }
            Next();
        }
        break;
    case 10: case 15: case 16: case 17: case 18: case 19:
    {
        const int Head=GuiliuStep<=15 ? 0 : GuiliuStep<=17 ? 1 : 2;
        const FVector Targets[]={{-420,-5030,0},{0,-5450,0},{420,-5030,0}};
        if (!Reach(Targets[Head].X,Targets[Head].Y)) break;
        if (Nearby()!=Action::Rotate || NearHead()!=Head) { Fail(); return; }
        if (!Tap(EKeys::E)) break;
        if (Turning<=0 || Nearby()==Action::Rotate) { Fail(); return; }
        Next();
        break;
    }
    case 11: case 13:
        if (!Reach(0,-4970)) break;
        if (Nearby()!=Action::ResetHeads || !Prompt().Contains(TEXT("复位四首"))) { Fail(); return; }
        if (!Tap(EKeys::E)) break;
        if (HeadReset<=0 || !Prompt().Contains(TEXT("确认")) || Puzzle.Faces[0]!=0) { Fail(); return; }
        Next();
        break;
    case 12:
        if (!Tap(EKeys::Escape)) break;
        if (HeadReset>0 || Intermission || Puzzle.Faces[0]!=0) { Fail(); return; }
        Next();
        break;
    case 14:
        if (!Tap(EKeys::E)) break;
        if (HeadReset>0 || Puzzle.Faces!=Shrine{}.Faces || Nearby()==Action::ResetHeads) { Fail(); return; }
        Next();
        break;
    case 23:
        if (Puzzle.Faces!=Three || !Reload() || Depth()!=1 || Puzzle.Faces!=Three || HeadReset>0)
            { Fail(); return; }
        Next();
        GuiliuStep=30;
        Stage=15;
        TestInput=5;
        break;
    case 30:
        if (!Measuring || Puzzle.Large || Puzzle.Small) { Fail(); return; }
        if (Tap(EKeys::One)) Next();
        break;
    case 31:
        if (Puzzle.Large!=5 || Puzzle.Small) { Fail(); return; }
        if (Tap(EKeys::Five)) Next();
        break;
    case 32:
        if (!CupMenu.Stream.Active() || Puzzle.Large!=5 || Puzzle.Small) { Fail(); return; }
        if (!Tap(EKeys::Escape)) break;
        if (!CupMenu.Stream.Leave || !Measuring) { Fail(); return; }
        Next();
        break;
    case 33:
        if (Measuring || Puzzle.Large!=2 || Puzzle.Small!=3 || !Reload() || Depth()!=2 ||
            Measuring || CupMenu.Stream.Active() || CupMenu.Stream.Leave || Puzzle.Large!=2 || Puzzle.Small!=3)
            { Fail(); return; }
        Next();
        DiveStep=0;
        break;
    case 34:
        if (!Measuring || Puzzle.Large!=2 || Puzzle.Small!=3) { Fail(); return; }
        if (Tap(EKeys::Six)) Next();
        break;
    case 35: case 37:
        if (Puzzle.Large!=5 || Puzzle.Small) { Fail(); return; }
        if (!Tap(EKeys::Zero)) break;
        if (!CupMenu.ResetPending) { Fail(); return; }
        Next();
        break;
    case 36:
        if (!Tap(EKeys::Escape)) break;
        if (!Measuring || CupMenu.ResetPending || Puzzle.Large!=5 || Puzzle.Small) { Fail(); return; }
        Next();
        break;
    case 38:
        if (!Tap(EKeys::E)) break;
        if (!CupMenu.Stream.Active() || CupMenu.Stream.Key!=0) { Fail(); return; }
        Next();
        break;
    case 39:
        if (!Measuring || Puzzle.Large || Puzzle.Small || TestInput!=8) { Fail(); return; }
        Next();
        GuiliuStep=50;
        break;
    default: Fail(); break;
    }
#endif
}
