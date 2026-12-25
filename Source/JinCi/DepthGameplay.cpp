#include "Court.h"
#include "Gantai.h"
#include "WaterPalace.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "Components/CapsuleComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"

using namespace JinCi;

void ACourtRunner::Sound(Cue Which,FVector At,float Gain)
{
    constexpr float Mix[]={.72f,.46f,.46f,.5f,.54f};
    const int Id=static_cast<int>(Which);
    if (Audio.IsValidIndex(Id) && Audio[Id])
        UGameplayStatics::PlaySoundAtLocation(this,Audio[Id],At,Volume*Gain*Mix[Id],Which==Cue::Splash ?
            1.f+.08f*FMath::Sin(Time*19.f) : 1.f);
}

int ACourtRunner::Depth() const
{
    const FVector Feet=GetActorLocation()-FVector(0,0,90);
    if (WalkIn || Feet.Y>=-2950 || !Routes(Progress).Underground) return 0;
    if (Feet.Z<-2420) return 3;
    if (Feet.Z<-1170) return 2;
    return Feet.Z<-280 ? 1 : 0;
}

UnderInput ACourtRunner::Sense() const
{
    UnderInput I;
    I.Floor=Depth();
    I.Grounded=GetCharacterMovement()->IsMovingOnGround();
    if (!I.Floor) return I;
    const auto P=GetActorLocation()-Palace::Origin(I.Floor)-FVector(0,0,90);
    I.X=P.X; I.Y=P.Y; I.Z=P.Z;
    I.Moving=GetVelocity().SizeSquared2D()>2500;
    I.Quiet=Quiet;
    I.Strong=Pulse;
    I.Water=I.Floor==1 ? Palace::Pool(P.X,P.Y) :
            I.Floor==2 ? InGalleryWater(I,GalleryFlow) :
            P.Z<Below.Height()+15;
    I.Holding=LeverHeld && Spirit.Ready() && !I.Moving && Passage<=0;
    I.Interrupted=!Spirit.Ready();
    if (I.Floor==2)
        I.Visible=!GetWorld()->LineTraceTestByChannel(GetActorLocation()+FVector(0,0,50),
            FocusPoint(6),ECC_Visibility,FCollisionQueryParams(NAME_None,false,this));
    return I;
}

void ACourtRunner::JumpFromStone()
{
    const auto I=Sense();
    if (I.Grounded)
    {
        PlungeArmed=(I.Floor==2 && I.Z>=195 && Palace::Perch(I.X,I.Y)) ||
            (I.Floor==3 && I.Z>=390 && Palace::Perch(I.X,I.Y) && Below.Level==2);
        Jump();
    }
}

ACourtRunner::Action ACourtRunner::DeepAction() const
{
    const auto I=Sense();
    auto Close=[&](FVector P,float Range=178)
    {
        return FMath::Abs(I.Z-P.Z)<100 && FVector::DistSquared2D(FVector(I.X,I.Y,0),P)<Range*Range;
    };
    if (!I.Grounded)
    {
        if (!PlungeArmed || I.Y>220 || I.Z<85 || (I.Floor!=2 && I.Floor!=3)) return Action::None;
        const auto& F=Below.Foes[I.Floor==2 ? 4 : 5];
        if (!F.Mist || (I.Floor==3 && !Below.Open())) return Action::None;
        return FMath::Square(I.X-F.X)+FMath::Square(I.Y-F.Y)<290*290 ? Action::Plunge : Action::None;
    }
    switch (I.Floor)
    {
    case 0:
        if (FVector::Dist(GetActorLocation(),PalaceActor->CanalEntry()+FVector(0,0,90))<PalaceActor->CanalRange())
            return Action::SideDoor;
        if (Below.Won() && Hoist.Calling<=0 && FVector::Dist(GetActorLocation(),Palace::Landing+FVector(0,0,90))<183) return Action::Descend;
        break;
    case 1:
        if (Close(Palace::Branch,128)) return Action::LeaveSide;
        if (Close(Palace::Altar) && Turning<=0)
        {
            if (Puzzle.Aligned()) return Action::FirstDown;
            if (Puzzle.CanResetHeads()) return Action::ResetHeads;
        }
        break;
    case 2:
        if (Close(Palace::Upstairs)) return Action::FirstUp;
        if (Close(Palace::Cups) && !Puzzle.Solved()) return Action::Cups;
        if (Close(Palace::Descent) && GalleryFlow>=1) return Action::SecondDown;
        break;
    case 3:
        if (Close(Palace::Back)) return Action::SecondUp;
        if (Below.NearPump(I)) return Action::Pump;
        if (Below.Won())
        {
            if (!Progress.HasWedge && Close(Palace::Reward)) return Action::Wedge;
            if (Hoist.Calling<=0 && Close(Palace::Lift)) return Action::Raise;
        }
        break;
    }
    return Action::None;
}

