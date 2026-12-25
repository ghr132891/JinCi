#include "Court.h"
#include "LotusStage.h"
#include "SanctumHall.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

using namespace JinCi;

void ACourtRunner::CloseHall()
{
    if (FinaleCamera) SetActorHiddenInGame(false);
    if (IsValid(FinaleCamera))
    {
        if (auto* PC=Cast<APlayerController>(Controller)) PC->SetViewTarget(this);
        FinaleCamera->Destroy();
    }
    FinaleCamera=nullptr;
    if (IsValid(LotusActor)) LotusActor->Destroy();
    if (IsValid(Hall)) Hall->Destroy();
    LotusActor=nullptr;
    Hall=nullptr;
    WedgeKey=PillarKey=AskExit=SkipFilm=false;
}

void ACourtRunner::ConfirmHall()
{
    if (Hall || !Routes(Progress).MainGate) return;
    Boss=Sanctum{};
    if (Record.Won())
    {
        if (!Record.Replay(Boss)) return;
        BeforeReplay=Spirit;
    }
    else if (!Boss.Prepare(Progress)) return;
    Hall=GetWorld()->SpawnActor<ASanctumHall>();
    LotusActor=GetWorld()->SpawnActor<ALotusStage>();
    if (Hall) Hall->Build();
    if (!Hall || !Hall->Ready() || !LotusActor || !LotusActor->Build())
    {
        CloseHall();
        Boss=Record;
        Flash(TEXT("未能载入正殿，已保留旅程"));
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing sanctum assets"));
        return;
    }
    Quiet=false;
    Pass(Lotus::Entrance,0,TEXT("圣母殿"));
    Controller->SetControlRotation(FRotator(-3,0,0));
    LotusActor->Refresh(Boss,Time,0);
    UE_LOG(LogTemp,Display,TEXT("JC_CONFIRM ready=%d replay=%d"),Boss.Available,Boss.ReplayOnly);
}

void ACourtRunner::StartBattle()
{
    if (!Hall) return;
    const bool Retry=Boss.State==SanctumState::Defeat;
    if (!(Retry ? Boss.Retry(Spirit) : Boss.Begin(Spirit))) return;
    AskExit=WedgeKey=PillarKey=SkipFilm=false;
    FlashFor=0;
    Controller->SetControlRotation(FRotator(-4,0,0));
    Flash(TEXT("双环合拢时回响  ·  莲瓣展开后施印"),2.35f);
    Sound(Cue::Chime,Lotus::Core);
}

void ACourtRunner::LeaveBattle()
{
    const bool Replay=Boss.ReplayOnly;
    if (!Hall || !Boss.Retreat(Spirit)) return;
    if (Replay) Spirit=BeforeReplay;
    Boss=Record;
    CloseHall();
    Pass(Lotus::Return,180,Replay ? TEXT("重演结束  ·  首次净泉记录保留") : TEXT("回到殿前  ·  探索成果已保留"));
}

bool ACourtRunner::BattleControls(APlayerController& PC)
{
    auto Tap=[&](FKey K){ return PC.WasInputKeyJustPressed(K); };
    if (Passage>0) return true;
    const bool Cancel=Tap(EKeys::R) || Tap(EKeys::Tab) || Pad.Journal ||
        (Pad.Cancel && (AskExit || Boss.State==SanctumState::Confirm || Boss.State==SanctumState::Defeat));
    if (Boss.State==SanctumState::Confirm || Boss.State==SanctumState::Defeat)
    {
        if (Cancel) LeaveBattle();
        else if (Pad.Accept || Tap(EKeys::E) || Tap(EKeys::Enter)) StartBattle();
        return true;
    }
    if (Boss.State==SanctumState::Finale || Boss.State==SanctumState::Change)
    {
        SkipFilm=Pad.Accept || Tap(EKeys::SpaceBar) || Tap(EKeys::Enter);
        return true;
    }
    if (AskExit)
    {
        if (Cancel || Tap(EKeys::Escape)) AskExit=false;
        else if (Pad.Accept || Tap(EKeys::E) || Tap(EKeys::Enter)) LeaveBattle();
        return true;
    }
    if (Cancel)
    {
        AskExit=true;
        return true;
    }
    WedgeKey=Pad.Wedge || Tap(EKeys::Q);
    PillarKey=Pad.Pillar || Tap(EKeys::G);
    return false;
}

void ACourtRunner::FrameEnding()
{
    auto* PC=Cast<APlayerController>(Controller);
    if (!PC || !FinaleCamera) return;
    const double T=Boss.EndingTime;
    FVector At,Look;
    double Fov=52;
    using Shot=SanctumShot;
    switch (Boss.Shot())
    {
        case Shot::Lotus:
            At=Lotus::Center+FVector(-715+T*44,290-T*94,309+34*T);
            Look=Lotus::Center+FVector(0,0,248); break;
        case Shot::EmptyLock:
            At=Lotus::Center+FVector(-510,(T-4)*185,328);
            Look=Lotus::Center+FVector(-79,0,100); break;
        case Shot::Beam:
            At=Lotus::Center+FVector(-845,390,358+64*(T-3));
            Look=Lotus::Center+FVector(0,0,455); break;
        case Shot::Bronze:
            At=Lotus::Center+FVector(-544,-363+89*(T-5),152);
            Look=Lotus::Center+FVector(-253,-174,48); break;
        case Shot::Pier:
            At=Lotus::Center+FVector(-700,582,234);
            Look=Lotus::Center+FVector(-100,180,92+61*(T-5)); break;
        default:
            At=FVector(-3750+82*(T-7),-236+(T-7)*48,505+20*(T-7));
            Look=FVector(1450,0,493); Fov=68; break;
    }
    FinaleCamera->SetActorLocationAndRotation(At,(Look-At).Rotation());
    FinaleCamera->GetCameraComponent()->SetFieldOfView(Fov);
    if (PC->GetViewTarget()!=FinaleCamera) PC->SetViewTarget(FinaleCamera);
}

