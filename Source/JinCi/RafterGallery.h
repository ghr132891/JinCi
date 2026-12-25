#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RafterGallery.generated.h"

namespace JinCi { struct Canopy; }
class UInstancedStaticMeshComponent;
class UProceduralMeshComponent;
class UPointLightComponent;
class UStaticMeshComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UStaticMesh;

// Temporary upper story. Its independent collision disappears with the actor.
UCLASS()
class ARafterGallery : public AActor
{
    GENERATED_BODY()
public:
    ARafterGallery();
    void Build();
    static bool HasWestGap();
    int PendingPaint(bool Prepare,int* Cursor=nullptr) const;
    void Refresh(const JinCi::Canopy& C,float Time,float FallTime);
    bool Ready() const;
    void ViewThroughWings(FVector Focus);
#if !UE_BUILD_SHIPPING
    double StudyTime=-1;
#endif
private:
    UPROPERTY()
    TArray<TObjectPtr<UStaticMesh>> Shapes;

    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Finishes;

    // Registered components belong to this actor. The handles below address
    // separate moving pieces without searching for actors on each game tick.
    using Piece=UStaticMeshComponent;
    struct StringSet
    {
        Piece *Bell=nullptr, *Cord=nullptr, *Tether=nullptr, *Mark=nullptr, *Released=nullptr;
        UProceduralMeshComponent *Pennant=nullptr, *Sash=nullptr;
        float RecoilAt=-1;
    };
    struct WingSet
    {
        Piece *Figure=nullptr, *Wake=nullptr, *Flash=nullptr;
        UInstancedStaticMeshComponent* Stripe=nullptr;
        UMaterialInstanceDynamic* Trace=nullptr; // held by Flash's override material
    };
    StringSet Knots[3];
    WingSet Wings[2];
    Piece *Doll=nullptr, *Weight=nullptr, *LiftCord=nullptr, *ExitMark=nullptr, *ExitPulse=nullptr;
    Piece* MaskFace=nullptr;
    Piece* Streamer=nullptr;
    UInstancedStaticMeshComponent *Links=nullptr, *Palms[2]={}, *Votives=nullptr, *Pins=nullptr, *Nails=nullptr;
    double Gesture=0, Lean=0, Tip=0, LastPoseTime=-1;
    Piece *Hands[2]={}, *Burst[2]={}, *Danger=nullptr, *ClockFace=nullptr, *Cloud=nullptr;
    UInstancedStaticMeshComponent *Drops=nullptr, *Spray=nullptr;
    UPointLightComponent* WarningLamp=nullptr;
    TArray<Piece*> Drawables;
    TArray<FTransform> Scratch;
    TArray<FTransform> PreviousPose[7];
    UInstancedStaticMeshComponent* Dew=nullptr;
    struct Runoff
    {
        FVector Start=FVector::ZeroVector;
        FVector Previous=FVector::ZeroVector;
        FVector Velocity=FVector::ZeroVector;
        double Age=-1;
    };
    Runoff Beads[12];
    double LastDewTime=-1;
    UPROPERTY()
    TObjectPtr<UMaterialInstanceDynamic> Pool=nullptr;
    UInstancedStaticMeshComponent* Splashes=nullptr;
    UInstancedStaticMeshComponent* WellParts[4]={};
    UInstancedStaticMeshComponent* LoftParts[4]={};
    UInstancedStaticMeshComponent* DeckParts[3]={};
    int32 CameraBoxes=0, SolidBoxes=0;
    double LastFall=-1;
    bool PoolActive=false;
    int32 LastMask=-1;
    bool Built=false;
    void BuildEffects();
    void WeaveSashes();
    void PrepareWingView();
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInstanceDynamic>> WingView;
    FVector LastWingFocus=FVector::ZeroVector;
};
