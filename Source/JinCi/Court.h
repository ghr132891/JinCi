#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "../../Prep/UE59/FishPondRules.h"
#include "PilgrimVisual.h"
#include "Resonance.h"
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
    enum class Action { None, Lift, Switch, Lower, Up, Wedge, Pillar, Enter, Unbind, Rotate, Cups };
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
    FPilgrimVisual Visual;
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
