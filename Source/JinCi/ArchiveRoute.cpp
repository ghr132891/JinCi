#include "Court.h"
#include "TempleWalk.h"
#include "Camera/CameraTypes.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Crc.h"

// Two independent game processes. Exercise the same input edges, menu state,
// persistence and landing rules as normal play. Fixtures never use real slots.
void ACourtRunner::ArchiveStep(APlayerController& PC)
{
#if !UE_BUILD_SHIPPING
    if (!ArchiveTest || !Testing || !Profile.StartsWith(TEXT("JinCi_ArchiveTest_"))) return;
    if (ArchiveKey.IsValid())
    {
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(ArchiveKey,IE_Released,0.f));
        ArchiveKey=FKey();
    }
    // Leave enough time for the spawn fade and capsule to settle between inputs.
    ++ArchiveFrame;
    // Optional rendered branch of the isolated write fixture. The normal test
    // still performs the complete keyboard sequence and two-process recovery.
    if (!ArchiveRead && ArchiveFrame>=155 && FParse::Param(FCommandLine::Get(),TEXT("JinCiGateStudy")))
    {
        if (ContinueMenu || CurrentBook!=1 || !WalkIn || !AtRest())
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL gate study requires new journey at rest"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const int32 At=ArchiveFrame-155;
        if (At<120)
        {
            const double Yaw=34.*FMath::SmoothStep(0.,36.,double(At))-
                68.*FMath::SmoothStep(46.,108.,double(At));
            PC.SetControlRotation(FRotator(-9.,Yaw,0.));
        }
        if (At==120)
        {
            if (auto* HUD=PC.GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-29940,447,3768},{-29635,790,3643},68);
        }
        if (At==170) ArtCamera({-29875,-372,3725},{-29630,-730,3640},68);
        if (At==220) ArtCamera({-29846,920,3690},{-29662,921,3636},52);
        if (At==0 || At==41 || At==76 || At==116 || At==163 || At==213 || At==263)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_JIANSHI frame=%d yaw=%.2f"),At,PC.GetControlRotation().Yaw);
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Gate%d"),At),false,false);
        }
        if (At==271)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_JIANSHI_END frames=7"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (ArchiveFrame%60!=0) return;
    const int Step=ArchiveFrame/60-1;
    auto Press=[&](FKey Key)
    {
        ArchiveKey=Key;
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
    };
    auto Fail=[&]()
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL archive=%d step=%d menu=%d ask=%d cursor=%d current=%d mask=%d stage=%d grounded=%d"),
            ArchiveRead,Step,ContinueMenu,AskRestart,Cursor,CurrentBook,Intro.Rubbings,int(Progress.Phase),AtRest());
        FPlatformMisc::RequestExit(false);
    };
    auto Seed=[&](int Id)
    {
        const int Version=Id+1;
        TArray<uint8> D;
        D.SetNumZeroed(Version==1 ? 19 : Version==2 ? 21 : 25);
        D[0]='J'; D[1]='C'; D[2]=uint8(Version);
        D[3]=3; D[4]=3; D[6]=1;
        if (Version>=2) { D[17]=1; D[18]=11; D[15]=1; D[19]=4; D[20]=4; }
        if (Version==3) { D[21]=1; D[22]=1; D[23]=3; D[24]=2; }
        auto Append=[&](uint32 V){ for (int I=0;I<4;I++) D.Add(uint8(V>>(8*I))); };
        Append(1);
        Append(FCrc::MemCrc32(D.GetData(),D.Num()));
        return UGameplayStatics::SaveDataToSlot(D,JournalName(Id)+TEXT("_A"),0);
    };
    if (SaveFailed) { Fail(); return; }
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiGuilianArchive")))
    {
        auto Centre=[&]()
        {
            const auto At=GetActorLocation();
            return !ContinueMenu && !WalkIn && LotusRest && At.SizeSquared2D()<4. &&
                FMath::Abs(At.Z-107.65)<1. && AtRest() && Locked<0;
        };
        UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_BOOK step=%d resume=%d rest=%d at=%s"),
            Step,int(ArchiveRead),int(LotusRest),*GetActorLocation().ToString());
        if (!Step)
        {
            if (!ContinueMenu || Cursor!=0 || Cards[0].Valid!=ArchiveRead ||
                (ArchiveRead && (!Cards[0].Manual || Cards[0].Place!=TEXT("飞梁莲心") ||
                 Cards[0].ManualDetail.IsEmpty()))) { Fail(); return; }
            Press(EKeys::E);
            return;
        }
        if (!ArchiveRead)
        {
            if (Step==1)
            {
                if (ContinueMenu || !WalkIn || !AtRest() || !VerifyPriorJournals()) { Fail(); return; }
                ReturnToStart(true);
                Bells[0].Clean(100); Bells[1].Clean(100);
                Progress.Phase=JinCi::PondPhase::Exposed;
                Drain=3.5f;
                Sync();
                SetActorLocation({100,0,-602},false,nullptr,ETeleportType::TeleportPhysics);
            }
            if (Step==2)
            {
                if (LotusRest || AtRest()) { Fail(); return; }
                SetActorLocation({110,30,112},false,nullptr,ETeleportType::TeleportPhysics);
            }
            if (Step==3)
            {
                if (!LotusRest || !AtRest()) { Fail(); return; }
                Intro.Note(3);
                Press(EKeys::F5);
            }
            if (Step==4) Intro.Note(2);
            if (Step==5) Press(EKeys::P);
            if (Step==6)
            {
                if (!ContinueMenu || !Cards[0].Manual || Cards[0].Pages!=2 ||
                    Cards[0].Place!=TEXT("飞梁莲心")) { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_WRITE lower=0 manual=1 auto=2"));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if (!Centre() || !Intro.Has(3) || Intro.Count()!=(Step==2 ? 1 : 2)) { Fail(); return; }
        if (Step==1) Press(EKeys::F8);
        if (Step==2) Press(EKeys::F9);
        if (Step==3)
        {
            SetActorLocation({-620,0,95},false,nullptr,ETeleportType::TeleportPhysics);
            Press(EKeys::R);
        }
        if (Step==4)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_RESUME manual=1 auto=2 retry=1"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (!ArchiveRead)
    {
        // The title framing must end on selection, even if the player
        // immediately reopens the list and the overwrite confirmation.
        if (Step<=5)
        {
            FMinimalViewInfo View,Follow;
            CalcCamera(0.f,View);
            Super::CalcCamera(0.f,Follow);
            const bool Restored=View.Location.Equals(Follow.Location,.01) &&
                View.Rotation.Equals(Follow.Rotation,.01) && View.FOV==Follow.FOV;
            if (Step<2 ? (Restored || View.FOV!=82.f) : !Restored) { Fail(); return; }
        }
        switch (Step)
        {
        case 0:
            for (const auto& Card:Cards)
                if (Card.Valid || Card.Damaged) { Fail(); return; }
            Press(EKeys::Down);
            return;
        case 1:
            if (Cursor!=1) { Fail(); return; }
            Press(EKeys::E);
            return;
        case 2:
            if (ContinueMenu || CurrentBook!=1 || !AtRest()) { Fail(); return; }
            Press(EKeys::P);
            return;
        case 3:
            if (!ContinueMenu || !Cards[1].Valid || !FromPlay) { Fail(); return; }
            Press(EKeys::P);
            return;
        case 4:
            if (!AskRestart) { Fail(); return; }
            Press(EKeys::R);
            return;
        case 5:
            if (!ContinueMenu || AskRestart) { Fail(); return; }
            // Replace only this test's own freshly created record with v2.
            if (!Seed(0) || !Seed(1) || !Seed(2)) { Fail(); return; }
            ListJourneys(false);
            if (!Cards[0].Valid || !Cards[1].Clear || Cards[2].Pages!=1) { Fail(); return; }
            Press(EKeys::Up);
            return;
        case 6:
            if (Cursor!=2) { Fail(); return; }
            Press(EKeys::E);
            return;
        case 7:
            if (ContinueMenu || !Won || !AtRest() || Intro.Lessons!=3 || !Intro.Knows(0) ||
                !WalkIn || Intro.Rubbings!=1 || Locked>=0 || Intro.Warning>0) { Fail(); return; }
            Press(EKeys::F5);
            return;
        case 8:
            Intro.Note(1);
            return;
        case 9:
            Press(EKeys::P);
            return;
        case 10:
            if (!ContinueMenu || !Cards[2].Manual || Cards[2].Pages!=2) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_ARCHIVE Write keyboard=1 migrated=3 auto=2 manual=1"));
            FPlatformMisc::RequestExit(false);
            return;
        default: Fail(); return;
        }
    }
    switch (Step)
    {
    case 0:
        if (Cursor!=2 || !Cards[2].Manual || Cards[2].Pages!=2 || !Cards[2].Clear) { Fail(); return; }
        Press(EKeys::E);
        return;
    case 1:
        if (ContinueMenu || !WalkIn || Intro.Rubbings!=3 || !Won || !Sluice) { Fail(); return; }
        Press(EKeys::P);
        return;
    case 2:
        if (!ContinueMenu || Cursor!=2) { Fail(); return; }
        Press(EKeys::M);
        return;
    case 3:
        if (ContinueMenu || Intro.Rubbings!=1 || !WalkIn || !Won) { Fail(); return; }
        Press(EKeys::F9);
        return;
    case 4:
        if (ContinueMenu || Intro.Rubbings!=3 || !WalkIn || !Won) { Fail(); return; }
        Press(EKeys::P);
        return;
    case 5: Press(EKeys::Down); return;
    case 6:
        if (Cursor!=0) { Fail(); return; }
        Press(EKeys::E);
        return;
    case 7:
        if (ContinueMenu || CurrentBook!=0 || Won || WalkIn || !Progress.PillarReady || !Crown.Won()) { Fail(); return; }
        Press(EKeys::P);
        return;
    case 8: Press(EKeys::Down); return;
    case 9:
        if (Cursor!=1) { Fail(); return; }
        Press(EKeys::E);
        return;
    case 10:
        if (ContinueMenu || CurrentBook!=1 || !Won || !Sluice || Watch.Mask()!=4 || !Progress.PillarReady)
        { Fail(); return; }
        Press(EKeys::P);
        return;
    case 11:
        if (!ContinueMenu || Cursor!=1 || !Cards[0].Stamp || !Cards[1].Stamp || !Cards[2].Stamp) { Fail(); return; }
        for (int Id=0;Id<3;Id++)
            for (const auto* Suffix : {TEXT("_A"),TEXT("_B"),TEXT("_M"),TEXT("_N")})
            {
                const FString Slot=JournalName(Id)+Suffix;
                if (UGameplayStatics::DoesSaveGameExist(Slot,0) && !UGameplayStatics::DeleteGameInSlot(Slot,0))
                { Fail(); return; }
            }
        UE_LOG(LogTemp,Display,TEXT("JC_ARCHIVE Resume keyboard=1 migrated=1,2,3 manual=1 auto=2 isolated=1 f9_after_manual=1"));
        FPlatformMisc::RequestExit(false);
        return;
    default: Fail(); return;
    }
#endif
}
