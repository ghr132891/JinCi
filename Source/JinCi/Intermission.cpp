#include "Court.h"
#include "GardenEdition.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/InputDeviceSubsystem.h"
#include "GameFramework/InputSettings.h"

namespace
{
constexpr const TCHAR* PreferenceSection=TEXT("JinCi.Player");
enum ERow { ResumeRow, SpeedRow, InvertRow, AudioRow, ShadowsRow, EchoRow, SaveOrExitRow, ReturnRow, JournalRow };
int PauseRows(bool Hall,bool Fighting) { return Hall ? (Fighting ? SaveOrExitRow+1 : SaveOrExitRow) : JournalRow+1; }
}

void ACourtRunner::ConnectInput()
{
    if (GConfig)
    {
        GConfig->GetFloat(PreferenceSection,TEXT("LookSpeed"),LookSpeed,GGameUserSettingsIni);
        GConfig->GetFloat(PreferenceSection,TEXT("Effects"),Volume,GGameUserSettingsIni);
        GConfig->GetBool(PreferenceSection,TEXT("InvertY"),FlipVertical,GGameUserSettingsIni);
        GConfig->GetBool(PreferenceSection,TEXT("FasterShadows"),PerformanceMode,GGameUserSettingsIni);
        GConfig->GetBool(PreferenceSection,TEXT("ExtendedEcho"),ExtendedEcho,GGameUserSettingsIni);
        LookSpeed=FMath::IsFinite(LookSpeed) ? FMath::Clamp(LookSpeed,.5f,2.f) : 1.f;
        Volume=FMath::IsFinite(Volume) ? FMath::Clamp(Volume,0.f,1.f) : 1.f;
    }
    // macOS activation changes arrive through Slate. Keep the core delegates
    // for platforms that suspend without a desktop window event.
    if (FSlateApplication::IsInitialized())
        SlateHandle=FSlateApplication::Get().OnApplicationActivationStateChanged().AddUObject(
            this,&ACourtRunner::HandleActivation);
    FocusHandle=FCoreDelegates::ApplicationWillDeactivateDelegate.AddWeakLambda(
        this,[this](){HandleActivation(false);});
    ReturnHandle=FCoreDelegates::ApplicationHasReactivatedDelegate.AddWeakLambda(
        this,[this](){HandleActivation(true);});
    DeviceHandle=IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().AddWeakLambda(
        this,[this](EInputDeviceConnectionState State,FPlatformUserId User,FInputDeviceId Device)
        {
            if (State!=EInputDeviceConnectionState::Connected && State!=EInputDeviceConnectionState::Disconnected) return;
            if (auto* Devices=UInputDeviceSubsystem::Get())
            {
                const auto Type=Devices->GetInputDeviceHardwareIdentifier(Device).PrimaryDeviceType;
                if (Type!=EHardwareDevicePrimaryType::Unspecified && Type!=EHardwareDevicePrimaryType::Gamepad) return;
            }
            HandleDevice(State==EInputDeviceConnectionState::Connected,User);
        });
}

void ACourtRunner::DisconnectInput()
{
    if (SlateHandle.IsValid() && FSlateApplication::IsInitialized())
        FSlateApplication::Get().OnApplicationActivationStateChanged().Remove(SlateHandle);
    if (FocusHandle.IsValid()) FCoreDelegates::ApplicationWillDeactivateDelegate.Remove(FocusHandle);
    if (ReturnHandle.IsValid()) FCoreDelegates::ApplicationHasReactivatedDelegate.Remove(ReturnHandle);
    if (DeviceHandle.IsValid()) IPlatformInputDeviceMapper::Get().GetOnInputDeviceConnectionChange().Remove(DeviceHandle);
}

void ACourtRunner::HandleActivation(bool Active)
{
    if (Active || IsPlayerControlled()) Recovery.Activation(Active);
}

