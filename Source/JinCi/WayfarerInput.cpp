#include "WayfarerInput.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "InputCoreTypes.h"

namespace
{
bool KeyboardActivity(APlayerController& PC,bool Held)
{
    for (const auto& K : {EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::E,EKeys::P,EKeys::R,
             EKeys::F,EKeys::Tab,EKeys::F10,EKeys::Escape,EKeys::Enter,EKeys::M,EKeys::SpaceBar,EKeys::LeftShift,
             EKeys::RightControl,EKeys::RightShift,EKeys::LeftControl,EKeys::One,EKeys::C,EKeys::Q,EKeys::G,EKeys::Up,EKeys::Down,EKeys::Left,
             EKeys::Right,EKeys::LeftMouseButton,EKeys::RightMouseButton,EKeys::F5,EKeys::F8,EKeys::F9,
             EKeys::MouseScrollUp,EKeys::MouseScrollDown,EKeys::Zero,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six})
        if (PC.WasInputKeyJustPressed(K) || (Held && PC.IsInputKeyDown(K))) return true;
    return false;
}
}

bool FWayfarerInput::KeyboardBusy(APlayerController& PC)
{
    return KeyboardActivity(PC,true);
}

bool FWayfarerInput::PadBusy(APlayerController& PC)
{
    for (const FKey& K:{EKeys::Gamepad_FaceButton_Left,EKeys::Gamepad_FaceButton_Right,
            EKeys::Gamepad_FaceButton_Bottom,EKeys::Gamepad_FaceButton_Top,
            EKeys::Gamepad_Special_Left,EKeys::Gamepad_Special_Right,EKeys::Gamepad_RightThumbstick,
            EKeys::Gamepad_LeftShoulder,EKeys::Gamepad_LeftTrigger,EKeys::Gamepad_RightTrigger,
            EKeys::Gamepad_DPad_Left,EKeys::Gamepad_DPad_Right,EKeys::Gamepad_DPad_Up,EKeys::Gamepad_DPad_Down})
        if (PC.IsInputKeyDown(K) || PC.WasInputKeyJustPressed(K)) return true;
    if (!PC.PlayerInput) return false;
    auto Raw=[&](FKey Key){return PC.PlayerInput->GetRawKeyValue(Key);};
    return Raw(EKeys::Gamepad_RightTriggerAxis)>.24f || Raw(EKeys::Gamepad_LeftTriggerAxis)>.24f ||
        JinCi::Stick::Read(Raw(EKeys::Gamepad_LeftX),Raw(EKeys::Gamepad_LeftY)).Active() ||
        JinCi::Stick::Read(Raw(EKeys::Gamepad_RightX),Raw(EKeys::Gamepad_RightY)).Active();
}

void FWayfarerInput::Read(APlayerController& PC)
{
    auto Press=[&](FKey Key){return PC.WasInputKeyJustPressed(Key);};
    auto Raw=[&](FKey Key){return PC.PlayerInput ? PC.PlayerInput->GetRawKeyValue(Key) : 0.f;};
    Left=JinCi::Stick::Read(Raw(EKeys::Gamepad_LeftX),Raw(EKeys::Gamepad_LeftY));
    Right=JinCi::Stick::Read(Raw(EKeys::Gamepad_RightX),Raw(EKeys::Gamepad_RightY));
    const int X=Horizontal.Step(Left.X);
    const int Y=Vertical.Step(Left.Y);
    const bool Wide=FMath::Abs(Left.X)>FMath::Abs(Left.Y);
    NavX=Press(EKeys::Gamepad_DPad_Left) ? -1 : Press(EKeys::Gamepad_DPad_Right) ? 1 : Wide ? X : 0;
    NavY=Press(EKeys::Gamepad_DPad_Up) ? -1 : Press(EKeys::Gamepad_DPad_Down) ? 1 : Wide ? 0 : -Y;
    Cycle=Target.Step(Right.X);
    Accept=Press(EKeys::Gamepad_FaceButton_Bottom);
    JumpUp=PC.WasInputKeyJustReleased(EKeys::Gamepad_FaceButton_Bottom);
    Cancel=Press(EKeys::Gamepad_FaceButton_Right);
    Interact=Press(EKeys::Gamepad_FaceButton_Left);
    Hold=PC.IsInputKeyDown(EKeys::Gamepad_FaceButton_Left);
    Extra=Press(EKeys::Gamepad_FaceButton_Top);
    Journal=Press(EKeys::Gamepad_Special_Left);
    Menu=Press(EKeys::Gamepad_Special_Right);
    Lock=Press(EKeys::Gamepad_RightThumbstick);
    Echo=Press(EKeys::Gamepad_LeftShoulder);
    // Some providers deliver both the threshold key and analog samples.
    const float Pressure=Raw(EKeys::Gamepad_RightTriggerAxis);
    const bool Down=PC.IsInputKeyDown(EKeys::Gamepad_RightTrigger) || Pressure>(Trigger ? .24f : .52f);
    Seal=!Trigger && (Down || Press(EKeys::Gamepad_RightTrigger));
    Trigger=Down;
    Slow=PC.IsInputKeyDown(EKeys::Gamepad_LeftTrigger) || Raw(EKeys::Gamepad_LeftTriggerAxis)>.32f;
    Drink=Press(EKeys::Gamepad_DPad_Up);
    Wedge=Press(EKeys::Gamepad_DPad_Left);
    Pillar=Press(EKeys::Gamepad_DPad_Right);
    QuickSave=Press(EKeys::Gamepad_DPad_Down);
    float DX=0,DY=0;
    PC.GetInputMouseDelta(DX,DY);
    if (Left.Active() || Right.Active() || Accept || Cancel || Interact || Extra || Journal || Menu ||
        Lock || Echo || Seal || Slow || Drink || Wedge || Pillar || QuickSave) UsingPad=true;
    if (UsingPad)
    {
        if (FMath::Abs(DX)+FMath::Abs(DY)>1.0f) UsingPad=false;
        if (KeyboardActivity(PC,false)) UsingPad=false;
    }
}