void ACourtRunner::BattleStep(float Dt,bool Hit)
{
    if (AskExit) return;
    const FVector Local=GetActorLocation()-Lotus::Center;
    SanctumInput I;
    I.Height=ASanctumHall::Height(Local.X,Local.Y);
    I.Side=ASanctumHall::Side(Local.X,Local.Y);
    I.Distance=Local.Size2D();
    I.Seal=Hit;
    I.Visible=Hit;
    I.Q=WedgeKey;
    I.G=PillarKey;
    I.Skip=SkipFilm;
    I.Paused=Passage>0;
    WedgeKey=PillarKey=SkipFilm=false;
    const bool Warn=Boss.Fighting() && Boss.Time<6;
    const bool Ring=Boss.Fighting() && Boss.Time<1;
    const auto Event=Boss.Step(Dt,I,Spirit);
    if (Event.QUsed)
    {
        Flash(TEXT("铜楔入水  ·  黑潮已清，仍须避浪"));
        Sound(Cue::Clear,Lotus::Core);
    }
    if (Event.GUsed)
    {
        Sound(Cue::Wheel,Lotus::Core);
        Flash(TEXT("盘龙柱落  ·  莲座永久破甲"));
    }
    if (Event.MissingQ) Flash(TEXT("需在听水潭取得镇水铜楔"));
    if (Event.MissingG)
        Flash(Boss.ReplayOnly ? TEXT("首次净泉未布置主柱  ·  重演沿用当时准备") :
            Crown.Won() ? TEXT("三索已解，未布柱  ·  可撤回，从北风眼上设柱台") :
            TEXT("需在梁廊解开三索并在平台布柱"));
    if (Boss.Fighting())
    {
        if (Warn && Boss.Time>=6) Sound(Cue::Surge,Lotus::Core);
        if ((Ring && Boss.Time>=1) || Event.CycleEnd || Event.Resumed) Sound(Cue::Chime,Lotus::Core);
    }
    if (Event.Reflected || Event.SealHit)
    {
        EffectLocation=Lotus::Core;
        FlashFor=.36f;
        Sound(Cue::Chime,EffectLocation,.49);
        if (Event.Reflected) Flash(TEXT("回响成功  ·  浊气 −50"),.9f);
    }
    if (Event.Blocked) Flash(TEXT("莲瓣合拢  ·  等待双环回响"),.85f);
    if (Event.WindowOpened && !Event.Reflected) Flash(TEXT("莲瓣已开  ·  四秒内施印"));
    if (Event.Healed) Flash(FString::Printf(TEXT("黑水回流  ·  浊气 +%d"),Event.Healed),.85f);
    if (Event.Damage) Flash(FString::Printf(TEXT("%s  ·  生命 −%d"),
        Event.Wave ? TEXT("潮涌") : Event.Ring ? TEXT("双环") : TEXT("黑水"),Event.Damage),.8f);
    if (Event.CycleEnd || Event.GUsed || Event.QUsed || Event.PhaseChanged || Event.Victory || Event.Failure)
        UE_LOG(LogTemp,Display,TEXT("JC_BATTLE phase=%d cycle=%d mist=%d life=%d used=%d state=%d"),
            Boss.Phase,Boss.Cycle,Boss.Mist,Spirit.Life,Boss.UsedMask(),int(Boss.State));
    if (Event.PhaseChanged || Event.Victory || Event.Failure)
    {
        GetCharacterMovement()->StopMovementImmediately();
        Locked=-1;
        Quiet=false;
    }
    if (Event.Failure)
    {
        Spirit={};
        Pass(Lotus::Entrance,0,TEXT("回到殿门  ·  准备物仍在"));
        Controller->SetControlRotation(FRotator(-3,0,0));
    }
    if (Event.Victory)
    {
        if (Event.Commit)
        {
            Won=true;
            Record=Boss;
            Record.Step(12,{},Spirit);
            if (!Testing && !Capturing) Remember(true);
        }
        Sound(Cue::Clear,Lotus::Core);
        FinaleCamera=GetWorld()->SpawnActor<ACameraActor>();
        if (FinaleCamera) SetActorHiddenInGame(true);
    }
    if (Boss.State==SanctumState::Finale)
    {
        FrameEnding();
        if (!Testing && !Capturing && !Boss.ReplayOnly && SaveFailed) Remember();
    }
    if (Event.Returned)
    {
        const bool Replay=Boss.ReplayOnly;
        Spirit=Replay ? BeforeReplay : Resonance{};
        if (Replay) Boss=Record;
        CloseHall();
        Pass(Replay ? Lotus::Return : FVector(-4200,0,425),Replay ? 180 : 0,
             Replay ? TEXT("重演结束  ·  保留首次结果") : TEXT("晋水归清  ·  可自由回访"));
        return;
    }
    LotusActor->Refresh(Boss,Time,Dt);
}