void ACourtRunner::HandleDevice(bool Connected,FPlatformUserId User)
{
    auto* PC=Cast<APlayerController>(GetController());
    if (!PC) return;
    const auto Local=PC->GetPlatformUserId();
    if (User.IsValid() && Local.IsValid() && User!=Local) return;
    // A mouse delta can change the displayed hints while a trigger is still down.
    if (!Connected && !Pad.UsingPad && !Pad.Trigger && !Pad.Hold && !Pad.Slow &&
        !Pad.Left.Active() && !Pad.Right.Active() && !Pad.PadBusy(*PC)) return;
    Recovery.Device(Connected);
}

bool ACourtRunner::PrepareInput(APlayerController& PC)
{
    if (Recovery.RequestPause)
    {
        Recovery.RequestPause=false;
        if (!ContinueMenu && !AskRestart && !Reading && !Measuring && !AskExit) SetIntermission(true);
        const bool KeepHints=Pad.UsingPad && !Recovery.Disconnected;
        Pad={};
        Pad.UsingPad=KeepHints;
        LeverHeld=Quiet=WedgeKey=PillarKey=SkipFilm=false;
        ConsumeMovementInputVector();
        StopJumping();
        PC.FlushPressedKeys();
        return false;
    }
    if (Recovery.Inactive) return false;
    if (!Recovery.AcceptKeys(Recovery.WaitKeys && Pad.KeyboardBusy(PC))) return false;
    if (!PC.IsInputKeyDown(EKeys::E)) ConsumeConfirm=false;
    if (Recovery.AcceptPad(Recovery.WaitPad && !Recovery.Disconnected && Pad.PadBusy(PC)))
        Pad.Read(PC);
    else
    {
        // A disconnected or held pad must never prevent keyboard recovery.
        const bool KeepHints=Pad.UsingPad && !Recovery.Disconnected && !Pad.KeyboardBusy(PC);
        Pad={};
        Pad.UsingPad=KeepHints;
    }
    return true;
}

bool ACourtRunner::HoldingInteraction(APlayerController& PC) const
{
    return Pad.Hold || (!ConsumeConfirm && PC.IsInputKeyDown(EKeys::E));
}

void ACourtRunner::ApplyViewSettings()
{
    if (!GConfig || Testing || Capturing) return;
    GConfig->SetFloat(PreferenceSection,TEXT("LookSpeed"),LookSpeed,GGameUserSettingsIni);
    GConfig->SetFloat(PreferenceSection,TEXT("Effects"),Volume,GGameUserSettingsIni);
    GConfig->SetBool(PreferenceSection,TEXT("InvertY"),FlipVertical,GGameUserSettingsIni);
    GConfig->SetBool(PreferenceSection,TEXT("FasterShadows"),PerformanceMode,GGameUserSettingsIni);
    GConfig->SetBool(PreferenceSection,TEXT("ExtendedEcho"),ExtendedEcho,GGameUserSettingsIni);
    GConfig->Flush(false,GGameUserSettingsIni);
}

void ACourtRunner::SetIntermission(bool Active)
{
    if (Active==Intermission) return;
    Intermission=Active;
    PauseItem=0;
    if (!Active) ApplyViewSettings();
}