void ACourtRunner::Pass(FVector Foot,float Yaw,const TCHAR* Message)
{
    const int From=Depth();
    Locked=-1;
    PlungeArmed=Pulse=LeverHeld=false;
    PendingDrop=-1;
    GetCharacterMovement()->StopMovementImmediately();
    SetActorLocationAndRotation(Foot+FVector(0,0,95),FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    if (Controller) Controller->SetControlRotation(FRotator(-16,Yaw,0));
    Passage=.50f;
    Spirit.Invulnerable=1;
    Below.Step(0,Sense());
    Flash(Message,1.8f);
    UE_LOG(LogTemp,Display,TEXT("JC_PASSAGE %d -> %d  %s"),From,Depth(),Message);
}

bool ACourtRunner::DeepUse(Action Act)
{
    switch (Act)
    {
    case Action::FirstDown:
        Pass(Palace::Second+FVector(0,1040,20),-90,TEXT("引泉回廊  ·  干渠在两侧")); break;
    case Action::FirstUp:
        Pass(Palace::First+FVector(-234,100,0),90,TEXT("镇水前殿  ·  循白阶出宫")); break;
    case Action::SecondDown:
        DrySpot=Palace::Third+FVector(0,1140,270);
        Pass(DrySpot,-90,TEXT("听水潭  ·  先启西轮，再启东轮")); break;
    case Action::SecondUp:
        Pass(Palace::Second+FVector(895,-930,20),90,TEXT("返回引泉回廊")); break;
    case Action::ResetHeads:
        if (HeadReset<=0)
        {
            HeadReset=3.f;
            Flash(TEXT("四首将回到起始朝向  ·  再按 E 确认，Esc 取消"),3.f);
        }
        else if (Puzzle.ResetHeads())
        {
            HeadReset=0;
            TurningIndex=-1;
            Sound(Cue::Chime,GetActorLocation(),.44f);
            Flash(TEXT("四首已复位  ·  东首望北钟"));
        }
        break;
    case Action::SideDoor:
        Pass(Palace::First+FVector(318,203,0),-145,TEXT("侧洞  ·  镇水前殿")); break;
    case Action::LeaveSide:
        Pass(PalaceActor->CanalExit(),-90,TEXT("桥墩侧洞  ·  沿前方石阶回桥")); break;
    case Action::Raise:
    case Action::Descend:
        if (Riding || Hoist.Calling>0) break;
        if (Hoist.Call(Act==Action::Descend))
        {
            Sound(Cue::Wheel,GetActorLocation(),.72f);
            Flash(TEXT("回程台  ·  正在靠站"));
            UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_CALL dock=%d"),Depth());
            break;
        }
        Riding=Act==Action::Raise ? 1 : -1;
        RideTime=0;
        GetCharacterMovement()->StopMovementImmediately();
        GetCharacterMovement()->DisableMovement();
        Locked=-1;
        Controller->SetControlRotation(FRotator(-18,90,0));
        Sound(Cue::Wheel,GetActorLocation(),.72f);
        Flash(Riding>0 ? TEXT("回程台  ·  前往殿前") : TEXT("回程台  ·  前往听水潭"));
        break;
    case Action::Pump: LeverHeld=true; break;
    case Action::Plunge:
        {
            const int Id=Depth()==2 ? 4 : 5;
            PlungeArmed=false;
            PendingDrop=Id;
            const auto Aim=(FocusPoint(Id+2)-GetActorLocation()).GetSafeNormal2D();
            GetCharacterMovement()->Velocity=Aim*240-FVector(0,0,780);
        }
        break;
    default: return false;
    }
    return true;
}

void ACourtRunner::DeepHit(int Id,int Amount)
{
    if (!Below.Clean(Id,Amount))
    {
        Flash(Id==4 ? TEXT("背钟水鬼  ·  从残拱跃下按 E") : TEXT("水幕未散  ·  等双环落下"),.86f);
        return;
    }
    FlashFor=.36f;
    EffectLocation=FocusPoint(Id+2);
    if (!Below.Foes[Id].Mist) Sound(Cue::Clear,EffectLocation);
    if (!Below.Foes[Id].Mist)
        Flash(Id==5 ? TEXT("巨鲵归静  ·  去池心后方取铜楔") : TEXT("盲影归静"),2);
    UE_LOG(LogTemp,Display,TEXT("JC_CLEAN id=%d mist=%d"),Id,Below.Foes[Id].Mist);
}

void ACourtRunner::SafeStone(bool Fall)
{
    const int Room=Depth();
    // The E key held before a fall cannot start the pump on landing.
    ConsumeConfirm=true;
    if (Fall && Spirit.Life>10)
    {
        Spirit.Life-=10;
        Spirit.Motion=MoveKind::Idle;
        Pass(DrySpot,-90,TEXT("跌入水槽  ·  生命 −10"));
        return;
    }
    Below.ResetBoss();
    Spirit={};
    if (Room==3)
    {
        DrySpot=Palace::Third+FVector(0,1140,270);
        Pass(DrySpot,-90,TEXT("回到干台  ·  两道谜题已保留"));
    }
    else if (Room==2) Pass(Palace::Second+FVector(0,1040,20),-90,TEXT("回到引泉回廊"));
    else Pass(Palace::First+FVector(0,1130,0),-90,TEXT("回到镇水前殿"));
}

void ACourtRunner::DeepStep(float Dt)
{
    Passage=FMath::Max(0.f,Passage-Dt);
    if (HeadReset>0)
    {
        HeadReset=FMath::Max(0.f,HeadReset-Dt);
        if (Nearby()!=Action::ResetHeads)
        {
            HeadReset=0;
            Flash(TEXT("已取消复位  ·  保留四首朝向"),.8f);
        }
    }
    if (Puzzle.Solved()) GalleryFlow=FMath::Min(1.f,GalleryFlow+Dt/1.8f);
    if (Hoist.Tick(Dt))
    {
        UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_DOCK dock=%d"),Hoist.Upper ? 0 : 3);
        const Action Here=Nearby();
        if (Here==Action::Raise || Here==Action::Descend)
            Flash(TEXT("回程台  ·  已靠站，按 E 乘坐"));
    }
    if (Riding)
    {
        RideTime+=Dt;
        const float Rise=FMath::SmoothStep(0.f,JinCi::ReturnLift::Duration,RideTime);
        SetActorLocation(Palace::Third+Palace::Lift+FVector(0,0,94+285*(Riding>0 ? Rise : 1-Rise)));
        if (RideTime>=JinCi::ReturnLift::Duration)
        {
            // B3 and the bridge are separate spaces. Check the destination
            // capsule just before the transfer, including late obstructions.
            const FVector Lower=Palace::Third+Palace::Lift;
            const FVector Target=Riding>0 ? Palace::Landing : Lower;
            const auto* Body=GetCapsuleComponent();
            if (GetWorld()->OverlapBlockingTestByChannel(Target+FVector(0,0,95),FQuat::Identity,
                Body->GetCollisionObjectType(),Body->GetCollisionShape(),
                FCollisionQueryParams(SCENE_QUERY_STAT(ReturnLift),false,this),
                FCollisionResponseParams(Body->GetCollisionResponseToChannels())))
            {
                Riding=0;
                RideTime=0;
                Pass(Hoist.Upper ? Palace::Landing : Lower,Hoist.Upper ? 0 : 90,
                    TEXT("回程台  ·  落点受阻，已退回原站，一秒后可重试"));
                Passage=1.f;
                UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_BLOCKED dock=%d retry=1"),Depth());
                return;
            }
            Hoist.Upper=Riding>0;
            if (Riding>0) Pass(Palace::Landing,0,Progress.HasWedge ? TEXT("回程台  ·  已抵达殿前桥面") :
                TEXT("铜楔尚在潭底  ·  站稳后按 E 返回"));
            else Pass(Palace::Third+Palace::Lift,90,TEXT("回程台  ·  听水潭"));
            UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_ARRIVE dock=%d wedge=%d"),Depth(),int(Progress.HasWedge));
            Riding=0;
            RideTime=0;
        }
        return;
    }
    auto I=Sense();
    Pulse=false;
    SplashTime=FMath::Max(0.f,SplashTime-Dt);
    if (I.Floor!=2 && I.Grounded && I.Moving && I.Water && SplashTime<=0)
    {
        Sound(Cue::Splash,GetActorLocation(),Quiet ? .48f : 1.f);
        SplashTime=.4f;
    }
    if (I.Floor==3 && Below.Level<2)
    {
        if (I.Z<Below.Height()-58) { SafeStone(true); return; }
        const auto PadAt=Gantai::Checkpoint(I.X,I.Y,I.Z,I.Grounded,Below.Level,Below.Height());
        if (PadAt.Valid) DrySpot=Palace::Third+FVector(PadAt.X,PadAt.Y,PadAt.Z);
    }
    const int OldLevel=Below.Level;
    const float PreviousHold=Below.Hold;
    bool Warning[6];
    for (int K=0;K<6;K++) Warning[K]=Below.Foes[K].Warning>0;
    const auto Hit=Below.Step(Dt,I);
    // The same contact drives hearing, sound and the wave, including quiet movement.
    FVector2D Motion=FVector2D::ZeroVector;
    if (I.Floor==2 && I.Water && I.Moving && I.Grounded)
    {
        const FVector V=GetVelocity();
        Motion=FVector2D(V.X,V.Y)/FMath::Max(600.,V.Size2D());
    }
    PalaceActor->StepGallery(Dt,I.Floor==2 && GalleryHeight(GalleryFlow)>0,
        I.X,I.Y,Hit.GalleryStep ? (I.Quiet ? .38f : 1.f) : 0.f,Motion);
    if (Hit.GalleryStep)
    {
        Sound(Cue::Splash,GetActorLocation(),I.Quiet ? .48f : 1.f);
#if !UE_BUILD_SHIPPING
        if (Capturing || Testing)
            UE_LOG(LogTemp,Display,TEXT("JC_XINGLAN_STEP frame=%d quiet=%d x=%.2f y=%.2f z=%.2f"),
                TestInput,int(I.Quiet),I.X,I.Y,I.Z);
#endif
    }
    for (int K=0;K<6;K++)
        if (!Warning[K] && Below.Foes[K].Warning>0)
            Sound(K==4 ? Cue::Chime : Cue::Surge,FocusPoint(K+2),K==5 ? 1.f : .7f);
    if (Hit.Chime)
    {
        Sound(Cue::Chime,FocusPoint(6));
        Flash(TEXT("警钟响起  ·  盲影正在调查声源"));
        UE_LOG(LogTemp,Display,TEXT("JC_ALARM"));
    }
    if (I.Floor==3 && PreviousHold>0 && !Below.Hold && !Hit.Pump && !Hit.Damage && Below.Level<2)
        Flash(Below.Level==0 ? TEXT("西轮中断  ·  站稳后重新按住 E") :
            TEXT("东轮中断  ·  西轮已开启，重新按住 E"),1.2f);
    if (Hit.Pump)
    {
        Sound(Cue::Wheel,GetActorLocation());
        Flash(Hit.Pump==1 ? TEXT("西轮转动  ·  东台即将露出") : TEXT("东轮转动  ·  池心即将露出"));
        UE_LOG(LogTemp,Display,TEXT("JC_PUMP %d"),Hit.Pump);
    }
    if (OldLevel!=Below.Level)
    {
        Flash(Below.Level==1 ? TEXT("中水位  ·  去东侧浅台") : TEXT("低水位  ·  等双环落下再净化"));
        UE_LOG(LogTemp,Display,TEXT("JC_POOL level=%d"),Below.Level);
    }
    if (Hit.Damage)
    {
        Bell Proxy;
        const auto R=Spirit.Wave(Proxy,true,Hit.Damage,Hit.Echo);
        if (R==WaveResult::Reflected)
        {
            if (Hit.Source==5 && Below.Level!=2) Flash(TEXT("回响  ·  已化解涌浪"));
            else { Flash(TEXT("回响  ·  反冲成功")); DeepHit(Hit.Source,50); }
        }
        else if (R==WaveResult::Evaded) Flash(TEXT("避开水纹"),.7f);
        else if (R==WaveResult::Hurt) Flash(FString::Printf(TEXT("浊浪  ·  生命 −%d"),Hit.Damage));
        if (!Spirit.Life) SafeStone(false);
    }
}
