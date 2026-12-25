#include "Court.h"
#include "Xisuo.h"
#include "Sansuo.h"
#include "Beilang.h"
#include "GateProcession.h"
#include "InputKeyEventArgs.h"
#include "RafterGallery.h"
#include "Liangyin.h"
#include "GardenEdition.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

using namespace JinCi;

namespace Loft
{
    const FVector Entry(1800,3950,4600);
}

CanopyInput ACourtRunner::LoftInput() const
{
    CanopyInput I;
    const FVector P=GetActorLocation();
    I.X=P.X; I.Y=P.Y; I.Z=P.Z-90;
    I.Grounded=GetCharacterMovement()->IsMovingOnGround();
    I.Quiet=Quiet;
    I.Interrupted=!Spirit.Ready() || Passage>0;
    I.Visible0=CanSee(8,910);
    I.Visible1=CanSee(9,910);
    I.Holding=LeverHeld && !I.Interrupted && GetVelocity().SizeSquared2D()<2500 && Crown.NearBird(I)<0;
    return I;
}

void ACourtRunner::OpenLoft()
{
    if (Gallery || !Routes(Progress).UpperVent || Crown.Won()) return;
    Gallery=GetWorld()->SpawnActor<ARafterGallery>();
    if (!Gallery) return;
    BackFromLoft=false;
    PaintBudget=0.f;
#if WITH_EDITOR
    if (JinCiGarden::Variant().Dancai && FApp::CanEverRender())
    {
        Gallery->PendingPaint(true);
        PaintBudget=1.5f;
    }
#endif
    Gallery->Build();
    WestTrial=0;
    Crown.Reset();
    WindSeconds=0;
    LastBoard=Loft::Entry;
    WeightTime=-1;
    Gallery->Refresh(Crown,Time,WeightTime);
    Pass(LastBoard,0,TEXT("千手木伶  ·  绕行中庭，寻找三枚铃穗"));
    UE_LOG(LogTemp,Display,TEXT("JC_RAFTERS ready=%d"),Gallery->Ready());
}

void ACourtRunner::CloseLoft()
{
    if (IsValid(Gallery)) Gallery->Destroy();
    BackFromLoft=false;
    Gallery=nullptr;
    WindSeconds=0;
    WeightTime=-1;
    Crown.Reset();
}

void ACourtRunner::LoftHit(int Id)
{
    if (Id>=10)
    {
        if (Crown.Active!=Id-10 || !Crown.Delay()) return;
        Flash(TEXT("风铃应声  ·  下一轮预警延长一秒"));
        Sound(Cue::Chime,FocusPoint(Id));
    }
    else
    {
        if (!Crown.Clean(Id-8,25)) return;
        if (!Crown.Birds[Id-8].Mist)
        {
            Flash(TEXT("羽人归静"));
            Sound(Cue::Clear,FocusPoint(Id));
        }
        UE_LOG(LogTemp,Display,TEXT("JC_FEATHER id=%d mist=%d"),Id-8,Crown.Birds[Id-8].Mist);
    }
    EffectLocation=FocusPoint(Id);
    FlashFor=.36f;
}

