#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SanctumHall.generated.h"

class UBoxComponent;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UStaticMesh;

// The dry stonework is independent of combat, tide state and the central lotus.
// Coordinates are centimetres relative to the hall origin at (15000,0,7000).
UCLASS()
class ASanctumHall : public AActor
{
    GENERATED_BODY()
public:
    ASanctumHall();
    void Build();
    bool Ready() const;
    static float Height(double X,double Y);
    static int Side(double X,double Y);
private:
    UPROPERTY()
    TArray<TObjectPtr<UStaticMesh>> Shapes;
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Surfaces;
    TArray<UInstancedStaticMeshComponent*> Sections;
    TArray<UBoxComponent*> Supports;
};
