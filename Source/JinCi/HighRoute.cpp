#include "Court.h"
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
        if (I.X<1990 || I.X>3810) LastBoard={I.X<1990 ? 1800. : 4000.,FMath::Clamp(I.Y,3100.f,4800.f),4600};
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
        // Walk off the inner ledge once, recover, and recheck the first seal.
        if (!SneakTest) { Next(); break; }
        if (LoftTimer>.35f && FMath::Abs(P.Y-Row)<70)
        {
            if (Crown.Count()!=1) { Fail(); return; }
            Next();
        }
        else AddMovementInput({0,double(Sign),0});
        break;
    case 5: Walk(3990,Row); break;
    case 6: Hold(1,3830,3950); break;
    case 7: Walk(3990,Back); break;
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
