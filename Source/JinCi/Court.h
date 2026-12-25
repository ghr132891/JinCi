#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "../../Prep/UE59/FishPondRules.h"
#include "PilgrimVisual.h"
#include "Resonance.h"
#include "Undercurrent.h"
#include "Canopy.h"
#include "Sanctum.h"
#include "GateWatch.h"
#include "Prologue.h"
#include "Daylight.h"
#include "WayfarerInput.h"
#include "InputRecovery.h"
#include "PondRange.h"
#include "PondWake.h"
#include "Feimo.h"
#include "Fenshui.h"
#include "SiltTrail.h"
#include "Shiyin.h"
#include "Yuling.h"
#include "Fengjin.h"
#include "Guihuan.h"
#include "Xiumu.h"
#include "Huitai.h"
#include "Court.generated.h"

struct FJinCiJourneyCard
{
    FString Place,Elapsed,Date,ManualDetail;
    int Pages=0;
    bool Valid=false,Manual=false,Clear=false,Damaged=false,Newer=false;
    uint32 Stamp=0;
};

UCLASS()
class AJinCiMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AJinCiMode();
    virtual void InitGame(const FString& MapName,const FString& Options,FString& ErrorMessage) override;
    TSharedPtr<struct FStreamableHandle> TakeApproachAssets();
#if WITH_EDITOR && PLATFORM_MAC
    void PrepareApproachFinishes();
#endif
private:
    TSharedPtr<FStreamableHandle> ApproachAssets;
    double ApproachStart=0.;
};

UCLASS()
class ACourtHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
#if !UE_BUILD_SHIPPING
    int32 LastBridgeMask=-1;
#endif
    void DrawIntermission(const class ACourtRunner& Player,float Scale,float W,float H);
    void DrawJourneys(const class ACourtRunner& Player,float Scale,float W,float H);
    void DrawEncounter(const class ACourtRunner& Player,float Scale,float W,float H);
};

