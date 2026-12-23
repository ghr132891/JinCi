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
    const bool ToCanal=ArchiveRead && FParse::Param(FCommandLine::Get(),TEXT("JinCiShixiaCanal"));
    if (ToCanal && ArchiveFrame>420)
    {
        // Resume on the same stone, back away from the puppet, turn
        // towards the gate and cross the third channel on foot.
        const int I=ArchiveFrame-421;
        const bool Retry=FParse::Param(FCommandLine::Get(),TEXT("JinCiMohuiCanal"));
        const bool Second=Retry && FParse::Param(FCommandLine::Get(),TEXT("JinCiQupanCanal"));
        const bool First=Second && FParse::Param(FCommandLine::Get(),TEXT("JinCiQuchiCanal"));
        const int Frames=First ? 1660 : Second ? 1340 : Retry ? 790 : 616;
        const bool Study=Second && FParse::Param(FCommandLine::Get(),TEXT("JinCiTaimuStudy"));
        const bool Turn=Study && FParse::Param(FCommandLine::Get(),TEXT("JinCiTaimuTurn"));
        const bool Render=Study && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        if (I>=Frames)
        {
            // After the actual walk, inspect near and distant courtyard details.
            if (Render && !Turn)
            {
                const int At=I-Frames;
                if (At==0 && PC.GetHUD()) PC.GetHUD()->bShowHUD=false;
                if (At==0) ArtCamera({-11240,-5600,3770},{-10520,-5600,3780},75);
                if (At==36) ArtCamera({-14900,-5600,3770},{-10520,-5600,3780},75);
                if (At==72) ArtCamera({-12650,-7390,3770},{-12650,-7890,3740},75);
                if (At==108) ArtCamera({-12650,-4930,3770},{-12650,-7890,3740},75);
                if (At<144 && At%36==32)
                    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Yard_%d"),At/36),false,false);
                if (At==144) FPlatformMisc::RequestExit(false);
            }
            return;
        }
        auto Hold=[&](FKey Key,int Start,int End)
        {
            if (I==Start || I==End)
                PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,I==Start ? IE_Pressed : IE_Released,I==Start ? 1.f : 0.f));
        };
        if (Turn)
        {
            // Do not inject a target yaw. Hold, release midway, then finish
            // using the same keyboard path as the player after F9.
            Hold(EKeys::Q,4,14);
            Hold(EKeys::Q,29,86);
            Hold(EKeys::W,95,583);
            const auto P=GetActorLocation();
            const auto* Cue=YardHint(true);
            UE_LOG(LogTemp,Display,TEXT("JC_TAIMU_TURN i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f goal=[%s] tip=[%s]"),
                I,P.X,P.Y,P.Z,PC.GetControlRotation().Yaw,PC.GetControlRotation().Pitch,*ApproachGoal(),Cue ? Cue : TEXT(""));
            if (Render && (I==2 || I==21 || I==47 || I==84 || I==230 || I==470 || I==556 || I==612))
                FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Turn_%d"),I),false,false);
            if (I==619)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_TAIMU_END life=%d lessons=%d pages=%d locked=%d failed=%d"),
                    int(Spirit.Life),int(Intro.Lessons),Intro.Count(),Locked,int(SaveFailed));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        Hold(EKeys::S,0,360);
        Hold(EKeys::D,4,12);
        const bool Timed=Retry && FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        Hold(EKeys::W,405,Retry ? 511 : 593);
        double Yaw=180.*FMath::SmoothStep(366.,401.,double(I));
        double Pitch=-12.;
        if (Retry)
        {
            Hold(EKeys::S,511,552);
            Hold(EKeys::W,635,757);
            Yaw-=90.*(FMath::SmoothStep(565.,581.,double(I))-FMath::SmoothStep(587.,608.,double(I)));
            Pitch-=23.*(FMath::SmoothStep(594.,623.,double(I))-FMath::SmoothStep(687.,730.,double(I)));
        }
        if (Second && I>=780)
        {
            const double Sign=FParse::Param(FCommandLine::Get(),TEXT("JinCiQupanSouth")) ? -1. : 1.;
            auto Pan=[I](double A,double B,double C,double D)
            {
                return FMath::SmoothStep(A,B,double(I))-FMath::SmoothStep(C,D,double(I));
            };
            Yaw-=Sign*(90.*Pan(782.,811.,1047.,1069.)+35.*Pan(907.,920.,932.,949.));
            Pitch-=18.*Pan(893.,920.,932.,952.);
            Hold(EKeys::W,818,908);
            Hold(EKeys::S,952,1042);
            Hold(EKeys::W,1070,1138);
            Hold(EKeys::S,1138,1168);
            Yaw-=90.*Pan(1172.,1190.,1199.,1220.);
            Hold(EKeys::W,1230,1310);
            if (First)
            {
                Hold(EKeys::W,1339,1450);
                Hold(EKeys::S,1450,1485);
                Hold(EKeys::W,1510,1580);
            }
        }
        PC.SetControlRotation(FRotator(Pitch,Yaw,0.));
        if (!WalkIn || SaveFailed || ContinueMenu || Locked>=0 || Intro.Warning>0 || Spirit.Life!=100 ||
            Intro.Lessons!=3 || Intro.Count()!=2)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL invalid canal recovery"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const auto At=GetActorLocation();
        const auto* Tip=YardHint(true);
        UE_LOG(LogTemp,Display,TEXT("JC_SHIXIA_WALK i=%d x=%.2f y=%.2f z=%.2f yaw=%.1f goal=[%s] tip=[%s] game_frame=%llu"),
            I,At.X,At.Y,At.Z,Yaw,*ApproachGoal(),Tip ? Tip : TEXT(""),static_cast<unsigned long long>(GFrameCounter));
        const bool Capture=Study ?
            (I==10 || I==60 || I==120 || I==180 || I==230 || I==280 || I==340 || I==366 ||
             I==380 || I==398 || I==420 || I==583 || I==924 || I==1308) :
            Second ?
            (I==490 || I==556 || I==583 || I==675 || I==705 || I==775 || I==811 || I==835 || I==866 ||
             I==894 || (I>=908 && I<=934 && I%2==0) || I==958 || I==993 || I==1059 || I==1104 ||
             I==1144 || I==1172 || I==1195 || I==1225 || I==1261 || I==1308 || I==1339) :
            Retry ?
            (I==340 || I==415 || I==490 || I==510 || I==517 || I==540 || I==556 || I==583 || I==603 ||
             (I>=622 && I<=636) || I==653 || (I>=666 && I<=707 && I%3==0) || I==724 || I==775) :
            (I==12 || I==207 || I==325 || I==340 || I==382 || I==415 || I==475 || I==490 || I==517 || I==603);
        if (Capture && !Timed && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi")))
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Canal_%03d"),I),false,false);
        if (I+1==Frames)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_SHIXIA_END frames=%d life=100 pages=2 lessons=3"),I+1);
            if (!Timed && !Render) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    // Extra keyboard edges only in the isolated two-process fixture. On
    // an empty card neither shortcut may start a journey or write a slot.
    const bool BookKeys=FParse::Param(FCommandLine::Get(),TEXT("JinCiYingcuiBooks"));
    if (BookKeys && !ArchiveRead && ArchiveFrame<60)
    {
        if (ArchiveFrame==12 || ArchiveFrame==30)
        {
            ArchiveKey=ArchiveFrame==12 ? EKeys::F8 : EKeys::F9;
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(ArchiveKey,IE_Pressed,1.f));
        }
        if (ArchiveFrame==21 || ArchiveFrame==39)
        {
            const auto* Expected=ArchiveFrame==21 ? TEXT("此旅程没有可用的手动记录") : TEXT("暂无自动档，按 E 开始旅程");
            bool Empty=true;
            for (const auto* Suffix:{TEXT("_A"),TEXT("_B"),TEXT("_M"),TEXT("_N")})
                Empty&=!UGameplayStatics::DoesSaveGameExist(JournalName(0)+Suffix,0);
            if (!ContinueMenu || AskRestart || Cursor!=0 || !Empty || MessageFor<=0 || Notice!=Expected)
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL empty card key frame=%d empty=%d notice=[%s]"),ArchiveFrame,int(Empty),*Notice);
                FPlatformMisc::RequestExit(false);
            }
            else UE_LOG(LogTemp,Display,TEXT("JC_YINGCUI_BOOK key=F%d empty=1 notice=[%s]"),ArchiveFrame==21 ? 8 : 9,*Notice);
        }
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
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiHananArchive")))
    {
        const bool New=!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldHanan"));
        UE_LOG(LogTemp,Display,TEXT("JC_HANAN_BOOK read=%d step=%d lessons=%d pages=%d lock=%d rest=%d wave=%.3f x=%.1f goal=[%s]"),
            ArchiveRead,Step,Intro.Lessons,Intro.Count(),Locked,AtRest(),Intro.Warning,GetActorLocation().X,
            WalkIn ? *ApproachGoal() : TEXT(""));
        if (!Step)
        {
            if (!ContinueMenu || Cursor!=0 || Cards[0].Valid!=ArchiveRead ||
                (ArchiveRead && (!Cards[0].Manual || Cards[0].Pages!=2 ||
                 Cards[0].Place!=(New ? TEXT("水镜台 · 回第三渠") : TEXT("水镜台"))))) { Fail(); return; }
            Press(EKeys::E);
            return;
        }
        if (!WalkIn || ContinueMenu || Spirit.Life!=100) { Fail(); return; }
        if (!ArchiveRead)
        {
            if (Step==1)
            {
                if (!AtRest() || !VerifyPriorJournals()) { Fail(); return; }
                OpenApproach(true);
                Intro.Note(1);
                SetActorLocation({-20127,0,3692.15},false,nullptr,ETeleportType::TeleportPhysics);
                PC.SetControlRotation(FRotator(-9.,0.,0.));
            }
            if (Step==2) Press(EKeys::F);
            if (Step==3) Press(EKeys::LeftMouseButton);
            if (Step==6)
            {
                if (Locked!=23 || Intro.Lessons!=3 || Intro.Warning<=0 || AtRest()) { Fail(); return; }
                Press(EKeys::F);
            }
            if (Step==7)
            {
                if (!AtRest() || Intro.Warning>0 || !ApproachGoal().Contains(TEXT("第三渠"))) { Fail(); return; }
                Press(EKeys::F5);
            }
            if ((Step==7 || Step==8) && FParse::Param(FCommandLine::Get(),TEXT("JinCiMohuiCanal")) &&
                !FParse::Param(FCommandLine::Get(),TEXT("nullrhi")))
                FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Manual_%d"),Step),false,false);
            if (Step==8) Intro.Note(0); // Distinguish the next autosave from the manual one.
            if (Step==9)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_HANAN_WRITE manual=1 auto=2"));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if (Intro.Lessons!=3 || !Intro.Has(1) || Intro.Count()!=(Step>=2 && Step<=5 ? 1 : 2) ||
            FMath::Abs(GetActorLocation().X+20370.)>2.) { Fail(); return; }
        if (Step==1 || Step==2 || Step==5 || Step==6)
        {
            if (!AtRest() || Locked>=0 || Intro.Warning>0 || !PaperTip().Contains(TEXT("按 F 继续")) ||
                ApproachGoal().Contains(TEXT("第三渠"))!=New) { Fail(); return; }
        }
        if (Step==1) Press(EKeys::F8);
        if (Step==2) Press(EKeys::F);
        if (Step==3 && (Locked!=23 || Intro.Warning<=0 || AtRest())) { Fail(); return; }
        if (Step==4) Press(EKeys::F);
        if (Step==5) Press(EKeys::F9);
        if (Step==6)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_HANAN_RESUME manual=1 auto=2 lessons=3 retry=1 canal=%d"),int(New));
            if (!ToCanal) FPlatformMisc::RequestExit(false);
        }
        return;
    }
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
        Press(BookKeys ? EKeys::F8 : EKeys::M);
        return;
    case 3:
        if (ContinueMenu || Intro.Rubbings!=1 || !WalkIn || !Won) { Fail(); return; }
        if (BookKeys) UE_LOG(LogTemp,Display,TEXT("JC_YINGCUI_BOOK key=F8 manual=1 restored=1"));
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