void ACourtRunner::LoftStep(float Dt)
{
    if (WeightTime>=0 && WeightTime<1.2f)
    {
        WeightTime=FMath::Min(WeightTime+Dt,1.2f);
        if (WeightTime>=1.2f)
        {
            Sound(Cue::Clear,{2900,3950,4600});
            Flash(TEXT("木伶归静  ·  回东侧青环布置盘龙柱"),3);
        }
    }
    const auto I=LoftInput();
    if (I.Grounded && FMath::Abs(I.Z-4600)<12)
    {
        // Save points lie safely away from inner ledges and the outer balustrade.
        if (I.X<1990 || I.X>3810)
        {
            const double Row=FMath::Clamp(I.Y,3100.f,4800.f);
            LastBoard={I.X<1990 ? 1800. : 4000.,I.X>3810 && Gallery->HasWestGap() ? Xisuo::SafeRow(Row) : Row,4600};
        }
        else if (I.Y<3290 || I.Y>4610) LastBoard={I.X,I.Y<3290 ? 3100. : 4800.,4600};
    }
    WindSeconds=0;
    if (PaintBudget>0.f)
    {
        const int Pending=Gallery->PendingPaint(false);
        const bool Entry=I.Grounded && !I.Holding && FMath::Abs(I.X-1800)<180 &&
            FMath::Abs(I.Y-3950)<300 && FMath::Abs(I.Z-4600)<30;
        const float Remaining=PaintBudget;
        Dt=Liangyin::EntryDelta(PaintBudget,Dt,Pending>0,Entry);
        if (PaintBudget>0.f) return;
        UE_LOG(LogTemp,Display,TEXT("JC_DANCAI_RELEASE pending=%d waited=%.3f delta=%.3f entry=%d"),
            Pending,1.5f-Remaining,Dt,int(Entry));
    }
    const bool Fall=I.Z<4340;
    if (Fall)
    {
        Spirit.Life=FMath::Max(0,Spirit.Life-10);
        Crown.Step(Dt,I);
        Sound(Cue::Surge,LastBoard);
        UE_LOG(LogTemp,Display,TEXT("JC_LOFT_FALL mask=%d life=%d"),Crown.Mask,Spirit.Life);
    }
    else
    {
        const bool Ring=Crown.Warning<=0;
        const auto H=Crown.Step(Dt,I);
        WindSeconds=Crown.WindThreat(I);
        if (Ring && Crown.Warning>0) Sound(Cue::Chime,FocusPoint(Crown.Active+10),.7f);
        if (H.Knot>=0)
        {
            Sound(Cue::Chime,FocusPoint(10+H.Knot));
            Flash(FString::Printf(TEXT("铃索已解    %d / 3"),Crown.Count()));
            UE_LOG(LogTemp,Display,TEXT("JC_KNOT id=%d mask=%d"),H.Knot,Crown.Mask);
        }
        if (H.Victory)
        {
            Sound(Cue::Wheel,{2900,3950,4600});
            WeightTime=0;
            UE_LOG(LogTemp,Display,TEXT("JC_WEIGHT_DROP mask=%d armed=%d"),Crown.Mask,int(Progress.PillarReady));
            Flash(TEXT("三索尽解  ·  配重落下"));
        }
        if (H.Damage)
        {
            Bell Proxy;
            const bool Rain=H.Source==2;
            const auto Result=Spirit.Wave(Proxy,true,H.Damage,false);
            if (Result==WaveResult::Hurt)
            {
                if (Rain) Spirit.Invulnerable=.45f; // Keep the next half-second pulse independent.
                Sound(Cue::Splash,GetActorLocation(),.72f);
                Flash(Rain ? TEXT("浊雨  ·  生命 −5") : TEXT("风痕  ·  生命 −15"),.65f);
            }
            if (Result==WaveResult::Evaded) Flash(TEXT("避开风雨"),.65f);
        }
    }
    if (!Spirit.Life)
    {
        Spirit={};
        WindSeconds=0;
        Crown.Reset();
        LastBoard=Loft::Entry;
        Pass(LastBoard,0,Crown.Won() ? TEXT("回到东侧青环  ·  木伶已归静") : TEXT("回到梁廊入口  ·  三索复位"));
    }
    else if (Fall)
    {
        Spirit.Motion=MoveKind::Idle;
        Pass(LastBoard,GetControlRotation().Yaw,TEXT("失足  ·  生命 −10  ·  已解悬索保留"));
    }
}