UCLASS()
class ACourtRunner : public ACharacter
{
    GENERATED_BODY()
public:
    ACourtRunner();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    virtual void CalcCamera(float DeltaTime,FMinimalViewInfo& OutResult) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void Landed(const FHitResult& Hit) override;
private:
    friend class ACourtHUD;
    enum class Action { None, Lift, Switch, Lower, Up, Wedge, Pillar, Enter, Unbind, Rotate, Cups,
        FirstDown, FirstUp, SecondDown, SecondUp, Pump, Raise, Descend, SideDoor, LeaveSide, Plunge,
        Gallery, LeaveGallery, Unknot, QuietBird, Unseal, Latch, FlushTile, WaitFlow, ToCourt, ToWalk, Rubbing, Measure, ReturnFlight, BridgeLeap, Wood, ResetHeads };
    Action Nearby() const;
    FString Prompt(bool* CanUnbind=nullptr) const;
    FString Objective() const;
    FVector Target() const;
    void Use();
    void ReturnToStart(bool Reset);
    void Sync();
    void Gust(FVector Dest, float Seconds);
    void Drive(float Dt);
    void TakeProof(float Dt);
#if !UE_BUILD_SHIPPING
    void ArtCamera(FVector Eye,FVector Subject,float FieldOfView);
    void StudyCanal(float Dt);
#endif
    void Controls(APlayerController& PC, float Dt);
    FWayfarerInput Pad;
    FJinCiDaylight Daylight;
    UPROPERTY()
    TObjectPtr<class AGardenLife> Garden;
    bool NewLight=true,Intermission=false,ConsumeConfirm=false;
    JinCi::InputRecovery Recovery;
    bool CourtVisible=true,MovementFrozen=false;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> CourtDecor,CourtShadows,GroveShadows;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> Floodable, ReturnFlights, BedWeeds, BankWeeds;
    TWeakObjectPtr<UStaticMeshComponent> WaterLilies,CypressTips,CanalWater;
    TWeakObjectPtr<UStaticMeshComponent> FarBank,HighBank,FarLilies,Dew;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> NearBanks,EastLow;
    bool LowHidden=false;
    void RefreshBoughs(bool Visible);
#if !UE_BUILD_SHIPPING
    bool ProfileHighBank=false;
    TWeakObjectPtr<UStaticMeshComponent> WholeBank;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> WestControl,WestSectors;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> OldVines;
#endif
    JinCiGarden::FPondRange PondRange;
    JinCi::FPondWake WaterContact;
    JinCi::Feimo::Burst Spray[4]{};
    TWeakObjectPtr<class UProceduralMeshComponent> SprayMesh;
    JinCi::FFenshui Bow;
    TWeakObjectPtr<class UMaterialInstanceDynamic> WaterEdge;
    void DrawWaterEdge(double TideZ);
    void InstallSpray();
    void UpdateSpray(int Slot,double TideZ);
    JinCi::FShiyin Shoes;
    TWeakObjectPtr<UProceduralMeshComponent> Prints;
    void InstallPrints();
    void UpdatePrints();
#if !UE_BUILD_SHIPPING
    void RangzhuRoute(float Dt);
    void YinpuRoute(float Dt);
    void GuosunRoute(float Dt);
    void GuitingRoute(float Dt);
    void ZhushengRoute(float Dt);
    void MingliangRoute(float Dt);
    void SprayRoute(float Dt);
    void PrintRoute(float Dt);
#endif
    TWeakObjectPtr<UStaticMeshComponent> SiltFloor;
    JinCi::FSiltTrail Trail;
    bool SiltVisible=false;
    void UpdateSilt(float Dt,bool Exposed);
    TWeakObjectPtr<UStaticMeshComponent> PoolSurface;
    bool ResidentWake=false, WestReflection=false, RushReflection=false;
    const TCHAR* ShoreTexture() const;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> StairWater,FarStairs;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInterface> StillPool;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UMaterialInterface>> MirrorSamples;
    TWeakObjectPtr<UStaticMeshComponent> ProfileSheet;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> MovingPool;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> StairFinish;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInterface> DistantSteps;
    TArray<TWeakObjectPtr<UPrimitiveComponent>> WindSigns;
    TWeakObjectPtr<class UMaterialInstanceDynamic> WindMetal[2];
    bool WindReady[2]={};
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInstanceDynamic> WindNearSilk;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInstanceDynamic> WindFarSilk;
    FVector WindFocus=FVector::ZeroVector;
    JinCi::Fengjin::Hold WindHold;
    TWeakObjectPtr<UPrimitiveComponent> SilkGuide;
    TWeakObjectPtr<UPrimitiveComponent> WindGrass;
    void InstallYinpu();
    TWeakObjectPtr<UPrimitiveComponent> JumpTrim;
    bool MissedGap=false;
    void InstallJumpTrim();
    double SouthLookDown=0., SouthReach=0.;
    uint64 SouthLookFrame=0;
    TWeakObjectPtr<UProceduralMeshComponent> CrossTimber,SideTimber,SouthBearing;
    TWeakObjectPtr<UProceduralMeshComponent> TowerBell,WheelMarks;
    void InstallTowerBell();
    void InstallLiangcai(UStaticMeshComponent* Frame,int Side);
    TArray<TWeakObjectPtr<UProceduralMeshComponent>> PaintedBeams;
    FString QuietGuide(bool CanUnbind) const;
    int SealGap() const;
    FString EastLockAdvice() const;
    int EastLockTarget=-1;
    void InstallReturnWind(FVector Start,FVector End);
    TWeakObjectPtr<UProceduralMeshComponent> ReturnWind,ReturnMarks,ReturnInlay;
    TArray<TWeakObjectPtr<UPrimitiveComponent>> SiltFans;
    UPrimitiveComponent* MakeReeds(const struct FProcMeshSection& Mesh,UMaterialInterface* Leaf,float Distance,
        struct FProcMeshSection* Reduced=nullptr);
    void RefreshReeds();
    void RefreshDaylight();
    void InstallTinggen();
    FString BedGoal() const;
    FString ReturnGoal() const;
    bool TakingWind=false;
    void InstallTingzhen(FVector Left,FVector Right);
    TWeakObjectPtr<UProceduralMeshComponent> TowerBases,EchoDashes;
    void RefreshWheel();
    void InstallLuochao();
    TWeakObjectPtr<UProceduralMeshComponent> WinchFace,EbbLines,ReturnFoam,SouthSeal;
    TWeakObjectPtr<UPrimitiveComponent> SouthReeds;
    bool WaitingOnWind() const;
    FString DrainGoal() const;
    FString TowerGoal() const;
    void InstallCrossTimber();
    void InstallTuoliang();
    void RefreshCrossTimber();
    FString CrossingGoal() const;
    FString RoofGoal() const;
    void InstallSilkGuide();
    TWeakObjectPtr<UPrimitiveComponent> OfferingStair;
    void InstallOfferingStair();
    void InstallWindSigns(FVector SouthEye,FVector UpperEye);
    TWeakObjectPtr<UPrimitiveComponent> BridgeInlays;
    void InstallBridgeInlays();
    void InstallLongchu(FVector Foot);
    void RefreshLongchu(bool Visible);
    TWeakObjectPtr<UPrimitiveComponent> PillarBase,PillarLocks,PillarSeal;
    float PillarStart=-1.f,PillarTurn=-1.f;
    void InstallYuling();
    void RefreshYuling(bool Show);
    void RingYuling();
    JinCi::Yuling::Strike ChimeStrike;
    TWeakObjectPtr<UPrimitiveComponent> ChimeStand,ChimeBody,ChimeWater,ChimeGuard;
    TWeakObjectPtr<class UMaterialInstanceDynamic> ChimeImage;
    void InstallLinglan();
    void InstallZhejie();
    TWeakObjectPtr<AActor> NorthStair;
    TWeakObjectPtr<UPrimitiveComponent> DrawFlight;
    TArray<TWeakObjectPtr<UPrimitiveComponent>> FlightBoxes;
    void PoseStair(bool Visible);
    int StairTurn=0;
    TWeakObjectPtr<UPrimitiveComponent> UpperRail;
    void InstallLanlian();
    TWeakObjectPtr<UPrimitiveComponent> RailCaps;
    void InstallLotusRelief(UStaticMeshComponent* Deck);
    void InstallLotusSupport();
    TWeakObjectPtr<UPrimitiveComponent> LotusRelief;
    TWeakObjectPtr<class UMaterialInstanceDynamic> LotusBronze;
    bool LotusRest=false;
    float LotusLight=0;
    void UpdateLotusRest();
    FString LotusCue(double Yaw) const;
    bool RestAllowed() const;
    bool SurfaceCalm() const;
    bool WetLotus=false;
#if WITH_EDITOR && PLATFORM_MAC
    void PrepareRevealedMaterials();
#endif
    void UpdateWaterContact(float Dt,bool Open);
    double NextPondWarmup=0.;
    void WarmPond();
    void RefreshPond(bool Visible);
    TWeakObjectPtr<class UMaterialInstanceDynamic> BankFinish, BridgeFinish, DeckFilm, BedFinish;
    void DressHall(UStaticMeshComponent* Frame,UStaticMeshComponent* Doors,UStaticMeshComponent* Orb);
    void ShowOffering(bool Open);
    TWeakObjectPtr<UStaticMeshComponent> Votive,Backcloth,Knockers;
    TWeakObjectPtr<class USpotLightComponent> SanctuaryLight;
    bool OfferingShown=false;
    bool GamepadTest=false,PerformanceMode=false;
    int PauseItem=0,TestFrame=0;
    FKey SimulatedKey;
    void PadRoute(APlayerController& PC);
    void ConnectInput();
    void DisconnectInput();
    void HandleActivation(bool Active);
    void HandleDevice(bool Connected,FPlatformUserId User);
    bool PrepareInput(APlayerController& PC);
    bool HoldingInteraction(APlayerController& PC) const;
    void SetIntermission(bool Active);
    bool PauseControls(APlayerController& PC);
    void ApplyViewSettings();
    float LookSpeed=1.f,Volume=1.f;
    bool FlipVertical=false,ExtendedEcho=false;
    FDelegateHandle DeviceHandle,FocusHandle,ReturnHandle,SlateHandle;
    void Advance(float Dt);
    void Pose(float Dt);
    void Flash(const FString& Message, float Time=1.6f);
    void BeginMotion(JinCi::MoveKind K, FVector Heading);
    bool CanSee(int Id, float Range, float Height=120) const;
    int ChooseBell(float Range) const;
    int QuietBell() const;
    int WoodCandidate() const;
    int NearHead() const;
    void Pour(int Key);
    void RitualPieces();
    void UpdatePieces();
    int Remaining() const { return int(!Bells[0].Cleared())+int(!Bells[1].Cleared()); }
    int Depth() const;
    FVector FocusPoint(int Id) const;
    JinCi::UnderInput Sense() const;
    Action DeepAction() const;
    void Pass(FVector Foot, float Yaw, const TCHAR* Message);
    bool DeepUse(Action Act);
    void DeepStep(float Dt);
    void DeepHit(int Id, int Amount);
    void DeepTest(float Dt);
    void ShrineTest(float Dt);
    int GuiliuStep=0;
    float HeadReset=0;
    void SafeStone(bool Fall);
    void Snapshot(TArray<uint8>& Data) const;
    void InitPractice();
    TArray<uint8> PracticeStart;
    bool PracticeLoft=false;
    bool Remember(bool Force=false,bool Manual=false);
    bool Recover(bool Manual=false);
    bool AtRest() const;
    bool JourneyControls(APlayerController& PC);
    FString JournalName(int Id) const;
    void ListJourneys(bool DuringPlay);
    bool SelectJourney(bool Manual,bool Start);
    bool VerifyBooks();
    void ArchiveStep(APlayerController& PC);
    bool ArchiveTest=false,ArchiveRead=false;
    int ArchiveFrame=0;
    FKey ArchiveKey;
    FJinCiJourneyCard Cards[3];
    int Cursor=0,CurrentBook=0;
    bool FromPlay=false,Practice=false;
    double ElapsedPlay=0;
    uint32 BookGeneration=0;
    void JumpFromStone();
    void OpenApproach(bool AtExit);
    void CloseApproach();
    int NearPage() const;
    void CollectPage();
    void LessonStep(float Dt,bool Hit);
    void WalkTest(float Dt);
    bool VerifyPriorJournals() const;
    bool PractisingOnReturn() const;
    bool CanFaceThirdChannel() const;
    bool TurningToThirdChannel() const;
    FString PaperTip() const;
    const TCHAR* YardHint(bool Detail) const;
    bool FollowingScroll() const;
    FString LongPoolHint(bool Detail) const;
    FString ApproachGoal() const;
    JinCi::Guihuan::LookMotion BankLook;
    UPROPERTY()
    TObjectPtr<class ATempleWalk> WalkIn;
    UPROPERTY()
    TObjectPtr<class ARiverNotes> NotesActor;
    JinCi::Prologue Intro;
    bool ReturnToLane=false;
    int8 EnteredYard=0;
    int WalkStage=0, SelectedPage=-1, PageNotice=-1;
    bool ShowPages=false,ContinueMenu=false,AskRestart=false,FastStart=false;
    JinCi::GateInput GateSense(int Only=-1) const;
    Action GateAction() const;
    void GateStep(float Dt);
    void GateHit(int Id,int Amount);
    void SwitchCloak();
    UPROPERTY()
    TObjectPtr<class AGateProcession> Surface;
    JinCi::GateWatch Watch;
    bool Sluice=false,Flush=false,Equipped=false;
    int GateStage=0;
    void StartBattle();
    void LeaveBattle();
    void CloseHall();
    void FinalTest(float Dt);
    bool BattleControls(APlayerController& PC);
    void BattleStep(float Dt,bool Hit);
    void FrameEnding();
    void ConfirmHall();
    UPROPERTY()
    TObjectPtr<class ASanctumHall> Hall;
    UPROPERTY()
    TObjectPtr<class ALotusStage> LotusActor;
    UPROPERTY()
    TObjectPtr<class ACameraActor> FinaleCamera;
    JinCi::Sanctum Boss,Record;
    JinCi::Resonance BeforeReplay;
    bool AskExit=false,WedgeKey=false,PillarKey=false,SkipFilm=false;
    bool FinalOnly=false;
    int FinalMask=3,FilmStep=0;
    float FilmTimer=0;
    JinCi::CanopyInput LoftInput() const;
    void OpenLoft();
    void CloseLoft();
    void LoftStep(float Dt);
    void LoftHit(int Id);
    void LoftTest(float Dt);
    UPROPERTY()
    TObjectPtr<class ARafterGallery> Gallery;
    JinCi::Canopy Crown;
    float WindSeconds=0,PaintBudget=0;
    int PaintCursor=0;
    FVector LastBoard=FVector::ZeroVector;
    float WeightTime=-1, LoftTimer=0;
    int LoftStage=0, WestTrial=0;
    UPROPERTY()
    FPilgrimVisual Visual;
    UPROPERTY()
    TObjectPtr<class AWaterPalace> PalaceActor;
    JinCi::Undercurrent Below;
    bool BackFromLoft=false;
    float GalleryFlow=0, Passage=0;
    bool LeverHeld=false, Pulse=false, PlungeArmed=false, Cloak=false;
    FString Profile=TEXT("JinCi_WaterPalace_v1");
    FString Journal=TEXT("JinCi_WaterPalace_v1");
    int DiveStep=0;
    bool LoftFirst=false;
    int LiftVisits=0, LiftRetries=0, LiftCalls=0;
    JinCi::CupGuide CupMenu;
    float DiveTime=0, NextSave=0;
    int PendingDrop=-1;
    JinCi::ReturnLift Hoist;
    int Riding=0;
    float RideTime=0, SplashTime=0;
    enum class Cue { Chime,Splash,Surge,Wheel,Clear };
    UPROPERTY()
    TArray<TObjectPtr<class USoundWave>> Audio;
    void Sound(Cue Which,FVector At, float Gain=1.f);
    FVector DrySpot=FVector::ZeroVector;
    uint32 LastMark=0;
    bool SaveFailed=false;
    JinCi::PondProgress Progress;
    JinCi::Resonance Spirit;
    JinCi::Bell Bells[2];
    JinCi::WoodSeal Seals[2];
    int ExposedBells=0;
    JinCi::Shrine Puzzle;
    float Wet=0, Drain=0, Time=0, MessageFor=0, FlashFor=0, Turning=0, WaveGap=0;
    int Locked=-1, TurningIndex=-1;
    bool HoldCrossing=false, Won=false, InGust=false, Quiet=false, Reading=false, Measuring=false;
    bool NorthTrial=false, NorthRetried=false;
    int NorthStop=1;
    bool WalkNorth(float Dt,bool Down);
    bool WoodTest=false, BothWood=false;
    bool Testing=false, Capturing=false, SneakTest=false, FixedView=false;
    FString Notice;
    FVector DodgeDirection=FVector::ZeroVector;
    FVector EffectLocation=FVector::ZeroVector;
    TArray<TWeakObjectPtr<AActor>> Linked;
    TArray<TWeakObjectPtr<AActor>> CollisionPosts;
    UPROPERTY()
    TArray<TObjectPtr<class UStaticMeshComponent>> Pieces;
#if !UE_BUILD_SHIPPING
    bool MeasureBench=false;
    bool TilePair=false,CrownPair=false;
    int32 EntryProbe=INDEX_NONE;
    double EntryClock=0.;
    bool WaterPair=false,ShadowPair=false,CanopyPair=false,PaperPair=false,RoofPair=false,TrackPair=false,ProfileTrim=false;
#endif
    int32 Stage=0, TestInput=0;
    float StageTime=0;
};
