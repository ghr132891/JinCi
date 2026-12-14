#pragma once
#include "CoreMinimal.h"
#include "StickRules.h"

class APlayerController;

struct FWayfarerInput
{
    JinCi::Stick Left,Right;
    JinCi::Flick Horizontal,Vertical,Target;
    bool UsingPad=false,Accept=false,Cancel=false,Interact=false,Extra=false;
    bool Journal=false,Menu=false,Lock=false,Seal=false,Echo=false,Slow=false;
    bool Hold=false,Drink=false,Wedge=false,Pillar=false,JumpUp=false,QuickSave=false;
    bool Trigger=false;
    int NavX=0,NavY=0,Cycle=0;

    void Read(APlayerController& PC);
    static bool PadBusy(APlayerController& PC);
    static bool KeyboardBusy(APlayerController& PC);
    FString Hint(const FString& Keyboard,bool InHall=false) const;
};
