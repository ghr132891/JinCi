#include "Court.h"
#include "GateProcession.h"
#include "GardenEdition.h"
#include "Longchu.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"

using namespace JinCi;

namespace Gate
{
    const FVector Upper(3090,2350,1400),Lower(3100,610,150);
}

GateInput ACourtRunner::GateSense(int Only) const
{
    GateInput I;
    I.Exposed=Routes(Progress).MainGate;
    I.Active=I.Exposed && !Gallery && !Hall && !Riding && !Depth() && !InGust && Passage<=0;
    if (!I.Active) return I;
    const FVector At=GetActorLocation();
    I.X=At.X; I.Y=At.Y; I.Z=At.Z-90;
    I.Grounded=GetCharacterMovement()->IsMovingOnGround();
    I.Moving=GetVelocity().SizeSquared2D()>2500;
    I.Cloak=Cloak && Equipped;
    I.Quiet=Quiet;
    I.Strong=Pulse;
    I.Water=I.Z<-450;
    I.Roof=I.Z>700;
    I.Tile=Sluice && Flush;
    const FVector Eye=At+FVector(0,0,54);
    for (int Id=0;Id<9;Id++)
    {
        if (Only>=0 && Only!=Id) continue;
        const auto& F=Watch.Foes[Id];
        if (!F.Mist || FMath::Abs(F.Z-I.Z)>320 || FMath::Square(F.X-I.X)+FMath::Square(F.Y-I.Y)>1320*1320 ||
            GetWorld()->LineTraceTestByChannel(Eye,FocusPoint(Id+14),ECC_Visibility,FCollisionQueryParams(NAME_None,false,this)))
            I.VisibleMask&=~(1<<Id);
    }
    return I;
}

ACourtRunner::Action ACourtRunner::GateAction() const
{
    const auto P=GetActorLocation()-FVector(0,0,90);
    if (Crown.Won() && !Sluice && (JinCiGarden::Variant().Longchu ?
        Longchu::NearWheel(P.X,P.Y,P.Z) : FVector::Dist(P,Gate::Upper)<153)) return Action::Latch;
    if (Sluice && Watch.Foes[2].Mist && FVector::Dist(P,Gate::Lower)<162)
        return Watch.Cooldown>0 ? Action::WaitFlow : Action::FlushTile;
    if (Quiet && !Depth() && Watch.NearGuard(GateSense())>=0) return Action::Unseal;
    return Action::None;
}

void ACourtRunner::SwitchCloak()
{
    if (!Cloak) return;
    const bool Busy=Watch.Combat() || Gallery || Hall || InGust || Riding || !Spirit.Ready() ||
        (Depth()==3 && !Below.Won());
    if (Busy) { Flash(TEXT("等交锋结束后再换装")); return; }
    Equipped=!Equipped;
    Visual.SetCloak(Equipped);
    Flash(Equipped ? TEXT("披上黑鳞蓑衣") : TEXT("卸下黑鳞蓑衣"));
    UE_LOG(LogTemp,Display,TEXT("JC_CLOAK equip=%d shown=%d"),Equipped,Visual.WearingCloak());
}

void ACourtRunner::GateHit(int Id,int Amount)
{
    if (!Watch.Clean(Id,Amount)) return;
    EffectLocation=FocusPoint(Id+14);
    FlashFor=.36f;
    if (!Watch.Foes[Id].Mist)
    {
        Sound(Cue::Clear,EffectLocation,.6f);
        Flash(Id==2 ? TEXT("渊将归静  ·  门前水路已清") : Id<2 ? TEXT("桥头阵卫归静") : TEXT("池底投影归静"));
    }
    UE_LOG(LogTemp,Display,TEXT("JC_GATE faded=%d mist=%d"),Id,Watch.Foes[Id].Mist);
}

void ACourtRunner::GateStep(float Dt)
{
    const auto I=GateSense();
    Flush=false;
    bool Warn[9];
    for (int K=0;K<9;K++) Warn[K]=Watch.Foes[K].Warning>0;
    const auto H=Watch.Step(Dt,I);
    if (!I.Active) return;
    for (int K=0;K<9;K++)
        if (!Warn[K] && Watch.Foes[K].Warning>0) Sound(K<2 ? Cue::Chime : Cue::Surge,FocusPoint(14+K),.7f);
    if (H.Flushed || H.Missed)
    {
        Flash(H.Flushed ? TEXT("引流成功  ·  渊将归静") : TEXT("渊将已离开石板，六秒后可再引流"));
        Sound(H.Flushed ? Cue::Clear : Cue::Surge,Gate::Lower);
        UE_LOG(LogTemp,Display,TEXT("JC_FLUSH cleared=%d"),H.Flushed);
    }
    if (H.Damage)
    {
        Bell Proxy;
        const auto Result=Spirit.Wave(Proxy,true,H.Damage,H.Echo);
        if (Result==WaveResult::Reflected) GateHit(H.Source,50);
        else if (Result==WaveResult::Evaded) Flash(TEXT("避开波动"),.7f);
        else if (Result==WaveResult::Hurt) Flash(FString::Printf(TEXT("浊流  ·  生命 −%d"),H.Damage),.7f);
        if (!Spirit.Life)
        {
            ReturnToStart(false);
            Flash(LotusRest ? TEXT("回到飞梁莲心  ·  已归静的投影保留") :
                TEXT("回到献殿  ·  已归静的投影保留"));
        }
    }
}