bool ACourtRunner::PauseControls(APlayerController& PC)
{
    auto Tap=[&](FKey K){ return PC.WasInputKeyJustPressed(K); };
    const bool Start=Pad.Menu || Tap(EKeys::Escape) || Tap(EKeys::F10);
    if (!Intermission)
    {
        if (!Start || ContinueMenu || AskRestart || Reading || Measuring || AskExit) return false;
        SetIntermission(true);
        return true;
    }
    if (Start || Pad.Cancel || Tap(EKeys::Tab) || Tap(EKeys::R))
    {
        SetIntermission(false);
        return true;
    }
    const bool LoadManual=Pad.Interact || Tap(EKeys::F8);
    if (!Hall && (LoadManual || Pad.Extra || Tap(EKeys::F9)))
    {
        if (Riding || InGust || Passage>0 || Turning>0 || PendingDrop>=0 || SaveFailed ||
            !GetCharacterMovement()->IsMovingOnGround()) return true;
        SetIntermission(false);
        Recover(LoadManual);
        return true;
    }
    const bool Confirm=Pad.Accept || Tap(EKeys::E) || Tap(EKeys::Enter);
    const int Rows=PauseRows(Hall!=nullptr,Boss.Fighting());
    const int Step=Pad.NavY+int(Tap(EKeys::Down))-int(Tap(EKeys::Up));
    if (Step) { PauseItem=(PauseItem+(Step>0 ? 1 : -1)+Rows)%Rows; return true; }
    const int Change=Pad.NavX+int(Tap(EKeys::Right))-int(Tap(EKeys::Left));
    if (PauseItem>=SpeedRow && PauseItem<=EchoRow)
    {
        if (Change || Confirm)
        {
            const float Amount=Change<0 ? -.1f : .1f;
            if (PauseItem==SpeedRow) LookSpeed=FMath::Clamp(LookSpeed+Amount,.5f,2.f);
            if (PauseItem==InvertRow) FlipVertical=!FlipVertical;
            if (PauseItem==AudioRow) Volume=FMath::Clamp(Volume+Amount,0.f,1.f);
            if (PauseItem==ShadowsRow)
            {
                PerformanceMode=!PerformanceMode;
                // Only refresh lighting and foliage. Pose would advance other
                // visual state while the player is studying the paused view.
                if (JinCiGarden::Variant().Linying && !Pad.UsingPad) RefreshDaylight();
            }
            if (PauseItem==EchoRow) ExtendedEcho=!ExtendedEcho;
        }
        return true;
    }
    if (!Confirm) return true;
    if (PauseItem==ResumeRow) { SetIntermission(false); return true; }
    if (Hall)
    {
        SetIntermission(false);
        AskExit=true;
        return true;
    }
    if (Riding || InGust || Passage>0 || Turning>0 || PendingDrop>=0 || SaveFailed ||
        !GetCharacterMovement()->IsMovingOnGround()) return true;
    if (PauseItem==SaveOrExitRow && !AtRest()) return true;
    SetIntermission(false);
    if (PauseItem==SaveOrExitRow) Remember(true,true);
    else if (PauseItem==ReturnRow)
    {
        if (WalkIn) { Spirit={}; OpenApproach(false); }
        else ReturnToStart(false);
    }
    else if (Practice) { AskRestart=true; MessageFor=0; }
    else ListJourneys(true);
    return true;
}

