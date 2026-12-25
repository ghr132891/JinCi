#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GateProcession.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UPointLightComponent;
namespace JinCi { struct GateWatch; struct WoodSeal; }

// Gate visuals and the deployable footway. Combat and timers belong to GateWatch.
UCLASS()
class AGateProcession : public AActor
{
    GENERATED_BODY()
public:
    AGateProcession();
    void Build();
    bool Ready() const;
    void TowerFloor(int Id,FVector Base,const JinCi::WoodSeal& Seal,float Warning,float Time,bool Visible);
    bool SpringOpen() const { return SpringState==2; }
    bool NorthOpen() const { return NorthActive; }
    bool BypassOpen() const { return PathOpen; }
    void Refresh(const JinCi::GateWatch& Watch,float Time,bool Shown,bool Sluice,bool Solved,bool Cleared,FVector Focus);
private:
    UPROPERTY()
    TArray<TObjectPtr<UStaticMesh>> Shapes;
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Paints;

    using Piece=UStaticMeshComponent;
    Piece* Make(int Model,int Paint=-1,bool Instanced=false);
    void PrepareCommander();
    void BuildSpring();
    void ShowSpring(bool Shown,bool Cleared);
    int SpringState=0;
    UInstancedStaticMeshComponent *SpringWalk=nullptr,*SpringRail=nullptr,*SpringGate=nullptr,*SpringPool=nullptr;
    void BuildNorth();
    UInstancedStaticMeshComponent *NorthSteps=nullptr, *NorthRails=nullptr;
    bool NorthActive=false;
    UPROPERTY()
    TArray<TObjectPtr<class UMaterialInstanceDynamic>> CommanderView;
    FVector LastFocus=FVector::ZeroVector;
    TArray<Piece*> Parts;
    Piece *Well[2]={}, *TowerBoards[2][3]={}, *Pins[2][4]={};
    Piece *Body[9]={}, *Sense[9]={}, *Knot[2]={};
    Piece *Wheel=nullptr, *Flame=nullptr, *Inner=nullptr, *Masks[2]={};
    Piece *Housing=nullptr, *Rotor=nullptr, *Control=nullptr, *Beast=nullptr;
    Piece *Closed[2]={}, *Opened[2]={}, *Valve=nullptr, *Breath=nullptr;
    UPointLightComponent* Lantern=nullptr;
    TArray<UInstancedStaticMeshComponent*> Lines;
    TArray<TArray<FTransform>> Strokes;
    TArray<Piece*> Bypass;
    UInstancedStaticMeshComponent* BypassEdges=nullptr;
    bool PathOpen=false;
    bool Built=false, Showing=false;
};
