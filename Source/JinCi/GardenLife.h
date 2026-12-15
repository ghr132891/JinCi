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
    // Build prepares shared materials. Only Refresh requests geometry.
    bool Build();
    bool Ready() const;
    void Refresh(bool Approach, bool Enabled, bool Fast);

private:
    bool EnsureZone(bool Approach, bool Fast);

    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Pigments;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UProceduralMeshComponent>> WalkPatches;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UProceduralMeshComponent>> CourtPatches;
    TArray<int32> WalkCasters;
    int32 LastZone=INDEX_NONE;
    bool Initialized=false;
    bool WalkRequested=false;
    bool CourtRequested=false;
};
