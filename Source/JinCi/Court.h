#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "../../Prep/UE59/FishPondRules.h"
#include "PilgrimVisual.h"
#include "Resonance.h"
#include "Undercurrent.h"
#include "Canopy.h"
#include "Court.generated.h"

UCLASS()
class AJinCiMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AJinCiMode();
};

UCLASS()
class ACourtHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS()
class ACourtRunner : public ACharacter
{
    GENERATED_BODY()
public:
    ACourtRunner();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void Landed(const FHitResult& Hit) override;
private:
    friend class ACourtHUD;
    enum class Action { None, Lift, Switch, Lower, Up, Wedge, Pillar, Enter, Unbind, Rotate, Cups,
        FirstDown, FirstUp, SecondDown, SecondUp, Pump, Raise, Descend, SideDoor, LeaveSide, Plunge,
        Gallery, LeaveGallery, Unknot, QuietBird };
    Action Nearby() const;
    FString Prompt() const;
    FString Objective() const;
    FVector Target() const;
    void Use();
    void ReturnToStart(bool Reset);
    void Sync();
    void Gust(FVector Dest, float Seconds);
    void Drive(float Dt);
    void TakeProof(float Dt);
    void Controls(APlayerController& PC, float Dt);
    void Advance(float Dt);
    void Pose(float Dt);
    void Flash(const FString& Message, float Time=1.6f);
    void BeginMotion(JinCi::MoveKind K, FVector Heading);
    bool CanSee(int Id, float Range, float Height=120) const;
    int ChooseBell(float Range) const;
    int QuietBell() const;
    int NearHead() const;
    void Pour(int Key);
    void RitualPieces();
    void UpdatePieces();
    int Remaining() const { return int(!Bells[0].Cleared())+int(!Bells[1].Cleared()); }
    int Depth() const;
    FVector FocusPoint(int Id) const;
    JinCi::UnderInput Sense() const;
    Action DeepAction() const;
    void Pass(FVector Foot, float Yaw, const TCHAR* Message);
    bool DeepUse(Action Act);
    void DeepStep(float Dt);
    void DeepHit(int Id, int Amount);
    void DeepTest(float Dt);
    void SafeStone(bool Fall);
    void Remember(bool Force=false);
    void Recover();
    void JumpFromStone();
    JinCi::CanopyInput LoftInput() const;
    void OpenLoft();
    void CloseLoft();
    void LoftStep(float Dt);
    void LoftHit(int Id);
    void LoftTest(float Dt);
    UPROPERTY()
    TObjectPtr<class ARafterGallery> Gallery;
    JinCi::Canopy Crown;
    FVector LastBoard=FVector::ZeroVector;
    float WeightTime=-1, LoftTimer=0;
    int LoftStage=0;
    UPROPERTY()
    FPilgrimVisual Visual;
    UPROPERTY()
    TObjectPtr<class AWaterPalace> PalaceActor;
    JinCi::Undercurrent Below;
    float GalleryFlow=0, Passage=0;
    bool LeverHeld=false, Pulse=false, PlungeArmed=false, Cloak=false;
    FString Journal=TEXT("JinCi_WaterPalace_v1");
    int DiveStep=0, CupSelection=1;
    float DiveTime=0, NextSave=0;
    int PendingDrop=-1;
    int Riding=0;
    float RideTime=0, SplashTime=0;
    enum class Cue { Chime,Splash,Surge,Wheel,Clear };
    UPROPERTY()
    TArray<TObjectPtr<class USoundWave>> Audio;
    void Sound(Cue Which,FVector At, float Gain=1.f);
    FVector DrySpot=FVector::ZeroVector;
    uint32 LastMark=0;
    JinCi::PondProgress Progress;
    JinCi::Resonance Spirit;
    JinCi::Bell Bells[2];
    JinCi::Shrine Puzzle;
    float Wet=0, Drain=0, Time=0, MessageFor=0, FlashFor=0, Turning=0, WaveGap=0;
    int Locked=-1, TurningIndex=-1;
    bool HoldCrossing=false, Won=false, InGust=false, Quiet=false, Reading=false, Measuring=false;
    bool Testing=false, Capturing=false, SneakTest=false;
    FString Notice;
    FVector DodgeDirection=FVector::ZeroVector;
    FVector EffectLocation=FVector::ZeroVector;
    TArray<TWeakObjectPtr<AActor>> Linked;
    TArray<TWeakObjectPtr<AActor>> CollisionPosts;
    UPROPERTY()
    TArray<TObjectPtr<class UStaticMeshComponent>> Pieces;
    int32 Stage=0, TestInput=0;
    float StageTime=0;
};
