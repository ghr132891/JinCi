#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MireVisual.h"
#include "WaterPalace.generated.h"

class UStaticMeshComponent;
namespace JinCi { struct Shrine; struct Undercurrent; struct CupStream; }

// Floor-local XY displacements use the same orientation as the courtyard.
namespace Palace
{
    // Keep the full B3 ceiling below the landscape skirt at z=-2800.
    inline const FVector First(0,-5030,-700), Second(0,-5030,-2000), Third(0,-5030,-4200);
    inline const FVector Canal(1240,1890,-700), Branch(490,335,0), Altar(0,60,0);
    inline const FVector Upstairs(0,1300,20), Cups(0,-1100,20), Descent(800,-1200,20);
    inline const FVector Back(0,1410,270), West(1240,680,270), East(-1240,680,150);
    inline const FVector Reward(0,-490,0), Lift(0,-1260,0), Landing(2360,0,0);
    inline FVector Origin(int Floor) { return Floor==1 ? First : Floor==2 ? Second : Third; }
    inline int Zone(int Index) { return Index<2 ? 1 : Index<5 ? 2 : 3; }
    inline bool Perch(double X,double Y) { return FMath::Abs(X)<=185 && Y>255 && Y<680; }
    inline bool Pool(double X,double Y) { return FMath::Abs(X)>390 && FMath::Abs(Y)>390; }
    bool Channel(int I,const JinCi::Shrine& P);
}

UCLASS()
class AWaterPalace : public AActor
{
    GENERATED_BODY()
public:
    AWaterPalace();
    void Build(bool GuideDescent,bool AlignCanal,UMaterialInterface* WetStone);
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    void UpdateCanal(double Tide,bool InCourt,bool Open);
    FVector CanalEntry() const { return AlignedCanal ? FVector(1450,2130,-700) : Palace::Canal; }
    FVector CanalExit() const { return AlignedCanal ? FVector(1450,1890,-700) : Palace::Canal+FVector(205,0,0); }
    bool HasCanalShell() const { return IsValid(CanalShell); }
    double CanalRange() const { return AlignedCanal ? 174. : 194.; }
    void Refresh(int Floor, bool Exposed, bool Collected, const JinCi::Shrine& Puzzle,
                 const JinCi::Undercurrent& Sounds, float Now, float Flow, float CarHeight,
                 const JinCi::CupStream* Stream=nullptr);
    void StepGallery(float Dt,bool Flooded,float X,float Y,float Gain,FVector2D Motion);
    bool Ready() const;
#if !UE_BUILD_SHIPPING
    void ShowStudyWater(bool Show);
    void TraceCanal(int Frame,double Tide,bool Open) const;
#endif
private:
    UPROPERTY()
    TArray<TObjectPtr<class UStaticMesh>> Shapes;
    UPROPERTY()
    TArray<TObjectPtr<class UMaterialInterface>> Surfaces;
    using Mesh = UStaticMeshComponent;
    Mesh* Make(int Kind,int Mat=-1);
    void Box(FVector Place,FVector Size,int Mat,bool Solid=false,float Yaw=0);
    void Decor(int Kind,FVector Place,float Yaw=0,double Scale=1);
    void Lamp(FVector Place,double Scale=1);
    void Glow(FVector Place,FLinearColor Tint,float Power,float Range);
    void Room(int Floor,int HalfX,int HalfY);
    void Balcony(FVector Center,float Height);
    void LightDescent();
    void DressDescent();
    void BuildShrine();
    void BuildCanal(UMaterialInterface* WetStone);
    // Only the entrance belongs to the pond. The markers stay with the puzzle.
    UPROPERTY()
    TObjectPtr<AActor> CanalShell;
    AActor* BuildingShell=nullptr;
    TArray<TPair<class UPointLightComponent*,float>> CanalLights;
    double CrestZ=0;
    double PreviousTide=10000;
    bool AlignedCanal=false;
    void BuildGallery();
    void BuildCistern();
    void DressCistern();
    void ShareTide(Mesh* Part);
    bool CoverStone=false;
    int CoveredSupports=0;
    float LastWaterline=-1000.f;
    TMap<UMaterialInterface*,class UMaterialInstanceDynamic*> TidalSurfaces;
    // Non-owning references to registered components. All geometry is owned by this actor.
    void RegisterPart(USceneComponent* Part);
    TArray<USceneComponent*> Chambers[2];
    int BuildingFloor=0, VisibleFloor=0;
    TArray<Mesh*> Figures, Rim, Clock, Marks, Channels, Indicators, Wake, Fan;
    UPROPERTY()
    TObjectPtr<class UPoseableMeshComponent> Mire;
    FMireVisual Creature;
    bool MireReady=false;
    Mesh* Wheels[2]={};
    UMaterialInstanceDynamic* BowlWater[2]={};
    UMaterialInstanceDynamic* GalleryWater=nullptr; // retained by Flood
    bool SurgeWater=false;
    FLinearColor LastSurge[2]={FLinearColor::Transparent,FLinearColor::Transparent};
    FLinearColor Footprints[3]={{0,0,-1,0},{0,0,-1,0},{0,0,-1,0}};
    FLinearColor GalleryWake{0,0,0,0};
    int NextFootprint=0;
    float LastFill[2]={-1.f,-1.f};
    Mesh *Car=nullptr, *Trim=nullptr;
    Mesh *Pool=nullptr, *Flood=nullptr, *Reward=nullptr, *LightColumn=nullptr;
};
