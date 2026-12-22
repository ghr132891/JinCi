#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GateProcession.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UPointLightComponent;
namespace JinCi { struct GateWatch; }

// Visuals only. The patrol, aiming and sluice timers belong to GateWatch.
UCLASS()
class AGateProcession : public AActor
{
    GENERATED_BODY()
public:
    AGateProcession();
    void Build();
    bool Ready() const;
    void Refresh(const JinCi::GateWatch& Watch,float Time,bool Shown,bool Sluice,bool Solved,FVector Focus);
private:
    UPROPERTY()
    TArray<TObjectPtr<UStaticMesh>> Shapes;
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Paints;

    using Piece=UStaticMeshComponent;
    Piece* Make(int Model,int Paint=-1,bool Instanced=false);
    void PrepareCommander();
    UPROPERTY()
    TArray<TObjectPtr<class UMaterialInstanceDynamic>> CommanderView;
    FVector LastFocus=FVector::ZeroVector;
    TArray<Piece*> Parts;
    Piece *Body[9]={}, *Sense[9]={}, *Knot[2]={};
    Piece *Wheel=nullptr, *Flame=nullptr, *Inner=nullptr, *Masks[2]={};
    Piece *Housing=nullptr, *Rotor=nullptr, *Control=nullptr, *Beast=nullptr;
    Piece *Closed[2]={}, *Opened[2]={}, *Valve=nullptr, *Breath=nullptr;
    UPointLightComponent* Lantern=nullptr;
    TArray<UInstancedStaticMeshComponent*> Lines;
    TArray<TArray<FTransform>> Strokes;
    bool Built=false, Showing=false;
};
