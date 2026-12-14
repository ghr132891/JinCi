#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "../../Prep/UE59/FishPondRules.h"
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
    virtual void Landed(const FHitResult& Hit) override;
    JinCi::PondProgress Progress;
    float Wet = 0, Drain = 0;
    bool Won = false;
    FString Prompt() const;
    FVector Target() const;
    FString Objective() const;
private:
    enum class Action { None, Lift, Switch, Lower, Up, Wedge, Pillar, Enter };
    Action Nearby() const;
    void Use();
    void ReturnToStart(bool Reset);
    void Sync();
    void Gust(FVector Dest, float Seconds);
    void Drive(float Dt);
    void TakeProof(float Dt);
    TArray<TWeakObjectPtr<AActor>> Linked;
    UPROPERTY()
    TArray<TObjectPtr<class UStaticMeshComponent>> Limbs;
    float Stride = 0;
    bool InGust = false;
    bool Testing = false, Capturing = false;
    int32 Stage = 0;
    float StageTime = 0;
};
