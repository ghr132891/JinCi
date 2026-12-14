#include "Court.h"
#include "Sanctum.h"
#include "SanctumHall.h"
#include "GameFramework/CharacterMovementComponent.h"

using namespace JinCi;

void ACourtRunner::FinalTest(float Dt)
{
#if !UE_BUILD_SHIPPING
    // Drive calls this after the normal encounter update. Use the same input
    // edges, motion clock, target traces and character movement as human play.
    enum { ConfirmStart, AwaitDefeat, SeekEcho, EchoSeen, InFinale };
    const int Prepared=FinalOnly ? FinalMask : 3;
    const int Expected=FinalOnly ? Prepared : SneakTest ? Sanctum::Pillar : 3;
    const bool RetryRoute=FinalOnly && Prepared==0;
    const bool Unskipped=!FinalOnly && !SneakTest;
    const auto P=GetActorLocation();
    const FVector Local=P-FVector(15000,0,7000);
    auto* Movement=GetCharacterMovement();
    auto Fail=[&](const TCHAR* Reason)
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL sanctum=%s step=%d state=%d mask=%d used=%d pos=%s life=%d mist=%d phase=%d cycle=%d clock=%.3f elapsed=%.2f"),
            Reason,FilmStep,int(Boss.State),Boss.Available,Boss.UsedMask(),*P.ToString(),
            Spirit.Life,Boss.Mist,Boss.Phase,Boss.Cycle,Boss.Time,StageTime);
        FPlatformMisc::RequestExit(false);
    };
    auto Reach=[&](double Y)
    {
        const FVector D(-360-Local.X,Y-Local.Y,0);
        const double Distance=D.Size2D();
        if (Distance<18)
        {
            if (!Movement->IsMovingOnGround()) return false;
            Movement->StopMovementImmediately();
            return true;
        }
        AddMovementInput(D.GetSafeNormal2D(),float(FMath::Min(1.,Distance/75.)));
        return false;
    };

    FilmTimer+=Dt;
    WedgeKey=PillarKey=SkipFilm=false;
    if (StageTime>490 || AskExit) { Fail(TEXT("timeout/exit")); return; }
    if (Boss.Available!=Prepared) { Fail(TEXT("preparation")); return; }
    if (FilmStep==ConfirmStart)
    {
        if (Passage>0) return;
        if (Boss.State!=SanctumState::Confirm || Boss.UsedMask()) { Fail(TEXT("confirmation")); return; }
        StartBattle();
        if (!Boss.Fighting() || Boss.Mist!=1000) { Fail(TEXT("start")); return; }
        FilmStep=RetryRoute ? AwaitDefeat : SeekEcho;
        FilmTimer=0;
        UE_LOG(LogTemp,Display,TEXT("JC_SANCTUM_BEGIN mask=%d expected=%d"),Prepared,Expected);
        return;
    }

    if (Boss.State==SanctumState::Defeat)
    {
        if (FilmStep!=AwaitDefeat || !RetryRoute || Boss.Won()) { Fail(TEXT("unexpected defeat")); return; }
        if (Passage>0) return;
        StartBattle();
        if (!Boss.Fighting() || Boss.Attempt!=2 || Boss.Mist!=1000 || Boss.UsedMask() ||
            Spirit.Life!=100 || Boss.Available!=Prepared)
        {
            Fail(TEXT("retry snapshot"));
            return;
        }
        FilmStep=SeekEcho;
        FilmTimer=0;
        UE_LOG(LogTemp,Display,TEXT("JC_SANCTUM_RETRY attempt=%u life=%d mist=%d"),Boss.Attempt,Spirit.Life,Boss.Mist);
        return;
    }
    if (Boss.State==SanctumState::Change)
    {
        SkipFilm=!Unskipped;
        return;
    }
    if (Boss.State==SanctumState::Finale)
    {
        if (FilmStep!=InFinale)
        {
            if (FilmStep!=EchoSeen || Boss.Mist || Boss.Outcome!=Expected || !Boss.Won())
            {
                Fail(TEXT("ending conditions"));
                return;
            }
            FilmStep=InFinale;
            FilmTimer=0;
            UE_LOG(LogTemp,Display,TEXT("JC_SANCTUM_ENDING used=%d natural=%d"),Boss.Outcome,int(Unskipped));
        }
        if (Unskipped)
        {
            const auto Shot=Boss.Shot();
            const double T=Boss.EndingTime;
            const auto ExpectedShot=T<3 ? SanctumShot::Lotus : T<5 ? SanctumShot::EmptyLock :
                T<7 ? SanctumShot::Bronze : SanctumShot::Bridge;
            if (Shot!=ExpectedShot) Fail(TEXT("film shot"));
        }
        else SkipFilm=true;
        return;
    }
    if (Boss.State==SanctumState::Cleared)
    {
        if (Passage>0) return;
        if (FilmStep!=InFinale || !Won || Boss.Outcome!=Expected || FMath::Abs(P.X)>6200 ||
            (Unskipped && FilmTimer<11.9f)) { Fail(TEXT("return")); return; }
        UE_LOG(LogTemp,Display,TEXT("JC_SANCTUM_PASS mask=%d used=%d attempts=%u film=%.2f life=%d"),
            Prepared,Boss.Outcome,Boss.Attempt,FilmTimer,Spirit.Life);
        ++Stage;
        StageTime=0;
        return;
    }
    if (!Boss.Fighting()) { Fail(TEXT("inactive")); return; }
    if (Passage>0) return;

    if (FilmStep==AwaitDefeat)
    {
        // One deliberately unprotected opening. Neither vitality nor damage
        // is scripted; the real pulse, flood and water ticks cause the defeat.
        Reach(0);
        if (FilmTimer>55) Fail(TEXT("expected defeat"));
        return;
    }
    if (Boss.UsedMask()&~Expected) { Fail(TEXT("unrequested tool")); return; }
    if (Boss.UsedMask()!=Expected)
    {
        // Main traversal uses G, waits out the change, then uses Q. The
        // dedicated both-tools route reverses the order. The stealth traversal
        // leaves the acquired wedge untouched, including in the final film.
        if ((Expected&Sanctum::Pillar) && !Boss.Broken &&
            (!FinalOnly || !(Expected&Sanctum::Wedge) || Boss.Clean)) PillarKey=true;
        else WedgeKey=true;
        Reach(0);
        return;
    }

    if (FilmStep==SeekEcho && Spirit.SpentEcho)
    {
        FilmStep=EchoSeen;
        UE_LOG(LogTemp,Display,TEXT("JC_SANCTUM_ECHO phase=%d mist=%d"),Boss.Phase,Boss.Mist);
    }

    // Descend only in the final second of an ebb. From the upper edge this
    // leaves time to cross each tread before the next double ring resolves.
    const double T=Boss.Time;
    const int Side=Boss.SafeSide() ? Boss.SafeSide() : -1;
    if (T>=5.65 && T<Boss.Period()-1.)
    {
        Reach(520.*Side);
        if (T>=8 && T<8+Dt &&
            (ASanctumHall::Side(Local.X,Local.Y)!=Side || Local.Z<155))
        {
            Fail(TEXT("missed high step"));
        }
        return;
    }

    const bool Ready=Reach(0);
    Locked=13;
    if (!Spirit.Ready() || !Movement->IsMovingOnGround()) return;
    if (T>=1.88 && T<2 && Spirit.Breath>=15 && Local.Size2D()<=Sanctum::Reach)
    {
        BeginMotion(MoveKind::Echo,FVector::ZeroVector);
        return;
    }
    if (Ready && T>=2 && T<5.48 && Boss.Open() && Spirit.Breath>=12)
        BeginMotion(MoveKind::Seal,FVector::ZeroVector);
#endif
}