FString FWayfarerInput::Hint(const FString& Keyboard,bool InHall) const
{
    if (!UsingPad || Keyboard.IsEmpty()) return Keyboard;
    if (Keyboard.StartsWith(TEXT("WASD  移动"))) return TEXT("左摇杆  移动    右摇杆  镜头    A  跳跃    X  交互    RT  施印    LB  回响    B  闪避    RS  锁定    ↑  饮泉    LT  缓行    View  手记");
    if (Keyboard.StartsWith(TEXT("P  旅程"))) return TEXT("Menu  暂停与旅程     ↓  安全点保存     右摇杆横拨  切换锁定");
    if (Keyboard.StartsWith(TEXT("F5 ")) || Keyboard.StartsWith(TEXT("F8 ")) || Keyboard.StartsWith(TEXT("F9 ")))
        return Keyboard.StartsWith(TEXT("F5 ")) ? TEXT("↓  保存     Menu  暂停") : TEXT("Menu  暂停与载入");
    if (Keyboard.StartsWith(TEXT("黑鳞蓑衣  已"))) return Keyboard.Contains(TEXT("穿戴")) ?
        TEXT("蓑衣已穿戴   ·   Menu  暂停") : TEXT("蓑衣已收起   ·   Menu  暂停");
    if (Keyboard.StartsWith(TEXT("手动记录已保存"))) return TEXT("手动记录已保存  ·  暂停后按 X 载入");
    if (Keyboard.StartsWith(TEXT("按住 WASD"))) return TEXT("推动左摇杆，再按 B 闪避");
    if (Keyboard.StartsWith(TEXT("预览 "))) return Keyboard.Left(Keyboard.Find(TEXT("·")))+TEXT("·   十字键选择    A 确认    Y 复位    B 离开");
    if (Keyboard.Contains(TEXT("滚轮")) && Keyboard.Contains(TEXT("锁定"))) return TEXT("RS  锁定    ·    右摇杆左右拨动切换目标");
    if (Keyboard.Contains(TEXT("记录损坏"))) return TEXT("记录损坏，按 Y 可重开此旅程");
    FString S=Keyboard;
    // Long tokens first. Never replace a letter inside another key name.
    auto Sub=[&](const TCHAR* A,const TCHAR* B){S.ReplaceInline(A,B,ESearchCase::CaseSensitive);};
    Sub(TEXT("Ctrl"),TEXT("LT")); Sub(TEXT("Shift"),TEXT("B")); Sub(TEXT("Tab"),TEXT("View"));
    Sub(TEXT("WASD"),TEXT("左摇杆")); Sub(TEXT("鼠标"),TEXT("右摇杆")); Sub(TEXT("空格"),TEXT("A"));
    Sub(TEXT("左键"),TEXT("RT")); Sub(TEXT("右键"),TEXT("LB")); Sub(TEXT("F5"),TEXT("↓"));
    Sub(TEXT("F "),TEXT("RS ")); Sub(TEXT("E "),InHall ? TEXT("A ") : TEXT("X "));
    Sub(TEXT("Q "),TEXT("← ")); Sub(TEXT("G "),TEXT("→ ")); Sub(TEXT("C "),TEXT("Y "));
    Sub(TEXT("R "),InHall ? (Keyboard.Contains(TEXT("暂停")) ? TEXT("Menu ") : TEXT("B ")) : TEXT("Menu 返程 "));
    Sub(TEXT("1  饮泉"),TEXT("↑  饮泉")); Sub(TEXT("1  回复"),TEXT("↑  回复"));
    if (S.EndsWith(TEXT(" E"))) S[S.Len()-1]='X';
    return S;
}