void ACourtRunner::LoftTest(float Dt)
{
#if !UE_BUILD_SHIPPING
    LoftTimer+=Dt;
    const auto P=GetActorLocation();
    auto Fail=[&]()
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL loft=%d pos=%s life=%d mask=%d bird=%d action=%d"),
            LoftStage,*P.ToString(),Spirit.Life,Crown.Mask,Crown.BirdMask(),int(Nearby()));
        FPlatformMisc::RequestExit(false);
    };
    if (LoftTimer>19) { Fail(); return; }
    if (Passage>0) return;
    auto Next=[&]()
    {
        UE_LOG(LogTemp,Display,TEXT("JC_LOFT %d pos=%s mask=%d t=%.2f"),LoftStage,*P.ToString(),Crown.Mask,LoftTimer);
        ++LoftStage;
        LoftTimer=0;
        LeverHeld=false;
    };
    auto Reach=[&](double X,double Y)
    {
        const FVector D(X-P.X,Y-P.Y,0);
        if (D.Size()<20) { GetCharacterMovement()->StopMovementImmediately(); return true; }
        AddMovementInput(D.GetSafeNormal(),FMath::Min(1.,D.Size()/85));
        return false;
    };
    auto Walk=[&](double X,double Y){ if (Reach(X,Y)) Next(); };
    auto Hold=[&](int Id,double X,double Y)
    {
        if (Crown.Mask&(1<<Id)) { Next(); return; }
        LeverHeld=Reach(X,Y) && Nearby()==Action::Unknot;
    };
    static const int Trial=[]()
    {
        int N=0;
        FParse::Value(FCommandLine::Get(),TEXT("JinCiSansuo="),N);
        return N;
    }();
    if (Trial && LoftStage!=0 && LoftStage!=11)
    {
        if (Trial<1 || Trial>6 || !SneakTest || !Progress.HasWedge || !Below.Won()) { Fail(); return; }
        const auto& Order=Sansuo::Orders[Trial-1];
        auto* PC=CastChecked<APlayerController>(Controller);
        auto Tap=[&](FKey Key)
        {
            if (!PC->WasInputKeyJustPressed(Key))
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
                return false;
            }
            Controls(*PC,Dt);
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
            return true;
        };
        if (LoftStage<=4)
        {
            if (!Gallery || Progress.PillarReady || Crown.Mask!=Sansuo::Mask(Order,Crown.Count()))
                { Fail(); return; }
            if (Crown.Count()==LoftStage)
            {
                // A released knot must stop being an interaction immediately.
                if (Nearby()==Action::Unknot || Crown.Hold) { Fail(); return; }
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Released,0.f));
                Next();
                return;
            }
            if (Crown.Count()!=LoftStage-1) { Fail(); return; }
            const int Goal=Sansuo::Goal(Order,Crown.Count());
            const auto& Turn=Sansuo::Ring[WestTrial];
            if (WestTrial!=Goal)
            {
                if (Reach(Turn.X,Turn.Y)) WestTrial=Sansuo::Toward(WestTrial,Goal);
                return;
            }
            if (!Reach(Goal==4 ? 3840. : Turn.X,Turn.Y)) return;
            if (!Goal)
            {
                if (WeightTime<1.2f) return;
                if (!Crown.Won() || Nearby()!=Action::LeaveGallery) { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_SANSUO order=%d%d%d mask=7 pillar=0"),Order[0],Order[1],Order[2]);
                LoftStage=11;
                LoftTimer=0;
                return;
            }
            if (Crown.NearKnot(LoftInput())!=Order[Crown.Count()]) { Fail(); return; }
            if (!PC->IsInputKeyDown(EKeys::E))
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Pressed,1.f));
            Controls(*PC,Dt);
            return;
        }
        if (Gallery || !Crown.Won() || Progress.PillarReady!=(LoftStage>=28)) { Fail(); return; }
        switch (LoftStage)
        {
        case 12:
            if (Nearby()!=Action::Pillar || Sluice) { Fail(); return; }
            Next();
            break;
        case 13:
            if (!Reach(3090,2350) || Nearby()!=Action::Latch || !Tap(EKeys::E)) return;
            if (!Sluice || Progress.PillarReady) { Fail(); return; }
            Next();
            break;
        case 14: case 28: Walk(1000,2330); break;
        case 15: case 29: Walk(1000,570); break;
        case 16: case 30: Walk(1450,570); break;
        case 17:
            if (!Surface->BypassOpen()) { Fail(); return; }
            if (!Reach(3130,625)) return;
            if (!Watch.Foes[2].Mist) { Next(); break; }
            if (Watch.OnTile() && Nearby()==Action::FlushTile) Use();
            break;
        case 18:
            if (!Reach(4550,0) || Nearby()!=Action::Enter) return;
            if (!Prompt().Contains(TEXT("未布柱"))) { Fail(); return; }
            if (Tap(EKeys::E)) Next();
            break;
        case 19:
            if (!Hall || Boss.Available!=Sanctum::Wedge || Boss.State!=SanctumState::Confirm)
                { Fail(); return; }
            if (Tap(EKeys::E)) Next();
            break;
        case 20:
            if (!Hall || !Boss.Fighting()) { Fail(); return; }
            if (Tap(EKeys::G)) Next();
            break;
        case 21:
            if (!Hall || Boss.Broken || Boss.UsedMask() || !Notice.Contains(TEXT("未布柱"))) { Fail(); return; }
            if (!Tap(EKeys::R)) return;
            if (!AskExit) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_SANSUO missing=G available=1 used=0"));
            Next();
            break;
        case 22:
            if (Tap(EKeys::E)) Next();
            break;
        case 23:
        {
            if (Hall || Won || !Sluice || Watch.Foes[2].Mist) { Fail(); return; }
            const int Birds=Crown.BirdMask();
            const FString Old=Journal;
            Journal=FString(TEXT("JinCi_Sansuo_"))+FGuid::NewGuid().ToString();
            const bool Saved=Remember(true) && Recover();
            Journal=Old;
            if (!Saved || !Crown.Won() || Crown.BirdMask()!=Birds || Progress.PillarReady ||
                !Sluice || Watch.Foes[2].Mist || !Progress.HasWedge) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_SANSUO load=1 latch=1 pillar=0 mask=7 at=%s"),*GetActorLocation().ToString());
            StageTime=0;
            Next();
            break;
        }
        case 24: Walk(0,0); break;
        case 25:
            if (!Reach(0,2180) || Nearby()!=Action::Up) return;
            if (!Prompt().Contains(TEXT("补布主柱"))) { Fail(); return; }
            if (Tap(EKeys::E)) Next();
            break;
        case 26:
            if (!InGust && P.Z>1450.) Next();
            break;
        case 27:
            if (!Reach(3510,2330) || Nearby()!=Action::Pillar || !Tap(EKeys::E)) return;
            if (!Progress.PillarReady || Gallery || !Sluice) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_SANSUO armed=1 mask=7 latch=1"));
            Next();
            break;
        case 31:
            if (!Reach(3130,625)) return;
            if (Watch.Foes[2].Mist || !Progress.PillarReady) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_RAFTERS_COMPLETE order=%d%d%d"),Order[0],Order[1],Order[2]);
            Stage=24;
            StageTime=0;
            break;
        default: Fail(); break;
        }
        return;
    }
    const int First=SneakTest ? 2 : 0;
    const float Row=Canopy::KnotY(First), Back=Canopy::KnotY(2-First);
    const int Sign=SneakTest ? 1 : -1;
    switch (LoftStage)
    {
    case 0:
        if (Nearby()!=Action::Gallery) return;
        Use();
        if (!Gallery || !Gallery->Ready() || Progress.PillarReady) { Fail(); return; }
        Next();
        break;
    case 1: Walk(1800,Row); break;
    case 2:
        if (!SneakTest && Crown.Birds[0].Mist)
        {
            Locked=8;
            const auto B=Crown.Birds[0];
            if (FVector::Dist2D(P,FocusPoint(8))>340) Reach(B.X,Row);
            else if (Spirit.Ready()) BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        }
        else Next();
        break;
    case 3: Hold(First,2900,Row+Sign*180); break;
    case 4:
        // A full-speed miss still clears the shelf and spends ten life.
        // A slow miss should land on it and use the stairs, in both wings.
        if (SneakTest && !WestTrial)
        {
            if (LoftTimer>.35f && FMath::Abs(P.Y-Row)<70)
            {
                if (Crown.Count()!=1) { Fail(); return; }
                WestTrial=1;
            }
            else AddMovementInput({0,double(Sign),0});
            break;
        }
        if (!Gallery->HasWestGap()) { Next(); break; }
        if (!WestTrial) WestTrial=1;
        if (WestTrial==1)
        {
            const double Lip=SneakTest ? Xisuo::SouthLip : Xisuo::NorthLip;
            if ((P.Y-Lip)*Sign<85.) AddMovementInput({0,double(Sign),0},.32f);
            else if (GetCharacterMovement()->IsMovingOnGround())
            {
                if (FMath::Abs(P.Z-4482.)>5. || Crown.Mask!=(1<<First)) { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_JIETAI_LAND side=%d pos=%s mask=%d goal=%s"),First,*P.ToString(),Crown.Mask,*Objective());
                ++WestTrial;
            }
        }
        else if (WestTrial==2)
        {
            if (Reach(3310,SneakTest ? 3512 : 4388))
            {
                if (FMath::Abs(P.Z-4692.)>5. || Crown.Mask!=(1<<First)) { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_JIETAI_UP side=%d pos=%s mask=%d goal=%s"),First,*P.ToString(),Crown.Mask,*Objective());
                ++WestTrial;
            }
        }
        else if (Reach(3310,Row)) { WestTrial=0; Next(); }
        break;
    case 5: Walk(!SneakTest && Gallery->HasWestGap() ? 4070 : 3990,Row); break;
    case 6:
        if (Gallery->HasWestGap() && !SneakTest && WestTrial<2)
        {
            AddMovementInput({0.,-1.,0.});
            if (!WestTrial && P.Y<4660 && GetCharacterMovement()->IsMovingOnGround())
            {
                JumpFromStone();
                WestTrial=1;
                UE_LOG(LogTemp,Display,TEXT("JC_XISUO_JUMP y=%.1f speed=%.1f"),P.Y,-GetVelocity().Y);
            }
            if (WestTrial==1 && P.Y<4500.)
            {
                StopJumping();
                if (P.Z<4690.) { Fail(); return; }
                if (P.Y<4180. && GetCharacterMovement()->IsMovingOnGround())
                {
                    UE_LOG(LogTemp,Display,TEXT("JC_XISUO_LAND y=%.1f z=%.1f mask=%d"),P.Y,P.Z,Crown.Mask);
                    WestTrial=2;
                }
            }
            break;
        }
        Hold(1,3830,3950);
        break;
    case 7:
        if (Gallery->HasWestGap() && SneakTest && WestTrial<4)
        {
            // Intentionally miss the jump, settle on the lower board, walk
            // up the treads and return north along the narrow inner strip.
            if (WestTrial==0)
            {
                if (Reach(4100,3950)) ++WestTrial;
            }
            else if (WestTrial==1)
            {
                if (P.Y<4320.) AddMovementInput({0.,1.,0.});
                else if (GetCharacterMovement()->IsMovingOnGround())
                {
                    if (FMath::Abs(P.Z-4482.)>5. || Crown.Mask!=6) { Fail(); return; }
                    UE_LOG(LogTemp,Display,TEXT("JC_XISUO_CATCH pos=%s mask=%d goal=%s"),*P.ToString(),Crown.Mask,*Objective());
                    ++WestTrial;
                }
            }
            else if (WestTrial==2)
            {
                if (Reach(3760,4340))
                {
                    if (FMath::Abs(P.Z-4692.)>5. || Crown.Mask!=6) { Fail(); return; }
                    UE_LOG(LogTemp,Display,TEXT("JC_XISUO_RETURN pos=%s mask=%d"),*P.ToString(),Crown.Mask);
                    ++WestTrial;
                }
            }
            else if (Reach(3760,4660)) ++WestTrial;
            break;
        }
        Walk(3990,Back);
        break;
    case 8: Hold(2-First,2900,Back-Sign*180); break;
    case 9: Walk(1800,Back); break;
    case 10: Walk(1800,3950); break;
    case 11:
        if (Nearby()!=Action::LeaveGallery) return;
        if (!Crown.Won() || Progress.PillarReady || WeightTime<1.2f) { Fail(); return; }
        Use();
        Next();
        break;
    case 12:
        if (Nearby()!=Action::Pillar) return;
        if (!SneakTest)
        {
            // Verify the journal can represent victory before optional arming.
            const int Birds=Crown.BirdMask();
            Journal=FString(TEXT("JinCi_LoftTest_"))+FGuid::NewGuid().ToString();
            Remember(true);
            Recover();
            UGameplayStatics::DeleteGameInSlot(Journal+TEXT("_A"),0);
            if (!Crown.Won() || Progress.PillarReady || Crown.BirdMask()!=Birds) { Fail(); return; }
            Pass({3387,2330,1400},0,TEXT("回读设柱台"));
        }
        Next();
        break;
    case 13:
        if (Nearby()!=Action::Pillar) return;
        Use();
        if (!Progress.PillarReady) { Fail(); return; }
        UE_LOG(LogTemp,Display,TEXT("JC_RAFTERS_COMPLETE order=%d1%d"),First,2-First);
        ++Stage; StageTime=0;
        break;
    }
#endif
}

// Walk the optional northern entrance in both directions. Use the player
// controller for both flights, then steer round the corners at deck height.
bool ACourtRunner::WalkNorth(float Dt,bool Down)
{
#if !UE_BUILD_SHIPPING
    const auto P=GetActorLocation();
    auto* PC=CastChecked<APlayerController>(Controller);
    if (NorthStop==-1)
    {
        if (!PC->WasInputKeyJustPressed(EKeys::R)) return false;
        Controls(*PC,Dt);
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::R,IE_Released,0.f));
        const auto Home=GetActorLocation();
        if (FMath::Abs(Home.Y)>5. || FMath::Abs(Home.X-(LotusRest ? 0. : -4200.))>5. ||
            !Routes(Progress).MainGate || !Progress.HasWedge || !Below.Won() || Progress.PillarReady)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL beilang reset pos=%s"),*Home.ToString());
            FPlatformMisc::RequestExit(false);
        }
        UE_LOG(LogTemp,Display,TEXT("JC_BEILANG_RETRY wedge=1 drained=1 pos=%s"),*Home.ToString());
        NorthStop=-2;
        return false;
    }
    if (NorthStop==-2)
    {
        if (P.Size2D()>28.) AddMovementInput((-P).GetSafeNormal2D());
        else NorthStop=0;
        return false;
    }
    const auto& Goal=Beilang::Route[NorthStop];
    const FVector D(Goal.X-P.X,Goal.Y-P.Y,0.);
    const auto Key=Down ? EKeys::S : EKeys::W;
    const bool Flight=Down ? NorthStop==1 || NorthStop==2 : NorthStop==2 || NorthStop==3;
    if (!Surface->NorthOpen() || InGust || Progress.PillarReady!=Down || Sluice!=Down ||
        (Flight && FMath::Abs(D.Y)>80.) || StageTime>42.f)
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL beilang=%d down=%d pos=%s"),NorthStop,int(Down),*P.ToString());
        FPlatformMisc::RequestExit(false);
        return false;
    }
    // W and S constrain only the longitudinal axis. A lateral offset of
    // 23 cm must not shrink the stopping interval below one frame of travel.
    if (Flight ? (Down ? -D.X : D.X)>20. : D.Size()>24.)
    {
        if (Flight)
        {
            PC->SetControlRotation(FRotator(-12,0,0));
            if (!PC->IsInputKeyDown(Key))
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
            Controls(*PC,Dt);
        }
        else AddMovementInput(D.GetSafeNormal(),FMath::Min(1.,D.Size()/75.));
        return false;
    }
    if (Flight && PC->IsInputKeyDown(Key))
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
    GetCharacterMovement()->StopMovementImmediately();
    if (!GetCharacterMovement()->IsMovingOnGround()) return false;
    const FString Tip=Objective();
    if (FMath::Abs(P.Z-92.-Goal.Z)>8. ||
        (NorthStop>=1 && NorthStop<=6 && !Tip.Contains(Down ? TEXT("沿北廊回桥") :
            NorthStop>=4 ? TEXT("穿偏殿") : TEXT("北廊石阶"))))
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL beilang=%d down=%d pos=%s tip=%s"),NorthStop,int(Down),*P.ToString(),*Tip);
        FPlatformMisc::RequestExit(false);
        return false;
    }
    UE_LOG(LogTemp,Display,TEXT("JC_BEILANG stop=%d down=%d key=%s pos=%s tip=%s"),NorthStop,int(Down),
        Flight ? (Down ? TEXT("S") : TEXT("W")) : TEXT("walk"),*P.ToString(),*Tip);
    if (SneakTest && NorthStop==2 && !NorthRetried)
    {
        NorthRetried=true;
        NorthStop=-1;
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::R,IE_Pressed,1.f));
        return false;
    }
    NorthStop+=Down ? -1 : 1;
    return NorthStop<0 || NorthStop>=int(Beilang::Route.size());
#else
    return false;
#endif
}
