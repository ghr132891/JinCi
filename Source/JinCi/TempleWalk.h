#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TempleWalk.generated.h"

class UStaticMesh;
class UMaterialInterface;
class UPrimitiveComponent;

// Standalone approach at elevation 3600. All actors, hints and progress
// relating to the playable lesson are owned by the runner.
UCLASS()
class ATempleWalk : public AActor
{
    GENERATED_BODY()
public:
    ATempleWalk();
    void Build();
    bool Ready() const;

private:
    UPROPERTY()
    TArray<TObjectPtr<UStaticMesh>> Shapes;
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Surfaces;
    TArray<UPrimitiveComponent*> Parts;
    int32 GroundCount=0;
    bool Built=false;
};
