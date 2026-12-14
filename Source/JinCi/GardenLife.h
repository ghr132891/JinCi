#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GardenLife.generated.h"

class UMaterialInterface;
class UProceduralMeshComponent;

// A cosmetic layer shared by the two playable elevations. No Tick, collision or navigation.
UCLASS()
class AGardenLife : public AActor
{
    GENERATED_BODY()
public:
    AGardenLife();
    bool Build();
    bool Ready() const;
    void Refresh(bool Approach, bool Enabled,bool Fast);

private:
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Pigments;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UProceduralMeshComponent>> Patches;
    TArray<int32> Trees;
    int32 WalkCount=0;
    int32 LastZone=INDEX_NONE;
    bool Built=false;
};
