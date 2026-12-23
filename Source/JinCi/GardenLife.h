#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GardenLife.generated.h"

class UMaterialInterface;
class UProceduralMeshComponent;
struct FProcMeshSection;
namespace JinCiGarden
{
    struct FPreparedWalk;
    // Returns the first vertex of the fronds hanging below the waterline.
    int32 MakeLuochaoBank(FProcMeshSection& Mesh,bool Far=false);
    void MakeTinggen(FProcMeshSection& Mesh,int Quadrant,bool Far=false);
    void MakeYinpu(FProcMeshSection& Mesh);
    void MakeFloatingFans(FProcMeshSection& Mesh);
}

// A cosmetic layer shared by the two playable elevations. No Tick, collision or navigation.
UCLASS()
class AGardenLife : public AActor
{
    GENERATED_BODY()
public:
    AGardenLife();
    // Only Refresh installs scene components. The approach may start CPU work
    // while its architecture, pools and walkable surfaces are being built.
    bool Build();
    bool Ready() const;
    void PrepareWalk();
#if WITH_EDITOR
    void PrepareGateMaterials(const class UStaticMesh* Cypress, bool Menu);
#endif
    void DiscardPreparedWalk() { PendingWalk.Reset(); }
    void Refresh(bool Approach, bool Enabled, bool Fast, FVector Eye, bool Trim);
    // Only data crosses from the planted beds to the walkable level.
    const TArray<FVector>& GateTrunks() const { return GateAxes; }
    const TArray<FVector>& NorthTrunks() const { return NorthAxes; }
    const TArray<FVector>& GinkgoTrunks() const { return GinkgoAxes; }
    const TArray<FVector>& CypressAxes() const { return WalkAxes; }
    void UpdateCypressView(FVector Target,FVector Eye,FVector ArmEnd);
    bool HasSightTarget() const { return LastSight.Z>3000.; }
    void UpdateCanopies(FVector Eye,double Fov,bool Enabled);
    void UpdateWalkShadows(FVector Eye,bool Trim);
#if !UE_BUILD_SHIPPING
    void ProfileCrown(int32 Frame,bool Layered);
#endif

private:
    bool EnsureZone(bool Approach, bool Fast, FVector Eye, bool Trim);

    UMaterialInterface* WalkGrass();
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInterface> GrassFinish;
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Pigments;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UProceduralMeshComponent>> WalkPatches;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UProceduralMeshComponent>> CourtPatches;
    TSharedPtr<JinCiGarden::FPreparedWalk> PendingWalk;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> SightLeaves;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInstanceDynamic> SightBark;
    FVector LastSight=FVector::ZeroVector;
    TArray<FVector> WalkAxes,GateAxes,NorthAxes,GinkgoAxes;
    TArray<FBox> NorthCrowns;
    TArray<int32> WalkCasters,Canopies,ChannelPatches;
    int32 FanPatch=INDEX_NONE;
    FVector CanopyEye=FVector::ZeroVector;
    double CanopyFov=90.;
    bool CanopyReady=false,CanopyEnabled=false;
    FVector ShadowEye=FVector::ZeroVector;
    bool ShadowReady=false,LastTrim=false,ShadowPending=false;
    int32 LastZone=INDEX_NONE;
    bool Initialized=false;
    bool WalkRequested=false;
    bool CourtRequested=false;
};
