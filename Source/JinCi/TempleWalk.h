#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Huimo.h"
#include "Xinglu.h"
#include "Luodi.h"
#include "Shequ.h"
#include "Xianbian.h"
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
    void GuardCypresses(const TArray<FVector>& Points,const TArray<FVector>& Gate,const TArray<FVector>& North,
                          const TArray<FVector>& Ginkgo);
    bool HasMeasures() const { return MeasureSurface!=nullptr; }
    bool NearMeasures(FVector Position) const;
    bool StartMeasure() { return MeasureSurface && Demo.Begin(); }
    bool AdvanceMeasure(float Dt);
    JinCi::Xianbian::Visit Visit;
    JinCi::SpringWatch Watch;
    JinCi::FInkReading Ruler;
    int CanalSide=0;
    bool HasRuler() const { return RulerMID!=nullptr; }
    void ResetRuler(bool Clear);
    void ReadRuler(bool Clear,bool Hold,FVector Player);
    void StepRuler(double Dt,bool Held,bool Still);
    FVector RulerEye() const { return ReadingEye; }
    FVector MeasureOrigin() const;
    const JinCi::SpringLesson& Measure() const { return Demo; }
    void ReflectPaper(const FTransform& Pose);
    void MissedEcho(FVector Origin);
    void PrintRipple(FVector Scroll);
    const JinCi::FTileEcho& ListeningPractice() const { return EchoSteps; }
    bool HasListeningTiles() const { return TileVoice!=nullptr; }
    float UpdateChannels(FVector Foot,bool Ground,bool Slow,double Dt);
    float ChannelBoots(FVector Player,const struct FPilgrimVisual& Pose,bool Slow,FVector& Hit,float (&Soak)[2]);
    FString CrossingHint(FVector Player,double Yaw) const;
    void BrushFans(const struct FPilgrimVisual& Pose,FVector At,FVector Travel,double Dt,bool Walking,bool Slow);
#if !UE_BUILD_SHIPPING
    void StartLeafTake();
#endif
    const TCHAR* LeafHint() const;
    bool HasChannels() const { return FordWater[0]!=nullptr; }
    const JinCi::FShequ& ChannelAt(int I) const { return Ford[I]; }
    void UpdateTiles(FVector Position,bool Grounded,bool Moving,bool Slow,float Gain,float Dt);
    void UpdateApron(FVector Position,bool Grounded,float Dt);
#if !UE_BUILD_SHIPPING
    void ProfileRoofs(bool Simplify);
    void ProfileTiles(int32 Frame);
    bool ProfileApron(int32 Frame,bool Shadows);
    static bool ProfileWater(int32 Frame,class UStaticMeshComponent* Sheet,
                             UMaterialInterface* Control,UMaterialInterface* Candidate);
#endif

private:
    UPROPERTY(Transient)
    TObjectPtr<class USoundWave> TileVoice;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> RulerMID;
    FVector ReadingEye=FVector::ZeroVector;
    FVector ChooseRulerEye(FVector Player) const;
    void RefreshInk();
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> FordWater[3];
    JinCi::FShequ Ford[3];
    JinCi::ListeningTiles TileSteps;
    JinCi::FTileEcho EchoSteps;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> FallenFans;
    void SetFans();
    void UpdateFans(int Changed);
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> RoadFans;
    TArray<FVector2D> FanRoots;
    JinCi::FXinglu LeafSteps;
    void SetRoadFans(UMaterialInterface* Source);
    UPROPERTY(Transient)
    TObjectPtr<class UTexture2D> LeafFlight;
    TArray<JinCi::FLuodi> Landing;
    bool Airborne=false;
    int LeafReturn=0;
    void PublishLeaves();
    JinCi::SpringLesson Demo;
    bool ProfiledWater=false;
    void BuildMeasure();
    void DrawMeasure();
    UPROPERTY(Transient)
    TObjectPtr<class UProceduralMeshComponent> MeasureSurface;
    UPROPERTY()
    TArray<TObjectPtr<UStaticMesh>> Shapes;
    UPROPERTY()
    TArray<TObjectPtr<UMaterialInterface>> Surfaces;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> ApronWater;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> ApronControl;
#if !UE_BUILD_SHIPPING
    TArray<class UInstancedStaticMeshComponent*> RoofBodies,RoofProxies;
    class UInstancedStaticMeshComponent* TilePanel=nullptr;
    TArray<class UInstancedStaticMeshComponent*> PlainTiles;
    int32 PaperFrames=0;
    class UStaticMeshComponent* ApronSheet=nullptr;
#endif
    FVector2D ApronCentre=FVector2D::ZeroVector;
    FVector2D ApronSpan=FVector2D::ZeroVector;
    FVector2D LastStep=FVector2D::ZeroVector;
    FLinearColor Wake[2]={FLinearColor(0,0,-1,0),FLinearColor(0,0,-1,0)};
    FLinearColor LessonPulse=FLinearColor(0,0,-1,0);
    bool HasLessonPulse=false;
    FLinearColor PrintWave=FLinearColor(0,0,-1,0);
    bool HasPrintWave=false;
    int32 NextWake=0;
    bool InApron=false;
    TArray<UPrimitiveComponent*> Parts;
    int32 GroundCount=0;
    bool GuardedTrees=false;
    bool Built=false;
};