void ACourtHUD::DrawIntermission(const ACourtRunner& R,float S,float W,float H)
{
    const FLinearColor Ink(.008,.025,.026,.955),Gold(1,.72,.31),Paper(.95,.91,.78),
        Jade(.36,.89,.75),Dim(.43,.56,.54),Line(.12,.235,.224);
    const int Rows=PauseRows(R.Hall!=nullptr,R.Boss.Fighting());
    const float Height=Rows*49+(R.Hall ? 198 : 229);
    const float Fit=FMath::Min3(1.f,W/600.f,H/(Height+38.f));
    S*=Fit; W/=Fit; H/=Fit;
    const float X=(W-564)*.5f,Y=(H-Height)*.5f;
    auto Box=[&](float L,float T,float Width,float Size,FLinearColor Tint)
    { DrawRect(Tint,(X+L)*S,(Y+T)*S,Width*S,Size*S); };
    auto Text=[&](const FString& Value,float L,float T,float Scale,FLinearColor Color,bool Align=false)
    {
        float Width=0,Th=0;
        if (Align) GetTextSize(Value,Width,Th,GEngine->GetMediumFont(),S*Scale);
        DrawText(Value,Color,(X+L)*S-Width,(Y+T)*S,GEngine->GetMediumFont(),S*Scale);
    };
    const bool Preview=JinCiGarden::Variant().Linying && !R.Pad.UsingPad &&
        R.PauseItem==ShadowsRow && !R.Hall && !R.Gallery && !R.Depth();
    if (Preview && PlayerOwner && PlayerOwner->IsInputKeyDown(EKeys::SpaceBar))
    {
        Box(18,H-Y-75,528,50,Ink);
        Text(R.PerformanceMode ? TEXT("流畅") : TEXT("精细"),38,H-Y-63,1.25,Jade);
        Text(TEXT("←  →  切换阴影      松开空格返回菜单"),140,H-Y-62,1.12,Paper);
        return;
    }
    Box(-X,-Y,W,H,FLinearColor(0,.012,.015,.47f));
    Box(0,0,564,Height,Ink); Box(0,0,564,3,Gold);
    Text(TEXT("暂  歇"),39,27,1.95,Gold);
    Text(TEXT("晋 水 崇 影     /     行 泉 使"),525,37,1.1,Dim,true);
    Box(39,82,486,1,Line);
    const bool CanReturn=!R.Riding && !R.InGust && R.Passage<=0 && R.Turning<=0 &&
        R.PendingDrop<0 && !R.SaveFailed && R.GetCharacterMovement()->IsMovingOnGround();
    const bool Safe=CanReturn && R.AtRest();
    const TCHAR* Items[]={TEXT("继续"),TEXT("镜头灵敏度"),TEXT("反转纵向视角"),TEXT("音效音量"),
        TEXT("日光阴影"),TEXT("回响有效时间"),R.Hall ? TEXT("离开挑战") : TEXT("手动保存"),TEXT("返回安全点"),
        R.Practice ? TEXT("重新练习") : TEXT("旅程册")};
    const FString Value[]={TEXT(""),FString::Printf(TEXT("%d %%"),FMath::RoundToInt(R.LookSpeed*100)),
        R.FlipVertical ? TEXT("开") : TEXT("关"),FString::Printf(TEXT("%d %%"),FMath::RoundToInt(R.Volume*100)),
        R.PerformanceMode ? TEXT("流畅") : TEXT("精细"),
        R.ExtendedEcho ? TEXT("辅助  0.35 秒") : TEXT("标准  0.20 秒"),R.Hall ? TEXT("确认后离开") : Safe ? TEXT("可保存") : TEXT("需在安全点站稳"),
        CanReturn ? TEXT("保留进度") : TEXT("暂不可用"),CanReturn ? TEXT("") : TEXT("暂不可用")};
    for (int I=0;I<Rows;I++)
    {
        const bool Here=I==R.PauseItem,Allowed=I<SaveOrExitRow || R.Hall || (I==SaveOrExitRow ? Safe : CanReturn);
        const float Top=99+49*I;
        if (Here) { Box(24,Top,516,45,FLinearColor(.03,.105,.105)); Box(24,Top,3,45,Gold); }
        Text(Items[I],43,Top+10,1.25,!Allowed ? Dim : Here ? Gold : Paper);
        const FString Detail=I>=SpeedRow && I<=EchoRow ? TEXT("‹    ")+Value[I]+TEXT("    ›") : Value[I];
        Text(Detail,515,Top+11,1.13,Allowed ? Jade : Dim,true);
    }
    Box(39,Height-(R.Hall ? 78 : 109),486,1,Line);
    if (Preview)
        Text(TEXT("按住空格预览场景    ←  →  切换日光阴影"),41,Height-86,1.10,Jade);
    else if (!R.Hall)
        Text(!CanReturn ? TEXT("待落稳且机关停止后可载入记录") :
             R.Pad.UsingPad ? TEXT("X  载入手动档         Y  载入自动档") : TEXT("F8  载入手动档         F9  载入自动档"),
             41,Height-86,1.10,CanReturn ? Jade : Dim);
    Text(R.Pad.UsingPad ? TEXT("十字键  选择与调整      A  确认      B  返回") :
         TEXT("方向键  选择与调整      E  确认      F10  返回"),41,Height-52,1.12,Gold);
}
