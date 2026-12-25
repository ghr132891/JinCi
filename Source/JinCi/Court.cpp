#include "Court.h"
#include "Algo/Find.h"
#include "ListeningTiles.h"
#include "Zhejie.h"
#include "Jiechu.h"
#include "Jieyi.h"
#include "Diaojie.h"
#include "Xiyin.h"
#include "ProceduralMeshComponent.h"
#include "InputKeyEventArgs.h"
#include "WaterPalace.h"
#include "RafterGallery.h"
#include "Xisuo.h"
#include "Zhadao.h"
#include "Beilang.h"
#include "Houquan.h"
#include "GateProcession.h"
#include "RiverNotes.h"
#include "CypressSites.h"
#include "GardenLife.h"
#include "GardenEdition.h"
#include "Zhaojie.h"
#include "Rangzhu.h"
#include "Yinpu.h"
#include "Guosun.h"
#include "Tinggen.h"
#include "Luochao.h"
#include "Linying.h"
#include "Chengbo.h"
#include "Liangcai.h"
#include "Zhongbai.h"
#include "Zhuji.h"
#include "Chihen.h"
#include "Mingliang.h"
#include "BridgeGuide.h"
#include "Lanlian.h"
#include "Xiejie.h"
#include "Linglan.h"
#include "Lingcui.h"
#include "Longchu.h"
#include "Chuishou.h"
#include "Liangyin.h"
#include "DistantRange.h"
#include "TempleWalk.h"
#include "LotusStage.h"
#include "SanctumHall.h"
#include "Sound/SoundWave.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Camera/CameraActor.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "GameFramework/SpringArmComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/Material.h"
#include "UObject/ConstructorHelpers.h"
#include "UnrealClient.h"
#include "Misc/Paths.h"
#if WITH_EDITOR && PLATFORM_MAC
#include "Components/SkyLightComponent.h"
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#include "StaticMeshCompiler.h"
#include "TextureCompiler.h"
#endif

using namespace JinCi;

namespace Court
{
const FVector Wind(-3210,-910,150), South(300,-3500,900), North(300,3500,900);
const FVector ReturnEye(40,3160,900),ReturnFoot(0,1370,0);
const FVector Vent(0,Linglan::VentY,0), Pillar(3510,2330,1400), Wedge(0,-4970,-700), Altar(4750,0,230);
constexpr float Duration = 3.5f;
const FVector Guardian[2]={{90,3400,900},{510,3400,900}};
const FVector Columns[4]={{-500,-5030,-700},{0,-5530,-700},{500,-5030,-700},{0,-4530,-700}};
const TCHAR* const Side[4]={TEXT("东"),TEXT("南"),TEXT("西"),TEXT("北")};
const TCHAR* const Facing[4]={TEXT("北"),TEXT("东"),TEXT("南"),TEXT("西")};
const TCHAR* const Clue[4]={TEXT("东首望北钟"),TEXT("南首与东首相背"),TEXT("西首随南首，右转一刻"),TEXT("北首向东镜")};
}

AJinCiMode::AJinCiMode()
{
    DefaultPawnClass = ACourtRunner::StaticClass();
    HUDClass = ACourtHUD::StaticClass();
}

ACourtRunner::ACourtRunner()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(35,90);
    bUseControllerRotationYaw = false;
    UCharacterMovementComponent* Move = GetCharacterMovement();
    Move->bOrientRotationToMovement = true;
    Move->RotationRate = FRotator(0,640,0);
    Move->MaxWalkSpeed = 600;
    Move->AirControl = .35f;
    Move->JumpZVelocity = 500;
    Move->MaxStepHeight = 45;
    Move->SetWalkableFloorAngle(44.76f);
    auto* Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
    Boom->SetupAttachment(RootComponent);
    Boom->TargetArmLength = 400;
    Boom->TargetOffset = FVector(0,0,102);
    Boom->SocketOffset = FVector(0,84,0);
    Boom->bUsePawnControlRotation = true;
    Boom->bDoCollisionTest = true;
    auto* Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
    Eye->SetupAttachment(Boom, USpringArmComponent::SocketName);
    Eye->FieldOfView = 90;
    Eye->AspectRatio = 1.7f;

    if (!IsRunningCommandlet() || !FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim")))
        for (auto Key:{TEXT("Chime"),TEXT("Splash"),TEXT("Surge"),TEXT("Wheel"),TEXT("Clear")})
        {
            ConstructorHelpers::FObjectFinder<USoundWave> Clip(*(FString(TEXT("/Game/PalaceAudio/S_"))+Key));
            Audio.Add(Clip.Object);
        }
    Visual.Create(this);
    RitualPieces();
}

void ACourtRunner::CalcCamera(float DeltaTime,FMinimalViewInfo& OutResult)
{
    Super::CalcCamera(DeltaTime,OutResult);
    if (!Measuring && !WalkIn && !Hall && !Gallery && !ContinueMenu && !Pad.UsingPad &&
        JinCiGarden::Variant().Rangzhu)
    {
        const FVector Here=GetActorLocation();
        // A shortened boom keeps its full vertical pivot. When a south
        // post stops the camera at arm's length, keep the runner in frame.
        // Only adjust the rendered pitch, preserving the sweep and input.
        if (JinCiGarden::Variant().Shigu && Here.Y> -3940. && Here.Y< -3060. &&
            Here.X> -3400. && Here.X<3250. && Here.Z>200. && Here.Z<340. && !InGust)
        {
            const auto Pivot=Here+FVector(0.,0.,102.);
            const double Length=(OutResult.Location-Pivot).Size();
            const double Pitch=OutResult.Rotation.Pitch;
            double Correction=0.;
            if (Length<245. && Pitch> -55. && Pitch<6.)
            {
                const double Blend=JinCi::Rangzhu::Ease(Length,245.,110.)*
                    JinCi::Rangzhu::Ease(Pitch,-55.,-33.)*JinCi::Rangzhu::Ease(Pitch,6.,-9.);
                const double Aim=(Here+FVector(0.,0.,26.)-OutResult.Location).Rotation().Pitch;
                Correction=Blend*FMath::Clamp(Pitch-Aim-5.,0.,25.);
            }
            // Only ease the release. A lateral step can clear a post in one
            // frame. Stay on the current swept segment and never defer a hit.
            if (JinCiGarden::Variant().Bailuo && Pitch> -55. && Pitch<6.)
            {
                if (SouthLookFrame+1==GFrameCounter)
                {
                    const double Dt=FMath::Clamp(DeltaTime,0.f,.05f);
                    // On re-entry the arm still contracts immediately. Spread
                    // the automatic pitch change over the next few frames.
                    if (JinCiGarden::Variant().Qinggen && Length>=85. && Length<245.)
                        Correction=FMath::Clamp(SouthLookDown+270.*Dt,FMath::Max(0.,Correction-9.),Correction);
                    SouthLookDown=FMath::Max(Correction,SouthLookDown-165.*Dt);
                    SouthReach=FMath::Min(Length,SouthReach+1440.*Dt);
                }
                else if (SouthLookFrame!=GFrameCounter)
                {
                    SouthLookDown=Correction;
                    SouthReach=Length;
                }
                SouthLookFrame=GFrameCounter;
                if (SouthReach<Length)
                    OutResult.Location=Pivot+(OutResult.Location-Pivot)*(SouthReach/Length);
                Correction=FMath::Min(SouthLookDown,55.+Pitch);
            }
            else SouthLookFrame=0;
            OutResult.Rotation.Pitch-=Correction;
        }
        const FRotator Heading(0.,OutResult.Rotation.Yaw,0.);
        const FVector Forward=Heading.Vector();
        if (JinCiGarden::Variant().Bizhu && Here.X< -3370. && !InGust)
        {
            const FVector Pivot=Here+FVector(0.,0.,102.);
            const FVector Ray=OutResult.Location-Pivot;
            const double Length=Ray.Size();
            const double Reach=JinCi::Rangzhu::OfferingReach(Here.X,Here.Y,Here.Z,Forward.X,
                OutResult.Rotation.Pitch,OutResult.Location.X,OutResult.Location.Y,Length);
            if (Reach<Length) OutResult.Location=Pivot+Ray*(Reach/Length);
        }
        const double Blend=JinCi::Rangzhu::Weight(Here.X,Here.Y,Here.Z,Forward.Y,OutResult.Rotation.Pitch);
        if (Blend>0.)
        {
            // Keep the yaw and the control rotation. Sweep the new sightline
            // from shoulder height so a door or a shaft still stops the camera.
            const FVector Side(-Forward.Y,Forward.X,0.);
            const FVector Anchor=Here+FVector(0.,0.,FMath::Lerp(102.,58.,Blend));
            const double Shift=JinCi::Rangzhu::Offset(Here.X)*(Forward.Y>0. ? 1. : -1.);
            const FRotator Tilt(OutResult.Rotation.Pitch-21.,Heading.Yaw,0.);
            const FVector Near=Anchor-Tilt.Vector()*257.+Side*Shift;
            const FVector End=FMath::Lerp(OutResult.Location,Near,Blend);
            FHitResult Contact;
            const bool Blocked=GetWorld()->SweepSingleByChannel(Contact,Anchor,End,FQuat::Identity,ECC_Camera,
                FCollisionShape::MakeSphere(12.f),FCollisionQueryParams(NAME_None,false,this));
            if (!Contact.bStartPenetrating)
            {
                OutResult.Location=Blocked ? Contact.Location : End;
                OutResult.Rotation.Pitch=FMath::Lerp(OutResult.Rotation.Pitch,Tilt.Pitch,Blend);
            }
        }
    }
#if !UE_BUILD_SHIPPING
    static const bool Probe=FParse::Param(FCommandLine::Get(),TEXT("JinCiRangzhuProbe"));
    if (Probe && TestInput>0)
    {
        const auto Arm=FindComponentByClass<USpringArmComponent>();
        const FVector Pivot=GetActorLocation()+Arm->TargetOffset;
        const FVector Ideal=Arm->GetUnfixedCameraPosition();
        FHitResult Hit;
        const bool Blocked=GetWorld()->SweepSingleByChannel(Hit,Pivot,Ideal,FQuat::Identity,ECC_Camera,
            FCollisionShape::MakeSphere(Arm->ProbeSize),FCollisionQueryParams(NAME_None,false,this));
        const auto* Mesh=Cast<UStaticMeshComponent>(Hit.GetComponent());
        const auto& Guard=Watch.Foes[2];
        UE_LOG(LogTemp,Display,TEXT("JC_RANGZHU_PROBE f=%d x=%.2f y=%.2f len=%.2f hit=%s mesh=%s start=%d guard=%.1f,%.1f,%.1f"),
            TestInput,Pivot.X,Pivot.Y,(OutResult.Location-Pivot).Size(),Blocked ? *GetNameSafe(Hit.GetActor()) : TEXT("-"),
            Mesh ? *GetNameSafe(Mesh->GetStaticMesh()) : TEXT("-"),int(Hit.bStartPenetrating),Guard.X,Guard.Y,Guard.Z);
    }
#endif
    if (Measuring)
    {
        // Keep both physical cups beside the gauges. Leave the player's boom
        // and control rotation intact when the puzzle closes.
        OutResult.Location=Palace::Second+FVector(0,-970,359);
        OutResult.Rotation=(Palace::Second+FVector(0,-1238,84)-OutResult.Location).Rotation();
        OutResult.FOV=65.f;
        return;
    }
    if (WalkIn && WalkIn->Ruler.Lens.Blend>0. && !ContinueMenu)
    {
        const double T=WalkIn->Ruler.Lens.Amount();
        OutResult.Location=FMath::Lerp(OutResult.Location,WalkIn->RulerEye(),T)+FVector(0,0,405.*T*(1.-T));
        const auto Aim=(FVector(-28095,-576,3693)-OutResult.Location).Rotation();
        OutResult.Rotation=FQuat::Slerp(OutResult.Rotation.Quaternion(),Aim.Quaternion(),T).Rotator();
        OutResult.FOV=FMath::Lerp(OutResult.FOV,50.f,float(T));
        return;
    }
    if (WalkIn && WalkIn->Watch.Blend>0. && !ContinueMenu)
    {
        // Keep the live third-person view as the return point. An elevated
        // arc clears the player's head when activating from beside the table.
        const double T=WalkIn->Watch.Amount();
        const FVector Table=WalkIn->MeasureOrigin();
        const FVector Eye=Table+FVector(-15,237,426);
        const FRotator Aim=(Table+FVector(0,0,88)-Eye).Rotation();
        OutResult.Location=FMath::Lerp(OutResult.Location,Eye,T)+FVector(0,0,380.*T*(1.-T));
        OutResult.Rotation=FQuat::Slerp(OutResult.Rotation.Quaternion(),Aim.Quaternion(),T).Rotator();
        OutResult.FOV=FMath::Lerp(OutResult.FOV,67.f,float(T));
        return;
    }
    // Frame the entrance beside the journey cards. Never move the gameplay
    // spring arm or change where a returning player is looking.
    if (!ContinueMenu || FromPlay || !WalkIn || FVector::DistSquared2D(GetActorLocation(),River::Gate)>40000.) return;
    OutResult.Location=River::Gate+FVector(-220.,220.,290.);
    OutResult.Rotation=FRotator(7.,-35.,0.);
    OutResult.FOV=82.f;
}

// Add display meshes to the existing detail-map actors. Keep their cooked
// collision, movement tags and original mesh assignments intact.
static UStaticMeshComponent* PondDisplay(UStaticMeshComponent* Base,UStaticMesh* Mesh,bool Floating=false,
    const FTransform& Offset=FTransform::Identity)
{
    auto* View=NewObject<UStaticMeshComponent>(Base->GetOwner());
    View->SetupAttachment(Base);
    View->SetRelativeTransform(Offset);
    View->SetMobility(Base->Mobility);
    View->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    View->SetCanEverAffectNavigation(false);
    View->SetGenerateOverlapEvents(false);
    if (Floating)
    {
        // Water is a 100 cm cube scaled to 60 x 60 x .24. Follow its top face
        // without scaling the leaves or changing the existing drain curve.
        View->SetAbsolute(false,false,true);
        View->SetRelativeLocation(FVector(0,0,50));
    }
    View->SetStaticMesh(Mesh);
    View->RegisterComponent();
    return View;
}

// Keep the authored render mesh and collision in place. The two roofs
// already used on the approach share the exact pivots of their originals.
static UStaticMesh* CourtCaster(const FString& Name)
{
    const TCHAR* Path=nullptr;
    if (Name==TEXT("SM_XianDian_Roof")) Path=TEXT("/Game/Yanying/SM_YanyingRoof.SM_YanyingRoof");
    else if (Name==TEXT("SM_ShengMu_Eaves")) Path=TEXT("/Game/Yanying/SM_YanyingSkirt.SM_YanyingSkirt");
    else if (Name==TEXT("SM_ShengMu_Roof")) Path=TEXT("/Game/Xianjing/SM_XianjingHall.SM_XianjingHall");
    else if (Name==TEXT("SM_North_Pavilion")) Path=TEXT("/Game/Xianjing/SM_XianjingNorth.SM_XianjingNorth");
    else if (Name==TEXT("SM_South_Pavilion")) Path=TEXT("/Game/Xianjing/SM_XianjingSouth.SM_XianjingSouth");
    return Path ? LoadObject<UStaticMesh>(nullptr,Path) : nullptr;
}

void ACourtRunner::BeginPlay()
{
    Super::BeginPlay();
    AActor* Hills=nullptr;
    UStaticMeshComponent *Frame=nullptr,*Doors=nullptr,*Orb=nullptr,*Columns=nullptr;
    UStaticMeshComponent *Beds=nullptr,*GroundCover=nullptr;
    // Keep the two original shadow proxies and the authored tree positions.
    // Missing or incompatible assets leave both original crowns in place.
    UStaticMesh* SouthGrove[2]={};
    if (JinCiGarden::Variant().LangbaiTrees)
    {
        for (int I=0;I<2;++I)
        {
            auto* Piece=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Langbai/SM_Langbai_%d_0"),I));
            if (!Piece || Piece->GetMaterialIndex(TEXT("Bark"))!=0 || Piece->GetMaterialIndex(TEXT("Spray"))!=1 ||
                GetNameSafe(Piece->GetMaterial(0))!=TEXT("M_Bark") || GetNameSafe(Piece->GetMaterial(1))!=TEXT("M_BaixiTips"))
            {
                SouthGrove[0]=SouthGrove[1]=nullptr;
                break;
            }
            if (!I && JinCiGarden::Variant().Xizhen)
            {
                auto* Near=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Xizhen/SM_Xizhen_0_0"),nullptr,LOAD_NoWarn);
                if (Near && Near->GetMaterialIndex(TEXT("Bark"))==0 && Near->GetMaterialIndex(TEXT("Spray"))==1 &&
                    Near->GetMaterial(0)==Piece->GetMaterial(0) && Near->GetMaterial(1)==Piece->GetMaterial(1))
                    Piece=Near;
            }
            SouthGrove[I]=Piece;
        }
    }
    TMap<int32,UStaticMeshComponent*> ReturnSteps;
    UStaticMeshComponent *Walkways=nullptr,*PondFloor=nullptr,*TerraceStone=nullptr;
    bool HasBedContact=false, HasArchContact=false;
    UStaticMeshComponent *Piers=nullptr,*Rails=nullptr,*Deck=nullptr,*Water=nullptr,*Zhou=nullptr;
    for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag("Water") || It->ActorHasTag("Door") || It->ActorHasTag("Crosswalk") || It->ActorHasTag("Vent"))
            Linked.Add(*It);
        // Replace only the six sets of floating debug cubes. Preserve the ground
        // discs and the original map, including all of the vent's progress tags.
        auto* Part=It->GetStaticMeshComponent();
        if (It->ActorHasTag("Water")) Water=Part;
        if (It->GetActorLocation().Equals(FVector(4750,0,400),.1) && Part->GetStaticMesh() &&
            Part->GetStaticMesh()->GetPathName()==TEXT("/Engine/BasicShapes/Sphere.Sphere")) Orb=Part;
        if (Part->GetStaticMesh() && Part->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Game/Detail/Geometry/")))
        {
            const FString MeshName=Part->GetStaticMesh()->GetName();
            if (JinCiGarden::Variant().Liangcai && Part->IsVisible())
            {
                if (MeshName==TEXT("SM_North_Pavilion")) InstallLiangcai(Part,1);
                if (MeshName==TEXT("SM_South_Pavilion")) InstallLiangcai(Part,-1);
            }
            if (JinCiGarden::Variant().Xiuzhi && Part->IsVisible() &&
                MeshName.StartsWith(TEXT("SM_Grove_")) && !MeshName.StartsWith(TEXT("SM_Grove_Court_")))
            {
                const FString Key=MeshName.RightChop(9);
                UStaticMesh* OuterCrown=nullptr;
                const bool East=JinCiGarden::Variant().Dongbai && Key.StartsWith(TEXT("Ridge_E"));
                if (East || (JinCiGarden::Variant().Yunbai && Key.StartsWith(TEXT("West_"))))
                {
                    auto LoadCrown=[](const FString& Path)->UStaticMesh*
                    {
                        auto* Mesh=LoadObject<UStaticMesh>(nullptr,*Path);
                        if (!Mesh || Mesh->GetMaterialIndex(TEXT("Bark"))!=0 || !Mesh->GetMaterial(0) ||
                            Mesh->GetMaterialIndex(TEXT("Spray"))!=1 || !Mesh->GetMaterial(1) ||
                            Mesh->GetMaterial(1)->GetPathName()!=TEXT("/Game/Baixi/M_BaixiTips.M_BaixiTips"))
                            return nullptr;
                        return Mesh;
                    };
                    if (East && JinCiGarden::Variant().Yinlin && !Part->CastShadow)
                    {
                        const FString Root=TEXT("/Game/Yinlin/SM_Yinlin_")+Key;
                        auto* Top=LoadCrown(Root);
                        auto* Bottom=LoadCrown(Root+TEXT("_Low"));
                        if (Top && Bottom)
                        {
                            OuterCrown=Top;
                            auto* Low=PondDisplay(Part,Bottom);
                            Low->SetCastShadow(false);
                            Low->SetBoundsScale(1.02f);
                            EastLow.Add(Low);
                            UE_LOG(LogTemp,Display,TEXT("JC_YINLIN low=%s shadow=%d collision=%d"),
                                *Bottom->GetName(),int(Low->CastShadow),int(Low->GetCollisionEnabled()));
                        }
                    }
                    if (!OuterCrown && JinCiGarden::Variant().Lingcui && Key==TEXT("Ridge_E1"))
                        OuterCrown=LoadCrown(TEXT("/Game/Lingcui/SM_Lingcui_Ridge_E1"));
                    if (!OuterCrown && East && JinCiGarden::Variant().Cengbai)
                        OuterCrown=LoadCrown(TEXT("/Game/Cengbai/SM_Cengbai_")+Key);
                    if (!OuterCrown)
                        OuterCrown=LoadCrown((East ? TEXT("/Game/Dongbai/SM_Dongbai_") : TEXT("/Game/Yunbai/SM_Yunbai_"))+Key);
                }
                auto LoadTrimmed=[&]() { return LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/Xiuzhi/SM_Xiuzhi_")+Key)); };
                if (auto* TrimmedGrove=OuterCrown ? OuterCrown : LoadTrimmed())
                {
                    auto* View=PondDisplay(Part,TrimmedGrove);
                    View->SetCastShadow(Part->CastShadow);
                    if (OuterCrown)
                    {
                        View->SetBoundsScale(1.006f);
#if !UE_BUILD_SHIPPING
                        UE_LOG(LogTemp,Display,TEXT("%s mesh=%s tips=%s shadow=%d collision=%d"),
                            East ? TEXT("JC_DONGBAI") : TEXT("JC_YUNBAI"),
                            *OuterCrown->GetName(),*OuterCrown->GetMaterial(1)->GetName(),int(View->CastShadow),int(View->GetCollisionEnabled()));
                        const bool Pair=East && FParse::Param(FCommandLine::Get(),TEXT("JinCiYinlinPair"));
                        if ((Pair || FParse::Param(FCommandLine::Get(),East ? TEXT("JinCiDongbaiPair") : TEXT("JinCiYunbaiPair"))) &&
                            FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")))
                        {
                            if (auto* Previous=Pair ? LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/Dongbai/SM_Dongbai_")+Key)) : LoadTrimmed())
                            {
                                auto* Control=PondDisplay(Part,Previous);
                                Control->SetCastShadow(Part->CastShadow);
                                Control->SetVisibility(false);
                                WestControl.Add(Control);
                                WestSectors.Add(View);
                            }
                        }
#endif
                    }
                    Part->SetCastShadow(false);
                    Part->SetVisibility(false);
                    CourtDecor.Add(View);
                    UE_LOG(LogTemp,Display,TEXT("JC_XIUZHI tile=%s collision=%d shadow=%d old=%d"),
                        *Key,int(View->GetCollisionEnabled()),int(View->CastShadow),int(Part->IsVisible()));
                    continue;
                }
            }
            // Only the six interior tiles share this topology. Preserve the
            // map owner, UVs, transforms and all original collision settings.
            if (JinCiGarden::Variant().Baixi && Part->IsVisible() && Part->CastShadow &&
                MeshName.StartsWith(TEXT("SM_Grove_Court_")))
            {
                const FString Key=MeshName.Right(3);
                // Keep each tree whole, including the moving tips. The two
                // western tiles retain their original, independent shadow meshes.
                const FString OriginalPath=TEXT("/Game/Baixi/SM_Baixi_")+Key;
                TArray<UStaticMesh*,TInlineAllocator<3>> Tiles;
                if (JinCiGarden::Variant().Xibai && Key.StartsWith(TEXT("0_")))
                {
                    for (int32 I=0;I<3;++I)
                    {
                        // Only the eight trees nearest the passage have folded lateral sprays.
                        UStaticMesh* Piece=nullptr;
                        if (I==0 && JinCiGarden::Variant().Cezhi)
                            Piece=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Cezhi/SM_Cezhi_%s"),*Key));
                        if (!Piece)
                            Piece=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Xibai/SM_Xibai_%s_%d"),*Key,I));
                        if (!Piece || Piece->GetMaterialIndex(TEXT("Bark"))!=0 ||
                            Piece->GetMaterialIndex(TEXT("Spray"))!=1 || !Piece->GetMaterial(0) || !Piece->GetMaterial(1)) break;
                        if (I && (Piece->GetMaterial(0)!=Tiles[0]->GetMaterial(0) ||
                                  Piece->GetMaterial(1)!=Tiles[0]->GetMaterial(1))) break;
                        Tiles.Add(Piece);
                    }
                    if (Tiles.Num()!=3) Tiles.Reset();
                }
                if (Tiles.IsEmpty()) Tiles.Add(LoadObject<UStaticMesh>(nullptr,*OriginalPath));
                auto* GroveMesh=Tiles[0];
                auto* Silhouette=LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/Baixi/SM_BaixiShade_")+Key));
                if (JinCiGarden::Variant().Linglan && Key==TEXT("2_1") && Tiles.Num()==1 && GroveMesh && Silhouette)
                {
                    auto* Bough=JinCiGarden::Variant().Taibai ?
                        LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Taibai/SM_Taibai.SM_Taibai")) : nullptr;
                    if (!Bough || Bough->GetMaterialIndex(TEXT("Bark"))!=0 || Bough->GetMaterialIndex(TEXT("Spray"))!=1 ||
                        Bough->GetMaterial(0)!=GroveMesh->GetMaterial(0) || Bough->GetMaterial(1)!=GroveMesh->GetMaterial(1))
                        Bough=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Linglan/SM_Linglan.SM_Linglan"));
                    auto* Proxy=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Linglan/SM_LinglanShade.SM_LinglanShade"));
                    if (Bough && Proxy && Bough->GetMaterialIndex(TEXT("Bark"))==0 &&
                        Bough->GetMaterialIndex(TEXT("Spray"))==1 && Bough->GetMaterial(0)==GroveMesh->GetMaterial(0) &&
                        Bough->GetMaterial(1)==GroveMesh->GetMaterial(1) && Proxy->GetMaterial(0)==Silhouette->GetMaterial(0))
                    {
                        GroveMesh=Tiles[0]=Bough;
                        Silhouette=Proxy;
                        UE_LOG(LogTemp,Display,TEXT("JC_LINGLAN_GROVE visible=%s shade=%s"),*Bough->GetName(),*Proxy->GetName());
                    }
                }
                const int32 SpraySlot=GroveMesh ? GroveMesh->GetMaterialIndex(TEXT("Spray")) : INDEX_NONE;
                auto* LeafMaterial=SpraySlot!=INDEX_NONE ? GroveMesh->GetMaterial(SpraySlot) : nullptr;
                if (LeafMaterial && Silhouette)
                {
                    auto AddTree=[&](UStaticMesh* Mesh)
                    {
                        auto* Tree=PondDisplay(Part,Mesh);
                        Tree->SetCastShadow(false);
                        Tree->SetBoundsScale(1.004f);
                        return Tree;
                    };
                    int32 Solid=0;
                    for (auto* Mesh:Tiles)
                    {
                        if (SouthGrove[0])
                        {
                            if (Key==TEXT("0_0") && Tiles.Num()==3 && Mesh==Tiles[2]) Mesh=SouthGrove[0];
                            if (Key==TEXT("1_0") && Tiles.Num()==1) Mesh=SouthGrove[1];
                        }
                        bool North=false;
                        if (JinCiGarden::Variant().Zhongbai && Key==TEXT("1_1") && Tiles.Num()==1 && Mesh)
                        {
                            auto* Piece=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Zhongbai/SM_Zhongbai_1_1.SM_Zhongbai_1_1"));
                            if (Piece && Piece->GetMaterialIndex(TEXT("Bark"))==0 && Piece->GetMaterialIndex(TEXT("Spray"))==1 &&
                                Piece->GetMaterial(0)==Mesh->GetMaterial(0) && Piece->GetMaterial(1)==Mesh->GetMaterial(1))
                            {
                                North=true;
                                Mesh=Piece;
                                if (JinCiGarden::Variant().Shushao)
                                {
                                    auto* Tips=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Shushao/SM_Shushao_1_1.SM_Shushao_1_1"));
                                    if (Tips && Tips->GetMaterialIndex(TEXT("Bark"))==0 && Tips->GetMaterialIndex(TEXT("Spray"))==1 &&
                                        Tips->GetMaterial(0)==Piece->GetMaterial(0) && Tips->GetMaterial(1)==Piece->GetMaterial(1))
                                        Mesh=Tips;
                                }
                            }
                        }
                        auto* Tree=AddTree(Mesh);
                        if (Mesh==SouthGrove[0] && JinCiGarden::Variant().Zhenye &&
                            Mesh->GetName()==TEXT("SM_Xizhen_0_0"))
                        {
                            auto* Tips=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Zhenye/M_Zhenye"),nullptr,LOAD_NoWarn);
                            if (Tips && Tips->GetBlendMode()==BLEND_Masked && Tips->IsTwoSided())
                                Tree->SetMaterial(1,Tips);
                        }
                        if (North)
                            UE_LOG(LogTemp,Display,TEXT("JC_ZHONGBAI mesh=%s tips=%s cast=%d collision=%d"),
                                *Mesh->GetName(),*GetNameSafe(Tree->GetMaterial(1)),int(Tree->CastShadow),int(Tree->GetCollisionEnabled()));
                        if (Mesh==SouthGrove[0] || Mesh==SouthGrove[1])
                            UE_LOG(LogTemp,Display,TEXT("JC_LANGBAI mesh=%s tips=%s cast=%d collision=%d"),
                                *Mesh->GetName(),*GetNameSafe(Tree->GetMaterial(1)),int(Tree->CastShadow),int(Tree->GetCollisionEnabled()));
                        CourtDecor.Add(Tree);
                        Solid+=int(Tree->GetCollisionEnabled());
#if !UE_BUILD_SHIPPING
                        if (Tiles.Num()==3)
                        {
                            UE_LOG(LogTemp,Display,TEXT("JC_XIBAI mesh=%s cast=%d collision=%d"),
                                *Mesh->GetName(),int(Tree->CastShadow),int(Tree->GetCollisionEnabled()));
                            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiWestPair")) &&
                                (!FParse::Param(FCommandLine::Get(),TEXT("JinCiCezhiPair")) || Mesh==Tiles[0]))
                                WestSectors.Add(Tree);
                        }
#endif
                    }
#if !UE_BUILD_SHIPPING
                    if (Tiles.Num()==3 && FParse::Param(FCommandLine::Get(),TEXT("JinCiWestPair")) &&
                        FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")))
                    {
                        const FString ControlPath=FParse::Param(FCommandLine::Get(),TEXT("JinCiCezhiPair"))
                            ? FString::Printf(TEXT("/Game/Xibai/SM_Xibai_%s_0"),*Key) : OriginalPath;
                        if (auto* Source=LoadObject<UStaticMesh>(nullptr,*ControlPath))
                        {
                            auto* Whole=AddTree(Source);
                            Whole->SetVisibility(false);
                            WestControl.Add(Whole);
                        }
                    }
#endif
                    auto* Shade=PondDisplay(Part,Silhouette);
                    Shade->SetAffectDistanceFieldLighting(false);
                    Shade->SetHiddenInGame(true);
                    Shade->SetCastHiddenShadow(true);
                    Shade->SetCastShadow(true);
                    GroveShadows.Add(Shade);
                    Part->SetCastShadow(false);
                    Part->SetVisibility(false);
                    UE_LOG(LogTemp,Display,TEXT("JC_BAIXI tile=%s tips=%s shade=%s collision=%d old=%d"),
                        *Key,*LeafMaterial->GetName(),*Silhouette->GetName(),
                        Solid+int(Shade->GetCollisionEnabled()),int(Part->IsVisible()));
                    continue;
                }
            }
            if (JinCiGarden::Variant().Xianjing && Part->IsVisible() && Part->CastShadow)
            {
                if (auto* Shape=CourtCaster(MeshName))
                {
                    auto* Shade=PondDisplay(Part,Shape);
                    Shade->SetAffectDistanceFieldLighting(false);
                    Shade->SetHiddenInGame(true);
                    Shade->SetCastHiddenShadow(true);
                    Shade->SetCastShadow(true);
                    Part->SetCastShadow(false);
                    CourtShadows.Add(Shade);
                    UE_LOG(LogTemp,Display,TEXT("JC_XIANJING body=%s caster=%s collision=%d hidden=%d original=%d"),
                        *MeshName,*Shape->GetName(),int(Shade->GetCollisionEnabled()),int(Shade->bHiddenInGame),int(Part->CastShadow));
                }
            }
            if (MeshName==TEXT("SM_Court_Walkways") && Part->IsVisible()) Walkways=Part;
            if (MeshName==TEXT("SM_Court_Terraces") && Part->IsVisible()) TerraceStone=Part;
            if (MeshName==TEXT("SM_Garden_Layers") && Part->IsVisible()) Beds=Part;
            if (MeshName==TEXT("SM_Undergrowth") && Part->IsVisible()) GroundCover=Part;
            if (MeshName==TEXT("SM_ShengMu_Frame")) Frame=Part;
            if (MeshName==TEXT("SM_Wood_Dragons") && Part->IsVisible()) Columns=Part;
            if (MeshName==TEXT("SM_Garden_Zhou") && Part->IsVisible()) Zhou=Part;
            if (MeshName==TEXT("SM_ShengMu_Doors") && It->ActorHasTag("Door")) Doors=Part;
            if (MeshName==TEXT("SM_YuZhao_StonePiers")) Piers=Part;
            if (MeshName==TEXT("SM_YuZhao_Parapets")) Rails=Part;
            if (MeshName==TEXT("SM_YuZhao_Paving")) Deck=Part;
            if (MeshName==TEXT("SM_Hills"))
            {
                Hills=*It;
                if (Part->IsVisible() && JinCiGarden::Variant().Cenglu)
                {
                    auto* RangeMesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Cenglu/SM_Cenglu.SM_Cenglu"));
                    if (RangeMesh && RangeMesh->GetMaterial(0)==Part->GetMaterial(0) &&
                        GetNameSafe(RangeMesh->GetMaterial(1))==TEXT("M_LanxiuHills"))
                    {
                        auto* Slopes=PondDisplay(Part,RangeMesh);
                        Slopes->SetCastShadow(Part->CastShadow);
                        Part->SetVisibility(false);
                        UE_LOG(LogTemp,Display,TEXT("JC_CENGLU mesh=%s slopes=%s collision=%d original=%d"),
                            *RangeMesh->GetName(),*RangeMesh->GetMaterial(1)->GetName(),
                            int(Slopes->GetCollisionEnabled()),int(Part->IsVisible()));
                    }
                }
            }
            else if (Part->IsVisible()) CourtDecor.Add(Part);
            if (MeshName==TEXT("SM_Garden_Layers") || MeshName==TEXT("SM_Undergrowth") ||
                MeshName==TEXT("SM_Shades") || MeshName==TEXT("SM_Architrave"))
                Part->SetCastShadow(false);
        }
        if (!Part->GetStaticMesh() || Part->GetStaticMesh()->GetPathName()!=TEXT("/Engine/BasicShapes/Cube.Cube")) continue;
        const auto At=It->GetActorLocation();
        // Match all four flights by physical dimensions, not editor-only actor labels.
        if (JinCiGarden::Variant().Baijie && FMath::IsNearlyEqual(FMath::Abs(At.X),1450.,.1) &&
            It->GetActorScale3D().Equals(FVector(4.7,.6,.7),.001) && Part->IsQueryCollisionEnabled() &&
            Part->GetMaterial(0) && Part->GetMaterial(0)->GetPathName()==TEXT("/Game/Detail/Materials/M_Bank.M_Bank"))
        {
            const int32 I=FMath::RoundToInt((At.Z+707.)/28.);
            if (I>=0 && I<25 && FMath::IsNearlyEqual(FMath::Abs(At.Y),1780.-60.*I,.1))
                ReturnSteps.Add((At.X>0 ? 50 : 0)+(At.Y>0 ? 25 : 0)+I,Part);
        }
        // The pond floor is a single 60 m map cube. Keep its gameplay surface
        // and collision intact. Ignore the original whitebox and surface maps.
        if (JinCiGarden::Variant().Zemai && At.Equals(FVector(0,0,-740),.1) &&
            It->GetActorScale3D().Equals(FVector(60,60,.8),.001) && Part->GetMaterial(0) &&
            Part->GetMaterial(0)->GetPathName()==TEXT("/Game/Detail/Materials/M_Silt.M_Silt"))
            PondFloor=Part;
        for (const auto& Center : {Court::Wind,Court::South,Court::North,Court::Vent,Court::Wedge,Court::Pillar})
            if (FVector::Dist2D(At,Center)<1 && At.Z-Center.Z>=79 && At.Z-Center.Z<=209
                && It->GetActorScale3D().Equals(FVector(.38),.001))
                Part->SetVisibility(false);
        // Last whitebox arch was in the middle of the new 16 m shrine.
        if (FMath::Abs(At.Y+5100)<1 && ((FMath::Abs(At.Z+400)<1 &&
            (FMath::Abs(FMath::Abs(At.X)-285)<1 || FMath::Abs(FMath::Abs(At.X)-260)<1))
            || (FMath::Abs(At.Z+105)<1 && FMath::Abs(At.X)<1)))
        {
            It->SetActorHiddenInGame(true);
            It->SetActorEnableCollision(false);
        }
    }
    // These two meshes share the courtyard pivot. The centre of the grid
    // contains only water. Keep the originals if any outer tile is missing.
    if (JinCiGarden::Variant().Fenting && Beds && GroundCover &&
        Beds->GetComponentTransform().Equals(GroundCover->GetComponentTransform()))
    {
        TArray<UStaticMesh*,TInlineAllocator<8>> Tiles;
        // Replace the three western floor tiles together, since some old
        // rings cross tile boundaries. Never leave half a ring behind.
        auto WestBeds=[&](const TCHAR* Set,UMaterialInterface* ExpectedLeaf)
        {
            for (int32 I=0;I<3;++I)
            {
                auto* Tile=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/%s/SM_%s_%d"),Set,Set,I));
                if (!Tile || Tile->GetStaticMaterials().Num()!=5 ||
                    Tile->GetMaterialIndex(TEXT("Bark"))==INDEX_NONE) break;
                const int32 Slot=Tile->GetMaterialIndex(TEXT("Leaf"));
                if (Slot==INDEX_NONE || !Tile->GetMaterial(Slot) ||
                    (ExpectedLeaf && Tile->GetMaterial(Slot)!=ExpectedLeaf)) break;
                Tiles.Add(Tile);
            }
            if (Tiles.Num()!=3) Tiles.Reset();
        };
        if (JinCiGarden::Variant().Zhiya)
            if (auto* Leaf=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Zhiya/M_ZhiyaLeaf")))
                WestBeds(TEXT("Zhiya"),Leaf);
        if (Tiles.IsEmpty() && JinCiGarden::Variant().Xiye)
            if (auto* Leaf=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xiye/M_XiyeLeaf")))
                WestBeds(TEXT("Xiye"),Leaf);
        if (Tiles.IsEmpty() && JinCiGarden::Variant().Genpan) WestBeds(TEXT("Genpan"),nullptr);
        const bool Roots=Tiles.Num()==3;
        for (int32 Index : {0,1,2,3,5,6,7,8})
        {
            if (Roots && Index<3) continue;
            UStaticMesh* Tile=nullptr;
            if ((Index==5 && JinCiGarden::Variant().Bailuo) || (Index==8 && JinCiGarden::Variant().Genzuo) ||
                (Index==6 && JinCiGarden::Variant().Donggen && JinCiGarden::Variant().Taibai))
            {
                auto SouthBed=[](const TCHAR* Path) -> UStaticMesh*
                {
                    auto* South=LoadObject<UStaticMesh>(nullptr,Path,nullptr,LOAD_NoWarn);
                    if (!South || South->GetStaticMaterials().Num()!=5 ||
                        South->GetMaterialIndex(TEXT("Bark"))==INDEX_NONE) return nullptr;
                    const int32 Slot=South->GetMaterialIndex(TEXT("Leaf"));
                    if (Slot==INDEX_NONE || !South->GetMaterial(Slot) ||
                        South->GetMaterial(Slot)->GetName()!=TEXT("M_ZhiyaLeaf")) return nullptr;
                    return South;
                };
                if (Index==6) Tile=SouthBed(TEXT("/Game/Donggen/SM_Donggen_6"));
                else if (Index==8)
                {
                    if (JinCiGarden::Variant().Tairang) Tile=SouthBed(TEXT("/Game/Tairang/SM_Tairang_8"));
                    if (!Tile) Tile=SouthBed(TEXT("/Game/Genzuo/SM_Genzuo_8"));
                }
                else
                {
                    if (JinCiGarden::Variant().Qiangyin) Tile=SouthBed(TEXT("/Game/Qiangyin/SM_Qiangyin_5"));
                    if (!Tile && JinCiGarden::Variant().Qinggen) Tile=SouthBed(TEXT("/Game/Qinggen/SM_Qinggen_5"));
                    if (!Tile) Tile=SouthBed(TEXT("/Game/Bailuo/SM_Bailuo_5"));
                }
            }
            if (!Tile) Tile=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Fenting/SM_Fenting_%d"),Index));
            if (!Tile) break;
            Tiles.Add(Tile);
        }
        if (Tiles.Num()==8)
        {
            int32 Collisions=0;
            for (int32 I=0;I<Tiles.Num();++I)
            {
                auto* View=PondDisplay(Beds,Tiles[I]);
                View->SetCastShadow(false);
                View->SetBoundsScale(1.02f);
                CourtDecor.Add(View);
                if (View->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) ++Collisions;
#if !UE_BUILD_SHIPPING
                if (Tiles[I]->GetName()==TEXT("SM_Bailuo_5") || Tiles[I]->GetName()==TEXT("SM_Qinggen_5") ||
                    Tiles[I]->GetName()==TEXT("SM_Qiangyin_5"))
                    UE_LOG(LogTemp,Display,TEXT("JC_BAILUO mesh=%s slots=%d collision=%d cast=%d"),
                        *Tiles[I]->GetName(),Tiles[I]->GetStaticMaterials().Num(),int(View->GetCollisionEnabled()),int(View->CastShadow));
                if (Tiles[I]->GetName()==TEXT("SM_Donggen_6") || Tiles[I]->GetName()==TEXT("SM_Fenting_6"))
                    UE_LOG(LogTemp,Display,TEXT("JC_DONGGEN mesh=%s slots=%d collision=%d cast=%d"),
                        *Tiles[I]->GetName(),Tiles[I]->GetStaticMaterials().Num(),int(View->GetCollisionEnabled()),int(View->CastShadow));
                if (Tiles[I]->GetName()==TEXT("SM_Genzuo_8") || Tiles[I]->GetName()==TEXT("SM_Fenting_8") ||
                    Tiles[I]->GetName()==TEXT("SM_Tairang_8"))
                    UE_LOG(LogTemp,Display,TEXT("JC_GENZUO mesh=%s slots=%d collision=%d cast=%d"),
                        *Tiles[I]->GetName(),Tiles[I]->GetStaticMaterials().Num(),int(View->GetCollisionEnabled()),int(View->CastShadow));
                if (Roots && I<3)
                {
                    UE_LOG(LogTemp,Display,TEXT("JC_GENPAN mesh=%s cast=%d collision=%d"),
                        *Tiles[I]->GetName(),int(View->CastShadow),int(View->GetCollisionEnabled()));
                    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiGenpanPair")) &&
                        FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")))
                    {
                        const TCHAR* Prior=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhiyaPair")) ?
                            TEXT("Xiye") : FParse::Param(FCommandLine::Get(),TEXT("JinCiXiyePair")) ?
                            TEXT("Genpan") : TEXT("Fenting");
                        auto* Old=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/%s/SM_%s_%d"),Prior,Prior,I));
                        if (Old)
                        {
                            auto* Control=PondDisplay(Beds,Old);
                            Control->SetCastShadow(false);
                            Control->SetBoundsScale(1.02f);
                            Control->SetVisibility(false);
                            WestControl.Add(Control);
                            WestSectors.Add(View);
                        }
                    }
                }
#endif
            }
            for (auto* Original : {Beds,GroundCover})
            {
                CourtDecor.Remove(Original);
                Original->SetVisibility(false);
            }
            UE_LOG(LogTemp,Display,TEXT("JC_FENTING tiles=%d collision=%d originals=%d"),Tiles.Num(),
                Collisions,int(Beds->IsVisible())+int(GroundCover->IsVisible()));
        }
    }
    if (Frame && Deck && JinCiGarden::Variant().Fengsui) InstallWindSigns(Court::Wind,Court::Vent);
    if (WindSigns.Num()==2 && JinCiGarden::Variant().Linglan) InstallLinglan();
    if (Frame && Deck && JinCiGarden::Variant().Qingdai) InstallSilkGuide();
    if (Frame && Deck && JinCiGarden::Variant().Chengjie) InstallOfferingStair();
    if (Frame && Deck && JinCiGarden::Variant().Yinpu) InstallYinpu();
    if (Frame && Deck && JinCiGarden::Variant().Guosun) InstallJumpTrim();
    if (Frame && Deck && JinCiGarden::Variant().Zhusheng) InstallTowerBell();
    if (Frame && Deck && JinCiGarden::Variant().Guiting) InstallReturnWind(Court::ReturnEye,Court::ReturnFoot);
    if (Frame && Deck && JinCiGarden::Variant().Tingzhen) InstallTingzhen(Court::Guardian[0],Court::Guardian[1]);
    if (Frame && Deck && JinCiGarden::Variant().Mingliang) InstallCrossTimber();
    if (Frame && Deck && JinCiGarden::Variant().Luochao) InstallLuochao();
    if (Frame && Deck && JinCiGarden::Variant().Zhijin) InstallBridgeInlays();
    if (Hills && JinCiGarden::Variant().Lanxiu) InstallDistantRange(Hills);
    if (Frame && Doors && Orb) DressHall(Frame,Doors,Orb);
    // The original map owns the column collision and pivot. Swap only the
    // visible carving, keeping all eight in place if any new mesh is absent.
#if !UE_BUILD_SHIPPING
    if (Columns && FParse::Param(FCommandLine::Get(),TEXT("JinCiOldColumns")))
    {
        UE_LOG(LogTemp,Display,TEXT("JC_CHILONG baseline original=%d"),int(Columns->IsVisible()));
        Columns=nullptr;
    }
#endif
    if (Columns)
    {
        TArray<UStaticMesh*,TInlineAllocator<8>> Sections;
        for (int32 I=1;I<=8;++I)
        {
            const FString Name=FString::Printf(TEXT("SM_ChiLong%02d"),I);
            auto* Asset=LoadObject<UStaticMesh>(nullptr,*(TEXT("/Game/ChiLong/")+Name+TEXT(".")+Name));
            if (Asset) Sections.Add(Asset);
        }
        if (Sections.Num()==8)
        {
            const auto Collision=Columns->GetCollisionEnabled();
            CourtDecor.Remove(Columns);
            Columns->SetVisibility(false);
            int32 Solid=0;
            for (auto* Mesh:Sections)
            {
                auto* Part=PondDisplay(Columns,Mesh);
                Solid+=Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision;
                CourtDecor.Add(Part);
            }
            UE_LOG(LogTemp,Display,TEXT("JC_CHILONG meshes=8 collision=%d original=%d preserved=%d"),
                Solid,int(Columns->IsVisible()),int(Columns->GetCollisionEnabled()==Collision));
        }
        else UE_LOG(LogTemp,Warning,TEXT("JC_CHILONG fallback to original row"));
    }
    // Preserve the old non-blocking tree in the authored level. Replace the
    // whole pair only after all three sections have resolved.
    if (Zhou && FParse::Param(FCommandLine::Get(),TEXT("JinCiOldCypress")))
    {
        UE_LOG(LogTemp,Display,TEXT("JC_QINIAN baseline original=%d"),int(Zhou->IsVisible()));
    }
    else if (Zhou)
    {
        auto* Bole=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Qinian/SM_QinianBole.SM_QinianBole"));
        auto* CrownMesh=JinCiGarden::Variant().Lingcui ?
            LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Lingcui/SM_LingcuiSprays.SM_LingcuiSprays")) : nullptr;
        if (!CrownMesh || CrownMesh->GetMaterialIndex(TEXT("Twig"))!=0 || CrownMesh->GetMaterialIndex(TEXT("Spray"))!=1 ||
            !CrownMesh->GetMaterial(0) || !CrownMesh->GetMaterial(1))
            CrownMesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Qinian/SM_QinianSprays.SM_QinianSprays"));
        auto* Earth=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Qinian/SM_QinianEarth.SM_QinianEarth"));
        if (Bole && CrownMesh && Earth)
        {
            CourtDecor.Remove(Zhou);
            Zhou->SetVisibility(false);
            int32 Solid=0;
            for (auto* Section:{Bole,CrownMesh,Earth})
            {
                auto* Part=PondDisplay(Zhou,Section);
                Part->SetCastShadow(Section!=Earth);
                if (Section==CrownMesh)
                {
                    Part->SetBoundsScale(1.006f);
                    CypressTips=Part;
                    UE_LOG(LogTemp,Display,TEXT("JC_CYPRESS_CROWN mesh=%s twig=%s spray=%s collision=%d"),
                        *CrownMesh->GetName(),*GetNameSafe(Part->GetMaterial(0)),*GetNameSafe(Part->GetMaterial(1)),
                        int(Part->GetCollisionEnabled()));
                }
                Solid+=Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision;
                CourtDecor.Add(Part);
            }
            UE_LOG(LogTemp,Display,TEXT("JC_QINIAN ready=1 meshes=3 collision=%d original=%d"),
                Solid,int(Zhou->IsVisible()));
        }
        else UE_LOG(LogTemp,Warning,TEXT("JC_QINIAN fallback to old pair"));
    }
    if (Piers && Rails && Deck && Water)
    {
        auto* Support=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Yuzhao/SM_YuZhaoPiers.SM_YuZhaoPiers"));
        auto* Lattice=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Yuzhao/SM_YuZhaoRails.SM_YuZhaoRails"));
        auto* Paving=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Yuzhao/SM_YuZhaoDeck.SM_YuZhaoDeck"));
        UStaticMesh *Shore=nullptr, *Petals=nullptr;
        UMaterialInterface* Spring=nullptr;
        bool YihePond=false, Taiting=false;
        TArray<UStaticMesh*,TInlineAllocator<8>> Sectors;
#if !UE_BUILD_SHIPPING
        if (!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldTingying")))
#endif
        {
            const auto& Edition=JinCiGarden::Variant();
            if (Edition.Yihe)
            {
                Petals=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Yihe/SM_YiheLilies.SM_YiheLilies"));
                if (Edition.Taiting)
                {
                    if (Edition.Fenan)
                    {
                        // No partial shores. Keep the original mesh as a complete fallback.
                        auto LoadBank=[&Sectors](const TCHAR* Name,bool Rush=false)
                        {
                            auto Valid=[](UStaticMesh* Mesh)
                            {
                                return Mesh && Mesh->GetMaterialIndex(TEXT("Stone"))==0 &&
                                    Mesh->GetMaterialIndex(TEXT("Leaf"))!=INDEX_NONE &&
                                    Mesh->GetMaterialIndex(TEXT("Wood"))!=INDEX_NONE;
                            };
                            // A single fern can span both sectors. Swap them together.
                            UStaticMesh *NorthFern=nullptr, *WestFern=nullptr;
                            if (Rush && JinCiGarden::Variant().Xijue)
                            {
                                NorthFern=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chuiman/Xijue/SM_Xijue2.SM_Xijue2"),nullptr,LOAD_NoWarn);
                                WestFern=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chuiman/Xijue/SM_Xijue5.SM_Xijue5"),nullptr,LOAD_NoWarn);
                                if (!Valid(NorthFern) || !Valid(WestFern)) NorthFern=WestFern=nullptr;
                            }
                            for (int32 I=0;I<8;++I)
                            {
                                UStaticMesh* Tile=I==2 ? NorthFern : I==5 ? WestFern : nullptr;
                                if (!Tile && Rush && (I==0 || I==2) && JinCiGarden::Variant().Xidun)
                                {
                                    const auto Path=FString::Printf(TEXT("/Game/Chuiman/Xidun/SM_Xidun%d.SM_Xidun%d"),I,I);
                                    Tile=LoadObject<UStaticMesh>(nullptr,*Path,nullptr,LOAD_NoWarn);
                                    if (!Valid(Tile)) Tile=nullptr;
                                }
                                if (Rush && I==1 && JinCiGarden::Variant().Yanan)
                                {
                                    if (JinCiGarden::Variant().Jiaodun)
                                        Tile=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chuiman/Jiaodun/SM_Jiaodun1.SM_Jiaodun1"),nullptr,LOAD_NoWarn);
                                    if (!Valid(Tile))
                                        Tile=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chuiman/Yanan/SM_Yanan1.SM_Yanan1"),nullptr,LOAD_NoWarn);
                                    if (!Valid(Tile)) Tile=nullptr;
                                }
                                if (Rush && (I==3 || I==7) && JinCiGarden::Variant().Beipu)
                                {
                                    const auto Path=FString::Printf(TEXT("/Game/Chuiman/Beipu/SM_Beipu%d.SM_Beipu%d"),I,I);
                                    Tile=LoadObject<UStaticMesh>(nullptr,*Path,nullptr,LOAD_NoWarn);
                                    if (!Valid(Tile)) Tile=nullptr;
                                }
                                if (!Tile && Rush && I==3 && JinCiGarden::Variant().Beidun)
                                {
                                    Tile=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chuiman/Beidun/SM_Beidun3.SM_Beidun3"),nullptr,LOAD_NoWarn);
                                    if (!Valid(Tile)) Tile=nullptr;
                                }
                                if (Rush && I==4)
                                {
                                    Tile=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chuiman/Puxian/SM_Puxian4.SM_Puxian4"),nullptr,LOAD_NoWarn);
                                    if (!Valid(Tile)) Tile=nullptr;
                                }
                                if (!Tile) Tile=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/%s/SM_%s%d"),Name,Name,I));
                                if (!Valid(Tile)) break;
                                Sectors.Add(Tile);
                            }
                            if (Sectors.Num()!=8) Sectors.Reset();
                        };
                        if (Edition.Chuiman) LoadBank(TEXT("Chuiman"),Edition.Puxian);
                        if (Sectors.IsEmpty()) LoadBank(TEXT("Fenan"));
                    }
                    Shore=Sectors.IsEmpty() ? LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Taiting/SM_TaitingBank.SM_TaitingBank")) : Sectors[0];
                    Spring=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Taiting/M_TaitingWater.M_TaitingWater"));
                    Taiting=Shore && Spring && Shore->GetMaterialIndex(TEXT("Stone"))!=INDEX_NONE;
                }
                if (!Taiting)
                {
                    Shore=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Yihe/SM_YiheBank.SM_YiheBank"));
                    Spring=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yihe/M_YiheWater.M_YiheWater"));
                }
            }
            YihePond=Shore && Petals && Spring;
            if (!YihePond)
            {
                // The atlas, wet masonry and pad silhouettes must match as a set.
                Shore=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Tingying/SM_TingyingBank.SM_TingyingBank"));
                Petals=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Tingying/SM_TingyingLilies.SM_TingyingLilies"));
                Spring=Edition.Qingbo ? LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Qingbo/M_QingboWater.M_QingboWater")) : nullptr;
                if (!Spring)
                    Spring=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingying/M_TingyingWater.M_TingyingWater"));
            }
            if (!Shore || !Petals || !Spring) UE_LOG(LogTemp,Warning,TEXT("JC_TINGYING missing pond art"));
        }
        const bool Tingying=Shore && Petals && Spring;
        if (!Tingying)
        {
            Shore=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Yuzhao/SM_YuZhaoBank.SM_YuZhaoBank"));
            Petals=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Yuzhao/SM_YuZhaoLilies.SM_YuZhaoLilies"));
            Spring=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuzhao/M_YuZhaoWater.M_YuZhaoWater"));
        }
        if (Support && Lattice && Paving && Shore && Petals && Spring)
        {
            for (auto* Original:{Piers,Rails,Deck})
            {
                CourtDecor.Remove(Original);
                Original->SetVisibility(false);
            }
            Floodable.Add(PondDisplay(Piers,Support));
            Floodable.Add(PondDisplay(Rails,Lattice));
            Floodable.Add(PondDisplay(Deck,Paving));
            CourtDecor.Append(Floodable);
            if (JinCiGarden::Variant().Guilian)
                InstallLotusRelief(Floodable.Last().Get());
            if (JinCiGarden::Variant().Lanlian && LotusRelief.IsValid()) InstallLanlian();
            if (JinCiGarden::Variant().Yurun)
            {
                // All three meshes retain their own wood, paint and bronze slots.
                auto* Stone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yurun/M_YurunStone.M_YurunStone"));
                if (Stone)
                {
                    auto* Film=UMaterialInstanceDynamic::Create(Stone,this);
                    int32 Bound=0;
                    for (auto& RefMesh:Floodable)
                        if (auto* Piece=RefMesh.Get())
                        {
                            const int32 Slot=Piece->GetMaterialIndex(TEXT("Stone"));
                            if (Slot==INDEX_NONE) continue;
                            Piece->SetMaterial(Slot,Film);
                            if (Piece->GetMaterial(Slot)==Film) ++Bound;
                        }
                    BridgeFinish=Film;
                    // Only the deck has the 150 x 100 cm paving grid.
                    // Keep the common Yurun instance on the piers and return stairs.
                    if (JinCiGarden::Variant().Jilu && Floodable.Last().IsValid())
                    {
                        auto* WetDeckPart=Floodable.Last().Get();
                        const int32 Index=WetDeckPart->GetMaterialIndex(TEXT("Stone"));
                        auto* Limestone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Jilu/M_JiluStone.M_JiluStone"));
                        if (Limestone && Index!=INDEX_NONE && WetDeckPart->GetMaterial(Index)==Film)
                            DeckFilm=WetDeckPart->CreateDynamicMaterialInstance(Index,Limestone);
                        UE_LOG(LogTemp,Display,TEXT("JC_JILU mesh=%s material=%s bound=%d collision=%d"),
                            *GetNameSafe(WetDeckPart->GetStaticMesh()),*GetNameSafe(Limestone),
                            int(DeckFilm.IsValid() && WetDeckPart->GetMaterial(Index)==DeckFilm.Get()),int(WetDeckPart->GetCollisionEnabled()));
                    }
                    UE_LOG(LogTemp,Display,TEXT("JC_YURUN surfaces=%d material=%s"),Bound,*Stone->GetName());
                }
            }
            if (JinCiGarden::Variant().Baijie && Walkways && ReturnSteps.Num()==100 && BridgeFinish.IsValid())
            {
                auto* Flight=JinCiGarden::Variant().Gongji ?
                    LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Gongji/SM_GongjiFlight.SM_GongjiFlight")) : nullptr;
                const bool HasArch=Flight && Flight->GetMaterialIndex(TEXT("Stone"))!=INDEX_NONE;
                if (!HasArch)
                    Flight=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Baijie/SM_BaijieFlight.SM_BaijieFlight"));
                auto* Trim=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Baijie/SM_BaijieWalkways.SM_BaijieWalkways"));
                const int32 StoneSlot=Flight ? Flight->GetMaterialIndex(TEXT("Stone")) : INDEX_NONE;
                if (Trim && StoneSlot!=INDEX_NONE)
                {
                    int32 Aligned=0;
                    for (int32 X : {-1,1})
                        for (int32 Y : {-1,1})
                        {
                            const FTransform Placement(FRotator(0,Y>0 ? 180. : 0.,0),FVector(X*1450,Y*1810,0));
                            auto* View=PondDisplay(Deck,Flight,false,Placement.GetRelativeTransform(Deck->GetComponentTransform()));
                            View->SetMaterial(StoneSlot,BridgeFinish.Get());
                            ReturnFlights.Add(View);
                            CourtDecor.Add(View);
                            if (View->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) continue;
                            for (int32 I=0; I<25; ++I)
                            {
                                const int32 Key=(X>0 ? 50 : 0)+(Y>0 ? 25 : 0)+I;
                                const FVector At=View->GetComponentTransform().TransformPosition(FVector(0,30+60*I,-672+28*I));
                                auto* Original=ReturnSteps.FindChecked(Key);
                                if (At.Equals(Original->GetComponentLocation()+FVector(0,0,35),.1) &&
                                    Original->GetCollisionResponseToChannel(ECC_Pawn)==ECR_Block) ++Aligned;
                            }
                        }
                    // Keep the old visuals unless every tread still matches the map.
                    if (Aligned==100)
                    {
                        HasArchContact=HasArch;
                        if (HasArch)
                            UE_LOG(LogTemp,Display,TEXT("JC_GONGJI mesh=%s flights=%d aligned=%d collision=0"),
                                *Flight->GetName(),ReturnFlights.Num(),Aligned);
                        // The art map also covers each cube with a cap 3.5 cm above the tread.
                        if (JinCiGarden::Variant().Tuoliang) InstallTuoliang();
                        if (SouthBearing.IsValid() && TerraceStone)
                        {
                            // Both sides of the detail map already have dressed posts.
                            // Keep the original floor and collision while displaying
                            // the copy that excludes six redundant wooden cylinders.
                            const int Slot=TerraceStone->GetMaterialIndex(TEXT("Limestone"));
                            UStaticMesh* Stone=nullptr;
                            // The two end courses share a joint. A partial swap leaves
                            // the old cap exposed or a hole behind the coping.
                            if (JinCiGarden::Variant().Jiaopu && Slot>=0 && TerraceStone->GetMaterial(Slot))
                            {
                                auto* Pavers=JinCiGarden::Variant().Xiguang ? LoadObject<UStaticMesh>(nullptr,
                                    TEXT("/Game/Xiguang/SM_XiguangWalkways.SM_XiguangWalkways"),nullptr,LOAD_NoWarn) : nullptr;
                                if (!Pavers)
                                    Pavers=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Jiaopu/SM_JiaopuWalkways.SM_JiaopuWalkways"),nullptr,LOAD_NoWarn);
                                auto* BaseStone=JinCiGarden::Variant().Shouyan ?
                                    LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Shouyan/SM_ShouyanStone.SM_ShouyanStone"),nullptr,LOAD_NoWarn) : nullptr;
                                if (!BaseStone || BaseStone->GetStaticMaterials().Num()!=1 ||
                                    BaseStone->GetMaterialIndex(TEXT("Limestone"))!=0)
                                    BaseStone=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Jiaopu/SM_JiaopuStone.SM_JiaopuStone"),nullptr,LOAD_NoWarn);
                                if (Pavers && BaseStone && BaseStone->GetStaticMaterials().Num()==1 &&
                                    BaseStone->GetMaterialIndex(TEXT("Limestone"))==0 &&
                                    Pavers->GetStaticMaterials().Num()==Trim->GetStaticMaterials().Num() &&
                                    Pavers->GetMaterialIndex(TEXT("Limestone"))==Trim->GetMaterialIndex(TEXT("Limestone")))
                                {
                                    Trim=Pavers;
                                    Stone=BaseStone;
                                }
                            }
                            if (!Stone)
                                Stone=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chengfang/SM_ChengfangStone.SM_ChengfangStone"),nullptr,LOAD_NoWarn);
                            if (Stone && Slot>=0 && Stone->GetMaterialIndex(TEXT("Limestone"))==0 &&
                                Stone->GetStaticMaterials().Num()==1 && TerraceStone->GetMaterial(Slot))
                            {
                                auto* Plinths=PondDisplay(TerraceStone,Stone);
                                Plinths->SetMaterial(0,TerraceStone->GetMaterial(Slot));
                                Plinths->SetCastShadow(TerraceStone->CastShadow);
                                CourtDecor.Add(Plinths);
#if !UE_BUILD_SHIPPING
                                if (JinCiGarden::Variant().Jiaopu)
                                    UE_LOG(LogTemp,Display,TEXT("JC_JIAOPU stone=%s collision=%d"),
                                        *Plinths->GetStaticMesh()->GetName(),int(Plinths->GetCollisionEnabled()));
#endif
                                CourtDecor.Remove(TerraceStone);
                                TerraceStone->SetVisibility(false);
                                UE_LOG(LogTemp,Display,TEXT("JC_CHENGFANG_STONE removed=6 hidden=%d visible=%d collision=%d"),
                                    int(!TerraceStone->IsVisible()),int(Plinths->IsVisible()),int(Plinths->GetCollisionEnabled()));
                            }
                        }
                        auto* Platforms=PondDisplay(Walkways,Trim);
                        Platforms->SetCastShadow(Walkways->CastShadow);
                        CourtDecor.Add(Platforms);
#if !UE_BUILD_SHIPPING
                        if (JinCiGarden::Variant().Jiaopu)
                            UE_LOG(LogTemp,Display,TEXT("JC_JIAOPU walk=%s collision=%d aligned=%d"),
                                *Platforms->GetStaticMesh()->GetName(),int(Platforms->GetCollisionEnabled()),Aligned);
#endif
                        CourtDecor.Remove(Walkways);
                        Walkways->SetVisibility(false);
                        for (auto& Pair:ReturnSteps) Pair.Value->SetVisibility(false);
                    }
                    else
                    {
                        for (auto& Ref:ReturnFlights)
                        {
                            CourtDecor.Remove(Ref);
                            Ref->DestroyComponent();
                        }
                        ReturnFlights.Reset();
                    }
                    UE_LOG(LogTemp,Display,TEXT("JC_BAIJIE flights=%d aligned=%d"),ReturnFlights.Num(),Aligned);
                }
            }
            if (JinCiGarden::Variant().Tingpu && ReturnFlights.Num()==4)
            {
                // Keep independent bounds and hide each patch while submerged.
                auto Install=[&](const TCHAR* Set,const TCHAR* Code,int32 Count,auto& Target,
                                 const UMaterialInterface* RequiredLeaf=nullptr,int32 MinLODs=1)
                {
                    TArray<UStaticMesh*,TInlineAllocator<8>> Groups;
                    for (int32 Index=0; Index<Count; ++Index)
                    {
                        auto* Group=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/%s/SM_%s%d"),Set,Set,Index));
                        if (!Group || Group->GetMaterialIndex(TEXT("Stone"))==INDEX_NONE ||
                            Group->GetMaterialIndex(TEXT("Leaf"))==INDEX_NONE) break;
                        if (MinLODs>1 && Group->GetNumLODs()<MinLODs) break;
                        if (RequiredLeaf && Group->GetMaterial(Group->GetMaterialIndex(TEXT("Leaf")))!=RequiredLeaf) break;
                        Groups.Add(Group);
                    }
                    if (Groups.Num()==Count)
                        for (auto* Group:Groups)
                        {
                            auto* Patch=PondDisplay(Deck,Group);
                            Patch->SetMaterial(Patch->GetMaterialIndex(TEXT("Stone")),BridgeFinish.Get());
                            Patch->SetBoundsScale(1.014f);
                            Target.Add(Patch);
                            CourtDecor.Add(Patch);
                            UE_LOG(LogTemp,Display,TEXT("JC_%s mesh=%s top=%.2f collision=%d"),
                                Code,*Group->GetName(),Patch->Bounds.GetBox().Max.Z,int(Patch->GetCollisionEnabled()));
                        }
                };
                // Never mix the two editions if one of the four patches is missing.
                if (JinCiGarden::Variant().Zesui)
                    if (auto* Leaf=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Zesui/M_ZesuiLeaf.M_ZesuiLeaf")))
                    {
                        if (JinCiGarden::Variant().Shuye)
                            Install(TEXT("Shuye"),TEXT("TINGPU"),4,BedWeeds,Leaf,3);
                        if (BedWeeds.IsEmpty() && JinCiGarden::Variant().Suijing)
                            Install(TEXT("Suijing"),TEXT("TINGPU"),4,BedWeeds,Leaf,3);
                        if (BedWeeds.IsEmpty()) Install(TEXT("Zesui"),TEXT("TINGPU"),4,BedWeeds,Leaf);
                    }
                HasBedContact=BedWeeds.Num()==4;
                if (BedWeeds.IsEmpty()) Install(TEXT("Tingpu"),TEXT("TINGPU"),4,BedWeeds);
                if (JinCiGarden::Variant().Shixi && BedWeeds.Num()==4)
                    Install(TEXT("Shixi"),TEXT("SHIXI"),8,BankWeeds);
                if (HasBedContact && JinCiGarden::Variant().Tinggen) InstallTinggen();
            }
            if (!YihePond || !Taiting) Sectors.Reset();
            auto* Bank=PondDisplay(Deck,Shore);
            if (YihePond) Bank->SetBoundsScale(1.005f);
            CourtDecor.Add(Bank);
            if (Tingying)
            {
                const int32 Slot=Bank->GetMaterialIndex(TEXT("Stone"));
                if (Slot!=INDEX_NONE)
                {
                    // A single tide parameter drives all eight sectors and both distant meshes.
                    UMaterialInterface* Finish=nullptr;
                    if (Taiting && JinCiGarden::Variant().Pingshi)
                        Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Shuihen/M_PingshiStone.M_PingshiStone"),nullptr,LOAD_NoWarn);
                    if (!Finish && Taiting && JinCiGarden::Variant().Shuihen && JinCiGarden::Variant().Shenqing)
                        Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Shuihen/M_ShenqingStone.M_ShenqingStone"),nullptr,LOAD_NoWarn);
                    if (!Finish && Taiting && JinCiGarden::Variant().Shuihen)
                        Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Shuihen/M_ShuihenStone.M_ShuihenStone"));
                    if (!Finish) Finish=Bank->GetMaterial(Slot);
                    BankFinish=Bank->CreateDynamicMaterialInstance(Slot,Finish);
                    UE_LOG(LogTemp,Display,TEXT("JC_SHUIHEN stone=%s dynamic=%d"),
                        *GetNameSafe(Finish),int(BankFinish.IsValid()));
                }
                UE_LOG(LogTemp,Display,TEXT("JC_TINGYING bank=%s lilies=%s wet=%d"),
                    *Shore->GetName(),*Petals->GetName(),int(BankFinish.IsValid()));
            }
            // Every sector uses the same transform, tide and wind as the uncut shore.
            NearBanks.Add(Bank);
            for (int32 I=1;I<Sectors.Num();++I)
            {
                auto* Tile=PondDisplay(Deck,Sectors[I]);
                Tile->SetBoundsScale(1.005f);
                if (BankFinish.IsValid()) Tile->SetMaterial(0,BankFinish.Get());
                NearBanks.Add(Tile);
                CourtDecor.Add(Tile);
            }
#if !UE_BUILD_SHIPPING
            for (int32 I=0;I<Sectors.Num();++I)
            {
                auto* Tile=NearBanks[I].Get();
                if (JinCiGarden::Variant().Chuiman)
                    UE_LOG(LogTemp,Display,TEXT("JC_CHUIMAN tile=%d leaf=%s"),I,
                        *GetNameSafe(Tile->GetMaterial(Tile->GetMaterialIndex(TEXT("Leaf")))));
                UE_LOG(LogTemp,Display,TEXT("JC_FENAN mesh=%s wet=%d cast=%d collision=%d"),
                    *Tile->GetStaticMesh()->GetName(),int(BankFinish.IsValid() && Tile->GetMaterial(0)==BankFinish.Get()),
                    int(Tile->CastShadow),int(Tile->GetCollisionEnabled()));
            }
#endif
            auto* Leaves=PondDisplay(Water,Petals,true);
            // The new water material already occludes light under each pad.
            // A second projected shadow leaves a hard, offset black outline.
            if (YihePond) Leaves->SetCastShadow(false);
            WaterLilies=Leaves;
            CourtDecor.Add(Leaves);
            if (YihePond && BankFinish.IsValid() && JinCiGarden::Variant().Chengting)
            {
                auto* Edge=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chengting/SM_ChengtingBank.SM_ChengtingBank"));
                auto* Pads=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chengting/SM_ChengtingLilies.SM_ChengtingLilies"));
                auto* SurfaceMat=Taiting ? Spring : LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Chengting/M_ChengtingWater.M_ChengtingWater"));
                if (Edge && Pads && SurfaceMat && Edge->GetMaterialIndex(TEXT("Stone"))!=INDEX_NONE)
                {
                    // Both banks use the same wet edge. Only one range of
                    // each plant group can be visible, even on zone changes.
                    FarBank=PondDisplay(Deck,Edge);
                    FarBank->SetVisibility(false);
                    FarBank->SetBoundsScale(1.005f);
                    FarBank->SetMaterial(Edge->GetMaterialIndex(TEXT("Stone")),BankFinish.Get());
                    if (JinCiGarden::Variant().Wangchi)
                    {
                        auto* Crest=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Wangchi/SM_WangchiBank.SM_WangchiBank"));
                        if (Crest && Crest->GetMaterialIndex(TEXT("Stone"))==0 &&
                            Crest->GetMaterial(1)==Edge->GetMaterial(1) && Crest->GetMaterial(2)==Edge->GetMaterial(2))
                        {
                            HighBank=PondDisplay(Deck,Crest);
                            HighBank->SetVisibility(false);
                            HighBank->SetBoundsScale(1.005f);
                            HighBank->SetMaterial(0,BankFinish.Get());
                            UE_LOG(LogTemp,Display,TEXT("JC_WANGCHI mesh=%s wet=%d cast=%d collision=%d"),
                                *Crest->GetName(),int(HighBank->GetMaterial(0)==BankFinish.Get()),
                                int(HighBank->CastShadow),int(HighBank->GetCollisionEnabled()));
                        }
                    }
                    FarLilies=PondDisplay(Water,Pads,true);
                    FarLilies->SetVisibility(false);
                    FarLilies->SetCastShadow(false);
                    for (const auto& Tile:NearBanks) CourtDecor.Remove(Tile);
#if !UE_BUILD_SHIPPING
                    if (Sectors.Num()==8 && FParse::Param(FCommandLine::Get(),TEXT("JinCiChuimanPair")) &&
                        FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")))
                    {
                        for (int32 I=0;I<8;++I)
                        {
                            auto* Prior=LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Fenan/SM_Fenan%d"),I));
                            if (!Prior) break;
                            auto* Tile=PondDisplay(Deck,Prior);
                            Tile->SetBoundsScale(1.005f);
                            Tile->SetMaterial(0,BankFinish.Get());
                            Tile->SetVisibility(false);
                            OldVines.Add(Tile);
                        }
                    }
                    if (Sectors.Num()==8 && FParse::Param(FCommandLine::Get(),TEXT("JinCiBankPair")) &&
                        FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")))
                    {
                        if (auto* Full=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Taiting/SM_TaitingBank.SM_TaitingBank")))
                        {
                            WholeBank=PondDisplay(Deck,Full);
                            WholeBank->SetBoundsScale(1.005f);
                            WholeBank->SetMaterial(0,BankFinish.Get());
                            WholeBank->SetVisibility(false);
                        }
                    }
#endif
                    CourtDecor.Remove(Leaves);
                    Spring=SurfaceMat;
                    if (Taiting && JinCiGarden::Variant().Dilu)
                    {
                        auto* Drops=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Dilu/SM_Dilu.SM_Dilu"));
                        auto* Pool=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Dilu/M_DiluWater.M_DiluWater"));
                        if (Drops && Pool && Drops->GetMaterial(0))
                        {
                            Dew=PondDisplay(Water,Drops,true);
                            Dew->SetCastShadow(false);
                            Dew->SetBoundsScale(1.002f);
                            Spring=Pool;
                            UE_LOG(LogTemp,Display,TEXT("JC_DILU mesh=%s material=%s collision=%d"),
                                *Drops->GetName(),*Drops->GetMaterial(0)->GetName(),int(Dew->GetCollisionEnabled()));
                        }
                    }
                    UE_LOG(LogTemp,Display,TEXT("JC_CHENGTING bank=%s lilies=%s shared_wet=1"),*Edge->GetName(),*Pads->GetName());
                }
            }
            if (Dew.IsValid() && JinCiGarden::Variant().Tabo)
            {
                // Keep the same shoreline on all three graphs, including when
                // the last footstep dies away and the idle pool takes over.
                UMaterialInterface* Ripples=nullptr;
                UMaterialInterface* Clear=nullptr;
                if (JinCiGarden::Variant().Huitan)
                {
                    UMaterialInterface* Calm=nullptr;
                    UMaterialInterface* Wake=nullptr;
                    if (JinCiGarden::Variant().Tingzhao)
                    {
                        if (JinCiGarden::Variant().Qibo)
                        {
                            if (JinCiGarden::Variant().Puzhao)
                            {
                                if (JinCiGarden::Variant().Langyi)
                                {
                                    if (JinCiGarden::Variant().Nanlan)
                                    {
                                        if (JinCiGarden::Variant().Xiyi)
                                        {
                                            if (JinCiGarden::Variant().Anbo)
                                            {
                                                if (JinCiGarden::Variant().Biwen)
                                                {
                                                    if (JinCiGarden::Variant().Lianying)
                                                    {
                                                        Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lianying/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                                        Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lianying/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                                                        UE_LOG(LogTemp,Display,TEXT("JC_LIANYING pair=%d"),int(Calm && Wake));
                                                    }
                                                    if (!Calm || !Wake)
                                                    {
                                                        Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Biwen/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                                        Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Biwen/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                                                    }
                                                    UE_LOG(LogTemp,Display,TEXT("JC_BIWEN pair=%d"),int(Calm && Wake));
                                                }
                                                if (!Calm || !Wake)
                                                {
                                                    Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Anbo/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                                    Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Anbo/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                                                }
                                                UE_LOG(LogTemp,Display,TEXT("JC_ANBO pair=%d"),int(Calm && Wake));
                                            }
                                            if (!Calm || !Wake)
                                            {
                                                Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xiyi/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                                Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xiyi/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                                            }
                                            UE_LOG(LogTemp,Display,TEXT("JC_XIYI pair=%d"),int(Calm && Wake));
                                        }
                                        if (!Calm || !Wake)
                                        {
                                            Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Nanlan/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                            Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Nanlan/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                                        }
                                        UE_LOG(LogTemp,Display,TEXT("JC_NANLAN pair=%d"),int(Calm && Wake));
                                    }
                                    if (!Calm || !Wake)
                                    {
                                        Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Langyi/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                        Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Langyi/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                                    }
                                    UE_LOG(LogTemp,Display,TEXT("JC_LANGYI pair=%d"),int(Calm && Wake));
                                }
                                if (!Calm || !Wake)
                                {
                                    Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Puzhao/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                    Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Puzhao/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                                }
                                RushReflection=Calm && Wake;
                                UE_LOG(LogTemp,Display,TEXT("JC_PUZHAO pair=%d"),int(RushReflection));
                            }
                            if (!Calm || !Wake)
                            {
                                Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingzhao/Qibo/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                                Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingzhao/Qibo/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                            }
                            UE_LOG(LogTemp,Display,TEXT("JC_QIBO pair=%d"),int(Calm && Wake));
                        }
                        if (!Calm || !Wake)
                        {
                            Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingzhao/M_YingboPool.M_YingboPool"),nullptr,LOAD_NoWarn);
                            Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingzhao/M_YingboWake.M_YingboWake"),nullptr,LOAD_NoWarn);
                        }
                        WestReflection=Calm && Wake;
                        UE_LOG(LogTemp,Display,TEXT("JC_TINGZHAO pair=%d"),int(WestReflection));
                    }
                    if ((!Calm || !Wake) && JinCiGarden::Variant().Yingbo)
                    {
                        Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingbo/M_YingboPool.M_YingboPool"));
                        Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingbo/M_YingboWake.M_YingboWake"));
                    }
                    // Never switch to a different reflection model on entry into the water.
                    if ((!Calm || !Wake) && JinCiGarden::Variant().Qingwu)
                    {
                        Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Qingwu/M_QingwuPool.M_QingwuPool"));
                        Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Qingwu/M_QingwuWake.M_QingwuWake"));
                    }
                    if ((!Calm || !Wake) && JinCiGarden::Variant().Xilan)
                    {
                        Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xilan/M_XilanPool.M_XilanPool"));
                        Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xilan/M_XilanWake.M_XilanWake"));
                    }
                    if (!Calm || !Wake)
                    {
                        Calm=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Huitan/M_HuitanPool.M_HuitanPool"));
                        Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Huitan/M_HuitanWake.M_HuitanWake"));
                    }
                    UMaterialInterface* Steps=nullptr;
                    if (WestReflection && JinCiGarden::Variant().Jielan)
                        Steps=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Jielan/M_HuitanSteps_Jielan.M_HuitanSteps_Jielan"),nullptr,LOAD_NoWarn);
                    if (!Steps && WestReflection && JinCiGarden::Variant().Jierong)
                        Steps=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Jierong/M_HuitanSteps_Jierong.M_HuitanSteps_Jierong"),nullptr,LOAD_NoWarn);
                    if (!Steps && JinCiGarden::Variant().Zhaojie)
                        Steps=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingbo/M_HuitanSteps_Zhaojie.M_HuitanSteps_Zhaojie"));
                    if (!Steps) Steps=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Huitan/M_HuitanSteps.M_HuitanSteps"));
                    if (Calm && Wake && Steps)
                    {
                        Spring=Calm;
                        Ripples=Wake;
                        Clear=Steps;
                        if (JinCiGarden::Variant().Yuanjie)
                            DistantSteps=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuanjie/M_YuanjieSteps.M_YuanjieSteps"));
                    }
                }
                if (!Ripples) Ripples=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tabo/M_TaboWater.M_TaboWater"));
                if (Ripples)
                {
                    PoolSurface=Water;
                    StillPool=Spring;
                    MovingPool=UMaterialInstanceDynamic::Create(Ripples,this);
                    if (JinCiGarden::Variant().Feimo)
                    {
                        InstallSpray();
                        InstallPrints();
                    }
                    // The ±3000 cm pool ends below two 840 cm stairways.
                    // Continue the same plane up to the first dry riser.
                    auto* Sheet=JinCiGarden::Variant().Jinjie ?
                        LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Plane.Plane")) : nullptr;
                    if (Sheet)
                    {
                        if (JinCiGarden::Variant().Qianjie)
                        {
                            if (!Clear) Clear=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Qianjie/M_QianjieWater.M_QianjieWater"));
                            if (Clear)
                            {
                                StairFinish=UMaterialInstanceDynamic::Create(Clear,this);
                                if (StairFinish)
                                {
                                    if (JinCiGarden::Variant().Huitan)
                                    {
                                        UE_LOG(LogTemp,Display,TEXT("JC_HUITAN material=%s pool=%s wake=%s"),
                                            *Clear->GetName(),*Spring->GetName(),*Ripples->GetName());
                                    }
                                    else
                                    {
                                        UE_LOG(LogTemp,Display,TEXT("JC_QIANJIE material=%s pool=%s"),
                                            *Clear->GetName(),*Spring->GetName());
                                    }
                                }
                            }
                        }
                        auto MakeSteps=[&](int Side,UMaterialInterface* Surface)
                        {
                            auto* Shallow=PondDisplay(Water,Sheet,true);
                            Shallow->SetCastShadow(false);
                            Shallow->SetAffectDistanceFieldLighting(false);
                            Shallow->SetRelativeLocation(FVector(Side*3125./60.,0.,50.));
                            Shallow->SetWorldScale3D(FVector(2.5,8.4,1.));
                            Shallow->SetMaterial(0,Surface);
                            Shallow->PrecachePSOs();
                            return Shallow;
                        };
                        for (int Side : {-1,1})
                        {
                            auto* Shallow=MakeSteps(Side,StairFinish ? static_cast<UMaterialInterface*>(StairFinish.Get()) : Spring);
                            StairWater.Add(Shallow);
                            if (DistantSteps && StairFinish)
                            {
                                // Keep the near surface ready. Replacing its material during
                                // the approach could uncover a dry tread for one frame.
                                auto* Low=MakeSteps(Side,DistantSteps.Get());
                                Low->SetVisibility(false);
                                FarStairs.Add(Low);
                            }
                            else CourtDecor.Add(Shallow);
                            UE_LOG(LogTemp,Display,TEXT("JC_TABO_STAIR x=%.1f half=%.1f width=%.1f collision=%d"),
                                Shallow->GetComponentLocation().X,Shallow->Bounds.BoxExtent.X,
                                2.*Shallow->Bounds.BoxExtent.Y,int(Shallow->GetCollisionEnabled()));
                        }
                    }
                }
            }
            Water->SetMaterial(0,Spring);
            UE_LOG(LogTemp,Display,TEXT("JC_YUZHAO meshes=5 water=%s leaves=%.2f scale=%.2f"),
                *Water->GetMaterial(0)->GetName(),Leaves->GetComponentLocation().Z-Water->GetComponentLocation().Z,
                Leaves->GetComponentScale().X);
            // Use a single render proxy for the lifetime of this pond. On
            // first contact switching to a new proxy can draw one frame of
            // the default grey material. Inactive rings skip the wave branch.
            ResidentWake=JinCiGarden::Variant().Yinpu && MovingPool && StairFinish;
            if (ResidentWake)
            {
                Water->SetMaterial(0,MovingPool.Get());
                UE_LOG(LogTemp,Display,TEXT("JC_YINPU_WATER material=%s"),*Water->GetMaterial(0)->GetName());
            }
        }
        else UE_LOG(LogTemp,Warning,TEXT("JC_YUZHAO fallback to original court"));
    }
    if (PondFloor)
    {
        // Contact is baked from the four Zesui patches, also retained as Shuye control points.
        // Fall back to the analytic bed when the matched planting is absent.
        const bool Matched=JinCiGarden::Variant().Qianhen && HasBedContact;
        // The local reflection follows the four aligned arch mouths only.
        if (JinCiGarden::Variant().Nizong) SiltFloor=PondFloor;
        const bool Arch=Matched && HasArchContact && JinCiGarden::Variant().Gongying;
        const bool Tracks=Arch && SiltFloor.IsValid();
        const bool Pools=Tracks && JinCiGarden::Variant().Chihen;
        const bool Steps=Pools && UpperRail.IsValid() && JinCiGarden::Variant().Jieyi;
        auto* Bed=Steps ? LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Gongying/M_JieyiBed.M_JieyiBed")) : nullptr;
        if (Steps)
            UE_LOG(LogTemp,Display,TEXT("JC_JIEYI bed=%s"),*GetNameSafe(Bed));
        if (Pools && !Bed)
        {
            Bed=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Gongying/M_ChihenBed.M_ChihenBed"));
            UE_LOG(LogTemp,Display,TEXT("JC_CHIHEN bed=%s"),*GetNameSafe(Bed));
        }
        if (Tracks && !Bed)
            Bed=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Gongying/M_NizongBed.M_NizongBed"));
        SiltVisible=Bed!=nullptr;
        if (!Bed && Arch) Bed=
            LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Gongying/M_GongyingBed.M_GongyingBed"));
        if (!Bed && Matched) Bed=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Qianhen/M_QianhenBed.M_QianhenBed"));
        if (!Bed) Bed=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Zemai/M_ZemaiBed.M_ZemaiBed"));
        if (Bed)
        {
            BedFinish=PondFloor->CreateDynamicMaterialInstance(0,Bed);
            UE_LOG(LogTemp,Display,TEXT("JC_ZEMAI bed=%s top=%.1f walkable=%d bound=%d"),
                *Bed->GetName(),PondFloor->Bounds.GetBox().Max.Z,int(PondFloor->IsQueryCollisionEnabled()),
                int(BedFinish.IsValid() && BedFinish.Get()==PondFloor->GetMaterial(0)));
        }
    }
    // Separate blockers are required because character movement ignores its own components.
    for (int I=0; I<6; ++I)
    {
        auto* Post=GetWorld()->SpawnActor<AActor>();
        auto* Obstacle=NewObject<UCapsuleComponent>(Post);
        Post->SetRootComponent(Obstacle);
        Obstacle->InitCapsuleSize(I<2 ? 35.f : 43.f,86);
        Obstacle->SetCanEverAffectNavigation(false);
        Obstacle->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Obstacle->SetCollisionResponseToAllChannels(ECR_Ignore);
        Obstacle->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Obstacle->SetGenerateOverlapEvents(false);
        Obstacle->CanCharacterStepUpOn=ECB_No;
        Obstacle->RegisterComponent();
        Post->SetActorLocation((I<2 ? Court::Guardian[I] : Court::Columns[I-2])+FVector(0,0,86));
        CollisionPosts.Add(Post);
    }
    InstallLotusSupport();
    PalaceActor=GetWorld()->SpawnActor<AWaterPalace>();
    PalaceActor->Build(Frame && Deck && JinCiGarden::Variant().Yindeng,
        ReturnFlights.Num()==4 && JinCiGarden::Variant().Yingui,
        JinCiGarden::Variant().Chulan ? BridgeFinish.Get() : nullptr);
    if (Water && WaterLilies.IsValid() && PalaceActor->HasCanalShell() && JinCiGarden::Variant().Lianbo)
    {
        auto* Plane=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Plane.Plane"));
        auto* Mirror=JinCiGarden::Variant().Shoulan ?
            LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Shoulan/M_Shoulan.M_Shoulan")) : nullptr;
        if (!Mirror) Mirror=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lianbo/M_Lianbo.M_Lianbo"));
        if (Plane && Mirror)
        {
            auto* Film=PondDisplay(Water,Plane,true);
            Film->SetCastShadow(false);
            Film->SetAffectDistanceFieldLighting(false);
            // Anchor to the 60 m pond, 7.5 mm above its opaque surface.
            Film->SetRelativeLocation(FVector(1450./60.,1925./60.,53.125));
            Film->SetWorldScale3D(FVector(19.3,20.2,1));
            Film->SetMaterial(0,Mirror);
            Film->SetHiddenInGame(true);
            Film->PrecachePSOs();
            CanalWater=Film;
            CourtDecor.Add(Film);
            UE_LOG(LogTemp,Display,TEXT("JC_LIANBO sheet=%s x=%.1f y=%.1f lift=%.2f collision=%d"),
                *Mirror->GetName(),Film->GetComponentLocation().X,Film->GetComponentLocation().Y,
                Film->GetComponentLocation().Z-WaterLilies->GetComponentLocation().Z,int(Film->GetCollisionEnabled()));
        }
    }
    Surface=GetWorld()->SpawnActor<AGateProcession>();
    Surface->Build();
    NotesActor=GetWorld()->SpawnActor<ARiverNotes>();
    if (!NotesActor || !NotesActor->Build())
    {
        SetActorTickEnabled(false);
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing prelude meshes"));
        return;
    }
    if (UpperRail.IsValid() && JinCiGarden::Variant().Yuling) InstallYuling();
    if (UpperRail.IsValid() && JinCiGarden::Variant().Longchu) InstallLongchu(Court::Pillar);
    if (UpperRail.IsValid() && JinCiGarden::Variant().Zhejie) InstallZhejie();
    NewLight=!FParse::Param(FCommandLine::Get(),TEXT("JinCiLegacyLight"));
    if (!FParse::Param(FCommandLine::Get(),TEXT("JinCiBare")))
    {
        Garden=GetWorld()->SpawnActor<AGardenLife>();
        if (!Garden || !Garden->Build()) UE_LOG(LogTemp,Warning,TEXT("JC_GARDEN unavailable"));
    }
#if WITH_EDITOR && PLATFORM_MAC
    // In synchronous renders, first visibility can otherwise block the game
    // thread on a worker. Never recache a live Metal uniform buffer.
    if (GFrameCounter==0 && GShaderCompilingManager &&
        !GShaderCompilingManager->AllowAsynchronousShaderCompiling())
        PrepareRevealedMaterials();
#endif
    UE_LOG(LogTemp, Display, TEXT("JC_READY %d linked pieces"),Linked.Num());
    Sync();
    UpdatePieces();
    if (Controller) Controller->SetControlRotation(FRotator(-10,0,0));
#if !UE_BUILD_SHIPPING
    Testing = FParse::Param(FCommandLine::Get(), TEXT("JinCiTest"));
    SneakTest = Testing && FParse::Param(FCommandLine::Get(), TEXT("JinCiSneak"));
    GuiliuStep=SneakTest && FParse::Param(FCommandLine::Get(),TEXT("JinCiGuiliu")) ? 1 : 0;
    NorthTrial=Testing && FParse::Param(FCommandLine::Get(),TEXT("JinCiBeilang"));
    LoftFirst=SneakTest && !NorthTrial && FParse::Param(FCommandLine::Get(),TEXT("JinCiLoftFirst"));
    WoodTest=SneakTest && FParse::Param(FCommandLine::Get(),TEXT("JinCiXiumuTest"));
    BothWood=WoodTest && FParse::Param(FCommandLine::Get(),TEXT("JinCiBothWood"));
    Capturing = FParse::Param(FCommandLine::Get(), TEXT("JinCiProof"));
    if (!Testing && FParse::Param(FCommandLine::Get(),TEXT("JinCiPortraits")))
    {
        Capturing=true;
        Stage=FParse::Param(FCommandLine::Get(),TEXT("JinCiYunbianStudy")) ? 493 :
            FParse::Param(FCommandLine::Get(),TEXT("JinCiYuantaiStudy")) ? 489 :
            FParse::Param(FCommandLine::Get(),TEXT("JinCiQutaiStudy")) ? 488 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiShuxingStudy")) ? 492 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQushiStudy")) ? 491 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChentongStudy")) ? 490 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQuyingStudy")) ? 487 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQumingStudy")) ? 486 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLiumoStudy")) ? 485 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYanjieStudy")) ? 484 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiWenjinStudy")) ? 483 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiJinglanStudy")) ? 482 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiShuihenStudy")) ? 481 :
            FParse::Param(FCommandLine::Get(),TEXT("JinCiXingshaoStudy")) ? 480 :
            FParse::Param(FCommandLine::Get(),TEXT("JinCiTingwaStudy")) ? 479 :
            FParse::Param(FCommandLine::Get(),TEXT("JinCiRongtaiStudy")) ? 478 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiBaishaoStudy")) ? 477 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChengyanStudy")) ? 476 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQuanyiStudy")) ? 475 :
              (FParse::Param(FCommandLine::Get(),TEXT("JinCiQingdaiStudy")) ||
               FParse::Param(FCommandLine::Get(),TEXT("JinCiCengluStudy"))) ? 474 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYinlinStudy")) ? 473 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiDongbaiStudy")) ? 472 :
              (FParse::Param(FCommandLine::Get(),TEXT("JinCiQingwuStudy")) ||
               FParse::Param(FCommandLine::Get(),TEXT("JinCiYingboStudy"))) ? 471 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiWangchiStudy")) ? 470 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChuimanStudy")) ? 469 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiXilanStudy")) ? 468 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYunbaiStudy")) ? 467 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiZhiyaStudy")) ? 466 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiXiyeStudy")) ? 465 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiGenpanStudy")) ? 464 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiCezhiStudy")) ? 463 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiXibaiStudy")) ? 462 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiFenanStudy")) ? 461 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQianhenStudy")) ? 460 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiSuijingStudy")) ? 459 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiZesuiStudy")) ? 458 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiGongjiStudy")) ? 457 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiShoulanStudy")) ? 456 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLianboStudy")) ? 455 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChulanStudy")) ? 454 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiShixiStudy")) ? 453 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYinguiStudy")) ? 452 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTingpuStudy")) ? 451 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiBaijieStudy")) ? 450 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiZemaiStudy")) ? 449 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYurunStudy")) ? 448 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiZhijinStudy")) ? 447 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiFentingStudy")) ? 446 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYindengStudy")) ? 445 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTaijingStudy")) ? 444 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiFengsuiStudy")) ? 443 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYuanjieStudy")) ? 442 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiHuitanStudy")) ? 441 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQianjieStudy")) ? 440 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTaboStudy")) ? 439 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiBaixiStudy")) ? 437 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiBaixiReel")) ? 438 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiXianjingStudy")) ? 436 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiDiluStudy")) ? 434 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiDiluReel")) ? 435 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQuandengStudy")) ? 432 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYejuStudy")) ? 431 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLiangquanStudy")) ? 430 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTarnStudy")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiCuiyuReel")) ? 423 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiShuyingStudy")) ? 422 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuyingStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuyingReel")) ? 419 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuzhiStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuzhiReel")) ? 419 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYanboStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYanboReel")) ? 419 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYunboStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYunboReel")) ? 419 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLanxiuStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiPuyingStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiPuyingReel")) ? 419 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiXiliStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYuyuanStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYanyingStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYinglingStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYinglingReel")) ? 419 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiJianboStudy")) ? 418 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiJianboReel")) ? 419 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiJianboProbe")) ? 420 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiyeStudy")) ? 416 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiyeReel")) ? 417 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQingluStudy")) ? 414 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQingluReel")) ? 415 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTaigenStudy")) ? 412 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTaigenReel")) ? 413 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiSuhenStudy")) ? 410 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiSuhenReel")) ? 411 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQingjieStudy")) ? 408 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQingjieReel")) ? 409 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiHanfangStudy")) ? 406 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiHanfangReel")) ? 407 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTaitingStudy")) ? 404 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTaitingReel")) ? 405 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChengtingReel")) ? 403 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChengtingStudy")) ? 402 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYiheStudy")) ? 400 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYiheReel")) ? 401 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLintingStudy")) ? 398 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLintingReel")) ? 399 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiBaiyinStudy")) ? 396 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiBaiyinReel")) ? 397 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQuantingStudy")) ? 394 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQuantingReel")) ? 395 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQingboStudy")) ? 392 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQingboReel")) ? 393 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTingyingStudy")) ? 390 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTingyingReel")) ? 391 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTarnReel")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiFutanReel")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiHanguangReel")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChenyuanReel")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiDeepReel")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiAbyssReel")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiSwimReel")) ? 170 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiHeronReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiJadeReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiMingcheReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYanqingReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiZhaolinReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQinghengReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLingxiaoReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiHuaijinReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyuReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiJiyueReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiHengReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLanReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiYunReel")) ? 190 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiPorticoReel")) ? 220 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQinianReel")) ? 280 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiChiLongReel")) ? 280 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiguangStudy")) ? 350 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiguangReel")) ? 351 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiAltarStudy")) ? 350 :
              (FParse::Param(FCommandLine::Get(),TEXT("JinCiAltarReel")) || FParse::Param(FCommandLine::Get(),TEXT("JinCiZhaoyingReel"))) ? 351 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyingStudy")) ? 330 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyingReel")) ? 331 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLingguangStudy")) ? 330 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLingguangReel")) ? 331 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiWellStudy")) ? 330 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiWellReel")) ? 331 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTheatreStudy")) ? 230 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiTheatreReel")) ? 240 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiNuoReel")) ? 240 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiXianyinReel")) ? 240 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiQiansiReel")) ? 240 :
              FParse::Param(FCommandLine::Get(),TEXT("JinCiRegaliaStudy")) ? 250 :
              (FParse::Param(FCommandLine::Get(),TEXT("JinCiRegaliaReel")) ||
               FParse::Param(FCommandLine::Get(),TEXT("JinCiLotusReel")) ||
               FParse::Param(FCommandLine::Get(),TEXT("JinCiChengyiReel")) ||
               FParse::Param(FCommandLine::Get(),TEXT("JinCiXuanboReel"))) ? 251 : 81;
    }
    FastStart=FParse::Param(FCommandLine::Get(),TEXT("JinCiCourt"));
    FinalOnly=!Capturing && FParse::Param(FCommandLine::Get(),TEXT("JinCiSanctum"));
    FixedView=(FastStart || FinalOnly) && !Testing && !Capturing && FParse::Param(FCommandLine::Get(),TEXT("JinCiBench"));
    if (FixedView && !FinalOnly)
    {
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiCisternBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Drain=Court::Duration;
            Sync();
            Below.Level=1;
            auto& Animal=Below.Foes[5];
            Animal.Mist=300;
            Animal.X=Animal.Y=Animal.Warning=Animal.Duration=Animal.Recover=0;
            Animal.Yaw=-35;
            SetActorLocation(Palace::Third+FVector(0,1140,364),false,nullptr,ETeleportType::TeleportPhysics);
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera(Palace::Third+FVector(352,318,543),Palace::Third+FVector(16,-12,109),52);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=cistern depth=%d water=%d input=0 save=0"),
                Depth(),int32(Below.Height()));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiNuoBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Drain=Court::Duration;
            Sync();
            OpenLoft();
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiWellBench")))
                ArtCamera({2250,3630,4720},{3050,4010,4190},78);
            else ArtCamera({1860,3840,4620},{2900,3950,4800},54);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=rafters ready=%d input=0 save=0"),int(Gallery && Gallery->Ready()));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiXilanPair")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-2370,-2625,213.5},{-2046,-2950,171},56);
#if !UE_BUILD_SHIPPING
            auto* BasePool=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Huitan/M_HuitanPool.M_HuitanPool"));
            if (OldVines.IsEmpty() && BasePool && PoolSurface.IsValid() && StillPool)
            {
                MirrorSamples.Add(BasePool);
                MirrorSamples.Add(StillPool.Get());
                ProfileSheet=PoolSurface;
            }
#endif
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=xilan input=0 save=0"));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLianboBench")))
        {
            Progress.Phase=PondPhase::CrossingOpen;
            Drain=Court::Duration*.72f;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2060,1680,-390},{1660,2130,-640},61);
#if !UE_BUILD_SHIPPING
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiMirrorPair")) && CanalWater.IsValid())
            {
                MirrorSamples.Add(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lianbo/M_Lianbo.M_Lianbo")));
                MirrorSamples.Add(CanalWater->GetMaterial(0));
                ProfileSheet=CanalWater;
            }
#endif
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=mirror open=%d input=0 save=0"),int(Routes(Progress).MainGate));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiZemaiBench")) ||
                 FParse::Param(FCommandLine::Get(),TEXT("JinCiBaijieBench")) ||
                 FParse::Param(FCommandLine::Get(),TEXT("JinCiTingpuBench")) ||
                 FParse::Param(FCommandLine::Get(),TEXT("JinCiChulanBench")) ||
                 FParse::Param(FCommandLine::Get(),TEXT("JinCiShixiBench")) ||
                 FParse::Param(FCommandLine::Get(),TEXT("JinCiYinguiBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiChulanBench")))
                ArtCamera({1880,1840,-91},{1450,2225,-315},64);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiShixiBench")))
                ArtCamera({1190,2675,-591},{1535,2920,-667},65);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiYinguiBench")))
                ArtCamera({1900,1560,-433},{1380,2190,-537},67);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiZesuiBench")))
                ArtCamera({1925,-1792,-650},{1713,-1582,-671},60);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiGongjiBench")))
                ArtCamera({2150,-1568,-625},{1670,-1480,-654},59);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiTingpuBench")))
                ArtCamera({1970,-1830,-604},{1700,-1470,-669},64);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiBaijieBench")))
                ArtCamera({1900,-2130,-490},{1440,-1570,-558},67);
            else ArtCamera({980,-1050,-569},{52,15,-672},72);
#if !UE_BUILD_SHIPPING
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiBedPair")) && PondFloor && BedFinish.IsValid())
            {
                auto* Original=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Zemai/M_ZemaiBed.M_ZemaiBed"));
                if (auto* Baseline=Original ? UMaterialInstanceDynamic::Create(Original,this) : nullptr)
                {
                    const float Level=BedFinish->K2_GetScalarParameterValue(TEXT("Waterline"));
                    Baseline->SetScalarParameterValue(TEXT("Waterline"),Level);
                    ProfileSheet=PondFloor;
                    MirrorSamples.Add(Baseline);
                    MirrorSamples.Add(BedFinish.Get());
                    UE_LOG(LogTemp,Display,TEXT("JC_BED_PAIR level=%.2f control=%.2f"),Level,
                        Baseline->K2_GetScalarParameterValue(TEXT("Waterline")));
                }
            }
#endif
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=bed open=%d input=0 save=0"),int(Routes(Progress).MainGate));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLingxiBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            OpenLoft();
            Crown.Birds[1].X=2060;
            Crown.Birds[1].Y=3120;
            SetActorLocationAndRotation({2290.,3080.,4695.},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=wing open=%d input=0 save=0"),int(Gallery && Gallery->Ready()));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiChuishouBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            OpenLoft();
            ArtCamera({2430.,3190.,4760.},{2900.,2977.,4830.},62);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=silk open=%d input=0 save=0"),int(Gallery && Gallery->Ready()));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiJiechuBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            SetActorLocationAndRotation({1000.,455.,-600.},FRotator(0.,90.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (Controller) Controller->SetControlRotation(FRotator(-17.,90.,0.));
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=seats open=%d input=0 save=0"),int(Routes(Progress).MainGate));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLinglanBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            SetActorLocationAndRotation({2240.,2350.,1500.},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=upper open=%d input=0 save=0"),int(Routes(Progress).MainGate));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiZhijinBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            SetActorLocationAndRotation({0,0,100},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=fork open=%d input=0 save=0"),int(Routes(Progress).MainGate));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiYindengBench")))
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({143,-2090,-174},{-48,-2910,-512},67);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=descent open=%d input=0 save=0"),int(Routes(Progress).MainGate));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiColumnsBench")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2540,-476,341},{3168,-266,490},69);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=portico input=0 save=0"));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiBaixiBench")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2250,-1580,1860},{3870,-2530,1770},66);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=crowns input=0 save=0"));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiHuitanBench")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-2600,-307,418},{-3070,0,100},64);
            // Hold the four wave ages fixed for a repeatable close-up GPU load.
            if (PoolSurface.IsValid() && MovingPool && StairFinish)
            {
                PoolSurface->SetMaterial(0,MovingPool.Get());
                const FName Names[]={TEXT("Landing"),TEXT("StrideA"),TEXT("StrideB"),TEXT("StrideC")};
                const FLinearColor Events[]={{-2980,0,.24f,1.35f},{-3060,0,.46f,.59f},
                                              {-3142,0,.68f,.59f},{-3224,0,.9f,.59f}};
                for (int I=0; I<4; ++I)
                {
                    MovingPool->SetVectorParameterValue(Names[I],Events[I]);
                    StairFinish->SetVectorParameterValue(Names[I],Events[I]);
                }
                UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=steps waves=4 input=0 save=0"));
            }
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiDiluBench")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-2471,-2708,198},{-2377,-2622,125},54);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=dew input=0 save=0"));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiTaitingBench")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-2370,-2625,213.5},{-2046,-2950,171},56);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=margin input=0 save=0"));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiQuantingBench")))
        {
            OpenApproach(false);
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            CrownPair=FParse::Param(FCommandLine::Get(),TEXT("JinCiXingmuPair"));
            TilePair=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingwaPair"));
            WaterPair=FParse::Param(FCommandLine::Get(),TEXT("JinCiWaterPair"));
            ShadowPair=FParse::Param(FCommandLine::Get(),TEXT("JinCiShadowPair"));
            CanopyPair=FParse::Param(FCommandLine::Get(),TEXT("JinCiCanopyPair"));
            PaperPair=FParse::Param(FCommandLine::Get(),TEXT("JinCiPaperPair"));
            RoofPair=FParse::Param(FCommandLine::Get(),TEXT("JinCiRoofPair"));
            TrackPair=(ShadowPair || CanopyPair || PaperPair || RoofPair) && FParse::Param(FCommandLine::Get(),TEXT("JinCiTrackPair"));
            if (TrackPair)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_TRACK paper frames=100"));
            }
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiJiebaiBench")))
                ArtCamera({-16210,5490,3790},{-15035,6760,4130},60);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiTingwaBench")))
                ArtCamera({-16308,5600,3784},{-16100,5900,3604},58);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiRongtaiBench")))
                ArtCamera({-15303,-4910,3662},{-15058,-4740,3624},55);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLianpanBench")))
                ArtCamera({-12303,-6434,3658},{-12303,-6280,3604},53);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiPujingBench")))
                ArtCamera({-12236,-6350,3658},{-12236,-6110,3596},55);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiPuwenBench")))
                ArtCamera({-12472,-6210,3733},{-12291,-6100,3604},57);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLianxiBench")))
                ArtCamera({-13230,-6800,3720},{-12200,-7000,3440},53);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiBaishaoBench")))
                ArtCamera({-15800,-5310,3790},{-15058,-4740,3840},60);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiQuandengBench")))
                ArtCamera({-30122,-328,3743},{-30300,-603,3678},53);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiYejuBench")))
                ArtCamera({-29531,-748,3716},{-29498,-786,3658},39);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLiangquanBench")))
            {
                MeasureBench=WalkIn && WalkIn->HasMeasures();
                ArtCamera({-16105,-5510,4030},{-16100,-5934,3785},51);
            }
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuyingBench")))
                ArtCamera({-12390,4290,3777},{-15058,4740,3150},47);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiAnpuBench")))
                ArtCamera({-13692,4540,3660},{-13855,4697,3623},57);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuzhiBench")))
                ArtCamera({-15759,5510,3841},{-15058,4740,4047},60);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiShuyingBench")))
                ArtCamera({-15322,-4976,3788},{-15058,-4740,3810},43);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiYanjieBench")))
                ArtCamera({-20019,626,3655},{-19912,540,3615},58);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiZhuziBench")))
                ArtCamera({-19555,763,3668},{-19442,687,3617},68);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiWenjinBench")))
                ArtCamera({-20730,-56,3780},{-18990,0,3764},69);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiSuiyingBench")))
                ArtCamera({-19980,288,3672},{-19918,492,3604},65);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiJianboBench")))
                ArtCamera({-20125,-244,3710},{-19785,15,3613},65);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiQingluBench")))
                ArtCamera({-29041,-1514,3679},{-28942,-1624,3614},58);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiTaigenBench")))
                ArtCamera({-29090,-1410,3732},{-28804,-1669,3635},62);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiHuilanBench")))
                ArtCamera({-28013,-412,3647},{-27925,-809,3594},36);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiPiaoxingBench")))
                ArtCamera({-27963,-1065,3681},{-27832,-1460,3594},66);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLuoxingBench")))
                ArtCamera({-27670,-988,3762},{-27270,-1410,3638},72);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiYuanxingBench")))
                ArtCamera({-29460,-1360,3770},{-27234,-1490,3975},83);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiShuxingBench")))
                ArtCamera({-27960,-745,3768},{-27234,-1490,4010},61);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiQutaiBench")))
                ArtCamera({-27946,-943,3632},{-28048,-995,3611},58);
            else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiChannelBench")))
                ArtCamera({-28048,-166,3728},{-27900,-63,3594},58);
            else ArtCamera({-15420,-5870,3802},{-12500,-7300,3660},68);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=springs input=0 save=0"));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiCypressBench")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2890,3490,433},{4600,3620,815},85);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=cypress crown=%d input=0 save=0"),int(CypressTips.IsValid()));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiGenpanPair")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiXiyePair")))
            {
                ArtCamera({-4090,-4300,246},{-4340,-4515,238},41);
                UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=%s input=0 save=0"),
                       FParse::Param(FCommandLine::Get(),TEXT("JinCiZhiyaPair")) ? TEXT("zhiya") : TEXT("xiye"));
            }
            else
            {
                ArtCamera({-4070,-4120,267},{-4358,-4435,177},52);
                UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=genpan input=0 save=0"));
            }
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiYunbaiPair")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-5350,-3400,964},{-7090,-3550,1360},65);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=yunbai input=0 save=0"));
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("JinCiCezhiPair")))
        {
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-3840,-1780,868},{-4140,-2402,1080},48);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=cezhi input=0 save=0"));
        }
        else
        {
#if !UE_BUILD_SHIPPING
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiEntryProbe"))) EntryProbe=0;
            ProfileHighBank=FParse::Param(FCommandLine::Get(),TEXT("JinCiWangchiPair"));
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiQingwuPair")) && PoolSurface.IsValid() && StillPool)
            {
                if (auto* Old=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xilan/M_XilanPool.M_XilanPool")))
                {
                    MirrorSamples.Add(Old);
                    MirrorSamples.Add(StillPool.Get());
                    ProfileSheet=PoolSurface;
                }
            }
#endif
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0"));
        }
    }
    GamepadTest=Testing && FParse::Param(FCommandLine::Get(),TEXT("JinCiPad"));
    FString Token;
    if (Testing && FParse::Value(FCommandLine::Get(),TEXT("JinCiArchive="),Token))
    {
        FGuid Session;
        if (!FGuid::Parse(Token,Session) || !Session.IsValid() || FinalOnly || FastStart || Capturing)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL invalid archive test session"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        Profile=Journal=TEXT("JinCi_ArchiveTest_")+Session.ToString();
        ArchiveTest=true;
        ArchiveRead=FParse::Param(FCommandLine::Get(),TEXT("JinCiResume"));
        OpenApproach(false);
        ListJourneys(false);
        return;
    }
    if (GamepadTest)
    {
        Profile=Journal=FString(TEXT("JinCi_PadTest_"))+FGuid::NewGuid().ToString();
        OpenApproach(false);
        ListJourneys(false);
        return;
    }
    if (FinalOnly)
    {
        FParse::Value(FCommandLine::Get(),TEXT("JinCiMask="),FinalMask);
        FinalMask=FMath::Clamp(FinalMask,0,3);
        Journal=FString::Printf(TEXT("JinCi_SanctumPractice_%d"),FinalMask);
        Progress.Phase=PondPhase::Exposed;
        Bells[0].Clean(100); Bells[1].Clean(100);
        Drain=Court::Duration;
        if (FinalMask&1)
        {
            Progress.HasWedge=Equipped=Cloak=true;
            Puzzle.Faces={0,2,3,1}; Puzzle.Large=4; Puzzle.Small=3; GalleryFlow=1;
            Below.Level=2; Below.Foes[5].Mist=0;
        }
        if (FinalMask&2) { Crown.Restore(0,true); Progress.PillarReady=true; }
        Sync();
        ConfirmHall();
        Stage=26;
        if (FixedView)
        {
            // Fixed, repeatable second tide. Exercise the actual unlock,
            // then settle the impact and hold the peak for the CSV capture.
            SanctumInput Keys;
            Keys.G=true;
            if (Hall && LotusActor && Boss.Begin(Spirit))
            {
                Boss.Step(0.,Keys,Spirit);
                Keys.G=false;
                Keys.Skip=true;
                Boss.Step(0.,Keys,Spirit);
            }
            if (!Hall || !LotusActor || !Boss.Fighting() || Boss.Phase!=2 || Boss.UsedMask()!=2)
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL regalia benchmark setup"));
                FPlatformMisc::RequestExit(false);
                return;
            }
            Boss.Time=8.2;
            Passage=0;
            LotusActor->Refresh(Boss,Time,2.f);
            if (auto* PC=Cast<APlayerController>(Controller))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera(Lotus::Center+FVector(-842,391,187),Lotus::Center+FVector(0,0,282),55);
            UE_LOG(LogTemp,Display,TEXT("JC_BENCH point=sanctuary phase=%d water=%.0f side=%.0f input=0 save=0"),
                Boss.Phase,Boss.WaterHeight(0),Boss.WaterHeight(1));
        }
    }
    else if (!Capturing && !Testing && FParse::Param(FCommandLine::Get(),TEXT("JinCiRafters")))
    {
        Journal=TEXT("JinCi_RaftersPractice_v1");
        Progress.Phase=PondPhase::Exposed;
        Bells[0].Clean(100); Bells[1].Clean(100);
        Drain=Court::Duration;
        Sync();
        OpenLoft();
    }
    else if (!Capturing && FParse::Param(FCommandLine::Get(), TEXT("JinCiPalace")))
    {
        Journal=TEXT("JinCi_PalacePractice_v1");
        Progress.Phase=PondPhase::Exposed;
        Bells[0].Clean(100); Bells[1].Clean(100);
        Drain=Court::Duration;
        Sync();
        Pass(Palace::First+FVector(136,190,0),-90,TEXT("水宫练习  ·  进度单独保存"));
        if (Testing) Stage=15;
        UE_LOG(LogTemp,Display,TEXT("JC_PRACTICE depth=%d"),Depth());
    }
#endif
    Practice=FastStart || FinalOnly || Gallery || Progress.Phase==PondPhase::Exposed;
    if (FastStart) Journal=TEXT("JinCi_CourtPractice_v1");
    if (!Testing && !Capturing && !FixedView) ConnectInput();
    if (Practice && !Testing && !Capturing && !FixedView) InitPractice();
    if (!Capturing && Progress.Phase==PondPhase::Flooded && !FastStart)
    {
        OpenApproach(false);
        if (Testing) Stage=-1;
        else
        {
            ListJourneys(false);
        }
    }
#if WITH_EDITOR && PLATFORM_MAC
    // A direct court entry has no approach walk to hide the first mip request.
    if (!WalkIn && (FastStart || Capturing) && JinCiGarden::Variant().Qiming &&
        !GIsEditor && GShaderCompilingManager && GShaderCompilingManager->AllowAsynchronousShaderCompiling())
    {
        WarmPond();
        // The direct practice start has no approach walk. Finish just the
        // panorama request before play, never on a walk, return or tide change.
        if (FastStart && !Capturing && !Testing && !GFrameCounter && NextPondWarmup>0. &&
            JinCiGarden::Variant().Yingchu)
        {
            auto* Sky=FindObject<UTexture2D>(nullptr,TEXT("/Game/Detail/Textures/T_Court.T_Court"));
            if (Sky && Sky->IsStreamable() && !Sky->IsFullyStreamedIn())
            {
                const double Start=FPlatformTime::Seconds();
                const int Before=Sky->GetNumResidentMips();
                Sky->WaitForStreaming();
                UE_LOG(LogTemp,Display,TEXT("JC_YINGCHU_START before=%d after=%d allowed=%d bytes=%d ms=%.3f"),
                    Before,Sky->GetNumResidentMips(),Sky->GetNumMipsAllowed(false),
                    Sky->CalcTextureMemorySize(Sky->GetNumMipsAllowed(false)),(FPlatformTime::Seconds()-Start)*1000.);
            }
        }
    }
    // One launch only. Ordinary side-gate returns never requeue finishes.
    // A direct court launch skips the journey menu. Give the tree shaders
    // the whole approach lead time instead of starting them on the return tick.
    const bool FromCourt=!WalkIn && (FastStart || Capturing) && !Hall && !Gallery &&
        !Depth() && JinCiGarden::Variant().Yingcui;
    if (!Testing && ((WalkIn && !Capturing) || FromCourt) && IsValid(Garden) && IsValid(NotesActor))
        Garden->PrepareGateMaterials(NotesActor->CypressMesh(),!FromCourt && !FixedView && !FastStart);
    if (!Testing && FromCourt && JinCiGarden::Variant().Yinchi)
        if (auto* Mode=GetWorld()->GetAuthGameMode<AJinCiMode>()) Mode->PrepareApproachFinishes();
    // Standalone frame zero can capture the sky before the first pawn tick.
    // Give completed assets one normal, time-limited update before that capture.
    // Never wait for unfinished jobs or override UE's normal recapture policy.
    static FDelegateHandle FirstFrame;
    // Direct courtyard starts have a different sun and fog from the gate.
    // Leave other maps, resumed interiors and ordinary level returns alone.
    const bool CourtSky=FromCourt && FastStart && !Testing && JinCiGarden::Variant().Tingguang &&
        !FParse::Param(FCommandLine::Get(),TEXT("JinCiBakeGateSky"));
    // A proof launch enters the court without FastStart. Drain completed
    // mesh callbacks here too, but leave its original lighting untouched.
    const bool DirectProof=FromCourt && Capturing && !Testing && JinCiGarden::Variant().Suigan;
    if ((WalkIn || CourtSky || DirectProof) && NewLight && !GIsEditor && FApp::CanEverRender() && !IsRunningCommandlet() &&
        GFrameCounter==0 && !FirstFrame.IsValid() && GetWorld()->GetMapName().EndsWith(TEXT("L_JinCi_Detail")) &&
        !FParse::Param(FCommandLine::Get(),TEXT("JinCiOldChuguang")))
    {
        if (WalkIn || CourtSky)
        {
            // Use the same sun, fog and fill as Pose before UE collects sky irradiance.
            Daylight.Apply(GetWorld(),true,!CourtSky,PerformanceMode,false,false,false);
            if (!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldGateSky")) &&
                !FParse::Param(FCommandLine::Get(),TEXT("JinCiBakeGateSky")))
                Daylight.TryGateSky(CourtSky);
        }
        FirstFrame=FCoreDelegates::OnBeginFrame.AddLambda([]()
        {
            FCoreDelegates::OnBeginFrame.Remove(FirstFrame);
            FirstFrame.Reset();
            if (GFrameCounter!=0 || !USkyLightComponent::HasSkyCapturesToUpdate()) return;
            const double Start=FPlatformTime::Seconds();
            const int32 Meshes=FStaticMeshCompilingManager::Get().GetNumRemainingMeshes();
            FAssetCompilingManager::Get().ProcessAsyncTasks(true);
            UE_LOG(LogTemp,Display,TEXT("JC_CHUGUANG meshes=%d remaining=%d ms=%.3f"),
                Meshes,FStaticMeshCompilingManager::Get().GetNumRemainingMeshes(),(FPlatformTime::Seconds()-Start)*1000.);
        });
    }
#endif
}

#if !UE_BUILD_SHIPPING
// First two shots share fixed poses. The third begins after the player
// has actually used both side-door prompts, then walks all the way back.
void ACourtRunner::StudyCanal(float Dt)
{
    const int Frame=TestInput++;
    auto* PC=CastChecked<APlayerController>(Controller);
    const bool Aligned=JinCiGarden::Variant().Yingui;
    auto Place=[&](FVector Center)
    {
        SetActorLocationAndRotation(Center,FRotator(0,90,0),false,nullptr,ETeleportType::TeleportPhysics);
        GetCharacterMovement()->StopMovementImmediately();
        PC->SetControlRotation(FRotator(-19,90,0));
    };
    if (Frame==0)
    {
        Progress.Phase=PondPhase::Exposed;
        Drain=Court::Duration;
        Bells[0].Clean(100); Bells[1].Clean(100);
        Sync();
        Place({1450,1655,-542});
    }
    if (Frame<120)
    {
        const double T=FMath::SmoothStep(30.,119.,double(Frame));
        PC->SetControlRotation(FRotator(-19,78+24*T,0));
    }
    if (Frame==120)
    {
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
        Place({-4200,0,505});
        ArtCamera({1900,1560,-433},{1380,2190,-537},67);
    }
    if (Frame>=240)
    {
        const int Step=Frame-240;
        if (!Step)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=true;
            PC->SetViewTarget(this);
            Place(PalaceActor->CanalEntry()+FVector(0,0,95));
        }
        if (Step==29) PC->SetControlRotation(FRotator(-16,37.5,0));
        // Turn on the bridge and follow the stair centreline back down.
        // Only the aligned gate should offer an interaction on this line.
        if (Step==187) PC->SetControlRotation(FRotator(-19,90,0));
        auto Key=[&](FKey Code,bool Press)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Code,Press ? IE_Pressed : IE_Released,Press ? 1.f : 0.f));
        };
        if (Step==8 || Step==48) Key(EKeys::E,true);
        if (Step==10 || Step==50) Key(EKeys::E,false);
        if (Step==30 || Step==77 || Step==190) Key(EKeys::W,true);
        if (Step==40 || Step==178 || Step==299) Key(EKeys::W,false);
        if (PC->WasInputKeyJustPressed(EKeys::E))
            UE_LOG(LogTemp,Display,TEXT("JC_YINGUI_USE step=%d floor=%d enter=%d leave=%d"),
                Step,Depth(),int(Nearby()==Action::SideDoor),int(Nearby()==Action::LeaveSide));
        Controls(*PC,Dt);
        if (Step==24 || Step==44 || Step==74 || Step==177 || Step==249 || Step==314)
        {
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_YINGUI_ROUTE step=%d floor=%d x=%.1f y=%.1f z=%.1f grounded=%d enter=%d leave=%d"),
                Step,Depth(),P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),
                int(Nearby()==Action::SideDoor),int(Nearby()==Action::LeaveSide));
            if (JinCiGarden::Variant().Tinggen)
                UE_LOG(LogTemp,Display,TEXT("JC_TINGGEN_CANAL step=%d goal=[%s] prompt=[%s]"),Step,*Objective(),*Prompt());
        }
        if (Step>=315)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YINGUI_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
    }
    const int Shot=Frame<120 ? 0 : Frame<240 ? 1 : 2;
    const int Offset=Frame-(Shot==0 ? 30 : Shot==1 ? 150 : 300);
    if (Offset<0 || Offset>=90) return;
    const int At=Shot*90+Offset;
    const FVector P=GetActorLocation();
    UE_LOG(LogTemp,Display,TEXT("JC_YINGUI_VIEW frame=%d shot=%d floor=%d x=%.1f y=%.1f z=%.1f yaw=%.2f"),
        At,Shot,Depth(),P.X,P.Y,P.Z,PC->GetControlRotation().Yaw);
    if (!Shot && Aligned)
        UE_LOG(LogTemp,Display,TEXT("JC_JIEYI_REST i=%d yaw=%.2f goal=[%s]"),At,PC->GetControlRotation().Yaw,*Objective());
    const FString Folder=FPaths::ProjectSavedDir()/(Aligned ? TEXT("Yingui/after") : TEXT("Yingui/before"));
    FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Yingui_%04d.png"),At),false,false);
}
#endif

void ACourtRunner::EndPlay(const EEndPlayReason::Type Reason)
{
    CloseHall();
    CloseLoft();
    CloseApproach();
    DisconnectInput();
    Daylight.Reset();
    if (auto* Stair=NorthStair.Get()) Stair->Destroy();
    FlightBoxes.Reset();
    DrawFlight.Reset();
    if (IsValid(Garden)) Garden->Destroy();
    if (IsValid(NotesActor)) NotesActor->Destroy();
    if (IsValid(Surface)) Surface->Destroy();
    if (IsValid(PalaceActor)) PalaceActor->Destroy();
    for (auto Post : CollisionPosts) if (Post.IsValid()) Post->Destroy();
    Super::EndPlay(Reason);
}

void ACourtRunner::Sync()
{
    const auto R = Routes(Progress);
    for (auto Ref : Linked)
    {
        AActor* A = Ref.Get();
        if (!A) continue;
        if (A->ActorHasTag("Water"))
        {
            const double T=FMath::Clamp(double(Drain)/Court::Duration,0.,1.);
            A->SetActorLocation(FVector(0,0,FPondWake::Surface(T)-12.));
            A->SetActorEnableCollision(false);
            // The pond is opaque. Drop submerged draw calls independently of
            // zone visibility. The bridge collision always belongs to the map.
            if (auto* Leaves=WaterLilies.Get())
            {
                const double Tide=Leaves->GetComponentLocation().Z;
                if (auto* Caps=RailCaps.Get())
                {
                    const bool Hidden=Tide>Caps->Bounds.GetBox().Max.Z;
                    if (Caps->bHiddenInGame!=Hidden)
                    {
                        Caps->SetHiddenInGame(Hidden);
#if !UE_BUILD_SHIPPING
                        UE_LOG(LogTemp,Display,TEXT("JC_LANLIAN_TIDE z=%.2f hidden=%d"),Tide,int(Hidden));
#endif
                    }
                }
                if (auto* Finish=BankFinish.Get()) Finish->SetScalarParameterValue(TEXT("Waterline"),float(Tide));
                if (auto* Finish=BridgeFinish.Get()) Finish->SetScalarParameterValue(TEXT("Waterline"),float(Tide));
                if (WetLotus && LotusBronze.IsValid()) LotusBronze->SetScalarParameterValue(TEXT("Waterline"),float(Tide));
                if (auto* Finish=DeckFilm.Get()) Finish->SetScalarParameterValue(TEXT("Waterline"),float(Tide));
                if (auto* Finish=BedFinish.Get()) Finish->SetScalarParameterValue(TEXT("Waterline"),float(Tide));
                for (auto& RefMesh:Floodable)
                    if (auto* Piece=RefMesh.Get())
                        Piece->SetHiddenInGame(Piece->Bounds.GetBox().Max.Z<Tide);
                for (auto& FlightRef:ReturnFlights)
                    if (auto* Stair=FlightRef.Get()) Stair->SetHiddenInGame(Stair->Bounds.GetBox().Max.Z<Tide);
                for (auto& PatchRef:BedWeeds)
                    if (auto* Patch=PatchRef.Get()) Patch->SetHiddenInGame(Patch->Bounds.GetBox().Max.Z<Tide);
                for (auto& RefFan:SiltFans)
                    if (auto* Fan=RefFan.Get()) Fan->SetHiddenInGame(Fan->Bounds.GetBox().Max.Z<Tide);
                for (auto& PatchRef:BankWeeds)
                    if (auto* Patch=PatchRef.Get()) Patch->SetHiddenInGame(Patch->Bounds.GetBox().Max.Z<Tide);
                if (auto* Film=CanalWater.Get())
                {
                    const bool Submerged=Tide>=-219. || Tide<=-700.;
                    if (Film->bHiddenInGame!=Submerged)
                    {
                        Film->SetHiddenInGame(Submerged);
#if !UE_BUILD_SHIPPING
                        if (Testing || Capturing || FixedView)
                            UE_LOG(LogTemp,Display,TEXT("JC_LIANBO_SHOW active=%d tide=%.2f"),int(!Submerged),Tide);
#endif
                    }
                }
                Leaves->SetHiddenInGame(Leaves->Bounds.GetBox().Max.Z<-700.);
                if (auto* Beads=Dew.Get()) Beads->SetHiddenInGame(Tide<=-665.);
                for (auto& RefStep:StairWater)
                    if (auto* Sheet=RefStep.Get())
                        Sheet->SetHiddenInGame(Tide<=0.);
                for (auto& RefStep:FarStairs)
                    if (auto* Sheet=RefStep.Get()) Sheet->SetHiddenInGame(Tide<=0.);
                if (auto* Distant=FarLilies.Get()) Distant->SetHiddenInGame(Leaves->bHiddenInGame);
#if !UE_BUILD_SHIPPING
                if ((Testing || Capturing) && (T==0.f || T==1.f))
                {
                    int32 Buried=0;
                    for (auto& RefMesh:Floodable)
                        if (RefMesh.IsValid() && RefMesh->bHiddenInGame) ++Buried;
                    if (!SiltFans.IsEmpty())
                    {
                        int Hidden=0;
                        for (const auto& Fan:SiltFans)
                            if (Fan.IsValid() && Fan->bHiddenInGame) ++Hidden;
                        UE_LOG(LogTemp,Display,TEXT("JC_TINGGEN_TIDE z=%.2f hidden=%d"),Tide,Hidden);
                    }
                    UE_LOG(LogTemp,Display,TEXT("JC_POND tide=%.2f submerged=%d lilies=%d"),
                        Tide,Buried,Leaves->bHiddenInGame ? 0 : 1);
                }
#endif
            }
            continue;
        }
        const bool IsVent = A->ActorHasTag("Vent");
        const bool Show = IsVent ? R.UpperVent : A->ActorHasTag("Door") ? !R.MainGate :
                          Mingliang::Deployed(Progress,HoldCrossing);
        A->SetActorHiddenInGame(!Show);
        A->SetActorEnableCollision(Show && !IsVent);
    }
    RefreshCrossTimber();
    RefreshWheel();
}

void ACourtRunner::RefreshWheel()
{
    auto* Wheel=WheelMarks.Get();
    if (!Wheel) return;
    const bool CourtOpen=!WalkIn && !Hall && !Gallery && !Depth();
    const bool Show=CourtOpen && Progress.Phase!=PondPhase::Flooded;
    if (auto* Seal=SouthSeal.Get())
    {
        if (Seal->IsVisible()!=CourtOpen) Seal->SetVisibility(CourtOpen);
        // Only the raised bridge points north. After drainage leave the casting dark.
        for (int I=1;I<=2;++I)
        {
            const bool Active=I==1 ? Progress.Phase==PondPhase::Flooded : Progress.Phase==PondPhase::CrossingOpen;
            if (Seal->IsMeshSectionVisible(I)!=Active) Seal->SetMeshSectionVisible(I,Active);
        }
    }
    if (auto* Face=WinchFace.Get())
    {
        const auto Tide=Luochao::At(Drain/Court::Duration);
        const auto Turn=FRotator(0.,Tide.Drop*315.,0.);
        if (!Wheel->GetComponentRotation().Equals(Turn,.001))
        {
            Wheel->SetWorldRotation(Turn);
            Face->SetWorldRotation(Turn);
        }
        if (Face->IsVisible()!=CourtOpen) Face->SetVisibility(CourtOpen);
        const bool Visible=Show && Tide.Foam && Progress.Phase==PondPhase::Draining;
        auto Crest=[&](UProceduralMeshComponent* Foam,double Scale)
        {
            if (!Foam) return;
            if (Visible && FMath::Abs(Foam->GetComponentLocation().Z-Tide.Level)>.001)
                Foam->SetWorldTransform(FTransform(FQuat::Identity,FVector(0.,0.,Tide.Level),FVector(Scale,Scale,1.)));
            if (Foam->IsVisible()!=Visible) Foam->SetVisibility(Visible);
        };
        Crest(EbbLines.Get(),Tide.Scale);
        Crest(ReturnFoam.Get(),Tide.Scale-.034*Tide.Drop);
        if (auto* Bank=SouthReeds.Get())
        {
            if (Bank->IsVisible()!=CourtOpen) Bank->SetVisibility(CourtOpen);
            if (bool(Bank->CastShadow)==PerformanceMode) Bank->SetCastShadow(!PerformanceMode);
        }
    }
    for (int I=0;I<2;++I)
    {
        const bool Ready=Show && (Bells[I].Cleared() || Progress.Phase!=PondPhase::CrossingOpen);
        if (Wheel->IsMeshSectionVisible(I)!=Ready) Wheel->SetMeshSectionVisible(I,Ready);
    }
}

void ACourtRunner::RefreshCrossTimber()
{
    if (auto* Timber=CrossTimber.Get())
    {
        const bool Show=!WalkIn && !Hall && !Gallery && !Depth() && Mingliang::Deployed(Progress,HoldCrossing);
        if (Timber->IsVisible()!=Show)
        {
            Timber->SetVisibility(Show);
#if !UE_BUILD_SHIPPING
            if (Testing || Capturing)
                UE_LOG(LogTemp,Display,TEXT("JC_MINGLIANG_SHOW visible=%d phase=%d held=%d"),
                    int(Show),int(Progress.Phase),int(HoldCrossing));
#endif
        }
    }
}

void ACourtRunner::ReturnToStart(bool Reset)
{
    MissedGap=false;
    EastLockTarget=-1;
    CloseHall();
    CloseLoft();
    CloseApproach();
    ShowPages=ContinueMenu=AskRestart=false;
    if (Reset)
    {
        ElapsedPlay=0;
        BookGeneration=0;
        LotusRest=false;
        SelectedPage=-1;
        Intro=Prologue{};
        Crown=Canopy{};
        Boss=Record=Sanctum{};
        Progress = {};
        Bells[0]={};
        Bells[1]={};
        Puzzle={};
        Below=Undercurrent{};
        Sluice=Equipped=Cloak=false;
        Watch=GateWatch{};
        GalleryFlow=0;
        LastMark=0; SaveFailed=false; NextSave=0;
        Turning=0;
        HoldCrossing=false;
        Drain = 0;
        Won = false;
        Sync();
    }
    HeadReset=0;
    Riding=0; RideTime=0;
    Hoist.Calling=0;
    if (Reset) Hoist.Upper=false;
    PillarStart=-1.f;
    Passage=0;
    PendingDrop=-1;
    PlungeArmed=LeverHeld=Pulse=false;
    Below.Step(0,{});
    Flush=false;
    Watch.Reset();
    Spirit={};
    Spirit.Invulnerable=1;
    for (int I=0;I<2;++I)
    {
        Bells[I].ResetEncounter();
        if (Reset || !Bells[I].Cleared()) Seals[I]={};
        else Seals[I].Falling=0;
    }
    ExposedBells=0;
    WaveGap=FlashFor=MessageFor=0;
    Locked=-1;
    Reading=Quiet=Measuring=false;
    CupMenu={};
    ChimeStrike.Cancel();
    TakingWind=false;
    InGust = false;
    UpdateWaterContact(0,false);
    UpdateSilt(0,false);
    GetCharacterMovement()->StopMovementImmediately();
    const bool Mid = Progress.Phase==PondPhase::CrossingOpen;
    const bool Centre=LotusRest && Progress.Phase==PondPhase::Exposed;
    const FVector Home=Centre ? FVector(0,0,LotusRelief.IsValid() ? 110. : 96.) : FVector(-4200,0,520);
    SetActorLocationAndRotation(Mid ? Court::South+FVector(0,0,100) : Home,
        FRotator(0,Mid ? 90 : 0,0),false,nullptr,ETeleportType::TeleportPhysics);
    Controller->SetControlRotation(FRotator(-14,Mid ? 90 : 0,0));
    UE_LOG(LogTemp,Display,TEXT("JC_RETURN phase=%d"),int32(Progress.Phase));
}

ACourtRunner::Action ACourtRunner::Nearby() const
{
    if (Hall || Riding || InGust || !Spirit.Ready() || Reading || Measuring || Passage>0) return Action::None;
    if (WalkIn)
    {
        if (NearPage()>=0) return Action::Rubbing;
        if (WalkIn->NearMeasures(GetActorLocation()) && GetCharacterMovement()->IsMovingOnGround())
            return Action::Measure;
        return GetCharacterMovement()->IsMovingOnGround() &&
            FVector::Dist(GetActorLocation(),River::Exit+FVector(0,0,90))<River::EntryRadius ? Action::ToCourt : Action::None;
    }
    if (Gallery)
    {
        const auto I=LoftInput();
        if (!I.Grounded) return Action::None;
        if (Crown.NearBird(I)>=0) return Action::QuietBird;
        if (Crown.NearKnot(I)>=0) return Action::Unknot;
        if ((!Crown.Won() || WeightTime>=1.2f) && FVector::Dist2D(GetActorLocation(),FVector(1800,3950,0))<=182)
            return Action::LeaveGallery;
        return Action::None;
    }
    if (Routes(Progress).Underground)
    {
        auto Choice=DeepAction();
        if (Choice!=Action::None) return Choice;
    }
    if (!GetCharacterMovement()->IsMovingOnGround()) return Action::None;
    if (QuietBell()>=0) return Action::Unbind;
    if (WoodCandidate()>=0) return Action::Wood;
    const FVector Feet = GetActorLocation()-FVector(0,0,90);
    auto Near = [Feet](FVector At) { return FVector::Dist2D(Feet,At)<240 && FMath::Abs(Feet.Z-At.Z)<120; };
    if (NearPage()>=0) return Action::Rubbing;
    if (Near(River::Return)) return Action::ToWalk;
    if (Near(Court::Wind)) return Action::Lift;
    if (DrawFlight.IsValid() && CrossTimber.IsValid() && Progress.Phase==PondPhase::CrossingOpen &&
        Diaojie::CanReturn(Feet.X,Feet.Y,Feet.Z)) return Action::BridgeLeap;
    if (Near(Court::South) && Progress.Phase==PondPhase::Flooded) return Action::Switch;
    if (Near(Court::North) && Progress.Phase==PondPhase::CrossingOpen && !Remaining()) return Action::Lower;
    if (Routes(Progress).MainGate)
    {
        if (ReturnWind.IsValid() && !Pad.UsingPad && !HoldCrossing && !Depth() &&
            FMath::Abs(Feet.Z-Court::ReturnEye.Z)<45. && FVector::DistSquared2D(Feet,Court::ReturnEye)<=155.*155.)
            return Action::ReturnFlight;
        if (Near(Court::Vent)) return Action::Up;
        const auto Gate=GateAction();
        if (Gate!=Action::None) return Gate;
        if (!Puzzle.Aligned() && NearHead()>=0 && Turning<=0) return Action::Rotate;
        if (Near(Court::Pillar) && !Progress.PillarReady) return Crown.Won() ? Action::Pillar : Action::Gallery;
        if (Near(Court::Altar)) return Action::Enter;
    }
    return Action::None;
}

void ACourtRunner::Gust(FVector Dest, float Seconds)
{
    FVector VelocityNeeded = (Dest+FVector(0,0,100)-GetActorLocation())/Seconds;
    VelocityNeeded.Z -= GetCharacterMovement()->GetGravityZ()*Seconds*.5;
    InGust = true;
#if !UE_BUILD_SHIPPING
    if (Testing || Capturing)
        UE_LOG(LogTemp,Display,TEXT("JC_FENGSUI_USE upper=%d seconds=%.2f signs=%d"),
               int(Dest.Z>1000),Seconds,WindSigns.Num());
#endif
    Locked=-1;
    Controller->SetControlRotation(FRotator(-16,VelocityNeeded.Rotation().Yaw,0));
    LaunchCharacter(VelocityNeeded,true,true);
}

void ACourtRunner::Landed(const FHitResult& Hit)
{
    Super::Landed(Hit);
    if (PendingDrop>=0)
    {
        const int Id=PendingDrop;
        PendingDrop=-1;
        if (Depth()==Palace::Zone(Id) && FVector::Dist2D(GetActorLocation(),FocusPoint(Id+2))<300 &&
            Below.Air(Id))
        {
            FlashFor=.36f;
            EffectLocation=FocusPoint(Id+2);
            Flash(Id==4 ? TEXT("落印解缚  ·  警钟已静") : TEXT("巨鲵归静  ·  去池心后方取铜楔"),2);
            Sound(Cue::Clear,GetActorLocation());
            UE_LOG(LogTemp,Display,TEXT("JC_PLUNGE foe=%d"),Id);
        }
        else Flash(TEXT("印记已移开  ·  可返回高台再试"));
    }
    PlungeArmed=false;
    Pulse=Passage<=0 && (Depth()>0 || (Routes(Progress).MainGate && !Gallery && !Hall));
    if (InGust)
    {
        InGust = false;
        GetCharacterMovement()->StopMovementImmediately();
        const bool OnCrossing=DrawFlight.IsValid() && Progress.Phase==PondPhase::CrossingOpen &&
            FVector::DistSquared2D(GetActorLocation(),FVector(300.,2330.,0.))<100.*100.;
        Controller->SetControlRotation(OnCrossing ? FRotator(-16,90,0) :
            TakingWind ? FRotator(-19,-90,0) : FRotator(-10,0,0));
        TakingWind=false;
    }
}

void ACourtRunner::Use()
{
    const Action Act = Nearby();
    if (Act==Action::None && WaitingOnWind())
    {
        // Do not carry an early key press through the change of water phase.
        const float RemainingTime=Court::Duration-Drain;
        if (RemainingTime>.12f) Flash(TEXT("风尚未起  ·  退尽后再按 E"),FMath::Min(.8f,RemainingTime));
        return;
    }
    if (Act==Action::None && WheelMarks.IsValid() && !Pad.UsingPad && Progress.Phase==PondPhase::CrossingOpen &&
        Remaining() && !Hall && !Gallery && !WalkIn && Spirit.Ready() && GetCharacterMovement()->IsMovingOnGround() &&
        FVector::Dist2D(GetActorLocation(),Court::North)<240. && FMath::Abs(GetActorLocation().Z-990.)<120.)
    {
        const bool Sneaking=Quiet && JinCiGarden::Variant().Liangcai;
        Flash(FString::Printf(TEXT("绞盘锁定  ·  阵卫尚缚 %d/2"),Remaining()),Sneaking ? .55f : 1.15f);
        return;
    }
    switch (Act)
    {
    case Action::Rubbing: CollectPage(); return;
    case Action::Measure:
        if (auto* PC=Cast<APlayerController>(Controller); PC && PC->IsInputKeyDown(EKeys::E))
            WalkIn->Watch.Press();
        if (WalkIn->StartMeasure())
        {
            Sound(Cue::Splash,GetActorLocation(),.65f);
            UE_LOG(LogTemp,Display,TEXT("JC_LIANGQUAN_START large=%d"),WalkIn->Measure().Start);
        }
        return;
    case Action::ToCourt:
        CloseApproach();
        Pass(River::Home,0,Progress.Phase!=PondPhase::Flooded ? TEXT("献殿  ·  重返鱼沼") :
             SilkGuide.IsValid() ? TEXT("献殿  ·  循青带出门，向左乘风") : TEXT("献殿  ·  沿左侧青色风场登廊"));
        return;
    case Action::ToWalk: OpenApproach(true); return;
    case Action::Lift:
        // The old landing was only two centimetres inside the continuation.
        // Target the centre of its 680 cm width; keep the existing flight.
        Gust({-3300,JinCiGarden::Variant().Langbai && !Pad.UsingPad ? Guosun::Centre : -3150.,900},2.25f);
        break;
    case Action::Switch:
        Apply(Progress,PondAction::SouthMechanism);
        Controller->SetControlRotation(FRotator(-12,90,0));
        break;
    case Action::Lower:
        Apply(Progress,PondAction::NorthWinch);
        Controller->SetControlRotation(FRotator(-24,-90,0));
        break;
    case Action::BridgeLeap:
        Gust({300.,2330.,900.},Diaojie::FlightTime);
        break;
    case Action::ReturnFlight:
        TakingWind=true;
        Gust(Court::ReturnFoot,1.86f);
        Controller->SetControlRotation(FRotator(-29,-90,0));
        break;
    case Action::Up: Gust({2200,2350,1400},2.65f); break;
    case Action::Wood:
    {
        const int I=WoodCandidate();
        if (I<0) break;
        Seals[I].Armed=true;
        ExposedBells&=~(1<<I);
        Sound(Cue::Chime,Court::Guardian[I],.42f);
        Flash(TEXT("木封已解  ·  等阵卫重踏"),.85f);
        UE_LOG(LogTemp,Display,TEXT("JC_XIUMU_ARM id=%d left=%.3f remaining=%d"),I,Bells[I].Warning,Remaining());
        break;
    }
    case Action::Unbind:
        Bells[QuietBell()].Clean(100);
        Flash(TEXT("铜铃归静  ·  已解缚"));
        break;
    case Action::Rotate:
        TurningIndex=NearHead();
        if (Puzzle.Turn(TurningIndex))
        {
            Sound(Cue::Chime,Court::Columns[TurningIndex],.44f);
            Turning=.28f;
            if (Puzzle.Aligned()) Flash(TEXT("四首归流  ·  从中央下行"),2);
        }
        break;
    case Action::Cups: Locked=-1; CupMenu={}; Measuring=true; GetCharacterMovement()->StopMovementImmediately(); break;
    case Action::Wedge:
        if (Below.Won() && Apply(Progress,PondAction::CollectWedge))
        {
            Equipped=Cloak=true;
            Flash(TEXT("取得铜楔与黑鳞蓑衣  ·  前往回程台"),2);
            UE_LOG(LogTemp,Display,TEXT("JC_REWARD wedge and cloak"));
        }
        break;
    case Action::Latch:
        Sluice=true;
        Sound(Cue::Wheel,GetActorLocation());
        Flash(TEXT("侧闸已开  ·  沿白阶旁窄道去正门水钮"),2.5f);
        UE_LOG(LogTemp,Display,TEXT("JC_SLUICE opened"));
        return;
    case Action::WaitFlow: return;
    case Action::FlushTile: Flush=true; return;
    case Action::Unseal:
    {
        const auto I=GateSense();
        const int Id=Watch.NearGuard(I);
        if (Watch.Unbind(Id,I))
        {
            Flash(TEXT("桥头阵卫  ·  已解缚"));
            Sound(Cue::Clear,FocusPoint(Id+14));
        }
        return;
    }
    case Action::Gallery: OpenLoft(); return;
    case Action::LeaveGallery:
        CloseLoft();
        BackFromLoft=JinCiGarden::Variant().Taibai && !Crown.Won();
        Pass(Court::Pillar-FVector(123,0,0),0,Crown.Won() ? TEXT("东侧设柱台  ·  按 E 布柱") : TEXT("离开梁廊  ·  未解的三索复位"));
        return;
    case Action::QuietBird:
    {
        const auto I=LoftInput();
        const int Id=Crown.NearBird(I);
        if (Crown.Unbind(Id,I))
        {
            Sound(Cue::Clear,FocusPoint(Id+8));
            Flash(TEXT("羽人  ·  解缚"));
            UE_LOG(LogTemp,Display,TEXT("JC_FEATHER quiet=%d"),Id);
        }
        return;
    }
    case Action::Unknot: return; // Advancing the hold uses the continuously sampled key.
    case Action::Pillar:
        if (!Apply(Progress,PondAction::ArmPillar)) return;
        if (PillarSeal.IsValid())
        {
            PillarStart=Time;
            Sound(Cue::Clear,Court::Pillar);
        }
        Flash(TEXT("主柱就绪  ·  回桥入殿"));
        break;
    case Action::Enter: ConfirmHall(); return;
    default: if (!DeepUse(Act)) return;
    }
    Sync();
    UE_LOG(LogTemp,Display,TEXT("JC_USE action=%d phase=%d pos=%s"), int32(Act),int32(Progress.Phase),*GetActorLocation().ToString());
}

FString ACourtRunner::Prompt(bool* CanUnbind) const
{
    if (CanUnbind) *CanUnbind=false;
    if (InGust && Wet<=0 && !Pad.UsingPad && JumpTrim.IsValid()) return {};
    if (Wet>0)
    {
        const float Left=FMath::Max(0.f,3.f-Wet);
        if (Pad.UsingPad || !Controller || !JinCiGarden::Variant().Feimo)
            return FString::Printf(TEXT("深水  ·  %.1f s"),Left);
        const FVector At=GetActorLocation();
        const float Seconds=FMath::CeilToFloat(Left*10.f-.0001f)*.1f;
        const int Id=JinCi::Feimo::Exit(At.X,At.Y,At.Z,Controller->GetControlRotation().Yaw,Wet);
        static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
            TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
        if (Id<0) return FString::Printf(TEXT("深水 %.1f s  ·  R 返回安全处"),Seconds);
        if (JinCiGarden::Variant().Fenshui)
        {
            const int Distance=FFenshui::Decimetres(At.X,Controller->GetControlRotation().Yaw,Id);
            if (Distance>0)
                return FString::Printf(TEXT("深水 %.1f s  ·  按住 %s 返阶  %.1f m"),Seconds,Keys[Id],Distance*.1);
        }
        return FString::Printf(TEXT("深水 %.1f s  ·  按住 %s 返阶"),Seconds,Keys[Id]);
    }
    if (Gallery && WindSeconds>0 && JinCiGarden::Variant().Liangyin && !Pad.UsingPad &&
        Spirit.Motion!=MoveKind::Dodge && Passage<=0)
    {
        const auto Risk=Liangyin::Read(WindSeconds,Spirit.Ready(),Spirit.Breath);
        if (Risk==Liangyin::Alert::Move) return TEXT("风痕  ·  离开红线");
        if (Risk==Liangyin::Alert::Dodge) return TEXT("Shift  立即闪避");
        if (Risk==Liangyin::Alert::Locked) return TEXT("风痕锁定  ·  预备 Shift");
        return FString::Printf(TEXT("风痕 %.1f 秒  ·  预备 Shift"),WindSeconds);
    }
    switch (Nearby())
    {
    case Action::FirstDown: return TEXT("E    下至 B2 引泉回廊");
    case Action::FirstUp: return TEXT("E    返回 B1 镇水前殿");
    case Action::SecondDown: return TEXT("E    下至 B3 听水潭");
    case Action::SecondUp: return Below.Won() ? TEXT("E    回到引泉回廊") : TEXT("E    撤回 B2 · 重置本潭");
    case Action::Pump:
        if (Below.Hold>0)
            return FString::Printf(TEXT("按住 E    %s    %d%%"),Below.Level==0 ? TEXT("西轮") : TEXT("东轮"),
                FMath::Clamp(FMath::FloorToInt(Below.Hold*100.f),0,99));
        return Below.Level==0 ? TEXT("长按 E 1 秒    启动西轮") : TEXT("长按 E 1 秒    启动东轮");
    case Action::Raise:
        if (!Hoist.CanBoard(false)) return TEXT("E    召回回程台到潭底");
        return Progress.HasWedge ? TEXT("E    升至殿前桥面") : TEXT("E    先上桥  ·  铜楔可回来取");
    case Action::Descend:
        if (!Hoist.CanBoard(true)) return TEXT("E    召回回程台到桥面");
        return Progress.HasWedge ? TEXT("E    乘回程台到潭底") : TEXT("E    回听水潭取铜楔");
    case Action::SideDoor: return TEXT("E    侧洞进入镇水前殿");
    case Action::LeaveSide: return TEXT("E    返回桥下侧洞");
    case Action::Plunge: return TEXT("E    空中落印");
    case Action::ResetHeads:
        return HeadReset>0 ? TEXT("E    确认复位四首    /    Esc    取消") : TEXT("E    复位四首");
    case Action::Rotate:
    {
        const int I=NearHead();
        return FString::Printf(TEXT("E    转动%s柱    /    朝%s"), Court::Side[I], Court::Facing[Puzzle.Faces[I]]);
    }
    case Action::Wood:
        return WoodCandidate()==0 ? TEXT("E    解开木封  ·  东卫") : TEXT("E    解开木封  ·  西卫");
    case Action::Unbind:
        if (CanUnbind) *CanUnbind=true;
        return TEXT("E    解开阵卫封结");
    case Action::Cups: return TEXT("E    双杯引水");
    case Action::ToWalk: return TEXT("E    回访水镜台与两院");
    case Action::ToCourt: return TEXT("E    进入献殿");
    case Action::Measure:
    {
        const auto& Cups=WalkIn->Measure();
        if (WalkIn->Watch.Blend>.95 && WalkIn->Watch.Armed)
            return FString::Printf(TEXT("大杯 %.1f    小杯 %.1f    松开 E 返回"),Cups.Large,Cups.Small);
        if (Cups.Busy) return FString::Printf(TEXT("引泉中    大杯 %.1f / 5    小杯 %.1f / 3"),Cups.Large,Cups.Small);
        return Cups.Played ? TEXT("E    换个水量再试    ·    按住俯看") : TEXT("E    试引泉水    ·    按住俯看");
    }
    case Action::Rubbing:
    {
        const int Id=NearPage();
        if (Id==0 && WalkIn && WalkIn->HasRuler() && !Pad.UsingPad)
        {
            if (WalkIn->Ruler.Lens.Armed && WalkIn->Ruler.Lens.Blend>.90)
                return WalkIn->Ruler.Clean ? TEXT("仅余一道墨线  ·  松开 E 返回") : TEXT("墨线上行一格  ·  松开 E 返回");
            return Intro.Has(0) ? TEXT("E 回看  ·  按住 E 观尺") : TEXT("E 拓印山门渠尺  ·  按住观尺");
        }
        return Id<0 ? FString{} : FString::Printf(TEXT("E    %s  ·  %s"),Intro.Has(Id) ? TEXT("回看") : TEXT("拓印"),River::Titles[Id]);
    }
    case Action::Lift: return TEXT("E    乘风上廊");
    case Action::Switch: return TEXT("E    开启南侧机关");
    case Action::Lower: return TEXT("E    转动绞盘");
    case Action::BridgeLeap: return TEXT("E    借风跃回木桥");
    case Action::ReturnFlight: return TEXT("E    顺风落至飞梁");
    case Action::Up:
        if (Crown.Won() && !Progress.PillarReady && !Won) return TEXT("E    乘风回设柱台  ·  补布主柱");
        return TEXT("E    乘风登上三层");
    case Action::Wedge: return TEXT("E    取镇水铜楔");
    case Action::Latch: return TEXT("E    开启正门侧闸");
    case Action::WaitFlow: return FString::Printf(TEXT("余水回流    %.1f 秒"),Watch.Cooldown);
    case Action::FlushTile: return Watch.OnTile() ? TEXT("E    引流净化渊将") : TEXT("等渊将走到石板上");
    case Action::Unseal: return TEXT("E    解开桥头封结");
    case Action::Gallery: return TEXT("E    入梁廊  ·  寻三索");
    case Action::LeaveGallery: return Crown.Won() ? TEXT("E    回东侧设柱台") : TEXT("E    撤回平台  ·  三索复位");
    case Action::QuietBird: return TEXT("E    解开羽人背结");
    case Action::Unknot: return TEXT("站定长按 E    解开悬索");
    case Action::Pillar: return TEXT("E    布置盘龙柱");
    case Action::Enter:
        if (Won) return TEXT("E    回望莲座  ·  独立重演");
        if (Crown.Won() && !Progress.PillarReady) return TEXT("E    入殿  ·  未布柱，可从北风眼返回");
        return TEXT("E    进入圣母殿");
    default:
        if (JinCiGarden::Variant().Yinpu && !Pad.UsingPad && Controller &&
            !WaterContact.Wading && (Progress.Phase==PondPhase::Flooded ||
                (JinCiGarden::Variant().Genxi && Progress.Phase==PondPhase::CrossingOpen)))
        {
            const auto P=GetActorLocation(),V=GetVelocity();
            // The warning band also covers the dry spur to the wind eye.
            // Keep the warning on an actual approach, including backpedalling.
            const auto Yaw=Controller->GetControlRotation().Yaw;
            const bool OnFoot=!Shoes.Returning && GetCharacterMovement()->IsMovingOnGround();
            static const TCHAR* Bearing[]={TEXT("前方"),TEXT("右前方"),TEXT("右侧"),TEXT("右后方"),
                TEXT("后方"),TEXT("左后方"),TEXT("左侧"),TEXT("左前方")};
            auto RetreatKey=[](int Toward)
            {
                static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
                    TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
                return FString::Printf(TEXT("%s深水  ·  按 %s 远离水边  ·  入水限 3 秒"),
                    Bearing[Toward],Keys[(Toward+4)%8]);
            };
            if (JinCiGarden::Variant().Tairang && OnFoot && !WaterContact.Immersed)
            {
                auto Cue=!WaterContact.Warning ?
                    (JinCiGarden::Variant().Beidun ? Xiyin::InnerRim(P.X,P.Y,P.Z,V.X,V.Y,Yaw,JinCiGarden::Variant().Beipu) : Xiyin::CornerWarning{}) :
                    Xiyin::PoolCorner(P.X,P.Y,P.Z,V.X,V.Y,Yaw,JinCiGarden::Variant().Jiaodun,
                        JinCiGarden::Variant().Donggen,JinCiGarden::Variant().Beipu);
                if (Cue.Side<0 && JinCiGarden::Variant().Xidun)
                    Cue=Xiyin::WestLip(P.X,P.Y,P.Z,V.X,Yaw);
                if (Cue.Side<0 && JinCiGarden::Variant().Biwen && Progress.Phase==PondPhase::Flooded)
                    Cue=Xiyin::StairLip(P.X,P.Y,P.Z,V.X,Yaw);
                if (Cue.Side>=0)
                    return Cue.Retreat ? RetreatKey(Cue.Side) :
                        FString::Printf(TEXT("%s深水  ·  入水后 3 秒内离开"),Bearing[Cue.Side]);
            }
            // The south-east bend faces west after passing the cypress.
            // Exclude the corner and the submerged stairs in the middle.
            if (WaterContact.Warning && JinCiGarden::Variant().Genzuo && OnFoot && P.X>=3000. && P.X<=3400. &&
                P.Y>=-2900. && P.Y<=-900. && P.Z>=210. && P.Z<=310.)
            {
                const int Toward=Guosun::Direction(-1.,0.,Yaw);
                if (V.X<=-60. || (P.X<=3120. && V.X<=0.))
                {
                    return RetreatKey(Toward);
                }
                return FString::Printf(TEXT("%s深水  ·  入水后 3 秒内离开"),Bearing[Toward]);
            }
            // Opening the crossing leaves the pond full. Keep the south
            // warning on both high-water phases, clear of stairs and corners.
            if (WaterContact.Warning && JinCiGarden::Variant().Suigan && OnFoot && P.Y<=-3000. && P.Y>=-3400. &&
                FMath::Abs(P.X)>600. && FMath::Abs(P.X)<2900. && P.Z>=210. && P.Z<=310.)
            {
                const int Toward=Guosun::Direction(0.,1.,Yaw);
                // This stretch has a straight east-west edge. Lateral speed
                // does not make an oblique approach to deep water safer.
                // Keep the key visible when the player stops and rotates at
                // the lip. Let the ordinary warning take over on retreat.
                const bool AtEdge=JinCiGarden::Variant().Nanlan && P.Y>=-3120. && V.Y>=0.;
                if (AtEdge || (V.Y>=60. && (JinCiGarden::Variant().Qiangyin || V.Y>=FMath::Abs(V.X))))
                {
                    return RetreatKey(Toward);
                }
                return FString::Printf(TEXT("%s深水  ·  入水后 3 秒内离开"),Bearing[Toward]);
            }
            if (WaterContact.Warning && Progress.Phase==PondPhase::Flooded && (Yinpu::FollowingBank(P.X,P.Y,V.X,V.Y,Yaw) ||
                (JinCiGarden::Variant().Xiyin && Xiyin::BesideWater(P.X,
                    Xiyin::BankStation(P.Y,JinCiGarden::Variant().Qibo),V.X,V.Y,Yaw))))
                return {};
            if (WaterContact.Warning && Progress.Phase==PondPhase::Flooded && JinCiGarden::Variant().Wanting && OnFoot)
            {
                const double Station=Xiyin::BankStation(P.Y,JinCiGarden::Variant().Qibo);
                const int Side=Xiyin::WaterSide(P.X,Station,P.Z,Yaw);
                if (Side>=0) return FString::Printf(TEXT("%s深水  ·  入水后 3 秒内离开"),Bearing[Side]);
            }
        }
        if (Shoes.Returning && WaterContact.Warning)
        {
            if (JinCiGarden::Variant().Zhaojie && !Pad.UsingPad && !Shoes.FromDeep)
                return WaterContact.Wading ? TEXT("浅水折返  ·  沿石阶上岸") : TEXT("已回到岸上");
            return WaterContact.Wading ? TEXT("已离开深水  ·  沿石阶上岸") : TEXT("已上岸  ·  深水计时解除");
        }
        if (JinCiGarden::Variant().Zhaojie && !Pad.UsingPad && !WalkIn && !Hall && !Gallery &&
            StairWater.Num()==2 && (Progress.Phase==PondPhase::Flooded || Progress.Phase==PondPhase::CrossingOpen) &&
            GetCharacterMovement()->IsMovingOnGround())
        {
            const auto P=GetActorLocation(),V=GetVelocity();
            const int Gap=Zhaojie::Approach(P.X,P.Y,P.Z,V.X,V.Y,WaterContact.Warning);
            if (Gap>=0)
            {
                const TCHAR* Tip=Quiet || WaterContact.Wading ? TEXT("限 3 秒") : TEXT("限 3 秒  ·  Ctrl 缓行");
                static const TCHAR* Sides[]={TEXT("前方"),TEXT("右前方"),TEXT("右侧"),TEXT("右后方"),
                    TEXT("后方"),TEXT("左后方"),TEXT("左侧"),TEXT("左前方")};
                const int Side=JinCiGarden::Variant().Jierong && Controller ?
                    Zhaojie::Bearing(P.X,Controller->GetControlRotation().Yaw) : 0;
                if (!Gap) return FString::Printf(TEXT("%s深水 <0.1 m  ·  %s"),Sides[Side],Tip);
                return FString::Printf(TEXT("%s深水 %.1f m  ·  %s"),Sides[Side],Gap*.1,Tip);
            }
        }
        return WaterContact.Warning ? TEXT("前方深水  ·  入水后 3 秒内离开") : FString{};
    }
}

FVector ACourtRunner::Target() const
{
    switch (Progress.Phase)
    {
    case PondPhase::Flooded: return GetActorLocation().Z>800 ? Court::South : Court::Wind;
    case PondPhase::CrossingOpen: return Court::North;
    default: return Court::Altar;
    }
}

UPrimitiveComponent* ACourtRunner::MakeReeds(const FProcMeshSection& S,UMaterialInterface* Leaf,float Distance,
    FProcMeshSection* Reduced)
{
    auto* Patch=NewObject<UProceduralMeshComponent>(this);
    Patch->SetupAttachment(RootComponent);
    Patch->SetAbsolute(true,true,true);
    Patch->SetWorldLocation(FVector::ZeroVector);
    Patch->SetMobility(EComponentMobility::Movable);
    Patch->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Patch->SetCanEverAffectNavigation(false);
    Patch->SetGenerateOverlapEvents(false);
    Patch->SetReceivesDecals(false);
    Patch->SetAffectDistanceFieldLighting(false);
    Patch->SetCastShadow(!PerformanceMode);
    Patch->SetCullDistance(Distance);
    Patch->SetBoundsScale(1.07f);
    Patch->SetMaterial(0,Leaf);
    Patch->SetProcMeshSection(0,S);
    if (Reduced && !Reduced->ProcIndexBuffer.IsEmpty() && Reduced->ProcIndexBuffer.Num()<S.ProcIndexBuffer.Num())
    {
        Reduced->bSectionVisible=false;
        Reduced->SectionLocalBox=S.SectionLocalBox;
        Patch->SetMaterial(1,Leaf);
        Patch->SetProcMeshSection(1,*Reduced);
#if !UE_BUILD_SHIPPING
        TArray<FVector> Anchors;
        for (const auto& V:S.ProcVertexBuffer)
            if (V.UV0.X==2.5 && (V.UV0.Y==1. || V.UV0.Y==0.)) Anchors.Add(V.Position);
        int I=0,Errors=0;
        for (const auto& V:Reduced->ProcVertexBuffer)
        {
            if (V.Position.ContainsNaN() || V.Normal.ContainsNaN()) ++Errors;
            if (V.UV0.X==2.5 && (V.UV0.Y==1. || V.UV0.Y==0.))
            {
                if (!Anchors.IsValidIndex(I) || !V.Position.Equals(Anchors[I],.001)) ++Errors;
                ++I;
            }
        }
        UE_LOG(LogTemp,Display,TEXT("JC_LINYING patch=%d far=%d anchors=%d invalid=%d collision=%d"),
            S.ProcIndexBuffer.Num()/3,Reduced->ProcIndexBuffer.Num()/3,I,Errors+FMath::Abs(I-Anchors.Num()),
            int(Patch->GetCollisionEnabled()));
#endif
    }
    Patch->RegisterComponent();
    return Patch;
}

void ACourtRunner::InstallTinggen()
{
    auto* Leaf=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yeju/M_YejuLeaf.M_YejuLeaf"));
    if (!Leaf) return;
    for (int Q=0;Q<4;++Q)
    {
        FProcMeshSection S;
        JinCiGarden::MakeTinggen(S,Q);
        FProcMeshSection Far;
        if (JinCiGarden::Variant().Linying) JinCiGarden::MakeTinggen(Far,Q,true);
#if !UE_BUILD_SHIPPING
        if (JinCiGarden::Variant().Liying)
        {
            auto Crowns=[](const FProcMeshSection& Mesh)
            {
                TArray<FVector> Result;
                for (const auto& V:Mesh.ProcVertexBuffer)
                    if (V.UV0.X==-2. && V.Normal.Z==1.) Result.Add(V.Position);
                return Result;
            };
            const auto Close=Crowns(S),Distant=Crowns(Far);
            int Invalid=FMath::Abs(Close.Num()-Distant.Num());
            for (int I=0;I<FMath::Min(Close.Num(),Distant.Num());++I)
                if (!Close[I].Equals(Distant[I],.001)) ++Invalid;
            UE_LOG(LogTemp,Display,TEXT("JC_LIYING_STONE q=%d near=%d far=%d invalid=%d"),Q,Close.Num(),Distant.Num(),Invalid);
        }
#endif
        auto* Fan=MakeReeds(S,Leaf,3850.f,&Far);
        Fan->SetHiddenInGame(true);
        SiltFans.Add(Fan);
#if !UE_BUILD_SHIPPING
        int Bad=0;
        double Gap=9999.;
        for (const auto& V:S.ProcVertexBuffer)
        {
            const auto P=V.Position;
            Gap=FMath::Min(Gap,FVector::Dist2D(P,River::Pages[3]));
            if (P.ContainsNaN() || V.Normal.ContainsNaN() || P.Z< -704. || P.Z> -580. ||
                FMath::Abs(P.X)>3000. || FMath::Abs(P.Y)>3000. ||
                FMath::Abs(FMath::Abs(P.X)-1450.)<235.) ++Bad;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_TINGGEN q=%d tris=%d clearance=%.1f invalid=%d collision=%d"),
            Q,S.ProcIndexBuffer.Num()/3,Gap,Bad,int(Fan->GetCollisionEnabled()));
#endif
    }
}

void ACourtRunner::InstallYinpu()
{
    auto* Leaf=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yeju/M_YejuLeaf.M_YejuLeaf"));
    if (!Leaf || WindSigns.Num()!=2) return;
    FProcMeshSection S;
    JinCiGarden::MakeYinpu(S);
    auto* Patch=MakeReeds(S,Leaf,3100.f);
    WindGrass=Patch;
#if !UE_BUILD_SHIPPING
    int Roots=0,Tips=0,Bad=0;
    for (const auto& V:S.ProcVertexBuffer)
    {
        const auto Q=V.Position;
        if (V.UV0.X==2.5 && V.UV0.Y==1. && V.UV1.Y==0. && Q.Z<=154.) ++Roots;
        if (V.UV0.X==2.5 && V.UV0.Y==0. && V.UV1.Y>0.) ++Tips;
        if (Q.ContainsNaN() || V.Normal.ContainsNaN() || FMath::Abs(Q.Y)<359. ||
            Q.Z<130. || FVector::Dist2D(Q,Court::Wind)<130.) ++Bad;
    }
    UE_LOG(LogTemp,Display,TEXT("JC_YINPU material=%s tris=%d roots=%d tips=%d invalid=%d collision=%d"),
        *Leaf->GetName(),S.ProcIndexBuffer.Num()/3,Roots,Tips,Bad,int(Patch->GetCollisionEnabled()));
#endif
}

#if !UE_BUILD_SHIPPING
void ACourtRunner::RangzhuRoute(float Dt)
{
    static const bool QuietRun=FParse::Param(FCommandLine::Get(),TEXT("JinCiRangzhuTiming"));
    auto* PC=CastChecked<APlayerController>(Controller);
    const int Frame=TestInput++,Shot=Frame/180,Step=Frame%180,I=Step-30;
    if (Shot>=3)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_RANGZHU_END frames=450"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (!Step)
    {
        ReturnToStart(true);
        if (Shot)
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
        }
        const FVector Start=Shot==0 ? FVector(3440.,0.,249.) :
            Shot==1 ? FVector(2640.,0.,102.) : FVector(3390.,-945.,249.);
        const double Yaw=Shot==1 ? 0. : 90.;
        PC->SetViewTarget(this);
        SetActorLocationAndRotation(Start,FRotator(0.,Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
        GetCharacterMovement()->StopMovementImmediately();
        PC->SetControlRotation(FRotator(-17.,Yaw,0.));
    }
    if (I<0) return;
    if (Shot==1)
    {
        const double Turn=90.*(FMath::SmoothStep(32.,52.,double(I))-FMath::SmoothStep(70.,90.,double(I)));
        PC->SetControlRotation(FRotator(-17.,Turn,0.));
    }
    Controls(*PC,Dt);
    auto Key=[&](FKey Button,int Down,int Up)
    {
        if (I==Down || I==Up)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Down ? IE_Pressed : IE_Released,I==Down ? 1.f : 0.f));
    };
    if (!Shot)
    {
        Key(EKeys::D,6,24);
        Key(EKeys::A,47,67);
    }
    else if (Shot==1)
    {
        Key(EKeys::W,4,31);
        Key(EKeys::W,92,138);
    }
    else Key(EKeys::W,6,106);
    const auto P=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
    const auto View=PC->PlayerCameraManager->GetCameraRotation();
    const int Index=150*Shot+I;
    UE_LOG(LogTemp,Display,TEXT("JC_RANGZHU_RUN i=%d p=%.2f,%.2f,%.2f eye=%.2f,%.2f,%.2f yaw=%.2f pitch=%.2f gate=%d wet=%.2f goal=[%s] prompt=[%s]"),
        Index,P.X,P.Y,P.Z,Eye.X,Eye.Y,Eye.Z,View.Yaw,View.Pitch,int(JinCi::Routes(Progress).MainGate),Wet,*Objective(),*Prompt());
    if (!QuietRun) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
        FString::Printf(TEXT("Rangzhu/Rangzhu_%04d.png"),Index),false,false);
}

void ACourtRunner::YinpuRoute(float Dt)
{
    const int Frame=TestInput++;
    static const bool QimingStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiQimingStudy"));
    if (QimingStudy)
    {
        auto* View=CastChecked<APlayerController>(Controller);
        if (Frame>=560)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QIMING_END runs=4"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const int Run=Frame/140,I=Frame%140;
        const bool Left=Run%2==0,Reverse=Run>=2;
        if (!I)
        {
            ReturnToStart(true);
            SetActorLocationAndRotation({-4280.,Left ? 530. : -530.,505.},FRotator::ZeroRotator,
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
        }
        View->SetControlRotation(FRotator(-12.,Reverse ? 180. : 0.,0.));
        if (I>=6) Controls(*View,Dt);
        auto Key=[&](FKey K,int On,int Off)
        {
            if (I==On || I==Off)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(K,I==On ? IE_Pressed : IE_Released,I==On ? 1.f : 0.f));
        };
        Key(Left!=Reverse ? EKeys::A : EKeys::D,10,40);
        Key(Reverse ? EKeys::S : EKeys::W,48,98);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_QIMING_RUN run=%d i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f floor=%d wet=%.3f goal=[%s]"),
            Run,I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),Wet,*Objective());
        return;
    }
    const int Shot=Frame<180 ? 0 : Frame<300 ? 1 : Frame<510 ? 2 : 3;
    const int Step=Frame-(Shot==0 ? 0 : Shot==1 ? 180 : Shot==2 ? 300 : 510);
    auto* PC=CastChecked<APlayerController>(Controller);
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiYinpuTiming"));
    if (Frame>=720)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_YINPU_END frames=300 flights=2"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (!Step)
    {
        ReturnToStart(true);
        SetActorLocationAndRotation({Shot==0 ? -3440. : -3340.,0.,276.},FRotator::ZeroRotator,
            false,nullptr,ETeleportType::TeleportPhysics);
        GetCharacterMovement()->StopMovementImmediately();
        PC->SetViewTarget(this);
        PC->SetControlRotation(FRotator(-24.,Shot==3 ? -90. : 0.,0.));
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
        if (Shot==1) ArtCamera({-2840.,-213.,238.},{-3020.,-478.,172.},55);
    }
    if (Shot==0 && Step>120) PC->SetControlRotation(FRotator(-23.,-90.*FMath::SmoothStep(120.,167.,double(Step)),0.));
    if (Shot==2 && Step==55) PC->SetControlRotation(FRotator(-19.,180.,0.));
    if (Step>=32 && !InGust) Controls(*PC,Dt);
    auto Key=[&](FKey K,int Start,int End)
    {
        if (Step!=Start && Step!=End) return;
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Step==Start ? IE_Pressed : IE_Released,Step==Start ? 1.f : 0.f));
    };
    if (Shot==0)
    {
        Key(EKeys::W,31,72);
        Key(EKeys::S,72,109);
    }
    if (Shot==2)
    {
        Key(EKeys::A,31,46);
        Key(EKeys::D,62,91);
    }
    if (Shot==3) Key(EKeys::W,31,76);
    if (Shot>=2) Key(EKeys::E,104,105);
    if (Step<30) return;
    const bool Ground=GetCharacterMovement()->IsMovingOnGround();
    const auto P=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
    const FString Goal=Objective(),Hint=Prompt();
    UE_LOG(LogTemp,Display,TEXT("JC_YINPU_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f yaw=%.2f wet=%.3f grass=%d lift=%d gust=%d floor=%d eye=%.2f,%.2f,%.2f goal=%s hint=%s"),
        Shot,Step,P.X,P.Y,P.Z,PC->GetControlRotation().Yaw,Wet,int(WindGrass.IsValid() && WindGrass->IsVisible()),
        int(Nearby()==Action::Lift),int(InGust),int(Ground),Eye.X,Eye.Y,Eye.Z,*Goal,*Hint);
    if (Shot>=2 && Step==209 && (!Ground || InGust || P.Z<940. || P.Y> -2900.))
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL wind landing at %s"),*P.ToString());
    if (!Timing && Step%2==0)
    {
        const int Index=(Shot==0 ? 0 : Shot==1 ? 75 : Shot==2 ? 120 : 210)+(Step-30)/2;
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Yinpu/Yinpu_%04d.png"),Index),false,false);
    }
}
#endif

#if !UE_BUILD_SHIPPING
void ACourtRunner::GuosunRoute(float Dt)
{
    // Real E launch, landing, strafe, run, jump and E switch. The second run
    // deliberately walks off the lip and recovers with the normal R binding.
    const int Frame=TestInput++;
    static const bool Repeat=FParse::Param(FCommandLine::Get(),TEXT("JinCiXizhenStudy"));
    static const bool Side=Repeat && FParse::Param(FCommandLine::Get(),TEXT("JinCiZhenyeStudy"));
    static const bool LandingEdge=Side && FParse::Param(FCommandLine::Get(),TEXT("JinCiLiangkouStudy"));
    const int Shot=Frame<390 ? 0 : Frame<540 ? 1 : Frame<780 ? 2 : Frame<1110 ? 3 : Frame<1470 ? 4 : 5;
    const int Step=Frame-(Shot==0 ? 0 : Shot==1 ? 390 : Shot==2 ? 540 : Shot==3 ? 780 : Shot==4 ? 1110 : 1470);
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuosunTiming"));
    static const bool Straight=FParse::Param(FCommandLine::Get(),TEXT("JinCiLangbaiStudy"));
    static const bool Drift=FParse::Param(FCommandLine::Get(),TEXT("JinCiLangbaiDrift"));
    auto* PC=CastChecked<APlayerController>(Controller);
    if (Frame>=(LandingEdge ? 1560 : Side ? 1470 : Repeat ? 1110 : 780))
    {
        UE_LOG(LogTemp,Display,TEXT("JC_GUOSUN_END steps=%d"),Frame);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (!Step)
    {
        ReturnToStart(true);
        PC->SetViewTarget(this);
        SetActorLocationAndRotation(Shot==0 ? FVector(-3210,-910,260) : FVector(-3300,-3500,1000),
            FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetControlRotation(FRotator(-17.,0,0));
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1 && Shot!=5;
    }
    if (Shot==5)
    {
        const double T=FMath::SmoothStep(10.,89.,double(Step));
        const FVector Lens(-2360.-T*192.,-2850.+350.*T,736.+228.*T);
        const FVector Point(-2810.,-2670.+563.*T,811.+30.*T);
        if (!Step) ArtCamera(Lens,Point,62);
        else if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
            Cam->SetActorLocationAndRotation(Lens,(Point-Lens).Rotation());
    }
    if (Shot==1)
    {
        const double T=FMath::SmoothStep(20.,149.,double(Step));
        const FVector Lens=Straight ? FVector(-3480.+T*605.,-3515.-T*88.,1120.+118.*T) :
            FVector(-2740.+T*248.,-3200.-T*65.,1120.-90.*T);
        const FVector Point=Straight ? FVector(-2560.+T*188.,-4310.,1310.+64.*T) :
            FVector(-2290.+T*81.,-3510.,890.);
        if (!Step) ArtCamera(Lens,Point,63);
        else if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
            Cam->SetActorLocationAndRotation(Lens,(Point-Lens).Rotation());
    }
    // Turn during the braking interval, after D is up, and resume side-on.
    const bool ReleaseTurn=LandingEdge && (Step==218 || Step==224);
    if (Shot==4 && PC->PlayerInput && (Step==32 || Step==43 || Step==54 || ReleaseTurn))
    {
        const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
        const float Delta=ReleaseTurn ? (Step==218 ? -90.f : 90.f) : Step==32 ? 18.f : Step==43 ? -36.f : 108.f;
        if (Gain>0.f) PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,Delta/Gain,1));
    }
    if (Step>=30 && Shot!=1 && Shot!=5 && !InGust) Controls(*PC,Dt);
    auto TapKey=[&](FKey K,int Start,int End)
    {
        if (Step==Start || Step==End)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Step==Start ? IE_Pressed : IE_Released,Step==Start ? 1.f : 0.f));
    };
    if (!Shot)
    {
        TapKey(EKeys::E,35,36);
        if (!Straight) TapKey(EKeys::A,123,140);
        if (Drift && Step==125) PC->SetControlRotation(FRotator(-10.,3.,0.));
        TapKey(EKeys::W,152,333);
        TapKey(EKeys::SpaceBar,202,209);
        TapKey(EKeys::E,353,354);
    }
    if (Shot==2)
    {
        TapKey(EKeys::LeftControl,31,182);
        TapKey(EKeys::W,36,188);
        TapKey(EKeys::R,217,218);
    }
    if (Shot==3 || Shot==4)
    {
        // Repeat the same approach, retreat and takeoff with a side-on camera.
        const int Delay=Shot==4 ? 30 : 0;
        const FKey Forward=Shot==4 ? EKeys::A : EKeys::W;
        TapKey(EKeys::LeftControl,31+Delay,161+Delay);
        TapKey(Forward,36+Delay,153+Delay);
        TapKey(Shot==4 ? EKeys::D : EKeys::S,167+Delay,187+Delay);
        TapKey(Forward,210+Delay,294+Delay);
        TapKey(EKeys::SpaceBar,233+Delay,239+Delay);
    }
    if (Step<30) return;
    const auto P=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
    const auto V=GetVelocity();
    UE_LOG(LogTemp,Display,TEXT("JC_GUOSUN_RUN shot=%d step=%d p=%.2f,%.2f,%.2f eye=%.2f,%.2f,%.2f v=%.2f,%.2f,%.2f floor=%d gust=%d quiet=%d phase=%d trim=%d goal=%s hint=%s"),
        Shot,Step,P.X,P.Y,P.Z,Eye.X,Eye.Y,Eye.Z,V.X,V.Y,V.Z,int(GetCharacterMovement()->IsMovingOnGround()),
        int(InGust),int(Quiet),int(Progress.Phase),int(JumpTrim.IsValid() && JumpTrim->IsVisible()),*Objective(),*Prompt());
    if (Repeat)
    {
        static const bool WaterPass=FParse::Param(FCommandLine::Get(),TEXT("JinCiLianyingStudy"));
        const bool Save=Shot==0 ? Step==72 || Step==108 || Step==148 || Step==178 ||
            Step==200 || Step==215 || Step==238 || Step==340 || Step==360 :
            Shot==1 ? Step==32 || Step==76 || Step==120 || Step==148 :
            Shot==2 ? Step==178 || Step==188 || Step==220 :
            Shot==4 ? Step==39 || Step==50 || Step==60 || Step==211 || Step==261 || Step==311 ||
                (WaterPass && (Step==216 || Step==255 || Step==267)) || (LandingEdge && Step==219) :
            Shot==5 ? Step==30 || Step==58 || Step==86 :
            (LandingEdge && Step==189) || Step==155 || Step==181 || (WaterPass && Step==186) || Step==201 || Step==231 || Step==248 || Step==281;
        if (Save && !Timing)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guosun/Xizhen_%d_%03d.png"),Shot,Step),false,false);
    }
    else if (!Timing && Step%2==0)
    {
        const int I=(Shot==0 ? 0 : Shot==1 ? 180 : 240)+(Step-30)/2;
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guosun/Guosun_%04d.png"),I),false,false);
    }
}
#endif

FString ACourtRunner::RoofGoal() const
{
    using namespace JinCi::Guosun;
    if (MissedGap) return TEXT("失足  ·  按 R 回献殿再乘风");
    const auto P=GetActorLocation(),V=GetVelocity();
    const auto G=Guide(P.X,P.Y,P.Z,V.X,V.Y,GetCharacterMovement()->IsMovingOnGround(),Quiet,
        JinCiGarden::Variant().Xizhen,JinCiGarden::Variant().Lianying);
    if (G.State==Guosun::Cue::None) return {};
    const double Yaw=Controller->GetControlRotation().Yaw;
    static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    const int I=Direction(G.X,G.Y,Yaw);
    switch (G.State)
    {
        case Guosun::Cue::Align: return FString::Printf(TEXT("南机关  ·  按 %s 移到廊心"),Keys[I]);
        case Guosun::Cue::Jump: return TEXT("现在按空格跳  ·  保持助跑");
        case Guosun::Cue::Back: return FString::Printf(TEXT("按 %s 退回铜羽前再助跑"),Keys[I]);
        case Guosun::Cue::Stop:
            if (JinCiGarden::Variant().Liangkou)
            {
                if (const auto* PC=Cast<APlayerController>(Controller))
                {
                    const int X=int(PC->IsInputKeyDown(EKeys::W))-int(PC->IsInputKeyDown(EKeys::S));
                    const int Y=int(PC->IsInputKeyDown(EKeys::D))-int(PC->IsInputKeyDown(EKeys::A));
                    if ((X || Y) && Direction(X,Y,0.)==I)
                        return FString::Printf(TEXT("松开 %s  ·  停稳再助跑"),Keys[I]);
                }
                return TEXT("正在减速  ·  停稳再助跑");
            }
            return FString::Printf(TEXT("松开 %s  ·  停稳再助跑"),Keys[I]);
        case Guosun::Cue::Slow: return TEXT("松开 Ctrl  ·  沿铜羽助跑");
        case Guosun::Cue::Air: return TEXT("保持方向  ·  越过断口");
        case Guosun::Cue::Recover: return TEXT("失足  ·  按 R 回献殿再乘风");
        case Guosun::Cue::Crossed:
            if (Nearby()==Action::Switch) return TEXT("按 E 开启南机关");
            return FString::Printf(TEXT("南机关 %.1f m  ·  按 %s"),FVector::Dist2D(P,Court::South)*.01,Keys[I]);
        case Guosun::Cue::Run:
            if (FMath::Abs(RunCorrection(Yaw,I))>10.)
            {
                if (!JinCiGarden::Variant().Zhenye) return TEXT("对准南机关  ·  沿铜羽助跑");
                return FString::Printf(TEXT("鼠标向%s转  ·  再按住 %s 助跑"),
                    RunCorrection(Yaw,I)<0. ? TEXT("左") : TEXT("右"),Keys[I]);
            }
            return FString::Printf(TEXT("按住 %s 助跑  ·  铜羽处按空格"),Keys[I]);
        default: return {};
    }
}

#if !UE_BUILD_SHIPPING
void ACourtRunner::GuitingRoute(float Dt)
{
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuitingTiming"));
    static const bool Sweep=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuitingSweep"));
    static const bool Ebb=FParse::Param(FCommandLine::Get(),TEXT("JinCiLuochaoStudy"));
    static const bool Margin=FParse::Param(FCommandLine::Get(),TEXT("JinCiSuimoStudy"));
    if (Margin && Timing && !Sweep && TestInput==20 && GFrameCounter<=260 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiSuimoWait")))
    {
        if (GFrameCounter==21 || GFrameCounter==260)
            UE_LOG(LogTemp,Display,TEXT("JC_SUIMO_WAIT frame=%llu phase=%d"),GFrameCounter,int(Progress.Phase));
        return;
    }
    static const bool EastProfile=FParse::Param(FCommandLine::Get(),TEXT("JinCiTairangProfile"));
    static const bool NorthProfile=FParse::Param(FCommandLine::Get(),TEXT("JinCiDonggenProfile"));
    static const bool ReedProfile=FParse::Param(FCommandLine::Get(),TEXT("JinCiBeipuProfile"));
    static const bool WestProfile=FParse::Param(FCommandLine::Get(),TEXT("JinCiXidunProfile"));
    static const bool SocketProfile=FParse::Param(FCommandLine::Get(),TEXT("JinCiFengzuoProfile"));
    // Reuse the exact continuous landing inputs and cameras without the
    // unrelated 12,180-frame garden sweep in paired close inspections.
    static const bool LandingOnly=FParse::Param(FCommandLine::Get(),TEXT("JinCiLanxiLanding"));
    // Hold at the first settled viewpoint while the cold court streams in.
    // The full sweep already reaches this camera with its materials resident.
    static const bool SouthStudy=LandingOnly && FParse::Param(FCommandLine::Get(),TEXT("JinCiNanxiStudy"));
    static const bool AnboStudy=SouthStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiAnboStudy"));
    constexpr int WarmFrames=150;
    if (LandingOnly && TestInput>0 && TestInput<=WarmFrames)
    {
        if (SouthStudy)
        {
            if (TestInput==25) ArtCamera({-2800.,-334.,244.},{-2995.,-594.,155.},53.);
            if (TestInput==105) ArtCamera({-2780.,-1070.,209.},{-3000.,-924.,150.},55.);
            if (TestInput==140) ArtCamera({-3545.,-1070.,311.},{-3340.,-942.,151.},56.);
            if (AnboStudy && (TestInput==64 || TestInput==117))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Guiting/Anbo_%03d.png"),TestInput),false,false);
            if (TestInput==100 || TestInput==135)
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Guiting/Nanxi_%03d.png"),TestInput),false,false);
        }
        if (TestInput==WarmFrames) UE_LOG(LogTemp,Display,TEXT("JC_LANXI_WARM held=%d"),WarmFrames);
        ++TestInput;
        return;
    }
    const int Input=LandingOnly && TestInput>0 ? TestInput-WarmFrames : TestInput;
    ++TestInput;
    const int Raw=Input+((SouthStudy || SocketProfile) ? 11700 : LandingOnly ? 12180 : WestProfile ? 10180 : ReedProfile ? 9370 : NorthProfile ? 8510 : EastProfile ? 7400 : 0);
    // Replay the standard winch approach, then step towards each rail.
    static const bool BankStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiShenqingStudy"));
    const int Side=Margin && Sweep && Raw>=2860 && Raw<(BankStudy ? 3620 : 3240) ? (Raw-2860)/190 : -1;
    // Stay on the crossing after draining. Exercise the far platform
    // without moving the pawn by hand or overriding the bridge state.
    const bool SouthRun=BankStudy && Margin && Sweep && Raw>=3620 && Raw<4090 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiTaixiStudy"));
    const int F=SouthRun ? 430 : Side<0 ? Raw : 430+(Raw-2860)%190;
    const int Shot=F<280 ? 0 : F<430 ? 1 : F<620 ? 2 : F<1040 ? 3 : 4+(F-1040)/130;
    const int Step=SouthRun ? Raw-3620 :
        F-(Shot==0 ? 0 : Shot==1 ? 280 : Shot==2 ? 430 : Shot==3 ? 620 : 1040+(Shot-4)*130);
    const int End=Sweep ? 1040+130*10 : 1040;
    static const bool ShadeStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLinyingStudy"));
    static const bool PoolStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiChengboStudy"));
    if (PoolStudy && (F<=60 || F==120 || F==160 || F==275 || F==310))
    {
        auto Mips=[](const TCHAR* Name)
        {
            auto* T=FindObject<UTexture2D>(nullptr,Name);
            return T ? T->GetNumResidentMips() : -1;
        };
        UE_LOG(LogTemp,Display,TEXT("JC_CHENGBO step=%d hall=%d spring=%d shore=%d stone=%d leaf=%d"),
            F,Mips(TEXT("/Game/Detail/Textures/T_Court.T_Court")),
            Mips(TEXT("/Game/Courtyard/Textures/T_Spring_N.T_Spring_N")),
            Mips(ShoreTexture()),
            Mips(TEXT("/Game/Xilan/T_XilanAshlar.T_XilanAshlar")),
            Mips(TEXT("/Game/Yihe/T_YiheContact.T_YiheContact")));
    }
    if (ShadeStudy && F>=End && F<End+220)
    {
        const int I=F-End;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            View->SetViewTarget(this);
            View->SetControlRotation(FRotator(-26.,90.,0.));
            SetActorLocationAndRotation({2600.,-2540.,-600.},{0.,90.,0.},false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (I>=30) Controls(*View,Dt);
        auto Send=[&](FKey Button,int Press,int Release){
            if (I==Press || I==Release)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Press ? IE_Pressed : IE_Released,I==Press ? 1.f : 0.f));
        };
        Send(EKeys::F10,38,39);
        for (int J=43;J<=55;J+=4) Send(EKeys::Down,J,J+1);
        Send(EKeys::SpaceBar,71,151);
        Send(EKeys::Right,97,98);
        Send(EKeys::Left,132,133);
        Send(EKeys::F10,161,162);
        Send(EKeys::W,175,200);
        if (I>=30)
        {
            int Casts=0,Far=0;
            for (auto& Ref:SiltFans)
                if (auto* Bed=Cast<UProceduralMeshComponent>(Ref.Get()))
                {
                    Casts+=int(Bed->CastShadow);
                    Far+=int(Bed->GetNumSections()>1 && Bed->IsMeshSectionVisible(1));
                }
            const auto At=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_LINYING_MENU step=%d p=%.2f,%.2f,%.2f pause=%d row=%d held=%d fast=%d casts=%d far=%d"),
                I,At.X,At.Y,At.Z,int(Intermission),PauseItem,int(View->IsInputKeyDown(EKeys::SpaceBar)),int(PerformanceMode),Casts,Far);
            if (!Timing && I%2==0)
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Guiting/Guiting_%04d.png"),460+(I-30)/2),false,false);
        }
        if (I==219) UE_LOG(LogTemp,Display,TEXT("JC_LINYING_END frames=555"));
        return;
    }
    if (Sweep && F>=End+220 && F<End+520 && FParse::Param(FCommandLine::Get(),TEXT("JinCiShijueStudy")))
    {
        const int Route=(F-End-220)/150,I=(F-End-220)%150;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            View->SetViewTarget(this);
            View->SetControlRotation(FRotator(-24.,-90.,0.));
            SetActorLocationAndRotation({Route ? 234. : -234.,1364.,96.},{0.,-90.,0.},
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (I>=12) Controls(*View,Dt);
        auto Press=[&](FKey K,int From,int Until)
        {
            if (I==From || I==Until)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(K,I==From ? IE_Pressed : IE_Released,I==From ? 1.f : 0.f));
        };
        Press(Route ? EKeys::A : EKeys::D,24,37);
        Press(EKeys::W,48,116);
        Press(EKeys::R,137,138);
        if (I>=15)
        {
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_SHIJUE_RUN route=%d step=%d p=%.2f,%.2f,%.2f floor=%d rest=%d goal=[%s]"),
                Route,I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(LotusRest),*Objective());
            if ((I==22 || I==45 || I==100 || I==132 || I==146) &&
                FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Guiting/Rail_%d_%03d.png"),Route,I),false,false);
        }
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=4090 && Raw<4590 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiNanjianStudy")))
    {
        const int I=Raw-4090;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            View->SetViewTarget(this);
            View->SetControlRotation(FRotator(-37.,90.,0.));
            SetActorLocationAndRotation({300.,-3950.,1000.},FRotator(0.,90.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (I>=20) Controls(*View,Dt);
        auto Press=[&](FKey K,int A,int B){
            if (I==A || I==B) View->InputKey(FInputKeyEventArgs::CreateSimulated(K,
                I==A ? IE_Pressed : IE_Released,I==A ? 1.f : 0.f));
        };
        Press(EKeys::W,30,46);
        Press(EKeys::E,70,71);
        Press(EKeys::E,83,84);
        if (I==88) View->SetControlRotation(FRotator(-37.,90.,0.));
        if (I==111) View->SetControlRotation(FRotator(-12.,90.,0.));
        Press(EKeys::W,121,458);
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiShushaoStudy")))
        {
            Press(EKeys::F,466,467);
            Press(EKeys::F,485,486);
            if (I>=460)
                UE_LOG(LogTemp,Display,TEXT("JC_SHUSHAO_RUN step=%d lock=%d gap=%d life=%d"),I,Locked,SealGap(),Spirit.Life);
        }
        const auto P=GetActorLocation();
        const auto* Seal=SouthSeal.Get();
        UE_LOG(LogTemp,Display,TEXT("JC_NANJIAN_RUN step=%d x=%.2f y=%.2f z=%.2f floor=%d phase=%d use=%d visible=%d amber=%d jade=%d goal=[%s]"),
            I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(Progress.Phase),
            int(Nearby()==Action::Switch),int(Seal && Seal->IsVisible()),int(Seal && Seal->IsMeshSectionVisible(1)),
            int(Seal && Seal->IsMeshSectionVisible(2)),*Objective());
        if ((I==25 || I==65 || I==80 || I==105 || I==280 || I==478) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Seal_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=4590 && Raw<4910 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiTuoliangStudy")))
    {
        const int I=Raw-4590;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            SetActorLocationAndRotation({-2350.,3270.,1000.},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetControlRotation(FRotator(-18.,0.,0.));
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-1220.,2410.,461.},{-1580.,3290.,659.},67.);
        }
        if (I==60)
        {
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
        }
        if (View->PlayerInput && (I==134 || I==160))
        {
            const float Gain=.17f*LookSpeed*View->PlayerInput->GetMouseSensitivityX();
            if (Gain>0.f) View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,
                (I==134 ? 20.f : -20.f)/Gain,1));
        }
        if (I>=64) Controls(*View,Dt);
        auto Press=[&](FKey K,int A,int B){
            if (I==A || I==B) View->InputKey(FInputKeyEventArgs::CreateSimulated(K,
                I==A ? IE_Pressed : IE_Released,I==A ? 1.f : 0.f));
        };
        Press(EKeys::D,98,112);
        Press(EKeys::W,178,288);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_TUOLIANG_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.2f floor=%d phase=%d visible=%d goal=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
            int(Progress.Phase),int(SideTimber.IsValid() && SideTimber->IsVisible()),*Objective());
        if ((I==30 || I==90 || I==128 || I==152 || I==239 || I==308) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/East_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=4910 && Raw<5050 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiLvmuStudy")))
    {
        const int I=Raw-4910;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            View->SetViewTarget(this);
            SetActorLocationAndRotation({-935.,3500.,1000.},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            View->SetControlRotation(FRotator(-25.,0.,0.));
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (I>=15) Controls(*View,Dt);
        auto Press=[&](FKey K,int A,int B){
            if (I==A || I==B) View->InputKey(FInputKeyEventArgs::CreateSimulated(K,
                I==A ? IE_Pressed : IE_Released,I==A ? 1.f : 0.f));
        };
        Press(EKeys::F,25,26);
        Press(EKeys::W,32,47);
        Press(EKeys::F,63,64);
        Press(EKeys::F,84,85);
        if (I==92) View->SetControlRotation(FRotator(-32.,180.,0.));
        Press(EKeys::F,112,113);
        if ((I==28 || I==88) && FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyiStudy")))
            UE_LOG(LogTemp,Display,TEXT("JC_LANGYI_PRESS step=%d flash=[%s]"),I,*Notice);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_LVMU_RUN step=%d x=%.2f y=%.2f z=%.2f floor=%d lock=%d target=%d lesson=%d gap=%d advice=[%s]"),
            I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),Locked,EastLockTarget,
            int(Intro.Lessons&1),SealGap(),*EastLockAdvice());
        if ((I==28 || I==60 || I==78 || I==126) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Plank_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=5050 && Raw<5240 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyiStudy")))
    {
        const int I=Raw-5050;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            View->SetViewTarget(this);
            SetActorLocationAndRotation({-700.,3500.,1000.},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            View->SetControlRotation(FRotator(-32.,-145.,0.));
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (I>=15) Controls(*View,Dt);
        if (I>=50 && I<=119) View->SetControlRotation(FRotator(-32.,-145.+(I-50)*2.,0.));
        if (I==128 || I==140) View->SetControlRotation(FRotator(-32.,I==128 ? -145. : -7.,0.));
        if (I==25 || I==26 || I==131 || I==132 || I==144 || I==145 || I==169 || I==170)
        {
            const bool Down=I==25 || I==131 || I==144 || I==169;
            View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F,
                Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        }
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_LANGYI_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d lock=%d target=%d lesson=%d advice=[%s] flash=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
            Locked,EastLockTarget,int(Intro.Lessons&1),*EastLockAdvice(),MessageFor>0 ? *Notice : TEXT(""));
        if ((I==30 || I==46 || I==64 || I==77 || I==91 || I==108 || I==134 || I==150 || I==178) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Cove_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=5240 && Raw<5480 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiChengfangStudy")))
    {
        const int I=Raw-5240;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            SetActorLocationAndRotation({-700.,3500.,1000.},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-1010.,-2160.,422.},{-1600.,-3440.,643.},76.);
        }
        if (I==36) ArtCamera({-1950.,-1850.,564.},{-2060.,-3460.,714.},73.);
        if (I==72) ArtCamera({1860.,-1910.,511.},{1840.,-3400.,604.},78.);
        if (I==108)
        {
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-26.,-92.,0.));
        }
        if (I==144) View->SetControlRotation(FRotator(-26.,-7.,0.));
        if (I==171) View->SetControlRotation(FRotator(-26.,74.,0.));
        if (I>=109) Controls(*View,Dt);
        if (I==204 || I==205 || I==224 || I==225)
        {
            const bool Down=I==204 || I==224;
            View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F,
                Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        }
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_CHENGFANG_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d lock=%d target=%d visible=%d advice=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
            Locked,EastLockTarget,int(SouthBearing.IsValid() && SouthBearing->IsVisible()),*EastLockAdvice());
        if ((I==30 || I==66 || I==102 || I==138 || I==164 || I==197 || I==218 || I==236) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Bay_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=5480 && Raw<5720 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiSuiganStudy")))
    {
        const int I=Raw-5480;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2210.,-2740.,240.},{2240.,-3030.,218.},67.);
        }
        if (I==36) ArtCamera({2060.,-1920.,332.},{2200.,-3050.,221.},72.);
        if (I==72) ArtCamera({-1640.,-2620.,212.},{-1700.,-3040.,206.},70.);
        if (I==108)
        {
            SetActorLocationAndRotation({1360.,-3300.,245.},FRotator(0.,-90.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-21.,-90.,0.));
        }
        if (I==168) View->SetControlRotation(FRotator(-24.,0.,0.));
        if (I==215) View->SetControlRotation(FRotator(-20.,90.,0.));
        if (I>=109) Controls(*View,Dt);
        auto Key=[&](FKey Button,int Start,int Stop)
        {
            if (I==Start || I==Stop)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Start ? IE_Pressed : IE_Released,
                    I==Start ? 1.f : 0.f));
        };
        Key(EKeys::S,130,139);
        Key(EKeys::W,139,147);
        Key(EKeys::D,181,190);
        Key(EKeys::A,190,198);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_SUIGAN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vy=%.2f floor=%d warning=%d wet=%.2f hint=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,GetVelocity().Y,int(GetCharacterMovement()->IsMovingOnGround()),
            int(WaterContact.Warning),Wet,*Prompt());
        if ((I==30 || I==66 || I==102 || I==127 || I==138 || I==188 || I==206 || I==235) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Reed_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=5720 && Raw<5960 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiGenxiStudy")))
    {
        const int I=Raw-5720;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2210.,-2810.,203.},{2200.,-3020.,161.},63.);
        }
        if (I==36) ArtCamera({-1680.,-3210.,222.},{-1710.,-2960.,162.},71.);
        if (I==72) ArtCamera({2130.,-3300.,302.},{2190.,-2900.,139.},78.);
        if (I==108)
        {
            SetActorLocationAndRotation({-1740.,-3300.,245.},FRotator(0.,180.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-26.,180.,0.));
        }
        if (I==168) View->SetControlRotation(FRotator(-27.,-135.,0.));
        if (I==216) View->SetControlRotation(FRotator(-31.,83.,0.));
        if (I>=109) Controls(*View,Dt);
        auto Key=[&](FKey Button,int Start,int Stop)
        {
            if (I==Start || I==Stop)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Start ? IE_Pressed : IE_Released,
                    I==Start ? 1.f : 0.f));
        };
        Key(EKeys::A,130,139);
        Key(EKeys::D,139,147);
        Key(EKeys::S,181,190);
        Key(EKeys::A,181,190);
        Key(EKeys::W,190,198);
        Key(EKeys::D,190,198);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_GENXI_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vy=%.2f floor=%d warning=%d wet=%.2f phase=%d hint=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,GetVelocity().Y,int(GetCharacterMovement()->IsMovingOnGround()),
            int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
        if ((I==30 || I==66 || I==102 || I==127 || I==138 || I==188 || I==206 || I==235) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Loam_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=5960 && Raw<6200 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiShiguStudy")))
    {
        const int I=Raw-5960;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({1510.,-3220.,274.},{1350.,-3500.,226.},62.);
        }
        if (I==36) ArtCamera({-1830.,-3260.,251.},{-1540.,-3500.,245.},74.);
        if (I==72 || I==168)
        {
            const bool East=I==72;
            const double Yaw=East ? 90. : -90.;
            SetActorLocationAndRotation(East ? FVector(1380.,-3360.,245.) : FVector(-1610.,-3640.,245.),
                FRotator(0.,Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-18.,Yaw,0.));
        }
        if (I==142 || I==220) View->SetControlRotation(FRotator(-18.,0.,0.));
        if (I>=73) Controls(*View,Dt);
        if (I==106 || I==118 || I==193 || I==205)
        {
            const bool Down=I==106 || I==193;
            View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W,
                Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        }
        const auto P=GetActorLocation();
        FMinimalViewInfo FootView;
        CalcCamera(Dt,FootView);
        const auto Torso=FootView.Rotation.UnrotateVector(P+FVector(0.,0.,26.)-FootView.Location);
        UE_LOG(LogTemp,Display,TEXT("JC_SHIGU_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d wet=%.2f pitch=%.2f arm=%.2f body=%.2f side=%.2f height=%.2f"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),Wet,
            FootView.Rotation.Pitch,(FootView.Location-P-FVector(0.,0.,102.)).Size(),Torso.X,Torso.Y,Torso.Z);
        if ((I==30 || I==66 || I==100 || I==117 || I==135 || I==160 || I==188 || I==235) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Foot_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=6200 && Raw<6440 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBailuoStudy")))
    {
        const int I=Raw-6200;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({1450.,-3930.,239.},{1270.,-4230.,200.},68.);
        }
        if (I==36) ArtCamera({1650.,-3930.,208.},{1825.,-4166.,200.},72.);
        if (I==72 || I==168)
        {
            const bool East=I==72;
            const double Yaw=East ? 90. : -90.;
            SetActorLocationAndRotation(East ? FVector(1380.,-3360.,245.) : FVector(-1610.,-3640.,245.),
                FRotator(0.,Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-18.,Yaw,0.));
        }
        if (I==142 || I==220) View->SetControlRotation(FRotator(-18.,0.,0.));
        if (I>=73) Controls(*View,Dt);
        if (I==106 || I==122 || I==193 || I==209)
        {
            const bool Down=I==106 || I==193;
            View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::A,
                Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        }
        const auto P=GetActorLocation();
        FMinimalViewInfo RootView;
        CalcCamera(Dt,RootView);
        const auto Torso=RootView.Rotation.UnrotateVector(P+FVector(0.,0.,26.)-RootView.Location);
        UE_LOG(LogTemp,Display,TEXT("JC_BAILUO_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d wet=%.2f pitch=%.2f arm=%.2f body=%.2f side=%.2f height=%.2f"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),Wet,
            RootView.Rotation.Pitch,(RootView.Location-P-FVector(0.,0.,102.)).Size(),Torso.X,Torso.Y,Torso.Z);
        if ((I==30 || I==66 || I==100 || I==116 || I==135 || I==188 || I==203 || I==216) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Root_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=6440 && Raw<6680 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiQinggenStudy")))
    {
        const int I=Raw-6440;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({1410.,-4020.,197.},{1270.,-4180.,172.},73.);
        }
        if (I==36) ArtCamera({-1310.,-4030.,300.},{-1690.,-4565.,201.},70.);
        if (I==72 || I==168)
        {
            const bool East=I==72;
            const double Yaw=East ? 90. : -90.;
            SetActorLocationAndRotation(East ? FVector(1633.,-3360.,245.) : FVector(-1863.,-3640.,245.),
                FRotator(0.,Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-18.,Yaw,0.));
        }
        if (I==142 || I==238) View->SetControlRotation(FRotator(-18.,0.,0.));
        if (I>=73) Controls(*View,Dt);
        const int Strafe=I<168 ? I-72 : I-168;
        if (Strafe==18 || Strafe==34 || Strafe==43 || Strafe==59)
        {
            const bool Down=Strafe==18 || Strafe==43;
            View->InputKey(FInputKeyEventArgs::CreateSimulated(Strafe<43 ? EKeys::D : EKeys::A,
                Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        }
        const auto P=GetActorLocation();
        FMinimalViewInfo MossView;
        CalcCamera(Dt,MossView);
        const auto Torso=MossView.Rotation.UnrotateVector(P+FVector(0.,0.,26.)-MossView.Location);
        UE_LOG(LogTemp,Display,TEXT("JC_QINGGEN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d wet=%.2f pitch=%.2f arm=%.2f body=%.2f side=%.2f height=%.2f"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),Wet,
            MossView.Rotation.Pitch,(MossView.Location-P-FVector(0.,0.,102.)).Size(),Torso.X,Torso.Y,Torso.Z);
        if ((I==30 || I==66 || I==87 || I==106 || I==112 || I==125 || I==202 || I==221) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Moss_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=6680 && Raw<6920 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiQiangyinStudy")))
    {
        const int I=Raw-6680;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-1030.,-5290.,247.},{-780.,-5590.,205.},69.);
        }
        if (I==36) ArtCamera({-140.,-4830.,313.},{-215.,-5575.,241.},82.);
        const bool East=I<156;
        const int T=I-(East ? 72 : 156);
        if (T==0)
        {
            if (!East)
            {
                Apply(Progress,PondAction::SouthMechanism);
                Sync();
            }
            const double Yaw=East ? 30. : 150.;
            SetActorLocationAndRotation({East ? 960. : -960.,-3310.,245.},FRotator(0.,Yaw,0.),
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-23.,Yaw,0.));
        }
        if (T==58) View->SetControlRotation(FRotator(-23.,East ? -60. : -120.,0.));
        if (T>0) Controls(*View,Dt);
        auto Walk=[&](FKey Button,int Start,int Stop)
        {
            if (T==Start || T==Stop)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(Button,T==Start ? IE_Pressed : IE_Released,
                    T==Start ? 1.f : 0.f));
        };
        Walk(EKeys::W,22,35);
        Walk(EKeys::S,35,44);
        Walk(East ? EKeys::A : EKeys::D,35,44);
        const auto P=GetActorLocation(),V=GetVelocity();
        UE_LOG(LogTemp,Display,TEXT("JC_QIANGYIN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f vy=%.2f floor=%d warning=%d wet=%.2f phase=%d hint=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,V.Y,int(GetCharacterMovement()->IsMovingOnGround()),
            int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
        if ((I==30 || I==66 || I==106 || I==115 || I==142 || I==190 || I==199 || I==226) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Wall_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=6920 && Raw<7160 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiNanlanStudy")))
    {
        const int I=Raw-6920;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({1770.,-3170.,260.},{1990.,-2745.,126.},67.);
        }
        if (I==36) ArtCamera({1040.,-3180.,346.},{2180.,-2010.,126.},73.);
        const bool East=I<156;
        const int T=I-(East ? 72 : 156);
        if (T==0)
        {
            if (!East)
            {
                Apply(Progress,PondAction::SouthMechanism);
                Sync();
            }
            const double Yaw=90.;
            SetActorLocationAndRotation({East ? 1820. : -1820.,-3180.,245.},FRotator(0.,Yaw,0.),
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-23.,Yaw,0.));
        }
        if (T==41 && View->PlayerInput)
        {
            const float Gain=.17f*LookSpeed*View->PlayerInput->GetMouseSensitivityX();
            if (Gain>0.f) View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,(East ? -90.f : 90.f)/Gain,1));
        }
        if (T>0) Controls(*View,Dt);
        auto Walk=[&](FKey Button,int Start,int Stop)
        {
            if (T==Start || T==Stop)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(Button,T==Start ? IE_Pressed : IE_Released,
                    T==Start ? 1.f : 0.f));
        };
        Walk(EKeys::W,22,30);
        Walk(East ? EKeys::A : EKeys::D,58,68);
        const auto P=GetActorLocation(),V=GetVelocity();
        UE_LOG(LogTemp,Display,TEXT("JC_NANLAN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f vy=%.2f floor=%d warning=%d wet=%.2f phase=%d hint=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,V.Y,int(GetCharacterMovement()->IsMovingOnGround()),
            int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
        if ((I==30 || I==66 || I==91 || I==111 || I==125 || I==148 || I==175 || I==195 || I==209 || I==232) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Lagoon_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=7160 && Raw<7400 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiYananStudy")))
    {
        const int I=Raw-7160;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Bells[0].Clean(100);
            Bells[1].Clean(100);
            Sync();
            SetActorLocationAndRotation({300.,3500.,1000.},FRotator(0.,-90.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            View->SetControlRotation(FRotator(-24.,-90.,0.));
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
        }
        if (I==80 && View->PlayerInput)
        {
            const float Gain=.17f*LookSpeed*View->PlayerInput->GetMouseSensitivityX();
            if (Gain>0.f) View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,90.f/Gain,1));
        }
        if (I>=30) Controls(*View,Dt);
        auto Key=[&](FKey Button,int A,int B)
        {
            if (I==A || I==B)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==A ? IE_Pressed : IE_Released,I==A ? 1.f : 0.f));
        };
        Key(EKeys::E,35,36);
        Key(EKeys::W,43,66);
        Key(EKeys::A,43,66);
        Key(EKeys::E,73,74);
        Key(EKeys::W,84,98);
        Key(EKeys::S,111,125);
        Key(EKeys::E,152,153);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_YANAN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d phase=%d ride=%d wait=%d tip=%d goal=[%s] hint=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
            int(Progress.Phase),int(TakingWind),int(WaitingOnWind()),int(Notice.StartsWith(TEXT("风尚未起"))),*Objective(),*Prompt());
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiPingshiStudy")))
            UE_LOG(LogTemp,Display,TEXT("JC_PINGSHI_RUN step=%d ring=%d active=%d landing=%d"),
                I,int(ReturnInlay.IsValid() && ReturnInlay->IsVisible()),int(ReturnWind.IsValid() && ReturnWind->IsVisible()),
                int(ReturnMarks.IsValid() && ReturnMarks->IsVisible()));
        if ((I==71 || I==79 || I==106 || I==136 || I==149 || I==185 || I==225) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Return_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=7400 && Raw<7700 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiGenzuoStudy")))
    {
        const int I=Raw-7400;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({3220.,-2885.,276.},{3670.,-2550.,190.},63.);
        }
        if (I==29) ArtCamera({3360.,-3510.,303.},{4160.,-4120.,214.},69.);
        if (I>=60)
        {
            const bool Open=I>=180;
            const int T=I-(Open ? 180 : 60);
            if (!T)
            {
                if (Open)
                {
                    Apply(Progress,PondAction::SouthMechanism);
                    Sync();
                }
                SetActorLocationAndRotation({3450.,-2840.,245.},FRotator(0.,180.,0.),false,nullptr,
                    ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                View->SetViewTarget(this);
                if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
                View->SetControlRotation(FRotator(-22.,180.,0.));
            }
            if (T==54 && View->PlayerInput)
            {
                const float Gain=.17f*LookSpeed*View->PlayerInput->GetMouseSensitivityX();
                if (Gain>0.f) View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,(Open ? 90.f : -90.f)/Gain,1));
            }
            if (T) Controls(*View,Dt);
            auto Walk=[&](FKey Key,int Start,int Stop)
            {
                if (T==Start || T==Stop)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(Key,T==Start ? IE_Pressed : IE_Released,T==Start ? 1.f : 0.f));
            };
            Walk(EKeys::W,18,39);
            Walk(Open ? EKeys::D : EKeys::A,66,91);
            const auto P=GetActorLocation(),V=GetVelocity();
            UE_LOG(LogTemp,Display,TEXT("JC_GENZUO_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f floor=%d warn=%d wet=%.2f phase=%d hint=[%s]"),
                I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,int(GetCharacterMovement()->IsMovingOnGround()),
                int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
        }
        if ((I==24 || I==54 || I==76 || I==98 || I==122 || I==158 || I==218 || I==242 || I==278) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Sill_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=7700 && Raw<7940 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiTairangStudy")))
    {
        const int I=Raw-7700;
        const bool Open=I>=120;
        const int T=I%120;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!T)
        {
            ReturnToStart(true);
            if (Open) Apply(Progress,PondAction::SouthMechanism);
            Sync();
            SetActorLocationAndRotation({3330.,Open ? -3210. : -3330.,245.},FRotator(0.,135.,0.),
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            View->SetControlRotation(FRotator(-25.,135.,0.));
        }
        if (T==54 && View->PlayerInput)
        {
            const float Gain=.17f*LookSpeed*View->PlayerInput->GetMouseSensitivityX();
            if (Gain>0.f) View->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,(Open ? -45.f : 90.f)/Gain,1));
        }
        if (T) Controls(*View,Dt);
        auto Walk=[&](FKey Key,int Start,int Stop)
        {
            if (T==Start || T==Stop)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(Key,T==Start ? IE_Pressed : IE_Released,T==Start ? 1.f : 0.f));
        };
        Walk(EKeys::W,18,39);
        Walk(Open ? EKeys::A : EKeys::D,66,95);
        const auto P=GetActorLocation(),V=GetVelocity();
        UE_LOG(LogTemp,Display,TEXT("JC_TAIRANG_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f vy=%.2f floor=%d warn=%d wet=%.2f phase=%d hint=[%s]"),
            I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,V.Y,int(GetCharacterMovement()->IsMovingOnGround()),
            int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
        if ((T==15 || T==38 || T==48 || T==62 || T==103) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Elbow_%03d.png"),I),false,false);
        return;
    }
    if (!EastProfile && BankStudy && Margin && Sweep && Raw>=7940 && Raw<8510 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiJiaodunStudy")))
    {
        const int I=Raw-7940;
        auto* View=CastChecked<APlayerController>(Controller);
        if (I==0 || I==30)
        {
            ReturnToStart(true);
            if (I)
            {
                Apply(Progress,PondAction::SouthMechanism);
                Apply(Progress,PondAction::NorthWinch);
                Apply(Progress,PondAction::FinishDrain);
                Drain=Court::Duration;
            }
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            if (!I) ArtCamera({2775.,-2830.,235.},{2968.,-2968.,142.},60.);
            else ArtCamera({2620.,-2560.,-35.},{2968.,-2968.,-65.},65.);
        }
        if (I==60) ArtCamera({3190.,-3150.,399.},{3000.,-3000.,141.},60.);
        const int T=I<90 ? -1 : (I-90)%120;
        if (T>=0)
        {
            const int Leg=(I-90)/120;
            const bool Back=Leg==0;
            const bool Right=Leg==3;
            if (!T)
            {
                ReturnToStart(true);
                if (Leg%2) Apply(Progress,PondAction::SouthMechanism);
                Sync();
                const double Yaw=Leg==2 ? 135. : 45.;
                SetActorLocationAndRotation({Leg==0 || Leg==3 ? 3330. : -3330.,Leg<2 ? 3330. : -3330.,245.},
                    FRotator(0.,Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                View->SetViewTarget(this);
                if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
                View->SetControlRotation(FRotator(-27.,Yaw,0.));
            }
            if (T) Controls(*View,Dt);
            auto Press=[&](FKey Key,int From,int Until)
            {
                if (T==From || T==Until)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(Key,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
            };
            Press(Back ? EKeys::S : Right ? EKeys::D : EKeys::A,18,39);
            Press(Back ? EKeys::W : Right ? EKeys::A : EKeys::D,66,95);
            const auto P=GetActorLocation(),V=GetVelocity();
            UE_LOG(LogTemp,Display,TEXT("JC_JIAODUN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f vy=%.2f floor=%d warn=%d wet=%.2f phase=%d hint=[%s]"),
                I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,V.Y,int(GetCharacterMovement()->IsMovingOnGround()),
                int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
        }
        if ((I==24 || I==54 || I==84 || T==15 || T==38 || T==52 || T==103) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Quoin_%03d.png"),I),false,false);
        return;
    }
    const bool Diagonal=!NorthProfile && Raw>=8940 && Raw<9370 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBeidunStudy"));
    if (!EastProfile && BankStudy && Margin && Sweep && ((Raw>=8510 && Raw<8940) || Diagonal) &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiDonggenStudy")))
    {
        const int I=Raw-(Diagonal ? 8940 : 8510);
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            if (Diagonal) ArtCamera({2775.,2830.,235.},{2968.,2968.,142.},60.);
            else ArtCamera({3930.,3480.,247.},{4218.,3717.,207.},62.);
        }
        if (I==34 && Diagonal)
        {
            Apply(Progress,PondAction::SouthMechanism);
            Apply(Progress,PondAction::NorthWinch);
            Apply(Progress,PondAction::FinishDrain);
            Drain=Court::Duration;
            Sync();
            ArtCamera({2620.,2560.,-35.},{2968.,2968.,-65.},65.);
        }
        else if (I==34) ArtCamera({3520.,4040.,324.},{4090.,3720.,192.},70.);
        const int T=I<70 ? -1 : (I-70)%120;
        if (T>=0)
        {
            const int Leg=(I-70)/120;
            const bool East=Leg!=1;
            if (!T)
            {
                ReturnToStart(true);
                if (Leg) Apply(Progress,PondAction::SouthMechanism);
                if (Leg==2)
                {
                    Apply(Progress,PondAction::NorthWinch);
                    Apply(Progress,PondAction::FinishDrain);
                    Drain=Court::Duration;
                }
                Sync();
                const double Yaw=East ? 90. : 0.;
                const double Across=Diagonal ? 3299. : 3095.,Along=Diagonal ? 2450. : 2520.;
                SetActorLocationAndRotation({East ? Across : Along,East ? Along : Across,245.},
                    FRotator(0.,Yaw,0.),false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                View->SetViewTarget(this);
                if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
                View->SetControlRotation(FRotator(-24.,Yaw,0.));
            }
            if (T) Controls(*View,Dt);
            auto Press=[&](FKey Key,int From,int Until)
            {
                if (T==From || T==Until)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(Key,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
            };
            Press(EKeys::W,18,43);
            if (Diagonal)
            {
                Press(East ? EKeys::D : EKeys::A,18,43);
                if (T==54) View->SetControlRotation(FRotator(-24.,45.,0.));
                Press(EKeys::W,66,95);
            }
            Press(East ? EKeys::A : EKeys::D,66,95);
            const auto P=GetActorLocation(),V=GetVelocity();
            UE_LOG(LogTemp,Display,TEXT("JC_%s_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f vy=%.2f floor=%d warn=%d wet=%.2f phase=%d hint=[%s]"),
                Diagonal ? TEXT("BEIDUN") : TEXT("DONGGEN"),I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,V.Y,
                int(GetCharacterMovement()->IsMovingOnGround()),int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
        }
        if ((I==27 || I==61 || T==15 || T==36 || T==41 || T==(Diagonal ? 60 : 54) || (Diagonal && T==51) || T==78 || T==103) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/%s_%03d.png"),Diagonal ? TEXT("Rim") : TEXT("Flare"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=9370 && Raw<10180 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBeipuStudy")))
    {
        const int I=Raw-9370;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!I)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2670.,2830.,215.},{2784.,3021.,206.},54.);
        }
        if (I==30) ArtCamera({2810.,2645.,209.},{3012.,2564.,200.},58.);
        if (I==60) ArtCamera({2970.,3150.,216.},{2772.,3010.,197.},61.);
        const bool Walk=I>=450;
        const int T=I<90 ? -1 : Walk ? (I-450)%180 : (I-90)%120;
        if (T>=0)
        {
            if ((!Walk && !T) || I==450)
            {
                ReturnToStart(true);
                if (I>=210) Apply(Progress,PondAction::SouthMechanism);
                if (I>=330 && !Walk)
                {
                    Apply(Progress,PondAction::NorthWinch);
                    Apply(Progress,PondAction::FinishDrain);
                    Drain=Court::Duration;
                }
                Sync();
                SetActorLocationAndRotation(Walk ? FVector(2740.,3170.,245.) : FVector(-2450.,3299.,245.),
                    FRotator(0.,180.,0.),false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                View->SetViewTarget(this);
                if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
                View->SetControlRotation(FRotator(-24.,180.,0.));
            }
            else Controls(*View,Dt);
            auto Press=[&](FKey Key,int From,int Until)
            {
                if (T==From || T==Until)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(Key,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
            };
            if (Walk)
            {
                if (T==0 || T==90) View->SetControlRotation(FRotator(-24.,T==0 ? 180. : 0.,0.));
                Press(EKeys::W,9,81);
                Press(EKeys::W,99,171);
            }
            else
            {
                Press(EKeys::W,18,43);
                Press(EKeys::D,18,43);
                if (T==54) View->SetControlRotation(FRotator(-24.,135.,0.));
                Press(EKeys::W,66,95);
                Press(EKeys::A,66,95);
            }
            const auto P=GetActorLocation(),V=GetVelocity();
            UE_LOG(LogTemp,Display,TEXT("JC_BEIPU_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f vy=%.2f floor=%d warn=%d wet=%.2f phase=%d hint=[%s]"),
                I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,V.Y,int(GetCharacterMovement()->IsMovingOnGround()),
                int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
            if (I>=330 && !Walk && FParse::Param(FCommandLine::Get(),TEXT("JinCiJiaopuStudy")))
                UE_LOG(LogTemp,Display,TEXT("JC_JIAOPU_GOAL step=%d goal=[%s]"),I,*Objective());
        }
        const bool Capture=I==24 || I==54 || I==84 ||
            (Walk ? (T==26 || T==80 || T==121 || T==169) : (T==36 || T==51 || T==60 || T==78 || T==103));
        if (Capture && FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Rush_%03d.png"),I),false,false);
        return;
    }
    if (ReedProfile && Raw>=10180 && Raw<10220) return;
    if (BankStudy && Margin && Sweep && Raw>=10180 && Raw<10900 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiXidunStudy")))
    {
        const int I=Raw-10180;
        auto* View=CastChecked<APlayerController>(Controller);
        const int T=I<120 ? -1 : (I-120)%150;
        const int Leg=I<120 ? I/30 : (I-120)/150;
        const double Sign=(Leg%2) ? -1. : 1.;
        if ((I<120 && I%30==0) || !T)
        {
            ReturnToStart(true);
            if (Leg) Apply(Progress,PondAction::SouthMechanism);
            if (Leg>=2)
            {
                Apply(Progress,PondAction::NorthWinch);
                Apply(Progress,PondAction::FinishDrain);
                Drain=Court::Duration;
            }
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=T>=0;
            if (I<120)
            {
                if (Leg<2) ArtCamera({-2775.,Sign*2830.,235.},{-2968.,Sign*2968.,142.},60.);
                else ArtCamera({-2620.,Sign*2560.,-35.},{-2968.,Sign*2968.,-65.},65.);
            }
            else
            {
                SetActorLocationAndRotation({-3105.95,Sign*3150.,245.},FRotator(0.,-90.*Sign,0.),
                    false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                View->SetViewTarget(this);
                View->SetControlRotation(FRotator(-24.,-90.*Sign,0.));
            }
        }
        if (T>=0)
        {
            if (T) Controls(*View,Dt);
            auto Press=[&](FKey Key,int From,int Until)
            {
                if (T==From || T==Until)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(Key,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
            };
            Press(EKeys::W,18,41);
            Press(Sign>0. ? EKeys::D : EKeys::A,55,64);
            if (T==81) View->SetControlRotation(FRotator(-24.,-45.*Sign,0.));
            Press(EKeys::S,94,123);
            Press(Sign>0. ? EKeys::A : EKeys::D,94,123);
            const auto P=GetActorLocation(),V=GetVelocity();
            UE_LOG(LogTemp,Display,TEXT("JC_XIDUN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f vx=%.2f vy=%.2f floor=%d warn=%d wet=%.2f phase=%d hint=[%s]"),
                I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,V.X,V.Y,int(GetCharacterMovement()->IsMovingOnGround()),
                int(WaterContact.Warning),Wet,int(Progress.Phase),*Prompt());
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiXiyiStudy")))
                UE_LOG(LogTemp,Display,TEXT("JC_XIYI_GOAL step=%d goal=[%s]"),I,*Objective());
        }
        if (((I<120 && I%30==24) || T==15 || T==35 || T==48 || T==61 || T==76 || T==90 || T==108 || T==137) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Joint_%03d.png"),I),false,false);
        return;
    }
    if (WestProfile && Raw>=10900 && Raw<10940) return;
    if (!WestProfile && BankStudy && Margin && Sweep && Raw>=10900 && Raw<11700 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiXiyiStudy")))
    {
        const int I=Raw-10900,T=I%400;
        const bool North=I<400;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!T)
        {
            ReturnToStart(true);
            Sync();
            SetActorLocationAndRotation({-3505.95,North ? 2756.55 : -2756.55,245.},FRotator(0.,North ? -90. : 90.,0.),
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            View->SetControlRotation(FRotator(-24.,North ? -90. : 90.,0.));
        }
        if (T && !InGust) Controls(*View,Dt);
        auto Key=[&](FKey K,int From,int Until)
        {
            if (T==From || T==Until)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(K,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
        };
        const int Stop=North ? 240 : 150;
        Key(North ? EKeys::D : EKeys::A,18,30);
        Key(EKeys::W,54,Stop);
        Key(EKeys::E,Stop+18,Stop+19);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_XIYI_RUN step=%d x=%.2f y=%.2f z=%.2f wet=%.2f floor=%d lift=%d gust=%d goal=[%s] hint=[%s]"),
            I,P.X,P.Y,P.Z,Wet,int(GetCharacterMovement()->IsMovingOnGround()),int(Nearby()==Action::Lift),int(InGust),*Objective(),*Prompt());
        if ((T==15 || T==48 || T==84 || T==139 || T==Stop+12 || T==Stop+55 || T==Stop+124 ||
            (North && (T==168 || T==212 || T==224))) && FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Weir_%03d.png"),I),false,false);
        return;
    }
    if (BankStudy && Margin && Sweep && Raw>=11700 && Raw<12180 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiFengzuoStudy")))
    {
        const int I=Raw-11700,T=I<60 ? -1 : (I-60)%210;
        const bool Slow=I>=270;
        auto* View=CastChecked<APlayerController>(Controller);
        if (I==0 || I==30 || !T)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=T>=0;
            if (I==0) ArtCamera({-3545.,-1070.,311.},{-3340.,-942.,151.},56.);
            else if (I==30) ArtCamera({-3405.,-408.,329.},{-3267.,-616.,152.},51.);
            else
            {
                SetActorLocationAndRotation({-3610.,Slow ? -840. : -980.,245.},FRotator::ZeroRotator,
                    false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                View->SetViewTarget(this);
                View->SetControlRotation(FRotator(-26.,0.,0.));
            }
        }
        if (T>=0)
        {
            if (T && !InGust) Controls(*View,Dt);
            if (T==15) View->SetControlRotation(FRotator(-26.,Slow ? 90. : -90.,0.));
            auto Key=[&](FKey K,int From,int Until)
            {
                if (T==From || T==Until)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(K,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
            };
            Key(EKeys::E,10,11);
            if (Slow) Key(EKeys::LeftControl,18,61);
            Key(Slow ? EKeys::A : EKeys::D,22,Slow ? 52 : 36);
            Key(EKeys::E,68,69);
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_FENGZUO_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f wet=%.2f floor=%d lift=%d gust=%d quiet=%d goal=[%s] hint=[%s]"),
                I,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,Wet,int(GetCharacterMovement()->IsMovingOnGround()),
                int(Nearby()==Action::Lift),int(InGust),int(Quiet),*Objective(),*Prompt());
        }
        if ((I==24 || I==54 || T==9 || T==19 || T==30 || T==45 || T==64 || T==92 || T==130 || T==188) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Socket_%03d.png"),I),false,false);
        return;
    }
    if (SocketProfile && Raw>=12180 && Raw<12220) return;
    static const bool LandingStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiXiguangStudy"));
    if (BankStudy && Margin && Sweep && !SocketProfile && Raw>=12180 && Raw<(LandingStudy ? 12575 : 12390) &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiJiaopuStudy")))
    {
        // One continuous keyboard run across both seams, then south to
        // the west landing. Only the initial placement uses teleport.
        const int T=Raw-12180;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!T)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Apply(Progress,PondAction::NorthWinch);
            Apply(Progress,PondAction::FinishDrain);
            Drain=Court::Duration;
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
            SetActorLocationAndRotation({-2800.,3020.,245.},FRotator(0.,180.,0.),
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            View->SetControlRotation(FRotator(-26.,180.,0.));
        }
        else Controls(*View,Dt);
        if (T==41) View->SetControlRotation(FRotator(-26.,-90.,0.));
        auto Key=[&](FKey K,int From,int Until)
        {
            if (T==From || T==Until)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(K,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
        };
        Key(EKeys::W,14,28);
        Key(EKeys::W,56,70);
        Key(EKeys::A,92,105);
        Key(EKeys::W,115,191);
        if (LandingStudy && T>=210)
        {
            Key(EKeys::W,217,288);
            if (T==303) View->SetControlRotation(FRotator(-22.,0.,0.));
            Key(EKeys::W,310,373);
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_XIGUANG step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d warn=%d wet=%.2f phase=%d goal=[%s]"),
                T,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
                int(WaterContact.Warning),Wet,int(Progress.Phase),*Objective());
            if ((T==228 || T==243 || T==257 || T==273 || T==299 || T==309 || T==332 || T==365 || T==390) &&
                FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Guiting/Apron_%03d.png"),T),false,false);
            return;
        }
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_JIAOPU_BEND step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f floor=%d warn=%d wet=%.2f phase=%d goal=[%s]"),
            T,P.X,P.Y,P.Z,View->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
            int(WaterContact.Warning),Wet,int(Progress.Phase),*Objective());
        if ((T==12 || T==36 || T==53 || T==84 || T==111 || T==141 || T==173 || T==204) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Bend_%03d.png"),T),false,false);
        return;
    }
    // Revisit the upper shelf after the keyboard run. Let Advance drive
    // the whole drain, including the switch to the exposed bridge.
    if (AnboStudy && Raw>=12575 && Raw<12725)
    {
        const int T=Raw-12575;
        if (!T)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            ArtCamera({-2780.,-1070.,209.},{-3000.,-924.,150.},55.);
        }
        if (T==30)
        {
            Apply(Progress,PondAction::NorthWinch);
            Sync();
        }
        UE_LOG(LogTemp,Display,TEXT("JC_ANBO_DRAIN step=%d tide=%.3f phase=%d"),
            T,FPondWake::Surface(Drain/Court::Duration),int(Progress.Phase));
        if (T==29 || T==40 || T==51 || T==145)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/EbbStone_%03d.png"),T),false,false);
        return;
    }
    // Rotate past the south corner from the same approach used by the
    // side-step lesson. No steering or camera overrides after placement.
    if (AnboStudy && Raw>=12725 && Raw<12865 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBizhuStudy")))
    {
        const int T=Raw-12725;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!T)
        {
            ReturnToStart(true);
            Sync();
            SetActorLocationAndRotation({-3610.,-980.,245.},FRotator::ZeroRotator,
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            FHitResult Contact;
            GetWorld()->LineTraceSingleByChannel(Contact,{-3969.,-896.,519.},{-3890.,-815.,519.},
                ECC_Camera,FCollisionQueryParams(NAME_None,true,this));
            const auto* Part=Cast<UStaticMeshComponent>(Contact.GetComponent());
            UE_LOG(LogTemp,Display,TEXT("JC_BIZHU_POST mesh=%s hit=%s"),
                Part ? *GetNameSafe(Part->GetStaticMesh()) : TEXT("-"),*Contact.ImpactPoint.ToString());
        }
        View->SetControlRotation(FRotator(-26.,FMath::Clamp(T-70,-55,55),0.));
        const auto Eye=View->PlayerCameraManager->GetCameraLocation();
        const auto Facing=View->PlayerCameraManager->GetCameraRotation();
        UE_LOG(LogTemp,Display,TEXT("JC_BIZHU step=%d enabled=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f"),
            T,int(JinCiGarden::Variant().Bizhu),Eye.X,Eye.Y,Eye.Z,Facing.Yaw,Facing.Pitch);
        if (T==60 || T==70 || T==80 || T==112)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Bizhu_%03d.png"),T),false,false);
        return;
    }
    // Cross the leaf drift with the real forward key, then launch at
    // the first wind dial. The two close views follow the playable run.
    if (AnboStudy && Raw>=12865 && Raw<13155 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiJiyeStudy")))
    {
        const int T=Raw-12865;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!T)
        {
            ReturnToStart(true);
            Sync();
            SetActorLocationAndRotation({-3650.,-1056.,245.},FRotator::ZeroRotator,
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            View->SetControlRotation(FRotator(-32.,0.,0.));
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
        }
        if (T<220)
        {
            if (T && !InGust) Controls(*View,Dt);
            auto Key=[&](FKey K,int From,int Until)
            {
                if (T==From || T==Until)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(K,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
            };
            Key(EKeys::W,18,51);
            Key(EKeys::E,30,31);
            Key(EKeys::E,79,80);
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_JIYE_WALK step=%d x=%.2f y=%.2f z=%.2f wet=%.2f floor=%d lift=%d gust=%d hint=[%s]"),
                T,P.X,P.Y,P.Z,Wet,int(GetCharacterMovement()->IsMovingOnGround()),
                int(Nearby()==Action::Lift),int(InGust),*Prompt());
        }
        if (T==220)
        {
            ReturnToStart(true);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-3595.,-1154.,212.},{-3446.,-1056.,151.},47.);
        }
        if (T==255) ArtCamera({-3130.,-1506.,218.},{-3250.,-1330.,153.},49.);
        if (T==14 || T==37 || T==72 || T==205 || T==251 || T==285)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Jiye_%03d.png"),T),false,false);
        return;
    }
    // Turn in place at the waterline and back away from the same
    // wind socket. Check that leaving the dial clears the action.
    if (AnboStudy && Raw>=13155 && Raw<13345 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiRangfengStudy")))
    {
        const int T=Raw-13155;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!T)
        {
            ReturnToStart(true);
            Sync();
            SetActorLocationAndRotation({-3056.55,-1056.,245.},FRotator::ZeroRotator,
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
        }
        else if (!InGust) Controls(*View,Dt);
        const double Angle=T<90 ? FMath::Clamp(T-55,-35,35) : FMath::Max(0,125-T);
        View->SetControlRotation(FRotator(-32.,Angle,0.));
        auto Key=[&](FKey K,int From,int Until)
        {
            if (T==From || T==Until)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(K,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
        };
        Key(EKeys::S,128,158);
        Key(EKeys::E,170,171);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_RANGFENG step=%d x=%.2f y=%.2f z=%.2f yaw=%.2f floor=%d lift=%d gust=%d light=%d focus=%.2f wet=%.2f hint=[%s]"),
            T,P.X,P.Y,P.Z,Angle,int(GetCharacterMovement()->IsMovingOnGround()),int(Nearby()==Action::Lift),
            int(InGust),int(WindReady[0]),WindFocus.Z,Wet,*Prompt());
        if (T==17 || T==33 || T==45 || T==55 || T==65 || T==80 || T==105 || T==126 || T==144 || T==183)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Rangfeng_%03d.png"),T),false,false);
        return;
    }
    // Walk back from the end of the retreat without resetting the pawn.
    // Hold the same shoreline framing while the winch exposes the return courses.
    if (AnboStudy && Raw>=13345 && Raw<13695 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiShouyanStudy")))
    {
        const int T=Raw-13345;
        auto* View=CastChecked<APlayerController>(Controller);
        if (T<190)
        {
            if (!InGust) Controls(*View,Dt);
            auto Key=[&](FKey K,int From,int Until)
            {
                if (T==From || T==Until)
                    View->InputKey(FInputKeyEventArgs::CreateSimulated(K,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
            };
            Key(EKeys::W,5,27);
            Key(EKeys::E,51,52);
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_SHOUYAN_WALK step=%d x=%.2f y=%.2f z=%.2f wet=%.2f floor=%d lift=%d gust=%d light=%d hint=[%s] goal=[%s]"),
                T,P.X,P.Y,P.Z,Wet,int(GetCharacterMovement()->IsMovingOnGround()),
                int(Nearby()==Action::Lift),int(InGust),int(WindReady[0]),*Prompt(),*Objective());
        }
        if (T==190)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-2710.,-213.,206.},{-3008.,-465.,111.},56.);
        }
        if (T==230)
        {
            Apply(Progress,PondAction::NorthWinch);
            Sync();
        }
        if (T==305) ArtCamera({-2710.,213.,206.},{-3008.,465.,111.},56.);
        if (T>=190)
            UE_LOG(LogTemp,Display,TEXT("JC_SHOUYAN_TIDE step=%d tide=%.3f phase=%d"),
                T,FPondWake::Surface(Drain/Court::Duration),int(Progress.Phase));
        if (T==9 || T==21 || T==44 || T==68 || T==177 || T==226 || T==244 || T==297 || T==341)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Shouyan_%03d.png"),T),false,false);
        return;
    }
    // Approach each stair return on foot. Turn the camera through a
    // quarter turn at the edge, then use the indicated lateral key.
    // Replay the north approach with a release three ticks after clearing
    // the lip, then follow the bank to the dial without teleporting.
    const bool NorthRun=AnboStudy && Raw>=14125 && Raw<14475 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiShupuStudy"));
    if (NorthRun || (AnboStudy && Raw>=13695 && Raw<13975 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBiwenStudy"))))
    {
        const int N=Raw-13695,T=NorthRun ? Raw-14125 : N%140;
        const int Sign=N<140 ? -1 : 1;
        auto* View=CastChecked<APlayerController>(Controller);
        if (!T)
        {
            ReturnToStart(true);
            Sync();
            SetActorLocationAndRotation({-3500.,Sign*560.,245.},FRotator::ZeroRotator,
                false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            View->SetViewTarget(this);
            if (auto* HUD=View->GetHUD()) HUD->bShowHUD=true;
        }
        const double Angle=Sign*FMath::Clamp(3.*(T-52),0.,90.);
        if (!NorthRun || T<218) View->SetControlRotation(FRotator(-31.,Angle,0.));
        if (T && !InGust) Controls(*View,Dt);
        auto Key=[&](FKey K,int From,int Until)
        {
            if (T==From || T==Until)
                View->InputKey(FInputKeyEventArgs::CreateSimulated(K,T==From ? IE_Pressed : IE_Released,T==From ? 1.f : 0.f));
        };
        Key(EKeys::W,15,38);
        Key(Sign<0 ? EKeys::A : EKeys::D,92,NorthRun ? 108 : 116);
        const auto P=GetActorLocation();
        if (NorthRun)
        {
            Key(EKeys::S,128,202);
            Key(EKeys::E,218,219);
            UE_LOG(LogTemp,Display,TEXT("JC_SHUPU_RUN step=%d x=%.2f y=%.2f z=%.2f wet=%.2f floor=%d lift=%d gust=%d hint=[%s] goal=[%s]"),
                T,P.X,P.Y,P.Z,Wet,int(GetCharacterMovement()->IsMovingOnGround()),
                int(Nearby()==Action::Lift),int(InGust),*Prompt(),*Objective());
            if (T==107 || T==118 || T==154 || T==183 || T==211 || T==258 || T==344)
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Guiting/Shupu_%03d.png"),T),false,false);
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_BIWEN_WALK step=%d x=%.2f y=%.2f z=%.2f yaw=%.1f warn=%d wet=%.2f floor=%d gust=%d wave=%d hint=[%s] goal=[%s]"),
            N,P.X,P.Y,P.Z,Angle,int(WaterContact.Warning),Wet,
            int(GetCharacterMovement()->IsMovingOnGround()),int(InGust),int(WaterContact.Active()),*Prompt(),*Objective());
        if (T==30 || T==46 || T==67 || T==89 || T==99 || T==112)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Biwen_%03d.png"),N),false,false);
        return;
    }
    // The opposite wall has the mirrored joint offset. Use a stationary
    // camera for the whole north drawdown, including the dry reference.
    if (AnboStudy && Raw>=13975 && Raw<14125 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBiwenStudy")))
    {
        const int T=Raw-13975;
        if (!T)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            ArtCamera({-2710.,213.,206.},{-3008.,465.,111.},56.);
        }
        if (T==30)
        {
            Apply(Progress,PondAction::NorthWinch);
            Sync();
        }
        UE_LOG(LogTemp,Display,TEXT("JC_BIWEN_DRAIN step=%d tide=%.3f phase=%d"),
            T,FPondWake::Surface(Drain/Court::Duration),int(Progress.Phase));
        if (T==29 || T==44 || T==145)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Biwen_%03d.png"),T+280),false,false);
        return;
    }
    if (EastProfile && Raw>=7940 && Raw<7980) return;
    if (NorthProfile && Raw>=8940 && Raw<8980) return;
    if (F>=End)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_GUITING_END steps=%d"),End);
        FPlatformMisc::RequestExit(false);
        return;
    }
    auto* PC=CastChecked<APlayerController>(Controller);
    if (!Step)
    {
        ReturnToStart(true);
        PC->SetViewTarget(this);
        Apply(Progress,PondAction::SouthMechanism);
        Bells[0].Clean(100);
        Bells[1].Clean(100);
#if WITH_EDITOR
        // Isolate the approach warmup in the winch timing probe only.
        // Keep the entry-time check and every other scene variant intact.
        if (!F && Timing && FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuNoPaint")))
        {
            PaintCursor=INDEX_NONE;
            UE_LOG(LogTemp,Display,TEXT("JC_NANPU_PAINT warmup=0"));
        }
#endif
        if ((Shot==1 && !Ebb) || Shot>=4)
        {
            Apply(Progress,PondAction::NorthWinch);
            Apply(Progress,PondAction::FinishDrain);
            Drain=Court::Duration;
        }
        Sync();
        FVector Origin(300,3500,1000);
        if (Shot>=4)
        {
            const double A=Shot==13 ? UE_DOUBLE_PI*.5 : (Shot-4)*UE_DOUBLE_PI*.25;
            Origin=Court::ReturnEye+FVector(FMath::Cos(A),FMath::Sin(A),0)*(Shot==13 ? 170. : 153.)+FVector(0,0,100);
        }
        SetActorLocationAndRotation(Origin,FRotator(0,-90,0),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetControlRotation(FRotator(-24.,-90.,0));
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
    }
    if (Shot==1 && Ebb)
    {
        if (!Step) ArtCamera({1960.,-2010.,538.},{1770.,-2930.,65.},69.);
    }
    else if (Shot==1)
    {
        const double U=FMath::SmoothStep(24.,149.,double(Step));
        const FVector Eye(492.-U*394.,3570.-U*95.,1190.-U*100.),Point(40.,3125.,959.);
        if (!Step) ArtCamera(Eye,Point,56);
        else if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
            Cam->SetActorLocationAndRotation(Eye,(Point-Eye).Rotation());
    }
    static const bool ReedStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuStudy"));
    const bool TurnDeck=Side>=2 && (Step==108 || Step==147);
    if (PC->PlayerInput && (TurnDeck || (ReedStudy && (Shot==4 || Shot==5) && (Step==97 || Step==108))))
    {
        const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
        const float Delta=TurnDeck ? (Side==2 ? 18.f : -18.f)*(Step==108 ? 1.f : -1.f)
                                   : (Shot==4 ? 18.f : -18.f)*(Step==97 ? 1.f : -1.f);
        if (Gain>0.f) PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,Delta/Gain,1));
    }
    if (Step>=30 && (Shot!=1 || Ebb)) Controls(*PC,Dt);
    auto Key=[&](FKey K,int A,int B)
    {
        if (Step==A || Step==B)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Step==A ? IE_Pressed : IE_Released,Step==A ? 1.f : 0.f));
    };
    if (Shot!=1 || Ebb) Key(EKeys::E,35,36);
    if (Shot==0 || Shot==3)
    {
        Key(EKeys::E,74,75);
        Key(EKeys::W,158,181);
        Key(EKeys::A,158,181);
        if (Shot==0)
        {
            if (Step==225 || Step==250) PC->SetControlRotation(FRotator(-36.,Step==225 ? -60. : -90.,0));
        }
        else
        {
            Key(EKeys::E,192,193);
            Key(EKeys::E,212,213);
            Key(EKeys::W,269,337);
            Key(EKeys::R,381,382);
        }
    }
    if (SouthRun)
    {
        Key(EKeys::W,40,386);
        Key(EKeys::R,410,411);
    }
    else if (Shot==2)
    {
        Key(EKeys::W,40,86);
        if (Side>=0)
        {
            Key(Side%2 ? EKeys::D : EKeys::A,92,103);
            if (Side<2) Key(Side ? EKeys::A : EKeys::D,112,123);
        }
        Key(EKeys::E,151,152);
        if (Ebb) Key(EKeys::S,151,185);
    }
    if (Shot==12) Key(EKeys::R,58,59);
    if (Step<30) return;
    const auto P=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
    if (SouthRun)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_TAIXI_RUN step=%d x=%.2f y=%.2f z=%.2f floor=%d phase=%d held=%d rest=%d goal=[%s]"),
            Step,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(Progress.Phase),
            int(HoldCrossing),int(LotusRest),*Objective());
        if ((Step==150 || Step==262 || Step==341 || Step==370 || Step==399 || Step==457) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/South_%03d.png"),Step),false,false);
        return;
    }
    if (Side>=0)
    {
        if (Side>=2)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_SHENQING_RUN side=%d step=%d x=%.2f y=%.2f yaw=%.2f floor=%d phase=%d held=%d goal=[%s]"),
                Side,Step,P.X,P.Y,PC->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
                int(Progress.Phase),int(HoldCrossing),*Objective());
            if ((Step==125 || Step==145 || Step==151 || Step==187) &&
                FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Guiting/Turn_%d_%03d.png"),Side,Step),false,false);
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_SUIMO_RUN side=%d step=%d x=%.2f y=%.2f z=%.2f vx=%.2f floor=%d phase=%d held=%d goal=[%s]"),
            Side,Step,P.X,P.Y,P.Z,GetVelocity().X,int(GetCharacterMovement()->IsMovingOnGround()),
            int(Progress.Phase),int(HoldCrossing),*Objective());
        if ((Step==102 || Step==110 || Step==130 || Step==151 || Step==187) &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guiting/Deck_%d_%03d.png"),Side,Step),false,false);
        return;
    }
    if (Margin && Shot==1 && (Step==62 || Step==67 || Step==81) &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guiting/Froth_%03d.png"),Step),false,false);
    if (ShadeStudy && (Step%5==0 || Step==279))
    {
        int Far=0,Saved=0,Visible=0;
        auto Count=[&](UPrimitiveComponent* Ref){
            auto* Mesh=Cast<UProceduralMeshComponent>(Ref);
            if (!Mesh || Mesh->bHiddenInGame || !Mesh->IsVisible()) return;
            ++Visible;
            if (Mesh->GetNumSections()>1 && Mesh->IsMeshSectionVisible(1))
            {
                ++Far;
                Saved+=(Mesh->GetProcMeshSection(0)->ProcIndexBuffer.Num()-Mesh->GetProcMeshSection(1)->ProcIndexBuffer.Num())/3;
            }
        };
        Count(SouthReeds.Get());
        for (auto& Ref:SiltFans) Count(Ref.Get());
        UE_LOG(LogTemp,Display,TEXT("JC_LINYING_RANGE shot=%d step=%d visible=%d far=%d saved=%d"),Shot,Step,Visible,Far,Saved);
    }
    if (Ebb)
    {
        auto* Foam=EbbLines.Get();
        const double Level=FPondWake::Surface(Drain/Court::Duration);
        UE_LOG(LogTemp,Display,TEXT("JC_LUOCHAO_RUN shot=%d step=%d tide=%.3f yaw=%.3f post=%d foam=%d z=%.3f bank=%d"),
            Shot,Step,Level,WheelMarks.IsValid() ? WheelMarks->GetComponentRotation().Yaw : 0.,
            int(Pieces[24].Get() && Pieces[24]->IsVisible()),int(Foam && Foam->IsVisible()),
            Foam ? Foam->GetComponentLocation().Z : 0.,int(SouthReeds.IsValid() && SouthReeds->IsVisible()));
    }
    UE_LOG(LogTemp,Display,TEXT("JC_GUITING_RUN shot=%d step=%d p=%.2f,%.2f,%.2f eye=%.2f,%.2f,%.2f yaw=%.1f floor=%d phase=%d held=%d sign=%d mark=%d ride=%d rest=%d wet=%.2f goal=%s hint=%s"),
        Shot,Step,P.X,P.Y,P.Z,Eye.X,Eye.Y,Eye.Z,PC->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),
        int(Progress.Phase),int(HoldCrossing),int(ReturnWind.IsValid() && ReturnWind->IsVisible()),
        int(ReturnMarks.IsValid() && ReturnMarks->IsVisible()),int(TakingWind),int(LotusRest),Wet,*Objective(),*Prompt());
    if (Shot==0 && (Step==60 || Step==104 || Step==139 || Step==147) &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiTingdianStudy")) &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")))
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guiting/Winch_%03d.png"),Step),false,false);
    if (ReedStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiNanpuViews")) &&
        ((Shot==1 && (Step==32 || Step==52 || Step==73 || Step==105 || Step==139 || Step==147)) ||
         ((Shot==4 || Shot==5) && (Step==96 || Step==105 || Step==117)) ||
         (Shot==3 && (Step==228 || Step==246 || Step==257 || Step==300 || Step==348))))
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guiting/Bank_%d_%03d.png"),Shot,Step),false,false);
    if (Sweep && Shot==8 && Step>=41 && Step<=50 &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiLiyingStudy")))
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guiting/Landing_%04d.png"),Step),false,false);
    if (!Timing && Step%2==0)
    {
        const int I=(Shot==0 ? 0 : Shot==1 ? 125 : Shot==2 ? 185 : 265)+(Step-30)/2;
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guiting/Guiting_%04d.png"),I),false,false);
    }
}

void ACourtRunner::ZhushengRoute(float Dt)
{
    static const bool Detail=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingzhenStudy"));
    static const bool Grove=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhongbaiStudy"));
    const int Frame=TestInput++,Shot=Frame<300 ? 0 : Frame<600 ? 1 : Frame<750 ? 2 : Frame<920 ? 3 : Frame<1070 ? 4 : Frame<1230 ? 5 : 6;
    const int Step=Frame-(Shot==0 ? 0 : Shot==1 ? 300 : Shot==2 ? 600 : Shot==3 ? 750 : Shot==4 ? 920 : Shot==5 ? 1070 : 1230);
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhushengTiming"));
    auto* PC=CastChecked<APlayerController>(Controller);
    if (Frame>=(Grove ? 1410 : Detail ? 1230 : 920))
    {
        UE_LOG(LogTemp,Display,TEXT("JC_ZHUSHENG_END steps=%d"),Frame);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (!Step)
    {
        ReturnToStart(true);
        PC->SetViewTarget(this);
        Apply(Progress,PondAction::SouthMechanism);
        Sync();
        SetActorLocationAndRotation({300.,Shot==6 ? 2680. : Shot==5 ? 3000. : Shot ? 3670. : 350.,1000.},
            FRotator(0,Shot && Shot<5 ? -90 : 90,0),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetControlRotation(FRotator(Shot && Shot<5 ? -32. : -12.,Shot && Shot<5 ? -90. : 90.,0));
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=2 && Shot!=4;
    }
    if (Shot==4)
    {
        const double T=FMath::SmoothStep(24.,148.,double(Step));
        const FVector Lens(550.+126.*T,2925.+222.*T,1030.-60.*T),Point(785.,3040.,931.);
        if (!Step) ArtCamera(Lens,Point,50);
        else if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
            Cam->SetActorLocationAndRotation(Lens,(Point-Lens).Rotation());
    }
    if (Shot==2)
    {
        const double T=FMath::SmoothStep(24.,148.,double(Step));
        const FVector Lens(598.-T*416.,3132.+T*18.,1510.-T*260.),Point(300.,3500.,1581.-T*102.);
        if (!Step) ArtCamera(Lens,Point,51);
        else if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
            Cam->SetActorLocationAndRotation(Lens,(Point-Lens).Rotation());
    }
    if (Step>=30 && Shot!=2) Controls(*PC,Dt);
    auto Key=[&](FKey K,int Start,int End)
    {
        if (Step==Start || Step==End)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Step==Start ? IE_Pressed : IE_Released,Step==Start ? 1.f : 0.f));
    };
    if (Shot==0)
    {
        Key(EKeys::W,36,186);
        Key(EKeys::E,193,194);
        Key(EKeys::F,198,199);
        Key(EKeys::RightMouseButton,214,215);
        Key(EKeys::RightMouseButton,239,240);
        Key(EKeys::LeftMouseButton,258,259);
    }
    if (Shot==6)
    {
        Key(EKeys::F,37,38);
        Key(EKeys::LeftMouseButton,47,48);
        Key(EKeys::W,75,95);
        Key(EKeys::LeftMouseButton,117,118);
        Key(EKeys::S,135,171);
    }
    if (Shot==5)
    {
        // Step out while the wave is still charging, then run back in.
        Key(EKeys::W,36,50);
        Key(EKeys::S,55,67);
        Key(EKeys::W,70,82);
        Key(EKeys::S,93,111);
    }
    if (Shot==1 || Shot==3)
    {
        Key(EKeys::LeftControl,31,Shot==1 ? 190 : 150);
        Key(EKeys::W,35,55);
        Key(EKeys::E,59,60);
        Key(Shot==1 ? EKeys::A : EKeys::D,65,87);
        Key(EKeys::E,94,95);
        Key(Shot==1 ? EKeys::D : EKeys::A,105,Shot==1 ? 149 : 127);
        if (Shot==1)
        {
            Key(EKeys::E,155,156);
            Key(EKeys::A,162,184);
            Key(EKeys::E,188,189);
        }
        else
        {
            Key(EKeys::E,135,136);
            Key(EKeys::R,147,148);
        }
    }
    if (Step<30) return;
    int Mask=0;
    if (auto* Wheel=WheelMarks.Get())
        for (int I=0;I<2;++I) if (Wheel->IsMeshSectionVisible(I)) Mask|=1<<I;
    const auto P=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
    static const bool LiangcaiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLiangcaiStudy"));
    bool CanUnbind=false;
    const auto CurrentPrompt=Prompt(&CanUnbind);
    if (Grove && Shot==6)
        UE_LOG(LogTemp,Display,TEXT("JC_ZHONGBAI_RUN step=%d lock=%d range=%.3f gap=%d breath=%.2f motion=%d aim=%d"),
            Step,Locked,Locked>=0 && Locked<2 ? FVector::Dist2D(P,Court::Guardian[Locked]) : -1.,
            SealGap(),Spirit.Breath,int(Spirit.Motion),Spirit.Aim);
    if (LiangcaiStudy && (Shot==1 || Shot==3))
        UE_LOG(LogTemp,Display,TEXT("JC_LIANGCAI_CUE shot=%d step=%d quiet=%d text=%s"),
            Shot,Step,int(Quiet),*QuietGuide(CanUnbind));
    UE_LOG(LogTemp,Display,TEXT("JC_ZHUSHENG_RUN shot=%d step=%d p=%.2f,%.2f,%.2f eye=%.2f,%.2f,%.2f yaw=%.1f floor=%d phase=%d wheel=%d mist=%d,%d hp=%d lock=%d goal=%s hint=%s msg=%s"),
        Shot,Step,P.X,P.Y,P.Z,Eye.X,Eye.Y,Eye.Z,PC->GetControlRotation().Yaw,
        int(GetCharacterMovement()->IsMovingOnGround()),int(Progress.Phase),Mask,Bells[0].Mist,Bells[1].Mist,
        Spirit.Life,Locked,*Objective(),*CurrentPrompt,MessageFor>0 ? *Notice : TEXT(""));
    if (!Timing && Step%2==0)
    {
        const int I=(Shot==0 ? 0 : Shot==1 ? 135 : Shot==2 ? 270 : Shot==3 ? 330 : Shot==4 ? 400 : Shot==5 ? 460 : 525)+(Step-30)/2;
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Zhusheng/Zhusheng_%04d.png"),I),false,false);
    }
}
void ACourtRunner::MingliangRoute(float Dt)
{
    const int Frame=TestInput++;
    const int Shot=Frame<440 ? 0 : Frame<630 ? 1 : Frame<810 ? 2 : 3;
    const int Step=Frame-(Shot==0 ? 0 : Shot==1 ? 440 : Shot==2 ? 630 : 810);
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiMingliangTiming"));
    auto* PC=CastChecked<APlayerController>(Controller);
    if (Frame>=1070)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_MINGLIANG_END steps=1070"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (!Step)
    {
        ReturnToStart(true);
        PC->SetViewTarget(this);
        if (Shot)
        {
            Apply(Progress,PondAction::SouthMechanism);
            if (Shot==3) { Bells[0].Clean(100); Bells[1].Clean(100); }
            Sync();
        }
        SetActorLocationAndRotation({300.,Shot==3 ? 3500. : Shot==1 ? -1090. : -3500.,1000.},
            FRotator(0,90,0),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetControlRotation(FRotator(-18.,Shot==3 ? -90. : 90.,0));
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=2;
    }
    if (Shot==2)
    {
        const double T=FMath::SmoothStep(20.,179.,double(Step));
        const FVector Lens(995.-T*247.,-1622.+T*415.,1160.-T*471.),Point(510.,-1000.,894.-T*91.);
        if (!Step) ArtCamera(Lens,Point,47);
        else if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
            Cam->SetActorLocationAndRotation(Lens,(Point-Lens).Rotation());
    }
    if (Shot==1 && (Step==55 || Step==68)) PC->SetControlRotation(FRotator(-27.,Step==55 ? -90. : 90.,0));
    if (Step>=30 && Shot!=2) Controls(*PC,Dt);
    auto Key=[&](FKey K,int Start,int End)
    {
        if (Step==Start || Step==End)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Step==Start ? IE_Pressed : IE_Released,Step==Start ? 1.f : 0.f));
    };
    if (Shot==0)
    {
        Key(EKeys::E,35,36);
        Key(EKeys::W,60,403);
    }
    if (Shot==1)
    {
        Key(EKeys::A,31,45);
        Key(EKeys::D,72,86);
        Key(EKeys::A,102,131);
        Key(EKeys::R,166,167);
    }
    if (Shot==3)
    {
        Key(EKeys::E,35,36);
        Key(EKeys::W,40,107);
        Key(EKeys::S,163,230);
    }
    if (Step<30) return;
    const FVector P=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
    int Solid=0,Strips=0;
    for (auto Ref:Linked)
    {
        auto* Bridge=Cast<AStaticMeshActor>(Ref.Get());
        if (!Bridge || !Bridge->ActorHasTag(TEXT("Crosswalk"))) continue;
        auto* Part=Bridge->GetStaticMeshComponent();
        Solid+=int(Part->IsQueryCollisionEnabled() && Bridge->GetActorEnableCollision());
        Strips+=int(Bridge->GetActorScale3D().X<1. && Part->IsVisible() && !Bridge->IsHidden());
    }
    UE_LOG(LogTemp,Display,TEXT("JC_MINGLIANG_RUN shot=%d step=%d p=%.2f,%.2f,%.2f eye=%.2f,%.2f,%.2f yaw=%.1f floor=%d phase=%d held=%d deck=%d stripes=%d trim=%d wet=%.3f bells=%d goal=%s hint=%s"),
        Shot,Step,P.X,P.Y,P.Z,Eye.X,Eye.Y,Eye.Z,PC->GetControlRotation().Yaw,
        int(GetCharacterMovement()->IsMovingOnGround()),int(Progress.Phase),int(HoldCrossing),Solid,Strips,
        int(CrossTimber.IsValid() && CrossTimber->IsVisible()),Wet,Remaining(),*Objective(),*Prompt());
    if (!Timing && Step%2==0)
    {
        const int I=(Shot==0 ? 0 : Shot==1 ? 205 : Shot==2 ? 285 : 360)+(Step-30)/2;
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Mingliang/Mingliang_%04d.png"),I),false,false);
    }
}
#endif

// At the winch a closed seal is a useful objective even during combat.
FString ACourtRunner::QuietGuide(bool CanUnbind) const
{
    if (!JinCiGarden::Variant().Liangcai || !Quiet || Pad.UsingPad || !Controller || !Spirit.Ready() ||
        Progress.Phase!=PondPhase::CrossingOpen || !GetCharacterMovement()->IsMovingOnGround()) return {};
    const auto P=GetActorLocation();
    const auto& L=Court::Guardian[0];
    const auto& R=Court::Guardian[1];
    if (FMath::Abs(P.Z-L.Z-90.)>=110.) return {};
    // Consume the interaction result already used to draw the E prompt.
    const int Live=int(!Bells[0].Cleared())+2*int(!Bells[1].Cleared());
    if (!Live) return {};
    if (CanUnbind)
        return TEXT("已到阵卫背后    ·    保持 Ctrl，按 E 解缚");
    const int Busy=int(Bells[0].Warning>0)+2*int(Bells[1].Warning>0);
    const auto Hint=Liangcai::Guide(P.X-(L.X+R.X)*.5,P.Y-L.Y,Controller->GetControlRotation().Yaw,
        (R.X-L.X)*.5,Live,Busy);
    static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    using Step=Liangcai::Step;
    if (Hint.What==Step::Approach && Hint.Key>=0 && Live==3 && !Busy && FMath::Abs(P.X-(L.X+R.X)*.5)<12.)
    {
        const auto Other=Liangcai::Guide(P.X-(L.X+R.X)*.5,P.Y-L.Y,Controller->GetControlRotation().Yaw,
            (R.X-L.X)*.5,Hint.Target==0 ? 2 : 1,0);
        if (Other.Key>=0 && Other.Key!=Hint.Key)
            return FString::Printf(TEXT("保持 Ctrl    ·    按 %s 或 %s 靠近一侧封结"),
                Keys[Hint.Target==0 ? Hint.Key : Other.Key],Keys[Hint.Target==0 ? Other.Key : Hint.Key]);
    }
    switch (Hint.What)
    {
        case Step::Centre: return FString::Printf(TEXT("保持 Ctrl    ·    按 %s 回到两座阵卫之间"),Keys[Hint.Key]);
        case Step::Behind: return Hint.Key<0 ? FString(TEXT("保持 Ctrl    ·    对准两座阵卫间的空隙")) :
            FString::Printf(TEXT("保持 Ctrl    ·    按 %s 穿过中间，绕到背后"),Keys[Hint.Key]);
        case Step::Approach: return Hint.Key<0 ? FString(TEXT("保持 Ctrl    ·    对准阵卫背后的封结")) :
            FString::Printf(TEXT("保持 Ctrl    ·    按 %s 靠近封结，出现提示后按 E"),Keys[Hint.Key]);
        case Step::Wait: return TEXT("保持缓行    ·    等待解缚提示");
        default: return {};
    }
}

FString ACourtRunner::TowerGoal() const
{
    const auto P=GetActorLocation();
    if (SideTimber.IsValid() && P.X< -325.)
    {
        const double Yaw=Controller->GetControlRotation().Yaw;
        const int Key=Mingliang::EastWalk(P.X,P.Y,P.Z,Yaw,GetCharacterMovement()->IsMovingOnGround());
        static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
            TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
        if (Key==Linglan::Centre)
            return FString::Printf(TEXT("东廊临边  ·  按 %s 回中"),Keys[Guosun::Direction(0.,3500.-P.Y,Yaw)]);
        if (Key==Linglan::Turn) return TEXT("北钟楼  ·  转向廊道长边");
        if (Key>=0)
            return FString::Printf(TEXT("北钟楼 %.1f m  ·  沿东廊按 %s"),FVector::Dist2D(P,Court::North)*.01,Keys[Key]);
    }
    // The approach distance is rounded to a decimetre. Hand over at its
    // half step so a stop just short of the seam cannot read "0.0 m".
    const double Start=Mingliang::Platform-(JinCiGarden::Variant().Tingzhen ? 5. : 0.);
    if (P.Y<Start || P.Y>4080. || FMath::Abs(P.X-300.)>625. || FMath::Abs(P.Z-990.)>=120.) return {};
    if (!Remaining())
    {
        if (Nearby()==Action::Lower) return TEXT("水轮已合  ·  转动绞盘");
        return FString::Printf(TEXT("水轮已合  ·  绞盘 %.1f m"),FVector::Dist2D(P,Court::North)*.01);
    }
    if (Remaining()==2)
    {
        if (JinCiGarden::Variant().Shushao && Locked>=0 && Locked<2 && !Quiet)
        {
            // In the level plan +X leads west to the Holy Mother Hall.
            const FVector& Target=Court::Guardian[Locked];
            return FString::Printf(TEXT("阵卫尚缚 2/2  ·  %s %.1f m"),
                Target.X>Court::North.X ? TEXT("西卫") : TEXT("东卫"),FVector::Dist2D(P,Target)*.01);
        }
        return TEXT("绞盘锁定  ·  阵卫尚缚 2/2");
    }
    const FVector D=Court::Guardian[Bells[0].Cleared() ? 1 : 0]-P;
    if (D.Size2D()<50.) return TEXT("阵卫尚缚 1/2  ·  近身");
    const int K=Guosun::Direction(D.X,D.Y,Controller->GetControlRotation().Yaw);
    static const TCHAR* Sides[]={TEXT("前方"),TEXT("右前"),TEXT("右侧"),TEXT("右后"),
        TEXT("身后"),TEXT("左后"),TEXT("左侧"),TEXT("左前")};
    return FString::Printf(TEXT("尚缚 1/2  ·  %s %.1f m"),Sides[K],D.Size2D()*.01);
}

FString ACourtRunner::CrossingGoal() const
{
    const auto P=GetActorLocation();
    if (Wet>0.) return TEXT("深水  ·  按 R 回南台");
    const auto Tip=Mingliang::Read(P.X,P.Y,P.Z,GetVelocity().X,Controller->GetControlRotation().Yaw,
        GetCharacterMovement()->IsMovingOnGround());
    static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    switch (Tip.What)
    {
        case Mingliang::Signal::CentreLine: return FString::Printf(TEXT("北钟楼  ·  按 %s 对准桥心"),Keys[Tip.Key]);
        case Mingliang::Signal::Edge: return FString::Printf(TEXT("临水桥沿  ·  按 %s 回中"),Keys[Tip.Key]);
        case Mingliang::Signal::Fall: return TEXT("离开横桥  ·  按 R 回南台");
        case Mingliang::Signal::North:
            if (SouthSeal.IsValid() && P.Y<=-3035. && Tip.Key>=0)
                return FString::Printf(TEXT("横桥已开  ·  按 %s 去北钟楼"),Keys[Tip.Key]);
            if (Tip.Key<0) return FString::Printf(TEXT("北钟楼 %.1f m  ·  对准桥心"),Tip.Metres);
            return FString::Printf(TEXT("北钟楼 %.1f m  ·  按 %s"),Tip.Metres,Keys[Tip.Key]);
        default: return {};
    }
}

bool ACourtRunner::WaitingOnWind() const
{
    if (Progress.Phase!=PondPhase::Draining || !JinCiGarden::Variant().Yanan || Pad.UsingPad ||
        !ReturnWind.IsValid() || HoldCrossing || WalkIn || Hall || Gallery || Depth() ||
        !GetCharacterMovement()->IsMovingOnGround()) return false;
    const FVector P=GetActorLocation();
    return P.Y>=3035. && FMath::Abs(P.Z-90.-Court::ReturnEye.Z)<45. &&
        FVector::DistSquared2D(P,Court::ReturnEye)<=155.*155.;
}

FString ACourtRunner::DrainGoal() const
{
    if (!WinchFace.IsValid() || Pad.UsingPad || !Controller) return TEXT("飞梁出水");
    const auto Tide=Luochao::At(Drain/Court::Duration);
    const auto P=GetActorLocation();
    if (P.Z<880.) return FString::Printf(TEXT("飞梁出水  ·  退水 %d%%"),Tide.Percent);
    if (WaitingOnWind())
        return FString::Printf(TEXT("退水 %d%%  ·  退尽按 E 乘风"),Tide.Percent);
    if (JinCiGarden::Variant().Tingdian && ReturnWind.IsValid() &&
        Luochao::PreviewWind(Tide.Percent,P.X,P.Y,P.Z,GetCharacterMovement()->IsMovingOnGround()))
    {
        const FVector D=Court::ReturnEye-P;
        if (D.Size2D()<=155.) return FString::Printf(TEXT("退水 %d%%  ·  等待归风盘开启"),Tide.Percent);
        static const TCHAR* Bearing[]={TEXT("前方"),TEXT("右前方"),TEXT("右侧"),TEXT("右后方"),
            TEXT("后方"),TEXT("左后方"),TEXT("左侧"),TEXT("左前方")};
        const int K=Guosun::Direction(D.X,D.Y,Controller->GetControlRotation().Yaw);
        return FString::Printf(TEXT("退水 %d%%  ·  归风盘在%s"),Tide.Percent,Bearing[K]);
    }
    if (FMath::Abs(P.Y)>=3035. || FMath::Abs(P.X-300.)>=290.)
        return FString::Printf(TEXT("退水 %d%%  ·  横桥将收"),Tide.Percent);
    const auto* Target=P.Y<0 ? TEXT("南台") : TEXT("北台");
    static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    if (JinCiGarden::Variant().Suimo)
    {
        const auto Cue=Chengbo::Escape(P.X,P.Y,P.Z,GetVelocity().X,
            Controller->GetControlRotation().Yaw,GetCharacterMovement()->IsMovingOnGround());
        if (Cue.Inward) return FString::Printf(TEXT("退水 %d%%  ·  %s 回中"),Tide.Percent,Keys[Cue.Key]);
        if (Cue.Turn && JinCiGarden::Variant().Shenqing)
            return FString::Printf(TEXT("退水 %d%%  ·  鼠标%s转回%s"),Tide.Percent,Cue.Turn<0 ? TEXT("左") : TEXT("右"),Target);
    }
    const int K=Luochao::TowardDeck(P.X,P.Y,Controller->GetControlRotation().Yaw);
    if (K<0 || !GetCharacterMovement()->IsMovingOnGround())
        return FString::Printf(TEXT("退水 %d%%  ·  对准%s"),Tide.Percent,Target);
    return FString::Printf(TEXT("退水 %d%%  ·  %s 回%s"),Tide.Percent,Keys[K],Target);
}

FString ACourtRunner::BedGoal() const
{
    if (!JinCiGarden::Variant().Tinggen || Pad.UsingPad || !Controller || Hall || Depth() || HoldCrossing ||
        InGust || Passage>0 || !GetCharacterMovement()->IsMovingOnGround()) return {};
    const auto P=GetActorLocation();
    if (Locked>=0 || !Spirit.Ready()) return {};
    const bool Canal=JinCiGarden::Variant().Jieyi && !Gallery && !Won && !TakingWind && Routes(Progress).Underground;
    if (Routes(Progress).Underground)
    {
        const auto Act=DeepAction();
        if (Canal && Act==Action::SideDoor) return TEXT("水宫侧洞  ·  可进入镇水前殿");
        if (Act!=Action::None) return {};
    }
    static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    if (JinCiGarden::Variant().Jilu && !Gallery && !Won && !TakingWind && Progress.Phase==PondPhase::Exposed)
    {
        if (JinCiGarden::Variant().Xiguang && !Shoes.Returning)
        {
            const double Facing=Controller->GetControlRotation().Yaw;
            const auto V=GetVelocity();
            if (Zhuji::FinishingApproach(P.X,P.Y,P.Z,V.X,V.Y))
                return FString::Printf(TEXT("对准桥面  ·  按 %s 回中"),Keys[Guosun::Direction(0.,-1.,Facing)]);
            const int Step=Zhuji::WestApproach(P.X,P.Y,P.Z,Facing);
            if (Step>=0) return FString::Printf(TEXT("沿石道到西阶  ·  按 %s"),Keys[Step]);
        }
        const auto West=Zhuji::West(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw);
        if (West.Step==Zhuji::Leg::Centre)
            return FString::Printf(TEXT("先对准桥面  ·  按 %s 横移"),Keys[West.Key]);
        if (West.Step==Zhuji::Leg::Hall)
            return FString::Printf(TEXT("过桥入殿  ·  按 %s 走向桥心"),Keys[West.Key]);
    }
    if (JinCiGarden::Variant().Xiejie && !Won && !Gallery && !TakingWind && Routes(Progress).Underground)
    {
        const auto Tip=Xiejie::Guide(P.X,P.Y,P.Z,GetVelocity().Y,Controller->GetControlRotation().Yaw);
        if (Tip.Step==Xiejie::Leg::Centre)
            return FString::Printf(TEXT("回到阶心  ·  按 %s"),Keys[Tip.Key]);
        if (Tip.Step!=Xiejie::Leg::None)
        {
            const auto* Goal=Tip.Step==Xiejie::Leg::Back ? TEXT("上阶回桥心") : TEXT("沿铜楔下水宫");
            if (Tip.Key<0) return FString::Printf(TEXT("%s  ·  对准石阶"),Goal);
            return FString::Printf(TEXT("%s  ·  按 %s"),Goal,Keys[Tip.Key]);
        }
    }
    if (P.Z>75.)
    {
        const bool Returning=NorthStair.IsValid() && P.X>1230. && P.X<1670. && P.Y>110. && P.Y<=405.;
        if (!JinCiGarden::Variant().Zhuji || Gallery || Won || (Sluice && !Returning) || TakingWind) return {};
        const auto Turn=Zhuji::Deck(P.X,P.Y,P.Z,GetVelocity().Y,Controller->GetControlRotation().Yaw);
        if (Turn.Step==Zhuji::Leg::None) return {};
        const auto* Target=Turn.Step==Zhuji::Leg::Centre ? TEXT("走到桥中线") : TEXT("过桥入殿");
        if (Turn.Key<0) return Turn.Step==Zhuji::Leg::Centre ? TEXT("对准白阶中间上桥") : TEXT("沿桥面朝正殿转身");
        return FString::Printf(TEXT("%s  ·  按 %s"),Target,Keys[Turn.Key]);
    }
    const auto& Page=River::Pages[3];
    const auto A=Tinggen::Guide(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw,
        Intro.Has(3),NearPage()==3,Page.X,Page.Y,GetVelocity().Y);
    using Cue=Tinggen::Cue;
    if (Canal && A.State==Cue::Climb)
    {
        const int Key=Jieyi::AtRest(P.X,P.Y,GetVelocity().Size2D(),Controller->GetControlRotation().Yaw);
        if (Key==Linglan::Turn) return TEXT("水宫侧洞  ·  对准两盏石灯");
        if (Key>=0)
        {
            if (FMath::Abs(P.X-1450.)>148.) return FString::Printf(TEXT("回到阶心  ·  按 %s"),Keys[Key]);
            return FString::Printf(TEXT("水宫侧洞 %.1f m  ·  按 %s"),(2130.-P.Y)*.01,Keys[Key]);
        }
    }
    if (A.State==Cue::None)
    {
        if (!JinCiGarden::Variant().Zhuji) return {};
        if (JinCiGarden::Variant().Chihen)
        {
            const int Key=Chihen::Passage(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw);
            if (Key>=0) return FString::Printf(TEXT("穿过柱间  ·  按 %s"),Keys[Key]);
            if (Key==-1 && JinCiGarden::Variant().Tingguang)
            {
                const int Shift=Chihen::CentreKey(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw);
                if (Shift>=0) return FString::Printf(TEXT("移到柱间  ·  按 %s"),Keys[Shift]);
                if (JinCiGarden::Variant().Lisheng)
                {
                    const int Turn=Chihen::MouseTurn(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw);
                    if (Turn<0) return TEXT("鼠标左转  ·  对准柱间");
                    if (Turn>0) return TEXT("鼠标右转  ·  对准柱间");
                }
            }
            if (Key==-1) return TEXT("避开柱脚  ·  对准两柱之间");
        }
        if (NorthStair.IsValid() && JinCiGarden::Variant().Jiechu)
        {
            const double Yaw=Controller->GetControlRotation().Yaw;
            const auto Step=Jiechu::Guide(P.X,P.Y,P.Z,Yaw);
            if (JinCiGarden::Variant().Chutai && Step.State==Jiechu::Leg::Turn)
            {
                const auto Exit=Jiechu::Release(P.X,P.Y,P.Z,Yaw);
                if (Exit.Key>=0) return FString::Printf(TEXT("斜退绕开柱础  ·  按 %s"),Keys[Exit.Key]);
            }
            using Leg=Jiechu::Leg;
            switch (Step.State)
            {
            case Leg::Through: return FString::Printf(TEXT("穿过阶下双柱  ·  按 %s"),Keys[Step.Key]);
            case Leg::Outside: return FString::Printf(TEXT("沿木阶外侧  ·  按 %s"),Keys[Step.Key]);
            case Leg::Shift: return FString::Printf(TEXT("绕开柱础  ·  按 %s"),Keys[Step.Key]);
            case Leg::Retreat: return FString::Printf(TEXT("先离开柱侧  ·  按 %s"),Keys[Step.Key]);
            case Leg::Turn: return TEXT("沿木阶下方  ·  对准柱间空隙");
            case Leg::None: break;
            }
        }
        const auto Side=Zhuji::Skirt(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw);
        if (Side.Step!=Zhuji::Leg::Foot) return {};
        if (Side.Key<0) return TEXT("沿白阶外侧绕至阶前");
        return FString::Printf(TEXT("绕至白阶前  ·  按 %s"),Keys[Side.Key]);
    }
    if (A.State==Cue::Read) return TEXT("飞梁桥墩  ·  可拓印");
    if (A.Key<0 && JinCiGarden::Variant().Liying)
    {
        const int Turn=Tinggen::TurnOnStairs(A,P.X,Controller->GetControlRotation().Yaw);
        if (Turn<0) return TEXT("鼠标左转  ·  对准白阶");
        if (Turn>0) return TEXT("鼠标右转  ·  对准白阶");
    }
    if (A.Key<0) return A.State==Cue::Climb ? TEXT("上白阶  ·  对准阶顶") : TEXT("下白阶  ·  对准阶心");
    const auto* Target=A.State==Cue::Rubbing ? TEXT("桥墩拓片") : A.State==Cue::Foot ? TEXT("白阶入口") :
        A.State==Cue::Canal ? TEXT("水宫侧洞") : A.State==Cue::Descend ? TEXT("下白阶") : TEXT("上白阶");
    return FString::Printf(TEXT("%s %.1f m  ·  按 %s"),Target,A.Metres,Keys[A.Key]);
}

FString ACourtRunner::ReturnGoal() const
{
    if (!ReturnWind.IsValid() || Pad.UsingPad || !Controller || Hall || Gallery || Depth() || HoldCrossing)
        return {};
    if (TakingWind) return TEXT("顺风落向飞梁");
    const bool Upper=JinCiGarden::Variant().Linglan && Routes(Progress).UpperVent && !Won;
    if (Upper && InGust && GetActorLocation().Y>1600.) return TEXT("乘风登高梁");
    const FVector P=GetActorLocation();
    if (Upper && Passage>0. && JinCiGarden::Variant().Taibai && P.Z>1460. && P.Z<1530. &&
        FVector::Dist2D(P,Court::Pillar)<240.) return TEXT("已回木台  ·  落稳后可交互");
    if (InGust || !GetCharacterMovement()->IsMovingOnGround()) return {};
    const auto Yaw=Controller->GetControlRotation().Yaw;
    static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    if (Surface && Surface->NorthOpen() && Locked<0 && Spirit.Ready() && Passage<=0.)
    {
        if (FMath::Abs(P.X)<180. && P.Y>=2540. && P.Y<3000. && P.Z>60. && P.Z<280.)
        {
            const bool Back=GetVelocity().Y< -40. || Progress.PillarReady;
            const int K=Guosun::Direction(0.,Back ? -1. : 1.,Yaw);
            return FString::Printf(TEXT("北岸  ·  按 %s %s"),Keys[K],Back ? TEXT("回桥") : TEXT("去偏殿石阶"));
        }
        if (Progress.PillarReady && P.X>=1585. && P.X<=1900. && P.Y>2480. && P.Y<2690. &&
            FMath::Abs(P.Z-1492.)<38.)
            return FString::Printf(TEXT("沿北廊回桥  ·  按 %s"),Keys[Guosun::Direction(-1.,0.,Yaw)]);
    }
    if (Surface && Surface->NorthOpen() && Locked<0 && Spirit.Ready() && Passage<=0. &&
        Beilang::OnRoute(P.X,P.Y,P.Z-90.))
    {
        const bool Down=Progress.PillarReady;
        const int Id=Beilang::Next(P.X,P.Y,Down);
        const auto& To=Beilang::Route[Id];
        const int K=Guosun::Direction(To.X-P.X,To.Y-P.Y,Yaw);
        const auto* Goal=Down ? TEXT("沿北廊回桥") : Id>=5 ? TEXT("穿偏殿去木台") : TEXT("北廊石阶登梁");
        return FString::Printf(TEXT("%s  ·  按 %s"),Goal,Keys[K]);
    }
    if (Upper && Locked<0 && Spirit.Ready() && Passage<=0.)
    {
        if (P.Y>620. && P.Y<2540. && FMath::Abs(P.X)<270. && P.Z>60. && P.Z<140.)
        {
            if (Nearby()==Action::Up) return TEXT("北风眼  ·  乘风登高梁");
            if (JinCiGarden::Variant().Beiyin && P.Y>=Court::Vent.Y && !Progress.PillarReady && !Crown.Won())
            {
                const int K=Linglan::BackToVent(P.X,P.Y,Yaw);
                if (K<0) return TEXT("北风眼  ·  对准风盘");
                return FString::Printf(TEXT("北风眼 %.1f m  ·  按 %s 回盘"),FVector::Dist2D(P,Court::Vent)*.01,Keys[K]);
            }
            if (P.Y<Court::Vent.Y && Linglan::Outbound(GetVelocity().Y,Yaw))
            {
                const int K=Linglan::North(P.X,P.Y,Yaw);
                if (K==Linglan::Centre) return FString::Printf(TEXT("桥沿  ·  按 %s 回中"),Keys[Guosun::Direction(-P.X,0.,Yaw)]);
                if (K<0) return TEXT("北风眼  ·  对准桥面");
                return FString::Printf(TEXT("北风眼 %.1f m  ·  按 %s"),FVector::Dist2D(P,Court::Vent)*.01,Keys[K]);
            }
        }
        const bool OnDeck=P.Z>1460. && P.Z<1530. && P.X>1585. && P.X<3875. && P.Y>1930. && P.Y<2770.;
        if (NorthStair.IsValid() && (Progress.PillarReady || !OnDeck))
        {
            const auto Tip=Zhejie::Guide(P.X,P.Y,P.Z,Yaw);
            using Direction=Zhejie::Goal;
            switch (Tip.State)
            {
            case Direction::Westward: return FString::Printf(TEXT("西端折阶  ·  按 %s 下行"),Keys[Tip.Key]);
            case Direction::South: return FString::Printf(TEXT("顺木阶下行  ·  按 %s"),Keys[Tip.Key]);
            case Direction::East: return FString::Printf(TEXT("转上白石阶  ·  按 %s"),Keys[Tip.Key]);
            case Direction::Centre: return FString::Printf(TEXT("木阶边缘  ·  按 %s 回中"),Keys[Tip.Key]);
            case Direction::Turn: return TEXT("回桥  ·  对准木阶长边");
            case Direction::None: break;
            }
        }
        if (OnDeck && Crown.Won() && JinCiGarden::Variant().Longchu)
        {
            const auto Tip=Longchu::Guide(P.X,P.Y,Yaw,Progress.PillarReady,Sluice,Nearby()==Action::Latch);
            using Goal=Longchu::Goal;
            switch (Tip.State)
            {
            case Goal::Latch: return Progress.PillarReady ? TEXT("侧闸水轮  ·  可开启") : TEXT("可先开侧闸  ·  布柱另按 E");
            case Goal::Wheel: return FString::Printf(TEXT("侧闸水轮  ·  按 %s 靠近"),Keys[Tip.Key]);
            case Goal::Return: return FString::Printf(TEXT("返回西端  ·  按 %s"),Keys[Tip.Key]);
            case Goal::Turn: return TEXT("回程  ·  对准木台长边");
            case Goal::Edge: return FString::Printf(TEXT("木台边缘  ·  按 %s 回中"),Keys[Tip.Key]);
            case Goal::None:
                if (Progress.PillarReady && P.X<=2250.) return TEXT("木台西端  ·  向桥面返回");
                break;
            }
        }
        if (OnDeck && !Progress.PillarReady)
        {
            const auto Act=Nearby();
            if (BackFromLoft && ChimeStand.IsValid() && !Intro.Has(5) &&
                (JinCiGarden::Variant().Lingcui || P.X>=River::Pages[5].X))
            {
                if (Act==Action::Rubbing) return TEXT("上层风铃  ·  可拓印");
                const auto& Desk=River::Pages[5];
                if (JinCiGarden::Variant().Lingcui)
                {
                    const auto Guide=Lingcui::Guide(Desk.X-P.X,Desk.Y-P.Y,GetVelocity().X,Yaw);
                    using Step=Lingcui::Step;
                    switch (Guide.State)
                    {
                    case Step::Around: return FString::Printf(TEXT("绕过铃架  ·  按 %s"),Keys[Guide.Key]);
                    case Step::Centre: return FString::Printf(TEXT("回木台中线  ·  按 %s"),Keys[Guide.Key]);
                    case Step::Turn: return TEXT("可补拓风铃  ·  对准木台长边");
                    case Step::Slow: return TEXT("风铃将近  ·  按住 Ctrl 缓行");
                    case Step::Approach: return FString::Printf(TEXT("可补拓风铃 %.1f m  ·  按 %s"),
                        FVector::Dist2D(P,Desk)*.01,Keys[Guide.Key]);
                    }
                }
                const int Key=Linglan::Toward(P.X-Desk.X,Desk.Y-P.Y,180.,Yaw,120.);
                if (Key==Linglan::Centre)
                    return FString::Printf(TEXT("木台  ·  按 %s 回中"),Keys[Guosun::Direction(0.,Desk.Y-P.Y,Yaw)]);
                if (Key<0) return TEXT("可补拓风铃  ·  沿木台回望");
                return FString::Printf(TEXT("可补拓风铃 %.1f m  ·  按 %s"),FVector::Dist2D(P,Desk)*.01,Keys[Key]);
            }
            if (Act==Action::Gallery) return TEXT("梁廊入口  ·  寻三索");
            if (Act==Action::Pillar) return TEXT("设柱台  ·  布置盘龙柱");
            const int K=Linglan::Loft(P.X,P.Y,Yaw);
            if (K==Linglan::Centre) return FString::Printf(TEXT("梁沿  ·  按 %s 回中"),Keys[Guosun::Direction(0.,2330.-P.Y,Yaw)]);
            if (ChimeStand.IsValid() && !Intro.Has(5))
            {
                if (Act==Action::Rubbing) return TEXT("上层风铃  ·  可拓印");
                if (P.X<=River::Pages[5].X && P.Y<2430.)
                {
                    const auto& Desk=River::Pages[5];
                    const int Key=Linglan::Toward(Desk.X-P.X,P.Y-2320.,0.,Yaw,100.);
                    if (Key>=0)
                        return FString::Printf(TEXT("风铃 %.1f m  ·  按 %s"),FVector::Dist2D(P,Desk)*.01,Keys[Key]);
                }
            }
            const auto* Name=Crown.Won() ? TEXT("设柱台") : TEXT("梁廊入口");
            if (K<0) return FString::Printf(TEXT("%s  ·  对准木台"),Name);
            return FString::Printf(TEXT("%s %.1f m  ·  按 %s"),Name,FVector::Dist2D(P,Court::Pillar)*.01,Keys[K]);
        }
    }
    if (JinCiGarden::Variant().Taixi && Progress.Phase==PondPhase::Exposed && !Won &&
        P.Y<=-3035. && P.Y>=-4080. && FMath::Abs(P.X-300.)<=580. && FMath::Abs(P.Z-990.)<45.)
    {
        return LotusRest ? TEXT("南台  ·  按 R 回莲心") : TEXT("南台  ·  按 R 回献殿");
    }
    if (P.Y>2915. && P.Y<=4080. && FMath::Abs(P.X-300.)<=625. && FMath::Abs(P.Z-990.)<45.)
    {
        const FVector D=Court::ReturnEye-P;
        if (D.Size2D()<=155.) return TEXT("归风盘  ·  乘风回桥");
        const int K=Guosun::Direction(D.X,D.Y,Yaw);
        return FString::Printf(TEXT("归风盘 %.1f m  ·  按 %s"),D.Size2D()*.01,Keys[K]);
    }
    if (FMath::Abs(P.X)<270. && P.Y>620. && P.Y<1800. && P.Z>60. && P.Z<140.)
    {
        if (JinCiGarden::Variant().Shijue)
        {
            const int Shift=BridgeGuide::RailKey(P.X,P.Y,Yaw);
            if (Shift>=0) return FString::Printf(TEXT("桥沿  ·  按 %s 回中"),Keys[Shift]);
        }
        const int K=Guosun::Direction(-P.X,-P.Y,Yaw);
        const double A=(Yaw+K*45.+90.)*.017453292519943295;
        const double D=P.Size2D()*.01;
        if (FMath::Abs(P.X+P.Y*FMath::Tan(A))>205.)
        {
            if (JinCiGarden::Variant().Nanpu)
            {
                const int Turn=BridgeGuide::LotusTurn(P.X,P.Y,Yaw,K);
                if (Turn<0) return FString::Printf(TEXT("莲心 %.1f m  ·  鼠标左转"),D);
                if (Turn>0) return FString::Printf(TEXT("莲心 %.1f m  ·  鼠标右转"),D);
            }
            return FString::Printf(TEXT("莲心 %.1f m  ·  对准桥心"),D);
        }
        return FString::Printf(TEXT("莲心 %.1f m  ·  按 %s"),D,Keys[K]);
    }
    return {};
}

FString ACourtRunner::Objective() const
{
    if (WalkIn) return ApproachGoal();
    if (Surface && Surface->NorthOpen() && !Hall && !Gallery && !Depth())
    {
        const auto Feet=GetActorLocation()-FVector(0,0,90);
        if (Houquan::OnWalk(Feet.X,Feet.Y,Feet.Z))
        {
            if (!Surface->SpringOpen()) return TEXT("殿后格窗  ·  净泉后开放，沿坡返回殿前");
            if (Feet.X>Houquan::Lip-235.) return TEXT("山脚回泉口  ·  循原路上坡回到殿前");
            if (Controller && Controller->GetControlRotation().Vector().X<-.35)
                return TEXT("南侧步道  ·  越过围墙回到殿前");
            return TEXT("殿后回泉口  ·  越过南侧步道，沿缓坡下行");
        }
        if (Won && Feet.Z<360. && Feet.X>2980. && Feet.X<3770. && Feet.Y>-2650. && Feet.Y<350.)
            return TEXT("殿后回泉口  ·  从南侧廊柱外绕至上坡处");
    }
    if (Gallery)
    {
        if (Gallery->HasWestGap() && Controller && GetCharacterMovement()->IsMovingOnGround())
        {
            const auto P=GetActorLocation();
            const double Yaw=Controller->GetControlRotation().Yaw;
            static const TCHAR* MoveKeys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
                TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
            if (const int Side=Xisuo::Shelf(P.X,P.Y))
            {
                if (P.X<Xisuo::Landing)
                    return FString::Printf(TEXT("接台  ·  按 %s 走返梯"),MoveKeys[Guosun::Direction(1.,0.,Yaw)]);
                return FString::Printf(TEXT("按 %s 回%s廊"),MoveKeys[Guosun::Direction(0.,Side,Yaw)],Side>0 ? TEXT("北") : TEXT("南"));
            }
            if (Xisuo::InCut(P.X,P.Y) && P.Z<4680.)
                return FString::Printf(TEXT("下层接台  ·  按 %s 沿返梯上行"),MoveKeys[Guosun::Direction(-1.,0.,Yaw)]);
            if (P.X>=Xisuo::Inside && P.X<Xisuo::Walk && P.Y>Xisuo::South && P.Y<Xisuo::North)
                return TEXT("沿内侧窄道回到梁廊");
            if (P.X>=Xisuo::Walk && P.X<Xisuo::Rail && P.Y>=Xisuo::North && P.Y<4910. &&
                GetVelocity().Y< -100.)
                return TEXT("西索断口  ·  助跑按空格跳");
            if (P.X>=Xisuo::Walk && P.X<Xisuo::Rail && P.Y>Xisuo::South-170. &&
                P.Y<=Xisuo::South && GetVelocity().Y>100.)
                return TEXT("断口  ·  按空格跳或走内侧窄道");
        }
        if (Crown.Won()) return WeightTime<1.2f ? TEXT("外配重落下") : TEXT("回东侧青环，另行布柱");
        if (JinCiGarden::Variant().Chuishou && Controller && GetCharacterMovement()->IsMovingOnGround())
        {
            const auto P=GetActorLocation();
            const auto Tip=Chuishou::Guide(Crown,P.X,P.Y,Controller->GetControlRotation().Yaw);
            static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
                                        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
            static const TCHAR* Names[]={TEXT("北索"),TEXT("西索"),TEXT("南索")};
            using Step=Chuishou::Step;
            switch (Tip.Kind)
            {
            case Step::Fork:
                if (Tip.Key>=0 && Tip.Other>=0)
                    return FString::Printf(TEXT("%s 北索  ·  %s 南索  ·  任选"),Keys[Tip.Key],Keys[Tip.Other]);
                return TEXT("沿东廊往北或往南");
            case Step::Corner:
                if (Tip.Key<0) return FString::Printf(TEXT("沿东廊往%s转角"),Names[Tip.Id]);
                return FString::Printf(TEXT("%s转角  ·  按 %s"),Names[Tip.Id],Keys[Tip.Key]);
            case Step::Along:
                return FString::Printf(TEXT("%s %.1f m  ·  按 %s"),Names[Tip.Id],
                    FVector::Dist2D(P,FVector(Crown.KnotX(Tip.Id),Crown.KnotY(Tip.Id),P.Z))*.01,Keys[Tip.Key]);
            case Step::Face: return FString::Printf(TEXT("沿廊对准%s铃穗"),Names[Tip.Id]);
            case Step::Hold:
                if (WindSeconds>0 && JinCiGarden::Variant().Liangyin && !Pad.UsingPad)
                    return FString::Printf(TEXT("%s  ·  避开风痕再解索"),Names[Tip.Id]);
                if (!Spirit.Ready()) return TEXT("等身形站稳再解索");
                if (Nearby()==Action::QuietBird) return TEXT("可先解缚身旁羽人");
                return FString::Printf(TEXT("%s  ·  站稳长按 E 0.8 秒"),Names[Tip.Id]);
            case Step::Rain: return FString::Printf(TEXT("%s  ·  退到浊雨圈外"),Names[Tip.Id]);
            case Step::Done: return FString::Printf(TEXT("%s已解  ·  还剩 %d 处"),Names[Tip.Id],3-Crown.Count());
            case Step::West: return TEXT("沿外廊前往西索");
            default: break;
            }
        }
        return TEXT("沿回廊解开三索，顺序不限");
    }
    switch (Progress.Phase)
    {
    case PondPhase::Flooded:
        if (JinCiGarden::Variant().Yinpu && !Pad.UsingPad && InGust) return TEXT("乘风前往南廊");
        if (JumpTrim.IsValid() && !Pad.UsingPad && Controller)
        {
            const auto Goal=RoofGoal();
            if (!Goal.IsEmpty()) return Goal;
        }
        if (Target()!=Court::Wind) return TEXT("沿屋面助跑跳跃，启动南机关");
        if (SilkGuide.IsValid() && Nearby()==Action::Lift) return TEXT("乘风登上南廊");
        static constexpr const TCHAR* BankKeys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
            TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
        if (JinCiGarden::Variant().Wangshui && SilkGuide.IsValid() && Controller && !Pad.UsingPad &&
            WindSigns.Num()==2 && GetCharacterMovement()->IsMovingOnGround())
        {
            const auto P=GetActorLocation();
            const double Yaw=Controller->GetControlRotation().Yaw;
            if (JinCiGarden::Variant().Jielan && WaterContact.Wading && !WaterContact.Immersed)
            {
                const int Up=Zhaojie::ShoreKey(P.X,P.Y,P.Z,Yaw);
                if (Up>=0) return FString::Printf(TEXT("沿%s阶上岸  ·  按 %s"),P.X<0. ? TEXT("西") : TEXT("东"),BankKeys[Up]);
            }
            if (JinCiGarden::Variant().Qiming)
            {
                const int Side=Yinpu::Doorway(P.X,P.Y,P.Z,Yaw);
                if (Side>=0) return FString::Printf(TEXT("先对准门洞  ·  按 %s 回到中间"),BankKeys[Side]);
            }
            const int K=Yinpu::Descent(P.X,P.Y,P.Z,Yaw);
            if (K>=0) return FString::Printf(TEXT("循青带  ·  按 %s 下阶"),BankKeys[K]);
        }
        if (SilkGuide.IsValid() && GetActorLocation().X<-3860. && FMath::Abs(GetActorLocation().Y)<820.)
            return TEXT("循青带出门，向左乘风");
        if (Controller && !Pad.UsingPad && JinCiGarden::Variant().Yinpu && WindSigns.Num()==2)
        {
            const auto P=GetActorLocation();
            if (P.X> -3250. && P.X< -2410. && FMath::Abs(P.Y)<420.)
            {
                if (Wet>0) return TEXT("先脱离深水，再去西阶风眼");
                if (WaterContact.Warning) return TEXT("退上西阶，沿岸前往风眼");
            }
            if (JinCiGarden::Variant().Xiyin && GetCharacterMovement()->IsMovingOnGround())
            {
                const double Yaw=Controller->GetControlRotation().Yaw;
                if (JinCiGarden::Variant().Xiyi && !WaterContact.Immersed &&
                    !WaterContact.Wading && !Shoes.Returning && Wet<=0)
                {
                    const auto V=GetVelocity();
                    // While the lip prompt is active, avoid suggesting a
                    // different movement key in the route objective.
                    if (JinCiGarden::Variant().Biwen && Progress.Phase==PondPhase::Flooded &&
                        Xiyin::StairLip(P.X,P.Y,P.Z,V.X,Yaw).Side>=0 && Nearby()==Action::None)
                        return TEXT("先退回石道，再沿岸找风盘");
                    if (JinCiGarden::Variant().Shupu && Progress.Phase==PondPhase::Flooded &&
                        Xiyin::BrakeAtNorthStair(P.X,P.Y,P.Z,V.X,V.Y) && Nearby()==Action::None)
                        return TEXT("已离开水边  ·  松开移动键");
                    if (JinCiGarden::Variant().Fengzuo && SilkGuide.IsValid())
                    {
                        const int Side=Xiyin::SideLift(P.X-Court::Wind.X,P.Y-Court::Wind.Y,P.Z,Yaw,
                            JinCiGarden::Variant().Shouyan);
                        if (Side>=0) return FString::Printf(TEXT("按 %s 靠近风盘，停步后乘风"),BankKeys[Side]);
                    }
                    if (SilkGuide.IsValid() && Xiyin::ApproachingLift(P.X-Court::Wind.X,P.Y-Court::Wind.Y,P.Z,V.X,V.Y))
                        return TEXT("风眼将近  ·  看到 E 时停步乘风");
                    const int Back=Xiyin::WestReturn(P.X,P.Y,P.Z,V.X,Yaw);
                    if (!WaterContact.Warning && Back>=0) return FString::Printf(TEXT("先按 %s 退回西岸，再去风眼"),BankKeys[Back]);
                }
                if (JinCiGarden::Variant().Puzhao && WaterContact.Warning && !Shoes.Returning)
                {
                    const auto V=GetVelocity();
                    const int Back=Xiyin::BankBrake(P.X,P.Y,P.Z,V.X,V.Y,Yaw);
                    if (Back>=0) return FString::Printf(TEXT("靠近深水  ·  按 %s 退回石道"),BankKeys[Back]);
                }
                const bool South=JinCiGarden::Variant().Qibo && P.Y< -910.;
                const auto Corner=JinCiGarden::Variant().Qitai ?
                    Xiyin::TerraceCorner(P.X,P.Y,P.Z,Yaw) : Xiyin::Hint{Xiyin::Leg::None};
                if (Corner.State==Xiyin::Leg::Clear)
                    return FString::Printf(TEXT("绕过台基  ·  按 %s 横移"),BankKeys[Corner.Key]);
                if (Corner.State==Xiyin::Leg::Align)
                {
                    const double Angle=Xiyin::SouthTurn(Yaw);
                    return FString::Printf(TEXT("绕台基  ·  视角向%s转 %d°"),Angle>0 ? TEXT("右") : TEXT("左"),
                        FMath::Max(1,FMath::RoundToInt32(FMath::Abs(Angle))));
                }
                const auto Guide=South ? Xiyin::SouthGuide(P.X,P.Y,P.Z,Yaw) :
                    Xiyin::Guide(P.X,P.Y,P.Z,Yaw,JinCiGarden::Variant().Chengjie,JinCiGarden::Variant().Shuian);
                using Leg=Xiyin::Leg;
                if (Guide.State==Leg::Clear)
                    return FString::Printf(TEXT("绕过献殿阶脚  ·  按 %s 横移"),BankKeys[Guide.Key]);
                if (Guide.State==Leg::Centre)
                    return FString::Printf(TEXT("回到石道中间  ·  按 %s"),BankKeys[Guide.Key]);
                if (Guide.State==Leg::Align)
                {
                    if (South ? JinCiGarden::Variant().Puxian : JinCiGarden::Variant().Jiejue)
                    {
                        const double Angle=Xiyin::SouthTurn(Yaw);
                        return FString::Printf(TEXT("去风眼  ·  视角向%s转 %d°"),Angle>0 ? TEXT("右") : TEXT("左"),
                            FMath::Max(1,FMath::RoundToInt32(FMath::Abs(Angle))));
                    }
                    return South ? TEXT("沿岸去风眼  ·  对准青带") : TEXT("沿岸去风眼  ·  对准西阶");
                }
                if (Guide.State==Leg::Follow)
                    return FString::Printf(TEXT("沿岸去风眼  ·  按 %s"),BankKeys[Guide.Key]);
            }
            const int Key=Yinpu::Bearing(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw,Court::Wind.X,Court::Wind.Y);
            if (Key>=0 && GetCharacterMovement()->IsMovingOnGround())
            {
                return FString::Printf(TEXT("风眼 %.1f m  ·  沿岸按 %s"),FVector::Dist2D(P,Court::Wind)*.01,BankKeys[Key]);
            }
        }
        return TEXT("从左侧青色风场上廊");
    case PondPhase::CrossingOpen:
        if (CrossTimber.IsValid() && !Pad.UsingPad && Controller && !Hall && !Depth())
        {
            if (DrawFlight.IsValid())
            {
                const FVector P=GetActorLocation();
                if (InGust && P.Y>2100. && P.Y<2500.) return TEXT("跃回木桥  ·  落稳后前往北台");
                if (GetCharacterMovement()->IsMovingOnGround() && FMath::Abs(P.X-1000.)<=125. &&
                    P.Y>=1000. && P.Y<=2455. && FMath::Abs(P.Z-92.-Zhejie::Surface(P.X,P.Y))<32.)
                {
                    if (Nearby()==Action::BridgeLeap) return TEXT("吊阶未落  ·  可借风回桥");
                    return P.Y<2205. ? TEXT("吊阶未落  ·  再上行至转角回桥") : TEXT("移到转角台心  ·  可借风回桥");
                }
            }
            if (WheelMarks.IsValid())
            {
                const auto Tower=TowerGoal();
                if (!Tower.IsEmpty()) return Tower;
            }
            const auto Goal=CrossingGoal();
            if (!Goal.IsEmpty()) return Goal;
        }
        if (!Remaining()) return TEXT("靠近钟楼绞盘放水");
        return FString::Printf(TEXT("北钟楼  ·  解开两座阵卫    %d / 2"),2-Remaining());
    case PondPhase::Draining: return DrainGoal();
    default:
        if (const auto Goal=ReturnGoal(); !Goal.IsEmpty()) return Goal;
        if (const auto Goal=BedGoal(); !Goal.IsEmpty()) return Goal;
        if (HoldCrossing && CrossTimber.IsValid() && !Pad.UsingPad && !Hall)
        {
            const auto P=GetActorLocation();
            if (JinCiGarden::Variant().Chengbo && Controller)
            {
                const auto Cue=Chengbo::Escape(P.X,P.Y,P.Z,GetVelocity().X,
                    Controller->GetControlRotation().Yaw,GetCharacterMovement()->IsMovingOnGround());
                const auto* Deck=P.Y<0. ? TEXT("南台") : TEXT("北台");
                static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
                    TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
                if (Cue.Inward) return FString::Printf(TEXT("桥沿  ·  按 %s 回中"),Keys[Cue.Key]);
                if (Cue.Key>=0) return FString::Printf(TEXT("按 %s 先回%s  ·  离桥即收"),Keys[Cue.Key],Deck);
                if (Cue.Turn && JinCiGarden::Variant().Shenqing)
                    return FString::Printf(TEXT("鼠标%s转回%s  ·  离桥即收"),Cue.Turn<0 ? TEXT("左") : TEXT("右"),Deck);
                if (GetCharacterMovement()->IsMovingOnGround())
                    return FString::Printf(TEXT("对准%s  ·  离桥即收"),Deck);
            }
            return P.Y>=0 ? TEXT("先回北台  ·  离桥即收") : TEXT("先回南台  ·  离桥即收");
        }
        switch (Depth())
        {
        case 1: return Puzzle.Aligned() ? TEXT("中央祭坛下行   /   原路回桥") : TEXT("依壁画转动四尊兽首");
        case 2:
            if (!Puzzle.Solved()) return TEXT("绕行两侧干渠，到对面量水台");
            return GalleryFlow<1 ? TEXT("旁渠正在排水") : TEXT("量水台旁金环下至听水潭");
        case 3:
            if (Below.Won()) return Progress.HasWedge ? TEXT("循后方金环乘回程台") : TEXT("在池心后方领取镇水铜楔");
            if (Below.Drain>0) return TEXT("留在干台   /   等水位下降");
            if (Below.Level==0) return TEXT("沿干台到西轮    ·    长按 E");
            if (Below.Level==1) return TEXT("横过干台到东轮    ·    长按 E");
            return Below.Open() ? TEXT("伏地中    ·    施印或空中落印") : TEXT("避开双环    ·    等待伏地");
        default: break;
        }
        if (Crown.Won() && Progress.PillarReady && !Sluice && GetActorLocation().Z>1390)
            return TEXT("回程可在平台水轮开启侧闸");
        if (GetActorLocation().Z>1390) return Progress.PillarReady ? TEXT("从平台返回桥面") : Crown.Won() ? TEXT("在平台尽头布置盘龙柱") : TEXT("由平台尽头进入梁廊");
        if (Surface && Surface->BypassOpen() && Controller && GetCharacterMovement()->IsMovingOnGround())
        {
            const auto P=GetActorLocation();
            const auto Yaw=Controller->GetControlRotation().Yaw;
            if (Zhadao::OnPath(P.X,P.Y,P.Z-90.))
            {
                const bool Back=GetVelocity().X< -50.;
                const int Key=Guosun::Direction(Back ? -1. : 1.,0.,Yaw);
                return FString::Printf(TEXT("沿窄道按 %s 去%s"),BankKeys[Key],Back ? TEXT("白阶") : TEXT("正门"));
            }
            if (P.X>=1270. && P.X<1685. && P.Y>=475. && P.Y<=665. && P.Z> -100. && P.Z<100.)
                return FString::Printf(TEXT("侧闸窄道  ·  按 %s 去正门"),BankKeys[Guosun::Direction(1.,0.,Yaw)]);
        }
        if (Sluice && Watch.Foes[2].Mist && GetActorLocation().X>1940 && GetActorLocation().X<3680)
            return TEXT("可在正门右侧水钮引流");
        if (Won) return TEXT("晋水归清    /    可入殿重演");
        if (Progress.Phase==PondPhase::Exposed && JinCiGarden::Variant().Xijue && Controller &&
            !Hall && !Pad.UsingPad && !InGust && !Shoes.Returning && GetCharacterMovement()->IsMovingOnGround())
        {
            const auto P=GetActorLocation();
            const double Yaw=Controller->GetControlRotation().Yaw;
            int Back=Xiyin::DryWestEdge(P.X,P.Y,P.Z,Yaw);
            if (Back<0 && JinCiGarden::Variant().Jiaopu)
            {
                Back=Xiyin::DryNorthEdge(P.X,P.Y,P.Z,Yaw);
                if (Back<0) Back=Xiyin::DryNorthWestTurn(P.X,P.Y,P.Z,Yaw);
            }
            if (Back>=0) return FString::Printf(TEXT("按 %s 回石道，再过桥入殿"),BankKeys[Back]);
        }
        if (JinCiGarden::Variant().Zhijin) return TEXT("过桥入殿    /    桥心可选支路");
        return TEXT("过桥入殿   /   左下水宫   /   右乘风");
    }
}

// World-space components owned by this single-player pawn. Absolute transforms
// let the same gameplay objects work in all four art variants without map edits.
void ACourtRunner::RitualPieces()
{
    auto Part=[&](const TCHAR* Label)
    {
        FString Stem=FString(TEXT("SM_"))+Label;
        auto* Mesh=CreateDefaultSubobject<UStaticMeshComponent>(
            FName(*FString::Printf(TEXT("Ritual_%d"),Pieces.Num())));
        Pieces.Add(Mesh);
        Mesh->SetupAttachment(RootComponent);
        Mesh->SetAbsolute(true,true,true);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetVisibility(false);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCastShadow(Stem!=TEXT("SM_Tide") && Stem!=TEXT("SM_Halo"));
        if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim"))) return;
        ConstructorHelpers::FObjectFinder<UStaticMesh> Found(*(TEXT("/Game/Pilgrim/")+Stem+TEXT(".")+Stem));
        Mesh->SetStaticMesh(Found.Object);
    };
    for (int I=0;I<2;I++) { Part(TEXT("BellWarden")); Part(TEXT("Halo")); Part(TEXT("Halo")); }
    for (int I=0;I<4;I++) { Part(TEXT("SealPlinth")); Part(TEXT("BeastHead")); }
    Part(TEXT("Tide"));
    Part(TEXT("Tide"));
    Part(TEXT("Halo"));
    for (int I=0;I<2;I++)
    {
        Part(TEXT("Tide"));
        Part(TEXT("Tide"));
    }
    for (int I=0;I<3;I++)
    {
        Part(TEXT("SealPlinth"));
        Part(TEXT("Halo"));
        Part(TEXT("Tide"));
    }
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Cinnabar(TEXT("/Game/Blockout/MI_Red"));
    for (int I : {1,4}) Pieces[I]->SetMaterial(0,Cinnabar.Object);
}

void ACourtRunner::UpdatePieces()
{
    RefreshCrossTimber();
    RefreshWheel();
    if (auto* Trim=JumpTrim.Get())
    {
        const bool Show=!WalkIn && !Hall && !Gallery && !Depth();
        if (Trim->IsVisible()!=Show) Trim->SetVisibility(Show);
    }
    if (auto* Patch=WindGrass.Get())
    {
        const bool Show=!WalkIn && !Hall && !Gallery && !Depth();
        if (Patch->IsVisible()!=Show) Patch->SetVisibility(Show);
        if (Patch->CastShadow==PerformanceMode) Patch->SetCastShadow(!PerformanceMode);
    }
    if (auto* Guide=SilkGuide.Get())
    {
        const bool Show=!WalkIn && !Hall && !Gallery && !Depth();
        if (Guide->IsVisible()!=Show)
        {
            Guide->SetVisibility(Show);
            UE_LOG(LogTemp,Display,TEXT("JC_QINGDAI_SHOW visible=%d"),int(Guide->IsVisible()));
        }
    }
    auto Place=[&](int Id,bool Show,FVector At,double Yaw=0,double Scale=1,double Pitch=0)
    {
        auto* Part=Pieces[Id].Get();
        if (Show) Part->SetWorldTransform(FTransform(FRotator(Pitch,Yaw,0),At,FVector(Scale)));
        if (Show!=Part->IsVisible()) Part->SetVisibility(Show);
    };
    const int First=FirstThreat(Bells,ExposedBells);
    auto* Lines=EchoDashes.Get();
    for (int I=0;I<2;++I)
    {
        const auto& B=Bells[I];
        const bool Visible=Progress.Phase==PondPhase::CrossingOpen && !B.Cleared();
        const auto Base=Court::Guardian[I];
        const auto& Seal=Seals[I];
        Surface->TowerFloor(I,Base,Seal,B.Warning,Time,Progress.Phase==PondPhase::CrossingOpen &&
            (!B.Cleared() || Seal.Broken) && !Hall && !WalkIn);
        const double Drop=Seal.Drop();
        Place(3*I,Visible || Seal.Falling>0,FocusPoint(I)+FVector(0,0,8+7*FMath::Sin(3*Time+I)-365*Drop*Drop),-90);
        // Keep the actual radius visible. Only the next wave that can hit
        // the player needs the moving rings, regardless of the lock target.
        const bool Warn=Visible && B.Warning>0;
        const bool Dashed=Lines && !Pad.UsingPad && Warn && I!=First;
        if (Lines && Lines->IsMeshSectionVisible(I)!=Dashed) Lines->SetMeshSectionVisible(I,Dashed);
        Place(3*I+1,Warn && !Dashed,Base+FVector(0,0,21),0,3.2);
        Place(3*I+2,Warn && !Dashed,Base+FVector(0,0,24),0,.25+2.95*B.Warning/1.20);
    }
    const bool Low=Routes(Progress).MainGate;
    if (auto* Eye=ReturnWind.Get())
    {
        const bool Available=!HoldCrossing && !WalkIn && !Hall && !Gallery && !Depth() && !Pad.UsingPad;
        const bool Show=Low && Available;
        if (auto* Ring=ReturnInlay.Get())
        {
            const bool Waiting=Available && !Low && Progress.Phase==PondPhase::Draining;
            if (Ring->IsVisible()!=Waiting) Ring->SetVisibility(Waiting);
        }
        if (Eye->IsVisible()!=Show) Eye->SetVisibility(Show);
        if (auto* Marks=ReturnMarks.Get(); Marks && Marks->IsVisible()!=Show) Marks->SetVisibility(Show);
    }
    if (auto* Relief=LotusRelief.Get())
    {
        const bool Show=Low && !WalkIn && !Hall && !Gallery && !Depth();
        if (Relief->IsVisible()!=Show) Relief->SetVisibility(Show);
    }
    if (auto* Marks=BridgeInlays.Get())
    {
        const bool Show=Low && !WalkIn && !Hall && !Gallery && !Depth();
        if (Marks->IsVisible()!=Show)
        {
            Marks->SetVisibility(Show);
            UE_LOG(LogTemp,Display,TEXT("JC_ZHIJIN_SHOW visible=%d open=%d"),int(Show),int(Low));
        }
    }
    for (int I=0;I<4;++I)
    {
        const float T=I==TurningIndex ? FMath::SmoothStep(0.f,.28f,Turning) : 0;
        Place(6+2*I,Low,Court::Columns[I]);
        Place(7+2*I,Low,Court::Columns[I]+FVector(0,0,102),90*(1+Puzzle.Faces[I]-T));
    }
    Place(14,FlashFor>0,EffectLocation,0,.24+(.36-FlashFor)*3,90);
    const bool Cast=Spirit.Motion==MoveKind::Seal || Spirit.Motion==MoveKind::Echo;
    const float Pct=Cast ? Spirit.Phase(Spirit.Motion) : 0;
    Place(15,Cast,GetActorLocation()+GetActorForwardVector()*(40+30*Pct)+FVector(0,0,27),GetActorRotation().Yaw,
          .11+.65*FMath::Sin(PI*Pct),90);
    for (int I=0;I<2;I++)
    {
        const bool Fitted=WindSigns.Num()==2 && WindSigns[I].IsValid();
        if (Fitted)
        {
            const bool Show=!WalkIn && !Hall && !Gallery && !Depth() && (!I || Routes(Progress).UpperVent);
            auto* Sign=WindSigns[I].Get();
            if (Sign->IsVisible()!=Show) Sign->SetVisibility(Show);
            if (auto* Metal=WindMetal[I].Get())
            {
                // Keep the original opaque draw outside the west dial. Hysteresis
                // prevents mesh state changes when walking along the boundary.
                if (!I && WindNearSilk && WindFarSilk)
                {
                    const auto Footing=GetActorLocation();
                    const bool WasNear=Metal==WindNearSilk.Get();
                    const double Range=WasNear ? 675. : 575.;
                    const bool Near=Show && FVector::DistSquared2D(Footing,Court::Wind)<Range*Range &&
                        Footing.Z>100. && Footing.Z<840.;
                    if (Near!=WasNear)
                    {
                        Metal=Near ? WindNearSilk.Get() : WindFarSilk.Get();
                        WindMetal[I]=Metal;
                        Metal->SetScalarParameterValue(TEXT("LiftReady"),WindReady[I] ? 1.f : 0.f);
                        Sign->SetMaterial(0,Metal);
#if !UE_BUILD_SHIPPING
                        if (Capturing || FParse::Param(FCommandLine::Get(),TEXT("JinCiRangfengStudy")))
                            UE_LOG(LogTemp,Display,TEXT("JC_RANGFENG_SWITCH near=%d bound=%d"),
                                int(Near),int(Sign->GetMaterial(0)==Metal));
#endif
                    }
                    if (!Near) WindFocus=FVector::ZeroVector;
                    else if (!WindFocus.Equals(Footing,.05))
                    {
                        WindFocus=Footing;
                        Metal->SetVectorParameterValue(TEXT("WindTarget"),
                            FLinearColor(Footing.X,Footing.Y,Footing.Z,0.f));
                    }
                }
                const bool Eligible=Show && FVector::DistSquared2D(GetActorLocation(),I ? Court::Vent : Court::Wind)<240.*240. &&
                    Nearby()==(I ? Action::Up : Action::Lift);
                if (Eligible!=WindReady[I])
                {
                    WindReady[I]=Eligible;
                    Metal->SetScalarParameterValue(TEXT("LiftReady"),Eligible ? 1.f : 0.f);
#if !UE_BUILD_SHIPPING
                    if (Capturing)
                        UE_LOG(LogTemp,Display,TEXT("JC_FENGJIN_LIGHT site=%d ready=%.0f"),
                            I,Metal->K2_GetScalarParameterValue(TEXT("LiftReady")));
#endif
                }
            }
            if (bool(Sign->CastShadow)==PerformanceMode) Sign->SetCastShadow(!PerformanceMode);
        }
        const FVector Source=I==0 ? Court::Wind : Court::Vent;
        for (int J=0;J<2;J++)
        {
            const float T=FMath::Frac(Time*.53f+.5f*J);
            Place(17+2*I+J,!Fitted && (!I || Low),Source+FVector(0,0,26+T*158),Time*60,.45+.82*(1-T));
        }
    }
    for (int I=0;I<3;I++)
    {
        const auto Base=I==0 ? Court::South : I==1 ? Court::North : Court::Pillar;
        const bool Open=I==0 ? Progress.Phase!=PondPhase::Flooded :
            I==1 ? Progress.Phase==PondPhase::Draining || Low : Progress.PillarReady;
        const bool LowWheel=(I==0 && SouthSeal.IsValid()) || (I==1 && WinchFace.IsValid()) || (I==2 && PillarBase.IsValid());
        Place(21+3*I,!LowWheel,Base+FVector(0,0,10),0,.74);
        Place(22+3*I,!Open && !LowWheel,Base+FVector(0,0,87),Time*25,.56);
        Place(23+3*I,Open && !LowWheel,Base+FVector(0,0,87),-Time*25,.57);
    }
    for (int I=0;I<CollisionPosts.Num();I++)
    {
        const bool Active=I<2 ? Progress.Phase==PondPhase::CrossingOpen && !Bells[I].Cleared() : Low;
        if (auto* Post=CollisionPosts[I].Get(); Post && Post->GetActorEnableCollision()!=Active)
            Post->SetActorEnableCollision(Active);
    }
    const float LiftHeight=Riding ? FMath::SmoothStep(0.f,JinCi::ReturnLift::Duration,RideTime) : Hoist.HeightFraction();
    const bool InCourt=!WalkIn && !Gallery && !Hall;
    const bool PalaceVisible=Low && InCourt;
    if (auto* Leaves=WaterLilies.Get())
        PalaceActor->UpdateCanal(Leaves->GetComponentLocation().Z,InCourt && Depth()<2,Low);
    if (PalaceActor->IsHidden()==PalaceVisible) PalaceActor->SetActorHiddenInGame(!PalaceVisible);
#if !UE_BUILD_SHIPPING
    // Optional 30 Hz reel captures the live GPU skin and the real drain
    // curve. Only the test copy of the encounter is staged for the camera.
    if (PalaceVisible && Capturing && Stage==370 && TestInput>0)
    {
        const int Take=FMath::Min(4,(TestInput-1)/41);
        auto Study=Below;
        Study.Level=Take<=2 ? Take : Take-2;
        Study.Drain=0;
        auto& Animal=Study.Foes[5];
        Animal.Mist=300;
        Animal.X=Animal.Y=Animal.Warning=Animal.Duration=Animal.Recover=0;
        Animal.Yaw=-35;
        PalaceActor->Refresh(3,true,false,Puzzle,Study,0.f,GalleryFlow,0);
        if (TestInput%41==1) UE_LOG(LogTemp,Display,TEXT("JC_TARN_VIEW shot=%d water=%d"),Take,int32(Study.Height()));
    }
    else if (PalaceVisible && Capturing && Stage==171 && TestInput>0)
    {
        const int Frame=TestInput-1;
        const int Shot=Frame/114;
        const float T=FMath::Max(0,Frame%114-24)/30.f;
        auto Study=Below;
        Study.Level=Shot==0 ? 0 : Shot==3 ? 2 : 1;
        Study.Drain=Shot==2 ? 3.f-T : 0.f;
        auto& Animal=Study.Foes[5];
        Animal.Mist=300;
        Animal.X=Animal.Y=Animal.Warning=Animal.Duration=Animal.Recover=0;
        Animal.Yaw=-35;
        if (Shot<2)
        {
            Animal.X=(T-1.5f)*46;
            Animal.Y=-Animal.X*.7f;
        }
        if (Shot==3)
        {
            Animal.Duration=1.5f;
            Animal.Warning=FMath::Max(0.f,2.16f-T);
        }
        PalaceActor->Refresh(3,true,false,Puzzle,Study,T+Shot*3.f,GalleryFlow,0);
    }
    else
    // Only fix the pose for the six art cameras. Leave the actual encounter,
    // player, and time progression untouched. Hide water in the last pair.
    if (PalaceVisible && Capturing && Stage>=142 && Stage<=153)
    {
        const int View=(Stage-142)/2;
        auto Study=Below;
        Study.Level=View<2 ? 2 : View==2 ? 0 : 1;
        Study.Drain=0;
        auto& Animal=Study.Foes[5];
        Animal.Mist=300;
        Animal.X=Animal.Y=Animal.Warning=Animal.Duration=Animal.Recover=0;
        Animal.Yaw=-35;
        const float Clock=View==5 ? .96f : .0f;
        PalaceActor->ShowStudyWater(View<4);
        PalaceActor->Refresh(3,true,false,Puzzle,Study,Clock,GalleryFlow,0);
        if (Stage%2 && StageTime==0)
            UE_LOG(LogTemp,Display,TEXT("JC_MIRE_VIEW index=%d surface=%d time=%.2f pool=%d"),
                View,int32(Study.Height()),Clock,int32(View<4));
    }
    else
#endif
    if (PalaceVisible) PalaceActor->Refresh(Depth(),Low,Progress.HasWedge,Puzzle,Below,Time,GalleryFlow,
        285.f*(Riding<0 ? 1-LiftHeight : LiftHeight),Measuring ? &CupMenu.Stream : nullptr);
    Place(16,Low && Puzzle.Aligned(),Court::Wedge+FVector(0,0,30),0,1.37+.09*FMath::Sin(3*Time));
}

void ACourtRunner::Flash(const FString& Message,float Seconds)
{
    PageNotice=-1;
    Notice=Message;
    MessageFor=Seconds;
}

FVector ACourtRunner::FocusPoint(int Id) const
{
    if (Id==23) return River::Paper+FVector(0,0,110);
    if (Id>=14 && Id<23)
    {
        const auto& F=Watch.Foes[Id-14];
        return FVector(F.X,F.Y,F.Z+(Id==16 ? 186 : 110));
    }
    if (Id==13) return Lotus::Core;
    if (Id>=10 && Id<=12) return FVector(Canopy::KnotX(Id-10),Canopy::KnotY(Id-10),4785);
    if (Id==8 || Id==9) return FVector(Crown.Birds[Id-8].X,Crown.Birds[Id-8].Y,4760);
    if (Id>=2 && Id<8)
    {
        const auto& F=Below.Foes[Id-2];
        const double Z=Id==7 ? FMath::Max(98.f,Below.Height()+55) : 115;
        return Palace::Origin(Palace::Zone(Id-2))+FVector(F.X,F.Y,Z);
    }
    const int Index=FMath::Clamp(Id,0,1);
    const auto& Seal=Seals[Index];
    const double Step=Seal.Step(Bells[Index].Warning);
    return Court::Guardian[Index]+FVector(Seal.X*Step,Seal.Y*Step,110);
}

namespace
{
    FRotator LockView(FVector Actor,FVector Aim,bool AtLotus)
    {
        double Pitch=-13;
        if (AtLotus)
        {
            // Keep the face below the banner at close range. Floor height,
            // rather than jumping, biases the view back towards the seal.
            const FVector Local=Actor-Lotus::Center;
            const double Floor=ASanctumHall::Height(Local.X,Local.Y);
            Pitch=FMath::Clamp(6.5-(Local.Size2D()-240)*.023-Floor*.033,-9.,7.);
        }
        return FRotator(Pitch,Aim.Rotation().Yaw,0);
    }
}

bool ACourtRunner::CanSee(int Id,float Range,float Height) const
{
    if (Id==23)
        return WalkIn && FVector::Dist2D(GetActorLocation(),River::Paper)<=Range &&
            !GetWorld()->LineTraceTestByChannel(GetActorLocation()+FVector(0,0,32),FocusPoint(23),
                ECC_Visibility,FCollisionQueryParams(NAME_None,false,this));
    if (WalkIn) return false;
    if (Id>=14 && Id<23) return Watch.CanSee(Id-14,GateSense(Id-14),Range);
    if (Id==13)
    {
        if (!Hall || !Boss.Fighting() || FVector::Dist2D(GetActorLocation(),Lotus::Center)>Range) return false;
        return !GetWorld()->LineTraceTestByChannel(GetActorLocation()+FVector(0,0,36),Lotus::Core,ECC_Visibility,
            FCollisionQueryParams(NAME_None,false,this));
    }
    if (Id>=8 && Id<=12)
    {
        if (!Gallery || (Id>=10 ? (!Crown.CanDelay() || Id-10!=Crown.Active) : !Crown.Birds[Id-8].Mist)) return false;
        const auto P=FocusPoint(Id);
        const auto At=GetActorLocation();
        return FVector::Dist2D(At,P)<=Range && FMath::Abs(At.Z-P.Z)<310 &&
            !GetWorld()->LineTraceTestByChannel(At+FVector(0,0,42),P,ECC_Visibility,FCollisionQueryParams(NAME_None,false,this));
    }
    if (Id>=2 && Id<8)
    {
        const auto P=FocusPoint(Id);
        const auto At=GetActorLocation();
        if (Palace::Zone(Id-2)!=Depth() || !Below.Foes[Id-2].Mist ||
            FVector::Dist2D(At,P)>Range || FMath::Abs(P.Z-At.Z)>420) return false;
        return !GetWorld()->LineTraceTestByChannel(At+FVector(0,0,40),P,ECC_Visibility,
            FCollisionQueryParams(NAME_None,false,this));
    }
    if (Id<0 || Id>=2 || Progress.Phase!=PondPhase::CrossingOpen || Bells[Id].Cleared()) return false;
    const auto At=GetActorLocation();
    if (FVector::Dist2D(At,Court::Guardian[Id])>Range || FMath::Abs(At.Z-90-Court::Guardian[Id].Z)>Height) return false;
    return !GetWorld()->LineTraceTestByChannel(At+FVector(0,0,30),Court::Guardian[Id]+FVector(0,0,110),
        ECC_Visibility,FCollisionQueryParams(NAME_None,false,this));
}

int ACourtRunner::ChooseBell(float Range) const
{
    if (Locked>=0) return CanSee(Locked,Range) ? Locked : -1;
    const auto Forward=GetControlRotation().Vector().GetSafeNormal2D();
    double Best=-1;
    int Id=-1;
    for (int I=0;I<24;++I)
    {
        if (!CanSee(I,Range)) continue;
        const auto Delta=FocusPoint(I)-GetActorLocation();
        const double Angle=FVector::DotProduct(Forward,Delta.GetSafeNormal2D());
        const double Score=Angle-.28*Delta.Size2D()/Range;
        if (Angle>0 && Score>Best) { Best=Score; Id=I; }
    }
    return Id;
}

int ACourtRunner::WoodCandidate() const
{
    if (Progress.Phase!=PondPhase::CrossingOpen) return -1;
    for (int I=0;I<2;++I)
    {
        const FVector D=GetActorLocation()-Court::Guardian[I];
        if (Seals[I].Available(Bells[I].Warning,D.X,D.Y) && CanSee(I,320,110)) return I;
    }
    return -1;
}

int ACourtRunner::QuietBell() const
{
    if (Quiet)
        for (int I=0;I<2;++I)
            if (CanSee(I,175,110) && Bells[I].Warning<=0 && GetActorLocation().Y>Court::Guardian[I].Y) return I;
    return -1;
}

int ACourtRunner::NearHead() const
{
    const auto At=GetActorLocation();
    for (int I=0;I<4;++I)
        if (FMath::Abs(At.Z-90-Court::Columns[I].Z)<110 && FVector::Dist2D(At,Court::Columns[I])<180) return I;
    return -1;
}

void ACourtRunner::Pour(int Key)
{
    if (!Measuring) return;
    if (!Puzzle.Pour(Key)) return;
    UE_LOG(LogTemp,Display,TEXT("JC_LIUZHAN_STEP key=%d large=%d small=%d solved=%d"),
        Key,Puzzle.Large,Puzzle.Small,int(Puzzle.Solved()));
    if (Puzzle.Solved())
    {
        Measuring=false;
        Sound(Cue::Clear,GetActorLocation());
        Flash(TEXT("双杯归衡  ·  旁渠排水"));
    }
}

FString ACourtRunner::EastLockAdvice() const
{
    if (!JinCiGarden::Variant().Lvmu || !SideTimber.IsValid() || Pad.UsingPad || Quiet || Locked>=0 ||
        !Controller || WalkIn || Hall || Gallery || Depth() || Progress.Phase!=PondPhase::CrossingOpen ||
        !Remaining() || (Intro.Lessons&1)) return {};
    const auto P=GetActorLocation();
    const int Key=Mingliang::EastWalk(P.X,P.Y,P.Z,Controller->GetControlRotation().Yaw,GetCharacterMovement()->IsMovingOnGround());
    if (Key==Mingliang::OffWalk) return {};
    if (Key==Linglan::Centre) return TEXT("先回到廊心，再靠近阵卫");
    double Range=1.e6;
    for (int I=0;I<2;++I)
        if (!Bells[I].Cleared()) Range=FMath::Min(Range,FVector::Dist2D(P,Court::Guardian[I]));
    if (Range>Zhongbai::LockRange)
        return FString::Printf(TEXT("距锁定范围还差 %.1f 米"),FMath::CeilToInt((Range-Zhongbai::LockRange)*.1)*.1);
    if (EastLockTarget<0 || EastLockTarget>=2)
        return TEXT("面向阵卫，避开遮挡后再锁定");
    if (JinCiGarden::Variant().Chengfang)
    {
        const auto* PC=Cast<APlayerController>(Controller);
        if (PC && PC->PlayerCameraManager)
        {
            // The shoulder camera is offset from the pawn. Measure from
            // the actual eye, without changing the lock cone or tracing again.
            const auto* Camera=PC->PlayerCameraManager.Get();
            const auto Aim=Camera->GetCameraRotation().UnrotateVector(
                FocusPoint(EastLockTarget)-Camera->GetCameraLocation());
            const double Half=FMath::DegreesToRadians(.5*Camera->GetFOVAngle());
            if (Half>0. && FMath::Abs(Aim.Y)>.85*FMath::Max(0.,Aim.X)*FMath::Tan(Half))
                return FString::Printf(TEXT("%s在%s侧    ·    按 F 锁定"),
                    EastLockTarget ? TEXT("西卫") : TEXT("东卫"),Aim.Y>0. ? TEXT("右") : TEXT("左"));
        }
    }
    return EastLockTarget ? TEXT("按 F 锁定西卫    ·    也可按住 Ctrl 缓行绕后") :
        TEXT("按 F 锁定东卫    ·    也可按住 Ctrl 缓行绕后");
}

int ACourtRunner::SealGap() const
{
    if (WalkIn && Locked==23 && !Pad.UsingPad && JinCiGarden::Variant().Shilu)
        return Zhongbai::Gap(FVector::Dist2D(GetActorLocation(),River::Paper));
    if (Locked<0 || Locked>=2 || !JinCiGarden::Variant().Zhongbai || Pad.UsingPad ||
        WalkIn || Hall || Gallery || Depth() || Progress.Phase!=PondPhase::CrossingOpen ||
        Bells[Locked].Cleared()) return -1;
    return Zhongbai::Gap(FVector::Dist2D(GetActorLocation(),Court::Guardian[Locked]));
}

void ACourtRunner::BeginMotion(MoveKind K,FVector Heading)
{
    if (!Spirit.Ready() || InGust || Wet>0 || !GetCharacterMovement()->IsMovingOnGround()) return;
    const int Aim=K==MoveKind::Seal ? ChooseBell(Zhongbai::Reach) : -1;
    if (K==MoveKind::Seal && Aim<0 && (SealGap()>0 ||
        (WalkIn && Locked==23 && !Pad.UsingPad && JinCiGarden::Variant().Shilu)))
    {
        Flash(TEXT("尚未施印    ·    气力保留"),.55f);
        return;
    }
    if (!Spirit.Start(K,Aim,ExtendedEcho))
    {
        Flash(K==MoveKind::Drink ? TEXT("泉囊已空，或生命已满") : TEXT("气力不足"),.8f);
        return;
    }
    if (K==MoveKind::Dodge)
        DodgeDirection=Heading.IsNearlyZero() ? GetActorForwardVector() : Heading.GetSafeNormal2D();
    if (K==MoveKind::Seal) Pulse=true;
    if (Aim>=0) SetActorRotation(FRotator(0,(FocusPoint(Aim)-GetActorLocation()).Rotation().Yaw,0));
    UE_LOG(LogTemp,Display,TEXT("JC_MOTION %d aim=%d"),int(K),Aim);
}

void ACourtRunner::UpdateWaterContact(float Dt,bool Open)
{
    const auto At=GetActorLocation();
    const double Seconds=Progress.Phase==PondPhase::Draining ? Drain+Dt : Drain;
    const double Level=FPondWake::Surface(FMath::Min(1.,Seconds/Court::Duration));
    const bool WasActive=WaterContact.Active();
    const bool WasWet=WaterContact.Immersed;
    const double Station=Xiyin::BankStation(At.Y,JinCiGarden::Variant().Qibo);
    const bool West=JinCiGarden::Variant().Tingzhao && At.X<=-3000. && Station>Xiyin::Edge && Station<=2950.;
    const int Slot=WaterContact.Update(At.X,At.Y,At.Z,Level,GetCharacterMovement()->IsMovingOnGround(),
        Open,Dt,StairWater.Num()==2,West);
    Wet=WaterContact.Immersed ? Wet+Dt : 0;
    // Pose updates both feet on the avenue after the IK pass.
    if (Prints.IsValid() && !(WalkIn && Dt>0 && Shoes.Avenue))
    {
        if (!Open || Level<0. || Shoes.Avenue)
        {
            Shoes={};
            if (Prints->IsVisible()) Prints->SetVisibility(false);
        }
        else
        {
            Shoes.Advance(Dt,At.X,At.Y,GetVelocity().X,WasWet,WaterContact.Immersed,
                WaterContact.Wading,WaterContact.Warning);
            Shoes.Tide=Level;
        }
    }
    const bool HadEdge=Bow.Active;
    if (WaterEdge.IsValid() && (HadEdge || WaterContact.Immersed || WaterContact.Wading))
        Bow.Tick(Dt,At.X,At.Y,At.Z,Level,WaterContact.Immersed || WaterContact.Wading);
    if (SprayMesh.IsValid() && (WasActive || WaterContact.Active() || HadEdge || Bow.Active))
        UpdateSpray(Slot,Level);
    const bool Active=WaterContact.Active();
    auto* SurfaceMesh=PoolSurface.Get();
    if (MovingPool && SurfaceMesh && (Active || WasActive))
    {
        // Clear both sets of parameters on the last frame, including a
        // teleport or rescue. No parameter updates on subsequent dry frames.
        if (Active || StairFinish)
        {
            static const FName Params[]={TEXT("Landing"),TEXT("StrideA"),TEXT("StrideB"),TEXT("StrideC")};
            for (int I=0; I<4; ++I)
            {
                const auto& R=WaterContact.Rings[I];
                const FLinearColor Event(R.X,R.Y,R.Age,R.Power);
                if (Active || ResidentWake) MovingPool->SetVectorParameterValue(Params[I],Event);
                if (StairFinish) StairFinish->SetVectorParameterValue(Params[I],Event);
            }
        }
        if (!ResidentWake && Active!=WasActive)
        {
            UMaterialInterface* Finish=Active ? static_cast<UMaterialInterface*>(MovingPool.Get()) : StillPool.Get();
            SurfaceMesh->SetMaterial(0,Finish);
            if (!StairFinish)
                for (auto& RefStep:StairWater)
                    if (auto* Sheet=RefStep.Get()) Sheet->SetMaterial(0,Finish);
        }
    }
#if !UE_BUILD_SHIPPING
    if ((Testing || Capturing) && (Slot>=0 || WasWet!=WaterContact.Immersed || WasActive!=Active))
    {
        if (Slot>0 && FParse::Param(FCommandLine::Get(),TEXT("JinCiTingzhaoStudy")))
        {
            const auto& R=WaterContact.Rings[Slot];
            UE_LOG(LogTemp,Display,TEXT("JC_TINGZHAO_RING player=%.2f,%.2f centre=%.2f,%.2f"),
                At.X,At.Y,R.X,R.Y);
        }
        if (ResidentWake)
        {
            int Rings=0;
            for (const auto Name:{TEXT("Landing"),TEXT("StrideA"),TEXT("StrideB"),TEXT("StrideC")})
                if (MovingPool->K2_GetVectorParameterValue(FName(Name)).B>=0.f) ++Rings;
            UE_LOG(LogTemp,Display,TEXT("JC_YINPU_POOL rings=%d"),Rings);
            if ((Rings>0)!=Active || !SurfaceMesh || SurfaceMesh->GetMaterial(0)!=MovingPool.Get())
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL first ripple or residual wake"));
        }
        UE_LOG(LogTemp,Display,TEXT("JC_TABO slot=%d warning=%d wet=%d tide=%.2f x=%.1f y=%.1f z=%.1f active=%d bound=%d"),
            Slot,int(WaterContact.Warning),int(WaterContact.Immersed),Level,At.X,At.Y,At.Z,int(Active),
            int(SurfaceMesh && MovingPool && SurfaceMesh->GetMaterial(0)==MovingPool.Get()));
    }
#else
    (void)Slot;
    (void)WasWet;
#endif
}

void ACourtRunner::UpdateSilt(float Dt,bool Exposed)
{
    if (!SiltVisible || !BedFinish.IsValid()) return;
    const bool WasActive=Trail.Active();
    if (!Exposed)
    {
        if (!WasActive && !Trail.Held[0] && !Trail.Held[1]) return;
        Trail={};
    }
    else
    {
        Trail.Tick(Dt);
        const bool OnMud=SiltFloor.IsValid() && GetMovementBaseObject()==SiltFloor.Get() &&
            GetCharacterMovement()->IsMovingOnGround() && Spirit.Motion!=MoveKind::Dodge &&
            GetVelocity().SizeSquared2D()>25.*25.;
        for (int32 Foot=0;Foot<2;++Foot)
        {
            FVector Here=FVector::ZeroVector;
            float Yaw=0.f;
            const bool Down=OnMud && Visual.PlantedFoot(Foot,Here,Yaw);
            const int Slot=Trail.Plant(Foot,Down,float(Here.X),float(Here.Y),Yaw);
#if !UE_BUILD_SHIPPING
            if (Slot>=0 && (Capturing || Testing))
                UE_LOG(LogTemp,Display,TEXT("JC_NIZONG_STEP id=%d foot=%d x=%.2f y=%.2f yaw=%.2f quiet=%d"),
                    Slot,Foot,Here.X,Here.Y,Yaw,int(Quiet));
#else
            (void)Slot;
#endif
        }
    }
    if (!WasActive && !Trail.Active()) return;
    static const FName Names[]={TEXT("SiltStep0"),TEXT("SiltStep1"),TEXT("SiltStep2"),
        TEXT("SiltStep3"),TEXT("SiltStep4"),TEXT("SiltStep5")};
    static_assert(UE_ARRAY_COUNT(Names)==FSiltTrail::Count);
    FBox2D Box(ForceInit);
    for (int I=0;I<FSiltTrail::Count;++I)
    {
        const auto& M=Trail.Marks[I];
        if (M.Age>=0) Box+=FVector2D(M.X,M.Y);
        BedFinish->SetVectorParameterValue(Names[I],FLinearColor(M.X,M.Y,M.Age,M.Yaw));
    }
    const auto Mid=Box.bIsValid ? Box.GetCenter() : FVector2D::ZeroVector;
    const float Reach=Box.bIsValid ? float(Box.GetExtent().GetMax()+75.) : 0.f;
    BedFinish->SetVectorParameterValue(TEXT("SiltWindow"),FLinearColor(Mid.X,Mid.Y,Reach,0));
}

void ACourtRunner::Advance(float Dt)
{
    Time+=Dt;
#if !UE_BUILD_SHIPPING
    // Hold the encounter at mid water but let the swimming cycle run.
    if (FixedView && (Depth()==3 || Gallery)) return;
#endif
    auto Reduce=[Dt](float& Clock){ Clock=FMath::Max(0.f,Clock-Dt); };
    Reduce(FlashFor); Reduce(Turning); Reduce(WaveGap);
    if (Hall && (!Boss.Fighting() || AskExit || Passage>0))
    {
        if (WaterContact.Active() || WaterContact.Warning || WaterContact.Immersed) UpdateWaterContact(0,false);
        Reduce(Passage);
        BattleStep(Dt,false);
        return;
    }
    const auto Pos=GetActorLocation();
    const bool InPond=FMath::Abs(Pos.X)<3000 && FMath::Abs(Pos.Y)<3000;
    // Remember a missed jump only until the player leaves the landing area.
    // Walking under the gallery from the bank must not count as a fall.
    if (JumpTrim.IsValid() && !WalkIn && !Hall && !Gallery && !InGust &&
        Progress.Phase==PondPhase::Flooded && !Pad.UsingPad && Pos.Z<984. &&
        Pos.X> -2630. && Pos.X< -1350. && FMath::Abs(Pos.Y-Guosun::Centre)<450.)
    {
        if (Guosun::Guide(Pos.X,Pos.Y,Pos.Z,0.,0.,GetCharacterMovement()->IsMovingOnGround(),Quiet).State==Guosun::Cue::Recover)
            MissedGap=true;
    }
    else MissedGap=false;
    UpdateWaterContact(Dt,!WalkIn && !Hall && !Gallery && !Routes(Progress).MainGate);
    if (!WalkIn && !Hall && !Gallery && Surface && Surface->NorthOpen() &&
        Houquan::Missed(Pos.X,Pos.Y,Pos.Z,Surface->SpringOpen()))
    {
        Pass({Houquan::Crest+140.,Houquan::Y,Houquan::Top},180,TEXT("返回殿后格窗  ·  沿坡回到殿前"));
        return;
    }
    if (IsDeepWaterFatal(Progress,int32(Wet*1000)) || Pos.Z<Palace::Third.Z-400)
    {
        ReturnToStart(false);
        Flash(TEXT("水声渐远  ·  回到安全处"));
        return;
    }
    // The bridge is 510 x 6000 at z=900. Keep the deck through a jump
    // and retract it only when the 35 cm capsule has cleared the edges.
    const bool AboveDeck=FMath::Abs(Pos.X-300)<290 && FMath::Abs(Pos.Y)<3035 && Pos.Z>880;
    if (HoldCrossing && !AboveDeck)
    {
        HoldCrossing=false;
        Sync();
        UE_LOG(LogTemp,Display,TEXT("JC_BRIDGE retracted after exit"));
    }
    if (Progress.Phase==PondPhase::Draining)
    {
        Drain=FMath::Min(Court::Duration,Drain+Dt);
        if (Drain>=Court::Duration)
        {
            HoldCrossing=AboveDeck;
            Apply(Progress,PondAction::FinishDrain);
            UpdateWaterContact(0,false);
            UE_LOG(LogTemp,Display,TEXT("JC_DRAINED"));
        }
        Sync();
    }
    auto* Move=GetCharacterMovement();
    const bool Sliding=Spirit.Motion==MoveKind::Dodge && Move->IsMovingOnGround();
    // The bottom two return treads were inside the old low-Z mud volume.
    // Keep air control and map fallbacks, but respect solid stairs on landing.
    const bool Mud=InPond && Pos.Z<-550 && (!SiltFloor.IsValid() || !Move->IsMovingOnGround() ||
        GetMovementBaseObject()==SiltFloor.Get());
    Move->MaxWalkSpeed=Sliding ? 890 : (Wet>0 || Quiet) ? 240 : (Mud ? 420 : 600);
    if (Hall) Move->MaxWalkSpeed*=Boss.SpeedScale();
    if (Sliding)
    {
        Move->Velocity=DodgeDirection*890;
        AddMovementInput(DodgeDirection);
    }
    const bool Impact=Spirit.Step(Dt) && CanSee(Spirit.Aim,Zhongbai::Reach);
    if (Hall)
    {
        if (FixedView && FinalOnly)
        {
            LotusActor->Refresh(Boss,Time,Dt);
            return;
        }
        BattleStep(Dt,Impact && Spirit.Aim==13);
        if (Locked>=0 && !CanSee(Locked,1600)) Locked=-1;
        return;
    }
    if (WalkIn)
    {
        Reduce(Passage);
        LessonStep(Dt,Impact && Spirit.Aim==23);
        const FVector Sole=GetActorLocation()-FVector(0,0,GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
        const float Splash=WalkIn->UpdateChannels(Sole,Move->IsMovingOnGround(),Quiet,Dt);
        if (Splash>0.f) Sound(Cue::Splash,Sole,Splash);
        WalkIn->UpdateTiles(GetActorLocation(),Passage<=0 && Move->IsMovingOnGround(),
            GetVelocity().SizeSquared2D()>1.,Quiet,Volume,Dt);
        if (WalkIn->AdvanceMeasure(Dt))
        {
            const auto& Cups=WalkIn->Measure();
            // The live objective shows the result until the next pour or departure.
            // A timed result banner would survive an immediate restart.
            if (WalkIn->NearMeasures(GetActorLocation()))
                Sound(Cue::Clear,GetActorLocation(),.55f);
            UE_LOG(LogTemp,Display,TEXT("JC_LIANGQUAN_STOP large=%d small=%d"),Cups.TargetLarge,Cups.TargetSmall);
        }
        if (Locked>=0 && !CanSee(Locked,850)) Locked=-1;
        if (Sliding && Spirit.Ready()) Move->StopMovementImmediately();
        return;
    }
    // Only completed actions count. Keep the existing lesson bits so a
    // revisit to the paper doll picks up the missing individual actions.
    const int PriorLessons=Intro.Lessons;
    if (Impact && Spirit.Aim>=14) GateHit(Spirit.Aim-14,25);
    else if (Impact && Spirit.Aim>=8) LoftHit(Spirit.Aim);
    else if (Impact && Spirit.Aim>=2) DeepHit(Spirit.Aim-2,25);
    else if (Impact)
    {
        Intro.Teach(1);
        auto& B=Bells[Spirit.Aim];
        B.Clean(25);
        FlashFor=.36f;
        EffectLocation=Court::Guardian[Spirit.Aim]+FVector(0,0,118);
        if (B.Cleared()) Flash(TEXT("阵卫归静"));
        UE_LOG(LogTemp,Display,TEXT("JC_SEAL bell=%d mist=%d"),Spirit.Aim,B.Mist);
    }
    GateStep(Dt);
    DeepStep(Dt);
    if (BackFromLoft && (GetActorLocation().Z<1460. || InGust || Intro.Has(5))) BackFromLoft=false;
    if (Gallery && Passage<=0) LoftStep(Dt);
    if (Sliding && Spirit.Ready()) Move->StopMovementImmediately();
    ExposedBells=0;
    for (int I=0;I<2;++I)
    {
        auto& B=Bells[I];
        auto& Seal=Seals[I];
        if (B.Cleared())
        {
            Seal.Armed=false;
            Reduce(Seal.Falling);
            continue;
        }
        const bool Close=CanSee(I,320,110);
        if (Close && !Seal.Armed) ExposedBells|=1<<I;
        Reduce(B.Recover);
        if (B.Warning>0)
        {
            Reduce(B.Warning);
            if (B.Warning>0) continue;
            if (Seal.Stomp())
            {
                B.Clean(100);
                Sound(Cue::Clear,Court::Guardian[I]);
                Flash(Remaining() ? TEXT("阵卫坠渊  ·  尚余一尊") : TEXT("双卫归静  ·  到绞盘前按 E"));
                UE_LOG(LogTemp,Display,TEXT("JC_XIUMU_FALL id=%d life=%d remaining=%d"),I,Spirit.Life,Remaining());
                continue;
            }
            B.Recover=1.5f;
            const auto Result=Spirit.Wave(B,Close);
            UE_LOG(LogTemp,Display,TEXT("JC_WAVE bell=%d result=%d life=%d mist=%d"),I,int(Result),Spirit.Life,B.Mist);
            if (Result==WaveResult::Reflected)
            {
                Intro.Teach(2);
                Flash(TEXT("回响  ·  反冲成功"),.9f);
                FlashFor=.36f;
                EffectLocation=Court::Guardian[I]+FVector(0,0,118);
            }
            else if (Result==WaveResult::Evaded) { Intro.Teach(3); Flash(TEXT("避开钟波"),.7f); }
            else if (Result==WaveResult::Hurt) Flash(TEXT("钟波    −20"),.8f);
            if (!Spirit.Life)
            {
                ReturnToStart(false);
                Flash(TEXT("退回南台  ·  已解开的阵卫保持归静"));
                return;
            }
        }
        else if (Close && !WaveGap && !B.Recover && (!Quiet || Pos.Y<=Court::Guardian[I].Y))
        {
            Sound(Cue::Chime,Court::Guardian[I],.68);
            const FVector D=Pos-Court::Guardian[I];
            Seal.Warn(D.X,D.Y);
            B.Warning=WoodSeal::Ring;
            WaveGap=.81f;
        }
    }
    if (Locked>=0 && !CanSee(Locked,850)) Locked=-1;
    else if (Locked>=0 && Locked<2) Intro.Teach(0);
    // Use the same sight test and facing score as F. Skip off-route frames
    // and never issue a second query from the HUD.
    EastLockTarget=-1;
    if (JinCiGarden::Variant().Lvmu && SideTimber.IsValid() && !Pad.UsingPad && !Quiet &&
        Locked<0 && !(Intro.Lessons&1) && Progress.Phase==PondPhase::CrossingOpen)
    {
        const auto At=GetActorLocation();
        if (At.X>=Court::Guardian[0].X-Zhongbai::LockRange && At.X< -325. &&
            At.Y>=3160. && At.Y<=3840. && FMath::Abs(At.Z-990.)<=40.)
            EastLockTarget=ChooseBell(Zhongbai::LockRange);
    }
    if (Intro.Lessons!=PriorLessons)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_TOWER_LESSON old=%d learned=%d"),PriorLessons,Intro.Lessons);
    }
}

void ACourtRunner::UpdateLotusRest()
{
    if (Progress.Phase!=PondPhase::Exposed || WalkIn)
    {
        LotusRest=false;
        return;
    }
    const FVector At=GetActorLocation();
    if (LotusRest)
    {
        // Reaching the offering hall again supersedes the bridge checkpoint.
        if (FVector::DistSquared2D(At,River::Home)<=360.*360. &&
            FMath::Abs(At.Z-90.-River::Home.Z)<45. && AtRest()) LotusRest=false;
        return;
    }
    if (!BridgeGuide::OnLotus(Progress,At.X,At.Y,At.Z) || !AtRest()) return;
    LotusRest=true;
    Flash(TEXT("飞梁莲心  ·  返回点已更新"),1.65f);
    UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_REST x=%.1f y=%.1f z=%.1f"),At.X,At.Y,At.Z);
}

bool ACourtRunner::SurfaceCalm() const
{
    for (const auto& B:Bells)
        if (!B.Cleared() && (B.Warning>0 || B.Recover>0)) return false;
    if (Watch.Combat()) return false;
    for (const auto& F:Watch.Foes)
        if (F.Mist && (F.Alert>=30 || F.Mode==JinCi::GateMode::Investigate ||
                       F.Mode==JinCi::GateMode::Search)) return false;
    return true;
}

FString ACourtRunner::LotusCue(double Yaw) const
{
    const FVector P=GetActorLocation();
    if (!JinCiGarden::Variant().Liuhen || Pad.UsingPad || WalkIn || Won || Depth() ||
        !BridgeGuide::AtFork(Progress,P.X,P.Y,P.Z) || P.Z<52. || P.Z>142. ||
        !RestAllowed() || !SurfaceCalm()) return {};
    if (LotusRest) return TEXT("莲心返回点已启用");
    if (BridgeGuide::OnLotus(Progress,P.X,P.Y,P.Z)) return TEXT("停步设置返回点");
    if (JinCiGarden::Variant().Beiyin && Routes(Progress).UpperVent &&
        Linglan::LeavingFork(P.X,P.Y,GetVelocity().X,GetVelocity().Y)) return {};
    const auto Cue=BridgeGuide::ToLotus(P.X,P.Y,Yaw);
    static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
                               TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    return FString::Printf(TEXT("返回区 %.1f m  ·  按 %s"),.1*Cue.Decimetres,Keys[Cue.Key]);
}

bool ACourtRunner::RestAllowed() const
{
    const auto* Movement=GetCharacterMovement();
    if (!Movement || !Movement->IsMovingOnGround() ||
        !Spirit.Ready() || Locked>=0 || InGust || Riding || Passage>0 || PendingDrop>=0 ||
        PlungeArmed || Wet>0 || Hall || Gallery || Turning>0 || Measuring ||
        Progress.Phase==JinCi::PondPhase::Draining) return false;

    return true;
}

bool ACourtRunner::AtRest() const
{
    if (!RestAllowed() || GetVelocity().SizeSquared2D()>2500) return false;
    // Test feet against actual walkable levels, not just plan distance.
    const FVector Feet=GetActorLocation()-FVector(0,0,90);
    auto Near=[&](const FVector& Anchor,double Radius)
    {
        return FMath::Abs(Feet.Z-Anchor.Z)<=45 &&
               FVector::DistSquared2D(Feet,Anchor)<=Radius*Radius;
    };
    if (WalkIn)
        return Intro.Warning<=0 && (Near(River::Gate,360) || Near(River::Paper,760));

    const int Room=Depth();
    if (Room)
    {
        const auto I=Sense();
        if (I.Water || Below.Drain>0 || Below.Hold>0) return false;
        // The cistern encounter starts at entry, even during the newt's
        // initial silent patrol. Only the cleared room has safe landings.
        if (Room==3)
            return Below.Won() && (Near(Palace::Third+FVector(0,1260,270),225) ||
                                   Near(Palace::Third+Palace::Lift,210));

        // B1 and B2 share the simulation. Check only live actors on this
        // floor. Active search and recovery still belong to the encounter.
        for (int Id=0;Id<5;++Id)
        {
            const auto& F=Below.Foes[Id];
            if (Palace::Zone(Id)!=Room || !F.Mist) continue;
            if (F.Warning>0 || F.Recover>0 || F.Alert>=30 ||
                (F.Mode!=JinCi::UnderMode::Patrol && F.Mode!=JinCi::UnderMode::Return))
                return false;
        }
        if (Room==1) return Near(Palace::First+Palace::Altar,355);
        if (Room==2)
            return (GalleryFlow<=0 || GalleryFlow>=1) &&
                   (Near(Palace::Second+FVector(0,1160,20),245) ||
                    Near(Palace::Second+Palace::Cups,210));
        return false;
    }

    if (!SurfaceCalm()) return false;

    if (Near(River::Home,360) || Near(River::Return,220)) return true;
    if (Progress.Phase==JinCi::PondPhase::CrossingOpen)
        return Near(Court::South,230);
    if (Progress.Phase!=JinCi::PondPhase::Exposed) return false;
    return Near(Court::North,230) || Near(FVector(0,0,7),BridgeGuide::LotusRadius) || Near(Lotus::Return,325);
}

void ACourtRunner::Controls(APlayerController& PC,float Dt)
{
    // A menu, combat action or other early return cancels a pending approach.
    const auto PreviousWind=WindHold;
    WindHold={};
    if (!PrepareInput(PC)) return;
    if (HeadReset>0 && !Intermission && PC.WasInputKeyJustPressed(EKeys::Escape))
    {
        HeadReset=0;
        Flash(TEXT("已取消复位  ·  保留四首朝向"),.8f);
        return;
    }
    if (PauseControls(PC)) return;
    if (Riding || (Hall && BattleControls(PC))) return;
    auto Tap=[&](FKey K)
    {
        const bool Pressed=PC.WasInputKeyJustPressed(K);
#if !UE_BUILD_SHIPPING
        // These unattended lift replays never inject Shift. A host modifier
        // arriving between two scripted events must not move the pawn.
        if (Pressed && (K==EKeys::LeftShift || K==EKeys::RightShift))
        {
            static const bool LiftReplay=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuitingStudy")) &&
                FParse::Param(FCommandLine::Get(),TEXT("JinCiYananStudy")) &&
                FParse::Param(FCommandLine::Get(),TEXT("unattended"));
            if (LiftReplay)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_YANAN_EXTRA_SHIFT frame=%llu"),GFrameCounter);
                return false;
            }
        }
#endif
        return Pressed;
    };
    if (JourneyControls(PC)) return;
    if (Measuring)
    {
        const bool Cancel=Tap(EKeys::Tab) || Tap(EKeys::Escape) || Pad.Cancel || Pad.Journal;
        const bool Confirm=Pad.Accept || Pad.Interact || Tap(EKeys::E) || Tap(EKeys::Enter);
        if (CupMenu.Stream.Active())
        {
            if (Cancel) CupMenu.Stream.Leave=true;
            return;
        }
        if (CupMenu.ResetPending)
        {
            if (Cancel) CupMenu.Select(CupMenu.Selection);
            else if (Confirm) CupMenu.Stream.Start(Puzzle,CupMenu.Accept());
            return;
        }
        if (Cancel) { Measuring=false; return; }
        if (Pad.Extra) { CupMenu={}; Pour(0); return; }
        if (Tap(EKeys::Zero)) { CupMenu.RequestReset(Puzzle); return; }
        if (Tap(EKeys::H)) { CupMenu.Hint(Puzzle); return; }
        if (Pad.NavX<0 || Pad.NavY<0 || Tap(EKeys::Left) || Tap(EKeys::Up))
            CupMenu.Select(CupMenu.Selection==1 ? 6 : CupMenu.Selection-1);
        if (Pad.NavX>0 || Pad.NavY>0 || Tap(EKeys::Right) || Tap(EKeys::Down))
            CupMenu.Select(CupMenu.Selection%6+1);
        if (Pad.Accept || Pad.Interact) { Pour(CupMenu.Accept()); return; }
        if (Confirm) { CupMenu.Stream.Start(Puzzle,CupMenu.Accept()); return; }
        const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six};
        for (int I=0;I<6;++I) if (Tap(Keys[I])) { CupMenu.Select(I+1); CupMenu.Stream.Start(Puzzle,I+1); break; }
        return;
    }
    if (!Hall && (Tap(EKeys::Tab) || Pad.Journal || (Reading && (Pad.Cancel || Tap(EKeys::Escape)))) && !InGust && GetCharacterMovement()->IsMovingOnGround() && !Wet)
    {
        Reading=!Reading;
        ShowPages=Reading && SelectedPage>=0;
        if (!Reading) SelectedPage=-1;
        GetCharacterMovement()->StopMovementImmediately();
        return;
    }
    if (Reading && (Tap(EKeys::C) || Pad.Extra)) SwitchCloak();
    if (Reading && (Pad.NavX || Tap(EKeys::Left) || Tap(EKeys::Right))) ShowPages=!ShowPages;
    if (Reading || Passage>0) return;
    if (!Hall && (Tap(EKeys::F9) || Tap(EKeys::F8) || Tap(EKeys::P)) && (Turning>0 || SaveFailed))
    {
        Flash(Turning>0 ? TEXT("请等兽首停稳") : TEXT("尚未保存，稍后重试"));
        return;
    }
    if (!Hall && Tap(EKeys::F9)) { Recover(); return; }
    if (!Hall && (Tap(EKeys::F5) || Pad.QuickSave)) { Remember(true,true); return; }
    if (!Hall && Tap(EKeys::F8)) { Recover(true); return; }
    if (!Hall && Tap(EKeys::P) && !InGust && GetCharacterMovement()->IsMovingOnGround())
    {
        if (Practice) { AskRestart=true; MessageFor=0; }
        else ListJourneys(true);
        GetCharacterMovement()->StopMovementImmediately();
        return;
    }
    if (!Hall && Tap(EKeys::R))
    {
        if (WalkIn) { Spirit={}; OpenApproach(false); }
        else ReturnToStart(false);
        return;
    }
    if (InGust || PendingDrop>=0) return;
    LeverHeld=HoldingInteraction(PC);
    Quiet=Pad.Slow || PC.IsInputKeyDown(EKeys::LeftControl) || PC.IsInputKeyDown(EKeys::RightControl);
    if (Pad.Lock || Tap(EKeys::F))
    {
        const bool PauseWave=Locked==23 && WalkIn && !Pad.Lock && !Pad.UsingPad &&
            JinCiGarden::Variant().Baiyi && Intro.StopPracticeWave();
        static const TCHAR* const MissedGuard=TEXT("未锁定阵卫");
        const bool Release=Locked>=0;
        Locked=Release ? -1 : Hall && CanSee(13,1450) ? 13 : ChooseBell(850);
        if (PauseWave) Flash(TEXT("练习已暂停  ·  已学招式保留"),1.1f);
        else if (Locked<0)
        {
            const bool Miss=!Release && !Pad.Lock && JinCiGarden::Variant().Langyi &&
                !EastLockAdvice().IsEmpty();
            Flash(Miss ? MissedGuard : TEXT("自由视角"),.65f);
        }
        else if (MessageFor>0 && Notice==MissedGuard) MessageFor=0;
    }
    if (Locked>=0 && (Pad.Cycle || Tap(EKeys::MouseScrollUp) || Tap(EKeys::MouseScrollDown)))
        for (int Offset=1;Offset<24;Offset++)
        {
            const int Next=(Locked+Offset*((Pad.Cycle>0 || Tap(EKeys::MouseScrollUp)) ? 1 : 23))%24;
            if (CanSee(Next,850)) { Locked=Next; break; }
        }
    float X,Y;
    PC.GetInputMouseDelta(X,Y);
    FRotator Look=PC.GetControlRotation();
    if (Locked>=0)
    {
        const auto Aim=FocusPoint(Locked)-GetActorLocation();
        Look=FMath::RInterpTo(Look,LockView(GetActorLocation(),Aim,Locked==13),Dt,10.f);
    }
    else
    {
        const float Frame=FMath::Min(.08f,Dt)*LookSpeed;
        // Hold to look down the return path. Never redirect a movement key
        // or compete with a mouse correction, a lock, or a practice wave.
        if (TurningToThirdChannel())
        {
            const double Step=240.*FMath::Min(.05f,Dt);
            const double Turn=FRotator::NormalizeAxis(180.-Look.Yaw);
            Look.Yaw+=FMath::Clamp(Turn,-Step,Step);
        }
        Look.Yaw+=X*.17f*LookSpeed+Pad.Right.X*Frame*182.f;
        const float PitchDelta=(Y*.17f*LookSpeed+Pad.Right.Y*Frame*128.f)*(FlipVertical ? -1.f : 1.f);
        Look.Pitch=FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch)+PitchDelta,-68.f,55.f);
    }
    PC.SetControlRotation(Look);
    // Observe the same mouse delta that drives this frame's movement.
    if (WalkIn && JinCiGarden::Variant().Tingli) BankLook.Observe(Look.Yaw,Dt);
    else BankLook={};
    const auto Basis=FRotationMatrix(FRotator(0,Look.Yaw,0));
    const FVector Keyboard=Basis.GetUnitAxis(EAxis::X)*(int(PC.IsInputKeyDown(EKeys::W))-int(PC.IsInputKeyDown(EKeys::S)))
        +Basis.GetUnitAxis(EAxis::Y)*(int(PC.IsInputKeyDown(EKeys::D))-int(PC.IsInputKeyDown(EKeys::A)));
    const FVector Heading=Keyboard.IsNearlyZero() ?
        Basis.GetUnitAxis(EAxis::X)*Pad.Left.Y+Basis.GetUnitAxis(EAxis::Y)*Pad.Left.X : Keyboard.GetSafeNormal2D();
    if (Pad.Cancel || Tap(EKeys::LeftShift) || Tap(EKeys::RightShift)) BeginMotion(MoveKind::Dodge,Heading);
    else if (Pad.Echo || Tap(EKeys::RightMouseButton)) BeginMotion(MoveKind::Echo,Heading);
    else if (Pad.Seal || Tap(EKeys::LeftMouseButton)) BeginMotion(MoveKind::Seal,Heading);
    else if (Pad.Drink || Tap(EKeys::One)) BeginMotion(MoveKind::Drink,Heading);
    else if (Pad.Interact || Tap(EKeys::E) ||
             (PreviousWind.Site>=0 && !Pad.Accept && !Tap(EKeys::SpaceBar)))
    {
        const bool Pressed=Tap(EKeys::E);
        bool Launch=false;
        if (JinCiGarden::Variant().Fengjin && !Pad.Interact && !Pad.UsingPad &&
            !Keyboard.IsNearlyZero() && WindSigns.Num()==2 &&
            !WalkIn && !Hall && !Gallery && !Depth() && !Won && Locked<0 &&
            Passage<=0 && Spirit.Ready() && GetCharacterMovement()->IsMovingOnGround())
        {
            const auto Act=Nearby();
            for (int I=0;I<2;++I)
            {
                const auto Target=I ? Action::Up : Action::Lift;
                if (Act!=Action::None && Act!=Target) continue;
                if (I && !Routes(Progress).UpperVent) continue;
                const auto Delta=(I ? Court::Vent : Court::Wind)-(GetActorLocation()-FVector(0,0,90));
                if (Delta.SizeSquared2D()>320.*320.) continue;
                const auto Toward=Delta.GetSafeNormal2D();
                Launch=Fengjin::Advance(PreviousWind,WindHold,GFrameCounter,Dt,I,Pressed,PC.IsInputKeyDown(EKeys::E),
                    Delta.Size2D(),Delta.Z,FVector::DotProduct(Toward,Heading),
                    FVector::DotProduct(Toward,GetVelocity()),Act==Target)==Fengjin::Result::Launch;
                break;
            }
        }
        if (Pressed || Pad.Interact || Launch) Use();
    }
    else if ((Pad.Accept || Tap(EKeys::SpaceBar)) && Spirit.Ready()) JumpFromStone();
    if (Pad.JumpUp || PC.WasInputKeyJustReleased(EKeys::SpaceBar)) StopJumping();
    if (!Riding && Passage<=0 && PendingDrop<0 && !InGust && !Measuring && Spirit.Motion!=MoveKind::Dodge && Spirit.Motion!=MoveKind::Drink && Spirit.Recoil<=0)
        AddMovementInput(Heading.GetSafeNormal2D(),FMath::Min(1.f,float(Heading.Size2D())));
}

const TCHAR* ACourtRunner::ShoreTexture() const
{
    if (RushReflection) return TEXT("/Game/Puzhao/T_PuzhaoShore.T_PuzhaoShore");
    return WestReflection ? TEXT("/Game/Tingzhao/T_TingzhaoShore.T_TingzhaoShore")
                          : TEXT("/Game/Taiting/T_TaitingShore.T_TaitingShore");
}

#if WITH_EDITOR && PLATFORM_MAC
void ACourtRunner::PrepareRevealedMaterials()
{
    // The bridge, culverts and gate become visible in separate batches during
    // drawdown. Request shaders only for resident materials, once per court.
    if (!JinCiGarden::Variant().Liuhen || !DeckFilm.IsValid() ||
        GIsEditor || !FApp::CanEverRender() || IsRunningCommandlet()) return;
    const double Started=FPlatformTime::Seconds();
    static const TCHAR* const Revealed[]={
        TEXT("/Game/Yingbo/M_FeimoSplash.M_FeimoSplash"),
        TEXT("/Game/Yurun/M_YurunStone.M_YurunStone"),
        TEXT("/Game/Jilu/M_JiluStone.M_JiluStone"),
        TEXT("/Game/Jilu/M_LiuhenBronze.M_LiuhenBronze"),
        TEXT("/Game/Pilgrim/M_Ritual_Stone.M_Ritual_Stone"),
        TEXT("/Game/Detail/Materials/M_Bank.M_Bank"),
        TEXT("/Game/Detail/Materials/M_Coping.M_Coping"),
        TEXT("/Game/Shoulan/M_Shoulan.M_Shoulan"),
        TEXT("/Game/Grotto/M_Grotto_Radiance.M_Grotto_Radiance"),
        TEXT("/Game/Pilgrim/M_Pilgrim_Silk.M_Pilgrim_Silk"),
        TEXT("/Game/Zesui/M_ZesuiLeaf.M_ZesuiLeaf"),
        TEXT("/Game/Taiting/M_TaitingLeaf.M_TaitingLeaf"),
        TEXT("/Game/Portico/M_PorticoSilk.M_PorticoSilk"),
        TEXT("/Game/Portico/M_PorticoJade.M_PorticoJade"),
        TEXT("/Game/Yuling/M_Yuling.M_Yuling"),
        TEXT("/Game/Detail/Materials/M_Spring.M_Spring"),
        TEXT("/Game/Blockout/MI_Wind.MI_Wind"),
        TEXT("/Game/Rangzhu/M_Pilgrim_Silk.M_Pilgrim_Silk"),
        TEXT("/Game/Rangzhu/M_Pilgrim_Bronze.M_Pilgrim_Bronze"),
        TEXT("/Game/Rangzhu/M_Pilgrim_Lacquer.M_Pilgrim_Lacquer"),
        TEXT("/Game/Rangzhu/M_Ritual_Carving.M_Ritual_Carving"),
        TEXT("/Game/Rangzhu/M_Ritual_Inlay.M_Ritual_Inlay"),
    };
    int32 Found=0,Requested=0;
    for (const TCHAR* Path:Revealed)
        if (auto* Mat=FindObject<UMaterialInterface>(nullptr,Path))
        {
            ++Found;
            if (Mat->IsComplete() || Mat->IsCompiling()) continue;
            Mat->CacheShaders(EMaterialShaderPrecompileMode::Background);
            ++Requested;
        }
    UE_LOG(LogTemp,Display,TEXT("JC_LIUHEN resident=%d requested=%d ms=%.3f"),Found,Requested,
        (FPlatformTime::Seconds()-Started)*1000.);
}
#endif

void ACourtRunner::WarmPond()
{
    if (!JinCiGarden::Variant().Chengbo || !ResidentWake || !FApp::CanEverRender()) return;
    const double Now=FApp::GetCurrentTime();
    if (Now<NextPondWarmup) return;
    if (Hall || Gallery || Depth() || Routes(Progress).MainGate ||
        (WalkIn && FVector::DistSquared2D(GetActorLocation(),River::Exit)>1500.*1500.))
    {
        NextPondWarmup=0.;
        return;
    }
    // Direction-based samples bypass the mesh UV footprint. Give the hall
    // panorama a short renewable lease. The three other maps only need a
    // head start on entry. Never wait for IO or load a missing asset here.
    const bool Entry=NextPondWarmup==0.;
    NextPondWarmup=Now+3.;
    auto Request=[](const TCHAR* Path)
    {
        auto* Map=FindObject<UTexture2D>(nullptr,Path);
        if (!Map || !Map->IsStreamable()) return;
        Map->SetForceMipLevelsToBeResident(6.f);
        if (!Map->IsFullyStreamedIn())
            Map->StreamIn(Map->GetNumMipsAllowed(false),true);
#if !UE_BUILD_SHIPPING
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiChengboStudy")))
        {
            const int Allowed=Map->GetNumMipsAllowed(false);
            UE_LOG(LogTemp,Display,TEXT("JC_CHENGBO_MAP name=%s max=%d bytes=%d"),
                *Map->GetName(),Allowed,Map->CalcTextureMemorySize(Allowed));
        }
#endif
    };
#if WITH_EDITOR && PLATFORM_MAC
    if (Entry && JinCiGarden::Variant().Qiming && !GIsEditor &&
        GShaderCompilingManager && GShaderCompilingManager->AllowAsynchronousShaderCompiling())
    {
        // Queue only resident finishes. Use the active water and stair parents,
        // including fallback variants. Never flush the global shader queue.
        const double Start=FPlatformTime::Seconds();
        int Found=0,Queued=0;
        auto Prepare=[&](UMaterialInterface* Surface)
        {
            if (!Surface) return;
            ++Found;
            if (Surface->IsComplete() || Surface->IsCompiling()) return;
            Surface->CacheShaders(EMaterialShaderPrecompileMode::Background);
            ++Queued;
        };
        if (MovingPool) Prepare(MovingPool->GetMaterial());
        if (StairFinish) Prepare(StairFinish->GetMaterial());
        for (const TCHAR* Path : {
            TEXT("/Game/Detail/Materials/M_Lacquer.M_Lacquer"),
            TEXT("/Game/Detail/Materials/M_Timber.M_Timber"),
            TEXT("/Game/Detail/Materials/M_Scroll.M_Scroll"),
            TEXT("/Game/Detail/Materials/M_Gilt.M_Gilt"),
            TEXT("/Game/Detail/Materials/M_Limestone.M_Limestone")})
            Prepare(FindObject<UMaterialInterface>(nullptr,Path));
        UE_LOG(LogTemp,Display,TEXT("JC_QIMING frame=%llu approach=%d resident=%d queued=%d ms=%.3f"),
            GFrameCounter,int(WalkIn!=nullptr),Found,Queued,(FPlatformTime::Seconds()-Start)*1000.);
    }
#endif
    Request(TEXT("/Game/Detail/Textures/T_Court.T_Court"));
    if (Entry)
    {
        Request(TEXT("/Game/Courtyard/Textures/T_Spring_N.T_Spring_N"));
        Request(ShoreTexture());
        Request(TEXT("/Game/Yihe/T_YiheContact.T_YiheContact"));
    }
}

void ACourtRunner::RefreshPond(bool Visible)
{
    if (!FarBank.IsValid() || !FarLilies.IsValid() || NearBanks.IsEmpty() || !WaterLilies.IsValid()) return;
    if (Visible)
    {
        auto* PC=Cast<APlayerController>(Controller);
        if (PC && PC->PlayerCameraManager)
        {
            const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
            const auto Prev=PondRange;
            PondRange.Update(Eye.X,Eye.Y,Eye.Z,PC->PlayerCameraManager->GetFOVAngle(),WaterLilies->GetComponentLocation().Z,WaterContact.Active());
            const bool ChangeSteps=!FarStairs.IsEmpty() && Prev.StairsFar!=PondRange.StairsFar;
            const bool FinishRestore=!FarStairs.IsEmpty() && Prev.RestoringSteps;
            if (CourtVisible && !ChangeSteps && !FinishRestore && Prev.BankFar==PondRange.BankFar &&
                Prev.HighBank==PondRange.HighBank && Prev.PadsFar==PondRange.PadsFar) return;
#if !UE_BUILD_SHIPPING
            if (ChangeSteps && (FixedView || Testing || Capturing))
            {
                UMaterialInterface* Finish=PondRange.StairsFar ? DistantSteps.Get() : static_cast<UMaterialInterface*>(StairFinish.Get());
                UE_LOG(LogTemp,Display,TEXT("JC_YUANJIE far=%d material=%s wake=%d"),
                    int(PondRange.StairsFar),*Finish->GetName(),int(WaterContact.Active()));
            }
            if (FixedView)
                UE_LOG(LogTemp,Display,TEXT("JC_CHENGTING_RANGE bank=%d pads=%d"),int(PondRange.BankFar),int(PondRange.PadsFar));
#endif
        }
    }
    if (!FarStairs.IsEmpty())
    {
        for (auto& Step:StairWater)
            if (Step.IsValid()) Step->SetVisibility(Visible && !PondRange.StairsFar);
        for (auto& Step:FarStairs)
            if (Step.IsValid()) Step->SetVisibility(Visible && (PondRange.StairsFar || PondRange.RestoringSteps));
    }
    for (auto& Tile:NearBanks)
        if (Tile.IsValid()) Tile->SetVisibility(Visible && !PondRange.BankFar);
#if !UE_BUILD_SHIPPING
    if ((Testing || Capturing) && NearBanks.Num()==8)
    {
        int32 Shown=0;
        for (const auto& Tile:NearBanks) Shown+=Tile.IsValid() && Tile->IsVisible();
        UE_LOG(LogTemp,Display,TEXT("JC_FENAN_RANGE visible=%d far=%d shown=%d"),int(Visible),int(PondRange.BankFar),Shown);
    }
#endif
    const bool High=HighBank.IsValid() && Visible && PondRange.HighBank;
    if (HighBank.IsValid()) HighBank->SetVisibility(High);
    FarBank->SetVisibility(Visible && PondRange.BankFar && !High);
#if !UE_BUILD_SHIPPING
    if (HighBank.IsValid() && (FixedView || Testing || Capturing))
        UE_LOG(LogTemp,Display,TEXT("JC_WANGCHI_RANGE visible=%d high=%d full=%d near=%d"),
            int(Visible),int(High),int(FarBank->IsVisible()),int(NearBanks[0]->IsVisible()));
#endif
    WaterLilies->SetVisibility(Visible && !PondRange.PadsFar);
    if (auto* Beads=Dew.Get()) Beads->SetVisibility(Visible && !PondRange.PadsFar);
    FarLilies->SetVisibility(Visible && PondRange.PadsFar);
}

void ACourtRunner::RefreshBoughs(bool Visible)
{
    if (EastLow.IsEmpty()) return;
    bool Hide=false;
    if (Visible)
    {
        auto* PC=Cast<APlayerController>(Controller);
        if (PC && PC->PlayerCameraManager)
        {
            const FVector Eye=PC->PlayerCameraManager->GetCameraLocation();
            Hide=JinCiGarden::HideEastBoughs(Eye.X,Eye.Y,Eye.Z,LowHidden);
        }
    }
    if (Visible==CourtVisible && Hide==LowHidden) return;
    LowHidden=Hide;
    for (auto& Ref:EastLow)
        if (auto* Mesh=Ref.Get()) Mesh->SetVisibility(Visible && !Hide);
#if !UE_BUILD_SHIPPING
    if (FixedView || Testing || Capturing)
        UE_LOG(LogTemp,Display,TEXT("JC_YINLIN_RANGE visible=%d hide=%d low=%d"),
            int(Visible),int(Hide),int(EastLow[0]->IsVisible()));
#endif
}

void ACourtRunner::RefreshReeds()
{
    const auto* PC=Cast<APlayerController>(Controller);
    if (!PC || !PC->PlayerCameraManager || WalkIn || Gallery || Hall || Depth()) return;
    const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
    const double Fov=PC->PlayerCameraManager->GetFOVAngle();
    auto Update=[&](UPrimitiveComponent* Part)
    {
        auto* Patch=Cast<UProceduralMeshComponent>(Part);
        if (!Patch) return;
        if (bool(Patch->CastShadow)==PerformanceMode) Patch->SetCastShadow(!PerformanceMode);
        if (Patch->bHiddenInGame || Patch->GetNumSections()<2) return;
        const double D2=Patch->Bounds.GetBox().ComputeSquaredDistanceToPoint(Eye);
        const bool Last=Patch->IsMeshSectionVisible(1);
        const bool Far=Linying::Far(D2,Fov,Last,PerformanceMode);
        if (Far!=Last)
        {
            Patch->SetMeshSectionVisible(0,!Far);
            Patch->SetMeshSectionVisible(1,Far);
        }
    };
    Update(SouthReeds.Get());
    for (const auto& Ref:SiltFans) Update(Ref.Get());
    if (auto* Wind=WindGrass.Get(); Wind && bool(Wind->CastShadow)==PerformanceMode)
        Wind->SetCastShadow(!PerformanceMode);
    for (auto& Ref:WindSigns)
        if (auto* Sign=Ref.Get(); Sign && bool(Sign->CastShadow)==PerformanceMode) Sign->SetCastShadow(!PerformanceMode);
}

void ACourtRunner::RefreshDaylight()
{
    const bool HomeShot=Hall && Boss.State==SanctumState::Finale && Boss.EndingTime>=7.f;
    const bool Exterior=(!Hall || HomeShot) && !Gallery && !Depth();
    const bool InSanctuary=Hall && !HomeShot;
    bool Cistern=Depth()==3 && !Gallery && !Hall;
#if !UE_BUILD_SHIPPING
    static const bool OriginalCistern=FParse::Param(FCommandLine::Get(),TEXT("JinCiOldMire"));
    Cistern=Cistern && !OriginalCistern;
#endif
    const auto Here=GetActorLocation();
    const bool Terrace=Exterior && !WalkIn && NorthStair.IsValid() && Routes(Progress).UpperVent;
    Daylight.Apply(GetWorld(),NewLight && (Exterior || Gallery || InSanctuary || Cistern),WalkIn!=nullptr,
                   PerformanceMode,Gallery!=nullptr,InSanctuary,Cistern,Terrace ? &Here : nullptr);
    if (Garden && WalkIn && Exterior && (!PerformanceMode || JinCiGarden::Variant().Yuancui))
    {
        bool Trim=NewLight && JinCiGarden::Variant().Lianjing;
        bool Simplify=JinCiGarden::Variant().Yuancui;
        double ViewFov=90.;
        FVector Eye=GetActorLocation();
        if (const auto* PC=Cast<APlayerController>(Controller))
        {
            if (const auto* Dolly=Cast<ACameraActor>(PC->GetViewTarget()))
            {
                Eye=Dolly->GetActorLocation();
                ViewFov=Dolly->GetCameraComponent()->FieldOfView;
            }
            else if (PC->PlayerCameraManager)
            {
                // CameraManager still reports the previous area for one tick on
                // restore. The 400 cm boom and 84 cm offset cannot reach 6 m.
                const FVector Camera=PC->PlayerCameraManager->GetCameraLocation();
                if (FVector::DistSquared2D(Camera,Eye)<=600.*600.)
                {
                    Eye=Camera;
                    ViewFov=PC->PlayerCameraManager->GetFOVAngle();
                }
            }
        }
#if !UE_BUILD_SHIPPING
        if (WaterPair || ShadowPair)
        {
            Trim=ShadowPair && ProfileTrim;
            Simplify=false;
        }
        if (CanopyPair) Simplify=ProfileTrim;
#endif
        Garden->Refresh(true,true,PerformanceMode,Eye,Trim);
        Garden->UpdateCanopies(Eye,ViewFov,Simplify);
        if (!PerformanceMode) Garden->UpdateWalkShadows(Eye,Trim);
    }
    else if (Garden) Garden->Refresh(WalkIn!=nullptr,Exterior,PerformanceMode,GetActorLocation(),false);
    if (auto* Tips=CypressTips.Get(); Tips && bool(Tips->CastShadow)==PerformanceMode)
        Tips->SetCastShadow(!PerformanceMode);
    if (JinCiGarden::Variant().Linying) RefreshReeds();
}

void ACourtRunner::PoseStair(bool Visible)
{
    auto* Stairs=NorthStair.Get();
    if (!Stairs) return;
    auto* Flight=DrawFlight.Get();
    const bool Open=Routes(Progress).UpperVent;
    const bool Show=Visible && (Flight || Open);
    if (Stairs->IsHidden()==Show) Stairs->SetActorHiddenInGame(!Show);
    if (Stairs->GetActorEnableCollision()!=Show) Stairs->SetActorEnableCollision(Show);
    if (!Flight || !Show) return;
    const double Fraction=Progress.Phase==PondPhase::Draining ? Drain/Court::Duration : 0.;
    const double Angle=Diaojie::Degrees(Fraction,Open);
    const FQuat Rotation(FVector::RightVector,FMath::DegreesToRadians(Angle));
    if (!Flight->GetRelativeRotation().Quaternion().Equals(Rotation,1.e-8))
        Flight->SetRelativeRotation(Rotation);
    // Do not let a player ride the moving treads to the sealed upper deck.
    const auto Mode=Open ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision;
    for (auto& Ref:FlightBoxes)
        if (auto* Box=Ref.Get(); Box && Box->GetCollisionEnabled()!=Mode) Box->SetCollisionEnabled(Mode);
}

void ACourtRunner::Pose(float Dt)
{
    const bool HomeShot=Hall && Boss.State==SanctumState::Finale && Boss.EndingTime>=7.f;
    const bool Visible=!WalkIn && (!Hall || HomeShot) && !Gallery && Depth()<2;
    RefreshBoughs(Visible);
    if (Visible || Visible!=CourtVisible) RefreshPond(Visible);
    if (Visible!=CourtVisible)
    {
        CourtVisible=Visible;
        for (const auto& Ref:PaintedBeams) if (auto* Beam=Ref.Get()) Beam->SetVisibility(Visible);
        // A hidden caster ignores SetVisibility. Explicitly stop its shadow
        // when leaving the court and restore it for the return and finale.
        for (auto& Ref:GroveShadows)
            if (auto* Tree=Ref.Get()) Tree->SetCastShadow(Visible);
        for (auto& Ref:CourtShadows)
            if (auto* Shade=Ref.Get()) Shade->SetCastShadow(Visible);
#if !UE_BUILD_SHIPPING
        if (Testing || Capturing)
        {
            int32 Trees=0;
            for (auto& Ref:GroveShadows)
                if (Ref.IsValid() && Ref->CastShadow) ++Trees;
            UE_LOG(LogTemp,Display,TEXT("JC_GROVE_SHADE visible=%d active=%d"),int(Visible),Trees);
            int32 Active=0;
            for (auto& Ref:CourtShadows)
                if (Ref.IsValid() && Ref->CastShadow) ++Active;
            UE_LOG(LogTemp,Display,TEXT("JC_COURT_SHADE visible=%d active=%d"),int(Visible),Active);
        }
#endif
        for (auto& Ref:CourtDecor) if (UStaticMeshComponent* Mesh=Ref.Get()) Mesh->SetVisibility(Visible);
        for (auto& Ref:SiltFans) if (auto* Fan=Ref.Get()) Fan->SetVisibility(Visible);
        if (auto* Caps=RailCaps.Get()) Caps->SetVisibility(Visible);
        if (auto* Timber=SideTimber.Get()) Timber->SetVisibility(Visible);
        if (auto* Bearing=SouthBearing.Get()) Bearing->SetVisibility(Visible);
        if (auto* Rail=UpperRail.Get()) Rail->SetVisibility(Visible);
        if (auto* Stair=OfferingStair.Get()) Stair->SetVisibility(Visible);
    }
    if (ChimeStand.IsValid()) RefreshYuling(Visible && !Depth() && Routes(Progress).UpperVent);
    if (PillarBase.IsValid()) RefreshLongchu(Visible && !Depth());
    PoseStair(Visible);
    ShowOffering(Visible && Routes(Progress).MainGate);
    RefreshDaylight();
    if (WalkIn && Garden)
    {
        WalkIn->GuardCypresses(Garden->CypressAxes(),Garden->GateTrunks(),Garden->NorthTrunks(),
                               Garden->GinkgoTrunks());
        const auto* Viewer=Cast<APlayerController>(Controller);
        const FVector Focus=Viewer && Viewer->GetViewTarget()==this && !IsHidden() ?
            GetActorLocation()+FVector(0,0,20) : FVector::ZeroVector;
        const FVector Eye=Viewer && Viewer->PlayerCameraManager ? Viewer->PlayerCameraManager->GetCameraLocation() : Focus;
        // Include the new boom endpoint during a quick turn, even before
        // CameraManager has published the next view or shortened the arm.
        const FVector ArmEnd=Focus.Z>3000. ? GetActorLocation()+FVector(0,0,102)+
            Viewer->GetControlRotation().RotateVector(FVector(-400,84,0)) : Eye;
        Garden->UpdateCypressView(Focus,Eye,ArmEnd);
        if (NotesActor) NotesActor->RevealTrunk(Eye,Focus,ArmEnd);
    }
    if (auto* Bronze=LotusBronze.Get())
    {
        const float Next=FMath::FInterpConstantTo(LotusLight,LotusRest ? 1.f : 0.f,Dt,2.2f);
        if (Next!=LotusLight)
        {
            LotusLight=Next;
            Bronze->SetScalarParameterValue(TEXT("ReturnSeal"),LotusLight);
        }
    }
    Visual.SetCloak(Cloak && Equipped);
    Visual.Animate(Dt,GetVelocity().Size2D(),GetCharacterMovement()->IsFalling(),
        Spirit.Phase(MoveKind::Dodge),Spirit.Phase(MoveKind::Seal),Spirit.Phase(MoveKind::Echo),
        Spirit.Recoil>0 ? 1-Spirit.Recoil/.24f : -1,Spirit.Phase(MoveKind::Drink));
    if (SiltVisible && Dt>0)
        UpdateSilt(Dt,Progress.Phase==PondPhase::Exposed && !Hall && !WalkIn && !Gallery);
    if (!WalkIn && Dt>0 && Prints.IsValid() && (Shoes.Active() || Prints->IsVisible())) UpdatePrints();
    UpdatePieces();
#if !UE_BUILD_SHIPPING
    static const bool CheckWaves=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingzhenStudy"));
    if (Capturing && CheckWaves && (TestInput<=300 || (TestInput>1070 && TestInput<=1230)))
    {
        int Full=0,Dash=0,Warn=0;
        for (int I=0;I<2;++I)
        {
            if (Pieces[I*3+1]->IsVisible() && Pieces[I*3+2]->IsVisible()) Full|=1<<I;
            if (EchoDashes.IsValid() && EchoDashes->IsMeshSectionVisible(I)) Dash|=1<<I;
            if (Bells[I].Warning>0) Warn|=1<<I;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_TINGZHEN_RUN step=%d warn=%d reach=%d first=%d full=%d dash=%d lock=%d"),
            TestInput-1,Warn,ExposedBells,FirstThreat(Bells,ExposedBells),Full,Dash,Locked);
    }
#endif
    if (Gallery)
    {
        Gallery->Refresh(Crown,Time,WeightTime);
        const auto* Viewer=Cast<APlayerController>(Controller);
        Gallery->ViewThroughWings(Viewer && Viewer->GetViewTarget()==this && !IsHidden() ?
            GetActorLocation()+FVector(0,0,20) : FVector::ZeroVector);
    }
    const auto* GateViewer=Cast<APlayerController>(Controller);
    const bool OnFoot=GateViewer && GateViewer->GetViewTarget()==this && !IsHidden() && !Pad.UsingPad && !ContinueMenu;
    Surface->Refresh(Watch,Time,Routes(Progress).MainGate && !Gallery && !Hall && !WalkIn,Sluice,Crown.Won(),Won && Record.Won(),
        OnFoot ? GetActorLocation()+FVector(0,0,18) : FVector::ZeroVector);
    if (WalkIn)
    {
        WalkIn->UpdateApron(GetActorLocation(),GetCharacterMovement()->IsMovingOnGround(),Dt);
        if (Dt>0)
        {
            FVector Hit=FVector::ZeroVector;
            float Soak[2]{};
            const FVector At=GetActorLocation();
            const float Gain=WalkIn->ChannelBoots(At,Visual,Quiet,Hit,Soak);
            if (Gain>0.f) Sound(Cue::Splash,Hit,Gain);
            WalkIn->BrushFans(Visual,At,GetVelocity(),Dt,GetCharacterMovement()->IsMovingOnGround() &&
                GetVelocity().SizeSquared2D()>25.*25. && Spirit.Motion!=MoveKind::Dodge,Quiet);
            if (Prints.IsValid() && JinCiGarden::Variant().Yushi)
            {
                Shoes.Road(Dt,At.X,At.Y,Soak);
                if (Shoes.Active() || Prints->IsVisible() ||
                    (JinCiGarden::Variant().Puze && !Prints->GetProcMeshSection(0))) UpdatePrints();
            }
        }
    }
    if (NotesActor)
    {
        NotesActor->Refresh(Intro,WalkIn!=nullptr,Routes(Progress).MainGate,Time);
        if (WalkIn && JinCiGarden::Variant().Yingling) WalkIn->ReflectPaper(NotesActor->PaperPose());
    }
}

void ACourtRunner::Tick(float Dt)
{
    Super::Tick(Dt);
    WarmPond();
#if !UE_BUILD_SHIPPING
    static const bool YingchuStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiYingchuStudy"));
    if (YingchuStudy && (GFrameCounter<=24 || GFrameCounter==60 || GFrameCounter==125))
    {
        auto Mips=[](const TCHAR* Path)
        {
            auto* T=FindObject<UTexture2D>(nullptr,Path);
            return T ? T->GetNumResidentMips() : -1;
        };
        UE_LOG(LogTemp,Display,TEXT("JC_YINGCHU frame=%llu hall=%d spring=%d shore=%d contact=%d"),
            GFrameCounter,Mips(TEXT("/Game/Detail/Textures/T_Court.T_Court")),
            Mips(TEXT("/Game/Courtyard/Textures/T_Spring_N.T_Spring_N")),Mips(ShoreTexture()),
            Mips(TEXT("/Game/Yihe/T_YiheContact.T_YiheContact")));
    }
#endif
#if WITH_EDITOR
    // The lower chamber precedes the return lift and the upper vent. Only
    // touch the existing class default, never force a level or an actor load.
    if (PaintCursor!=INDEX_NONE && JinCiGarden::Variant().Dancai && !Gallery &&
        FApp::CanEverRender() && (Depth()==3 || Routes(Progress).UpperVent))
    {
        if (const auto* Art=Cast<ARafterGallery>(ARafterGallery::StaticClass()->GetDefaultObject(false)))
        {
            Art->PendingPaint(true,&PaintCursor);
        }
    }
#endif
#if WITH_EDITOR && PLATFORM_MAC
    if (GFrameCounter==390 && FixedView && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("JinCiBakeGateSky")))
        Daylight.BakeGateSky();
    static const bool Probe=FParse::Param(FCommandLine::Get(),TEXT("JinCiChuguangProbe"));
    if (Probe && GFrameCounter<320)
    {
        const int Mask=int(USkyLightComponent::HasSkyCapturesToUpdate()) |
            (int(GShaderCompilingManager && GShaderCompilingManager->IsCompiling())<<1) |
            (int(FTextureCompilingManager::Get().GetNumRemainingTextures()>0)<<2) |
            (int(FStaticMeshCompilingManager::Get().GetNumRemainingMeshes()>0)<<3);
        static int Previous=-1;
        if (Previous!=Mask)
        {
            Previous=Mask;
            UE_LOG(LogTemp,Display,TEXT("JC_CHUGUANG frame=%llu sky=%d shaders=%d textures=%d meshes=%d"),
                GFrameCounter,Mask&1,(Mask>>1)&1,(Mask>>2)&1,(Mask>>3)&1);
        }
    }
#endif
    auto* PC=Cast<APlayerController>(GetController());
    if (!PC) return;
    // The fixed-view profile uses the normal real-time clock and rendering,
    // independent of mouse deltas, controller drift and window focus.
    if (FixedView) PC->SetControlRotation(FRotator(-10,0,0));
    else if ((!Testing || ArchiveTest || GamepadTest) && !Capturing) Controls(*PC,Dt);
    if (Measuring && !Intermission && CupMenu.Stream.Active())
    {
        const int Finished=CupMenu.Stream.Step(Dt);
        if (Finished>=0)
        {
            Pour(Finished);
            if (CupMenu.Stream.Leave) Measuring=false;
        }
    }
#if !UE_BUILD_SHIPPING
    // Cross from a settled court to the playable gate without touching a save.
    // Measure elapsed tick intervals including any deferred render work.
    if (FixedView && EntryProbe!=INDEX_NONE)
    {
        const double Now=FPlatformTime::Seconds();
        if (EntryProbe>=111 && EntryProbe<=141)
            UE_LOG(LogTemp,Display,TEXT("JC_ENTRY tick=%d interval_ms=%.3f"),EntryProbe-121,(Now-EntryClock)*1000.);
        EntryClock=Now;
        if (EntryProbe==120) OpenApproach(false);
#if WITH_EDITOR && PLATFORM_MAC
        if (EntryProbe>=120 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYingcuiStudy")))
        {
            auto Complete=[](const TCHAR* Name)
            {
                auto* Finish=FindObject<UMaterialInterface>(nullptr,Name);
                return Finish ? int(Finish->IsComplete()) : -1;
            };
            const int Age=EntryProbe-120;
            UE_LOG(LogTemp,Display,TEXT("JC_YINGCUI_VIEW age=%d canopy=%d leaf=%d road=%d court=%d meshes=%d"),
                Age,Complete(TEXT("/Game/Linting/M_LintingGrove.M_LintingGrove")),
                Complete(TEXT("/Game/Quanting/M_QuantingLeaf.M_QuantingLeaf")),
                Complete(JinCiGarden::RoadPath()),
                Complete(TEXT("/Game/Jieyin/M_JieyinCourt.M_JieyinCourt")),
                FStaticMeshCompilingManager::Get().GetNumRemainingMeshes());
            if ((Age==1 || Age==3 || Age==7 || Age==18) &&
                !FParse::Param(FCommandLine::Get(),TEXT("JinCiYingcuiTime")))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Yingcui")/
                    FString::Printf(TEXT("Gate_%02d.png"),Age),false,false);
        }
#endif
        if (++EntryProbe>141) EntryProbe=INDEX_NONE;
    }
    if (FixedView && ((WestControl.Num()==2 && (WestSectors.Num()==6 || WestSectors.Num()==2)) ||
                      (WestControl.Num()==3 && WestSectors.Num()==3)))
    {
        const int32 Frame=TestInput++;
        // Keep the first material fixed. Only the visible mesh set changes.
        auto* FixedMaterial=WestControl[0]->GetMaterial(0);
        const bool Split=ATempleWalk::ProfileWater(Frame,WestControl[0].Get(),FixedMaterial,FixedMaterial);
        if (!Frame || WestControl[0]->IsVisible()==Split)
        {
            for (auto& Tree:WestControl) Tree->SetVisibility(!Split);
            for (auto& Tree:WestSectors) Tree->SetVisibility(Split);
        }
        if (Frame>=120 && Frame<920 && (Frame-120)%100==0)
        {
            int Whole=0,Shown=0,Shadows=0;
            for (const auto& Tree:WestControl) Whole+=Tree->IsVisible();
            for (const auto& Tree:WestSectors) Shown+=Tree->IsVisible();
            for (const auto& Tree:GroveShadows) Shadows+=Tree->CastShadow;
            UE_LOG(LogTemp,Display,TEXT("JC_WEST_PAIR whole=%d sectors=%d shadows=%d"),Whole,Shown,Shadows);
        }
    }
    else if (FixedView && OldVines.Num()==8 && NearBanks.Num()==8)
    {
        const int32 Frame=TestInput++;
        const bool New=ATempleWalk::ProfileWater(Frame,OldVines[0].Get(),BankFinish.Get(),BankFinish.Get());
        if (!Frame || OldVines[0]->IsVisible()==New || NearBanks[0]->IsVisible()!=New)
        {
            for (auto& Tile:OldVines) Tile->SetVisibility(!New);
            for (auto& Tile:NearBanks) Tile->SetVisibility(New);
        }
        if (Frame>=120 && Frame<920 && (Frame-120)%100==0)
        {
            int32 Prior=0,Shown=0;
            for (const auto& Tile:OldVines) Prior+=Tile->IsVisible();
            for (const auto& Tile:NearBanks) Shown+=Tile->IsVisible();
            UE_LOG(LogTemp,Display,TEXT("JC_VINE_PAIR old=%d new=%d far=%d"),Prior,Shown,int(FarBank->IsVisible()));
        }
    }
    else if (FixedView && WholeBank.IsValid())
    {
        // Reuse the water capture clock with an invariant stone material.
        const int32 Frame=TestInput++;
        const bool Split=ATempleWalk::ProfileWater(Frame,WholeBank.Get(),BankFinish.Get(),BankFinish.Get());
        if (Frame==0 || WholeBank->IsVisible()==Split || NearBanks[0]->IsVisible()!=Split)
        {
            WholeBank->SetVisibility(!Split);
            for (auto& Tile:NearBanks) Tile->SetVisibility(Split);
        }
        if (Frame>=120 && Frame<920 && (Frame-120)%100==0)
        {
            int32 Shown=0;
            for (const auto& Tile:NearBanks) Shown+=Tile->IsVisible();
            UE_LOG(LogTemp,Display,TEXT("JC_BANK_PAIR whole=%d shown=%d far=%d"),
                int(WholeBank->IsVisible()),Shown,int(FarBank->IsVisible()));
        }
    }
    else if (FixedView && MirrorSamples.Num()==2)
        ATempleWalk::ProfileWater(TestInput++,ProfileSheet.Get(),MirrorSamples[0].Get(),MirrorSamples[1].Get());
    if (FixedView && CrownPair && WalkIn && Garden)
    {
        const bool Layered=WalkIn->ProfileApron(TestInput,true);
        Garden->ProfileCrown(TestInput++,Layered);
    }
    if (FixedView && TilePair && WalkIn) WalkIn->ProfileTiles(TestInput++);
    if (FixedView && MeasureBench && WalkIn && !WalkIn->Measure().Busy)
        WalkIn->StartMeasure();
    if (FixedView && WalkIn && (WaterPair || ShadowPair || CanopyPair || PaperPair || RoofPair))
    {
        if (TrackPair)
        {
            // Deterministic camera path with the gameplay spring arm, in cm per frame.
            const int32 Phase=TestInput<120 ? 0 : (TestInput-120)%100;
            SetActorLocation({-20450.+Phase*8.,-133.,3692.15},false,nullptr,ETeleportType::TeleportPhysics);
        }
        ProfileTrim=WalkIn->ProfileApron(TestInput++,ShadowPair || CanopyPair || RoofPair);
        if (RoofPair) WalkIn->ProfileRoofs(ProfileTrim);
    }
#endif
    // Keep the movement component and gameplay clocks in sync even when
    // switching between pause, the journey list and a confirmation dialog.
    const bool Paused=Intermission || Reading || Measuring || ContinueMenu || AskRestart || AskExit;
    if (MovementFrozen!=Paused)
    {
        MovementFrozen=Paused;
        GetCharacterMovement()->SetComponentTickEnabled(!Paused);
        ConsumeMovementInputVector();
        WedgeKey=PillarKey=SkipFilm=false;
        // A resume press consumes this frame's Controls. Sample a continuous
        // interaction now so a held pump or knot never sees a false release.
        if (!Paused && PC->WasInputKeyJustPressed(EKeys::E)) ConsumeConfirm=true;
        LeverHeld=!Paused && HoldingInteraction(*PC);
    }
    if (!Paused)
    {
        MessageFor=FMath::Max(0.f,MessageFor-Dt);
        if (WalkIn && (WalkIn->Ruler.Time>=0. || WalkIn->Ruler.Lens.Armed || WalkIn->Ruler.Lens.Blend>0.))
        {
            float DX,DY;
            PC->GetInputMouseDelta(DX,DY);
            const bool Still=NearPage()==0 && GetVelocity().SizeSquared2D()<100 &&
                GetPendingMovementInputVector().IsNearlyZero() && Spirit.Ready() && Locked<0 &&
                FMath::Abs(DX)+FMath::Abs(DY)<2.f;
            WalkIn->StepRuler(Dt,PC->IsInputKeyDown(EKeys::E),Still);
        }
        if (WalkIn && (WalkIn->Watch.Armed || WalkIn->Watch.Blend>0.))
        {
            float DX,DY;
            PC->GetInputMouseDelta(DX,DY);
            const bool Still=GetCharacterMovement()->IsMovingOnGround() && GetVelocity().SizeSquared2D()<100 &&
                GetPendingMovementInputVector().IsNearlyZero() && Spirit.Ready() && Locked<0 &&
                FMath::Abs(DX)+FMath::Abs(DY)<2.f && WalkIn->NearMeasures(GetActorLocation());
            WalkIn->Watch.Advance(Dt,PC->IsInputKeyDown(EKeys::E),Still);
        }
        if (!Boss.ReplayOnly) ElapsedPlay+=Dt;
        Advance(Dt);
        UpdateLotusRest();
    }
    if (GamepadTest) PadRoute(*PC);
    else if (ArchiveTest) ArchiveStep(*PC);
    else if (Testing) Drive(Dt);
    else if (Capturing) TakeProof(Dt);
    if ((!Testing || ArchiveTest) && !Capturing && !FixedView && !Hall && !Paused) Remember();
    if (!Intermission) Pose(Paused ? 0 : Dt);
#if !UE_BUILD_SHIPPING
    static const bool TrackWinch=FParse::Param(FCommandLine::Get(),TEXT("JinCiDiaojieStudy"));
    if (Capturing && TrackWinch && TestInput>0 && TestInput<=540 && (TestInput-1)%180>=30)
    {
        const int I=(TestInput-1)/180*150+(TestInput-1)%180-30;
        const auto* Stairs=NorthStair.Get();
        const auto* Flight=DrawFlight.Get();
        auto HasTread=[&](FVector Point)
        {
            FHitResult Hit;
            const auto D=FVector::UpVector*46.;
            return GetWorld()->LineTraceSingleByChannel(Hit,Point+D,Point-D,ECC_Pawn) &&
                Hit.GetActor()==Stairs && FMath::Abs(Hit.ImpactPoint.Z-Point.Z)<1.;
        };
        const auto Tip=Flight ? Flight->GetComponentTransform().TransformPosition(FVector(-460.,0.,-336.)) :
            FVector(1125.,2330.,1064.);
        UE_LOG(LogTemp,Display,TEXT("JC_DIAOJIE_RUN i=%d phase=%d level=%.2f visible=%d fixed=%d top=%d x=%.2f z=%.2f"),
            I,int(Progress.Phase),FPondWake::Surface(Drain/Court::Duration),int(Stairs && !Stairs->IsHidden()),
            int(HasTread({1000.,1450.,476.})),int(HasTread({1355.,2330.,1232.})),Tip.X,Tip.Z);
    }
    if (FixedView && EntryProbe==121)
        UE_LOG(LogTemp,Display,TEXT("JC_ENTRY pose_ms=%.3f ready=%d x=%.0f y=%.0f"),
            (FPlatformTime::Seconds()-EntryClock)*1000.,int(WalkIn && Garden && Garden->Ready()),
            GetActorLocation().X,GetActorLocation().Y);
    if (FixedView && ProfileHighBank && HighBank.IsValid() && FarBank.IsValid())
    {
        const int32 Frame=TestInput++;
        const bool Fast=ATempleWalk::ProfileWater(Frame,FarBank.Get(),BankFinish.Get(),BankFinish.Get());
        FarBank->SetVisibility(!Fast);
        HighBank->SetVisibility(Fast);
        if (Frame>=120 && Frame<920 && (Frame-120)%100==0)
            UE_LOG(LogTemp,Display,TEXT("JC_CREST_PAIR full=%d high=%d near=%d ready=%d"),
                int(FarBank->IsVisible()),int(HighBank->IsVisible()),int(NearBanks[0]->IsVisible()),int(PondRange.HighBank));
    }
#endif
}

#if !UE_BUILD_SHIPPING
void ACourtRunner::ArtCamera(FVector Eye,FVector Subject,float FieldOfView)
{
    auto* PC=CastChecked<APlayerController>(Controller);
    auto* Camera=GetWorld()->SpawnActor<ACameraActor>(Eye,(Subject-Eye).Rotation());
    if (!Camera) { UE_LOG(LogTemp,Error,TEXT("JC_FAIL portrait camera")); return; }
    Camera->GetCameraComponent()->SetFieldOfView(FieldOfView);
    Camera->GetCameraComponent()->SetConstraintAspectRatio(false);
    PC->SetViewTarget(Camera);
    UE_LOG(LogTemp,Display,TEXT("JC_ART_CAMERA eye=%s target=%s fov=%.1f"),*Eye.ToString(),*Subject.ToString(),FieldOfView);
}
#endif

// Fixed-step QA exercises the same movement, prompts, pose and wave clock as play.
void ACourtRunner::Drive(float Dt)
{
    StageTime+=Dt;
    if (Stage<0) { WalkTest(Dt); return; }
    const auto Loc=GetActorLocation();
    auto Next=[&]()
    {
        UE_LOG(LogTemp,Display,TEXT("JC_STEP %d %s"),Stage,*Loc.ToString());
        ++Stage;
        StageTime=0;
    };
    auto Approach=[&](double X,double Y)
    {
        const FVector D(X-Loc.X,Y-Loc.Y,0);
        if (D.Size()<52) return true;
        AddMovementInput(D.GetSafeNormal());
        return false;
    };
    auto Walk=[&](double X,double Y){ if (Approach(X,Y)) Next(); };
    auto Activate=[&](Action Expected){ if (Nearby()==Expected) { Use(); Next(); } };
    auto Fail=[&]()
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL stage=%d input=%d pos=%s life=%d guards=%d nearby=%d"),
               Stage,TestInput,*Loc.ToString(),Spirit.Life,Remaining(),int(Nearby()));
        FPlatformMisc::RequestExit(false);
    };
    static const bool SpringTrial=FParse::Param(FCommandLine::Get(),TEXT("JinCiHouquan"));
    const bool LongWalk=NorthTrial && (Stage==17 || Stage==21);
    // R may legitimately place this trial at the offering hall before
    // the lotus checkpoint was activated. Only allow that return leg.
    const bool ReturningFromRest=(NorthTrial && Stage==17 && NorthRetried && NorthStop==-2) ||
        (Stage==20 && LoftStage==24 && Crown.Won() && !Progress.PillarReady && Sluice);
    if ((Stage>13 && Stage<26 && Loc.X<-4000 && !ReturningFromRest) ||
        StageTime>(Stage>=26 ? 500 : (Stage==16 || Stage==20) ? 90 : LongWalk ? 45 : 18)) { Fail(); return; }
    switch (Stage)
    {
    case 0:
        if (StageTime>.6f && Linked.Num()==13)
        {
            TArray<UStaticMeshComponent*> Parts;
            GetComponents(Parts);
            int Count=0;
            for (auto* C : Parts) if (C->GetStaticMesh() && C->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Game/Pilgrim/"))) ++Count;
            UE_LOG(LogTemp,Display,TEXT("JC_PARTS %d rig=%d palace=%d"),Count,Visual.Ready(),PalaceActor->Ready());
            if (!Surface->Ready() || !Visual.Ready() || !PalaceActor->Ready() || Count!=Pieces.Num() || Pieces.Num()!=30 || Audio.Num()!=5 || Audio.Contains(nullptr)) { Fail(); return; }
            Next();
        }
        break;
    case 1: Walk(-2450,0); break;
    case 2: if (Loc.X<-4000 && Wet==0) Next(); break;
    case 3: Walk(-3290,0); break;
    case 4: Walk(-3210,-910); break;
    case 5: Activate(Action::Lift); break;
    case 6: if (!InGust && Loc.Z>940) Next(); break;
    case 7: Walk(-3300,-3500); break;
    case 8:
        if (Loc.X>-2410 && Loc.X<-2220 && GetCharacterMovement()->IsMovingOnGround()) Jump();
        Walk(300,-3500); break;
    case 9:
        if (NorthTrial && Surface->NorthOpen()) { Fail(); return; }
        if (BothWood && FParse::Param(FCommandLine::Get(),TEXT("JinCiWoodRetry"))) TestInput=-2;
        Activate(Action::Switch);
        break;
    case 10:
        if (BothWood) Walk(155,2970);
        else if (!SneakTest) Walk(300,3300);
        else if (Approach(300,3770) && !Bells[0].Warning && !Bells[1].Warning)
        {
            Quiet=true;
            Next();
        }
        break;
    case 11:
        if (WoodTest && (BothWood || Bells[0].Cleared()))
        {
            auto* PC=CastChecked<APlayerController>(Controller);
            if (Spirit.Life!=100 || Progress.Phase!=PondPhase::CrossingOpen ||
                (Remaining() && Nearby()==Action::Lower)) { Fail(); return; }
            if (PC->WasInputKeyJustPressed(EKeys::E))
            {
                const auto ActionBefore=Nearby();
                Controls(*PC,Dt);
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Released,0.f));
                if (ActionBefore==Action::Lower)
                {
                    if (Progress.Phase!=PondPhase::Draining) { Fail(); return; }
                    UE_LOG(LogTemp,Display,TEXT("JC_XIUMU_WINCH both=%d manual=1 life=100"),int(BothWood));
                    TestInput=0;
                    Next();
                }
                else if (ActionBefore!=Action::Wood || !Seals[Bells[0].Cleared() ? 1 : 0].Armed) Fail();
                else if (TestInput==-2)
                {
                    ReturnToStart(false);
                    if (Remaining()!=2 || Seals[0].Armed || Bells[0].Warning>0) { Fail(); return; }
                    UE_LOG(LogTemp,Display,TEXT("JC_XIUMU_ABORT remaining=2"));
                    TestInput=-1;
                    Stage=10;
                    StageTime=0;
                }
                return;
            }
            if (TestInput==-1 && Seals[0].Broken && !Seals[0].Falling)
            {
                const FString Original=Journal;
                Journal=FString(TEXT("JinCi_Xiumu_"))+FGuid::NewGuid().ToString();
                const bool Saved=Remember(true) && Recover();
                Journal=Original;
                if (!Saved || !Bells[0].Cleared() || Bells[1].Cleared() || Seals[0].Broken ||
                    Progress.Phase!=PondPhase::CrossingOpen) { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_XIUMU_LOAD east=1 west=0"));
                TestInput=2;
                Stage=10;
                StageTime=0;
                return;
            }
            if (!Remaining())
            {
                if (!Seals[1].Broken) { Fail(); return; }
                const double Aisle=BothWood ? -72 : 672;
                if (TestInput==3)
                {
                    if (Approach(Aisle,3220)) ++TestInput;
                    return;
                }
                if (TestInput==4)
                {
                    if (!Approach(Aisle,3580)) return;
                    if (!GetCharacterMovement()->IsMovingOnGround() || FMath::Abs(Loc.Z-992)>6) { Fail(); return; }
                    UE_LOG(LogTemp,Display,TEXT("JC_XIUMU_AISLE x=%.1f y=%.1f z=%.1f"),Loc.X,Loc.Y,Loc.Z);
                    ++TestInput;
                }
                if (!Approach(300,3520) || Nearby()!=Action::Lower) return;
            }
            else
            {
                const int I=Bells[0].Cleared() ? 1 : 0;
                if (I && TestInput<0) return;
                if (I && TestInput<3)
                {
                    // Walk around the first plinth, then line up outside the second ring.
                    if (TestInput==0 && (BothWood || Approach(-82,3520))) ++TestInput;
                    else if (TestInput==1 && Approach(BothWood ? 150 : -82,2970)) ++TestInput;
                    else if (TestInput==2 && Approach(485,2970)) ++TestInput;
                    return;
                }
                Quiet=false;
                if (!Approach(I ? 475 : 125,3250) || Nearby()!=Action::Wood || WoodCandidate()!=I) return;
                if (!Prompt().Contains(TEXT("解开木封"))) { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_XIUMU_KEY id=%d pos=%s"),I,*Loc.ToString());
            }
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Pressed,1.f));
            return;
        }
        if (SneakTest)
        {
            if (!Remaining())
            {
                Quiet=false;
                if (Approach(300,3530))
                {
                    if (Spirit.Life!=100) { Fail(); return; }
                    UE_LOG(LogTemp,Display,TEXT("JC_STEALTH two seals removed from behind, life=100"));
                    Activate(Action::Lower);
                }
                return;
            }
            const int I=Bells[0].Cleared() ? 1 : 0;
            if (Approach(Court::Guardian[I].X,3505) && QuietBell()==I && Nearby()==Action::Unbind) Use();
            return;
        }
        if (Remaining() && Nearby()==Action::Lower) { Fail(); return; }
        if (TestInput==0 && Bells[0].Warning>0 && Bells[0].Warning<.11f)
        {
            BeginMotion(MoveKind::Echo,FVector::ZeroVector);
            TestInput=1;
        }
        if (TestInput==1 && Spirit.Ready() && Bells[0].Mist==50 && Spirit.Life==80)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_DUEL echo and hit confirmed"));
            TestInput=2;
        }
        if (TestInput==2 && Spirit.Ready())
        {
            if (Remaining())
            {
                Locked=ChooseBell(850);
                BeginMotion(MoveKind::Seal,FVector::ZeroVector);
            }
            else { TestInput=0; Activate(Action::Lower); }
        }
        break;
    case 12:
        if (SneakTest && (!Routes(Progress).MainGate || StageTime<Court::Duration+.5f))
        {
            Approach(300,1900);
            if (StageTime>Court::Duration+.25f && (!HoldCrossing || Loc.Z<980)) { Fail(); return; }
            break;
        }
        if (Routes(Progress).MainGate)
        {
            if (SneakTest) UE_LOG(LogTemp,Display,TEXT("JC_BRIDGE safe at low water"));
            ReturnToStart(false);
            Next();
        }
        break;
    case 13: Walk(0,0); break;
    case 14:
        if (GuiliuStep) { ShrineTest(Dt); break; }
        if (LoftFirst && !Progress.PillarReady)
        {
            if (Approach(0,2180) && Nearby()==Action::Up)
            {
                if (Progress.HasWedge || Sluice || Remaining()) { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_FIRST drained=1 bells=0 wedge=0"));
                Stage=17;
                StageTime=0;
            }
        }
        else Walk(136,-4900);
        break;
    case 15:
        {
            constexpr int Sequence[]={0,1,1,2,2,3,3,3};

            if (TestInput<8)
            {
                const int Index=Sequence[TestInput];
                const auto To=FMath::Lerp(FVector(0,-5030,-700),Court::Columns[Index],.84);
                if (Approach(To.X,To.Y) && Nearby()==Action::Rotate && NearHead()==Index)
                {
                    Use(); ++TestInput;
                }
                return;
            }
            if (Approach(Court::Wedge.X,Court::Wedge.Y)) Activate(Action::FirstDown);
        }
        break;
    case 16: DeepTest(Dt); break;
    case 17:
        if (NorthTrial)
        {
            if (WalkNorth(Dt,false)) { NorthStop=7; Next(); }
        }
        else Activate(Action::Up);
        break;
    case 18: if (!InGust && Loc.Z>1450) Next(); break;
    case 19: Walk(3510,2330); break;
    case 20: LoftTest(Dt); break;
    case 21:
        if (!Sluice)
        {
            if (GateStage==0 && LoftFirst)
            {
                if (!Crown.Won() || !Progress.PillarReady || Cloak || Progress.HasWedge) { Fail(); return; }
                GateStage=1;
            }
            if (GateStage==0)
            {
                if (!Cloak || !Equipped || !Visual.WearingCloak()) { Fail(); return; }
                SwitchCloak();
                if (Visual.WearingCloak()) { Fail(); return; }
                SwitchCloak();
                if (!Visual.WearingCloak()) { Fail(); return; }
                GateStage=1;
            }
            if (Approach(3090,2350) && Nearby()==Action::Latch) Use();
        }
        else if (NorthTrial && !SneakTest)
        {
            if (WalkNorth(Dt,true)) Next();
        }
        else if (NorthStair.IsValid()) { StairTurn=0; Walk(1000,2330); }
        else Walk(2070,2340);
        break;
    case 22:
        if (NorthTrial && !SneakTest) Walk(0,0);
        else if (!NorthStair.IsValid()) Walk(1450,1030);
        else if (!StairTurn) { if (Approach(1000,570)) ++StairTurn; }
        else Walk(1450,570);
        break;
    case 23:
        if (LoftFirst && !Below.Won())
        {
            if (!Sluice || !Progress.PillarReady || Remaining() || !Surface->BypassOpen()) { Fail(); return; }
            if (GateStage==1)
            {
                if (Approach(1450,0)) GateStage=0;
            }
            else if (Approach(0,0))
            {
                UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_FORK pillar=1 latch=1 wedge=0"));
                Stage=14;
                StageTime=0;
                TestInput=0;
            }
            break;
        }
        if (SneakTest && Sluice)
        {
            if (!Surface->BypassOpen() || Loc.Z< -175.) { Fail(); return; }
            if (GateStage==1 && Loc.X>=2200.)
            {
                if (!Zhadao::OnPath(Loc.X,Loc.Y,Loc.Z-90.) || !GetCharacterMovement()->IsMovingOnGround())
                    { Fail(); return; }
                UE_LOG(LogTemp,Display,TEXT("JC_ZHADAO_CROSS %s goal=%s"),*Loc.ToString(),*Objective());
                ++GateStage;
            }
            if (Approach(3130,610))
            {
                if (GateStage!=2 || Loc.Z<235. || !Watch.Foes[2].Mist) { Fail(); return; }
                GateStage=3;
                Next();
            }
        }
        else Walk(1450,0);
        break;
    case 24:
        if (SneakTest && Watch.Foes[2].Mist)
        {
            if (GateStage==1) { if (Approach(3320,0)) ++GateStage; }
            else if (GateStage==2) { if (Approach(3330,620)) ++GateStage; }
            else if (Approach(3130,625) && Watch.OnTile() && Nearby()==Action::FlushTile) Use();
        }
        else Walk(4610,0);
        break;
    case 25:
        if (SpringTrial && TestInput!=-1)
        {
            Stage=33; StageTime=0; TestInput=0;
            break;
        }
        if (Votive.IsValid())
        {
            if (!OfferingShown || Loc.X>=4572 || !Knockers->GetOwner()->IsHidden() || Nearby()!=Action::Enter) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_OFFERING reachable=1 x=%.2f"),Loc.X);
        }
        Activate(Action::Enter);
        break;
    case 26: FinalTest(Dt); break;
    case 27:
        if (Won && Boss.Won() && (FinalOnly || (Progress.PillarReady && Progress.HasWedge && !Remaining() && Puzzle.Solved())))
        {
            const int Used=Boss.Outcome,Available=Boss.Available;
            if (!Record.Won() || Record.Outcome!=Used || Record.Available!=Available) { Fail(); return; }
            Journal=FString(TEXT("JinCi_EndTest_"))+FGuid::NewGuid().ToString();
            Remember(true);
            ReturnToStart(true);
            Recover();
            UGameplayStatics::DeleteGameInSlot(Journal+TEXT("_A"),0);
            if (!Won || Boss.Outcome!=Used || Boss.Available!=Available || Boss.State!=SanctumState::Cleared) { Fail(); return; }
            if (!FinalOnly && (!Intro.Knows(SneakTest ? 1 : 0) || (!SneakTest && Intro.Count()<3))) { Fail(); return; }
            if (!FinalOnly && (!Sluice || !Equipped || !Cloak || (SneakTest && Watch.Foes[2].Mist))) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_ENDING_LOAD used=%d prepared=%d"),Used,Available);
            ConfirmHall();
            if (!Hall || !Boss.ReplayOnly || Boss.Available!=Available) { Fail(); return; }
            StartBattle();
            LeaveBattle();
            if (Hall || Boss.Outcome!=Used || !Won || Boss.ReplayOnly || IsHidden()) { Fail(); return; }
            UE_LOG(LogTemp,Display,TEXT("JC_REPLAY_RETURN retained=%d"),Used);
            if (!VerifyPriorJournals()) { Fail(); return; }
            if (SpringTrial && SneakTest && !FinalOnly)
            {
                Stage=34; StageTime=0; TestInput=0;
                break;
            }
            if (!FinalOnly && !SneakTest) { TestInput=0; Next(); break; }
            if (FinalOnly) { UE_LOG(LogTemp,Display,TEXT("JC_PASS sanctum traversal mask=%d"),FinalMask); }
            else { UE_LOG(LogTemp,Display,TEXT("JC_PASS full court traversal")); }
            FPlatformMisc::RequestExit(false);
        }
        break;
    case 33: case 34:
    {
        // Follow the same south aisle before and after the ending, without
        // placing the player at the screen or the far side of the wall.
        const bool Open=Stage==34;
        if (Passage>0) break;
        auto* PC=CastChecked<APlayerController>(Controller);
        auto* Motion=GetCharacterMovement();
        if (StageTime>30.f || Won!=Open || !Surface->NorthOpen() || Surface->SpringOpen()!=Open ||
            !Progress.HasWedge || !Progress.PillarReady || !Sluice) { Fail(); break; }
        const bool Out=TestInput==2, Back=TestInput==3;
        if (Out || Back)
        {
            PC->SetControlRotation(FRotator(-12,0,0));
            const FKey Key=Out ? EKeys::W : EKeys::S;
            if (Loc.X>Houquan::Start+30. && !Houquan::OnWalk(Loc.X,Loc.Y,Loc.Z-90.)) { Fail(); break; }
            const bool Push=Back ? Loc.X>3415. : Open ? Loc.X<Houquan::Lip-120. : StageTime<9.f;
            if (Push)
            {
                if (!PC->IsInputKeyDown(Key))
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
                Controls(*PC,Dt);
                break;
            }
            if (PC->IsInputKeyDown(Key))
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
            if (Out && (!Motion->IsMovingOnGround() ||
                (!Open && FMath::Abs(Loc.X-(Houquan::Door-49.))>8.) ||
                !Objective().Contains(Open ? TEXT("山脚回泉口") : TEXT("殿后格窗")))) { Fail(); break; }
        }
        else
        {
            const FVector Target=TestInput==1 ? FVector(3400,Houquan::Y,0) :
                TestInput==5 ? FVector(4550,0,0) : FVector(3400,0,0);
            const FVector D=Target-Loc;
            if (D.Size2D()>16.)
            {
                AddMovementInput(D.GetSafeNormal2D(),FMath::Min(1.,D.Size2D()/60.));
                break;
            }
        }
        Motion->StopMovementImmediately();
        if (!Motion->IsMovingOnGround()) break;
        UE_LOG(LogTemp,Display,TEXT("JC_HOUQUAN open=%d stop=%d pos=%s time=%.2f goal=%s"),
            int(Open),TestInput,*Loc.ToString(),StageTime,*Objective());
        StageTime=0;
        if (++TestInput==6)
        {
            if (Nearby()!=Action::Enter) { Fail(); break; }
            if (!Open) { Stage=25; TestInput=-1; break; }
            if (!Record.Won() || Record.Outcome!=Boss.Outcome || Record.Available!=Boss.Available) { Fail(); break; }
            // Only after both uninterrupted walks, simulate falling past the
            // south railing. The normal recovery code must find the crest.
            Stage=35;
            TestInput=Spirit.Life;
            SetActorLocation({8200.,Houquan::Y-Houquan::Half-130.,Houquan::Level(8200.)+170.});
            Motion->SetMovementMode(MOVE_Falling);
        }
        break;
    }
    case 35:
        if (StageTime>4.f || !Won || !Surface->SpringOpen() || !Record.Won() ||
            !Progress.PillarReady || !Progress.HasWedge || !Sluice || Spirit.Life!=TestInput)
            { Fail(); break; }
        if (Passage>0 || !GetCharacterMovement()->IsMovingOnGround()) break;
        if (FVector::Dist(Loc,FVector(Houquan::Crest+140.,Houquan::Y,Houquan::Top+92.))>6.)
            { Fail(); break; }
        UE_LOG(LogTemp,Display,TEXT("JC_HOUQUAN_RESCUE stable=1 retained=1 pos=%s"),*Loc.ToString());
        UE_LOG(LogTemp,Display,TEXT("JC_PASS full court traversal"));
        FPlatformMisc::RequestExit(false);
        break;
    case 28: case 29: case 30:
    {
        // Isolated placement tests for the three return-visit inscriptions.
        // Earlier pages are picked up on foot during the main route.
        const int Id=Stage-25;
        if (!TestInput)
        {
            Pass(River::Pages[Id]+FVector(-95,0,0),0,TEXT("回访拓印台"));
            TestInput=1;
            return;
        }
        if (StageTime>5) { Fail(); return; }
        if (Passage>0 || !GetCharacterMovement()->IsMovingOnGround()) return;
        if (NearPage()!=Id || Nearby()!=Action::Rubbing) { Fail(); return; }
        Use(); Use();
        if (Intro.Count()!=Id+1) { Fail(); return; }
        TestInput=0;
        Next();
        break;
    }
    case 31:
        if (!Intro.Epilogue(Won)) { Fail(); return; }
        OpenApproach(true);
        Journal=FString(TEXT("JinCi_Pages_"))+FGuid::NewGuid().ToString();
        Remember(true);
        ReturnToStart(true);
        Recover();
        UGameplayStatics::DeleteGameInSlot(Journal+TEXT("_A"),0);
        if (!WalkIn || !Intro.Epilogue(Won) || Intro.Lessons!=15 || !Intro.Knows(0)) { Fail(); return; }
        UE_LOG(LogTemp,Display,TEXT("JC_POSTSCRIPT pages=6 replay=0"));
        Next();
        break;
    case 32:
        if (StageTime<1.f) break;
        if (!VerifyBooks()) { Fail(); return; }
        UE_LOG(LogTemp,Display,TEXT("JC_PASS full court traversal"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}

void ACourtRunner::TakeProof(float Dt)
{
#if !UE_BUILD_SHIPPING
    static const bool ToulinStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiToulinStudy"));
    if (ToulinStudy)
    {
        static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiToulinTiming"));
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++,Shot=Frame/120,Step=Frame%120;
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        static const FVector Roots[]={{-30870,1530,3600},{-27234,1490,3600},
                                      {-30870,-1530,3600},{-27234,-1490,3600},
                                      {-15058,-4740,3600},{-16692,-7250,3600}};
        if (!WalkIn || !Garden || Shot>=6)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_TOULIN_END frames=%d pages=%d closed=%d"),Shot*90,Intro.Count(),int(!Reading));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const FVector Root=Roots[Shot];
        const double Sign=(Shot==2 || Shot==3 || Shot==4) ? -1. : 1.;
        if (!Step)
        {
            PC->SetViewTarget(this);
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation(Root+FVector(38*Sign,175*Sign,92.15),FRotator(0,90*Sign,0),
                false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-11,90*Sign,0));
        }
        if (Step<26) return;
        Controls(*PC,Dt);
        if (Step==43 || Step==53 || Step==63 || Step==73)
        {
            const bool Down=Step==43 || Step==63;
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Step<60 ? EKeys::D : EKeys::A,
                Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        }
        // Turn back towards the tree. Bark behind the player must stay intact.
        if (Step>=84) PC->SetControlRotation(FRotator(-11,90*Sign+FMath::Min(180,8*(Step-84)),0));
        if (Step<30) return;
        const FVector Local=GetActorLocation()-Root;
        const FVector Eye=PC->PlayerCameraManager->GetCameraLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_TOULIN_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f eye=%.2f,%.2f,%.2f"),
            Shot,Step,Local.X,Local.Y,Local.Z,Eye.X,Eye.Y,Eye.Z);
        if (!Timing) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Toulin/Toulin_%04d.png"),Shot*90+Step-30),false,false);
        return;
    }
    static const bool MenbaiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiMenbaiStudy"));
    static const bool TingbaiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingbaiStudy"));
    static const bool RangbaiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiRangbaiStudy"));
    if (MenbaiStudy || TingbaiStudy || RangbaiStudy)
    {
        static const bool Timing=FParse::Param(FCommandLine::Get(),RangbaiStudy ? TEXT("JinCiRangbaiTiming") :
            TingbaiStudy ? TEXT("JinCiTingbaiTiming") : TEXT("JinCiMenbaiTiming"));
        const TCHAR* Tag=RangbaiStudy ? TEXT("RANGBAI") : TingbaiStudy ? TEXT("TINGBAI") : TEXT("MENBAI");
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++,Shot=Frame/120,Step=Frame%120;
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (!WalkIn || !Garden || Shot>=6)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_END frames=%d pages=%d closed=%d"),Tag,Shot*90,Intro.Count(),int(!Reading));
            FPlatformMisc::RequestExit(false);
            return;
        }
        static const FVector Roots[]={{-30870,-1530,3600},{-27234,-1490,3600},
                                      {-30870,1530,3600},{-27234,1490,3600}};
        static const FVector North[]={{-15058,4740,3600},{-9945,4650,3600}};
        const bool Pond=TingbaiStudy || RangbaiStudy;
        const bool SideView=Pond && Shot>=4;
        const int Tree=Pond ? (Shot<2 ? 1 : Shot%2) : (Shot<2 ? 3 : Shot-2);
        const bool Mature=RangbaiStudy && Shot>=2;
        const FVector Root=Mature ? JinCiGarden::CypressPlace(JinCiGarden::PondCypresses[Tree],true)+FVector(0,0,3600) :
            Pond ? North[Tree] : Roots[Tree];
        const double Sign=Root.Y>0 ? 1. : -1.;
        if (!Step)
        {
            PC->SetViewTarget(this);
            const FVector Start=Root+(SideView ? FVector(38,Mature ? 254. : 175.,92.15) : FVector(0,-Sign*(Shot<2 ? 1480. : 478.),92.15));
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation(Start,FRotator(0,90*Sign,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(Shot<2 ? 4 : -11,90*Sign,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
            if (Shot==1) ArtCamera(Root+FVector(-341,-231,175),Root+FVector(0,0,196),61);
        }
        if (Shot>=2 && !SideView && Step==30)
        {
            TArray<FVector> Probes;
            if (Mature)
                for (int32 Id:JinCiGarden::PondCypresses)
                    for (const FVector& P:JinCiGarden::RindAxis)
                        Probes.Add(JinCiGarden::CypressPose(Id,true).TransformPosition(P));
            const auto& Axes=Mature ? Probes : Pond ? Garden->NorthTrunks() : Garden->GateTrunks();
            int Hits=0;
            if (Axes.Num()==(Pond ? 10 : 20) && Axes[Tree*5].Equals(Root,Mature ? 3. : .1))
                for (int K=0;K<4;++K)
                {
                    const int Id=Tree*5+K;
                    const FVector Mid=(Axes[Id]+Axes[Id+1])*.5;
                    FHitResult Hit;
                    const FVector Reach(Mature ? 125. : 62.,0,0);
                    if (GetWorld()->LineTraceSingleByChannel(Hit,Mid-Reach,Mid+Reach,
                        ECC_Pawn,FCollisionQueryParams(NAME_None,false,this)) && Hit.GetActor()==WalkIn &&
                        Cast<UCapsuleComponent>(Hit.GetComponent())) ++Hits;
                }
            UE_LOG(LogTemp,Display,TEXT("JC_%s_SWEEP tree=%d hits=%d"),Tag,Tree,Hits);
        }
        if (Step>=26 && Shot!=1)
        {
            Controls(*PC,Dt);
            auto Key=[PC](FKey Input,bool Down)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Input,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            if (SideView)
            {
                if (Step==43 || Step==53) Key(EKeys::D,Step==43);
                if (Step==63 || Step==73) Key(EKeys::A,Step==63);
                if (Step>=84) PC->SetControlRotation(FRotator(-11,90+FMath::Min(180,8*(Step-84)),0));
            }
            else if (!Shot)
            {
                if (Step==31 || Step==91) Key(EKeys::W,Step==31);
            }
            else
            {
                if (Step==32 || Step==82) Key(EKeys::W,true);
                if (Step==70 || Step==105) Key(EKeys::W,false);
                if (Step==70 || Step==82) Key(Mature && Tree==1 ? EKeys::A : EKeys::D,Step==70);
            }
        }
        if (Step<30) return;
        const FVector Local=GetActorLocation()-Root;
        const FVector Eye=PC->PlayerCameraManager->GetCameraLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_%s_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f eye=%.2f,%.2f,%.2f"),
            Tag,Shot,Step,Local.X,Local.Y,Local.Z,Eye.X,Eye.Y,Eye.Z);
        if (RangbaiStudy)
            UE_LOG(LogTemp,Display,TEXT("JC_RANGBAI_WINDOW shot=%d step=%d tree=%d branches=%d"),
                Shot,Step,NotesActor->RevealedTree(),int(Garden->HasSightTarget()));
        const TCHAR* Folder=RangbaiStudy ? TEXT("Rangbai") : TingbaiStudy ? TEXT("Tingbai") : TEXT("Menbai");
        if (!Timing) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("%s/%s_%04d.png"),Folder,Folder,Shot*90+Step-30),false,false);
        return;
    }
    static const bool XingluStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiXingluStudy"));
    if (XingluStudy)
    {
        static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiXingluTiming"));
        auto* PC=CastChecked<APlayerController>(Controller);
        static const bool Luodi=FParse::Param(FCommandLine::Get(),TEXT("JinCiLuodiStudy"));
        const int Frame=TestInput++,Shot=FMath::Min(6,Frame/120),Step=Frame-Shot*120;
        const bool Retrace=Shot==6;
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (!WalkIn || Frame>=(Luodi ? 900 : 720))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XINGLU_END frames=%d pages=%d closed=%d"),Luodi ? 690 : 540,Intro.Count(),int(!Reading));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const bool Slow=Shot==1 || Shot==5,Side=Shot==4,Back=Shot==5,Close=Shot==1 || Shot==2;
        const double Origin=FXinglu::Origin;
        if (!Step)
        {
            if (Luodi) WalkIn->StartLeafTake();
            PC->SetViewTarget(this);
            const double Yaw=Side ? 90. : Back ? 180. : 0.;
            const double DX=Side ? -1110. : Back ? 446. : Close ? -242. : -496.;
            const double DY=Side ? 135. : Close || Back || Retrace ? -390. : 0.;
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation({Origin+DX,DY,3695.},FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-29,Yaw,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=!Close;
            if (Close) ArtCamera({Origin-102.,-555,3736},{Origin,-395,3600},58);
        }
        if (Step>=25) Controls(*PC,Dt);
        auto Key=[PC](FKey K,bool Down)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        if (Slow && (Step==26 || Step==115)) Key(EKeys::LeftControl,Step==26);
        const int Stop=Retrace ? 77 : Side ? 109 : Slow ? 110 : Close ? 54 : 79;
        if (Step==30 || Step==Stop) Key(Side ? EKeys::A : EKeys::W,Step==30);
        if (Retrace && (Step==95 || Step==142)) Key(EKeys::S,Step==95);
        if (Shot==3 && (Step==44 || Step==48)) Key(EKeys::SpaceBar,Step==44);
        if (Step<30) return;
        const FVector At=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
        const auto* Hint=WalkIn->LeafHint();
        UE_LOG(LogTemp,Display,TEXT("JC_XINGLU_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f slow=%d ground=%d eye=%.2f,%.2f,%.2f hint=%s goal=%s"),
            Shot,Step,At.X,At.Y,At.Z,int(Quiet),int(GetCharacterMovement()->IsMovingOnGround()),
            Eye.X,Eye.Y,Eye.Z,Hint ? Hint : TEXT("-"),*ApproachGoal());
        if (!Timing && Step%2==0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Xinglu/Xinglu_%04d.png"),Shot*45+(Step-30)/2),false,false);
        return;
    }
    static const bool YingquKeys=FParse::Param(FCommandLine::Get(),TEXT("JinCiYingquKeys"));
    static const bool HuiguangKeys=FParse::Param(FCommandLine::Get(),TEXT("JinCiHuiguangKeys"));
    static const bool PutingKeys=FParse::Param(FCommandLine::Get(),TEXT("JinCiPutingKeys"));
    if (YingquKeys || HuiguangKeys || PutingKeys)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        struct Start { double X,Y,Yaw; };
        constexpr Start Starts[]={{-27740,603,0},{-27740,-603,90},{-27530,833,0},
            {-27530,-833,180},{-27740,603,20},{-27740,-603,-20},{-27740,0,0},
            {-27740,603,-20},{-27740,-603,20}};
        const int Length=PutingKeys ? 410 : 172;
        const int Frame=TestInput++,Run=Frame/Length,Step=Frame%Length;
        if (Run>=UE_ARRAY_COUNT(Starts))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YINGQU_END routes=%d"),int(UE_ARRAY_COUNT(Starts)));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
            if (YingquKeys) Intro.Note(0);
        }
        if (!Step)
        {
            GetCharacterMovement()->StopMovementImmediately();
            const auto& From=Starts[Run];
            const bool Outside=Run==2 || Run==3;
            const double X=PutingKeys ? (Outside ? -24100. : -24600.) :
                HuiguangKeys ? (Outside ? -25920. : -26220.) : From.X;
            SetActorLocationAndRotation({X,From.Y,3695},FRotator(0.,From.Yaw,0.),
                false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-16.,From.Yaw,0.));
        }
        if (Step<30) return;
        Controls(*PC,Dt);
        const auto At=GetActorLocation();
        const FString Goal=ApproachGoal();
        const bool Along=PutingKeys ? (Goal.Contains(TEXT("回石道去水镜台")) || Goal.Contains(TEXT("退到石灯前")) ||
            Goal.Contains(TEXT("绕到石灯后"))) :
            (HuiguangKeys ? Goal.Contains(TEXT("回石道")) : Goal.Contains(TEXT("去第二渠"))) ||
            Goal.Contains(TEXT("先绕开石灯"));
        const FString Key=Goal.Contains(TEXT("按 ")) ? Goal.RightChop(Goal.Find(TEXT("按 "))+2) :
            Goal.Left(Goal.Find(TEXT(" "))>=0 ? Goal.Find(TEXT(" ")) : 0);
        auto Hold=[&](FKey K,const TCHAR* Symbol)
        {
            const bool Moving=PutingKeys ? Step<385 && At.X<-20380. : Step<147;
            const bool Down=Moving && (Along ? Key.Contains(Symbol) :
                K==(Run==1 ? EKeys::A : Run==3 ? EKeys::S : EKeys::W));
            if (PC->IsInputKeyDown(K)!=Down)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        Hold(EKeys::W,TEXT("W")); Hold(EKeys::S,TEXT("S")); Hold(EKeys::A,TEXT("A")); Hold(EKeys::D,TEXT("D"));
        UE_LOG(LogTemp,Display,TEXT("JC_YINGQU_RUN route=%d step=%d x=%.2f y=%.2f z=%.2f wet=%d exit=%d pages=%d goal=%s"),
            Run,Step,At.X,At.Y,At.Z,int(WalkIn->ChannelAt(HuiguangKeys ? 2 : 1).Wet),
            WalkIn->ChannelAt(HuiguangKeys ? 2 : 1).Exit,Intro.Count(),*Goal);
        return;
    }
    static const bool PutingStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiPutingStudy"));
    if (PutingStudy)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++;
        static const bool Timed=FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        if (!Frame)
        {
            if (Timed && FParse::Param(FCommandLine::Get(),TEXT("JinCiHidePoolHUD")))
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ReturnToStart(true);
            OpenApproach(false);
            PC->SetViewTarget(this);
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation({-25380,0,3695},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-19.,0.,0.));
        }
        if (Frame<25) return;
        Controls(*PC,Dt);
        auto Key=[&](FKey K,bool Down)
        {
            if (PC->IsInputKeyDown(K)!=Down)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        static const bool Delay=Timed && FParse::Param(FCommandLine::Get(),TEXT("JinCiDelayPool"));
        static const bool Idle=Timed && FParse::Param(FCommandLine::Get(),TEXT("JinCiIdlePool"));
        const int InputFrame=Frame-(Delay ? 75 : 0);
        Key(EKeys::W,!Idle && InputFrame>=30 && InputFrame<288);
        Key(EKeys::F,!Idle && (InputFrame==306 || InputFrame==336));
        if (Frame<370)
        {
            const auto At=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_PUTING_RUN step=%d x=%.2f y=%.2f z=%.2f wet=%d lock=%d pages=%d goal=%s"),
                Frame,At.X,At.Y,At.Z,int(WalkIn->ChannelAt(2).Wet),Locked,Intro.Count(),*ApproachGoal());
        }
        if (Frame==369)
            UE_LOG(LogTemp,Display,TEXT("JC_PUZE_DRY active=%d visible=%d"),int(Shoes.Active()),
                int(Prints.IsValid() && Prints->IsVisible()));
        if (Timed) return;
        if (Frame==370)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({-24400,490,3750},{-23798,864,3640},57);
        }
        if (Frame==410) ArtCamera({-23993,476,3691},{-23726,789,3646},53);
        if (Frame==460) ArtCamera({-24400,-490,3750},{-23798,-864,3640},57);
        if (Frame==500) ArtCamera({-23993,-476,3691},{-23726,-789,3646},53);
        for (int Shot:{40,58,74,86,95,108,119,141,174,217,258,288,322,354,404,436,450,494,526,540})
            if (Frame+1==Shot) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Puting/Bank%d.png"),Shot),false,false);
        if (Frame==548)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_PUTING_END views=20"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    static const bool ShequStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiShequStudy"));
    if (ShequStudy)
    {
        static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiShequTiming"));
        static const bool Lvbo=FParse::Param(FCommandLine::Get(),TEXT("JinCiLvboStudy"));
        auto* PC=CastChecked<APlayerController>(Controller);
        static const bool Yushi=FParse::Param(FCommandLine::Get(),TEXT("JinCiYushiStudy"));
        const int Frame=TestInput++,Shot=Frame>=840 ? 6 : FMath::Min(Frame/120,5);
        const bool Retreat=Shot==6;
        const int Step=Frame-(Retreat ? 840 : Shot*120);
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        static const bool YingquViews=FParse::Param(FCommandLine::Get(),TEXT("JinCiYingquViews"));
        static const bool HuiguangStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiHuiguangStudy"));
        const double Offset=HuiguangStudy ? 1500. : 0.;
        if (YingquViews)
        {
            auto Capture=[&]()
            {
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("%s/Cut%d.png"),HuiguangStudy ? TEXT("Huiguang") : TEXT("Yingqu"),Frame+1),false,false);
            };
            if (Frame>=480)
            {
                if (Frame==480)
                {
                    if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                    GetCharacterMovement()->StopMovementImmediately();
                    ArtCamera({-26721+Offset,581,3738},{-26386+Offset,999,3606},62);
                }
                if (Frame==522) ArtCamera({-26401+Offset,-636,3668},{-26550+Offset,-850,3611},55);
                if (Frame==564) ArtCamera({-26426+Offset,1393,3688},{-26237+Offset,1320,3611},58);
                if (Frame==518 || Frame==559 || Frame==599 || Frame==608 || Frame==617) Capture();
                if (Frame==626)
                {
                    UE_LOG(LogTemp,Display,TEXT("JC_YINGQU_VIEWS count=17"));
                    FPlatformMisc::RequestExit(false);
                }
                return;
            }
            for (int At:{110,273,283,291,296,312,331,396,401,409,418,434})
                if (Frame+1==At) Capture();
        }
        if (Yushi && Frame>=960 && Frame<1080)
        {
            Controls(*PC,Dt);
            return;
        }
        if (Yushi && Frame==1080)
            UE_LOG(LogTemp,Display,TEXT("JC_YUSHI_END active=%d visible=%d"),int(Shoes.Active()),
                int(Prints.IsValid() && Prints->IsVisible()));
        if (!WalkIn || Frame>=(Lvbo ? 960 : 840))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_SHEQU_END frames=%d pages=%d closed=%d"),Lvbo ? 750 : 660,Intro.Count(),int(!Reading));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const bool Slow=Shot==1 || Shot==4,Reverse=Shot==4;
        // Take 5 traverses all three, then take 6 retreats to the starting bank.
        const int Id=Retreat ? 1 : Shot!=5 ? FMath::Min(2,Shot/2+int(HuiguangStudy)) : FMath::Clamp(FMath::RoundToInt32((GetActorLocation().X+27900.)/1500.),0,2);
        const double Centre=FShequ::Centre(Id);
        if (!Step)
        {
            PC->SetViewTarget(this);
            const double Yaw=Shot==5 ? 90. : Reverse ? 180. : 0.;
            const FVector Start=Shot==5 ? FVector(-28380,135,3695) : FVector(Centre+(Reverse ? 235. : Slow || Shot==3 || Retreat ? -235. : -480.),-42.,3695.);
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation(Start,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-24,Yaw,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1 && Shot!=3;
            if (Yushi && (Shot==1 || Shot==3)) ArtCamera({Centre+116.,-236,3798},{Centre+205.,-42,3600},54);
            else if (Shot==1 || Shot==3) ArtCamera({Centre-143.,-295,3782},{Centre,-42,3593},57);
        }
        if (Step>=25) Controls(*PC,Dt);
        auto Key=[PC](FKey Code,bool Down)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Code,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        if (Slow && (Step==26 || Step==113)) Key(EKeys::LeftControl,Step==26);
        const int End=Retreat ? 45 : Shot==5 ? 226 : Reverse ? 110 : Slow ? 92 : Shot==3 ? 58 : 78;
        if (Step==30 || Step==End) Key(Shot==5 ? EKeys::A : EKeys::W,Step==30);
        if (Retreat && (Step==45 || Step==68)) Key(EKeys::S,Step==45);
        if (Reverse && (Step==60 || Step==76)) Key(EKeys::W,Step==76);
        if (Shot==2 && (Step==44 || Step==48)) Key(EKeys::SpaceBar,Step==44);
        if (Step<30) return;
        const auto At=GetActorLocation();
        const auto& Ford=WalkIn->ChannelAt(Id);
        const auto Tip=ApproachGoal();
        const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_SHEQU_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f slow=%d ground=%d wet=%d live=%d exit=%d eye=%.2f,%.2f,%.2f tip=%s"),
            Shot,Step,At.X,At.Y,At.Z,int(Quiet),int(GetCharacterMovement()->IsMovingOnGround()),
            int(Ford.Wet),int(Ford.Active()),Ford.Exit,Eye.X,Eye.Y,Eye.Z,*Tip);
        const int Index=(Retreat ? 660 : Shot*90)+Step-30;
        if (!Timing && (!Lvbo || Index%2==0)) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Shequ/Shequ_%04d.png"),Lvbo ? Index/2 : Index),false,false);
        return;
    }
    static const bool LushiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLushiStudy"));
    if (LushiStudy)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Step=TestInput++;
        static const bool Views=FParse::Param(FCommandLine::Get(),TEXT("JinCiLushiViews"));
        if (!Step)
        {
            ReturnToStart(true);
            OpenApproach(false);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-19,0,0));
        }
        if (Step<32) return;
        Controls(*PC,Dt);
        const auto At=GetActorLocation();
        const FString Cue=ApproachGoal();
        const int Page=NearPage();
        const bool First=!Intro.Has(0);
        const bool ToRuler=First && Page<0;
        const bool Round=!First && Cue.Contains(TEXT("绕开渠尺"));
        const bool Centre=At.X>-27550. && At.X<-26800. && At.Y< -13.;
        const bool Brake=At.X>=-20300. && Step<626;
        static const bool Follow=FParse::Param(FCommandLine::Get(),TEXT("JinCiLushiFollow"));
        const bool ToScroll=At.X>=(Follow ? River::Paper.X : -19870.) && !Intro.Has(1) && Page!=1;
        const bool March=!First && !Round && !Brake && !Intro.Has(1) && Page!=1;
        auto Hold=[PC](FKey Code,bool Down)
        {
            if (PC->IsInputKeyDown(Code)!=Down)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Code,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        static const bool ExitStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiTaiyinStudy"));
        static const bool LaneStudy=ExitStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiTingjingStudy"));
        static const bool Missed=LaneStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiTingjingMissed"));
        if (LaneStudy && Step>=1020)
        {
            static const bool LaneViews=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingjingViews"));
            static const bool North=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingjingNorth"));
            static const bool South=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingjingSouth"));
            static const bool Reverse=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingjingReverse"));
            if (Step==1020) PC->SetControlRotation(FRotator(-21,Reverse || Missed ? 180. : 0.,0));
            const FString Detail=LongPoolHint(true);
            const bool Fork=North || South;
            const bool Along=Missed ? At.X> -19310. && !Intro.Has(1) :
                Fork ? At.X< -9250. && FMath::Abs(At.Y)<150. : At.X< -7950.;
            const bool Cross=Fork && !Along && FMath::Abs(At.Y)<(North ? 5740. : 5500.);
            const bool West=Fork && !Along && !Cross && At.X> -16040.;
            const bool Correct=Missed && !Along && Page!=1 && !Intro.Has(1) && At.Y<535.;
            Hold(EKeys::W,(Along && !Reverse) || (West && Reverse));
            Hold(EKeys::S,(Along && Reverse) || (West && !Reverse));
            Hold(EKeys::LeftControl,North && West && At.X< -15400.);
            Hold(EKeys::A,Correct || (Cross && (North==Reverse)));
            Hold(EKeys::D,Cross && (North!=Reverse));
            Hold(EKeys::E,(Missed && Page==1 && !Intro.Has(1)) || (South && Step==2090));
            Hold(EKeys::Tab,Missed && (Step==1380 || Step==1400));
            if (Fork && (Step==2080 || Step==2110 || Step==2400))
                UE_LOG(LogTemp,Display,TEXT("JC_TINGJING_YARD step=%d tiles=%d cups=%d busy=%d played=%d"),
                    Step,int(JinCi::ListeningTiles::Within(At.X,At.Y)),int(WalkIn->NearMeasures(At)),int(WalkIn->Measure().Busy),int(WalkIn->Measure().Played));
            UE_LOG(LogTemp,Display,TEXT("JC_TINGJING_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pages=%d near=%d read=%d lock=%d cue=%s detail=[%s]"),
                Step,At.X,At.Y,At.Z,PC->GetControlRotation().Yaw,Intro.Count(),Page,int(Reading),Locked,*Cue,*Detail);
            if (LaneViews)
            {
                if (Step==1340) ArtCamera({-14650,458,3740},{-14248,799,3630},61);
                if (Step==1362) ArtCamera({-14680,-533,3708},{-14397,-778,3628},58);
                if (Step==1384) ArtCamera({-13066,410,3768},{-13324,843,3625},62);
                if (Step==1406) ArtCamera({-12685,-416,3704},{-12302,-828,3623},60);
                if (Step==1428) ArtCamera({-11440,410,3725},{-11960,845,3633},62);
                if (Step==1450) ArtCamera({-11260,-482,3775},{-11225,-820,3618},67);
                for (int Shot:{1040,1054,1078,1100,1124,1146,1167,1182,1205,1231,1251,1272,1280,1305,1336,1358,1380,1402,1424,1446,1468})
                    if (Step+1==Shot) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                        FString::Printf(TEXT("Tingjing/Lane%d.png"),Shot),false,false);
            }
            if (Step==(Fork ? 2410 : 1470))
                UE_LOG(LogTemp,Display,TEXT("JC_TINGJING_END pages=%d wet=%d read=%d lock=%d"),Intro.Count(),int(Shoes.Active()),int(Reading),Locked);
            if (Step==(Fork ? 2415 : 1475) && !FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"))) FPlatformMisc::RequestExit(false);
            return;
        }
        if (ExitStudy && Step>750)
        {
            static const bool ExitViews=FParse::Param(FCommandLine::Get(),TEXT("JinCiTaiyinViews"));
            static const bool Slant=FParse::Param(FCommandLine::Get(),TEXT("JinCiTaiyinSlant"));
            static const bool South=FParse::Param(FCommandLine::Get(),TEXT("JinCiTaiyinSouth"));
            if (Step==751 && (Slant || South))
                PC->SetControlRotation(FRotator(-19,Slant ? 13. : -16.,0));
            const bool Advance=Step<1010;
            const bool Inward=(Slant || South) && Advance && Cue.Contains(TEXT("回到石道中央"));
            Hold(EKeys::W,Advance && (!Inward || Cue.Contains(TEXT("W"))));
            Hold(EKeys::A,Inward && Cue.Contains(TEXT("A")));
            Hold(EKeys::D,Inward && Cue.Contains(TEXT("D")));
            UE_LOG(LogTemp,Display,TEXT("JC_TAIYIN_RUN step=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pages=%d lock=%d read=%d cue=%s"),
                Step,At.X,At.Y,At.Z,PC->GetControlRotation().Yaw,Intro.Count(),Locked,int(Reading),*Cue);
            if (ExitViews)
            {
                if (Step==1020) ArtCamera({-18230,487,3740},{-17915,1050,3645},58);
                if (Step==1046) ArtCamera({-17930,-468,3710},{-17660,-910,3638},60);
                if (Step==1072) ArtCamera({-17150,420,3708},{-17675,930,3637},65);
                for (int Shot:{757,767,781,798,806,818,835,851,864,886,914,955,1002,1044,1070,1096})
                    if (Step+1==Shot) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                        FString::Printf(TEXT("Taiyin/Exit%d.png"),Shot),false,false);
            }
            if (Step==1019)
                UE_LOG(LogTemp,Display,TEXT("JC_TAIYIN_END pages=%d read=%d wet=%d visible=%d"),
                    Intro.Count(),int(Reading),int(Shoes.Active()),int(Prints.IsValid() && Prints->IsVisible()));
            if (!LaneStudy && Step==(ExitViews ? 1100 : 1020) && !FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats")))
                FPlatformMisc::RequestExit(false);
            return;
        }
        Hold(EKeys::W,(ToRuler && Cue.Contains(TEXT("W"))) || (March && (!ToScroll || (Follow ? Cue.Contains(TEXT("W")) : At.X<-19395.))));
        Hold(EKeys::A,(ToRuler || Round) && Cue.Contains(TEXT("A")));
        Hold(EKeys::D,((ToRuler || Round) && Cue.Contains(TEXT("D"))) ||
            (March && (Centre || (ToScroll && (Follow ? Cue.Contains(TEXT("D")) : At.Y<494.)))));
        Hold(EKeys::E,(Page==0 && First) || (!Missed && Page==1 && !Intro.Has(1)));
        Hold(EKeys::F,Step==584 || Step==610);
        Hold(EKeys::Tab,Step==712 || Step==728);
        const int FordMask=int(WalkIn->ChannelAt(0).Wet)+2*int(WalkIn->ChannelAt(1).Wet)+4*int(WalkIn->ChannelAt(2).Wet);
        UE_LOG(LogTemp,Display,TEXT("JC_LUSHI_RUN step=%d x=%.2f y=%.2f z=%.2f wet=%d lock=%d near=%d pages=%d read=%d cue=%s"),
            Step,At.X,At.Y,At.Z,FordMask,Locked,Page,Intro.Count(),int(Reading),*Cue);
        if (Views)
        {
            for (int Shot:{45,95,125,153,175,188,201,224,259,273,308,334,349,365,391,444,510,552,598,642,656,672,682,701,720,745})
                if (Step+1==Shot) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                    FString::Printf(TEXT("Lushi/Way%d.png"),Shot),false,false);
        }
        if (Step==598 || Step==672 || Step==701 || Step==720 || Step==745)
            UE_LOG(LogTemp,Display,TEXT("JC_LUSHI_SCROLL step=%d guide=%d"),Step,int(FollowingScroll()));
        if (Step==750)
            UE_LOG(LogTemp,Display,TEXT("JC_LUSHI_END pages=%d read=%d wet=%d visible=%d"),
                Intro.Count(),int(Reading),int(Shoes.Active()),int(Prints.IsValid() && Prints->IsVisible()));
        if (Step==755 && !FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats")))
            FPlatformMisc::RequestExit(false);
        return;
    }
    static const bool YinchiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiYinchiKeys"));
    if (YinchiStudy)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        constexpr double Angles[]={0.,90.,180.,270.,21.,-63.};
        const int Frame=TestInput++,Run=Frame/240,Step=Frame%240;
        if (Run>=UE_ARRAY_COUNT(Angles))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YINCHI_END routes=6"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Step)
        {
            ReturnToStart(true);
            OpenApproach(false);
            PC->SetViewTarget(this);
            if (Run>=4) SetActorLocation(GetActorLocation()+FVector(0,Run==4 ? 360. : -360.,0));
            PC->SetControlRotation(FRotator(-9,Angles[Run],0));
        }
        if (Step<32) return;
        Controls(*PC,Dt);
        const auto At=GetActorLocation();
        const FString Cue=ApproachGoal();
        const bool Near=NearPage()==0;
        const bool Cross=Run<4 && Intro.Has(0) && FParse::Param(FCommandLine::Get(),TEXT("JinCiQuchiCross"));
        const bool Walk=Step<232 && !Intro.Has(0) && !Near;
        auto Hold=[PC](FKey Code,bool Down)
        {
            if (PC->IsInputKeyDown(Code)!=Down)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Code,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        const bool Continue=Cross && Step<205;
        const bool Follow=Walk || (Continue && Cue.StartsWith(TEXT("按 ")));
        const bool Through=Continue && !Follow;
        Hold(EKeys::W,(Through && Run==0) || (Follow && Cue.Contains(TEXT("W"))));
        Hold(EKeys::S,(Through && Run==2) || (Follow && Cue.Contains(TEXT("S"))));
        Hold(EKeys::A,(Through && Run==1) || (Follow && Cue.Contains(TEXT("A"))));
        Hold(EKeys::D,(Through && Run==3) || (Follow && Cue.Contains(TEXT("D"))));
        Hold(EKeys::E,Near && !Intro.Has(0) && Step<232);
        UE_LOG(LogTemp,Display,TEXT("JC_YINCHI_ROUTE run=%d step=%d x=%.1f y=%.1f yaw=%.1f near=%d page=%d count=%d cue=%s"),
            Run,Step,At.X,At.Y,PC->GetControlRotation().Yaw,int(Near),int(Intro.Has(0)),Intro.Count(),*Cue);
        if (Step==239 && (!Intro.Has(0) || Intro.Count()!=1))
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL gauge approach run=%d"),Run);
        return;
    }
    static const bool HuimoStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiHuimoStudy"));
    if (HuimoStudy)
    {
        static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiHuimoTiming"));
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++,Shot=Frame/120,Step=Frame%120;
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (!WalkIn || Shot>=6)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_HUIMO_END frames=450 pages=%d closed=%d"),Intro.Count(),int(!Reading));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Step)
        {
            if (Shot==2)
            {
                // The sixth rubbing is the gauge. The mark must clear on
                // collection, then be reconstructed on the next arrival.
                Won=true;
                Intro={};
                for (int I=1;I<6;++I) Intro.Note(I);
                OpenApproach(false);
            }
            if (Shot>=3)
            {
                // Compare the same six pages with and without the final victory.
                Won=Shot!=4;
                OpenApproach(false);
            }
            PC->SetViewTarget(this);
            const FVector Start=!Shot ? FVector(-28705,-490,3695) :
                Shot==4 ? FVector(-28251.55,-490,3695) : Shot==5 ? FVector(-28152,-583,3695) : FVector(-28212,-442,3695);
            const double Angle=Shot && Shot<4 ? -24. : 0.;
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation(Start,FRotator(0,Angle,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-13,Angle,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot==0 || Shot>=3;
            if (Shot==1 || Shot==2) ArtCamera({-28179,-510,3716},{-28095,-576,3693},50);
        }
        if (Step>=28) Controls(*PC,Dt);
        auto Key=[PC](FKey Code,bool Down)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Code,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        if (!Shot)
        {
            if (Step==30 || Step==56) Key(EKeys::W,Step==30);
            if (Step==69 || Step==71) Key(EKeys::E,Step==69);
            if (Step==85 || Step==86 || Step==99 || Step==100) Key(EKeys::Tab,Step==85 || Step==99);
            if (Step==94 && (!Reading || SelectedPage!=0)) UE_LOG(LogTemp,Error,TEXT("JC_FAIL gauge journal"));
        }
        else
        {
            if (Step==34 || Step==(Shot<3 ? 36 : 96)) Key(EKeys::E,Step==34);
            if (Shot==5 && (Step==73 || Step==82)) Key(EKeys::D,Step==73);
        }
        if (Step<30) return;
        const auto At=GetActorLocation();
        const auto& R=WalkIn->Ruler;
        const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_HUIMO_RUN shot=%d step=%d x=%.2f y=%.2f near=%d pages=%d read=%d clean=%d pulse=%.4f lens=%.4f key=%d eye=%.2f,%.2f,%.2f yaw=%.2f goal=%s"),
            Shot,Step,At.X,At.Y,NearPage(),Intro.Count(),int(Reading),int(R.Clean),R.Rise(),R.Lens.Amount(),
            int(PC->IsInputKeyDown(EKeys::E)),Eye.X,Eye.Y,Eye.Z,PC->GetControlRotation().Yaw,*ApproachGoal());
        if (!Timing && Shot<5) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Huimo/Huimo_%04d.png"),Shot*90+Step-30),false,false);
        return;
    }
    static const bool TingqiuStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingqiuStudy"));
    if (TingqiuStudy)
    {
        static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingqiuTiming"));
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++,Shot=Frame/120,Step=Frame%120;
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (!WalkIn || !WalkIn->HasListeningTiles())
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing tiles"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const bool Slow=Shot%2==1;
        if (!Step && Shot<4)
        {
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation({Slow ? -16368. : -16432.,5869.,3694.},FRotator::ZeroRotator,
                false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-29,0,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot<2;
            if (Shot>=2) ArtCamera({-16230,5660,3721},{-16114,5865,3603},53);
        }
        auto Key=[PC](FKey Code,bool Down)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Code,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        if (Shot>=4)
        {
            if (Step>=1) Controls(*PC,Dt);
            if (Step==2 || Step==3 || Step==10 || Step==11) Key(EKeys::Tab,Step==2 || Step==10);
            if (Step==6 && !Reading) UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing listening journal"));
            if (Step==19)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_TINGQIU_END frames=360 clue=%d learned=%d closed=%d"),
                    int(Intro.Knows(0)),int(WalkIn->ListeningPractice().Learned),int(!Reading));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if (Step>=27) Controls(*PC,Dt);
        if (Slow && (Step==26 || Step==114)) Key(EKeys::LeftControl,Step==26);
        if (Step==32 || Step==(Slow ? 107 : 67)) Key(EKeys::W,Step==32);
        if (Step<30) return;
        const auto At=GetActorLocation();
        const auto& Lesson=WalkIn->ListeningPractice();
        double Lift=0.;
        for (const auto& W:Lesson.Wave) Lift=FMath::Max(Lift,W.Lift());
        const auto* Hint=YardHint(false);
        UE_LOG(LogTemp,Display,TEXT("JC_TINGQIU_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f ctrl=%d n=%d amp=%.4f hint=%s"),
            Shot,Step,At.X,At.Y,At.Z,int(Quiet),Lesson.Count,Lift,Hint ? Hint : TEXT(""));
        if (!Timing) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Tingqiu/Tingqiu_%04d.png"),Shot*90+Step-30),false,false);
        return;
    }
    static const bool ShiyinStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiShiyinStudy"));
    if (ShiyinStudy) { PrintRoute(Dt); return; }
    static const bool GuitingStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuitingStudy"));
    if (GuitingStudy) { GuitingRoute(Dt); return; }
    static const bool ZhushengStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhushengStudy"));
    if (ZhushengStudy) { ZhushengRoute(Dt); return; }
    static const bool MingliangStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiMingliangStudy"));
    if (MingliangStudy) { MingliangRoute(Dt); return; }
    static const bool GuosunStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuosunStudy"));
    if (GuosunStudy) { GuosunRoute(Dt); return; }
    static const bool RangzhuStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiRangzhuStudy"));
    if (RangzhuStudy) { RangzhuRoute(Dt); return; }
    static const bool YinpuStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiYinpuStudy"));
    if (YinpuStudy) { YinpuRoute(Dt); return; }
    static const bool FeimoStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiFeimoStudy"));
    if (FeimoStudy) { SprayRoute(Dt); return; }
    static const bool WestStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiXiyinStudy"));
    if (WestStudy)
    {
        static const bool NoShots=FParse::Param(FCommandLine::Get(),TEXT("JinCiXiyinTiming"));
        static const bool Bank=FParse::Param(FCommandLine::Get(),TEXT("JinCiWantingStudy"));
        static const bool Strafe=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingzhaoStudy"));
        static const bool SouthBank=Strafe && FParse::Param(FCommandLine::Get(),TEXT("JinCiQiboStudy"));
        static const bool TerraceRun=SouthBank && FParse::Param(FCommandLine::Get(),TEXT("JinCiQitaiStudy"));
        static const bool FernRun=TerraceRun && FParse::Param(FCommandLine::Get(),TEXT("JinCiJiejueStudy"));
        static const bool ReverseCorner=TerraceRun && NoShots && FParse::Param(FCommandLine::Get(),TEXT("JinCiQitaiReverse"));
        static const bool RushView=SouthBank && FParse::Param(FCommandLine::Get(),TEXT("JinCiPuxianStudy"));
        static const bool RimRun=RushView && FParse::Param(FCommandLine::Get(),TEXT("JinCiShuianRim"));
        static const bool SelectBank=RushView && FParse::Param(FCommandLine::Get(),TEXT("JinCiShuianViews"));
        static const bool TurnTest=RushView && NoShots && FParse::Param(FCommandLine::Get(),TEXT("JinCiPuxianMouse"));
        static const bool Steps=FParse::Param(FCommandLine::Get(),TEXT("JinCiChengjieStudy"));
        static const bool DoorRun=Steps && FParse::Param(FCommandLine::Get(),TEXT("JinCiChengjiePassage"));
        static const bool Straight=FParse::Param(FCommandLine::Get(),TEXT("JinCiChengjieBlocked"));
        static const bool Recover=FParse::Param(FCommandLine::Get(),TEXT("JinCiChengjieRescue"));
        static const bool Mouth=DoorRun && FParse::Param(FCommandLine::Get(),TEXT("JinCiJierongStudy"));
        static const bool DewRun=Mouth && FParse::Param(FCommandLine::Get(),TEXT("JinCiJiluStudy"));
        static const bool TraceDew=DewRun && FParse::Param(FCommandLine::Get(),TEXT("JinCiLiuhenStudy"));
        static const bool Backward=Mouth && FParse::Param(FCommandLine::Get(),TEXT("JinCiWangshuiBack"));
        static const bool Beam=Mouth && FParse::Param(FCommandLine::Get(),TEXT("JinCiWangshuiBeam"));
        static const bool StairRun=Mouth && FParse::Param(FCommandLine::Get(),TEXT("JinCiJielanStudy"));
        static const bool Slant=StairRun && FParse::Param(FCommandLine::Get(),TEXT("JinCiJielanSlant"));
        static const bool EastMouth=FParse::Param(FCommandLine::Get(),TEXT("JinCiJierongEast"));
        // Optional high-water dwell for interactive (asynchronous) shader testing.
        static const bool Dwell=TraceDew && FParse::Param(FCommandLine::Get(),TEXT("JinCiLiuhenApproach"));
        const int Elapsed=TestInput++;
        const int Frame=Dwell && Elapsed ? FMath::Max(1,Elapsed-240) : Elapsed;
        const int Shot=Frame<330 ? 0 : Frame<450 ? 1 : 2;
        const int Step=Frame-(Shot==0 ? 0 : Shot==1 ? 330 : 450),I=Step-30;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Frame>=720)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XIYIN_END frames=630"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Step)
        {
            ReturnToStart(true);
            if (DewRun)
            {
                Progress.Phase=Shot ? PondPhase::Exposed : PondPhase::CrossingOpen;
                Drain=Shot ? Court::Duration : 0.f;
                Bells[0].Clean(100);
                Bells[1].Clean(100);
                Sync();
            }
            const auto P=TerraceRun && Shot==2 ? FVector(-3970.,ReverseCorner ? -1200. : 1200.,249.)
                : SouthBank && !Shot ? FVector(-3380.,-1850.,249.)
                : DewRun ? FVector(-3370.,Shot==2 ? 330. : 0.,249.)
                : Mouth && Shot==2 ? FVector(EastMouth ? 3440. : -3440.,0.,249.)
                : DoorRun && !Shot ? FVector(-4210.,0.,509.) : Shot!=2 ? FVector(-3380.,2700.,249.)
                : Steps ? FVector(-3483.,1200.,249.) : FVector(Strafe ? -3380. : -3110.,1850.,249.);
            const FRotator R(0.,TerraceRun && Shot==2 ? (ReverseCorner ? 90. : -90.) : SouthBank && !Shot ? 90. : Mouth && Shot==2 ? (EastMouth ? 90. : 180.) : DoorRun && !Shot ? (Backward ? 180. : 0.) : Shot==2 && !Steps ? 90. : -90.,0.);
            PC->SetViewTarget(this);
            SetActorLocationAndRotation(P,R,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-17.,R.Yaw,0.));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
            if (Shot==1 && FernRun) ArtCamera({-3490.,-931.,225.},{-3735.,-788.,172.},58.);
            else if (Shot==1 && TerraceRun) ArtCamera({-3380.,-1140.,256.},{-3820.,-782.,279.},64.);
            else if (Shot==1 && SouthBank) ArtCamera({-3215.,-2080.,322.},{-2760.,-1790.,117.},65.);
            else if (Shot==1 && DewRun) ArtCamera({-2940.,-135.,109.},{-2140.,35.,6.},63.);
            else if (Shot==1 && Beam) ArtCamera({-3680.,-1410.,770.},{-3300.,-1930.,842.},63.);
            else if (Shot==1 && Mouth) ArtCamera({-3530.,-330.,340.},{-3030.,50.,104.},65.);
            else if (Shot==1 && DoorRun) ArtCamera({-2890.,-780.,390.},{-3600.,-214.,310.},63.);
            else if (Shot==1 && Steps) ArtCamera({-3520.,920.,251.},{-3595.,402.,258.},61.);
            else if (Shot==1 && Bank) ArtCamera({-2700.,1800.,212.},{-3000.,2110.,139.},62.);
            else if (Shot==1) ArtCamera({-3420.,2130.,240.},{-3850.,1785.,229.},62.);
        }
        if (I<0)
        {
            if (Strafe && !TerraceRun && Shot==2)
            {
                Controls(*PC,Dt);
                if (I==-24 || I==(RimRun ? -2 : -8))
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::A,I==-24 ? IE_Pressed : IE_Released,I==-24 ? 1.f : 0.f));
            }
            return;
        }
        if (FernRun && Shot==2 && !ReverseCorner && I>=62 && I<72)
        {
            if (I==62 || I==67) PC->SetControlRotation(FRotator(-17.,I==62 ? -105. : -75.,0.));
            if ((I==64 || I==69) && PC->PlayerInput)
            {
                const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
                if (Gain>0.f)
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,
                        (I==64 ? 15.f : -15.f)/Gain,1));
            }
        }
        if (RushView && !Shot && I<25)
        {
            if (TurnTest)
            {
                if (I==0 || I==12) PC->SetControlRotation(FRotator(-17.,I==0 ? 75. : 105.,0.));
                if ((I==3 || I==15) && PC->PlayerInput)
                {
                    // InputKey is upstream of the engine's per-axis sensitivity.
                    const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
                    if (Gain>0.f)
                        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,
                            (I==3 ? 15.f : -15.f)/Gain,1));
                }
            }
            else PC->SetControlRotation(FRotator(-17.,75.+15.*FMath::SmoothStep(8.,23.,double(I)),0.));
        }
        if (!Shot && !SouthBank && !DoorRun && I<37)
            PC->SetControlRotation(FRotator(-17.,-125.+35.*FMath::SmoothStep(0.,35.,double(I)),0.));
        if (Shot==1)
        {
            const double T=FMath::SmoothStep(0.,89.,double(I));
            // Cross the coping before following the retreating water, keeping
            // the ashlar face in view instead of looking through the pavement.
            const double Pan=SouthBank ? FMath::SmoothStep(12.,43.,double(I)) : 0.;
            const double Draw=SouthBank ? FMath::SmoothStep(30.,65.,double(I)) : 0.;
            const FVector Eye=FernRun ? FVector(-3490.-115.*T,-931.+320.*T,225.-29.*T)
                : TerraceRun ? FVector(-3380.-786.*T,-1140.-107.*T,256.+119.*T)
                : SouthBank ? FVector(-3215.+704.*Pan,-2080.+361.*T,322.-109.*T)
                : DewRun ? FVector(-2940.+490.*T,-135.+258.*T,109.-56.*T)
                : Beam ? FVector(-3680.+760.*T,-1410.-160.*T,770.+238.*T)
                : Mouth ? FVector(-3530.+160.*T,-330.+520.*T,340.+85.*T)
                : DoorRun ? FVector(-2890.-97.*T,-780.+655.*T,390.+83.*T)
                : Steps ? FVector(-3520.+389.*T,920.-299.*T,251.+104.*T)
                : Bank ? FVector(-2700.,1800.+422.*T,212.-109.*T)
                                   : FVector(-3420.,2130.-319.*T,240.);
            const FVector Aim=FernRun ? FVector(-3735.,-788.+249.*T,172.-6.*T)
                : TerraceRun ? FVector(-3820.-182.*T,-782.-97.*T,279.+11.*T)
                : SouthBank ? FVector(-2760.-172.*Pan,-1790.+364.*T,117.-762.*Draw)
                : DewRun ? FVector(-2140.+380.*T,35.-101.*T,6.)
                : Beam ? FVector(-3500.+400.*T,-1930.-90.*T,842.+58.*T)
                : Mouth ? FVector(-3030.,50.-125.*T,104.-55.*T)
                : DoorRun ? FVector(-3600.,-214.+206.*T,310.)
                : Steps ? FVector(-3595.+27.*T,402.-267.*T,258.)
                : Bank ? FVector(-3000.,2110.+177.*T,139.) : FVector(-3850.,1785.,229.);
            if (!TerraceRun && !DewRun && !Beam && (Bank || Mouth) && I>=30 && I<=65)
            {
                Drain=Court::Duration*FMath::SmoothStep(30.,65.,double(I));
                Sync();
            }
            if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
                Cam->SetActorLocationAndRotation(Eye,(Aim-Eye).Rotation());
        }
        else if (!InGust) Controls(*PC,Dt);
        auto Key=[&](FKey Button,int Down,int Up)
        {
            if (I==Down || I==Up)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Down ? IE_Pressed : IE_Released,I==Down ? 1.f : 0.f));
        };
        if (SouthBank && !Shot)
        {
            Key(EKeys::A,26,42);
            Key(EKeys::D,62,78);
            Key(EKeys::W,92,137);
            Key(EKeys::E,148,149);
        }
        else if (DewRun && !Shot)
        {
            if (I==15) Apply(Progress,PondAction::NorthWinch);
            Key(EKeys::W,137,296);
        }
        else if (DoorRun && !Shot)
        {
            Key(Backward ? EKeys::S : EKeys::W,36,82);
            Key(Backward ? EKeys::D : EKeys::A,91,137);
            static const bool WestHold=NoShots && Mouth && FParse::Param(FCommandLine::Get(),TEXT("JinCiFengjinWest"));
            if (WestHold) Key(EKeys::E,128,135);
            else Key(EKeys::E,148,149);
        }
        else if (!Shot)
        {
            Key(EKeys::W,36,217);
            Key(EKeys::E,225,226);
        }
        if (Shot==2)
        {
            if (TerraceRun)
            {
                Key(EKeys::W,3,25);
                const int Start=FernRun && !ReverseCorner ? 25 : 31;
                Key(ReverseCorner ? EKeys::A : EKeys::D,Start,Start+33);
                if (!ReverseCorner) Key(EKeys::W,72,165);
            }
            else if (DewRun)
            {
                Key(EKeys::D,20,36);
                Key(EKeys::S,55,202);
                if (TraceDew) Key(EKeys::S,206,228);
            }
            else if (Mouth)
            {
                if (Slant && I==38) PC->SetControlRotation(FRotator(-17.,135.,0.));
                Key(EastMouth ? EKeys::D : EKeys::S,6,24);
                Key(EastMouth ? EKeys::A : EKeys::W,47,67);
                if (Slant) Key(EastMouth ? EKeys::S : EKeys::D,47,67);
            }
            else if (Steps && Recover)
            {
                // Deliberately hold W into the cheek before following the cue.
                Key(EKeys::W,4,54);
                Key(EKeys::D,60,69);
                Key(EKeys::W,78,151);
            }
            else if (Steps && Straight && DoorRun) Key(EKeys::W,4,151);
            else if (Steps)
            {
                if (!Straight) Key(EKeys::D,4,13);
                Key(EKeys::W,26,132);
            }
            else
            {
                Key(EKeys::D,4,RimRun ? 26 : 20);
                Key(EKeys::S,RimRun ? 32 : 26,165);
            }
            if (!Mouth) Key(EKeys::E,169,170);
        }
        const auto P=GetActorLocation();
        const int Index=I+(Shot==0 ? 0 : Shot==1 ? 300 : 390);
        if (TraceDew)
            UE_LOG(LogTemp,Display,TEXT("JC_LIUHEN_RUN i=%d bronze=%.3f rest=%d light=%.3f cue=[%s]"),
                Index,WetLotus && LotusBronze.IsValid() ? LotusBronze->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f,
                int(LotusRest),LotusLight,*LotusCue(PC->GetControlRotation().Yaw));
        if (DewRun)
            UE_LOG(LogTemp,Display,TEXT("JC_JILU_RUN i=%d tide=%.3f stone=%.3f dry=%d"),
                Index,WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -9999.,
                DeckFilm.IsValid() ? DeckFilm->K2_GetScalarParameterValue(TEXT("Waterline")) :
                BridgeFinish.IsValid() ? BridgeFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f,
                int(Progress.Phase==PondPhase::Exposed));
        UE_LOG(LogTemp,Display,TEXT("JC_XIYIN_RUN i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f floor=%d wet=%.2f gust=%d goal=[%s] prompt=[%s]"),
            Index,P.X,P.Y,P.Z,PC->GetControlRotation().Yaw,int(GetCharacterMovement()->IsMovingOnGround()),Wet,int(InGust),*Objective(),*Prompt());
        static constexpr int32 BankFrames[]={4,15,32,44,50,62,74,86,100,125,145,166,217,301,312,319,326,333,337,341,348,352,365,385,390,401,414,441,490,548,558,629};
        static constexpr int32 StairFrames[]={48,70,80,85,87,89,91,93,95,107,130,147,217,301,307,319,327,333,340,352,371,385,394,405,414,420,433,439,445,452,465,490};
        if (!NoShots && (!SelectBank || Algo::Find(BankFrames,Index)) && (!StairRun || Algo::Find(StairFrames,Index)))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Xiyin/Xiyin_%04d.png"),Index),false,false);
        return;
    }
    static const bool LeapStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiDiaojieLeap"));
    if (LeapStudy)
    {
        static const bool KeysOnly=FParse::Param(FCommandLine::Get(),TEXT("JinCiDiaojieKeys"));
        const int Frame=TestInput++,Shot=Frame/180,Step=Frame%180,I=Step-30;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_DIAOJIE_LEAP_END frames=450"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Step)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Sync();
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-17.,90.,0.));
            const FVector Start=Shot==0 ? FVector(1000.,1680.,728.) :
                Shot==1 ? FVector(995.,2210.,1160.) : FVector(1079.,2399.,1160.);
            SetActorLocationAndRotation(Start,FRotator(0,90,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (I<0) return;
        Controls(*PC,Dt);
        auto Key=[&](FKey Button,int Down,int Up)
        {
            if (I==Down || I==Up)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Down ? IE_Pressed : IE_Released,I==Down ? 1.f : 0.f));
        };
        if (!Shot) Key(EKeys::W,3,35);
        Key(EKeys::E,45,46);
        Key(EKeys::E,60,61);
        Key(EKeys::W,119,134);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_DIAOJIE_LEAP i=%d x=%.2f y=%.2f z=%.2f floor=%d gust=%d phase=%d guard=%d goal=[%s] prompt=[%s]"),
            Shot*150+I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(InGust),
            int(Progress.Phase),Remaining(),*Objective(),*Prompt());
        if (!KeysOnly && !Shot) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
        return;
    }
    static const bool WinchStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiDiaojieStudy"));
    if (WinchStudy)
    {
        static const bool KeysOnly=FParse::Param(FCommandLine::Get(),TEXT("JinCiDiaojieKeys"));
        const int Frame=TestInput++,Shot=Frame/180,Step=Frame%180;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_DIAOJIE_END frames=450"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Step)
        {
            ReturnToStart(true);
            Apply(Progress,PondAction::SouthMechanism);
            Bells[0].Clean(100);
            Bells[1].Clean(100);
            Sync();
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-24.,-90.,0.));
            SetActorLocationAndRotation({300.,3500.,1000.},FRotator(0,-90,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=!Shot;
            if (Shot==1) ArtCamera({452.,1230.,1465.},{1285.,2330.,1500.},70.);
            if (Shot==2) ArtCamera({510.,310.,345.},{1000.,970.,-70.},73.);
        }
        if (Step<30) return;
        Controls(*PC,Dt);
        if (Step==35 || Step==36)
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,Step==35 ? IE_Pressed : IE_Released,Step==35 ? 1.f : 0.f));
        const int I=Shot*150+Step-30;
        if (!KeysOnly) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
        return;
    }
    static const bool JiechuStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiJiechuStudy"));
    if (JiechuStudy)
    {
        static const bool NoShots=FParse::Param(FCommandLine::Get(),TEXT("JinCiJiechuKeys"));
        static const bool Block=FParse::Param(FCommandLine::Get(),TEXT("JinCiJiechuBlock"));
        static const bool Side=FParse::Param(FCommandLine::Get(),TEXT("JinCiJiechuSide"));
        static const bool Study=FParse::Param(FCommandLine::Get(),TEXT("JinCiChutaiStudy"));
        static const bool Slant=Study && Block && FParse::Param(FCommandLine::Get(),TEXT("JinCiChutaiSlant"));
        static const bool East=Slant && FParse::Param(FCommandLine::Get(),TEXT("JinCiChutaiEast"));
        const int Frame=TestInput++,I=Frame-30;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (!Frame)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            PC->SetViewTarget(this);
            SetActorLocationAndRotation({Block ? (East ? 1098. : 902.) : Side ? 730. : 1000.,Block || Side ? 435. : 55.,-600.},
                FRotator(0.,90.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-17.,90.,0.));
        }
        if (I<0) return;
        if (I>=420)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_JIECHU_END frames=420 high=%d dry=%d"),
                int(WaterContact.Active()),int(Progress.Phase==PondPhase::Exposed));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Slant && I==34) PC->SetControlRotation(FRotator(-17.,East ? 68. : 112.,0.));
        if (Slant && I==56) PC->SetControlRotation(FRotator(-17.,90.,0.));
        if (I==165) PC->SetControlRotation(FRotator(-15.,0.,0.));
        if (I==224) PC->SetControlRotation(FRotator(-12.,-90.,0.));
        if (I==386) PC->SetControlRotation(FRotator(-12.,0.,0.));
        Controls(*PC,Dt);
        auto Key=[&](FKey K,int Start,int End){
            if (I==Start || I==End)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,I==Start ? IE_Pressed : IE_Released,
                    I==Start ? 1.f : 0.f));
        };
        if (Block)
        {
            Key(EKeys::W,6,32);
            Key(East ? EKeys::D : EKeys::A,44,Slant ? 54 : 53);
            if (Slant) Key(EKeys::S,44,54);
            Key(EKeys::W,57,Slant ? 163 : 160);
        }
        else Key(EKeys::W,6,Side ? 113 : 141);
        Key(EKeys::W,171,Side ? 224 : 205);
        Key(EKeys::W,238,338);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_JIECHU_RUN i=%d x=%.2f y=%.2f z=%.2f floor=%d marks=%d goal=[%s]"),
            I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(Trail.Active()),*Objective());
        static constexpr int Samples[]={0,12,20,27,32,36,40,43,47,52,57,63,68,75,82,90,95,99,104,109,113,118,125,139,160,183,218,240,279,330,380,410};
        if (!NoShots && (!Study || Algo::Find(Samples,I))) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
        return;
    }
    static const bool SilkStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiChuishouStudy"));
    static const bool TerraceStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiTaibaiStudy"));
    if (SilkStudy || TerraceStudy)
    {
        static const bool NoShots=FParse::Param(FCommandLine::Get(),TEXT("JinCiChuishouKeys"));
        static const bool WindStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLiangyinStudy"));
        static const bool EvadeStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLiangyinDodge"));
        const int Frame=TestInput++,I=Frame-30;
        auto* PC=CastChecked<APlayerController>(Controller);
        static const bool Overshoot=FParse::Param(FCommandLine::Get(),TEXT("JinCiLingcuiReturn"));
        static const bool SealStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLongchuStudy"));
        static const bool FirstValve=FParse::Param(FCommandLine::Get(),TEXT("JinCiLongchuValve"));
        const int Delay=Overshoot ? 80 : 0;
        static const bool StairStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhejieStudy"));
        const int Frames=StairStudy ? 570 : SealStudy ? 300 : TerraceStudy ? 330+Delay : EvadeStudy ? 555 : 480;
        if (I>=Frames)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_CHUISHOU_END frames=%d gallery=%d"),Frames,int(IsValid(Gallery)));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Frame)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            PC->SetViewTarget(this);
            OpenLoft();
            if (SealStudy) { Crown.Restore(3,true); WeightTime=1.2f; }
        }
        if (I<0) return;
        if (SealStudy)
        {
            if (I==80 && !NoShots)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera({3660.,2180.,1640.},Court::Pillar,64.);
            }
            if (I==146)
            {
                PC->SetViewTarget(this);
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=true;
                PC->SetControlRotation(FRotator(-16.,0.,0.));
            }
            if (I==204 && !FirstValve) PC->SetControlRotation(FRotator(-14.,180.,0.));
            if (StairStudy)
            {
                if (I==275) PC->SetControlRotation(FRotator(-27.,180.,0.));
                if (I==333) PC->SetControlRotation(FRotator(-32.,-90.,0.));
                if (I==448) PC->SetControlRotation(FRotator(-21.,0.,0.));
                if (I==490) PC->SetControlRotation(FRotator(-18.,-90.,0.));
            }
        }
        else if (TerraceStudy)
        {
            if (I>=25 && I<=65) PC->SetControlRotation(FRotator(-16.+.35*(I-25),.86*(I-25),0.));
            if (I==70) PC->SetControlRotation(FRotator(-12.,180.,0.));
            if (I==180+Delay) PC->SetControlRotation(FRotator(-10.,0.,0.));
        }
        else if (I==0 || I==30 || I==(EvadeStudy ? 302 : 317)) PC->SetControlRotation(FRotator(-10.,0.,0.));
        if (!TerraceStudy && I==15) PC->SetControlRotation(FRotator(-10.,180.,0.));
        if (!TerraceStudy && I==153) PC->SetControlRotation(WindStudy ? FRotator(-18.,-32.,0.) : FRotator(6.,-36.,0.));
        if (!TerraceStudy && I==280) PC->SetControlRotation(FRotator(8.,-61.,0.));
        Controls(*PC,Dt);
        auto Key=[&](FKey K,int Start,int End){
            if (I==Start || I==End)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,I==Start ? IE_Pressed : IE_Released,
                    I==Start ? 1.f : 0.f));
        };
        if (SealStudy)
        {
            Key(EKeys::E,5,6);
            if (!FirstValve) { Key(EKeys::E,45,46); Key(EKeys::E,50,51); }
            Key(EKeys::S,156,174);
            Key(EKeys::E,193,194);
            Key(EKeys::E,199,200);
            Key(EKeys::W,212,StairStudy ? 320 : FirstValve ? 230 : 257);
            if (StairStudy)
            {
                Key(EKeys::W,342,434);
                Key(EKeys::W,455,481);
                Key(EKeys::W,500,532);
            }
            if (FirstValve) { Key(EKeys::E,250,251); Key(EKeys::E,260,261); }
            if (I==38 || I==65 || I==201 || I==288)
            {
                TArray<uint8> Data;
                Snapshot(Data);
                UE_LOG(LogTemp,Display,TEXT("JC_LONGCHU_RECORD i=%d solved=%d armed=%d sluice=%d"),I,
                    int(Data[17]),int(Data[6]),int((Data[20]&4)!=0));
            }
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_LONGCHU_RUN i=%d x=%.2f y=%.2f z=%.2f floor=%d gallery=%d armed=%d sluice=%d turn=%.3f lit=%d goal=[%s] prompt=[%s]"),
                I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(IsValid(Gallery)),
                int(Progress.PillarReady),int(Sluice),PillarTurn,int(PillarLocks.IsValid() && PillarLocks->IsVisible()),*Objective(),*Prompt());
            if (!NoShots) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
            return;
        }
        if (TerraceStudy)
        {
            Key(EKeys::E,5,6);
            Key(EKeys::W,84,Overshoot ? 153 : 130);
            if (Overshoot)
            {
                Key(EKeys::S,165,208);
                Key(EKeys::LeftControl,176,214);
            }
            Key(EKeys::E,148+Delay,149+Delay);
            Key(EKeys::E,162+Delay,163+Delay);
            Key(EKeys::W,196+Delay,242+Delay);
            Key(EKeys::E,261+Delay,262+Delay);
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_TAIBAI_RUN i=%d x=%.2f y=%.2f z=%.2f floor=%d gallery=%d known=%d goal=[%s] prompt=[%s]"),
                I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(IsValid(Gallery)),
                int(Intro.Has(5)),*Objective(),*Prompt());
            if (!NoShots) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
            return;
        }
        Key(EKeys::A,35,82);
        Key(EKeys::W,90,141);
        Key(EKeys::E,161,172);
        Key(EKeys::E,183,236);
        Key(EKeys::E,246,275);
        if (WindStudy)
        {
            if (EvadeStudy) Key(EKeys::LeftShift,190,192);
            UE_LOG(LogTemp,Display,TEXT("JC_LIANGYIN_RUN i=%d threat=%.4f warning=%.4f dodge=%d breath=%.1f"),
                I,WindSeconds,Crown.Birds[1].Warning,int(Spirit.Motion==MoveKind::Dodge),Spirit.Breath);
        }
        // A forward dodge covers another 299 cm. Start the walk back 15
        // frames sooner so the turn still occurs along the east gallery.
        Key(EKeys::S,EvadeStudy ? 305 : 320,371);
        Key(EKeys::D,380,427);
        Key(EKeys::E,439,441);
        Key(EKeys::E,461,463);
        if (EvadeStudy && I>=480)
        {
            Key(EKeys::F10,481,482);
            for (int J=486;J<=498;J+=4) Key(EKeys::Down,J,J+1);
            Key(EKeys::Right,504,505);
            Key(EKeys::Left,523,524);
            Key(EKeys::F10,540,541);
            UE_LOG(LogTemp,Display,TEXT("JC_LIANGYIN_MENU i=%d paused=%d row=%d fast=%d"),
                I,int(Intermission),PauseItem,int(PerformanceMode));
        }
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_CHUISHOU_RUN i=%d x=%.2f y=%.2f z=%.2f floor=%d gallery=%d mask=%d hold=%.3f active=%d rain=%.3f life=%d goal=[%s] prompt=[%s]"),
            I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(IsValid(Gallery)),
            Crown.Mask,Crown.Hold,Crown.Active,Crown.Rain,int(Spirit.Life),*Objective(),*Prompt());
        if (!NoShots) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
        return;
    }
    static const bool RailStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLinglanStudy"));
    if (RailStudy)
    {
        static const bool BellStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiYulingStudy"));
        static const bool NoShots=FParse::Param(FCommandLine::Get(),TEXT("JinCiLinglanKeys")) ||
            FParse::Param(FCommandLine::Get(),TEXT("JinCiYulingKeys"));
        static const bool NorthStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiBeiyinStudy"));
        static const bool Overshoot=NorthStudy && !BellStudy && NoShots && FParse::Param(FCommandLine::Get(),TEXT("JinCiBeiyinRecover"));
        static const bool RibbonStudy=NorthStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiFengjinStudy"));
        static const bool Hold=RibbonStudy && NoShots && FParse::Param(FCommandLine::Get(),TEXT("JinCiFengjinHold"));
        static const bool Release=RibbonStudy && NoShots && FParse::Param(FCommandLine::Get(),TEXT("JinCiFengjinRelease"));
        const int Frames=BellStudy ? 570 : Overshoot ? 492 : 450;
        const int Frame=TestInput++,I=Frame-30;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (I>=Frames)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_LINGLAN_END frames=%d gallery=%d"),Frames,int(IsValid(Gallery)));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Frame)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            PC->SetViewTarget(this);
            SetActorLocationAndRotation({0.,470.,100.},FRotator(0.,90.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-20.,90.,0.));
        }
        if (I<0) return;
        if (!BellStudy && !Overshoot && I>=270 && I<360)
        {
            if (I==270)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera({2680.,2440.,1560.},{3066.,2750.,1481.},60);
            }
            auto* Lens=CastChecked<ACameraActor>(PC->GetViewTarget());
            const double T=FMath::SmoothStep(270.,359.,double(I));
            const FVector Eye(2680.+550.*T,2440.+145.*T,1560.-54.*T);
            Lens->SetActorLocationAndRotation(Eye,(FVector(3066.,2750.,1481.)-Eye).Rotation());
        }
        else
        {
            if (BellStudy && I>=250 && I<420)
            {
                if (I==250)
                {
                    if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                    ArtCamera({2180.,2310.,1590.},{2470.,2554.,1528.},53);
                }
                auto* Lens=CastChecked<ACameraActor>(PC->GetViewTarget());
                const double T=FMath::SmoothStep(250.,336.,double(I));
                const FVector Eye=I<337 ? FVector(2180.+192.*T,2310.-26.*T,1590.-28.*T) : FVector(2352.,2468.,1650.);
                const FVector Aim(2470.,2554.,I<337 ? 1528. : 1460.);
                Lens->SetActorLocationAndRotation(Eye,(Aim-Eye).Rotation());
            }
            if (I==(BellStudy ? 420 : 360))
            {
                PC->SetViewTarget(this);
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=true;
            }
            if (!InGust) Controls(*PC,Dt);
            auto Key=[&](FKey K,int Start,int End){
                if (I==Start || I==End)
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,I==Start ? IE_Pressed : IE_Released,
                        I==Start ? 1.f : 0.f));
            };
            Key(EKeys::W,3,Overshoot ? 106 : 87);
            if (Overshoot) Key(EKeys::S,113,129);
            const int Delay=Overshoot ? 42 : 0;
            if (Hold || Release) Key(EKeys::E,78,Hold ? 85 : 79);
            if (!Hold) Key(EKeys::E,98+Delay,99+Delay);
            if (BellStudy)
            {
                Key(EKeys::W,193,208);
                Key(EKeys::E,224,225);
                Key(EKeys::E,228,229);
                Key(EKeys::E,274,275);
                Key(EKeys::E,355,356);
                Key(EKeys::W,423,473);
                Key(EKeys::E,490,491);
            }
            else
            {
                Key(EKeys::W,193+Delay,254+Delay);
                Key(EKeys::E,375+Delay,376+Delay);
            }
        }
        const auto P=GetActorLocation();
        if (RibbonStudy && I<145)
            UE_LOG(LogTemp,Display,TEXT("JC_FENGJIN_RUN i=%d held=%d pending=%d up=%d"),
                I,int(PC->IsInputKeyDown(EKeys::E)),WindHold.Site,int(Nearby()==Action::Up));
        if (NorthStudy && I<145)
            UE_LOG(LogTemp,Display,TEXT("JC_BEIYIN_RUN i=%d cue=[%s]"),I,*LotusCue(PC->GetControlRotation().Yaw));
        UE_LOG(LogTemp,Display,TEXT("JC_LINGLAN_RUN i=%d x=%.2f y=%.2f z=%.2f floor=%d gust=%d gallery=%d goal=[%s] prompt=[%s]"),
            I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),int(InGust),int(IsValid(Gallery)),*Objective(),*Prompt());
        if (BellStudy)
        {
            if (I==215 || I==530)
            {
                FHitResult Hit;
                FCollisionQueryParams Params(SCENE_QUERY_STAT(ChimeWalk),false,this);
                const bool Obstacle=GetWorld()->SweepSingleByChannel(Hit,{2470.,2350.,1492.},{2470.,2540.,1492.},
                    FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(35.f,90.f),Params);
                UE_LOG(LogTemp,Display,TEXT("JC_YULING_GUARD i=%d block=%d gap=%.2f"),I,
                    int(Obstacle && ChimeGuard.IsValid() && Hit.GetComponent()==ChimeGuard.Get()),Hit.Distance);
            }
            const auto Echo=ChimeImage.IsValid() ? ChimeImage->K2_GetVectorParameterValue(TEXT("Echo")) : FLinearColor::Black;
            UE_LOG(LogTemp,Display,TEXT("JC_YULING_RUN i=%d pages=%d known=%d shown=%d pitch=%.4f image=%.5f wave=%.3f"),
                I,Intro.Count(),int(Intro.Has(5)),int(ChimeWater.IsValid() && ChimeWater->IsVisible()),
                ChimeBody.IsValid() ? ChimeBody->GetComponentRotation().Pitch : 0.,Echo.R,Echo.G);
        }
        if (!NoShots) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
        return;
    }
    static const bool XiejieStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiXiejieStudy"));
    if (XiejieStudy)
    {
        static const bool NoShots=FParse::Param(FCommandLine::Get(),TEXT("JinCiXiejieKeys"));
        const int Frame=TestInput++,I=Frame-30;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (I>=450)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XIEJIE_END frames=450 rest=%d"),int(LotusRest));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Frame)
        {
            ReturnToStart(true);
            Bells[0].Clean(100); Bells[1].Clean(100);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            PC->SetViewTarget(this);
            SetActorLocationAndRotation({0.,-470.,100.},FRotator(0.,-90.,0.),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-24.,-90.,0.));
        }
        if (I<0) return;
        if (I<360)
        {
            Controls(*PC,Dt);
            if (I==3 || I==146 || I==180 || I==323)
            {
                const bool Down=I==3 || I==180;
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(I<180 ? EKeys::W : EKeys::S,
                    Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            }
        }
        else
        {
            if (I==360)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera({26.,-1270.,59.},{271.,-1390.,-68.},58);
            }
            const double T=FMath::SmoothStep(360.,449.,double(I));
            const FVector Eye(26.+101.*T,-1270.-180.*T,59.-72.*T);
            auto* Lens=CastChecked<ACameraActor>(PC->GetViewTarget());
            Lens->SetActorLocationAndRotation(Eye,(FVector(248.,-1370.,-86.)-Eye).Rotation());
        }
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_XIEJIE_RUN i=%d x=%.2f y=%.2f z=%.2f floor=%d depth=%d goal=[%s]"),
            I,P.X,P.Y,P.Z,int(GetCharacterMovement()->IsMovingOnGround()),Depth(),*Objective());
        if (!NoShots) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guilian/Guilian_%04d.png"),I),false,false);
        return;
    }
    static const bool GuilianStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuilianStudy"));
    if (GuilianStudy)
    {
        static const bool ForkStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLanlianStudy"));
        static const bool KeysOnly=FParse::Param(FCommandLine::Get(),TEXT("JinCiLanlianKeys"));
        const int Frame=TestInput++,Shot=Frame/120,Step=Frame%120;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot>=(ForkStudy ? 6 : 3))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_END frames=%d rest=%d"),ForkStudy ? 540 : 270,int(LotusRest));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Frame)
        {
            ReturnToStart(true);
            Bells[0].Clean(100); Bells[1].Clean(100);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            PC->SetViewTarget(this);
            SetActorLocationAndRotation({-780,0,100},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-25,0,0));
        }
        if (!Step && (Shot==1 || Shot==2))
        {
            SetActorLocationAndRotation({-925,0,100},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (Shot==1 && ForkStudy) ArtCamera({315.,-136.,165.},{438.,-292.,88.},51);
            else if (Shot==1) ArtCamera({-270,-140,174},{18,0,12},55);
            else ArtCamera({-582,-34,1450},{64,0,0},56);
        }
        if (Shot>=3)
        {
            if (!Step)
            {
                PC->SetViewTarget(this);
                SetActorLocationAndRotation({0.,0.,110.},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=true;
            }
            const double Sweep=FMath::SmoothStep(29.,57.,double(Step));
            PC->SetControlRotation(FRotator(-21.,(Shot==4 ? -90. : Shot==5 ? 90. : 45.)*(1.-Sweep),0.));
            if (Step>=30) Controls(*PC,Dt);
            if (Step==62 || Step==101)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Shot==3 ? EKeys::W : Shot==4 ? EKeys::A : EKeys::D,
                    Step==62 ? IE_Pressed : IE_Released,Step==62 ? 1.f : 0.f));
        }
        if (!Shot)
        {
            if (Step>=32) Controls(*PC,Dt);
            auto Key=[&](FKey K,bool Down)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            if (Step==31 || Step==74) Key(EKeys::W,Step==31);
            if (Step==86 || Step==100) Key(EKeys::D,Step==86);
            if (Step==103 || Step==104) Key(EKeys::R,Step==103);
        }
        if (Step<30) return;
        const int Id=Shot*90+Step-30;
        if (Shot==1)
        {
            auto* Lens=CastChecked<ACameraActor>(PC->GetViewTarget());
            const double T=FMath::SmoothStep(29.,119.,double(Step));
            const FVector Eye=ForkStudy ? FVector(315.+229.*T,-136.-18.*T,165.-34.*T) : FVector(-270.,-140.+280.*(Step-30)/89.,174.);
            const FVector Point=ForkStudy ? FVector(438.,-292.,88.+13.*T) : FVector(18,0,12);
            Lens->SetActorLocationAndRotation(Eye,(Point-Eye).Rotation());
        }
        const auto At=GetActorLocation();
        if (ForkStudy)
        {
            using namespace BridgeGuide;
            const auto Yaw=PC->GetControlRotation().Yaw;
            auto Key=[&](Way Path){ return Lanlian::Exit(Path,At.X,At.Y,Yaw); };
            UE_LOG(LogTemp,Display,TEXT("JC_LANLIAN_RUN frame=%d floor=%d yaw=%.3f keys=%d,%d,%d fork=%d visible=%d"),
                Id,int(GetCharacterMovement()->IsMovingOnGround()),Yaw,Key(Way::Hall),Key(Way::Palace),Key(Way::Gallery),
                int(AtFork(Progress,At.X,At.Y,At.Z)),int(RailCaps.IsValid() && RailCaps->IsVisible() && !RailCaps->bHiddenInGame));
        }
        UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_FRAME i=%d x=%.2f y=%.2f z=%.2f rest=%d light=%.3f shown=%d"),
            Id,At.X,At.Y,At.Z,int(LotusRest),LotusBronze.IsValid() ?
            LotusBronze->K2_GetScalarParameterValue(TEXT("ReturnSeal")) : -1.f,
            int(LotusRelief.IsValid() && LotusRelief->IsVisible()));
        if (!KeysOnly) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Guilian/Guilian_%04d.png"),Id),false,false);
        return;
    }
    static const bool NizongStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiNizongStudy"));
    if (NizongStudy)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiNizongTiming"));
        static const bool Shoal=FParse::Param(FCommandLine::Get(),TEXT("JinCiTinggenStudy"));
        static const bool Pier=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhujiStudy"));
        static const bool PoolStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiChihenStudy"));
        static const bool Approach=PoolStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiTingguangStudy"));
        static const bool Backtrack=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhujiReturn"));
        const int Frame=TestInput++, Shot=FMath::Min(2,Frame/120), Step=Frame-Shot*120;
        if (Frame>=(Pier ? 450 : 390))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_NIZONG_END frames=%d exposed=%d wet=%.2f high=%d page=%d"),Pier ? 360 : 300,
                int(Progress.Phase==PondPhase::Exposed),Wet,int(WaterContact.Active()),int(Intro.Has(3)));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const bool Stairs=Shot==2;
        const bool Tilt=Approach && !Shot && FParse::Param(FCommandLine::Get(),TEXT("JinCiLishengTurn"));
        if (!Step)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            PC->SetViewTarget(this);
            const double Yaw=Tilt ? (Backtrack ? 70. : 110.) : 90.;
            const FVector Start=Stairs ? FVector(1570,-2110,-600) :
                PoolStudy && !Shot ? FVector(Tilt ? 2040. : Approach ? (Backtrack ? 2210. : 1870.) : 2060.,Backtrack ? -55. : 55.,-600.) :
                Pier && !Shot ? FVector(2390,-860,-600) : FVector(2600,-2540,-600);
            SetActorLocationAndRotation(Start,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(Stairs ? -15. : -32.,Yaw,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
            if (Shot==1 && Pier) ArtCamera({2050,-587,-594},{2290,-309,-660},59);
            else if (Shot==1 && Shoal) ArtCamera({2360,-1775,-635},{2120,-1925,-679},59);
            else if (Shot==1) ArtCamera({2800,-2405,-581},{2600,-2280,-689},59);
        }
        if (Approach && Stairs && (Step==59 || Step==64) && PC->PlayerInput &&
            FParse::Param(FCommandLine::Get(),TEXT("JinCiLiyingTurn")))
        {
            const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
            const float Delta=(Backtrack ? -20.f : 20.f)*(Step==59 ? 1.f : -1.f);
            if (Gain>0.f) PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,Delta/Gain,1));
        }
        if (Step>=33) Controls(*PC,Dt);
        if (Stairs && (Step==46 || Step==47))
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,Step==46 ? IE_Pressed : IE_Released,Step==46 ? 1.f : 0.f));
        if (Pier && Shot==1 && Step)
        {
            const double T=FMath::SmoothStep(26.,119.,double(Step));
            const FVector Lens(2050.+218.*T,-587.+31.*T,-594.-38.*T),Point(2290.,-309.,-660.);
            if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
                Cam->SetActorLocationAndRotation(Lens,(Point-Lens).Rotation());
        }
        if (Pier && Stairs && (Step==150 || Step==184))
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::A,Step==150 ? IE_Pressed : IE_Released,Step==150 ? 1.f : 0.f));
        const bool ReturnToFoot=Pier && Backtrack && Shot==0;
        if (Approach && !Shot)
        {
            auto Move=[&](FKey K,int Start,int End)
            {
                if (Step==Start || Step==End)
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Step==Start ? IE_Pressed : IE_Released,
                        Step==Start ? 1.f : 0.f));
            };
            if (!Tilt) Move(Backtrack ? EKeys::D : EKeys::A,32,45);
            if (Tilt && Step==36 && PC->PlayerInput)
            {
                const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
                if (Gain>0.f)
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,(Backtrack ? 20.f : -20.f)/Gain,1));
            }
            Move(Backtrack ? EKeys::S : EKeys::W,51,110);
        }
        else if (Step==32 || Step==(Stairs ? (Pier ? 145 : 136) : ReturnToFoot ? 115 : 80))
        {
            const bool Down=Step==32;
            auto Key=[&](FKey K)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            Key(ReturnToFoot ? EKeys::S : EKeys::W);
            if (!Stairs && !ReturnToFoot) Key(EKeys::LeftControl);
        }
        if (Step>=30)
        {
            const auto At=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_NIZONG_RUN shot=%d step=%d xyz=%.2f,%.2f,%.2f speed=%.0f quiet=%d marks=%d"),
                Shot,Step,At.X,At.Y,At.Z,GetCharacterMovement()->MaxWalkSpeed,int(Quiet),int(Trail.Active()));
            if (Shoal)
            {
                int Active=0;
                for (auto& Ref:SiltFans)
                    if (Ref.IsValid() && !Ref->bHiddenInGame && Ref->IsVisible()) ++Active;
                UE_LOG(LogTemp,Display,TEXT("JC_TINGGEN_RUN shot=%d step=%d active=%d known=%d goal=[%s] prompt=[%s]"),
                    Shot,Step,Active,int(Intro.Has(3)),*Objective(),*Prompt());
            }
            static constexpr int Samples[]={0,4,11,16,20,25,31,40,51,62,73,89,90,99,113,132,147,163,179,180,191,195,197,204,215,230,246,265,280,302,327,359};
            const int Sample=Shot*90+Step-30;
            if (!Timing && (!Approach || Algo::Find(Samples,Sample))) FScreenshotRequest::RequestScreenshot(
                FPaths::ProjectSavedDir()/FString::Printf(TEXT("Nizong/Nizong_%04d.png"),Sample),false,false);
        }
        return;
    }
    static const bool QuanbaiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiQuanbaiStudy"));
    if (QuanbaiStudy)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++, Shot=Frame/120, Step=Frame%120;
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (!WalkIn || !Garden)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL south trees"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Shot>=4)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QUANBAI_END frames=360 clue=%d poured=%d"),
                int(Intro.Knows(1)),int(WalkIn->Measure().TargetSmall==3 && WalkIn->Measure().Played));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const FVector Root=Shot==3 ? FVector(-15058,-4740,3600) : FVector(-16692,-7250,3600);
        const double Direction=Shot==3 ? 1. : -1.;
        if (!Step)
        {
            PC->SetViewTarget(this);
            const FVector Start=Shot<2 ? FVector(-16100,-5560,3692.15) : Root+FVector(0,-478*Direction,92.15);
            SetActorLocationAndRotation(Start,FRotator(0,90*Direction,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-12,90*Direction,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
            if (Shot==1) ArtCamera({-16455,-6955,3755},{-16692,-7250,3818},60);
        }
        if (!Shot)
        {
            if (PC->WasInputKeyJustPressed(EKeys::E)) Controls(*PC,Dt);
            if (Step==36 || Step==37)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,Step==36 ? IE_Pressed : IE_Released,Step==36 ? 1.f : 0.f));
        }
        if (Shot>=2)
        {
            if (Step==30)
            {
                int Hits=0;
                const auto& Axes=Garden->CypressAxes();
                if (Axes.Num()==10)
                    for (int K=0;K<4;++K)
                    {
                        const int Id=(Shot==2 ? 5 : 0)+K;
                        const FVector Mid=(Axes[Id]+Axes[Id+1])*.5;
                        FHitResult Hit;
                        if (GetWorld()->LineTraceSingleByChannel(Hit,Mid-FVector(52,0,0),Mid+FVector(52,0,0),
                            ECC_Pawn,FCollisionQueryParams(NAME_None,false,this)) && Hit.GetActor()==WalkIn &&
                            Cast<UCapsuleComponent>(Hit.GetComponent())) ++Hits;
                    }
                UE_LOG(LogTemp,Display,TEXT("JC_QUANBAI_SWEEP shot=%d hits=%d"),Shot,Hits);
            }
            if (Step>=33 && Step<=106) Controls(*PC,Dt);
            auto Key=[&](FKey Input,bool Down)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Input,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            if (Step==32 || Step==82) Key(EKeys::W,true);
            if (Step==70 || Step==105) Key(EKeys::W,false);
            if (Step==70 || Step==82) Key(EKeys::D,Step==70);
            if (Step>=30)
            {
                const FVector Local=GetActorLocation()-Root;
                UE_LOG(LogTemp,Display,TEXT("JC_QUANBAI_RUN shot=%d i=%d x=%.2f y=%.2f z=%.2f"),
                    Shot,Step,Local.X,Local.Y,Local.Z);
            }
        }
        if (Step>=30)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Quanbai/Quanbai_%04d.png"),Shot*90+Step-30),false,false);
        return;
    }
    static const bool JingyiStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiJingyiStudy"));
    if (JingyiStudy)
    {
        static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiJingyiTiming"));
        const int Frame=TestInput++, Shot=Frame/120, Step=Frame%120;
        if (Shot>=6)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_JINGYI_END frames=540"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        auto* PC=CastChecked<APlayerController>(Controller);
        const bool West=Shot==1;
        if (!Step)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Bells[0].Clean(100); Bells[1].Clean(100); Drain=Court::Duration; Sync();
            Puzzle.Faces={0,2,3,1};
            Below.Foes[4].Mist=0; // isolate hearing from the bell's sight cone
            SetActorLocationAndRotation(Palace::Second+FVector(West ? -460 : Shot==3 ? 240 : 435,560,94),
                FRotator(0,-90,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-34,-90,0));
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=!West;
            if (West) ArtCamera(Palace::Second+FVector(-193,102,380),Palace::Second+FVector(-460,90,8),68);
        }
        Controls(*PC,Dt);
        auto Key=[PC](FKey Input,bool Down)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Input,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        if (Shot==3 && (Step==22 || Step==105)) Key(EKeys::LeftControl,Step==22);
        if (Step==26 || Step==(Shot==3 ? 90 : 53)) Key(EKeys::W,Step==26);
        if ((Shot==2 || Shot==5) && (Step==61 || Step==79)) Key(EKeys::D,Step==61);
        if (Shot==5 && (Step==78 || Step==80)) Key(EKeys::LeftShift,Step==78);
        if (Shot==4 && Step==60) { Puzzle.Large=4; Puzzle.Small=3; }
        if (Step<30) return;
        const auto Feet=Sense();
        const int Id=West ? 2 : 3;
        const auto& F=Below.Foes[Id];
        const auto Wave=Below.GallerySurge(Id,GalleryFlow);
        const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_JINGYI_RUN shot=%d step=%d x=%.2f y=%.2f life=%d quiet=%d wet=%d danger=%d warn=%.3f aim=%.2f,%.2f wave=%.3f,%.1f flow=%.3f eye=%.2f,%.2f,%.2f"),
            Shot,Step,Feet.X,Feet.Y,Spirit.Life,int(Feet.Quiet),int(Feet.Water),Below.GalleryThreat(Feet),
            F.Warning,F.AimX,F.AimY,Wave.Time,Wave.Radius,GalleryFlow,Eye.X,Eye.Y,Eye.Z);
        if (!Timing) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Jingyi/Jingyi_%04d.png"),Shot*90+Step-30),false,false);
        return;
    }
    static const bool XinglanStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiXinglanStudy"));
    if (XinglanStudy)
    {
        const int Frame=TestInput++, Shot=Frame/120, Step=Frame%120;
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XINGLAN_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Step)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Bells[0].Clean(100); Bells[1].Clean(100); Drain=Court::Duration; Sync();
            Puzzle.Faces={0,2,3,1};
            for (int K=2;K<5;K++) Below.Foes[K].Mist=0;
            SetActorLocationAndRotation(Palace::Second+FVector(440,Shot==2 ? 940 : 290,Shot==2 ? 114 : 94),
                FRotator(0,-90,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            auto* PC=CastChecked<APlayerController>(Controller);
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot==2;
            if (Shot==2)
            {
                PC->SetViewTarget(this);
                PC->SetControlRotation(FRotator(-31,-90,0));
            }
            else ArtCamera(Palace::Second+FVector(92,-80,480),Palace::Second+FVector(440,0,16),65);
        }
        Quiet=Shot==1 || (Shot==2 && Step>=67);
        if (Step>=36 && Step<(Shot==2 ? 97 : Shot==1 ? 90 : 62))
            AddMovementInput(FVector(0,-1,0),1.f,true);
        if (Step>=30)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Xinglan/Xinglan_%04d.png"),Shot*90+Step-30),false,false);
        return;
    }
    static const bool BowlStudy=FParse::Param(FCommandLine::Get(),TEXT("JinCiLiuzhanStudy"));
    if (BowlStudy)
    {
        const int Frame=TestInput++;
        if (!Frame)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Bells[0].Clean(100); Bells[1].Clean(100); Drain=Court::Duration; Sync();
            Puzzle.Faces={0,2,3,1};
            SetActorLocationAndRotation(Palace::Second+FVector(0,-995,112),FRotator(0,-90,0),false,nullptr,ETeleportType::TeleportPhysics);
            Measuring=true;
            const bool WithHUD=FParse::Param(FCommandLine::Get(),TEXT("JinCiLiuzhanHUD"));
            if (WithHUD) CastChecked<APlayerController>(Controller)->SetViewTarget(this);
            else
            {
                if (auto* HUD=CastChecked<APlayerController>(Controller)->GetHUD()) HUD->bShowHUD=false;
                ArtCamera(Palace::Second+FVector(0,-970,359),Palace::Second+FVector(0,-1238,84),65);
            }
        }
        if (Frame>=60 && Frame<240 && (Frame-60)%30==0)
        {
            CupMenu.Hint(Puzzle);
            if (!CupMenu.Suggested || !CupMenu.Stream.Start(Puzzle,CupMenu.Accept()))
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL liuzhan frame=%d"),Frame);
                FPlatformMisc::RequestExit(false);
            }
        }
        if (Frame>=30 && Frame<240)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Liuzhan/Pool_%03d.png"),Frame-30),false,false);
        if (Frame==240)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_LIUZHAN_END frames=210 solved=%d"),int(Puzzle.Solved()));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==454 || Stage==455 || Stage==456)
    {
        const int Frame=TestInput++,Shot=Frame/120,Step=Frame%120;
        const bool Mirror=Stage!=454;
        const bool Fitted=Stage==456 ? JinCiGarden::Variant().Shoulan : Mirror ? JinCiGarden::Variant().Lianbo : JinCiGarden::Variant().Chulan;
        const TCHAR* Study=Stage==456 ? TEXT("Shoulan") : Mirror ? TEXT("Lianbo") : TEXT("Chulan");
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_END frames=270"),Stage==456 ? TEXT("SHOULAN") : Mirror ? TEXT("LIANBO") : TEXT("CHULAN"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Step)
        {
            Progress.Phase=(Shot==2 || Mirror) ? PondPhase::CrossingOpen : PondPhase::Exposed;
            Drain=Shot==2 ? 0.f : Mirror ? Court::Duration*(Shot ? .72f : .61f) : Court::Duration;
            Bells[0].Clean(100); Bells[1].Clean(100);
            Sync();
            SetActorLocationAndRotation(Shot ? FVector(-4200,0,505) : Mirror ? FVector(1450,990,-210) : FVector(1450,1655,-542),
                FRotator(0,90,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (Shot)
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (Shot==1 && Mirror) ArtCamera({2060,1680,-390},{1660,2130,-640},61);
            else if (Shot==1) ArtCamera({1880,1840,-91},{1450,2225,-315},64);
            if (Shot==2) ArtCamera({1675,1345,235},{1450,2210,-450},58);
        }
        if (!Shot)
            PC->SetControlRotation(FRotator(-12,78+24*FMath::SmoothStep(30.,119.,double(Step)),0));
        // The normal Advance() clock drives the drain, including FinishDrain.
        if (Shot==2 && Step==6) Apply(Progress,PondAction::NorthWinch);
        if (Step<30) return;
        const int At=Shot*90+Step-30;
        UpdatePieces();
        PalaceActor->TraceCanal(At,WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -9999.,
                                Routes(Progress).Underground);
        if (Mirror)
        {
            auto* Film=CanalWater.Get();
            UE_LOG(LogTemp,Display,TEXT("JC_LIANBO_VIEW frame=%d active=%d z=%.2f yaw=%.2f"),
                At,int(Film && Film->IsVisible() && !Film->bHiddenInGame),
                Film ? Film->GetComponentLocation().Z : -9999.,PC->GetControlRotation().Yaw);
        }
        const FString Folder=FPaths::ProjectSavedDir()/Study/(Fitted ? TEXT("after") : TEXT("before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("%s_%04d.png"),Study,At),false,false);
        return;
    }
    if (Stage==452) { StudyCanal(Dt); return; }
    if (Stage==449 || Stage==450 || Stage==451 || Stage==453 || Stage==457 || Stage==458 || Stage==459 || Stage==460 || Stage==461)
    {
        const int Frame=TestInput++,Shot=Frame/120,TickInShot=Frame%120;
        auto* PC=CastChecked<APlayerController>(Controller);
        const bool Banks=Stage==461,Contact=Stage==460 || Banks,Ranges=Stage==459,Flowers=Stage==458 || Ranges || Contact;
        const bool Arch=Stage==457,Fringe=Stage==453;
        const bool Weeds=Stage==451 || Arch || Flowers,Stairs=Stage==450;
        const auto& Edition=JinCiGarden::Variant();
        const bool Fitted=Banks ? Edition.Fenan : Contact ? Edition.Qianhen : Ranges ? Edition.Suijing : Flowers ? Edition.Zesui : Arch ? Edition.Gongji :
            Fringe ? Edition.Shixi : Weeds ? Edition.Tingpu : Stairs ? Edition.Baijie : Edition.Zemai;
        const TCHAR* Study=Banks ? TEXT("Fenan") : Contact ? TEXT("Qianhen") : Ranges ? TEXT("Suijing") : Flowers ? TEXT("Zesui") : Arch ? TEXT("Gongji") :
            Fringe ? TEXT("Shixi") : Weeds ? TEXT("Tingpu") : Stairs ? TEXT("Baijie") : TEXT("Zemai");
        const TCHAR* Tag=Banks ? TEXT("FENAN") : Contact ? TEXT("QIANHEN") : Ranges ? TEXT("SUIJING") : Flowers ? TEXT("ZESUI") : Arch ? TEXT("GONGJI") :
            Fringe ? TEXT("SHIXI") : Weeds ? TEXT("TINGPU") : Stairs ? TEXT("BAIJIE") : TEXT("ZEMAI");
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_END frames=270"),Tag);
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TickInShot)
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            SetActorLocationAndRotation(Shot ? FVector(-4200,0,505) : Fringe ? FVector(1040,2472,-600) : FVector(1980,-1960,-600),
                FRotator(0,135,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (Shot)
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (Shot==1 && Stairs) ArtCamera({1900,-2130,-490},{1440,-1570,-558},67);
            if (Shot==1 && Flowers) ArtCamera({1925,-1792,-650},{1713,-1582,-671},60);
            else if (Shot==1 && Arch) ArtCamera({2150,-1568,-625},{1670,-1480,-654},59);
            else if (Shot==1 && Weeds) ArtCamera({1970,-1830,-604},{1700,-1470,-669},64);
            if (Shot==1 && Fringe) ArtCamera({1190,2675,-591},{1535,2920,-667},65);
            if (Shot==1 && !Stairs && !Weeds && !Fringe) ArtCamera({980,-1050,-569},{52,15,-672},72);
            if (Shot==2 && Banks) ArtCamera({-2370,-2625,213.5},{-2046,-2950,171},56);
            else if (Shot==2 && Ranges) ArtCamera({2070,-1750,-399},{1690,-1555,-675},72);
            else if (Shot==2 && Flowers) ArtCamera({2070,-1750,-399},{1690,-1555,-675},51);
            else if (Shot==2 && Fringe) ArtCamera({980,1730,480},{1700,2880,-680},64);
            else if (Shot==2) ArtCamera({2680,-2410,660},{1220,-1210,-680},63);
        }
        const double T=FMath::Clamp(double(TickInShot-30)/89.,0.,1.);
        if (!Shot) PC->SetControlRotation(FRotator(-23,(Fringe ? 40 : 128)+(Fringe ? 38 : 22)*FMath::SmoothStep(0.,1.,T),0));
        if (Shot==2 && Ranges)
        {
            // Keep the same patch in frame as UE selects the mesh detail.
            const FVector Target(1690,-1555,-675);
            const FVector Eye=FMath::Lerp(FVector(2070,-1750,-399),FVector(2680,-2410,3170),T);
            auto* Dolly=CastChecked<ACameraActor>(PC->GetViewTarget());
            Dolly->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
            if (TickInShot>=30)
                UE_LOG(LogTemp,Display,TEXT("JC_SUIJING_EYE step=%d eye=%s"),TickInShot-30,*Dolly->GetActorLocation().ToString());
        }
        else if (Shot==2)
        {
            Drain=Court::Duration*(Stairs || Banks ? T : .68+.32*T);
            Sync();
        }
        if (TickInShot<30) return;
        const int At=Shot*90+TickInShot-30;
        if (Stairs)
        {
            int32 Shown=0;
            for (const auto& Ref:ReturnFlights)
                if (Ref.IsValid() && Ref->IsVisible() && !Ref->bHiddenInGame) ++Shown;
            UE_LOG(LogTemp,Display,TEXT("JC_BAIJIE_SHOW frame=%d visible=%d"),At,Shown);
        }
        if (Weeds || Fringe)
        {
            const auto& Patches=Fringe ? BankWeeds : BedWeeds;
            int32 Mask=0;
            for (int32 Index=0;Index<Patches.Num();++Index)
                if (auto* Patch=Patches[Index].Get(); Patch && Patch->IsVisible() && !Patch->bHiddenInGame)
                    Mask|=1<<Index;
            UE_LOG(LogTemp,Display,TEXT("JC_%s_SHOW frame=%d mask=%d"),Tag,At,Mask);
        }
        UE_LOG(LogTemp,Display,TEXT("JC_%s_VIEW frame=%d shot=%d tide=%.2f yaw=%.2f material=%.2f"),
            Tag,At,Shot,WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -9999.,
            PC->GetControlRotation().Yaw,BedFinish.IsValid() ? BedFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f);
        const FString Folder=FPaths::ProjectSavedDir()/Study/(Fitted ? TEXT("after") : TEXT("before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("%s_%04d.png"),Study,At),false,false);
        return;
    }
    if (Stage==488 || Stage==489)
    {
        struct FVergeView { const TCHAR* Label; FVector Eye, Target; float Fov; };
        static const FVergeView Views[]={
            {TEXT("Ripple"),{-28013,-412,3647},{-27925,-809,3594},36},
            {TEXT("West"),{-27946,-943,3632},{-28048,-995,3611},58},
            {TEXT("Root"),{-28145,-960,3631},{-28048,-1006,3618},57},
            {TEXT("Edge"),{-28150,-903,3644},{-28046,-1218,3607},46},
            {TEXT("East"),{-27595,1182,3639},{-27752,1140,3606},52},
            {TEXT("Five"),{-26640,-1460,3649},{-26548,-1336,3609},62},
            {TEXT("Nine"),{-24825,990,3649},{-24752,1255,3607},49},
            {TEXT("Shade"),{-28136,1932,3637},{-28048,1809,3610},55},
            {TEXT("Breeze"),{-28153,-1214,3628},{-28047,-1127,3609},64}
        };
        // Return to the same lens and eye from both sides of the transition band.
        static const FVergeView RangeViews[]={
            {TEXT("Approach"),{-28048,-450,3770},{-28048,-1160,3609},90},
            {TEXT("Out"),{-28048,260,3770},{-28048,-1160,3609},90},
            {TEXT("Far"),{-28048,650,3770},{-28048,-1160,3609},90},
            {TEXT("Back"),{-28048,260,3770},{-28048,-1160,3609},90},
            {TEXT("Return"),{-28048,-450,3770},{-28048,-1160,3609},90},
            {TEXT("Lens"),{-28048,650,3770},{-28048,-1160,3609},29}
        };
        const int Frame=TestInput++;
        auto* PC=CastChecked<APlayerController>(Controller);
        auto Shot=[](const FString& Name)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QUTAI_VIEW shot=%s"),*Name);
            FScreenshotRequest::RequestScreenshot(TEXT("Moss")+Name,false,false);
        };
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
            Pass({-28390,-286,3695},-32,TEXT(""));
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-16,-32,0));
            MessageFor=0;
        }
        if (Frame==55) Shot(TEXT("Play"));
        if (Frame==61)
        {
            Pass({-28240,-841,3695},-57,TEXT(""));
            PC->SetControlRotation(FRotator(-21,-57,0));
            MessageFor=0;
        }
        if (Frame==110) Shot(TEXT("Walk"));
        const int Offset=Frame-120;
        constexpr int Base=UE_ARRAY_COUNT(Views)*40;
        const int End=Base+(Stage==489 ? UE_ARRAY_COUNT(RangeViews)*40 : 0);
        if (Offset>=0 && Offset<End)
        {
            if (!Offset)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                Pass({-28930,0,3695},0,TEXT(""));
            }
            const auto& V=Offset<Base ? Views[Offset/40] : RangeViews[(Offset-Base)/40];
            if (Offset%40==0) ArtCamera(V.Eye,V.Target,V.Fov);
            if (Offset%40==34) Shot(V.Label);
        }
        if (Stage==488 && Offset>=End && Offset<End+72 && (Offset-End)%6==0)
            Shot(FString::Printf(TEXT("Wind%02d"),(Offset-End)/6));
        if (Stage==488 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYeshaoStudy")))
        {
            // The pale west paving reveals any gaps in a rolling, edge-on blade.
            // Let temporal history settle again before sampling at 10 Hz.
            const int Tail=Offset-End-80;
            if (Tail==0) ArtCamera(Views[1].Eye,Views[1].Target,Views[1].Fov);
            if (Tail>=36 && Tail<108 && (Tail-36)%3==0)
                Shot(FString::Printf(TEXT("Tip%02d"),(Tail-36)/3));
            if (Tail==117)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_YESHAO_END frames=47"));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if (Offset==End+(Stage==489 ? 12 : 84))
        {
            UE_LOG(LogTemp,Display,TEXT("%s"),Stage==489 ? TEXT("JC_YUANTAI_END frames=17") : TEXT("JC_QUTAI_END frames=23"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==493)
    {
        // Keep the default player cameras first, before using a detached view.
        struct FBoardView { const TCHAR* Label; FVector Eye,Target; float Fov; };
        static const FBoardView Views[]={
            {TEXT("Gate"),{-30300,0,4050},{-29722,0,4119},58},
            {TEXT("GateSide"),{-30020,417,3930},{-29722,96,4119},55},
            {TEXT("Rail"),{-29871,-243,4053},{-29722,-213,4120},46},
            {TEXT("Avenue"),{-22400,0,3770},{-19370,0,3970},66},
            {TEXT("Stage"),{-19948,0,4118},{-19390,0,4187},58},
            {TEXT("StageSide"),{-19850,-578,3840},{-19390,0,4187},44},
            {TEXT("Upper"),{-20300,345,4390},{-19365,345,4770},50},
            {TEXT("Paint"),{-19912,-875,4068},{-19356,-840,4164},44},
            {TEXT("Return"),{-17960,648,4010},{-18244,624,4164},57},
            {TEXT("GatePaint"),{-30200,510,4010},{-29636,482,4096},45}
        };
        const bool Fascia=FParse::Param(FCommandLine::Get(),TEXT("JinCiCaifangStudy"));
        const int ViewCount=Fascia ? UE_ARRAY_COUNT(Views) : 6;
        const int Frame=TestInput++;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
            PC->SetViewTarget(this);
        }
        if (Frame==60)
        {
            Pass({-20450,0,3600},0,TEXT(""));
            MessageFor=0;
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(1,0,0));
        }
        if (Frame==120)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            Pass({-21100,0,3695},0,TEXT(""));
        }
        const int Index=(Frame-120)/45;
        if (Frame>=120 && Index>=ViewCount)
        {
            UE_LOG(LogTemp,Display,TEXT("%s"),Fascia ? TEXT("JC_CAIFANG_END frames=12") : TEXT("JC_YUNBIAN_END frames=8"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Frame>=120 && (Frame-120)%45==0)
        {
            const auto& V=Views[Index];
            ArtCamera(V.Eye,V.Target,V.Fov);
        }
        if (Frame==54 || Frame==114 || (Frame>=120 && (Frame-120)%45==39))
        {
            const TCHAR* Name=Frame==54 ? TEXT("Mountain") : Frame==114 ? TEXT("WaterStage") : Views[Index].Label;
            UE_LOG(LogTemp,Display,TEXT("JC_YUNBIAN_VIEW shot=%s frame=%d"),Name,Frame);
            FScreenshotRequest::RequestScreenshot(FString(TEXT("Board"))+Name,false,false);
        }
        return;
    }
    if (Stage==487 || Stage==490 || Stage==491 || Stage==492)
    {
        struct FWaterView { const TCHAR* Label; FVector Eye, Target; float Fov; };
        static const FWaterView Views[]={
            {TEXT("Side"),{-28189,-287,3740},{-28077,-586,3722},47},
            {TEXT("Gauge"),{-27731,-325,3727},{-27927,-481,3594},50},
            {TEXT("Lamp"),{-27748,-844,3702},{-27940,-826,3594},39},
            {TEXT("Pair"),{-28048,-166,3728},{-27900,-63,3594},58},
            {TEXT("Five"),{-26626,-365,3830},{-26400,-12,3594},72},
            {TEXT("Nine"),{-25145,-467,3864},{-24900,36,3594},72},
            {TEXT("East"),{-28080,289,3652},{-27920,381,3594},50},
            {TEXT("Bank"),{-28387,-373,3741},{-28077,-652,3681},57},
            {TEXT("Ripple"),{-28013,-412,3647},{-27925,-809,3594},36}
        };
        static const FWaterView CopperViews[]={
            {TEXT("Joint"),{-28055,-31,3623},{-28027.5,0,3604},54},
            {TEXT("Turn"),{-28142,-405,3667},{-28029,-472,3603},52},
            {TEXT("Inlay"),{-28248,-430,3630},{-28204,-472,3602},48},
            {TEXT("Sun"),{-26563,191,3639},{-26527.5,259,3604},49},
            {TEXT("Road"),{-28530,-332,3668},{-27990,-509,3602},63}
        };
        static const FWaterView TreeViews[]={
            {TEXT("Cross"),{-27960,-745,3768},{-27234,-1490,4010},61},
            {TEXT("Fork"),{-27475,-1260,3758},{-27230,-1490,3940},59},
            {TEXT("East"),{-26618,-1276,3752},{-27234,-1490,3970},72},
            {TEXT("Edge"),{-27520,-1045,3984},{-27210,-1425,4087},43},
            {TEXT("Root"),{-27420,-1340,3680},{-27234,-1490,3678},56},
            {TEXT("Path"),{-27180,180,3760},{-27234,-1490,3986},57},
            {TEXT("Look"),{-27246,-1476,3770},{-27216,-1415,4199},86},
            {TEXT("Buds"),{-27734,-1460,4035},{-27364,-1492,4081},43}
        };
        static const FWaterView RangeViews[]={
            {TEXT("Avenue"),{-29460,-1360,3770},{-27234,-1490,3975},83},
            {TEXT("Zoom"),{-29460,-1360,3770},{-27234,-1490,3975},34},
            {TEXT("Cross"),{-27960,-745,3768},{-27234,-1490,4010},61},
            {TEXT("Near"),{-28450,-1300,3760},{-27234,-1490,3990},90},
            {TEXT("Retreat"),{-29500,-1300,3760},{-27234,-1490,3990},90},
            {TEXT("Return"),{-28450,-1300,3760},{-27234,-1490,3990},90},
            {TEXT("Buds"),{-27734,-1460,4035},{-27364,-1492,4081},43},
            {TEXT("Wind"),{-29320,-1320,3800},{-27234,-1490,4040},90}
        };
        static const FWaterView DriftViews[]={
            {TEXT("Cross"),{-27960,-745,3768},{-27234,-1490,4010},61},
            {TEXT("Paving"),{-27670,-988,3762},{-27270,-1410,3638},72},
            {TEXT("Roots"),{-27420,-1185,3690},{-27254,-1442,3614},63},
            {TEXT("Rim"),{-27778,-1002,3672},{-27720,-1290,3600},59},
            {TEXT("Bed"),{-27234,-1490,4300},{-27234,-1489,3600},73},
            {TEXT("Low"),{-27376,-1240,3624},{-27350,-1370,3601},57},
            {TEXT("Leaf"),{-27376,-1286,3642},{-27351,-1366,3600},54},
            {TEXT("Still"),{-27341,-1368,3664},{-27341,-1367,3600},63}
        };
        static const FWaterView FloatingViews[]={
            {TEXT("Rim"),{-27778,-1002,3672},{-27720,-1290,3600},59},
            {TEXT("Approach"),{-28203,-1145,3760},{-27845,-1460,3596},71},
            {TEXT("Channel"),{-27963,-1065,3681},{-27832,-1460,3594},66},
            {TEXT("Across"),{-27980,-1602,3647},{-27824,-1548,3594},54},
            {TEXT("Lip"),{-27857,-1666,3617},{-27832,-1548,3595},48},
            {TEXT("Ink"),{-28048,-166,3728},{-27900,-63,3594},58},
            {TEXT("Second"),{-26561,-1602,3675},{-26330,-1548,3594},54},
            {TEXT("Eddy"),{-27824,-1548,3670},{-27823,-1548,3594},72}
        };
        static_assert(UE_ARRAY_COUNT(FloatingViews)==UE_ARRAY_COUNT(TreeViews));
        static_assert(UE_ARRAY_COUNT(DriftViews)==UE_ARRAY_COUNT(TreeViews));
        static_assert(UE_ARRAY_COUNT(RangeViews)==UE_ARRAY_COUNT(TreeViews));
        static const FWaterView StoneViews[]={
            {TEXT("Lip"),{-27981,-938,3621},{-28035,-920,3602},54},
            {TEXT("Rush"),{-28010,-883,3619},{-28034,-1035,3604},49},
            {TEXT("Crest"),{-27772,702,3639},{-27764,1035,3604},44},
            {TEXT("Sill"),{-24741,464,3632},{-24764,521,3603},52}
        };
        const int Frame=TestInput++;
        auto* PC=CastChecked<APlayerController>(Controller);
        auto Shot=[](const FString& Name)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QUYING_VIEW shot=%s"),*Name);
            FScreenshotRequest::RequestScreenshot(TEXT("Flow")+Name,false,false);
        };
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
            Pass({-28390,-286,3695},-32,TEXT(""));
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-16,-32,0));
            MessageFor=0;
        }
        if (Frame==55) Shot(TEXT("Play"));
        const int Offset=Frame-65;
        constexpr int BaseFrames=UE_ARRAY_COUNT(Views)*44;
        constexpr int CopperEnd=BaseFrames+UE_ARRAY_COUNT(CopperViews)*44;
        const int End=Stage==492 ? UE_ARRAY_COUNT(TreeViews)*44 :
            Stage==487 ? BaseFrames : Stage==490 ? CopperEnd : CopperEnd+UE_ARRAY_COUNT(StoneViews)*44;
        if (Offset>=0 && Offset<End)
        {
            if (!Offset)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                Pass({-28930,0,3695},0,TEXT(""));
            }
            const bool FanRange=Stage==492 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYuanxingStudy"));
            const bool Drift=Stage==492 && FParse::Param(FCommandLine::Get(),TEXT("JinCiLuoxingStudy"));
            const bool Floating=Stage==492 && FParse::Param(FCommandLine::Get(),TEXT("JinCiPiaoxingStudy"));
            // The first seven views cover the crossing, leaves and two ink traces.
            // Reuse the low channel camera for the fixed-time wave sequence.
            static const FWaterView Ripple={TEXT("Ripple"),{-28013,-412,3647},{-27925,-809,3594},36};
            const bool Current=Floating && FParse::Param(FCommandLine::Get(),TEXT("JinCiHuilanStudy"));
            const bool Branch=FanRange && FParse::Param(FCommandLine::Get(),TEXT("JinCiXingzhiStudy"));
            static const FWaterView Leader={TEXT("Leader"),{-29460,-1360,3770},{-27294,-1258,4412},12};
            static const FWaterView Lateral={TEXT("Lateral"),{-27345,-860,4360},{-27294,-1258,4412},32};
            const auto& V=Branch && Offset/44==1 ? Leader : Branch && Offset/44==6 ? Lateral :
                Current && Offset/44==7 ? Ripple : Current && Offset/44==0 ? FloatingViews[7] :
                Floating ? FloatingViews[Offset/44] : Drift ? DriftViews[Offset/44] : FanRange ? RangeViews[Offset/44] : Stage==492 ? TreeViews[Offset/44] :
                Offset<BaseFrames ? Views[Offset/44] : Offset<CopperEnd ?
                CopperViews[(Offset-BaseFrames)/44] : StoneViews[(Offset-CopperEnd)/44];
            if (Offset%44==0) ArtCamera(V.Eye,V.Target,V.Fov);
            if (Offset%44==38) Shot(V.Label);
        }
        if ((Stage==487 || Stage==492) && Offset>=End && Offset<End+72 && (Offset-End)%3==0)
            Shot(FString::Printf(TEXT("Time%02d"),(Offset-End)/3));
        if (Offset==End+((Stage==487 || Stage==492) ? 84 : 12))
        {
            UE_LOG(LogTemp,Display,TEXT("%s"),Stage==492 ? TEXT("JC_SHUXING_END frames=33") :
                Stage==491 ? TEXT("JC_QUSHI_END frames=19") :
                Stage==490 ? TEXT("JC_CHENTONG_END frames=15") : TEXT("JC_QUYING_END frames=34"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==486)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++;
        auto Shot=[&](const TCHAR* Label)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QUMING_VIEW shot=%s pages=%d notice=%d"),Label,Intro.Rubbings,PageNotice);
            FScreenshotRequest::RequestScreenshot(Label,false,false);
        };
        if (!Frame)
        {
            ReturnToStart(true);
            OpenApproach(false);
            Pass({-28390,-286,3695},-32,TEXT(""));
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-16,-32,0));
            MessageFor=0;
        }
        if (Frame==55) Shot(TEXT("GaugePlay"));
        if (Frame==65)
        {
            Pass(River::Pages[0]+FVector(-112,48,0),-24,TEXT(""));
            PC->SetControlRotation(FRotator(-12,-24,0));
            MessageFor=0;
        }
        if (Frame==105) Shot(TEXT("GaugePrompt"));
        if (Frame==111 || Frame==160)
        {
            if (NearPage()!=0 || Nearby()!=Action::Rubbing)
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL gate rubbing at %s"),*GetActorLocation().ToString());
                FPlatformMisc::RequestExit(false);
                return;
            }
            Use();
        }
        if (Frame==146) Shot(TEXT("GaugeClaim"));
        if (Frame==195) Shot(TEXT("GaugeRead"));
        if (Frame==205)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            Pass({-28930,0,3695},0,TEXT(""));
            ArtCamera({-28387,-373,3741},{-28077,-652,3681},57);
        }
        if (Frame==245) Shot(TEXT("GaugeBank"));
        if (Frame==255) ArtCamera({-28214,-487,3718},{-28091,-574,3694},41);
        if (Frame==295) Shot(TEXT("GaugeInk"));
        if (Frame==305) ArtCamera({-28224,-467,3868},{-28077,-586,3782},45);
        if (Frame==345) Shot(TEXT("GaugeCap"));
        if (Frame==355) ArtCamera({-28189,-287,3740},{-28077,-586,3722},47);
        if (Frame==395) Shot(TEXT("GaugeSide"));
        if (Frame==410)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QUMING_END frames=8"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==485)
    {
        // Isolated plate proof. Use the live interaction twice at the bridge,
        // then restore journal bits to inspect the six original lecterns.
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Frame=TestInput++;
        auto Shot=[&](const FString& Label)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_LIUMO_VIEW shot=%s pages=%d notice=%d"),*Label,Intro.Rubbings,PageNotice);
            FScreenshotRequest::RequestScreenshot(Label,false,false);
        };
        if (!Frame)
        {
            ReturnToStart(true);
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            Pass(River::Pages[3]+FVector(-131,44,0),-20,TEXT(""));
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-18,-20,0));
            MessageFor=0;
        }
        if (Frame==55) Shot(TEXT("InkBlank"));
        if (Frame==64 || Frame==102)
        {
            if (NearPage()!=3 || Nearby()!=Action::Rubbing)
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL unready desk at %s"),*GetActorLocation().ToString());
                FPlatformMisc::RequestExit(false);
                return;
            }
            Use();
        }
        if (Frame==86) Shot(TEXT("InkClaim"));
        if (Frame==124) Shot(TEXT("InkRead"));
        if (Frame==132)
        {
            Intro.Restore(0,0,0);
            MessageFor=0;
            PageNotice=-1;
        }
        if (Frame==155) Shot(TEXT("InkClear"));
        if (Frame>=165 && Frame<435)
        {
            const int Id=(Frame-165)/45,Step=(Frame-165)%45;
            if (!Step)
            {
                if (!Id)
                {
                    Intro.Restore(63,0,0);
                    OpenApproach(false);
                    if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                }
                if (Id==2) CloseApproach();
                const FVector Point=River::Pages[Id]+FVector(0,0,74);
                const FRotator Rot(0,River::Facing[Id],0);
                ArtCamera(Point+Rot.RotateVector(FVector(49,0,90)),Point,52);
            }
            if (Step==38) Shot(FString::Printf(TEXT("InkDesk%d"),Id));
        }
        if (Frame==445)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_LIUMO_END frames=10"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==484)
    {
        const int32 TickIndex=TestInput++;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (!TickIndex)
        {
            ReturnToStart(true);
            OpenApproach(false);
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation({-20233,347,3695},FRotator(0,-8,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-9,-8,0));
        }
        if (TickIndex<40) return;
        const int32 Shot=(TickIndex-40)/110,Frame=(TickIndex-40)%110-20;
        if (Shot>=5)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YANJIE_END frames=450"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Frame==-20 && Shot)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (Shot==1) ArtCamera({-20142,701,3700},{-19733,500,3624},67);
            if (Shot==2) ArtCamera({-20019,626,3655},{-19912,540,3615},58);
            if (Shot==3) ArtCamera({-19905,-638,3643},{-20032,-542,3611},54);
            if (Shot==4) ArtCamera({-19690,-1020,3792},{-19642,37,3644},69);
        }
        if (Frame<0) return;
        const int32 At=Shot*90+Frame;
        UE_LOG(LogTemp,Display,TEXT("JC_YANJIE_VIEW frame=%d loc=%s"),At,*GetActorLocation().ToString());
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Verge%04d"),At),false,false);
        return;
    }
    if (Stage==483)
    {
        const int32 Frame=TestInput++-60;
        if (Frame==-60)
        {
            ReturnToStart(true);
            OpenApproach(false);
            auto* PC=CastChecked<APlayerController>(Controller);
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation({-20450,0,3695},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(1,0,0));
        }
        if (Frame==90) ArtCamera({-19668,694,3930},{-19415,694,3615},62);
        if (Frame<0 || (Frame>=90 && Frame<110)) return;
        if (Frame>=200)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_WENJIN_END frames=180"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const int32 At=Frame<90 ? Frame : Frame-20;
        UE_LOG(LogTemp,Display,TEXT("JC_WENJIN_VIEW frame=%d loc=%s"),At,*GetActorLocation().ToString());
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Inlay%04d"),At),false,false);
        return;
    }
    if (Stage==482)
    {
        // Use the normal lesson timer. Skip its first window and answer the second.
        const int32 Frame=TestInput++-60;
        if (Frame==-60)
        {
            ReturnToStart(true);
            OpenApproach(false);
            auto* PC=CastChecked<APlayerController>(Controller);
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation({-20110,-68,3695},FRotator(0,12,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-9,12,0));
        }
        if (Frame<0) return;
        if (!Frame) Locked=ChooseBell(850);
        if (Frame==4) BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        if (Frame>100 && Intro.Hint()==2 && Spirit.Ready() && Intro.Warning>0 && Intro.Warning<.12f)
            BeginMotion(MoveKind::Echo,FVector::ZeroVector);
        if (Frame>=180)
        {
            if (Intro.Lessons!=7 || Spirit.Life!=100 || Intro.Warning>0)
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL missed echo retry"));
            UE_LOG(LogTemp,Display,TEXT("JC_JINGLAN_END frames=180"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_JINGLAN_VIEW frame=%d lessons=%d life=%d warning=%.4f lock=%d"),
            Frame,Intro.Lessons,Spirit.Life,Intro.Warning,Locked);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Retry%04d"),Frame),false,false);
        return;
    }
    if (Stage==481)
    {
        const int32 At=TestInput++;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (At==0) PC->SetControlRotation(FRotator(-10.,0.,0.));
        if (At==96)
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Sync();
            SetActorLocationAndRotation({0,0,100},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-9.,0.,0.));
        }
        if (At==184)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({1400,1130,345},{2950,1700,-213},59);
        }
        if (At==242)
        {
            ArtCamera({-2260,-2400,226},{-1950,-2955,21},64);
            Drain=0.f;
            Sync();
        }
        if (At>=300 && At<=405)
        {
            Drain=Court::Duration*float(At-300)/105.f;
            Sync();
            UE_LOG(LogTemp,Display,TEXT("JC_SHUIHEN_LEVEL tick=%d tide=%.3f bank=%.3f bridge=%.3f"),
                At-300,WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -9999.,
                BankFinish.IsValid() ? BankFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f,
                BridgeFinish.IsValid() ? BridgeFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f);
        }
        if (At==422) ArtCamera({2602,1496,48},{2965,1750,-79},58);
        if (At==480) ArtCamera({2590,1510,-331},{2960,1680,-518},56);
        if (At==88 || At==174 || At==232 || At==292 || At==315 || At==330 || At==352 ||
            At==414 || At==470 || At==528)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_SHUIHEN_VIEW frame=%d level=%.3f"),At,
                BankFinish.IsValid() ? BankFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f);
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Bank%d"),At),false,false);
        }
        if (At==538)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_SHUIHEN_END frames=10"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==448)
    {
        const int Frame=TestInput++,Shot=Frame/120,TickInShot=Frame%120;
        auto* PC=CastChecked<APlayerController>(Controller);
        const bool Fitted=JinCiGarden::Variant().Yurun;
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YURUN_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TickInShot)
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Shot==2 ? 0. : Court::Duration;
            Sync();
            SetActorLocationAndRotation(Shot ? FVector(-4200,0,505) : FVector(0,0,100),
                FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (Shot)
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (Shot==1) ArtCamera({617,-182,118},{1152,23,0},62);
            if (Shot==2) ArtCamera({-1213,-1220,260},{-1110,-268,-331},59);
        }
        const double T=FMath::Clamp(double(TickInShot-30)/89.,0.,1.);
        if (!Shot) PC->SetControlRotation(FRotator(-13-16*FMath::SmoothStep(0.,1.,T),0,0));
        if (Shot==2)
        {
            Drain=Court::Duration*T;
            Sync();
        }
        if (TickInShot<30) return;
        const int At=Shot*90+TickInShot-30;
        UE_LOG(LogTemp,Display,TEXT("JC_YURUN_VIEW frame=%d shot=%d tide=%.2f material=%.2f"),
            At,Shot,WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -9999.,
            BridgeFinish.IsValid() ? BridgeFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f);
        const FString Folder=FPaths::ProjectSavedDir()/(Fitted ? TEXT("Yurun/after") : TEXT("Yurun/before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Yurun_%04d.png"),At),false,false);
        return;
    }
    if (Stage==447)
    {
        const int Frame=TestInput++,Shot=Frame/120,TickInShot=Frame%120;
        auto* PC=CastChecked<APlayerController>(Controller);
        const bool Fitted=JinCiGarden::Variant().Zhijin;
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_ZHIJIN_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TickInShot)
        {
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration;
            Progress.HasWedge=Shot>0;
            Progress.PillarReady=Shot==2;
            Sync();
            SetActorLocationAndRotation(Shot==2 ? FVector(-870,0,100) : FVector(0,0,100),
                FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            if (Shot==2)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera({-582,-34,1450},{64,0,0},56);
            }
        }
        const double T=FMath::SmoothStep(0.,89.,double(TickInShot-30));
        if (!Shot) PC->SetControlRotation(FRotator(-9-20*T,0,0));
        if (Shot==1) PC->SetControlRotation(FRotator(-25,-90.+180.*T,0));
        if (TickInShot<30) return;
        const int At=Shot*90+TickInShot-30;
        UE_LOG(LogTemp,Display,TEXT("JC_ZHIJIN_VIEW frame=%d shot=%d mask=%d visible=%d yaw=%.2f"),
            At,Shot,int(Progress.HasWedge)+2*int(Progress.PillarReady),
            int(BridgeInlays.IsValid() && BridgeInlays->IsVisible()),PC->GetControlRotation().Yaw);
        const FString Folder=FPaths::ProjectSavedDir()/(Fitted ? TEXT("Zhijin/after") : TEXT("Zhijin/before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Zhijin_%04d.png"),At),false,false);
        return;
    }
    if (Stage==446)
    {
        const int Frame=TestInput++,Shot=Frame/120,TickInShot=Frame%120;
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_FENTING_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot)
        {
            const double T=FMath::SmoothStep(0.,89.,double(TickInShot-30));
            const FVector Eye=Shot==1 ? FVector(-3380,-1240-760*T,321) : FVector(2300+1330*T,3190,404);
            const FVector Aim=Shot==1 ? FVector(-3950-310*T,-1380-430*T,183) : FVector(2480+1380*T,4190,220);
            if (!TickInShot)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera(Eye,Aim,68);
            }
            else PC->GetViewTarget()->SetActorLocationAndRotation(Eye,(Aim-Eye).Rotation());
        }
        if (TickInShot<30) return;
        const int At=Shot*90+TickInShot-30;
        UE_LOG(LogTemp,Display,TEXT("JC_FENTING_VIEW frame=%d shot=%d view=%s"),At,Shot,
            *PC->GetViewTarget()->GetActorLocation().ToString());
        const FString Folder=FPaths::ProjectSavedDir()/(JinCiGarden::Variant().Fenting ? TEXT("Fenting/after") : TEXT("Fenting/before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Fenting_%04d.png"),At),false,false);
        return;
    }
    if (Stage==445)
    {
        const int Frame=TestInput++,Shot=Frame/120,TickInShot=Frame%120;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YINDENG_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TickInShot)
        {
            if (!Shot)
            {
                Progress.Phase=PondPhase::Exposed;
                Drain=Court::Duration;
                Sync();
                SetActorLocationAndRotation({0,-1620,-101},FRotator(0,-90,0),false,nullptr,ETeleportType::TeleportPhysics);
                PC->SetControlRotation(FRotator(-23,-90,0));
            }
            if (Shot==1)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                SetActorLocation({-4200,0,505},false,nullptr,ETeleportType::TeleportPhysics);
                for (TActorIterator<ACameraActor> It(GetWorld());It;++It)
                    if (It->GetActorLocation().Equals(FVector(-3650,-1120,2510),.1)) PC->SetViewTarget(*It);
            }
            if (Shot==2)
            {
                ArtCamera({143,-2090,-174},{-48,-2910,-512},67);
            }
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (TickInShot<30) return;
        const int At=Shot*90+TickInShot-30;
        const bool Fitted=JinCiGarden::Variant().Yindeng;
        UE_LOG(LogTemp,Display,TEXT("JC_YINDENG_VIEW frame=%d shot=%d open=%d depth=%d x=%.1f y=%.1f z=%.1f"),
               At,Shot,int(Routes(Progress).MainGate),Depth(),
               GetActorLocation().X,GetActorLocation().Y,GetActorLocation().Z);
        const FString Folder=FPaths::ProjectSavedDir()/(Fitted ? TEXT("Yindeng/after") : TEXT("Yindeng/before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Yindeng_%04d.png"),At),false,false);
        return;
    }
    if (Stage==444)
    {
        const int Frame=TestInput++,Shot=Frame/120,TickInShot=Frame%120;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_TAIJING_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TickInShot)
        {
            if (!Shot)
            {
                SetActorLocationAndRotation({-3280,-717,245},FRotator(0,-78,0),false,nullptr,ETeleportType::TeleportPhysics);
                PC->SetControlRotation(FRotator(-16,-78,0));
            }
            if (Shot==1)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                SetActorLocation({-4200,0,505},false,nullptr,ETeleportType::TeleportPhysics);
                ArtCamera({-3220,-1600,497},{-4060,-1540,174},68);
            }
            if (Shot==2)
            {
                ArtCamera({-3505,1091,243},{-3770,1250,185},43);
            }
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (TickInShot<30) return;
        const int At=Shot*90+TickInShot-30;
        const bool Fitted=JinCiGarden::Variant().Taijing;
        if (WindSigns.Num()!=2 || !WindSigns[0]->IsVisible() || WindSigns[1]->IsVisible())
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL wind eye visibility"));
        UE_LOG(LogTemp,Display,TEXT("JC_TAIJING_VIEW frame=%d shot=%d lift=%d up=%d x=%.1f y=%.1f z=%.1f"),
               At,Shot,int(Nearby()==Action::Lift),int(Nearby()==Action::Up),
               GetActorLocation().X,GetActorLocation().Y,GetActorLocation().Z);
        const FString Folder=FPaths::ProjectSavedDir()/(Fitted ? TEXT("Taijing/after") : TEXT("Taijing/before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Taijing_%04d.png"),At),false,false);
        return;
    }
    if (Stage==443)
    {
        const int Frame=TestInput++,Shot=Frame/120,TickInShot=Frame%120;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_FENGSUI_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TickInShot)
        {
            if (!Shot)
            {
                SetActorLocationAndRotation({-3280,-717,245},FRotator(0,-78,0),false,nullptr,ETeleportType::TeleportPhysics);
                PC->SetControlRotation(FRotator(-16,-78,0));
            }
            if (Shot==1)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                SetActorLocation({-4200,0,505},false,nullptr,ETeleportType::TeleportPhysics);
                ArtCamera({-2680,-552,431},{-3210,-910,304},63);
            }
            if (Shot==2)
            {
                Progress.Phase=PondPhase::Exposed;
                Drain=Court::Duration;
                Sync();
                SetActorLocation({0,1990,94},false,nullptr,ETeleportType::TeleportPhysics);
                ArtCamera({-439,1590,342},{0,2180,156},59);
            }
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (TickInShot<30) return;
        const int At=Shot*90+TickInShot-30;
        const bool Fitted=JinCiGarden::Variant().Fengsui;
        if ((Fitted && (WindSigns.Num()!=2 || !WindSigns[0]->IsVisible() || WindSigns[1]->IsVisible()!=(Shot==2))) ||
            (!Fitted && !WindSigns.IsEmpty()))
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL wind eye visibility"));
        UE_LOG(LogTemp,Display,TEXT("JC_FENGSUI_VIEW frame=%d shot=%d lift=%d up=%d x=%.1f y=%.1f z=%.1f"),
               At,Shot,int(Nearby()==Action::Lift),int(Nearby()==Action::Up),
               GetActorLocation().X,GetActorLocation().Y,GetActorLocation().Z);
        const FString Folder=FPaths::ProjectSavedDir()/(Fitted ? TEXT("Fengsui/after") : TEXT("Fengsui/before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Fengsui_%04d.png"),At),false,false);
        return;
    }
    if (Stage==442)
    {
        const int32 Frame=TestInput++;
        auto* PC=CastChecked<APlayerController>(Controller);
        const bool Enabled=JinCiGarden::Variant().Yuanjie;
        const FString Folder=FPaths::ProjectSavedDir()/(Enabled ? TEXT("Yuanjie/after") : TEXT("Yuanjie/before"));
        if (Frame>=336)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YUANJIE_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        // Original player view, approach the west bank, then leave the east.
        int32 At=Frame-30;
        if (Frame>=60)
        {
            const bool East=Frame>=198;
            const int32 Tick=Frame-(East ? 198 : 60);
            const double T=FMath::SmoothStep(0.,119.,double(Tick-18));
            const FVector Target(East ? 3090 : -3070,0,100);
            const FVector Begin=East ? FVector(2660,375,452) : FVector(-1250,-653,835);
            const FVector End=East ? FVector(1210,618,761) : FVector(-2600,-307,418);
            const FVector Location=FMath::Lerp(Begin,End,T);
            if (!Tick)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera(Location,Target,72);
            }
            else CastChecked<ACameraActor>(PC->GetViewTarget())->SetActorLocationAndRotation(Location,(Target-Location).Rotation());
            if (Tick<18) return;
            At=(East ? 150 : 30)+Tick-18;
        }
        if (At<0) return;
        const bool Distant=Enabled && PondRange.StairsFar;
        if (!StairFinish || StairWater.Num()!=2 || FarStairs.Num()!=(Enabled ? 2 : 0))
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing stair water"));
        for (auto& RefStep:StairWater)
            if (!RefStep.IsValid() || RefStep->IsVisible()==Distant || RefStep->GetMaterial(0)!=StairFinish.Get())
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL close stair material"));
        for (auto& RefStep:FarStairs)
            if (!RefStep.IsValid() || RefStep->IsVisible()!=(Distant || PondRange.RestoringSteps) || RefStep->GetMaterial(0)!=DistantSteps.Get() ||
                RefStep->GetCollisionEnabled()!=ECollisionEnabled::NoCollision || RefStep->CastShadow)
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL distant stair material"));
        UE_LOG(LogTemp,Display,TEXT("JC_YUANJIE_VIEW frame=%d far=%d"),At,int(Distant));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Yuanjie_%04d.png"),At),false,false);
        return;
    }
    if (Stage>=439 && Stage<=441)
    {
        const bool Stairs=Stage!=439;
        const bool Huitan=Stage==441;
        // Replay a real approach, fall and rescue. Then place the capsule on
        // the submerged deck and run the normal drain through its feet.
        const int Frame=TestInput++;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Frame==0)
        {
            SetActorLocationAndRotation({-3440,0,245},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-24,0,0));
        }
        if (Frame>=30 && Frame<83) AddMovementInput(FVector::ForwardVector);
        if (Frame==63)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            if (Stairs) ArtCamera({-2600,-307,418},{-3070,0,100},64);
            else ArtCamera({-2590,-556,485},{-2730,0,128},61);
        }
        if (Frame==147) PC->SetViewTarget(this);
        if (Frame==164)
        {
            if (GetActorLocation().X>-4000 || Wet>0)
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing deep water recovery"));
            Progress.Phase=PondPhase::Draining;
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocation({-2480,0,93},false,nullptr,ETeleportType::TeleportPhysics);
            if (Stairs) ArtCamera({2660,375,452},{3090,0,83},64);
            else ArtCamera({-1800,-770,634},{-2400,0,0},65);
        }
        if (Frame<12) return;
        if (Frame>=282)
        {
            if (Progress.Phase!=PondPhase::Exposed || Wet>0 || WaterContact.Active() || GetActorLocation().X<-4000)
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL dry bridge state"));
            UE_LOG(LogTemp,Display,TEXT("JC_TABO_END frames=270 active=%d"),int(MovingPool!=nullptr));
            FPlatformMisc::RequestExit(false);
            return;
        }
        for (const auto& RefStep:StairWater)
        {
            auto* Sheet=RefStep.Get();
            if (!Sheet || !PoolSurface.IsValid() ||
                (StairFinish ? Sheet->GetMaterial(0)!=StairFinish.Get() : Sheet->GetMaterial(0)!=PoolSurface->GetMaterial(0)) ||
                !FMath::IsNearlyEqual(Sheet->GetComponentLocation().Z,PoolSurface->GetComponentLocation().Z+12.,.01) ||
                bool(Sheet->bHiddenInGame)!=(Sheet->GetComponentLocation().Z<=0.))
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL stair water alignment"));
        }
        const TCHAR* Output=Huitan ? (JinCiGarden::Variant().Huitan ? TEXT("Huitan/after") : TEXT("Huitan/before")) :
            Stairs ? (JinCiGarden::Variant().Qianjie ? TEXT("Qianjie/after") : TEXT("Qianjie/before")) :
            JinCiGarden::Variant().Jinjie ? TEXT("Tabo/after") :
            JinCiGarden::Variant().Tabo ? TEXT("Tabo/pond") : TEXT("Tabo/before");
        const FString Folder=FPaths::ProjectSavedDir()/Output;
        UE_LOG(LogTemp,Display,TEXT("JC_TABO_VIEW frame=%d x=%.2f z=%.2f warning=%d wet=%.3f drain=%.3f"),
            Frame-12,GetActorLocation().X,GetActorLocation().Z,int(WaterContact.Warning),Wet,Drain);
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("%s_%04d.png"),Huitan ? TEXT("Huitan") : Stairs ? TEXT("Qianjie") : TEXT("Tabo"),Frame-12),false,false);
        return;
    }
    if (Stage==479)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int32 Frame=TestInput++-90;
        if (Frame==-90)
        {
            ReturnToStart(true);
            OpenApproach(false);
            SetActorLocationAndRotation({-16100,4900,3695},FRotator(0,78,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(-9,78,0));
        }
        if (Frame<0) return;
        const int32 Shot=Frame/122,Step=Frame%122;
        const bool Finish=FParse::Param(FCommandLine::Get(),TEXT("JinCiTongqinStudy"));
        const auto& Edition=JinCiGarden::Variant();
        const bool New=Finish ? Edition.Tongqin : Edition.Tingwa;
        const TCHAR* Series=Finish ? TEXT("Tongqin") : TEXT("Tingwa");
        if (!WalkIn || WalkIn->HasListeningTiles()!=Edition.Tingwa)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL listening tile setup"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const FString Folder=FPaths::ProjectSavedDir()/Series/(New ? TEXT("after") : TEXT("before"));
        if (Shot==4 && Step>32)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_TINGWA_END frames=360 control=1"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Shot==1 || Shot==2)
        {
            auto Key=[PC](FKey Code,bool Down)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Code,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            if (Step==0)
            {
                GetCharacterMovement()->StopMovementImmediately();
                SetActorLocationAndRotation({-16480,5869,3694},FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
                PC->SetControlRotation(FRotator(-19,0,0));
                if (Shot==2) Key(EKeys::LeftControl,true);
            }
            if (Step==36) Key(EKeys::W,true);
            if (Step==(Shot==1 ? 74 : 117)) Key(EKeys::W,false);
            Controls(*PC,Dt);
            if (Step==121)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_TINGWA_WALK shot=%d quiet=%d x=%.1f y=%.1f"),
                    Shot,int(Quiet),GetActorLocation().X,GetActorLocation().Y);
                if (Shot==2) Key(EKeys::LeftControl,false);
            }
        }
        if (!Step && Shot==3)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
            ArtCamera({-16308,5600,3784},{-16100,5900,3604},58);
        }
        if (!Step && Shot==4) ArtCamera({-16146,5690,3673},{-16100,5810,3603},48);
        if (Step<32) return;
        if (Step==32)
            UE_LOG(LogTemp,Display,TEXT("JC_TINGWA_VIEW shot=%d eye=%s"),Shot,*PC->PlayerCameraManager->GetCameraLocation().ToString());
        const FString File=Shot==4 ? FString(TEXT("North.png")) : FString::Printf(TEXT("%s_%04d.png"),Series,Shot*90+Step-32);
        FScreenshotRequest::RequestScreenshot(Folder/File,false,false);
        return;
    }
    if ((Stage>=475 && Stage<=478) || Stage==480)
    {
        const bool GinkgoStudy=Stage==480;
        const bool StairStudy=GinkgoStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiJiebaiStudy"));
        const bool TrimStudy=GinkgoStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiJianyeStudy"));
        const bool LayerStudy=GinkgoStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiXingmuStudy"));
        const bool PadStudy=GinkgoStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiLianmaiStudy"));
        const bool FootStudy=GinkgoStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiPujiStudy"));
        const bool BankStudy=FootStudy || PadStudy || (GinkgoStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiAnpuStudy")));
        const bool ReflectionStudy=GinkgoStudy && !BankStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiXingyingStudy"));
        auto* PC=CastChecked<APlayerController>(Controller);
        const int32 Frame=TestInput++-90;
        if (Frame==-90)
        {
            ReturnToStart(true);
            OpenApproach(false);
            const FVector Spawn=StairStudy ? FVector(-16100,4900,3695) : BankStudy ? FVector(-14240,5100,3695) : GinkgoStudy ? FVector(-15812,5320,3695) : FVector(-16100,-4900,3695);
            const double Heading=StairStudy ? 47. : BankStudy ? -39. : GinkgoStudy ? -35. : -46.;
            SetActorLocationAndRotation(Spawn,FRotator(0,Heading,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetViewTarget(this);
            PC->SetControlRotation(FRotator(StairStudy ? -9. : BankStudy ? -13. : GinkgoStudy ? 4. : -10.,Heading,0));
            if (ReflectionStudy)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                SetActorHiddenInGame(true);
                ArtCamera({-11150,4130,3733},{-15058,4740,3560},54);
            }
        }
        if (Frame<0) return;
        if (!WalkIn || !WalkIn->HasMeasures())
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL south gauges unavailable"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const int32 Shot=Frame/122,Step=Frame%122;
        const bool PadMotion=Stage==475 && FParse::Param(FCommandLine::Get(),TEXT("JinCiLianyaoStudy"));
        const bool SouthPadsStudy=PadMotion || (Stage==475 && FParse::Param(FCommandLine::Get(),TEXT("JinCiLianpanStudy")));
        const bool SouthOptics=Stage==475 && FParse::Param(FCommandLine::Get(),TEXT("JinCiPuqingStudy"));
        const bool MirrorReeds=SouthOptics || (Stage==475 && FParse::Param(FCommandLine::Get(),TEXT("JinCiPujingStudy")));
        const bool ReedStudy=Stage==475 && FParse::Param(FCommandLine::Get(),TEXT("JinCiPuwenStudy"));
        const bool LilyStudy=Stage==475 && FParse::Param(FCommandLine::Get(),TEXT("JinCiLianxiStudy"));
        const bool TimberStudy=Stage==476;
        const bool PineStudy=Stage==477;
        const bool BarkStudy=PineStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiBaimaiStudy"));
        const bool TipStudy=PineStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiBaiyuStudy"));
        const bool BedStudy=Stage==478;
        const TCHAR* Series=StairStudy ? TEXT("Jiebai") : FootStudy ? TEXT("Puji") : PadStudy ? TEXT("Lianmai") : TrimStudy ? TEXT("Jianye") : LayerStudy ? TEXT("Xingmu") : BankStudy ? TEXT("Anpu") : ReflectionStudy ? TEXT("Xingying") : GinkgoStudy ? TEXT("Xingshao") : BedStudy ? TEXT("Rongtai") : BarkStudy ? TEXT("Baimai") : TipStudy ? TEXT("Baiyu") : PineStudy ? TEXT("Baishao") :
            TimberStudy ? TEXT("Chengyan") : PadMotion ? TEXT("Lianyao") : SouthPadsStudy ? TEXT("Lianpan") : SouthOptics ? TEXT("Puqing") : MirrorReeds ? TEXT("Pujing") : ReedStudy ? TEXT("Puwen") : LilyStudy ? TEXT("Lianxi") : TEXT("Quanyi");
        const FString Tag=FString(Series).ToUpper();
        const auto& Edition=JinCiGarden::Variant();
        const bool New=StairStudy ? Edition.Jiebai : FootStudy ? Edition.Puji : PadStudy ? Edition.Lianmai : TrimStudy ? Edition.Jianye : LayerStudy ? Edition.Xingmu : BankStudy ? Edition.Anpu : ReflectionStudy ? Edition.Xingying : GinkgoStudy ? Edition.Xingshao : BedStudy ? Edition.Rongtai : BarkStudy ? Edition.Baimai : TipStudy ? Edition.Baiyu : PineStudy ? Edition.Baishao :
            TimberStudy ? Edition.Chengyan : PadMotion ? Edition.Lianyao : SouthPadsStudy ? Edition.Lianpan : SouthOptics ? Edition.Puqing : MirrorReeds ? Edition.Pujing : ReedStudy ? Edition.Puwen : LilyStudy ? Edition.Lianxi : Edition.Quanyi;
        const auto Folder=FPaths::ProjectSavedDir()/Series/(New ? TEXT("after") : TEXT("before"));
        if (Shot==4 && Step>32)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_END frames=360 control=1"),*Tag);
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Step==0 && Shot>0)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
            if (StairStudy)
            {
                if (Shot==1) ArtCamera({-16210,5490,3790},{-15035,6760,4130},60);
                if (Shot==3) ArtCamera({-15210,6170,3734},{-15110,6660,4020},62);
                if (Shot==4) ArtCamera({-15800,-5310,3790},{-15058,-4740,3840},60);
            }
            else if (BankStudy)
            {
                if (Shot==1) ArtCamera({-13692,4540,3660},{-13855,4697,3623},57);
                if (Shot==3) ArtCamera({-11150,4130,3733},{-15058,4740,3560},54);
                if (Shot==4) ArtCamera({-14210,-4130,3725},{-9945,-4650,3560},52);
            }
            else if (ReflectionStudy)
            {
                if (Shot==1) ArtCamera({-12390,4290,3777},{-15058,4740,3150},47);
                if (Shot==3) ArtCamera({-12900,3840,3750},{-15058,4740,3140},37);
                if (Shot==4) ArtCamera({-14210,-4130,3725},{-9945,-4650,3560},52);
            }
            else if (GinkgoStudy)
            {
                if (Shot==1) ArtCamera({-15759,5510,3841},{-15058,4740,4047},60);
                if (Shot==3) ArtCamera({-13550,3860,3780},{-15058,4740,3960},54);
                if (Shot==4) ArtCamera({-15800,-5310,3790},{-15058,-4740,3840},60);
            }
            else if (SouthPadsStudy)
            {
                if (Shot==1) ArtCamera({-14567,-6528,3750},{-14567,-6280,3604},49);
                if (Shot==3) ArtCamera({-11194,-6472,3814},{-11194,-6368,3604},49);
            }
            else if (MirrorReeds)
            {
                if (Shot==1) ArtCamera({-14634,-6550,3680},{-14634,-6110,3604},65);
                if (Shot==3) ArtCamera({-11494,-6350,3722},{-11494,-6110,3590},57);
            }
            else if (PineStudy || BedStudy)
            {
                if (Shot==1) ArtCamera({-15800,-5310,3790},{-15058,-4740,3840},60);
                if (Shot==3 && BedStudy) ArtCamera({-14976,-4962,3644},{-15010,-4856,3617},61);
                if (Shot==3 && PineStudy) ArtCamera({-14820,-5165,3730},{-15058,-4740,3860},60);
            }
            else
            {
                if (Shot==1) ArtCamera({-15420,-5870,3802},{-12500,-7300,3660},68);
                if (Shot==2 && !TimberStudy) ArtCamera({-13230,-6800,3720},{-12200,-7000,3440},53);
                if (Shot==3 && TimberStudy) ArtCamera({-17000,-8850,4020},{-15100,-8860,4690},70);
                if (Shot==3 && !TimberStudy) ArtCamera({-12472,-6210,3733},{-12291,-6100,3604},57);
            }
            if (Shot==4 && !GinkgoStudy) ArtCamera({-14380,3980,3770},{-12300,4120,3550},59);
        }
        if (SouthPadsStudy && Shot==2)
        {
            const double T=FMath::SmoothStep(0.,89.,double(Step-32));
            const FVector Eye(-12408.+210.*T,-6434.,3658.), Aim(-12303.,-6280.,3604.);
            if (!Step) ArtCamera(Eye,Aim,53);
            CastChecked<ACameraActor>(PC->GetViewTarget())->SetActorLocationAndRotation(Eye,(Aim-Eye).Rotation());
        }
        if (MirrorReeds && Shot==2)
        {
            const double T=FMath::SmoothStep(0.,89.,double(Step-32));
            const FVector Eye(-12536.+600.*T,-6350.,3658.), Aim(-12236.,-6110.,3596.);
            if (!Step) ArtCamera(Eye,Aim,55);
            CastChecked<ACameraActor>(PC->GetViewTarget())->SetActorLocationAndRotation(Eye,(Aim-Eye).Rotation());
        }
        if ((TimberStudy || PineStudy || BedStudy || GinkgoStudy) && Shot==2)
        {
            const double T=FMath::SmoothStep(0.,89.,double(Step-32));
            const FVector Eye=StairStudy ? FVector(-15760.+920.*T,5960.,3788.) : PadStudy ? FVector(-13080.+144.*T,3420.,3676.) :
                BankStudy ? FVector(-13326.+516.*T,3466.,3690.) :
                ReflectionStudy ? FVector(-12010.,3850.+435.*T,3768.) :
                GinkgoStudy ? FVector(-15404.-80.*T,5067.-231.*T,3950.) :
                BedStudy ? FVector(-15303,-4910.+310.*T,3662.) :
                PineStudy ? FVector(-15435,-5020.+450.*T,3847.) : FVector(-14400.+1020.*T,-8050.,4115.);
            const FVector Aim=StairStudy ? FVector(-15150,6720,4050)-Eye : PadStudy ? FVector(-13008,3327,3604)-Eye :
                BankStudy ? FVector(-13064,3240,3622)-Eye :
                ReflectionStudy ? FVector(-15058,4740,3170)-Eye :
                GinkgoStudy ? FVector(-15156,4715,4125)-Eye :
                BedStudy ? FVector(-15058,-4740,3624)-Eye :
                PineStudy ? FVector(-15058,-4740,3860)-Eye : FVector(50.,-650.,98.);
            if (!Step) ArtCamera(Eye,Eye+Aim,55);
            CastChecked<ACameraActor>(PC->GetViewTarget())->SetActorLocationAndRotation(Eye,Aim.Rotation());
        }
        if (Step<32) return;
        const int32 At=Shot*90+Step-32;
        if (Step==32)
            UE_LOG(LogTemp,Display,TEXT("JC_%s_VIEW shot=%d eye=%s gauges=%d"),*Tag,Shot,
                *PC->PlayerCameraManager->GetCameraLocation().ToString(),int(WalkIn->HasMeasures()));
        const FString File=Shot==4 ? FString(GinkgoStudy ? TEXT("South.png") : TEXT("North.png")) :
            FString::Printf(TEXT("%s_%04d.png"),Series,At);
        FScreenshotRequest::RequestScreenshot(Folder/File,false,false);
        return;
    }
    if (Stage==474)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int32 Frame=TestInput++-90;
        if (Frame<0)
        {
            PC->SetControlRotation(FRotator(-10.,0.,0.));
            return;
        }
        const int32 Shot=Frame/122,Step=Frame%122;
        const bool Slopes=FParse::Param(FCommandLine::Get(),TEXT("JinCiCengluStudy"));
        const TCHAR* Series=Slopes ? TEXT("Cenglu") : TEXT("Qingdai");
        const bool New=Slopes ? JinCiGarden::Variant().Cenglu : JinCiGarden::Variant().Qingdai;
        const FString Folder=FPaths::ProjectSavedDir()/Series/(New ? TEXT("after") : TEXT("before"));
        if (Shot>=3)
        {
            // Continue directly from the prompt, including the input
            // pipeline and physics. Do not re-position the pawn on the roof.
            if (Step<90)
            {
                if (PC->WasInputKeyJustPressed(EKeys::E)) Controls(*PC,Dt);
                if (Step==0) PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Pressed,1.f));
                if (Step==1) PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Released,0.f));
                UE_LOG(LogTemp,Display,TEXT("JC_QINGDAI_FLIGHT frame=%d key=%d gust=%d ground=%d pos=%s"),
                       Step,int(PC->WasInputKeyJustPressed(EKeys::E)),int(InGust),
                       int(GetCharacterMovement()->IsMovingOnGround()),*GetActorLocation().ToString());
                FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("%s_%04d.png"),Series,270+Step),false,false);
                return;
            }
            if (InGust || !GetCharacterMovement()->IsMovingOnGround() || GetActorLocation().Z<940.)
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL keyboard flight did not land"));
            UE_LOG(LogTemp,Display,TEXT("JC_QINGDAI_END frames=360"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Shot==1)
        {
            const double T=FMath::SmoothStep(0.,89.,double(Step-32));
            const FVector Eye=Slopes ? FVector(-3450.-1050.*T,-2760.,1930.+310.*T) : FVector(-4230,-245.-115.*T,716.-30.*T);
            const FVector Target=Slopes ? FVector(-14100,-16100,2100) : FVector(-3950,-395,656);
            if (!Step)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera(Eye,Target,58);
            }
            CastChecked<ACameraActor>(PC->GetViewTarget())->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
        }
        if (Shot==2 && !Step)
        {
            PC->SetViewTarget(this);
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=true;
            SetActorLocationAndRotation({-3280,-717,245},FRotator(0,-78,0),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-16,-78,0));
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (Step<32) return;
        const int32 At=90*Shot+Step-32;
        const FVector Eye=Shot==1 ? PC->GetViewTarget()->GetActorLocation() : PC->PlayerCameraManager->GetCameraLocation();
        const bool Guide=SilkGuide.IsValid() && SilkGuide->IsVisible();
        const bool Lift=Nearby()==Action::Lift;
        if (JinCiGarden::Variant().Qingdai!=Guide || Lift!=(Shot==2) || WindSigns.Num()!=2 || !WindSigns[0]->IsVisible() || WindSigns[1]->IsVisible())
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL entrance guidance or lift"));
        UE_LOG(LogTemp,Display,TEXT("JC_QINGDAI_VIEW frame=%d shot=%d eye=%s visible=%d lift=%d hint=%s"),
            At,Shot,*Eye.ToString(),int(Guide),int(Lift),*Objective());
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("%s_%04d.png"),Series,At),false,false);
        return;
    }
    if (Stage==471)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int32 Frame=TestInput++-90;
        if (Frame<0)
        {
            PC->SetControlRotation(FRotator(-10.,0.,0.));
            return;
        }
        const bool Probe=FParse::Param(FCommandLine::Get(),TEXT("JinCiMistProbe"));
        const int32 Count=Probe ? 16 : 90;
        const int32 Shot=Frame/(Count+32),Step=Frame%(Count+32);
        if (Shot>=(Probe ? 4 : 3))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QINGWU_END frames=%d"),Probe ? 64 : 270);
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Probe)
        {
            // One diagnostic game process. Record the unchanged camera,
            // then isolate fog, shadows and their combined effect.
            if (!Step && Shot==1) PC->ConsoleCommand(TEXT("r.Fog 0"),true);
            if (!Step && Shot==2) PC->ConsoleCommand(TEXT("r.ShadowQuality 0"),true);
            if (!Step && Shot==3) PC->ConsoleCommand(TEXT("r.Fog 1"),true);
        }
        else if (Shot)
        {
            const double T=FMath::Clamp(double(Step-32)/89.,0.,1.);
            const FVector Eye=Shot==1 ? FMath::Lerp(FVector(-3710,0,625),FVector(-2540,0,545),T) : FVector(-3410,-475,770);
            const FVector Target=Shot==1 ? FVector(2500,0,235) : FVector(1120,840,26);
            if (!Step)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                SetActorHiddenInGame(true);
                ArtCamera(Eye,Target,Shot==1 ? 79 : 70);
            }
            if (Shot==1)
                CastChecked<ACameraActor>(PC->GetViewTarget())->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
            else
            {
                Progress.Phase=PondPhase::Exposed;
                Drain=Court::Duration*T;
                Sync();
            }
        }
        if (Step<32) return;
        const int32 At=Shot*Count+Step-32;
        const auto* View=!Probe && Shot ? CastChecked<ACameraActor>(PC->GetViewTarget()) : nullptr;
        const FVector Eye=View ? View->GetActorLocation() : PC->PlayerCameraManager->GetCameraLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_QINGWU_VIEW frame=%d shot=%d eye=%s tide=%.2f wet=%.2f surface=%s"),At,Shot,
            *Eye.ToString(),WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -9999.,
            BankFinish.IsValid() ? BankFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f,
            PoolSurface.IsValid() ? *GetNameSafe(PoolSurface->GetMaterial(0)) : TEXT("Missing"));
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiYingboStudy")))
        {
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Pond%04d"),At),false,false);
            return;
        }
        const FString Folder=FPaths::ProjectSavedDir()/TEXT("Qingwu")/
            (Probe ? TEXT("probe") : JinCiGarden::Variant().Qingwu ? TEXT("after") : TEXT("before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Qingwu_%04d.png"),At),false,false);
        return;
    }
    if (Stage>=468 && Stage<=470)
    {
        auto* PC=CastChecked<APlayerController>(Controller);
        const int32 Frame=TestInput++-90;
        if (Frame<0)
        {
            PC->SetControlRotation(FRotator(-10.,0.,0.));
            return;
        }
        const int32 Shot=Frame/122,Step=Frame%122;
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XILAN_END frames=270"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const double T=FMath::Clamp(double(Step-32)/89.,0.,1.);
        if (!Shot) PC->SetControlRotation(FRotator(-10.,-39.*FMath::SmoothStep(0.,1.,T),0.));
        if (Shot==1 && !Step)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
            if (Stage==470) ArtCamera({-1280,-1080,805},{-2046,-2950,171},65);
            else ArtCamera({-2370,-2625,213.5},{-2046,-2950,171},56);
        }
        if (Stage==470 && Shot==1)
        {
            const FVector Eye=FMath::Lerp(FVector(-1280,-1080,805),FVector(-2370,-2625,213.5),T);
            CastChecked<ACameraActor>(PC->GetViewTarget())->SetActorLocationAndRotation(Eye,(FVector(-2046,-2950,171)-Eye).Rotation());
        }
        if (Shot==2)
        {
            if (!Step)
            {
                if (Stage==470) ArtCamera({-1280,-1080,805},{-2080,-2900,20},65);
                else ArtCamera({-2210,-2450,380},{-2080,-2900,20},63);
            }
            Progress.Phase=PondPhase::Exposed;
            Drain=Court::Duration*T;
            Sync();
        }
        if (Step<32) return;
        const int32 At=90*Shot+Step-32;
        const auto* View=Shot ? CastChecked<ACameraActor>(PC->GetViewTarget()) : nullptr;
        const FVector Eye=View ? View->GetActorLocation() : GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_XILAN_VIEW frame=%d pos=%s yaw=%.3f tide=%.2f wet=%.2f surface=%s"),
            At,*Eye.ToString(),PC->GetControlRotation().Yaw,
            WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -9999.,
            BankFinish.IsValid() ? BankFinish->K2_GetScalarParameterValue(TEXT("Waterline")) : -9999.f,
            PoolSurface.IsValid() ? *GetNameSafe(PoolSurface->GetMaterial(0)) : TEXT("Missing"));
        if (Stage==470)
        {
            RefreshPond(true);
            UE_LOG(LogTemp,Display,TEXT("JC_CREST_VIEW frame=%d high=%d full=%d near=%d"),At,
                int(HighBank.IsValid() && HighBank->IsVisible()),int(FarBank->IsVisible()),int(NearBanks[0]->IsVisible()));
        }
        const TCHAR* Series=Stage==470 ? TEXT("Wangchi") : Stage==469 ? TEXT("Chuiman") : TEXT("Xilan");
        const bool Current=Stage==470 ? JinCiGarden::Variant().Wangchi : Stage==469 ? JinCiGarden::Variant().Chuiman : JinCiGarden::Variant().Xilan;
        const FString Folder=FPaths::ProjectSavedDir()/Series/(Current ? TEXT("after") : TEXT("before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("%s_%04d.png"),Series,At),false,false);
        return;
    }
    if ((Stage>=462 && Stage<=467) || Stage==472 || Stage==473)
    {
        const bool RangeStudy=Stage==473;
        const bool East=Stage==472 || RangeStudy;
        // Entrance, close detail, then follow the gallery or the hall eaves.
        // Allow the first courtyard exposure and reflection history to settle
        // after loading the western beds. Keep the other studies frame-exact.
        const int32 Frame=TestInput++-(Stage>=464 ? 90 : 0);
        if (Frame<0)
        {
            CastChecked<APlayerController>(Controller)->SetControlRotation(FRotator(-10.,0.,0.));
            return;
        }
        const int32 Shot=Frame/122,Step=Frame%122;
        if (Shot>=3)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XIBAI_END frames=270 shadows=%d"),GroveShadows.Num());
            FPlatformMisc::RequestExit(false);
            return;
        }
        auto* PC=CastChecked<APlayerController>(Controller);
        const double T=FMath::SmoothStep(0.,89.,double(Step-32));
        if (!Shot) PC->SetControlRotation(FRotator(-10.,East ? 0. : -39.*T,0.));
        if (Shot==1 && !Step)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
            if (East) ArtCamera({5550,-3550,2200},{7150,-3550,2952},68);
            else if (Stage==467) ArtCamera({-5350,-3400,964},{-7090,-3550,1360},65);
            else if (Stage>=465) ArtCamera({-4090,-4300,246},{-4340,-4515,238},41);
            else if (Stage!=464) ArtCamera({-3840,-1780,868},{-4140,-2402,1080},48);
        }
        if (Shot==1 && Stage==464)
        {
            const FVector Target(-4358,-4435,177),Eye(-3980.-180.*T,-4210.+180.*T,267);
            if (!Step) ArtCamera(Eye,Target,52);
            auto* Cam=CastChecked<ACameraActor>(PC->GetViewTarget());
            Cam->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
        }
        if (Shot==2)
        {
            const FVector Target=RangeStudy ? FVector(4500,0,1060) : East ? FVector(4700,980,1980) : FVector(-4650,-3440,534);
            const FVector Eye=RangeStudy ? FVector(-2400.+1730.*T,80,620) : East ? FVector(1500,2570.-1230.*T,1610) : FVector(-2530.-530.*T,-3190,359);
            if (!Step) ArtCamera(Eye,Target,71);
            auto* Cam=CastChecked<ACameraActor>(PC->GetViewTarget());
            Cam->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
        }
        if (Step<32) return;
        const int32 At=90*Shot+Step-32;
        const auto* Camera=Shot ? CastChecked<ACameraActor>(PC->GetViewTarget()) : nullptr;
        const FVector Eye=Camera ? Camera->GetActorLocation() : (East ? PC->PlayerCameraManager->GetCameraLocation() : GetActorLocation());
        UE_LOG(LogTemp,Display,TEXT("JC_XIBAI_VIEW frame=%d pos=%s yaw=%.3f"),At,*Eye.ToString(),PC->GetControlRotation().Yaw);
        if (RangeStudy)
        {
            int32 Drawn=0;
            for (const auto& Leaf:EastLow) Drawn+=Leaf->IsVisible();
            UE_LOG(LogTemp,Display,TEXT("JC_YINLIN_VIEW frame=%d count=%d shown=%d"),At,EastLow.Num(),Drawn);
        }
        const TCHAR* Series=RangeStudy ? TEXT("Yinlin") : East ? TEXT("Dongbai") : Stage==467 ? TEXT("Yunbai") :
                            Stage==466 ? TEXT("Zhiya") : Stage==465 ? TEXT("Xiye") : Stage==464 ? TEXT("Genpan") :
                            Stage==463 ? TEXT("Cezhi") : TEXT("Xibai");
        const bool New=RangeStudy ? JinCiGarden::Variant().Yinlin : East ? JinCiGarden::Variant().Dongbai : Stage==467 ? JinCiGarden::Variant().Yunbai :
                       Stage==466 ? JinCiGarden::Variant().Zhiya :
                       Stage==465 ? JinCiGarden::Variant().Xiye : Stage==464 ? JinCiGarden::Variant().Genpan :
                       Stage==463 ? JinCiGarden::Variant().Cezhi : JinCiGarden::Variant().Xibai;
        const FString Folder=FPaths::ProjectSavedDir()/Series/(New ? TEXT("after") : TEXT("before"));
        FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("%s_%04d.png"),Series,At),false,false);
        return;
    }
    if (Stage==437 || Stage==438)
    {
        struct FView { const TCHAR* Name; FVector Eye,Target; float Fov; };
        static const FView Views[]={
            {TEXT("Ridge"),{-5690,-2620,1760},{-4720,0,1120},71},
            {TEXT("Water"),{-2280,-1120,443},{3440,0,666},72},
            {TEXT("Hall"),{1560,-1840,614},{3900,0,1110},71},
            {TEXT("Tiles"),{1690,3390,2480},{4400,0,1650},57},
            {TEXT("North"),{-1658,1305,1247},{300,3500,1450},73},
            {TEXT("South"),{-1435,-1660,634},{300,-3500,1190},66},
            {TEXT("Walk"),{-2530,-3190,359},{-4650,-3440,534},71},
            {TEXT("Fork"),{-3840,-1780,868},{-4140,-2402,1080},48},
            {TEXT("Needles"),{3175,2440,1608},{3660,2100,1700},44},
            {TEXT("Fan"),{-4270,1360,1175},{-4090,2190,1400},51},
            {TEXT("Top"),{2250,-1580,1860},{3870,-2530,1770},66},
            {TEXT("Floor"),{2960,-3100,536},{4660,-3130,126},69},
            {TEXT("Gate"),{-2830,514,334},{-4870,2000,1451},64},
            {TEXT("West"),{2990,3960,369},{4850,2210,799},68}
        };
        constexpr int32 Cuts[]={8,3,6};
        const bool Film=Stage==438;
        const int32 Frame=TestInput++;
        const FString Folder=FPaths::ProjectSavedDir()/(Film ? TEXT("Baixi/reel") :
            (JinCiGarden::Variant().Baixi ? TEXT("Baixi/after") : TEXT("Baixi/before")));
        if (!Film && Frame==40) FScreenshotRequest::RequestScreenshot(Folder/TEXT("Play.png"),false,false);
        if (Frame<48) return;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Frame==48)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
        }
        const int32 Step=Film ? 122 : 40;
        const int32 Index=(Frame-48)/Step, Offset=(Frame-48)%Step;
        if (Index>=int32(Film ? UE_ARRAY_COUNT(Cuts) : UE_ARRAY_COUNT(Views)))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_BAIXI_PROOF frames=%d casters=%d"),Film ? 270 : Index+1,GroveShadows.Num());
            FPlatformMisc::RequestExit(false);
            return;
        }
        const auto& V=Views[Film ? Cuts[Index] : Index];
        if (!Offset) ArtCamera(V.Eye,V.Target,V.Fov);
        if (!Film && Offset==38) FScreenshotRequest::RequestScreenshot(Folder/(FString(V.Name)+TEXT(".png")),false,false);
        if (Film && Offset>=32)
        {
            const int32 At=Offset-32;
            if (Index)
            {
                auto* Cam=CastChecked<ACameraActor>(PC->GetViewTarget());
                const double T=FMath::SmoothStep(0.,89.,double(At));
                const FVector Eye=V.Eye+(Index==1 ? FVector(385,75,-132) : FVector(-530,0,0))*T;
                Cam->SetActorLocationAndRotation(Eye,(V.Target-Eye).Rotation());
            }
            FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Baixi_%04d.png"),90*Index+At),false,false);
        }
        return;
    }
    if (Stage==436)
    {
        struct FView { const TCHAR* Name; FVector Eye,Target; float Fov; };
        static const FView Views[]={
            {TEXT("Entry"),{-3400,-1250,521},{-4630,0,850},73},
            {TEXT("Threshold"),{-3650,953,706},{-4270,-330,509},63},
            {TEXT("Ridge"),{-5690,-2620,1760},{-4720,0,1120},71},
            {TEXT("Water"),{-2280,-1120,443},{3440,0,666},72},
            {TEXT("Hall"),{1560,-1840,614},{3900,0,1110},71},
            {TEXT("Carving"),{2540,-476,341},{3168,-266,490},69},
            {TEXT("Skirt"),{2780,1670,650},{3510,-60,1040},69},
            {TEXT("Tiles"),{1690,3390,2480},{4400,0,1650},57},
            {TEXT("North"),{-1658,1305,1247},{300,3500,1450},73},
            {TEXT("NorthFoot"),{1090,2790,346},{250,3710,192},77},
            {TEXT("South"),{-1435,-1660,634},{300,-3500,1190},66},
            {TEXT("SouthFoot"),{-955,-2795,530},{300,-3600,179},64},
            {TEXT("Back"),{2220,730,1330},{-4580,0,670},68}
        };
        const int32 Frame=TestInput++;
        const FString Folder=FPaths::ProjectSavedDir()/(JinCiGarden::Variant().Xianjing ?
            TEXT("Xianjing/after") : TEXT("Xianjing/before"));
        if (Frame==40) FScreenshotRequest::RequestScreenshot(Folder/TEXT("Play.png"),false,false);
        if (Frame<48) return;
        if (Frame==48)
        {
            auto* PC=CastChecked<APlayerController>(Controller);
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
        }
        const int32 Index=(Frame-48)/40, Offset=(Frame-48)%40;
        if (Index>=int32(UE_ARRAY_COUNT(Views)))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XIANJING_PROOF views=%d casters=%d"),Index+1,CourtShadows.Num());
            FPlatformMisc::RequestExit(false);
            return;
        }
        const auto& V=Views[Index];
        if (!Offset) ArtCamera(V.Eye,V.Target,V.Fov);
        if (Offset==38) FScreenshotRequest::RequestScreenshot(Folder/(FString(V.Name)+TEXT(".png")),false,false);
        return;
    }
    if (Stage==431 || Stage==432)
    {
        struct FView { const TCHAR* Label; FVector Eye,Target; float Fov; };
        static const FView Flowers[]={
            {TEXT("Gate"),{-29425,-706,3707},{-29490,-703,3651},44},
            {TEXT("Gilt"),{-29531,-748,3716},{-29498,-786,3658},39},
            {TEXT("Path"),{-29571,816,3725},{-29620,952,3646},54},
            {TEXT("Stage"),{-18938,908,3702},{-18982,896,3652},41},
            {TEXT("Pair"),{-19307,-1353,3741},{-19312,-1274,3682},46},
            {TEXT("Pond"),{-14599,6199,3712},{-14550,6133,3658},38},
            {TEXT("Stone"),{-14352,6070,3696},{-14400,6121,3644},43},
            {TEXT("South"),{-15195,-6065,3736},{-15170,-6111,3667},40},
            {TEXT("Spring"),{-14989,-6158,3702},{-15080,-6143,3660},42},
            {TEXT("Reed"),{-12841,-6065,3697},{-12853,-6005,3645},43},
            {TEXT("Shade"),{-15102,4762,3744},{-15149,4788,3685},47},
            {TEXT("Verge"),{-14914,-6030,3752},{-15150,-6106,3647},56}
        };
        static const FView Lamps[]={
            {TEXT("Gate"),{-30122,-328,3743},{-30300,-603,3678},53},
            {TEXT("Paper"),{-30222,-505,3712},{-30300,-603,3709},45},
            {TEXT("Roof"),{-30393,-520,3805},{-30300,-603,3737},51},
            {TEXT("Plinth"),{-30389,-491,3677},{-30300,-603,3646},44},
            {TEXT("Shadow"),{-27830,-323,4106},{-27530,-602,3610},49},
            {TEXT("Threshold"),{-30119,-462,3762},{-29829,-695,3691},55},
            {TEXT("Rubbing"),{-28387,-373,3741},{-28077,-652,3681},43},
            {TEXT("Canal"),{-27842,-176,3769},{-27530,-603,3667},51},
            {TEXT("Stage"),{-19853,664,3750},{-19497,908,3690},52},
            {TEXT("North"),{-15111,5618,3740},{-15654,6230,3673},52},
            {TEXT("Cups"),{-15350,-5340,3850},{-15900,-5998,3693},51},
            {TEXT("Road"),{-27133,210,3793},{-24100,603,3679},42}
        };
        constexpr int32 FlowerCuts[]={1,4,9},LampCuts[]={0,1,10};
        const bool Lantern=Stage==432;
        const auto* Cmd=FCommandLine::Get();
        const bool Old=FParse::Param(Cmd,Lantern ? TEXT("JinCiOldQuandeng") : TEXT("JinCiOldYeju"));
        const bool Reel=FParse::Param(Cmd,Lantern ? TEXT("JinCiQuandengReel") : TEXT("JinCiYejuReel"));
        const int32 Frame=TestInput++;
        const TCHAR* Label=Lantern ? TEXT("Quandeng") : TEXT("Yeju");
        const auto Folder=FPaths::ProjectSavedDir()/Label/(Old ? TEXT("before") : TEXT("after"));
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Frame==0)
        {
            ReturnToStart(true);
            OpenApproach(false);
            SetActorLocation(Lantern ? FVector(-30478,-224,3692.15) : FVector(-29452,-415,3692.15),false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-18,Lantern ? -58 : -93,0));
        }
        if (!WalkIn || !WalkIn->Ready())
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL approach detail"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Frame==40 && !Reel) FScreenshotRequest::RequestScreenshot(Folder/TEXT("Play.png"),false,false);
        if (Frame<48) return;
        if (Frame==48)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
        }
        const int32 Duration=Reel ? 120 : 49;
        const int32 Take=(Frame-48)/Duration, Step=(Frame-48)%Duration;
        const int32 Count=Lantern ? (Reel ? UE_ARRAY_COUNT(LampCuts) : UE_ARRAY_COUNT(Lamps)) :
            (Reel ? UE_ARRAY_COUNT(FlowerCuts) : UE_ARRAY_COUNT(Flowers));
        if (Take>=Count)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_PROOF old=%d reel=%d views=%d"),Lantern ? TEXT("QUANDENG") : TEXT("YEJU"),int(Old),int(Reel),Count);
            FPlatformMisc::RequestExit(false);
            return;
        }
        const FView& View=Lantern ? Lamps[Reel ? LampCuts[Take] : Take] : Flowers[Reel ? FlowerCuts[Take] : Take];
        if (Step==0) ArtCamera(View.Eye,View.Target,View.Fov);
        if (Lantern && Reel)
        {
            // Camera travels in a shallow arc while the paper and surroundings animate.
            const double Angle=FMath::Clamp((Step-30.)/89.,0.,1.)-.5;
            const FVector Eye=View.Target+(View.Eye-View.Target).RotateAngleAxis(Angle*32.,FVector::UpVector);
            if (auto* Camera=Cast<ACameraActor>(PC->GetViewTarget()))
                Camera->SetActorLocationAndRotation(Eye,(View.Target-Eye).Rotation());
        }
        if (!Reel && Step==44)
            FScreenshotRequest::RequestScreenshot(Folder/(FString(View.Label)+TEXT(".png")),false,false);
        if (Reel && Step>=30)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/FString::Printf(
                TEXT("%s/reel/%s_%04d.png"),Label,Label,Take*90+Step-30),false,false);
        return;
    }
    const bool WaterReturn=Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiLianguangStudy"));
    const bool PoolReturn=Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiChiwenStudy"));
    if (WaterReturn || PoolReturn || (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiJinglangStudy"))))
    {
        const int I=TestInput++-30;
        const bool Skip=WaterReturn && FParse::Param(FCommandLine::Get(),TEXT("JinCiLianguangSkip"));
        const bool WestPool=PoolReturn && FParse::Param(FCommandLine::Get(),TEXT("JinCiChiwenWest"));
        const bool SouthPool=PoolReturn && FParse::Param(FCommandLine::Get(),TEXT("JinCiChiwenSouth"));
        const bool Circle=PoolReturn && FParse::Param(FCommandLine::Get(),TEXT("JinCiBaiwanStudy"));
        const bool Reverse=Circle && FParse::Param(FCommandLine::Get(),TEXT("JinCiShuguangReturn"));
        const bool ThroughTheatre=Reverse && !WestPool;
        const bool TakePrint=ThroughTheatre && FParse::Param(FCommandLine::Get(),TEXT("JinCiLianquPrint"));
        const bool TryLock=TakePrint && FParse::Param(FCommandLine::Get(),TEXT("JinCiTingluLock"));
        const bool StoneStudy=PoolReturn && FParse::Param(FCommandLine::Get(),TEXT("JinCiShiluStudy"));
        const bool SealStudy=StoneStudy && TakePrint;
        const bool CrownStudy=StoneStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiBaiyiStudy"));
        const bool ShelfStudy=StoneStudy && FParse::Param(FCommandLine::Get(),TEXT("JinCiHananStudy"));
        const int Retry=SealStudy && CrownStudy ? 120 : 0;
        const int Frames=SealStudy ? 1620+Retry : TakePrint ? 1330 : ThroughTheatre ? 1150 : PoolReturn ? 640 : WaterReturn ? 600 : 800;
        const bool Timed=FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        const bool Shots=!Timed && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
        auto* PC=CastChecked<APlayerController>(Controller);
        if (I==-30)
        {
            ReturnToStart(true);
            OpenApproach(true);
            if (WestPool)
                SetActorLocation({-19550.,0.,3692.15},false,nullptr,ETeleportType::TeleportPhysics);
            else if (WaterReturn)
                SetActorLocation({-17600.,0.,3692.15},false,nullptr,ETeleportType::TeleportPhysics);
        }
        if (I<0 || I>=Frames) return;
        if (!WalkIn || Puzzle.Large || Puzzle.Small || Measuring)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL theatre return isolation"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        Controls(*PC,Dt);
        auto Key=[&](FKey Button,int Down,int Release)
        {
            if (I==Down || I==Release)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Down ? IE_Pressed : IE_Released,I==Down ? 1.f : 0.f));
        };
        if (PoolReturn)
        {
            const double Look=FMath::SmoothStep(305.,342.,double(I))-FMath::SmoothStep(362.,402.,double(I));
            const double Pan=Circle && I>362 ? 1.+(Reverse ? 1. : 3.)*FMath::SmoothStep(362.,416.,double(I)) : Look;
            PC->SetControlRotation(FRotator(-9.+(CrownStudy && !TakePrint ? 24. : -25.)*Look,180.+(SouthPool ? 90. : -90.)*Pan,0.));
            Key(EKeys::W,35,WestPool ? 171 : 238);
            Key(SouthPool ? EKeys::D : EKeys::A,260,290);
            Key(SouthPool!=Reverse ? EKeys::A : EKeys::D,420,450);
            if (TakePrint)
            {
                Key(EKeys::S,470,876);
                Key(EKeys::D,908,936);
                Key(EKeys::E,960,961);
                Key(EKeys::E,993,994);
                Key(EKeys::A,1010,1038);
                if (SealStudy)
                {
                    Key(EKeys::S,1060,1117);
                    Key(EKeys::F,1130,1131);
                    Key(EKeys::LeftMouseButton,1140,1141);
                    Key(EKeys::F,1152,1153);
                    Key(EKeys::F,1156,1157);
                    Key(EKeys::W,1160,1178);
                    Key(EKeys::LeftMouseButton,1200,1201);
                    if (Retry)
                    {
                        Key(EKeys::F,1275,1276);
                        Key(EKeys::F,1324,1325);
                    }
                    Key(EKeys::RightMouseButton,1262+Retry,1263+Retry);
                    Key(EKeys::D,1287+Retry,1298+Retry);
                    Key(EKeys::LeftShift,1289+Retry,1290+Retry);
                    Key(EKeys::A,1345+Retry,1363+Retry);
                    Key(EKeys::S,1385+Retry,1572+Retry);
                }
                else Key(EKeys::S,1060,1283);
                if (TryLock)
                {
                    Key(EKeys::F,1056,1057);
                    Key(EKeys::F,1100,1101);
                    Key(EKeys::F,1106,1107);
                }
            }
            else Key(Reverse ? EKeys::S : EKeys::W,470,ThroughTheatre ? 1096 : WestPool ? 552 : 605);
        }
        else if (!WaterReturn)
        {
            Key(EKeys::W,35,641);
            Key(EKeys::A,665,693);
            Key(EKeys::E,715,716);
            Key(EKeys::E,755,756);
        }
        else
        {
            Key(EKeys::W,35,126);
            if (!Skip)
            {
                Key(EKeys::A,150,178);
                Key(EKeys::E,200,201);
                Key(EKeys::E,248,249);
                Key(EKeys::D,268,296);
            }
            Key(EKeys::W,320,546);
        }
        const auto P=GetActorLocation();
        const auto Angle=PC->GetControlRotation();
        const auto* Tip=YardHint(true);
        UE_LOG(LogTemp,Display,TEXT("JC_JINGLANG_RUN i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f near=%d rub=%d pages=%d clues=%d goal=[%s] tip=[%s]"),
            I,P.X,P.Y,P.Z,Angle.Yaw,Angle.Pitch,NearPage(),int(Nearby()==Action::Rubbing),
            Intro.Rubbings,Intro.Clues,*ApproachGoal(),Tip ? Tip : TEXT(""));
        if (TakePrint && FParse::Param(FCommandLine::Get(),TEXT("JinCiTingluStudy")) &&
            FVector::Dist2D(P,River::Paper)<780.)
            UE_LOG(LogTemp,Display,TEXT("JC_TINGLU_PAPER i=%d aim=%d locked=%d lessons=%d tip=[%s]"),
                I,ChooseBell(850),Locked,Intro.Lessons,*PaperTip());
        if (Retry && I>=1260 && I<1450)
            UE_LOG(LogTemp,Display,TEXT("JC_BAIYI_RETRY i=%d rest=%d life=%d lessons=%d locked=%d warning=%.3f tip=[%s]"),
                I,int(AtRest()),Spirit.Life,Intro.Lessons,Locked,Intro.Warning,*PaperTip());
        if (SealStudy && I>=1120 && I<1330+Retry)
            UE_LOG(LogTemp,Display,TEXT("JC_SHILU_SEAL i=%d locked=%d gap=%d lessons=%d motion=%d aim=%d breath=%.2f warning=%.3f tip=[%s]"),
                I,Locked,SealGap(),Intro.Lessons,int(Spirit.Motion),Spirit.Aim,Spirit.Breath,Intro.Warning,*PaperTip());
        // Use the same continuous movement, retaining short runs and fixed
        // reference frames instead of writing another full pair of movies.
        const bool KeepFrame=Retry ? ((I>=1260 && I<=1450 && I%4==0) || I==1141 || I==1201 ||
            I==1267 || I==1326 || I==1382 || I==1449 || I==1500 || I==1730) :
            (CrownStudy || ShelfStudy) ? ((I>=84 && I<=102) || (I>=342 && I<=362) || I==35 || I==130 ||
                I==175 || I==210 || I==290 || I==314 || I==330 || I==383 || I==460 || I==515 || I==615) :
            SealStudy ? ((I>=1120 && I<1330 && I%3==0) ||
            I==1141 || I==1153 || I==1157 || I==1201 || I==1262 || I==1380 || I==1480 || I==1610) :
            (I==35 || I==65 || (I>=84 && I<=102) || I==130 || I==163 || I==175 || I==210 ||
             I==260 || I==290 || I==330 || I==350 || I==365 || I==383 || I==460 || I==515 || I==615);
        if (Shots && (!StoneStudy || KeepFrame))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/(PoolReturn ? TEXT("Chiwen") : WaterReturn ? TEXT("Lianguang") : TEXT("Jinglang"))/
                FString::Printf(TEXT("Walk_%04d.png"),I),false,false);
        if (I==Frames-1)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_JINGLANG_END frames=%d pages=%d"),Frames,Intro.Rubbings);
            if (!Timed) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiXianbianStudy")))
    {
        const int I=TestInput++-30;
        const bool North=FParse::Param(FCommandLine::Get(),TEXT("JinCiXianbianNorth"));
        const bool South=FParse::Param(FCommandLine::Get(),TEXT("JinCiXianbianSouth"));
        const bool Timed=FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        const bool Shots=!Timed && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
        auto* PC=CastChecked<APlayerController>(Controller);
        if (I==-30)
        {
            ReturnToStart(true);
            OpenApproach(false);
            SetActorLocation({-9166.54,0.,3692.15},false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-15.,0.,0.));
        }
        if (I<0 || I>=660) return;
        if (Puzzle.Large || Puzzle.Small || Measuring || (North && South))
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL hall transfer isolation"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (I>=70 && I<=160)
        {
            const double Tilt=FMath::SmoothStep(70.,109.,double(I))-FMath::SmoothStep(128.,160.,double(I));
            PC->SetControlRotation(FRotator(-15.+26.*Tilt,0.,0.));
        }
        if (!North && !South && I>=425 && I<=465)
            PC->SetControlRotation(FRotator(-9.,180.*(1.-FMath::SmoothStep(425.,465.,double(I))),0.));
        Controls(*PC,Dt);
        auto Key=[&](FKey Button,int Down,int Release)
        {
            if (I==Down || I==Release)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Down ? IE_Pressed : IE_Released,I==Down ? 1.f : 0.f));
        };
        Key(EKeys::W,65,175);
        Key(EKeys::E,190,191);
        Key(EKeys::S,225,255);
        Key(EKeys::E,275,276);
        Key(EKeys::W,315,411);
        if (North || South) Key(North ? EKeys::A : EKeys::D,430,620);
        else
        {
            Key(EKeys::W,480,590);
            Key(EKeys::E,610,611);
        }
        const auto P=GetActorLocation();
        const auto Angle=PC->GetControlRotation();
        const auto Act=Nearby();
        const FString Goal=WalkIn ? ApproachGoal() : TEXT("献殿");
        const TCHAR* Tip=WalkIn ? YardHint(true) : nullptr;
        UE_LOG(LogTemp,Display,TEXT("JC_XIANBIAN_RUN i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f walk=%d enter=%d back=%d pages=%d clues=%d goal=[%s] tip=[%s]"),
            I,P.X,P.Y,P.Z,Angle.Yaw,Angle.Pitch,int(WalkIn!=nullptr),int(Act==Action::ToCourt),
            int(Act==Action::ToWalk),Intro.Rubbings,Intro.Clues,*Goal,Tip ? Tip : TEXT(""));
        if (Shots)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Xianbian")/
                FString::Printf(TEXT("Walk_%04d.png"),I),false,false);
        if (I==659)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XIANBIAN_END frames=660 walk=%d"),int(WalkIn!=nullptr));
            if (!Timed) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiChijiaoBank")))
    {
        const int I=TestInput++-30;
        if (I==-30)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        const int Lead=FParse::Param(FCommandLine::Get(),TEXT("JinCiLiyuanStudy")) ? 42 : 0;
        const int Flank=FParse::Param(FCommandLine::Get(),TEXT("JinCiYehuStudy")) ? 64 : 0;
        const int Shore=FParse::Param(FCommandLine::Get(),TEXT("JinCiTanwenStudy")) ? 72 : 0;
        const bool Timed=FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        const bool Pictures=!Timed && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
        const int Duration=290+Lead+Flank+Shore;
        if (I<0 || I>=2*Duration) return;
        const int Site=I/Duration,Step=I%Duration-Lead-Flank-Shore;
        const double Bank=Site ? -1. : 1.;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Step< -Lead-Shore)
        {
            const int Frame=Step+Lead+Shore+Flank;
            if (!Frame)
            {
                SetActorLocationAndRotation({Site ? -10216. : -10382.,670.*Bank,3692.15},
                    FRotator(0,-90.*Bank,0),false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                PC->SetControlRotation(FRotator(-24.,-90.*Bank,0));
            }
            Controls(*PC,Dt);
            if (Frame==6 || Frame==42)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W,Frame==6 ? IE_Pressed : IE_Released,Frame==6 ? 1.f : 0.f));
            const auto At=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_YEHU_RUN site=%d i=%d x=%.2f y=%.2f z=%.2f goal=[%s]"),
                Site,Frame,At.X,At.Y,At.Z,*ApproachGoal());
            if (Pictures && (Frame==5 || Frame==19 || Frame==49))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Guihuan")/
                    FString::Printf(TEXT("Flank_%d_%03d.png"),Site,Frame),false,false);
            return;
        }
        if (Step< -Lead)
        {
            const int Frame=Step+Lead+Shore;
            if (!Frame)
            {
                SetActorLocationAndRotation({-10358.45,1453.45*Bank,3692.15},
                    FRotator(0,180.*Bank,0),false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
            }
            const bool Mouse=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingliStudy"));
            auto Heading=[Bank](int N){ return 180.*Bank*(1.-FMath::SmoothStep(50.,70.,double(N))); };
            if (!Mouse || Frame<=50)
                PC->SetControlRotation(FRotator(-34.,Heading(Frame),0.));
            Controls(*PC,Dt);
            const double Yaw=PC->GetControlRotation().Yaw;
            if (Mouse && Frame>=50 && Frame<70 && PC->PlayerInput)
            {
                const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
                if (Gain>0.f)
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,
                        float(Heading(Frame+1)-Heading(Frame))/Gain,1));
            }
            if (Frame==6 || Frame==45)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Site ? EKeys::A : EKeys::D,
                    Frame==6 ? IE_Pressed : IE_Released,Frame==6 ? 1.f : 0.f));
            const auto At=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_TANWEN_RUN site=%d i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f goal=[%s]"),
                Site,Frame,At.X,At.Y,At.Z,Yaw,*ApproachGoal());
            if (Pictures &&
                (Frame==5 || Frame==17 || Frame==26 || Frame==37 || (Frame>=47 && Frame<=50) || Frame==70 ||
                 (Mouse && (Frame==54 || Frame==60 || Frame==66 || Frame==71))))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Guihuan")/
                    FString::Printf(TEXT("Shore_%d_%03d.png"),Site,Frame),false,false);
            return;
        }
        if (!Shore && Step==-Lead)
        {
            SetActorLocationAndRotation({Lead ? -10358.45 : -10185.,740.*Bank,3692.15},
                FRotator(0,Lead ? 0. : 135.*Bank,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
        }
        if (Step<0)
        {
            const double Yaw=135.*Bank*FMath::SmoothStep(-18.,-2.,double(Step));
            PC->SetControlRotation(FRotator(-31.,Yaw,0.));
            Controls(*PC,Dt);
            if (Step==-36 || Step==-24)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W,Step==-36 ? IE_Pressed : IE_Released,Step==-36 ? 1.f : 0.f));
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_LIYUAN_RUN site=%d i=%d x=%.2f y=%.2f yaw=%.2f goal=[%s]"),
                Site,Step+Lead,P.X,P.Y,Yaw,*ApproachGoal());
            if (Pictures &&
                (Step==-37 || Step==-23 || Step==-16 || Step==-12 || Step==-8))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Guihuan")/
                    FString::Printf(TEXT("Lamp_%d_%03d.png"),Site,Step+Lead),false,false);
            return;
        }
        const double Look=FMath::SmoothStep(12.,28.,double(Step));
        const double TurnBack=FMath::SmoothStep(73.,98.,double(Step));
        const double Yaw=Bank*(135.+45.*Look)*(1.-TurnBack);
        PC->SetControlRotation(FRotator(-31.+13.*Look,Yaw,0.));
        Controls(*PC,Dt);
        auto Key=[&](FKey Button,int Down,int Release)
        {
            if (Step==Down || Step==Release)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,Step==Down ? IE_Pressed : IE_Released,Step==Down ? 1.f : 0.f));
        };
        Key(Site ? EKeys::A : EKeys::D,31,69);
        if (Step==100 || (Step>100 && PC->IsInputKeyDown(EKeys::W) && (Nearby()==Action::ToCourt || Step==263)))
            Key(EKeys::W,100,Step);
        if (Site) Key(EKeys::E,269,270);
        const auto P=GetActorLocation();
        const FString Goal=WalkIn ? ApproachGoal() : TEXT("献殿");
        UE_LOG(LogTemp,Display,TEXT("JC_CHIJIAO_RUN site=%d i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f ready=%d goal=[%s]"),
            Site,Step,P.X,P.Y,P.Z,Yaw,int(Nearby()==Action::ToCourt),*Goal);
        if (Pictures &&
            (Step==10 || Step==21 || Step==30 || Step==46 || Step==70 || Step==98 ||
             ((Step==78 || Step==86 || Step==94) && FParse::Param(FCommandLine::Get(),TEXT("JinCiCenciStudy"))) ||
             Step==160 || Step==246 || Step==277))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Guihuan")/
                FString::Printf(TEXT("Bank_%d_%03d.png"),Site,Step),false,false);
        if (I==2*Duration-1)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_CHIJIAO_END frames=580 entered=%d clue=%d"),int(!WalkIn),int(Intro.Knows(1)));
            if (!Timed) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiShicongLane")))
    {
        const int I=TestInput++-30;
        if (I==-30)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (I<0 || I>=600) return;
        const int Site=I/150,Step=I%150;
        const double Bank=Site<2 ? 1. : -1.;
        const bool East=Site%2==1;
        const FKey Side=(Bank>0.)==East ? EKeys::A : EKeys::D;
        auto* PC=CastChecked<APlayerController>(Controller);
        if (!Step)
        {
            const FVector Start(-9200.+(East ? 480. : -480.),Bank*1880.,3692.15);
            SetActorLocationAndRotation(Start,FRotator(0,-90.*Bank,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(-18.,-90.*Bank,0.));
        }
        Controls(*PC,Dt);
        auto Press=[&](FKey Key,bool Down)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
        };
        const FString Guide=ApproachGoal();
        const bool Align=Guide.Contains(TEXT("绕开石丛"));
        if (Step==5 && Align) Press(Side,true);
        if (Step>5 && Step<=25 && PC->IsInputKeyDown(Side) && (!Align || Step==25)) Press(Side,false);
        if (Step==28 || Step==124) Press(EKeys::W,Step==28);
        const auto P=GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("JC_SHICONG_RUN site=%d i=%d x=%.2f y=%.2f z=%.2f goal=[%s]"),
            Site,Step,P.X,P.Y,P.Z,*Guide);
        if (!FParse::Param(FCommandLine::Get(),TEXT("nullrhi")) &&
            (Step==4 || Step==25 || Step==46 || Step==75 || Step==109 || Step==140))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Guihuan")/
                FString::Printf(TEXT("Lane_%d_%03d.png"),Site,Step),false,false);
        if (I==599)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_SHICONG_END frames=600 walk=%d clue=%d"),int(WalkIn!=nullptr),int(Intro.Knows(1)));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiXianchuStudy")))
    {
        const int I=TestInput++-30;
        if (I==-30)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (I<0 || I>=320) return;
        const bool North=I>=160;
        const int Step=I%160;
        const bool Reverse=FParse::Param(FCommandLine::Get(),TEXT("JinCiXianchuReverse"));
        const bool Rear=FParse::Param(FCommandLine::Get(),TEXT("JinCiXianhuanStudy"));
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Step==0)
        {
            const FVector Start(-7450.,North ? 748. : -748.,3692.15);
            const double Yaw=Reverse ? 180. : 0.;
            SetActorLocationAndRotation(Start,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(Rear ? 4. : -19.,Yaw,0.));
        }
        Controls(*PC,Dt);
        auto Tap=[&](FKey Key,int Down,int Release)
        {
            if (Step==Down || Step==Release)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,Step==Down ? IE_Pressed : IE_Released,Step==Down ? 1.f : 0.f));
        };
        Tap(Reverse ? EKeys::S : EKeys::W,6,46);
        const FKey Inward=North!=Reverse ? EKeys::A : EKeys::D;
        if (Rear)
        {
            Tap(Inward,61,78);
            Tap(Inward,93,116);
            Tap(Reverse ? EKeys::W : EKeys::S,118,134);
        }
        else
        {
            Tap(Reverse ? EKeys::W : EKeys::S,61,80);
            Tap(Inward,93,128);
        }
        if (North) Tap(EKeys::E,140,141);
        const auto P=GetActorLocation();
        const FString Goal=WalkIn ? ApproachGoal() : TEXT("献殿");
        const TCHAR* Tip=WalkIn ? YardHint(true) : nullptr;
        UE_LOG(LogTemp,Display,TEXT("JC_XIANCHU_RUN i=%d x=%.2f y=%.2f z=%.2f yaw=%.1f walk=%d ready=%d goal=[%s] tip=[%s]"),
            I,P.X,P.Y,P.Z,PC->GetControlRotation().Yaw,int(WalkIn!=nullptr),int(Nearby()==Action::ToCourt),*Goal,Tip ? Tip : TEXT(""));
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiXianchuViews")) &&
            (Step==4 || Step==19 || Step==32 || Step==52 || Step==76 || Step==88 || Step==108 || Step==131 ||
             (Rear && (Step==99 || Step==117 || Step==137))))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Xianchu")/
                FString::Printf(TEXT("Foot_%03d.png"),I),false,false);
        if (I==319)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XIANCHU_END entered=%d"),int(!WalkIn && FVector::Dist2D(P,River::Home)<60.));
            if (!FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"))) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiXianfangEdge")))
    {
        const int I=TestInput++-30;
        if (I==-30)
        {
            ReturnToStart(true);
            OpenApproach(false);
        }
        if (I<0 || I>=270) return;
        auto* PC=CastChecked<APlayerController>(Controller);
        const int Site=I/90,Step=I%90;
        const double Sign=Site ? 1. : -1.;
        const bool Past=Site==2;
        const bool Border=FParse::Param(FCommandLine::Get(),TEXT("JinCiHuanwenStudy"));
        if (!Step)
        {
            const FVector Start=Past ? FVector(-6670,0,3692.15) : FVector(-7840,(Border ? 395. : 321.)*Sign,3692.15);
            const double Yaw=Past ? 0. : -Sign*(Border ? 25. : 21.);
            SetActorLocationAndRotation(Start,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
            GetCharacterMovement()->StopMovementImmediately();
            PC->SetControlRotation(FRotator(Border ? (Past ? -42. : -23.) : (Past ? -15. : 2.),Yaw,0.));
        }
        Controls(*PC,Dt);
        auto Tap=[&](FKey Key,int Down,int Release)
        {
            if (Step==Down || Step==Release)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,Step==Down ? IE_Pressed : IE_Released,Step==Down ? 1.f : 0.f));
        };
        Tap(Past ? EKeys::S : EKeys::W,10,Past ? 23 : 48);
        if (Past) Tap(EKeys::E,70,71);
        const auto P=GetActorLocation();
        const FString Goal=WalkIn ? ApproachGoal() : TEXT("献殿");
        UE_LOG(LogTemp,Display,TEXT("JC_XIANFANG_EDGE i=%d x=%.2f y=%.2f z=%.2f walk=%d ready=%d goal=[%s]"),
            I,P.X,P.Y,P.Z,int(WalkIn!=nullptr),int(Nearby()==Action::ToCourt),*Goal);
        if (!FParse::Param(FCommandLine::Get(),TEXT("nullrhi")) &&
            (Step==8 || Step==20 || Step==32 || Step==40 || Step==56 || Step==80))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Guihuan")/
                FString::Printf(TEXT("Edge_%03d.png"),I),false,false);
        if (I==269)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_XIANFANG_END frames=270 entered=%d clue=%d"),
                int(!WalkIn && FVector::Dist2D(P,River::Home)<60.),int(Intro.Knows(1)));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiGuihuanStudy")))
    {
        const bool Rim=FParse::Param(FCommandLine::Get(),TEXT("JinCiDengshaRim"));
        const bool East=FParse::Param(FCommandLine::Get(),TEXT("JinCiDengshaEast"));
        const int Warmup=Rim ? 65 : 30;
        const int I=TestInput++-Warmup;
        const bool North=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuihuanNorth"));
        const bool Side=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuihuanSide"));
        const bool Timed=FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        const bool Shots=!Timed && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
        auto* PC=CastChecked<APlayerController>(Controller);
        const double Sign=North ? -1. : 1.;
        if (I==-Warmup)
        {
            ReturnToStart(true);
            OpenApproach(false);
            const double StartX=Rim ? -9200.+(East ? 321. : -321.) : -9166.54;
            SetActorLocation({StartX,-5530.*Sign,3692.15},false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-15.,Sign*90.,0.));
        }
        if (Rim && I>=-35 && I<0)
        {
            Controls(*PC,Dt);
            const FString Cue=ApproachGoal();
            const FKey Strafe=East ? EKeys::A : EKeys::D;
            const bool Align=Cue.Contains(TEXT("回到院门石道"));
            if (I==-30 && Align)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Strafe,IE_Pressed,1.f));
            if (PC->IsInputKeyDown(Strafe) && (!Align || I==-10))
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Strafe,IE_Released,0.f));
            UE_LOG(LogTemp,Display,TEXT("JC_DENGSHA_RIM i=%d x=%.2f goal=[%s]"),I+35,GetActorLocation().X,*Cue);
        }
        if (I<0 || I>=510) return;
        if (Puzzle.Large || Puzzle.Small || Measuring || (!WalkIn && I<470))
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL gate crossing"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Side && I>=300 && I<=330)
            PC->SetControlRotation(FRotator(-15.,Sign*90.*(1.-FMath::SmoothStep(300.,330.,double(I))),0.));
        Controls(*PC,Dt);
        auto Key=[&](FKey Button,int Down,int Release)
        {
            if (I==Down || I==Release)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Down ? IE_Pressed : IE_Released,I==Down ? 1.f : 0.f));
        };
        Key(EKeys::W,10,288);
        const FKey Forward=Side ? (North ? EKeys::D : EKeys::A) : EKeys::W;
        if (!Rim) Key(Forward,340,450);
        else if (I==340 || (I>340 && I<470 && PC->IsInputKeyDown(Forward) && Nearby()==Action::ToCourt))
            Key(Forward,340,I);
        Key(EKeys::E,470,471);
        const auto P=GetActorLocation();
        const FString Goal=WalkIn ? ApproachGoal() : TEXT("献殿");
        const TCHAR* Guide=WalkIn ? YardHint(true) : nullptr;
        UE_LOG(LogTemp,Display,TEXT("JC_GUIHUAN_RUN i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f walk=%d ready=%d goal=[%s] hint=[%s]"),
            I,P.X,P.Y,P.Z,PC->GetControlRotation().Yaw,int(WalkIn!=nullptr),int(Nearby()==Action::ToCourt),*Goal,Guide ? Guide : TEXT(""));
        if (Shots && (!FParse::Param(FCommandLine::Get(),TEXT("JinCiMencaiStudy")) ||
            (FParse::Param(FCommandLine::Get(),TEXT("JinCiXianfangStudy")) && I>=340 && I<=460 && I%10==0) ||
            (FParse::Param(FCommandLine::Get(),TEXT("JinCiJieyinStudy")) &&
                (I==305 || I==311 || I==314 || I==320 || I==330)) ||
            I==32 || I==100 || (I>=136 && I<=212 && I%4==0) || I==250 || I==325 || I==435 || I==472))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Guihuan")/
                FString::Printf(TEXT("Walk_%04d.png"),I),false,false);
        if (I==509)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_GUIHUAN_END frames=510 entered=%d clue=%d"),
                int(!WalkIn && FVector::Dist2D(P,River::Home)<60.),int(Intro.Knows(1)));
            if (!Timed) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430 && FParse::Param(FCommandLine::Get(),TEXT("JinCiChixiStudy")))
    {
        const int I=TestInput++-30;
        const bool Skip=FParse::Param(FCommandLine::Get(),TEXT("JinCiChixiSkip"));
        const bool Pier=FParse::Param(FCommandLine::Get(),TEXT("JinCiTingyuPier"));
        const bool Timed=FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        const bool Shots=!Timed && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
        auto* PC=CastChecked<APlayerController>(Controller);
        if (I==-30)
        {
            ReturnToStart(true);
            OpenApproach(false);
            SetActorLocation(Pier ? FVector(-11400.,-5272.,3692.15) : FVector(-16100.,-5530.,3692.15),
                             false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-15.,Pier ? 0. : -90.,0.));
        }
        if (I<0 || I>=740) return;
        if (!WalkIn || Puzzle.Large || Puzzle.Small || Measuring)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL south pool isolation"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiMendaoLane")))
        {
            const int Site=I/185,Step=I%185;
            const FKey Side=Site ? EKeys::D : EKeys::A;
            if (!Step)
            {
                SetActorLocationAndRotation(FVector(-9200.+(Site ? 321. : -321.),-4450.,3692.15),
                    FRotator(0,90.,0),false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                PC->SetControlRotation(FRotator(-15.,90.,0.));
            }
            Controls(*PC,Dt);
            auto Press=[&](FKey Key,bool Down)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            const FString Guide=ApproachGoal();
            const bool Align=Guide.Contains(TEXT("回到院门石道"));
            if (Step==5 && Align) Press(Side,true);
            if (Step>5 && Step<26 && PC->IsInputKeyDown(Side) && (!Align || Step==25)) Press(Side,false);
            if (Step==28 || Step==166) Press(EKeys::W,Step==28);
            const auto Pos=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_MENDAO_RUN site=%d i=%d x=%.2f y=%.2f z=%.2f goal=[%s]"),
                Site,Step,Pos.X,Pos.Y,Pos.Z,*Guide);
            if (Shots && (Step==4 || Step==25 || Step==80 || Step==119 || Step==144 || Step==175))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Chixi")/
                    FString::Printf(TEXT("Lane_%d_%03d.png"),Site,Step),false,false);
            if (I==369)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_MENDAO_END frames=370 clue=%d"),int(Intro.Knows(1)));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiGinkgoRun")))
        {
            if (!Garden)
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL ginkgo garden"));
                FPlatformMisc::RequestExit(false);
                return;
            }
            const int Site=I/150, Step=I%150;
            const FVector Root=Site ? FVector(-8520,-7120,3600) : FVector(-9945,-4650,3600);
            const double Sign=Site ? -1. : 1.;
            if (Step==0 || Step==120)
            {
                // Last view puts the trunk between camera and shoulders.
                const double Offset=Step ? 249. : -472.;
                SetActorLocationAndRotation(Root+FVector(0,Offset*Sign,92.15),FRotator(0,90.*Sign,0),
                    false,nullptr,ETeleportType::TeleportPhysics);
                GetCharacterMovement()->StopMovementImmediately();
                PC->SetControlRotation(FRotator(-16.,90.*Sign,0));
            }
            if (Step==18)
            {
                int32 Hits=0,Camera=0;
                const auto& Axes=Garden->GinkgoTrunks();
                for (int32 J=0;J+4<Axes.Num();J+=5)
                {
                    if (FVector::DistSquared2D(Root,Axes[J])>1.) continue;
                    for (int K=0;K<4;++K)
                    {
                        const FVector Mid=(Axes[J+K]+Axes[J+K+1])*.5;
                        auto Probe=[&](ECollisionChannel Channel)
                        {
                            FHitResult Hit;
                            return GetWorld()->LineTraceSingleByChannel(Hit,Mid-FVector(60,0,0),Mid+FVector(60,0,0),
                                Channel,FCollisionQueryParams(NAME_None,false,this)) && Hit.GetActor()==WalkIn &&
                                Cast<UCapsuleComponent>(Hit.GetComponent())!=nullptr;
                        };
                        Hits+=Probe(ECC_Pawn);
                        Camera+=Probe(ECC_Camera);
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("JC_GINKGO_SWEEP site=%d hits=%d camera=%d"),Site,Hits,Camera);
            }
            Controls(*PC,Dt);
            auto Key=[&](FKey K,bool Down)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            if (Step==30 || Step==61 || Step==78 || Step==107) Key(EKeys::W,Step==30 || Step==78);
            if (Step==64 || Step==77) Key(Site ? EKeys::A : EKeys::D,Step==64);
            const FVector Local=GetActorLocation()-Root;
            UE_LOG(LogTemp,Display,TEXT("JC_GINKGO_RUN site=%d i=%d x=%.2f y=%.2f z=%.2f"),
                Site,Step,Local.X,Local.Y*Sign,Local.Z);
            if (Shots && (Step==27 || Step==39 || Step==49 || Step==60 || Step==75 || Step==95 || Step==142))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Chixi")/
                    FString::Printf(TEXT("Root_%d_%03d.png"),Site,Step),false,false);
            if (I==299)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_GINKGO_END frames=300 clue=%d"),int(Intro.Knows(1)));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if (Pier)
        {
            Controls(*PC,Dt);
            auto Key=[&](FKey K,bool Down)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
            };
            if (I==5 && ApproachGoal().Contains(TEXT("按 A"))) Key(EKeys::A,true);
            if (I>5 && I<26 && PC->IsInputKeyDown(EKeys::A) && ApproachGoal().Contains(TEXT("按 W")))
                Key(EKeys::A,false);
            if (I==26 || I==112) Key(EKeys::W,I==26);
            const auto P=GetActorLocation();
            UE_LOG(LogTemp,Display,TEXT("JC_TINGYU_PIER i=%d x=%.2f y=%.2f z=%.2f goal=[%s]"),
                I,P.X,P.Y,P.Z,*ApproachGoal());
            if (Shots && (I==3 || I==23 || I==73 || I==109))
                FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Chixi")/
                    FString::Printf(TEXT("Pier_%03d.png"),I),false,false);
            if (I==129)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_TINGYU_END frames=130 clue=%d"),int(Intro.Knows(1)));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if (I<650)
        {
            if (I>=50 && I<=72)
                PC->SetControlRotation(FRotator(-15.,-90.+45.*FMath::SmoothStep(50.,72.,double(I)),0.));
            if (I>=428 && I<=448 && !FParse::Param(FCommandLine::Get(),TEXT("JinCiXingwanMouse")))
                PC->SetControlRotation(FRotator(-15.,-45.+135.*FMath::SmoothStep(428.,448.,double(I)),0.));
            if (I>=428 && I<446 && I%2==0 && PC->PlayerInput &&
                FParse::Param(FCommandLine::Get(),TEXT("JinCiXingwanMouse")))
            {
                const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
                if (Gain>0.f)
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,15.f/Gain,1));
            }
            Controls(*PC,Dt);
            auto Key=[&](FKey Button,int Down,int Release)
            {
                if (I==Down || I==Release)
                    PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,I==Down ? IE_Pressed : IE_Released,I==Down ? 1.f : 0.f));
            };
            if (!Skip) Key(EKeys::E,4,5);
            Key(EKeys::W,75,425);
            Key(EKeys::D,75,425);
            Key(EKeys::W,450,645);
        }
        else
        {
            const double T=FMath::SmoothStep(650.,739.,double(I));
            const FVector Eye(-14954.+204.*T,-5880.-28.*T,3692.-22.*T);
            const FVector Aim(-14862.+207.*T,-6031.,3624.);
            if (I==650)
            {
                if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
                ArtCamera(Eye,Aim,59.);
            }
            if (auto* Cam=Cast<ACameraActor>(PC->GetViewTarget()))
                Cam->SetActorLocationAndRotation(Eye,(Aim-Eye).Rotation());
        }
        const auto P=GetActorLocation();
        const auto& State=WalkIn->Measure();
        UE_LOG(LogTemp,Display,TEXT("JC_CHIXI_RUN i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f near=%d tried=%d busy=%d goal=[%s] hint=[%s]"),
            I,P.X,P.Y,P.Z,PC->GetControlRotation().Yaw,int(WalkIn->NearMeasures(P)),int(State.Played),
            int(State.Busy),*ApproachGoal(),YardHint(true) ? YardHint(true) : TEXT(""));
        const bool Crossing=FParse::Param(FCommandLine::Get(),TEXT("JinCiTongxiuPools"));
        if (Timed && Crossing)
            UE_LOG(LogTemp,Display,TEXT("JC_TONGXIU_CLOCK i=%d game_frame=%llu"),I,static_cast<unsigned long long>(GFrameCounter));
        if (Shots && (!Crossing || I==38 || I==96 || I==150 || I==215 || I==259 || I==280 ||
                      I==302 || I==319 || I==332 || I==346 || I==362 || I==380 || I==430 || I==590 ||
                      (FParse::Param(FCommandLine::Get(),TEXT("JinCiXingwanStudy")) &&
                       (I==405 || I==425 || I==435 || I==440 || I==445 || I==450 || I==476 || I==507))))
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("Chixi")/
                FString::Printf(TEXT("Walk_%04d.png"),I),false,false);
        if (I==739)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_CHIXI_END frames=740 clue=%d"),int(Intro.Knows(1)));
            if (!Timed) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==430)
    {
        static const bool Walk=FParse::Param(FCommandLine::Get(),TEXT("JinCiQuananStudy"));
        static const bool Mirror=Walk && FParse::Param(FCommandLine::Get(),TEXT("JinCiQuananMirror"));
        static const bool CupLook=Walk && FParse::Param(FCommandLine::Get(),TEXT("JinCiTongxiuLook"));
        static const bool TurnIn=Walk && FParse::Param(FCommandLine::Get(),TEXT("JinCiQuananTurn"));
        static const bool Timed=Walk && FParse::Param(FCommandLine::Get(),TEXT("csvGpuStats"));
        static const bool Pictures=!Walk || (!Timed && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi")));
        const int Frame=TestInput++-(Walk ? 105 : 0);
        const bool Old=FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLiangquan"));
        auto* PC=CastChecked<APlayerController>(Controller);
        if (Frame==(Walk ? -105 : 0))
        {
            ReturnToStart(true);
            OpenApproach(false);
            SetActorLocation({-16100,Walk ? -4900. : -5560.,3692.15},false,nullptr,ETeleportType::TeleportPhysics);
            PC->SetControlRotation(FRotator(-15,TurnIn ? -70 : Walk ? (Mirror ? -134 : -46) : -90,0));
        }
        if (!WalkIn)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL south court"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const bool Observe=FParse::Param(FCommandLine::Get(),TEXT("JinCiGuanquanStudy"));
        const bool Guide=Observe || FParse::Param(FCommandLine::Get(),TEXT("JinCiYardGuide"));
        const auto Folder=FPaths::ProjectSavedDir()/(Observe ? TEXT("Guanquan") : Guide ? TEXT("YardGuide") :
            Old ? TEXT("Liangquan/before") : TEXT("Liangquan/after"));
        if (Walk && Frame>=-75 && Frame<325)
        {
            if (Frame<0)
            {
                Controls(*PC,Dt);
                if (TurnIn && Frame==-73 && PC->PlayerInput)
                {
                    const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
                    if (Gain>0.f)
                        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,-20.f/Gain,1));
                }
                if (Frame==-68 || Frame==-33)
                {
                    const bool Down=Frame==-68;
                    for (FKey Key : {EKeys::W,Mirror ? EKeys::D : EKeys::A})
                    {
                        if (TurnIn && Key!=EKeys::W) continue;
                        PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
                    }
                }
                if (CupLook && !TurnIn && Frame==-26 && PC->PlayerInput)
                {
                    const float Gain=.17f*LookSpeed*PC->PlayerInput->GetMouseSensitivityX();
                    if (Gain>0.f)
                        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,(Mirror ? 44.f : -44.f)/Gain,1));
                }
                if (!CupLook && !TurnIn && Frame>=-26)
                {
                    const double Alpha=FMath::SmoothStep(-26.,-4.,double(Frame));
                    PC->SetControlRotation(FRotator(-15,FMath::Lerp(Mirror ? -134. : -46.,-90.,Alpha),0.));
                }
            }
            const auto P=GetActorLocation();
            const auto& State=WalkIn->Measure();
            UE_LOG(LogTemp,Display,TEXT("JC_QUANAN_RUN i=%d x=%.2f y=%.2f z=%.2f yaw=%.2f near=%d big=%.2f small=%.2f goal=[%s] prompt=[%s]"),
                Frame+75,P.X,P.Y,P.Z,PC->GetControlRotation().Yaw,int(WalkIn->NearMeasures(P)),
                State.Large,State.Small,*ApproachGoal(),*Prompt());
            if (Pictures && (!CupLook || Frame==-45 || Frame==-31 || Frame==-17 || Frame==20 ||
                             Frame==114 || Frame==178 || Frame==314))
                FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Walk_%04d.png"),Frame+75),false,false);
        }
        if (!Walk && Frame==30) FScreenshotRequest::RequestScreenshot(Folder/TEXT("Play.png"),false,false);
        if (!Guide && Frame==34)
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorHiddenInGame(true);
            ArtCamera({-16105,-5510,4030},{-16100,-5934,3785},51);
        }
        if (!Guide && Frame==184) ArtCamera({-15950,-5630,3980},{-16090,-5934,3780},60);
        if (!Old)
        {
            if (PC->WasInputKeyJustPressed(EKeys::E)) Controls(*PC,Dt);
            if (Frame==56 || (!Observe && Frame==92) || Frame==189)
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Pressed,1.f));
            if (Observe ? (Frame==177 || Frame==268) : (Frame==57 || Frame==93 || Frame==190))
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E,IE_Released,0.f));
            if (Observe)
            {
                if (Frame==240 || Frame==114 || Frame==174 || Frame==187 || Frame==302)
                    UE_LOG(LogTemp,Display,TEXT("JC_GUANQUAN frame=%d amount=%.3f yaw=%.1f"),
                        Frame,WalkIn->Watch.Amount(),PC->GetControlRotation().Yaw);
                if (Frame==240) PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::D,IE_Pressed,1.f));
                if (Frame==245) PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::D,IE_Released,0.f));
                if (Frame>=241 && Frame<=245) Controls(*PC,Dt);
                if (Frame==260) UE_LOG(LogTemp,Display,TEXT("JC_GUANQUAN_MOVE amount=%.3f held=%d x=%.1f"),
                    WalkIn->Watch.Amount(),int(PC->IsInputKeyDown(EKeys::E)),GetActorLocation().X);
            }
            const auto& Cups=WalkIn->Measure();
            if ((Frame==178 && (Cups.Busy || Cups.Large!=2. || Cups.Small!=3.)) ||
                (Frame==314 && (Cups.Busy || Cups.Large!=0. || Cups.Small!=2.)) ||
                Puzzle.Large || Puzzle.Small || Measuring)
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL measure frame=%d action=%d large=%.2f small=%.2f"),
                       Frame,int(Nearby()),Cups.Large,Cups.Small);
                FPlatformMisc::RequestExit(false);
                return;
            }
        }
        if (Guide && Frame==210 && MessageFor>0)
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL stale yard notice on replay"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Guide && (Frame==30 || Frame==114 || Frame==178 || Frame==210 || Frame==242 || Frame==314))
            UE_LOG(LogTemp,Display,TEXT("JC_YARD_GUIDE frame=%d goal=%s prompt=%s"),
                Frame,*ApproachGoal(),*Prompt());
        if (!Walk && Frame>=50 && Frame<320 && (!Old || Frame==114 || Frame==242))
            FScreenshotRequest::RequestScreenshot(Folder/FString::Printf(TEXT("Flow_%04d.png"),Frame-50),false,false);
        if (Frame==324)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_LIANGQUAN_PROOF old=%d clue=%d"),int(Old),int(Intro.Knows(1)));
            if (!Timed) FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Stage==420)
    {
        // Bake only the upper hemisphere. The extra two degrees on each side
        // allow matching adjacent views across their shared edges.
        const int32 Face=TestInput/49,Offset=TestInput%49;
        const FVector Origin(-19695,0,3610);
        const FVector Rays[]={{1,0,0},{0,1,0},{-1,0,0},{0,-1,0},{0,0,1}};
        if (Face==UE_ARRAY_COUNT(Rays))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_JIANBO_PROBE faces=5"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (TestInput==0)
        {
            ReturnToStart(true);
            OpenApproach(false);
            if (auto* HUD=CastChecked<APlayerController>(Controller)->GetHUD()) HUD->bShowHUD=false;
            // Keep the old cypresses, exclude the lesson and collectible props.
            TInlineComponentArray<UStaticMeshComponent*> Props(NotesActor.Get());
            for (auto* Part:Props)
                if (!GetNameSafe(Part->GetStaticMesh()).Contains(TEXT("Cypress"))) Part->SetHiddenInGame(true);
        }
        if (!Offset) ArtCamera(Origin,Origin+Rays[Face]*100.,94);
        if (Offset==48)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/FString::Printf(
                TEXT("Jianbo/probe/JinCi_Dome%d.png"),Face),false,false);
        ++TestInput;
        return;
    }
    const bool Dilu=Stage==434 || Stage==435;
    if ((Stage>=392 && Stage<=419) || Stage==422 || Stage==423 || Dilu)
    {
        // Stay on the playable map. All cameras use the same animated foliage
        // and tide as play. The approach is loaded once after the last pond shot.
        struct View { const TCHAR* Label; FVector Eye,Target; float Fov; };
        static const View Views[]={
            {TEXT("CourtBed"),{-3505,1091,243},{-3770,1250,185},43},
            {TEXT("Lily"),{-2480,-2400,205},{-2376,-2550,134},51},
            {TEXT("Rushes"),{-2370,-2625,213.5},{-2046,-2950,171},56},
            {TEXT("Glint"),{-1880,-1605,254},{-1740,-2890,169},65},
            {TEXT("Wide"),{-2980,658,508},{1950,-250,346},68},
            {TEXT("BankFull"),{-1560,-1850,462},{-2090,-2978,20},62},
            {TEXT("BankHalf"),{-1560,-1850,462},{-2090,-2978,20},62},
            {TEXT("BankDry"),{-1560,-1850,462},{-2090,-2978,20},62},
            {TEXT("Flowers"),{-14348,5926,3657},{-14414,6022,3638},42},
            {TEXT("Fern"),{-14408,5941,3646},{-14452,6008,3624},46},
            {TEXT("Pool"),{-12195,-5690,3755},{-12240,-6180,3636},54},
            {TEXT("Cypress"),{-16230,-6380,3800},{-16692,-7250,3820},50},
            {TEXT("Avenue"),{-16250,-6040,3945},{-15191,-6865,4100},57},
            {TEXT("North"),{-16306,4670,3833},{-14970,6010,3800},70},
            {TEXT("South"),{-16300,-4660,3833},{-14750,-6220,3740},70},
            {TEXT("Marker"),{-12410,-6180,3790},{-12650,-7160,3630},58},
            {TEXT("Pavilion"),{-12840,3420,3780},{-12510,4630,3720},65},
            {TEXT("Mirror"),{-21920,680,3737},{-22290,1205,3620},57},
            {TEXT("Springs"),{-15420,-5870,3802},{-12500,-7300,3660},68},
            {TEXT("Waterline"),{-12440,-6270,3651},{-12536,-6615,3615},53},
            {TEXT("Bloom"),{-12525,-6816,3660},{-12650,-6940,3609},43},
            {TEXT("Bough"),{-15696,-6567,4005},{-15373,-6753,4098},42},
            {TEXT("Shade"),{-15335,-6587,3755},{-15106,-6955,4240},71},
            {TEXT("Glade"),{-17020,-5300,3790},{-14877,-6685,4220},53},
            {TEXT("Twin"),{-13592,-6885,3865},{-14320,-6876,3540},74},
            {TEXT("Pine"),{-15745,-5309,3741},{-15075,-4740,3811},56},
            {TEXT("Needle"),{-15322,-4976,3788},{-15058,-4740,3810},43},
            {TEXT("Gold"),{-15759,5510,3841},{-15058,4740,4047},60},
            {TEXT("Fan"),{-15404,5067,3950},{-15156,4715,4125},42},
            {TEXT("Trunk"),{-15212,-4933,3656},{-15064,-4740,3653},54},
            {TEXT("Verge"),{-12928,-5790,3657},{-12869,-5962,3630},46},
            {TEXT("Corner"),{-14720,-6550,3735},{-14894,-6430,3605},62},
            {TEXT("Slate"),{-12495,-6450,3719},{-12394,-6055,3601},52},
            {TEXT("Arch"),{-13779,5610,3780},{-15058,4740,3854},71},
            {TEXT("Heart"),{-2429,-2501,196},{-2380,-2545,130},45},
            {TEXT("Pad"),{-2469,-2446,178},{-2414,-2492,127},48},
            {TEXT("Bud"),{-2302,-2474,170},{-2342,-2528,140},39},
            {TEXT("Reed"),{-2371,-2770,164},{-2291,-2960,170},46},
            {TEXT("Trail"),{-1880,-2780,177},{-1758,-2960,148},43},
            {TEXT("Veil"),{-2473,-2808,161},{-2434,-2937,146},46},
            {TEXT("Causeway"),{-4593.9233,84,673.6093},{0,84,-136.42},90},
            {TEXT("Cross"),{0,0,442},{-2380,-2545,130},78},
            {TEXT("Balcony"),{1740,-860,1340},{-2090,-2660,129},76},
            {TEXT("Glide"),{-210,310,608},{-2380,-2545,133},72},
            {TEXT("Coping"),{-1936,-2840,169},{-1906,-2956,139},43},
            {TEXT("Ivy"),{-1820,-2823,152},{-1772,-2932,141},39},
            {TEXT("Masonry"),{-1920,-2640,18},{-1630,-2957,-78},54},
            {TEXT("Petals"),{-3640,1168,222},{-3770,1250,206},34},
            {TEXT("Anthers"),{-14408,5941,3646},{-14441.4,6014.2,3628.5},22},
            {TEXT("Border"),{-14380,5710,3759},{-14443,6034,3645},56},
            {TEXT("Ripple"),{-12568,-6788,3676},{-12646,-6947,3604},50},
            {TEXT("GateRoad"),{-30480,110,3770},{-29010,60,3680},75},
            {TEXT("Sill"),{-29500,150,3670},{-29300,260,3601},62},
            {TEXT("LampFoot"),{-30400,428,3675},{-30300,590,3605},55},
            {TEXT("Gauge"),{-28400,-160,3750},{-28066,-500,3624},67},
            {TEXT("Channel"),{-28535,280,3780},{-27680,15,3628},73},
            {TEXT("Porch"),{-19698,300,3760},{-18700,180,3630},72},
            {TEXT("Junction"),{-16080,4050,3800},{-16080,5530,3600},72},
            {TEXT("Crossway"),{-15400,-5430,3745},{-13600,-5720,3640},70},
            {TEXT("InkPair"),{-28048,-166,3728},{-27900,-63,3594},58},
            {TEXT("SiltGauge"),{-28318,-696,3784},{-27942,-328,3600},69},
            {TEXT("OnBank"),{-27973,-366,3634},{-27920,192,3580},63},
            {TEXT("Stream"),{-27962,-197,3662},{-27902,-104,3594},52},
            {TEXT("Five"),{-26626,-365,3830},{-26400,-12,3594},72},
            {TEXT("DarkRun"),{-25330,117,3770},{-24870,15,3594},72},
            {TEXT("Nine"),{-25145,-467,3864},{-24900,36,3594},72},
            {TEXT("WestBank"),{-26478,230,3669},{-26458,38,3594},56},
            {TEXT("Buttress"),{-29090,-1410,3732},{-28804,-1669,3635},62},
            {TEXT("Fibres"),{-29041,-1514,3679},{-28942,-1624,3614},58},
            {TEXT("VergeRoot"),{-28580,1298,3770},{-28639,1710,3661},72},
            {TEXT("Fork"),{-25768,-1632,3738},{-26015,-1817,3613},67},
            {TEXT("Moss"),{-26047,-1647,3664},{-26112,-1772,3607},58},
            {TEXT("Trough"),{-26489,-1565,3764},{-26174,-1855,3660},69},
            {TEXT("Creek"),{-10520,-6563,3743},{-10282,-6831,3631},66},
            {TEXT("Terrace"),{-14715,6543,3779},{-15009,6865,3642},67},
            {TEXT("Landing"),{-15520,-6794,3721},{-15191,-6865,3622},62},
            {TEXT("Lantern"),{-15340,3305,3760},{-15119,3626,3636},69},
            {TEXT("Litter"),{-29032,-1560,3634},{-28991,-1608,3601},50},
            {TEXT("PoolEdge"),{-12912,-5846,3631},{-12867,-5949,3603},44},
            {TEXT("StageMirror"),{-20730,-56,3780},{-18990,0,3764},69},
            {TEXT("Echo"),{-20125,-244,3710},{-19785,15,3613},65},
            {TEXT("Apron"),{-20038,223,3696},{-19777,268,3604},51},
            {TEXT("Lip"),{-19905,324,3661},{-19752,492,3605},52},
            {TEXT("Carving"),{-19843,833,3830},{-19374,595,3615},64},
            {TEXT("SideStage"),{-19690,-1020,3792},{-19642,37,3644},69},
            {TEXT("Overhang"),{-20146,310,3670},{-19478,73,3720},68},
            {TEXT("ReturnStage"),{-19090,162,3788},{-19778,26,3664},73},
            {TEXT("Crook"),{-15305,-4568,3720},{-15058,-4740,3778},51},
            {TEXT("Canopy"),{-12610,-3162,3718},{-12410,-2850,3780},60},
            {TEXT("ShadeTree"),{-13650,-3030,3775},{-12410,-2850,3760},67},
            {TEXT("Rim"),{-14760,-5170,3790},{-15058,-4740,3900},43},
            {TEXT("GateShade"),{-30480,110,3770},{-29010,60,3680},75},
            {TEXT("EaveLight"),{-17940,560,3760},{-18920,0,3980},74},
            {TEXT("WingPath"),{-15850,1450,3760},{-16200,2790,3690},72},
            {TEXT("RoofEdge"),{-15280,3800,3770},{-15840,2900,3605},75},
            {TEXT("LongShade"),{-16740,-220,3780},{-14580,2150,3555},72},
            {TEXT("WallPath"),{-15120,1520,3760},{-13270,2470,3770},68},
            {TEXT("Drip"),{-14180,2230,3860},{-14001,2430,3882},54},
            {TEXT("Coping"),{-14480,2260,4040},{-14190,2500,3885},57},
            {TEXT("Lime"),{-14090,2130,3750},{-13880,2450,3745},59},
            {TEXT("Plinth"),{-13810,2210,3682},{-13678,2440,3660},50},
            {TEXT("ReturnWall"),{-14220,3330,3760},{-15320,2510,3735},70},
            {TEXT("Gravel"),{-12980,-6023,3785},{-12933,-6158,3603},57},
            {TEXT("Bend"),{-13356,-6175,3784},{-13275,-6116,3609},68},
            {TEXT("WetEdge"),{-13048,-6290,3660},{-12815,-6041,3618},46},
            {TEXT("Still"),{-12912,-6277,3880},{-12957,-6196,3600},60},
            {TEXT("Narrow"),{-21910,608,3760},{-21780,872,3615},68},
            {TEXT("LotusRock"),{-14112,-6840,3810},{-14137,-6907,3598},57},
            {TEXT("Spikes"),{-12472,-6210,3733},{-12291,-6100,3704},44},
            {TEXT("FanRush"),{-12365,-6260,3667},{-12256,-6090,3642},49},
            {TEXT("Sheath"),{-12319,-6195,3636},{-12254,-6078,3616},46},
            {TEXT("BackRush"),{-12243,-5850,3716},{-12284,-6107,3651},51},
            {TEXT("WestRange"),{-17150,-500,3780},{-12500,1100,4300},69},
            {TEXT("SouthRange"),{-15600,-5540,3812},{-12100,-6950,4350},68},
            {TEXT("NorthRange"),{-16306,4670,3833},{-12900,6680,4300},69},
            {TEXT("EastPlain"),{-12740,150,3790},{-16840,-1550,4570},74},
            {TEXT("WestCloud"),{-14920,-5640,3820},{-10400,-6550,5020},56},
            {TEXT("RippleRange"),{-14465,-4000,3725},{-12100,-4100,3665},66},
            {TEXT("LongSky"),{-14790,-1120,3726},{-12130,-1120,3370},51},
            {TEXT("EastWater"),{-10750,-3975,3700},{-13110,-4040,3440},63},
            {TEXT("NorthWater"),{-14380,3980,3770},{-12300,4120,3550},59},
            {TEXT("VeilPool"),{-13230,-6800,3720},{-12200,-7000,3440},53},
            {TEXT("OfferingPool"),{-14650,-1180,3725},{-6530,0,3540},44},
            {TEXT("StagePool"),{-23620,-1050,3700},{-18800,0,3540},76},
            {TEXT("PorchPool"),{-12750,3310,3730},{-12650,6800,3530},76},
            {TEXT("SidePool"),{-13680,-4200,3700},{-16100,-2500,3560},59},
            {TEXT("ReturnPool"),{-21570,1020,3708},{-29300,0,3500},45},
            {TEXT("AmberBole"),{-15372,5000,3720},{-15058,4740,3895},56},
            {TEXT("AutumnBank"),{-13550,3860,3780},{-15058,4740,3960},54},
            {TEXT("SouthFan"),{-10745,-5250,3805},{-9945,-4650,4010},58},
            {TEXT("GateFan"),{-26460,-995,3765},{-27234,-1490,3980},64},
            {TEXT("GoldPool"),{-11150,4130,3733},{-15058,4740,3560},54},
            {TEXT("SouthGold"),{-14210,-4130,3725},{-9945,-4650,3560},52},
            {TEXT("StageGold"),{-23730,875,3714},{-20410,1570,3570},56},
            {TEXT("GateGold"),{-21370,-900,3704},{-27234,-1490,3540},43},
            {TEXT("FanWater"),{-12390,4290,3777},{-15058,4740,3150},47},
            {TEXT("Bead"),{-2421,-2666,146},{-2385,-2636,126},39},
            {TEXT("Rings"),{-2471,-2708,198},{-2377,-2622,125},54},
            {TEXT("Arcade"),{-2496,-2696,188},{-2439,-2780,125},47},
            {TEXT("Path"),{-3210,-2540,325},{-2300,-2595,117},72}
        };
        constexpr int32 QingboCount=15;
        constexpr int32 Reel[]={1,3,5,8,12};
        constexpr int32 Shallows[]={0,8,9,10,11,12,13,14,15,16,17,18,19,20};
        constexpr int32 ShallowsReel[]={8,10,15,16,20};
        constexpr int32 Grove[]={11,12,13,14,15,16,17,18,21,22,23,24};
        constexpr int32 GroveReel[]={12,21,22,15,24};
        constexpr int32 Banks[]={25,26,27,28,29,30,31,32,33,10,11,13,14,24};
        constexpr int32 BanksReel[]={25,28,30,31,32};
        constexpr int32 YiheViews[]={1,34,35,36,2,37,38,39,3,4,0,5,6,7};
        constexpr int32 ChengtingViews[]={1,34,35,36,2,37,38,39,3,4,0,40,41,42,5,6,7};
        constexpr int32 HanfangViews[]={0,47,40,3,8,9,48,49,10,50,20,19,15,18,13,14};
        constexpr int32 HanfangReel[]={0,47,8,48,50};
        constexpr int32 TaitingViews[]={1,34,35,36,2,37,38,39,44,45,3,4,0,40,41,42,5,6,7,46};
        constexpr int32 TaitingReel[]={38,39,44,43,5};
        constexpr int32 ChengtingReel[]={40,4,43,1,5};
        constexpr int32 YiheReel[]={1,34,37,3,5};
        const bool Movie=(Stage%2)==1;
        const bool Yihe=Stage==400 || Stage==401;
        const bool Bankside=Stage==398 || Stage==399;
        const bool Trees=Stage==396 || Stage==397;
        const bool Pools=Stage==394 || Stage==395;
        TConstArrayView<int32> Order;
        const bool Margin=Stage==404 || Stage==405;
        const bool Flowers=Stage==406 || Stage==407;
        constexpr int32 QingjieViews[]={51,52,53,54,55,56,57,58,13,14,18,30,32,33};
        constexpr int32 QingjieReel[]={51,52,55,57,58};
        const bool Stones=Stage==408 || Stage==409;
        constexpr int32 SuhenViews[]={55,59,60,61,62,63,64,65,66,51};
        constexpr int32 SuhenReel[]={55,59,62,63,65};
        const bool Streams=Stage==410 || Stage==411;
        constexpr int32 TaigenViews[]={67,68,69,70,71,72,73,74,75,76,24,18,13,14};
        constexpr int32 TaigenReel[]={67,68,72,73,74};
        const bool Roots=Stage==412 || Stage==413;
        constexpr int32 QingluViews[]={68,67,71,69,70,73,75,76,29,30,32,24,13,14};
        constexpr int32 QingluReel[]={67,68,71,30,32};
        const bool Blades=Stage==414 || Stage==415;
        constexpr int32 QiyeViews[]={77,68,67,71,69,70,73,75,76,29,78,30,32,24,13,14};
        constexpr int32 QiyeReel[]={67,68,77,78,30};
        const bool Litter=Stage==416 || Stage==417;
        const bool AutumnWater=(Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuyingStudy"))) ||
            (Stage==419 && FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuyingReel")));
        constexpr int32 GoldPools[]={131,132,133,134,135,122,123,124,125,126,128,27,28,118,117,120,119,121,18,32,13,14};
        constexpr int32 GoldReel[]={131,132,133,134,135};
        const bool AutumnStudy=(Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuzhiStudy"))) ||
            (Stage==419 && FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuzhiReel")));
        constexpr int32 AutumnViews[]={27,28,127,128,129,130,122,123,124,125,126,113,25,26,13,14,18};
        constexpr int32 AutumnReel[]={27,28,128,129,130};
        const bool GateWater=(Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYanboStudy"))) ||
            (Stage==419 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYanboReel")));
        constexpr int32 GateViews[]={122,123,124,125,126,118,117,120,119,121,18,113,24,32,15,16,17,111,102,79,13,14};
        constexpr int32 GateReel[]={122,123,124,125,126};
        const bool SkyWater=(Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYunboStudy"))) ||
            (Stage==419 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYunboReel")));
        constexpr int32 SkyViews[]={117,118,119,120,121,18,113,24,32,15,16,17,19,20,111,102,105,79,13,14};
        constexpr int32 SkyReel[]={117,118,119,120,121};
        const bool RangeStudy=Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiLanxiuStudy"));
        constexpr int32 RangeViews[]={112,113,114,115,116,18,13,14,79,15,16,17,24,32,111};
        const bool RushStudy=(Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiPuyingStudy"))) ||
            (Stage==419 && FParse::Param(FCommandLine::Get(),TEXT("JinCiPuyingReel")));
        constexpr int32 RushViews[]={102,103,104,105,106,107,32,24,15,16,17,18,19,20,31,13,14,79,80,108,109,110,111};
        constexpr int32 RushReel[]={32,108,109,110,103};
        const bool ShoalStudy=Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiXiliStudy"));
        constexpr int32 ShoalViews[]={102,103,104,105,106,107,32,24,15,16,17,18,19,20,31,13,14,79,80};
        const bool WallStudy=Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYuyuanStudy"));
        constexpr int32 WallViews[]={79,80,81,82,83,84,85,86,32,24,13,14,91,92,93,94,95,96,97,98,99,100,101};
        const bool RoofStudy=Stage==418 && FParse::Param(FCommandLine::Get(),TEXT("JinCiYanyingStudy"));
        constexpr int32 RoofViews[]={79,80,81,82,83,84,85,86,32,24,13,14,91,92,93,94,95};
        constexpr int32 JianboViews[]={79,80,81,82,83,84,85,86,32,24,13,14};
        constexpr int32 JianboReel[]={79,80,81,82,86};
        const bool Theatre=Stage==418 || Stage==419;
        constexpr int32 ShuyingViews[]={25,26,87,88,89,90,29,27,79,80,13,14};
        constexpr int32 CuiyuReel[]={25,26,87,90,89};
        const bool Boughs=Stage==422 || Stage==423;
        constexpr int32 Lip=UE_ARRAY_COUNT(Views)-4;
        constexpr int32 DewViews[]={Lip,Lip+1,Lip+2,Lip+3,1,2,3,4,5,6,7};
        constexpr int32 DewReel[]={Lip,Lip+1,Lip+2,5};
        if (Dilu) Order=Movie ? MakeConstArrayView(DewReel) : MakeConstArrayView(DewViews);
        else if (Boughs) Order=Movie ? MakeConstArrayView(CuiyuReel) : MakeConstArrayView(ShuyingViews);
        else if (AutumnWater) Order=Movie ? MakeConstArrayView(GoldReel) : MakeConstArrayView(GoldPools);
        else if (AutumnStudy) Order=Movie ? MakeConstArrayView(AutumnReel) : MakeConstArrayView(AutumnViews);
        else if (GateWater) Order=Movie ? MakeConstArrayView(GateReel) : MakeConstArrayView(GateViews);
        else if (SkyWater) Order=Movie ? MakeConstArrayView(SkyReel) : MakeConstArrayView(SkyViews);
        else if (RangeStudy) Order=MakeConstArrayView(RangeViews);
        else if (RushStudy) Order=Movie ? MakeConstArrayView(RushReel) : MakeConstArrayView(RushViews);
        else if (ShoalStudy) Order=MakeConstArrayView(ShoalViews);
        else if (WallStudy) Order=MakeConstArrayView(WallViews);
        else if (RoofStudy) Order=MakeConstArrayView(RoofViews);
        else if (Theatre) Order=Movie ? MakeConstArrayView(JianboReel) : MakeConstArrayView(JianboViews);
        else if (Litter) Order=Movie ? MakeConstArrayView(QiyeReel) : MakeConstArrayView(QiyeViews);
        else if (Blades) Order=Movie ? MakeConstArrayView(QingluReel) : MakeConstArrayView(QingluViews);
        else if (Roots) Order=Movie ? MakeConstArrayView(TaigenReel) : MakeConstArrayView(TaigenViews);
        else if (Streams) Order=Movie ? MakeConstArrayView(SuhenReel) : MakeConstArrayView(SuhenViews);
        else if (Stones) Order=Movie ? MakeConstArrayView(QingjieReel) : MakeConstArrayView(QingjieViews);
        else if (Flowers) Order=Movie ? MakeConstArrayView(HanfangReel) : MakeConstArrayView(HanfangViews);
        else if (Margin) Order=Movie ? MakeConstArrayView(TaitingReel) : MakeConstArrayView(TaitingViews);
        else if (Stage==402 || Stage==403) Order=Movie ? MakeConstArrayView(ChengtingReel) : MakeConstArrayView(ChengtingViews);
        else if (Yihe) Order=Movie ? MakeConstArrayView(YiheReel) : MakeConstArrayView(YiheViews);
        else if (Bankside) Order=Movie ? MakeConstArrayView(BanksReel) : MakeConstArrayView(Banks);
        else if (Trees) Order=Movie ? MakeConstArrayView(GroveReel) : MakeConstArrayView(Grove);
        else if (Pools) Order=Movie ? MakeConstArrayView(ShallowsReel) : MakeConstArrayView(Shallows);
        else if (Movie) Order=MakeConstArrayView(Reel);
        const int32 Total=Order.IsEmpty() ? QingboCount : Order.Num();
        const int32 Count=Movie ? 90 : 1;
        const int32 Take=TestInput/(Count+32), Offset=TestInput%(Count+32)-32;
        if (Take==Total)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_QINGBO_END shots=%d"),Count*Take);
            FPlatformMisc::RequestExit(false);
            return;
        }
        const int32 At=Order.IsEmpty() ? Take : Order[Take];
        View V=Views[At];
        if (Stage==419 && FParse::Param(FCommandLine::Get(),TEXT("JinCiSuiyingStudy")))
        {
            if (At==81) V={TEXT("RightGrass"),{-19980,288,3672},{-19918,492,3604},65};
            if (At==86) V={TEXT("LeftGrass"),{-19802,-278,3670},{-19702,-476,3604},65};
        }
        if (Offset==-32)
        {
            if (At==8 || ((Trees || Bankside || Stones || Streams || Roots || Blades || Litter || Theatre || Boughs) && Take==0)) { ReturnToStart(true); OpenApproach(false); }
            auto* PC=CastChecked<APlayerController>(Controller);
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera(V.Eye,V.Target,V.Fov);
        }
        if (At>=5 && At<=7 && (Offset==-32 || (Movie && Offset>=0)))
        {
            const float T=Movie ? FMath::Max(Offset,0)/89.f : (At-5)*.5f;
            Drain=Court::Duration*T;
            Sync();
        }
        if (Offset>=0)
        {
            if (Offset==0 || Offset==Count-1)
                UE_LOG(LogTemp,Display,TEXT("JC_QINGBO_VIEW %s frame=%d tide=%.2f"),V.Label,
                    Offset,WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -999.);
            FString Name;
            if (Dilu)
            {
                Name=Movie ? FString::Printf(TEXT("Dilu/reel/Dilu_%04d.png"),Take*Count+Offset)
                           : FString::Printf(TEXT("Dilu/%s/JinCi_%s.png"),Dew.IsValid() ? TEXT("after") : TEXT("before"),V.Label);
                if (!Movie || Offset==0 || Offset==Count-1)
                    UE_LOG(LogTemp,Display,TEXT("JC_DILU_VIEW %s visible=%d time=%.3f"),V.Label,
                        int(Dew.IsValid() && Dew->IsVisible() && !Dew->bHiddenInGame),GetWorld()->GetTimeSeconds());
            }
            else if (Boughs && Movie)
            {
                Name=FString::Printf(TEXT("Cuiyu/reel/Cuiyu_%04d.png"),Take*Count+Offset);
                // Hold the close-up for wind. Orbit the two bough views in
                // opposite directions, with a wider sweep on the stone path.
                if (At!=26)
                {
                    constexpr double Degrees[]={16.,0.,-21.,17.,-11.};
                    const double T=FMath::SmoothStep(0.,89.,double(Offset));
                    const FVector Eye=V.Target+(V.Eye-V.Target).RotateAngleAxis(Degrees[Take]*T,FVector::UpVector);
                    auto* PC=CastChecked<APlayerController>(Controller);
                    auto* Dolly=CastChecked<ACameraActor>(PC->GetViewTarget());
                    Dolly->SetActorLocationAndRotation(Eye,(V.Target-Eye).Rotation());
                }
            }
            else if (Boughs) Name=FString::Printf(TEXT("Shuying/study/JinCi_%s.png"),V.Label);
            else if (AutumnWater && Movie) Name=FString::Printf(TEXT("Qiuying/reel/Qiuying_%04d.png"),Take*Count+Offset);
            else if (AutumnWater) Name=FString::Printf(TEXT("Qiuying/study/JinCi_%s.png"),V.Label);
            else if (AutumnStudy && Movie) Name=FString::Printf(TEXT("Qiuzhi/reel/Qiuzhi_%04d.png"),Take*Count+Offset);
            else if (AutumnStudy) Name=FString::Printf(TEXT("Qiuzhi/study/JinCi_%s.png"),V.Label);
            else if (GateWater && Movie) Name=FString::Printf(TEXT("Yanbo/reel/Yanbo_%04d.png"),Take*Count+Offset);
            else if (GateWater) Name=FString::Printf(TEXT("Yanbo/study/JinCi_%s.png"),V.Label);
            else if (SkyWater && Movie) Name=FString::Printf(TEXT("Yunbo/reel/Yunbo_%04d.png"),Take*Count+Offset);
            else if (SkyWater) Name=FString::Printf(TEXT("Yunbo/study/JinCi_%s.png"),V.Label);
            else if (RangeStudy) Name=FString::Printf(TEXT("Lanxiu/study/JinCi_%s.png"),V.Label);
            else if (RushStudy && Movie) Name=FString::Printf(TEXT("Puying/reel/Puying_%04d.png"),Take*Count+Offset);
            else if (RushStudy) Name=FString::Printf(TEXT("Puying/study/JinCi_%s.png"),V.Label);
            else if (ShoalStudy) Name=FString::Printf(TEXT("Xili/study/JinCi_%s.png"),V.Label);
            else if (WallStudy) Name=FString::Printf(TEXT("Yuyuan/study/JinCi_%s.png"),V.Label);
            else if (RoofStudy) Name=FString::Printf(TEXT("Yanying/study/JinCi_%s.png"),V.Label);
            else if (Theatre && !Movie)
                Name=FParse::Param(FCommandLine::Get(),TEXT("JinCiYinglingStudy")) ?
                    FString::Printf(TEXT("Yingling/study/JinCi_%s.png"),V.Label) :
                    FString::Printf(TEXT("Jianbo/study/JinCi_%s.png"),V.Label);
            else if (Litter && !Movie) Name=FString::Printf(TEXT("Qiye/study/JinCi_%s.png"),V.Label);
            else if (Blades && !Movie) Name=FString::Printf(TEXT("Qinglu/study/JinCi_%s.png"),V.Label);
            else if (Roots && !Movie) Name=FString::Printf(TEXT("Taigen/study/JinCi_%s.png"),V.Label);
            else if (Roots || Blades || Litter || Theatre)
            {
                Name=Theatre && JinCiGarden::Variant().Yingling ?
                    FString::Printf(TEXT("Yingling/reel/Yingling_%04d.png"),Take*Count+Offset)
                            : Theatre ? FString::Printf(TEXT("Jianbo/reel/Jianbo_%04d.png"),Take*Count+Offset)
                            : Litter ? FString::Printf(TEXT("Qiye/reel/Qiye_%04d.png"),Take*Count+Offset)
                            : Blades ? FString::Printf(TEXT("Qinglu/reel/Qinglu_%04d.png"),Take*Count+Offset)
                            : FString::Printf(TEXT("Taigen/reel/Taigen_%04d.png"),Take*Count+Offset);
                // Fixed close-up separates wind motion from camera movement.
                auto* PC=CastChecked<APlayerController>(Controller);
                auto* Dolly=CastChecked<ACameraActor>(PC->GetViewTarget());
                const FVector D=(V.Target-V.Eye).GetSafeNormal2D();
                const double Span=Theatre ? (At==80 ? 0. : At==82 ? 44. : At==81 ? 83. : 216.) :
                    Litter ? (At==68 ? 0. : At==77 ? 18. : At==67 ? 105. : 36.) : Blades ? (At==68 ? 0. : At==30 ? 22. : At==67 ? 105. : 49.) : (At==68 ? 45. : 104.);
                const FVector Delta=FVector::CrossProduct(FVector::UpVector,D)*Span;
                const FVector Eye=V.Eye+Delta*(FMath::SmoothStep(0.,89.,double(Offset))-.5);
                Dolly->SetActorLocationAndRotation(Eye,(V.Target-Eye).Rotation());
            }
            else if (Streams && !Movie) Name=FString::Printf(TEXT("Suhen/study/JinCi_%s.png"),V.Label);
            else if (Streams)
            {
                Name=FString::Printf(TEXT("Suhen/reel/Suhen_%04d.png"),Take*Count+Offset);
                // Keep the close-up still so reverse advection can be judged against the bank.
                if (At!=62)
                {
                    auto* PC=CastChecked<APlayerController>(Controller);
                    auto* Dolly=CastChecked<ACameraActor>(PC->GetViewTarget());
                    const FVector Delta=At==55 ? FVector(294,0,0) : FVector(0,At==59 ? 68. : 235.,0);
                    Dolly->SetActorLocation(V.Eye+Delta*FMath::SmoothStep(0.,89.,double(Offset)));
                }
            }
            else if (Stones && !Movie) Name=FString::Printf(TEXT("Qingjie/study/JinCi_%s.png"),V.Label);
            else if (Stones)
            {
                Name=FString::Printf(TEXT("Qingjie/reel/Qingjie_%04d.png"),Take*Count+Offset);
                auto* PC=CastChecked<APlayerController>(Controller);
                auto* Dolly=CastChecked<ACameraActor>(PC->GetViewTarget());
                const double Distance=(At==52 ? 82. : 315.)*FMath::SmoothStep(0.,89.,double(Offset));
                Dolly->SetActorLocation(V.Eye+(At==57 ? FVector::RightVector : FVector::ForwardVector)*Distance);
            }
            else if (Flowers && !Movie) Name=FString::Printf(TEXT("Hanfang/study/JinCi_%s.png"),V.Label);
            else if (Flowers) Name=FString::Printf(TEXT("Hanfang/reel/Hanfang_%04d.png"),Take*Count+Offset);
            else if (Stage==403 || Stage==405)
            {
                Name=Margin ? FString::Printf(TEXT("Taiting/reel/Taiting_%04d.png"),Take*Count+Offset)
                            : FString::Printf(TEXT("Chengting/reel/Chengting_%04d.png"),Take*Count+Offset);
                if (At==43 && FarBank.IsValid() && FarLilies.IsValid())
                {
                    auto* PC=CastChecked<APlayerController>(Controller);
                    auto* Dolly=CastChecked<ACameraActor>(PC->GetViewTarget());
                    const double T=FMath::SmoothStep(0.,89.,double(Offset));
                    const FVector Eye=FMath::Lerp(V.Eye,FVector(-2280,-2380,206),T);
                    Dolly->SetActorLocationAndRotation(Eye,(V.Target-Eye).Rotation());
                    UE_LOG(LogTemp,Display,TEXT("JC_CHENGTING_MOVE %d bank=%d pads=%d"),Offset,
                        int(FarBank->IsVisible()),int(FarLilies->IsVisible()));
                }
            }
            else if (Stage==402 || Stage==404)
            {
                Name=Margin ? FString::Printf(TEXT("Taiting/study/JinCi_%s.png"),V.Label)
                            : FString::Printf(TEXT("Chengting/study/JinCi_%s.png"),V.Label);
                UE_LOG(LogTemp,Display,TEXT("JC_CHENGTING_VIEW %s bank=%d pads=%d buried=%d"),V.Label,
                    int(FarBank.IsValid() && FarBank->IsVisible()),int(FarLilies.IsValid() && FarLilies->IsVisible()),
                    int(WaterLilies.IsValid() && WaterLilies->bHiddenInGame));
            }
            else if (Yihe && !Movie) Name=FString::Printf(TEXT("Yihe/study/JinCi_%s.png"),V.Label);
            else if (Yihe) Name=FString::Printf(TEXT("Yihe/reel/Yihe_%04d.png"),Take*Count+Offset);
            else if (Bankside && !Movie) Name=FString::Printf(TEXT("Linting/study/JinCi_%s.png"),V.Label);
            else if (Bankside) Name=FString::Printf(TEXT("Linting/reel/Linting_%04d.png"),Take*Count+Offset);
            else if (Trees && !Movie) Name=FString::Printf(TEXT("Baiyin/study/JinCi_%s.png"),V.Label);
            else if (Trees) Name=FString::Printf(TEXT("Baiyin/reel/Baiyin_%04d.png"),Take*Count+Offset);
            else if (!Movie) Name=FString::Printf(TEXT("JinCi_%s.png"),V.Label);
            else if (Pools) Name=FString::Printf(TEXT("Quanting/reel/Quanting_%04d.png"),Take*Count+Offset);
            else Name=FString::Printf(TEXT("Qingbo/reel/Qingbo_%04d.png"),Take*Count+Offset);
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/Name,false,false);
        }
        ++TestInput;
        return;
    }
    if (Stage==390 || Stage==391)
    {
        const bool Movie=Stage==391;
        const int Count=Movie ? 90 : 1;
        const int Take=TestInput/(Count+30), Offset=TestInput%(Count+30)-30;
        if (Take==(Movie ? 4 : 6))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_TINGYING_END shots=%d"),Take*Count);
            FPlatformMisc::RequestExit(false);
            return;
        }
        struct Detail { const TCHAR* Name; FVector A,B,Target; float Fov; };
        static const Detail Views[]={
            {TEXT("Lily"),{-2540,-2442,179},{-2420,-2358,231},{-2376,-2550,134},51},
            {TEXT("Rushes"),{-2475,-2710,205},{-2265,-2540,222},{-2046,-2950,171},56},
            {TEXT("Glint"),{-2180,-1540,247},{-1580,-1670,261},{-1740,-2890,169},65},
            {TEXT("BankFull"),{-1560,-1850,462},{-1560,-1850,462},{-2090,-2978,20},62}
        };
        static const TCHAR* Names[]={TEXT("BankFull"),TEXT("BankHalf"),TEXT("BankDry")};
        const auto& V=Views[FMath::Min(Take,3)];
        const TCHAR* Label=Take>=3 ? Names[Take-3] : V.Name;
        const double Mix=Movie ? FMath::SmoothStep(0.,89.,double(Offset)) : .5;
        const FVector Eye=FMath::Lerp(V.A,V.B,Mix);
        auto* PC=CastChecked<APlayerController>(Controller);
        if (!TestInput)
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
        if (Offset==-30) ArtCamera(Eye,V.Target,V.Fov);
        else if (Movie)
            if (auto* Camera=Cast<ACameraActor>(PC->GetViewTarget()))
                Camera->SetActorLocationAndRotation(Eye,(V.Target-Eye).Rotation());
        if (Take>=3 && (Offset==-30 || (Movie && Offset>=0)))
        {
            // Sample the real tide curve without changing a player's puzzle progress.
            const float Fraction=Movie ? FMath::Max(Offset,0)/89.f : (Take-3)*.5f;
            Drain=Court::Duration*Fraction;
            Sync();
        }
        if (Offset>=0)
        {
            if (Offset==0 || Offset==Count-1)
                UE_LOG(LogTemp,Display,TEXT("JC_TINGYING_VIEW %s frame=%d tide=%.2f"),
                    Label,Offset,WaterLilies.IsValid() ? WaterLilies->GetComponentLocation().Z : -999.);
            const FString Name=Movie ? FString::Printf(TEXT("Tingying/reel/Tingying_%04d.png"),Take*90+Offset)
                                     : FString::Printf(TEXT("JinCi_%s.png"),Label);
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/Name,false,false);
        }
        ++TestInput;
        return;
    }
    if (Stage==250 || ((Stage==251 || Stage==350 || Stage==351) && TestInput==0))
    {
        if (auto* HUD=CastChecked<APlayerController>(Controller)->GetHUD()) HUD->bShowHUD=false;
        Apply(Progress,PondAction::SouthMechanism);
        Apply(Progress,PondAction::NorthWinch);
        Apply(Progress,PondAction::FinishDrain);
        Drain=Court::Duration;
        Progress.HasWedge=Progress.PillarReady=true;
        Sync();
        if (Stage==250) Stage=129;
        else
        {
            ConfirmHall();
            if (!Hall || !LotusActor)
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL regalia hall"));
                FPlatformMisc::RequestExit(false);
                return;
            }
            SetActorLocation(Lotus::Center+FVector(-935,-707,175),false,nullptr,ETeleportType::TeleportPhysics);
        }
    }
    if (Stage==350 || Stage==351)
    {
        const bool Movie=Stage==351;
        const int Count=Movie ? 90 : 1;
        const int Take=TestInput/(Count+30), Offset=TestInput%(Count+30)-30;
        if (Take==4)
        {
            if (!Boss.Broken || Boss.Clean || Boss.Phase!=2 || Boss.WaterHeight(1)!=110 ||
                Boss.WaterHeight(0)!=60 || !Hall || !Hall->Ready())
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL altar crest"));
            UE_LOG(LogTemp,Display,TEXT("JC_ALTAR_END shots=%d phase=%d tide=%.1f side=%.1f"),
                   Count*4,Boss.Phase,Boss.WaterHeight(0),Boss.WaterHeight(1));
            FPlatformMisc::RequestExit(false);
            return;
        }
        struct Detail { const TCHAR* Name; FVector A,B,Target; float Fov; };
        static const Detail Views[]={
            {TEXT("Niche"),{539,-491,241},{709,301,339},{1440,0,358},79},
            {TEXT("Corbels"),{-499,545,468},{234,648,492},{0,1132,686},65},
            {TEXT("Shutters"),{-852,-372,259},{-221,-581,273},{-599,-1188,433},72},
            {TEXT("Spill"),{-796,43,219},{-482,137,164},{-40,413,114},72}
        };
        static const Detail Terrace[]={
            {TEXT("AltarSteps"),{-1030,46,133},{-686,119,193},{-435,405,46},65},
            {TEXT("Plinth"),{-653,796,161},{-378,869,231},{-330,1141,173},54},
            {TEXT("ScreenLight"),{-1110,450,230},{-648,551,179},{182,1041,268},76},
            {TEXT("SillWave"),{-753,53,222},{-488,224,152},{228,535,91},72}
        };
        const bool TerraceReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiQiguangReel"));
        const auto& V=(TerraceReel || FParse::Param(FCommandLine::Get(),TEXT("JinCiQiguangStudy")))
                      ? Terrace[Take] : Views[Take];
        if (Take==3 && Offset==-30)
        {
            SanctumInput Keys;
            Keys.G=true;
            if (!Boss.Begin(Spirit)) UE_LOG(LogTemp,Error,TEXT("JC_FAIL altar begin"));
            Boss.Step(0.,Keys,Spirit);
            Keys.G=false;
            Keys.Skip=true;
            Boss.Step(0.,Keys,Spirit);
            Boss.Time=Movie ? 5.04 : 7.26;
            // The free camera remains independent of the player on the dry bank.
            SetActorLocation(Lotus::Center+FVector(-1025,-737,176),false,nullptr,ETeleportType::TeleportPhysics);
            LotusActor->Refresh(Boss,Time,2.f);
        }
        const double Mix=Movie ? FMath::SmoothStep(0.,89.,double(Offset)) : .5;
        const FVector Eye=Lotus::Center+FMath::Lerp(V.A,V.B,Mix);
        const FVector Focus=Lotus::Center+V.Target;
        if (Offset==-30) ArtCamera(Eye,Focus,V.Fov);
        else if (Movie)
            if (auto* Camera=Cast<ACameraActor>(CastChecked<APlayerController>(Controller)->GetViewTarget()))
                Camera->SetActorLocationAndRotation(Eye,(Focus-Eye).Rotation());
        if (Offset>=0)
        {
            const FString Name=Movie ? FString::Printf(TEXT("%s/reel/Altar_%04d.png"),
                TerraceReel ? TEXT("Qiguang") :
                FParse::Param(FCommandLine::Get(),TEXT("JinCiZhaoyingReel")) ? TEXT("Zhaoying") : TEXT("Altar"),Take*90+Offset)
                                     : FString::Printf(TEXT("JinCi_%s.png"),V.Name);
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/Name,false,false);
        }
        ++TestInput;
        return;
    }
    if (Stage==251)
    {
        // Each view has 24 lead-in frames. Exercise the actual pillar and
        // wedge commands. Only the approach and time to the next tide skip.
        const int Take=TestInput/114, Offset=TestInput%114-24;
        if (Take==4)
        {
            if (!Boss.Clean || !Boss.Broken || Boss.Phase!=2)
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL regalia progression"));
            UE_LOG(LogTemp,Display,TEXT("JC_REGALIA_REEL frames=360 fps=30 phase=%d used=%d"),Boss.Phase,Boss.UsedMask());
            Stage=252;
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Take==2 && Offset==-24) StartBattle();
        if (Take==2 && Offset==24) PillarKey=true;
        if (Take==3 && Offset==-24) Boss.Time=6.27;
        if (Take==3 && Offset==30) WedgeKey=true;
        struct Cut { FVector Start,End,Target; float Fov; };
        static const Cut Shots[]={
            {{-1112,-209,159},{-935,165,261},{0,0,271},54},
            {{-225,165,413},{-261,-50,435},{-12,0,448},52},
            {{-1154,-267,260},{-1053,-166,275},{0,0,409},65},
            {{-756,442,145},{-815,279,243},{0,0,239},57}
        };
        const auto& View=Shots[Take];
        const double Ease=FMath::SmoothStep(0.,89.,double(Offset));
        const FVector Eye=Lotus::Center+FMath::Lerp(View.Start,View.End,Ease);
        const FVector Focus=Lotus::Center+View.Target;
        if (Offset==-24) ArtCamera(Eye,Focus,View.Fov);
        else if (auto* Camera=Cast<ACameraActor>(CastChecked<APlayerController>(Controller)->GetViewTarget()))
            Camera->SetActorLocationAndRotation(Eye,(Focus-Eye).Rotation());
        if (Offset>=0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("%s/reel/Regalia_%04d.png"),
                    FParse::Param(FCommandLine::Get(),TEXT("JinCiChengyiReel")) ? TEXT("Chengyi") :
                    FParse::Param(FCommandLine::Get(),TEXT("JinCiXuanboReel")) ? TEXT("Xuanbo") :
                    FParse::Param(FCommandLine::Get(),TEXT("JinCiLotusReel")) ? TEXT("Lotus") : TEXT("Regalia"),Take*90+Offset),false,false);
        ++TestInput;
        return;
    }
    if (Stage==230 || ((Stage==240 || Stage==330 || Stage==331) && !TestInput))
    {
        if (auto* HUD=CastChecked<APlayerController>(Controller)->GetHUD()) HUD->bShowHUD=false;
        Apply(Progress,PondAction::SouthMechanism);
        Apply(Progress,PondAction::NorthWinch);
        // The film opens on the very first frame. There is no intervening
        // gameplay tick to finish the drain before entering the gallery.
        Apply(Progress,PondAction::FinishDrain);
        Drain=Court::Duration;
        Sync();
        if (Stage==230) Stage=121;
        else
        {
            Progress.HasWedge=true;
            OpenLoft();
            if (!Gallery || !Gallery->Ready())
            {
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL theatre loft"));
                FPlatformMisc::RequestExit(false);
                return;
            }
        }
    }
    if (Stage==330 || Stage==331)
    {
        // The stills and film use the live gallery, real materials and fall
        // simulation. Only the viewpoint and the third release are scripted.
        const bool Film=Stage==331;
        static const bool Deck=FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyingStudy")) ||
                               FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyingReel"));
        static const bool Loft=Deck || FParse::Param(FCommandLine::Get(),TEXT("JinCiLingguangStudy")) ||
                               FParse::Param(FCommandLine::Get(),TEXT("JinCiLingguangReel"));
        const TCHAR* Series=Deck ? TEXT("LANGYING") : Loft ? TEXT("LINGGUANG") : TEXT("WELL");
        const int Span=Film ? 114 : 60;
        const int Take=TestInput/Span,Offset=TestInput%Span-(Film ? 24 : 48);
        if (Take==4)
        {
            if (!Gallery || !Gallery->Ready()) UE_LOG(LogTemp,Error,TEXT("JC_FAIL well assembly"));
            UE_LOG(LogTemp,Display,TEXT("JC_%s_%s frames=%d fps=30"),Series,Film ? TEXT("REEL") : TEXT("STUDY"),Film ? 360 : 4);
            Stage=332;
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!Loft && Take==3 && Offset==(Film ? -24 : -48)) Crown.Mask=3;
        if (!Loft && Take==3 && Offset==(Film ? 13 : -33)) { Crown.Restore(3,true); WeightTime=0; }
        struct WellShot { FVector From,To,Look; float Fov; const TCHAR* Name; };
        static const WellShot Cameras[]={
            {{-639,-278,356},{-578,203,123},{180,72,-382},85,TEXT("WellHall")},
            {{278,-340,-362},{387,-70,-275},{930,0,-292},57,TEXT("WellBent")},
            {{-590,-334,-766},{-668,216,-738},{770,204,-719},72,TEXT("WellPool")},
            {{-682,210,87},{-724,-154,-249},{46,0,-334},87,TEXT("WellFall")}
        };
        static const WellShot GalleryCameras[]={
            {{182,538,164},{548,667,221},{527,1118,252},68,TEXT("Shutter")},
            {{139,734,293},{362,689,367},{449,985,502},56,TEXT("Capital")},
            {{-388,-378,518},{-291,-456,478},{-139,-214,465},47,TEXT("RailEnd")},
            {{-1150,482,169},{-1070,-282,123},{182,-120,209},72,TEXT("Loft")}
        };
        static const WellShot DeckCameras[]={
            {{-73,712,81},{83,639,68},{141,790,0},62,TEXT("Boards")},
            {{181,337,72},{388,309,26},{305,552,-30},61,TEXT("Edge")},
            {{596,911,87},{449,892,66},{447,1082,43},49,TEXT("LotusFoot")},
            {{-1181,599,102},{-789,809,155},{345,818,116},74,TEXT("Walkway")}
        };
        const auto& Shot=Deck ? DeckCameras[Take] : Loft ? GalleryCameras[Take] : Cameras[Take];
        const double Alpha=Film ? FMath::SmoothStep(0.,89.,double(Offset)) : .5;
        const FVector Center(2900,3950,4600);
        const FVector Eye=Center+FMath::Lerp(Shot.From,Shot.To,Alpha);
        FVector Focus=Center+Shot.Look;
        if (!Loft && Film && Take==3) Focus.Z+=435.-884.*FMath::SmoothStep(16.,70.,double(Offset));
        if (Offset==(Film ? -24 : -48)) ArtCamera(Eye,Focus,Shot.Fov);
        else if (Film)
        {
            if (auto* Camera=Cast<ACameraActor>(CastChecked<APlayerController>(Controller)->GetViewTarget()))
                Camera->SetActorLocationAndRotation(Eye,(Focus-Eye).Rotation());
        }
        if (Film && Offset>=0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("%s_%04d.png"),Deck ? TEXT("Langying/reel/Langying") : Loft ? TEXT("Lingguang/reel/Lingguang") : TEXT("Well/reel/Well"),Take*90+Offset),false,false);
        else if (!Film && Offset==0)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_SHOT name=%s time=%.3f ready=%d"),Series,Shot.Name,WeightTime,Gallery->Ready());
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("JinCi_%s.png"),Shot.Name),false,false);
        }
        ++TestInput;
        return;
    }
    if (Stage==240)
    {
        static const bool Xianyin=FParse::Param(FCommandLine::Get(),TEXT("JinCiXianyinReel"));
        static const bool Qiansi=FParse::Param(FCommandLine::Get(),TEXT("JinCiQiansiReel"));
        static const bool Nuo=FParse::Param(FCommandLine::Get(),TEXT("JinCiNuoReel"));
        const int Take=TestInput/114,Offset=TestInput%114-24;
        auto* Director=CastChecked<APlayerController>(Controller);
        if (Take==4)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_REEL frames=360 fps=30"),Xianyin ? TEXT("XIANYIN") : Qiansi ? TEXT("QIANSI") : Nuo ? TEXT("NUO") : TEXT("THEATRE"));
            Stage=241;
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Take==3 && Offset==-24) Crown.Mask=3;
        if (Take==3 && Offset==56) { Crown.Restore(3,true); WeightTime=0; }
        struct Cut { FVector Start,End,Subject; float Fov; };
        static const Cut Views[]={
            {{1840,3560,4605},{2030,4020,4660},{2890,3950,4820},60},
            {{2710,3570,5100},{2820,3500,5140},{2957,3747,5039},48},
            {{2425,3690,4660},{2365,3990,4610},{2795,3950,4730},46},
            // Stay above the return sigil. Look into the well as the weight drops.
            {{1720,4200,4745},{2040,4030,4880},{2900,3950,4890},73}
        };
        const auto& View=Views[Take];
        const double Move=FMath::SmoothStep(Take==3 ? 34. : 0.,89.,double(Offset));
        const FVector Eye=FMath::Lerp(View.Start,View.End,Move);
        const FVector Focus=View.Subject-FVector::UpVector*(Take==3 ? 295.*FMath::SmoothStep(57.,89.,double(Offset)) : 0.);
        if (Offset==-24) ArtCamera(Eye,Focus,View.Fov);
        else if (auto* Camera=Cast<ACameraActor>(Director->GetViewTarget()))
            Camera->SetActorLocationAndRotation(Eye,(Focus-Eye).Rotation());
        if (Offset>=0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("%s_%04d.png"),Xianyin ? TEXT("Xianyin/reel/Xianyin") : Qiansi ? TEXT("Qiansi/reel/Qiansi") : Nuo ? TEXT("Nuo/reel/Nuo") : TEXT("Theatre/reel/Theatre"),Take*90+Offset),false,false);
        ++TestInput;
        return;
    }
    if (Stage==280)
    {
        static const bool Columns=FParse::Param(FCommandLine::Get(),TEXT("JinCiChiLongReel"));
        const int Take=TestInput/114,Offset=TestInput%114-24;
        auto* Director=CastChecked<APlayerController>(Controller);
        if (Take==4)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_REEL frames=360 fps=30"),Columns ? TEXT("CHILONG") : TEXT("QINIAN"));
            Stage=281;
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TestInput)
            if (auto* HUD=Director->GetHUD()) HUD->bShowHUD=false;
        struct Path { FVector Begin,End,From,To; float Fov; };
        static const Path Views[]={
            {{-1730,-1390,235},{-1280,-665,281},{3370,60,533},{3390,390,588},73},
            {{2880,3270,499},{3080,3530,408},{4580,3612,858},{4560,3670,749},80},
            {{4040,4483,232},{4042,3643,408},{4611,4234,301},{4530,3790,533},63},
            {{3690,3410,577},{3470,2789,858},{4626,3405,753},{4546,3207,1136},70}
        };
        static const Path Row[]={
            {{955,-722,226},{1175,-230,335},{3220,-165,592},{3220,0,552},81},
            {{2740,-445,550},{2800,-175,606},{3112,-345,609},{3101,-327,608},53},
            {{2870,380,323},{2845,440,437},{3161,357,375},{3144,355,470},37},
            {{2620,1010,469},{2690,1352,553},{3136,1240,558},{3124,1251,590},55}
        };
        const auto& Cut=Columns ? Row[Take] : Views[Take];
        const double U=FMath::SmoothStep(0.,89.,double(Offset));
        const FVector Eye=FMath::Lerp(Cut.Begin,Cut.End,U),Subject=FMath::Lerp(Cut.From,Cut.To,U);
        if (Offset==-24) ArtCamera(Eye,Subject,Cut.Fov);
        else if (auto* Camera=Cast<ACameraActor>(Director->GetViewTarget()))
            Camera->SetActorLocationAndRotation(Eye,(Subject-Eye).Rotation());
        if (Offset>=0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("%s_%04d.png"),Columns ? TEXT("ChiLong/reel/ChiLong") : TEXT("QiNian/reel/Qinian"),Take*90+Offset),false,false);
        ++TestInput;
        return;
    }
    if (Stage==220)
    {
        const int Take=TestInput/114,Offset=TestInput%114-24;
        auto* Director=CastChecked<APlayerController>(Controller);
        if (Take==4)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_PORTICO_REEL frames=360 fps=30"));
            Stage=221;
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (!TestInput)
            if (auto* HUD=Director->GetHUD()) HUD->bShowHUD=false;
        if (Take==2 && Offset==-24)
        {
            Apply(Progress,PondAction::SouthMechanism);
            Apply(Progress,PondAction::NorthWinch);
            Drain=Court::Duration;
            Watch.Restore(7);
            Sync();
            GetCharacterMovement()->StopMovementImmediately();
            SetActorLocationAndRotation(FVector(3830,-77,250),FRotator(0,6,0),false,nullptr,ETeleportType::TeleportPhysics);
        }
        struct Cut { FVector Start,End,Subject; float Fov; };
        static const Cut Views[]={
            {{3340,-610,354},{3310,-886,296},{3577,-1160,369},66},
            {{2660,148,317},{2960,-80,453},{3510,0,438},59},
            {{3270,-152,315},{3500,-45,332},{4750,6,366},57},
            {{4120,228,425},{4120,-206,368},{4745,0,382},57}
        };
        const auto& View=Views[Take];
        const FVector Eye=FMath::Lerp(View.Start,View.End,FMath::SmoothStep(0.,89.,double(Offset)));
        if (Offset==-24) ArtCamera(Eye,View.Subject,View.Fov);
        else if (auto* Camera=Cast<ACameraActor>(Director->GetViewTarget()))
            Camera->SetActorLocationAndRotation(Eye,(View.Subject-Eye).Rotation());
        if (Offset>=0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Portico/reel/Portico_%04d.png"),Take*90+Offset),false,false);
        ++TestInput;
        return;
    }
    if (Stage==190)
    {
        static const bool MingcheReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiMingcheReel"));
        static const bool YanqingReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiYanqingReel"));
        static const bool ZhaolinReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhaolinReel"));
        static const bool QinghengReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiQinghengReel"));
        static const bool LingxiaoReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiLingxiaoReel"));
        static const bool HuaijinReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiHuaijinReel"));
        static const bool LangyuReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiLangyuReel"));
        static const bool JiyueReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiJiyueReel"));
        static const bool HengReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiHengReel"));
        static const bool LanReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiLanReel"));
        static const bool YunReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiYunReel"));
        static const bool JadeReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiJadeReel"));
        // Camera-only orbit. The normal simulation supplies idle breathing,
        // involuntary blinks, hand gestures and their facial responses.
        const int Take=TestInput/114;
        const int Offset=TestInput%114-24;
        auto* Director=CastChecked<APlayerController>(Controller);
        if (Take==4)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_REEL frames=360 fps=30"),
                MingcheReel ? TEXT("MINGCHE") : YanqingReel ? TEXT("YANQING") : ZhaolinReel ? TEXT("ZHAOLIN") : QinghengReel ? TEXT("QINGHENG") : LingxiaoReel ? TEXT("LINGXIAO") : HuaijinReel ? TEXT("HUAIJIN") : LangyuReel ? TEXT("LANGYU") : JiyueReel ? TEXT("JIYUE") : HengReel ? TEXT("HENG") : LanReel ? TEXT("LAN") :
                YunReel ? TEXT("YUN") : JadeReel ? TEXT("JADE") : TEXT("HERON"));
            Stage=191;
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (TestInput==0)
        {
            if (auto* HUD=Director->GetHUD()) HUD->bShowHUD=false;
            SetActorRotation(FRotator(0,-160,0));
        }
        if (Take==2 && Offset==18) BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        if (Take==2 && Offset==57) BeginMotion(MoveKind::Echo,FVector::ZeroVector);
        const double Alpha=FMath::SmoothStep(0.,89.,double(Offset));
        struct Cut { double From,To,StartZ,EndZ,Radius,Fov,Raise,Along; };
        static constexpr Cut Study[]={
            {-27.,8.,70.,70.,181.,17.,1.,0.},
            {103.,38.,70.,71.,188.,28.,5.,0.},
            {48.,22.,46.,49.,216.,47.,8.,20.},
            {-52.,-11.,58.,65.,196.,34.,-4.,0.}
        };
        static constexpr Cut Portrait[]={
            {-25.,12.,69.4,69.2,181.,16.1,1.,0.},
            {99.,39.,71.,70.,189.,29.,4.,0.},
            {46.,21.,44.,47.,216.,48.,9.,19.},
            {-55.,-9.,53.,60.,202.,37.,-4.,0.}
        };
        static constexpr Cut LanPortrait[]={
            {-27.,13.,69.,69.,179.,15.35,1.,0.},
            {96.,38.,70.,72.,188.,27.,3.,0.},
            {42.,22.,45.,51.,213.,47.,8.,19.},
            {-49.,-11.,56.,61.,193.,34.,-3.,0.}
        };
        const Cut& Lens=(LanReel || HengReel || JiyueReel || LangyuReel || HuaijinReel || LingxiaoReel || QinghengReel || ZhaolinReel || YanqingReel || MingcheReel) ? LanPortrait[Take] :
            (JadeReel || YunReel) ? Portrait[Take] : Study[Take];
        const FVector Focus=GetActorLocation()+FVector(0,0,FMath::Lerp(Lens.StartZ,Lens.EndZ,Alpha))+
            GetActorForwardVector()*Lens.Along;
        const FVector Eye=Focus+FVector(0,0,Lens.Raise)+GetActorForwardVector().RotateAngleAxis(
            FMath::Lerp(Lens.From,Lens.To,Alpha),FVector::UpVector)*Lens.Radius;
        if (Offset==-24) ArtCamera(Eye,Focus,Lens.Fov);
        else if (auto* LensActor=Cast<ACameraActor>(Director->GetViewTarget()))
            LensActor->SetActorLocationAndRotation(Eye,(Focus-Eye).Rotation());
        if (Offset>=0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("%s_%04d.png"),MingcheReel ? TEXT("Mingche/reel/Mingche") :
                                     YanqingReel ? TEXT("Yanqing/reel/Yanqing") :
                                     ZhaolinReel ? TEXT("Zhaolin/reel/Zhaolin") :
                    QinghengReel ? TEXT("Qingheng/reel/Qingheng") :
                    LingxiaoReel ? TEXT("Lingxiao/reel/Lingxiao") :
                    HuaijinReel ? TEXT("Huaijin/reel/Huaijin") :
                    LangyuReel ? TEXT("Langyu/reel/Langyu") :
                    JiyueReel ? TEXT("Jiyue/reel/Jiyue") :
                    HengReel ? TEXT("Heng/reel/Heng") :
                    LanReel ? TEXT("Lan/reel/Lan") :
                    YunReel ? TEXT("Yun/reel/Yun") :
                    JadeReel ? TEXT("Jade/reel/Jade") : TEXT("Heron/reel/Heron"),Take*90+Offset),false,false);
        ++TestInput;
        return;
    }
    if (Stage==370)
    {
        const int Take=TestInput/41;
        const int Frame=TestInput%41;
        if (Take==5)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_TARN_END shots=5"));
            Stage=371;
            FPlatformMisc::RequestExit(false);
            return;
        }
        const auto O=Palace::Third;
        if (!Frame)
        {
            if (Take<3) ArtCamera(O+FVector(247,935,484),O+FVector(917,413,175),72);
            else if (Take==3) ArtCamera(O+FVector(1300,-535,257),O+FVector(1700,-756,236),57);
            else ArtCamera(O+FVector(-321,62,267),O+FVector(13,548,247),70);
        }
        else if (Frame==40)
        {
            const TCHAR* Names[]={TEXT("High"),TEXT("Ebb"),TEXT("Silt"),TEXT("Pier"),TEXT("Stair")};
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("JinCi_Tarn%s.png"),Names[Take]),false,false);
        }
        ++TestInput;
        return;
    }
    if (Stage==171)
    {
        static const bool TarnReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiTarnReel"));
        static const bool FutanReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiFutanReel"));
        static const bool HanguangReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiHanguangReel"));
        static const bool ChenyuanReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiChenyuanReel"));
        static const bool DeepReel=FParse::Param(FCommandLine::Get(),TEXT("JinCiDeepReel"));
        static const bool Abyss=FParse::Param(FCommandLine::Get(),TEXT("JinCiAbyssReel"));
        // Warm each cut for 24 frames before collecting its 90-frame take.
        const int Take=TestInput/114;
        const int Offset=TestInput%114-24;
        if (Take==4)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_%s_REEL frames=360 fps=30"),
                FutanReel ? TEXT("FUTAN") :
                HanguangReel ? TEXT("HANGUANG") : ChenyuanReel ? TEXT("CHENYUAN") :
                TarnReel ? TEXT("TARN") : DeepReel ? TEXT("DEEP") : Abyss ? TEXT("ABYSS") : TEXT("MIRE"));
            Stage=172;
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Offset==-24)
        {
            const auto O=Palace::Third;
            switch (Take)
            {
            case 0: ArtCamera(O+FVector(666,292,493),O+FVector(18,-33,268),58); break;
            case 1: ArtCamera(O+FVector(274,341,596),O+FVector(13,-3,118),59); break;
            case 2: ArtCamera(O+FVector(575,434,342),O+FVector(2,-6,91),50); break;
            case 3: ArtCamera(O+FVector(446,-47,117),O+FVector(146,-82,56),49); break;
            }
        }
        if (Offset>=0)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("%s_%04d.png"),
                    FutanReel ? TEXT("Futan/reel/Futan") :
                    HanguangReel ? TEXT("Hanguang/reel/Hanguang") : ChenyuanReel ? TEXT("Chenyuan/reel/Chenyuan") :
                    TarnReel ? TEXT("Tarn/reel/Tarn") : DeepReel ? TEXT("Deep/reel/Deep") :
                    Abyss ? TEXT("Abyss/reel/Abyss") : TEXT("Mire/reel/Mire"),Take*90+Offset),false,false);
        ++TestInput;
        return;
    }
#endif
    StageTime+=Dt;
    // Include the cast within one idle slot. Two full breathing periods
    // elapse before the original eye-level portraits.
    const float Wait=Stage==219 ? .10f : Stage==134 ? .45f : Stage==94 ? 1.32f : Stage==95 ? .19f : Stage==128 ? .68f : Stage==120 ? .9f : Stage==0 ? 6.f : Stage==5 ? 2.6f : Stage==31 ? .33f : Stage==32 ? 1.f : Stage==9 ? .93f : (Stage==10 || Stage==26) ? .19f : 1.5f;
    if (StageTime<Wait) return;
#if WITH_EDITOR && PLATFORM_MAC
    // Uncooked proof runs can reach the first view of a new area
    // before the reveal materials are ready. Keep the camera still while
    // UE processes queued work. The image checks also run on timeout.
    if ((Stage==0 || Stage==20 || Stage==36) && FParse::Param(FCommandLine::Get(),TEXT("JinCiProof")))
    {
        if (StageTime<8.f) return;
        const int32 Pending=FAssetCompilingManager::Get().GetNumRemainingAssets();
        const bool Shaders=GShaderCompilingManager && GShaderCompilingManager->IsCompiling();
        if ((Pending>0 || Shaders) && StageTime<120.f) return;
        UE_LOG(LogTemp,Display,TEXT("JC_PROOF_VIEW stage=%d wait=%.2f pending=%d shaders=%d"),
            int(Stage),StageTime,Pending,int(Shaders));
    }
#endif
    StageTime=0;
    auto Shot=[](FString Name) {
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/Name+TEXT(".png"),false,false);
    };
    auto* PC=CastChecked<APlayerController>(Controller);
    auto Place=[&](FVector Location,double Yaw,double Pitch)
    {
        GetCharacterMovement()->StopMovementImmediately();
        SetActorLocationAndRotation(Location,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetViewTarget(this);
        PC->SetControlRotation(FRotator(Pitch,Yaw,0));
    };
    switch(Stage++)
    {
    case 0: Shot(TEXT("JinCi_Start")); break;
    case 1:
        for (TActorIterator<AActor> It(GetWorld());It;++It)
            if (It->IsA<ACameraActor>() && It->GetActorLocation().Z<4000)
                PC->SetViewTarget(*It);
        break;
    case 2: Shot(TEXT("JinCi_High")); break;
    case 3: Apply(Progress,PondAction::SouthMechanism); Apply(Progress,PondAction::NorthWinch); break;
    case 4: break;
    case 5: Shot(TEXT("JinCi_Low")); break;
    case 6:
        for (TActorIterator<AActor> It(GetWorld());It;++It)
            if (It->IsA<ACameraActor>() && It->GetActorLocation().Z>4000)
                PC->SetViewTarget(*It);
        break;
    case 7: Shot(TEXT("JinCi_Overview")); break;
    case 8:
        ReturnToStart(true);
        Apply(Progress,PondAction::SouthMechanism);
        Sync();
        Place({300,3210,1000},90,-15);
        Locked=0;
        break;
    case 9: Shot(TEXT("JinCi_Wardens")); BeginMotion(MoveKind::Seal,FVector::ZeroVector); break;
    case 10: Shot(TEXT("JinCi_Seal")); break;
    case 11:
        Bells[0].Clean(100); Bells[1].Clean(100);
        Apply(Progress,PondAction::NorthWinch); Drain=Court::Duration;
        Place({-377,-5165,-606},152,-13);
        break;
    case 12: Shot(TEXT("JinCi_Shrine")); break;
    case 13:
        for (int Id : {0,1,1,2,2,3,3,3}) Puzzle.Turn(Id);
        Place(Palace::Second+FVector(0,-943,114),-90,-16);
        Measuring=true;
        Pour(1); Pour(5); CupMenu.Hint(Puzzle);
        break;
    case 14: Shot(TEXT("JinCi_Cups")); break;
    case 15:
        Measuring=false;
        CupMenu={};
        Place({0,0,100},0,-9);
        break;
    case 16: Shot(TEXT("JinCi_Bridge")); break;
    case 17: Place(Palace::Second+FVector(0,440,288),-90,-23); break;
    case 18: Shot(TEXT("JinCi_Gallery")); break;
    case 19:
        Place(Palace::Third+FVector(772,1040,366),-120,-20);
        break;
    case 20: Shot(TEXT("JinCi_Cistern")); break;
    case 21:
        Place(Palace::Third+FVector(1220,733,363),-90,-12);
        break;
    case 22: Shot(TEXT("JinCi_Wheel")); break;
    case 23:
        Below.Level=2;
        Below.Foes[5].X=Below.Foes[5].Y=0;
        Below.Foes[5].Yaw=125;
        Below.Foes[5].Warning=0;
        Below.Foes[5].Recover=4.5;
        Place(Palace::Third+FVector(-310,223,94),-43,-16);
        break;
    case 24: Shot(TEXT("JinCi_Newt")); break;
    case 25:
        BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        break;
    case 26: Shot(TEXT("JinCi_Spell")); break;
    case 27:
        Below.Foes[5].Mist=0;
        Place(Palace::Third+FVector(-117,-381,95),-51,-16);
        break;
    case 28: Shot(TEXT("JinCi_Reward")); break;
    case 29: Progress.HasWedge=Equipped=Cloak=true; OpenLoft(); PC->SetControlRotation(FRotator(-3,0,0)); break;
    case 30:
    {
        const auto* Camera=FindComponentByClass<UCameraComponent>();
        const double ViewX=Camera ? Camera->GetComponentLocation().X : 0.;
        UE_LOG(LogTemp,Display,TEXT("JC_LOFT_VIEW eye_x=%.2f player_x=%.2f"),ViewX,GetActorLocation().X);
        Shot(TEXT("JinCi_Rafters"));
        break;
    }
    case 31: Place({2490,4610,4695},26,-15); break;
    case 32: Shot(TEXT("JinCi_Rain")); break;
    case 33: Place({2060,3950,4695},0,2); break;
    case 34: Shot(TEXT("JinCi_Puppet")); break;
    case 35:
        CloseLoft();
        Progress.HasWedge=Progress.PillarReady=true;
        ConfirmHall();
        break;
    case 36: Shot(TEXT("JinCi_Hall")); break;
    case 37:
        StartBattle();
        Place(Lotus::Center+FVector(-398,0,95),0,-4);
        break;
    case 38: Shot(TEXT("JinCi_Lotus")); break;
    case 39: PillarKey=true; break;
    case 40: SkipFilm=true; break;
    case 41:
        Place(Lotus::Center+FVector(-374,-205,95),24,-4);
        if (!CanSee(13,1450))
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL lotus lock"));
            FPlatformMisc::RequestExit(false);
            break;
        }
        Locked=13;
        PC->SetControlRotation(LockView(GetActorLocation(),FocusPoint(13)-GetActorLocation(),true));
        UE_LOG(LogTemp,Display,TEXT("JC_LOCK_LOTUS id=%d pitch=%.2f"),Locked,PC->GetControlRotation().Pitch);
        break;
    case 42: Shot(TEXT("JinCi_Bloom")); break;
    case 43:
        Locked=-1;
        Place(Lotus::Center+FVector(-455,-573,175),48,-16);
        break;
    case 44:
        if (Boss.Time<8.1) { Stage--; break; }
        Shot(TEXT("JinCi_Tide"));
        break;
    case 45: WedgeKey=true; break;
    case 46: Shot(TEXT("JinCi_Clear")); break;
    case 47:
        CloseHall();
        Boss=Sanctum{};
        Spirit={};
        Sluice=true;
        Crown.Restore(0,true);
        Place({640,50,100},0,-12);
        break;
    case 48: Shot(TEXT("JinCi_Cloak")); break;
    case 49:
        Place({2860,-20,100},0,-5);
        break;
    case 50: Shot(TEXT("JinCi_Gate")); break;
    case 51: Place({3130,610,249},-76,-16); break;
    case 52: Shot(TEXT("JinCi_Sluice")); Stage=215; break;
    case 215:
        Watch.Restore(7);
        Place({3965,-115,250},8,1);
        break;
    case 216: Shot(TEXT("JinCi_Portico")); break;
    case 217: Place({4542,0,286},0,6); break;
    case 218: Shot(TEXT("JinCi_Offering")); Stage=53; break;
    case 53: ReturnToStart(true); OpenApproach(false); break;
    case 54: Shot(TEXT("JinCi_Mountain")); break;
    case 55: Place({-20450,0,3695},0,1); break;
    case 56: Shot(TEXT("JinCi_WaterStage")); break;
    case 57:
        Place({-20110,-68,3695},12,-9);
        Locked=23;
        // Let the lesson observe lock-on before the strike. Under load
        // the first combat update can already include the seal impact.
        Stage=219;
        break;
    case 219:
        Stage=58;
        BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        break;
    case 58: Shot(TEXT("JinCi_Paper")); break;
    case 59: Place({-16100,4900,3695},47,-9); break;
    case 60: Shot(TEXT("JinCi_NorthGarden")); break;
    case 61: Place({-16100,-4900,3695},-46,-10); break;
    case 62: Shot(TEXT("JinCi_SouthGarden")); break;
    case 63: Place({-28390,-286,3695},-32,-16); break;
    case 64: Shot(TEXT("JinCi_Rubbing")); break;
    case 65: Intro.Note(0); Intro.Note(1); ShowPages=Reading=true; break;
    case 66: Shot(TEXT("JinCi_Notes")); break;
    case 67:
        Reading=ShowPages=false;
        Place({-30400,0,3695},0,-5);
        // Synthetic UI fixtures. Proof mode never opens the player's saves.
        ContinueMenu=true; MessageFor=0;
        Cards[0].Valid=Cards[0].Manual=true;
        Cards[0].Place=TEXT("引泉回廊"); Cards[0].Pages=4;
        Cards[0].ManualDetail=TEXT("水镜台    2 / 6    2026.12.14  10:27");
        Cards[0].Elapsed=TEXT("00:32:45"); Cards[0].Date=TEXT("2026.12.14  10:52");
        Cards[1].Valid=Cards[1].Clear=true;
        Cards[1].Place=TEXT("献殿"); Cards[1].Pages=6;
        Cards[1].Elapsed=TEXT("01:08:12"); Cards[1].Date=TEXT("2026.12.12  17:09");
        break;
    case 68: Shot(TEXT("JinCi_Journeys")); break;
    case 69: AskRestart=true; Cursor=1; break;
    case 70: Shot(TEXT("JinCi_Replace")); break;
    case 71: AskRestart=false; Pad.UsingPad=true; break;
    case 72: Shot(TEXT("JinCi_Controller")); break;
    case 73: ContinueMenu=false; SetIntermission(true); PauseItem=5; break;
    case 74: Shot(TEXT("JinCi_Pause")); break;
    case 75:
        SetIntermission(false);
        Place({-20140,-94,3695},13,-8);
        Locked=23; Intro.Lessons=1; Intro.Warning=0;
        BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        break;
    case 76: Shot(TEXT("JinCi_ControllerLesson")); break;
    case 77:
        ReturnToStart(true);
        Apply(Progress,PondAction::SouthMechanism);
        Sync();
        Place({300,2700,1000},90,-10);
        break;
    case 78: Shot(TEXT("JinCi_BellGuide")); break;
#if !UE_BUILD_SHIPPING
    // Independent, HUD-free references for the actual animated meshes. The
    // normal proof route and its spring arm keep their original framing.
    case 170:
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
        Apply(Progress,PondAction::SouthMechanism);
        Apply(Progress,PondAction::NorthWinch);
        Drain=Court::Duration;
        Sync();
        Below.Level=2;
        Below.Foes[5].Recover=60;
        Place(Palace::Third+FVector(0,1140,364),-90,-5);
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiTarnStudy"))) Stage=370;
        break;
    case 81:
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiHeroAlbum")))
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            Stage=380;
            break;
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiColumnsStudy")))
        {
            Sync();
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            Stage=300;
            break;
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiAbyssStudy")))
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            Apply(Progress,PondAction::SouthMechanism);
            Stage=111;
            break;
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiJadeStudy")))
        {
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            SetActorRotation(FRotator(0,-160,0));
            Stage=92;
            break;
        }
        Sync();
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
        ArtCamera({-2280,-1120,443},{3440,0,666},72);
        break;
    case 82: Shot(TEXT("JinCi_Reflection")); break;
    case 83: ArtCamera({-2500,-2240,232},{-2060,-2933,162},65); break;
    case 84: Shot(TEXT("JinCi_Reeds")); Stage=270; break;
    case 270: ArtCamera({2890,3490,433},{4600,3620,815},85); break;
    case 271: Shot(TEXT("JinCi_Qinian")); break;
    case 272: ArtCamera({4055,3648,473},{4558,3915,515},60); break;
    case 273: Shot(TEXT("JinCi_Furrow")); break;
    case 274: ArtCamera({4099,4481,277},{4635,4260,228},67); break;
    case 275: Shot(TEXT("JinCi_Buttress")); break;
    case 276: ArtCamera({3350,3842,800},{4590,4153,1009},61); break;
    case 277:
        Shot(TEXT("JinCi_Needles"));
        Stage=FParse::Param(FCommandLine::Get(),TEXT("JinCiQinianStudy")) ? 278 : 300;
        break;
    case 300: ArtCamera({882,0,309},{3214,0,537},91); break;
    case 301: Shot(TEXT("JinCi_ChiGate")); break;
    case 302: ArtCamera({2743,-284,605},{3114,-331,606},51); break;
    case 303: Shot(TEXT("JinCi_ChiHead")); break;
    case 304: ArtCamera({2946,-545,564},{3110,-341,616},72); break;
    case 305: Shot(TEXT("JinCi_ChiFang")); break;
    case 306: ArtCamera({2845,435,422},{3140,365,460},31); break;
    case 307: Shot(TEXT("JinCi_ChiClaw")); break;
    case 308: ArtCamera({2734,1378,563},{3144,1742,588},47); break;
    case 309: Shot(TEXT("JinCi_ChiOuter")); break;
    case 310: ArtCamera({2670,1260,505},{3140,1264,587},54); break;
    case 311:
        Shot(TEXT("JinCi_ChiReach"));
        Stage=FParse::Param(FCommandLine::Get(),TEXT("JinCiColumnsStudy")) ? 312 : 201;
        break;
    // The same axial view records the plank doors before and after draining.
    case 201: ArtCamera({2410,-185,316},{3620,16,436},63); break;
    case 202: case 206:
        if (Knockers.IsValid() && Votive.IsValid() && Backcloth.IsValid())
            UE_LOG(LogTemp,Display,TEXT("JC_DOOR pulls=%d lotus=%d cloth=%d"),
                int(!Knockers->GetOwner()->IsHidden() && Knockers->IsVisible()),
                int(!Votive->bHiddenInGame && Votive->IsVisible()),int(!Backcloth->bHiddenInGame && Backcloth->IsVisible()));
        Shot(Stage==203 ? TEXT("JinCi_Shut") : TEXT("JinCi_Ajar"));
        break;
    case 203: ArtCamera({3320,-695,328},{3580,-1060,395},69); break;
    case 204: Shot(TEXT("JinCi_Mullions")); Stage=85; break;
    case 85:
        Apply(Progress,PondAction::SouthMechanism);
        Apply(Progress,PondAction::NorthWinch);
        Drain=Court::Duration;
        Sync();
        ArtCamera({-2280,-1120,443},{3440,0,666},72);
        break;
    case 86: Shot(TEXT("JinCi_Crossing")); break;
    case 87: ArtCamera({-896,-131,151},{-222,-295,54},68); break;
    case 88: Shot(TEXT("JinCi_Lattice")); break;
    case 89: ArtCamera({-785,-1036,-383},{-94,-89,-325},68); break;
    case 90: Shot(TEXT("JinCi_Corbel")); Stage=205; break;
    case 205: ArtCamera({2410,-185,316},{3620,16,436},63); break;
    case 207: ArtCamera({2780,-183,146},{3213,42,137},71); break;
    case 208: Shot(TEXT("JinCi_Treads")); break;
    case 209: ArtCamera({3580,0,315},{4740,0,396},53); break;
    case 210: Shot(TEXT("JinCi_Dais")); break;
    case 211: ArtCamera({4240,222,412},{4730,15,374},51); break;
    case 212: Shot(TEXT("JinCi_Votive")); break;
    case 213:
        Watch.Restore(7);
        ArtCamera({2410,-185,316},{3620,16,436},63);
        break;
    case 214: Shot(TEXT("JinCi_Passage")); Stage=91; break;
    case 91:
        // The capture request is consumed after Pose(). Keep the cleared
        // mask until the following stage or the sentry returns in the shot.
        UE_LOG(LogTemp,Display,TEXT("JC_DOOR_CLEAR mask=%d"),Watch.Mask());
        Watch.Restore(0);
        Progress={};
        Drain=0;
        Sync();
        SetActorRotation(FRotator(0,-160,0));
        break;
    case 92:
    {
        const FVector Focus=GetActorLocation()+GetActorRightVector()*30.+FVector(0,0,-10.);
        ArtCamera(Focus+GetActorRightVector()*116.+GetActorForwardVector()*49.,Focus,29);
        break;
    }
    case 93: Shot(TEXT("JinCi_Glove")); break;
    case 94:
    {
        BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        const FVector Focus=GetActorLocation()+GetActorForwardVector()*24.+FVector(0,0,49.);
        ArtCamera(Focus+GetActorRightVector()*164.+GetActorForwardVector()*165.,Focus,44);
        break;
    }
    case 95:
        UE_LOG(LogTemp,Display,TEXT("JC_ART_CAST phase=%.4f"),Spirit.Phase(MoveKind::Seal));
        Shot(TEXT("JinCi_Invocation"));
        break;
    // Eye-level lenses along the actor's axes, without perspective tilt.
    case 96:
    {
        Visual.StudyExpression(0,.08f);
        SetActorRotation(FRotator(0,-160,0));
        const FVector Focus=GetActorLocation()+FVector(0,0,70);
        ArtCamera(Focus+GetActorForwardVector()*183.,Focus,17);
        break;
    }
    case 97: Shot(TEXT("JinCi_Gaze")); break;
    case 98:
    {
        const FVector Focus=GetActorLocation()+FVector(0,0,70);
        ArtCamera(Focus+GetActorRightVector()*183.,Focus,17);
        break;
    }
    case 99: Shot(TEXT("JinCi_Profile")); break;
    case 100: break;
    case 101: ArtCamera(GetActorLocation()+FVector(-216,-38,67),GetActorLocation()+FVector(0,0,61),35); break;
    case 102: Shot(TEXT("JinCi_Face")); break;
    case 103: ArtCamera(GetActorLocation()+FVector(-403,-148,12),GetActorLocation(),45); break;
    case 104: Shot(TEXT("JinCi_Costume")); break;
    case 105: ArtCamera(GetActorLocation()+FVector(-106,-183,65),GetActorLocation()+FVector(0,0,61),36); break;
    case 106: Shot(TEXT("JinCi_ThreeQuarter")); break;
    case 107: ArtCamera(GetActorLocation()+FVector(212,-48,71),GetActorLocation()+FVector(0,0,43),49); break;
    case 108: Shot(TEXT("JinCi_Ponytail")); Stage=181; break;
    case 181:
    case 183:
    case 185:
    {
        const int Index=(Stage-182)/2;
        const float Shut=Index==1 ? 1.f : 0.f;
        const float Intent=Index==2 ? 1.f : .08f;
        Visual.StudyExpression(Shut,Intent);
        const FVector Focus=GetActorLocation()+FVector(0,0,69.);
        ArtCamera(Focus+GetActorForwardVector()*155.+GetActorRightVector()*43.,Focus,13.5);
        UE_LOG(LogTemp,Display,TEXT("JC_HERON_VIEW blink=%.2f resolve=%.2f"),Shut,Intent);
        break;
    }
    case 182: Shot(TEXT("JinCi_HeronRest")); break;
    case 184: Shot(TEXT("JinCi_HeronBlink")); break;
    case 186: Shot(TEXT("JinCi_HeronFocus")); break;
    case 187:
    {
        Visual.StudyExpression(-1,-1);
        const FVector Focus=GetActorLocation()+FVector(0,0,33.);
        ArtCamera(Focus+GetActorForwardVector()*150.-GetActorRightVector()*62.+FVector(0,0,11),Focus,34);
        break;
    }
    case 188: Shot(TEXT("JinCi_HeronSilk")); Stage=109; break;
    // Three square plates keep the entire coronet and both collar seams
    // in view. Focus on the upper face rather than the courtyard behind it.
    case 380:
    case 382:
    case 384:
    {
        struct FPlate { double Yaw, X, Y, Z, Target; float Fov, Intent; };
        static constexpr FPlate Album[]={
            {-155.,-207.,-52.,65.,66.,30.8f,.14f},
            {-130.,-228.,-18.,63.,66.,30.f,.35f},
            {-157.,-131.,-203.,59.,56.,38.2f,.58f}};
        const auto& Frame=Album[(Stage-381)/2];
        SetActorRotation(FRotator(0,Frame.Yaw,0));
        Visual.StudyExpression(0,Frame.Intent);
        const FVector Eye=GetActorLocation()+FVector(Frame.X,Frame.Y,Frame.Z);
        const FVector Aim=GetActorLocation()+FVector(0,0,Frame.Target);
        const FVector Brow=GetActorLocation()+GetActorForwardVector()*8.+FVector(0,0,68.);
        ArtCamera(Eye,Aim,Frame.Fov);
        if (auto* Camera=Cast<ACameraActor>(PC->GetViewTarget()))
        {
            auto& Settings=Camera->GetCameraComponent()->PostProcessSettings;
            Settings.bOverride_DepthOfFieldFocalDistance=true;
            Settings.bOverride_DepthOfFieldFstop=true;
            Settings.bOverride_DepthOfFieldSensorWidth=true;
            Settings.DepthOfFieldFocalDistance=FVector::DotProduct(Brow-Eye,(Aim-Eye).GetSafeNormal());
            Settings.DepthOfFieldFstop=4.5f;
            Settings.DepthOfFieldSensorWidth=36.f;
        }
        break;
    }
    case 381: Shot(TEXT("JinCi_HeroBrow")); break;
    case 383: Shot(TEXT("JinCi_HeroTurn")); break;
    case 385: Shot(TEXT("JinCi_HeroCoat")); break;
    case 386:
        UE_LOG(LogTemp,Display,TEXT("JC_HERO_ALBUM shots=3"));
        FPlatformMisc::RequestExit(false);
        return;
    case 109:
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiJadeStudy")))
        {
            FPlatformMisc::RequestExit(false);
            return;
        }
        Apply(Progress,PondAction::SouthMechanism);
        Sync();
        ArtCamera(Court::Guardian[0]+FVector(117,-400,141),Court::Guardian[0]+FVector(0,0,119),45);
        break;
    case 110: Shot(TEXT("JinCi_Bronze")); break;
    case 111:
        Apply(Progress,PondAction::NorthWinch);
        Drain=Court::Duration;
        Sync();
        Below.Level=2;
        Below.Foes[5].X=Below.Foes[5].Y=0;
        Below.Foes[5].Yaw=-35;
        Below.Foes[5].Warning=0;
        Below.Foes[5].Recover=12;
        Place(Palace::Third+FVector(-680,238,94),0,0);
        ArtCamera(Palace::Third+FVector(566,420,205),Palace::Third+FVector(0,0,56),49);
        break;
    case 112: Shot(TEXT("JinCi_NewtProfile")); break;
    case 113:
        ArtCamera(Palace::Third+FVector(405,18,94),Palace::Third+FVector(138,-82,57),46);
        break;
    case 114:
        Shot(TEXT("JinCi_NewtHead"));
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiAbyssStudy"))) Stage=119;
        break;
    case 115:
        ConfirmHall();
        if (!Hall) { UE_LOG(LogTemp,Error,TEXT("JC_FAIL portrait hall")); FPlatformMisc::RequestExit(false); break; }
        Place(Lotus::Center+FVector(-540,451,175),0,0);
        ArtCamera(Lotus::Center+FVector(-755,436,123),Lotus::Center+FVector(-540,451,93),41);
        break;
    case 116:
        UE_LOG(LogTemp,Display,TEXT("JC_PORTRAIT_STEP %s landed=%d"),*GetActorLocation().ToString(),
            int32(GetCharacterMovement()->IsMovingOnGround()));
        Shot(TEXT("JinCi_Step")); break;
    case 117: ArtCamera(Lotus::Center+FVector(-559,134,218),Lotus::Core,41); break;
    case 118: Shot(TEXT("JinCi_LotusDetail")); break;
    case 119:
        CloseHall();
        Boss=Sanctum{};
        Below.Level=2;
        Below.Foes[5].X=Below.Foes[5].Y=0;
        Below.Foes[5].Yaw=-35;
        Below.Foes[5].Recover=0;
        Below.Foes[5].Duration=Below.Foes[5].Warning=1.5;
        Below.Foes[5].Radius=350;
        Place(Palace::Third+FVector(-680,238,94),0,0);
        ArtCamera(Palace::Third+FVector(405,18,94),Palace::Third+FVector(138,-82,57),46);
        break;
    case 120: Shot(TEXT("JinCi_NewtCall")); Stage=141; break;
    case 141:
        Below.Foes[5].Warning=0;
        Below.Foes[5].Recover=40;
        ArtCamera(Palace::Third+FVector(618,-63,229),Palace::Third+FVector(32,-14,67),52);
        break;
    case 142: Shot(TEXT("JinCi_NewtRelic")); break;
    case 143:
        ArtCamera(Palace::Third+FVector(235,227,82),Palace::Third+FVector(122,37,25),41);
        break;
    case 144: Shot(TEXT("JinCi_NewtPalm")); break;
    case 145:
        ArtCamera(Palace::Third+FVector(507,332,632),Palace::Third+FVector(20,-16,258),53);
        break;
    case 146: Shot(TEXT("JinCi_NewtFlood")); break;
    case 147: case 149: case 151:
        ArtCamera(Palace::Third+FVector(352,318,543),Palace::Third+FVector(16,-12,109),52);
        break;
    case 148: Shot(TEXT("JinCi_NewtHunt")); break;
    case 150: Shot(TEXT("JinCi_NewtReach")); break;
    case 152: Shot(TEXT("JinCi_NewtPull")); break;
    case 153:
        PalaceActor->ShowStudyWater(true);
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiAbyssStudy"))) FPlatformMisc::RequestExit(false);
        Stage=121;
        break;
    case 121:
        Below.Foes[5].Mist=0;
        Progress.HasWedge=true;
        OpenLoft();
        if (!Gallery || !Gallery->Ready())
        {
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL portrait loft"));
            FPlatformMisc::RequestExit(false);
            break;
        }
        ArtCamera({1860,3840,4620},{2900,3950,4800},54);
        break;
    case 122: Shot(TEXT("JinCi_Suspended")); break;
    case 123: ArtCamera({2395,3830,4637},{2785,3950,4740},49); break;
    case 124: Shot(TEXT("JinCi_Mask")); Stage=231; break;
    case 231: case 233:
        Gallery->StudyTime=Stage==232 ? 0. : .75;
        ArtCamera({2715,3582,5119},{2942,3748,5039},49);
        break;
    case 232: case 234:
        UE_LOG(LogTemp,Display,TEXT("JC_THEATRE_VIEW time=%.2f ready=%d"),Gallery->StudyTime,Gallery->Ready());
        Shot(Stage==233 ? TEXT("JinCi_Hook") : TEXT("JinCi_Unhook"));
        break;
    case 235:
        Gallery->StudyTime=2.25;
        ArtCamera({2440,3660,4835},{2810,3732,4854},49);
        break;
    case 236:
        Shot(TEXT("JinCi_Filigree"));
        Gallery->StudyTime=-1;
        Stage=125;
        break;
    case 125:
        Crown.Mask=3;
        ArtCamera({1840,4120,4725},{2900,3950,4920},71);
        break;
    case 126: Shot(TEXT("JinCi_Tension")); break;
    case 127:
        Crown.Restore(3,true);
        WeightTime=0;
        ArtCamera({1840,4120,4725},{2900,3950,4720},71);
        break;
    case 128:
        UE_LOG(LogTemp,Display,TEXT("JC_PORTRAIT_LOFT mask=%d fall=%.3f"),Crown.Mask,WeightTime);
        Shot(TEXT("JinCi_Impact"));
        break;
    case 129:
        CloseLoft();
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiTheatreStudy")))
        {
            FPlatformMisc::RequestExit(false);
            return;
        }
        Progress.PillarReady=true;
        ConfirmHall();
        if (!Hall || !LotusActor) { UE_LOG(LogTemp,Error,TEXT("JC_FAIL portrait altar")); FPlatformMisc::RequestExit(false); break; }
        Place(Lotus::Center+FVector(-910,-670,175),0,0);
        ArtCamera(Lotus::Center+FVector(-949,-239,207),Lotus::Center+FVector(0,0,268),52);
        break;
    case 130: Shot(TEXT("JinCi_Apparition")); break;
    case 131:
        ArtCamera(Lotus::Center+FVector(-283,104,404),Lotus::Center+FVector(-4,0,456),57);
        break;
    case 132: Shot(TEXT("JinCi_Diadem")); Stage=260; break;
    case 260:
        ArtCamera(Lotus::Center+FVector(-202,-56,425),Lotus::Center+FVector(-8,0,429),40);
        break;
    case 261: Shot(TEXT("JinCi_Stillness")); break;
    case 262:
        ArtCamera(Lotus::Center+FVector(-492,214,339),Lotus::Center+FVector(-23,11,322),47);
        break;
    case 263: Shot(TEXT("JinCi_Brocade")); break;
    case 264:
        ArtCamera(Lotus::Center+FVector(-562,-226,238),Lotus::Center+FVector(-19,-14,199),54);
        break;
    case 265: Shot(TEXT("JinCi_Undercurl")); Stage=133; break;
    case 133:
        ArtCamera(Lotus::Center+FVector(-1083,-162,277),Lotus::Center+FVector(0,0,464),61);
        StartBattle();
        PillarKey=true;
        break;
    case 134:
        if (!Boss.Broken || Boss.Phase!=2)
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL regalia impact"));
        Shot(TEXT("JinCi_Descent"));
        SkipFilm=true;
        break;
    case 135:
        // Align the crest and both renders to the same tidal instant.
        Boss.Time=6.7;
        ArtCamera(Lotus::Center+FVector(-842,391,187),Lotus::Center+FVector(0,0,282),55);
        break;
    case 136: case 138:
        UE_LOG(LogTemp,Display,TEXT("JC_PORTRAIT_VEIL phase=%d used=%d tide=%.1f side=%.1f"),
            Boss.Phase,Boss.UsedMask(),Boss.WaterHeight(0),Boss.WaterHeight(1));
        Shot(Boss.Clean ? TEXT("JinCi_Absolution") : TEXT("JinCi_Undertow"));
        break;
    case 137:
        Boss.Time=6.7;
        WedgeKey=true;
        ArtCamera(Lotus::Center+FVector(-842,391,187),Lotus::Center+FVector(0,0,282),55);
        break;
#endif
    default: FPlatformMisc::RequestExit(false);
    }
}

void ACourtHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* R=Cast<ACourtRunner>(GetOwningPawn());
    if (!R || !Canvas) return;
    const float S=FMath::Max(.35f,FMath::Min(Canvas->SizeX/1300.f,Canvas->SizeY/720.f));
    const float W=Canvas->SizeX/S,H=Canvas->SizeY/S;
    const FLinearColor Ink(.008,.024,.029,.89),Gold(.99,.68,.24),Paper(.98,.95,.82),
        Jade(.16,.89,.72),Red(1,.28,.15),Faint(.60,.74,.72),Track(.08,.14,.14);
    auto Box=[&](float X,float Y,float Width,float Height,FLinearColor Color)
    {
        DrawRect(Color,X*S,Y*S,Width*S,Height*S);
    };
    auto Text=[&](const FString& SourceText,float X,float Y,FLinearColor Color,float Scale=1.15f,bool Center=false)
    {
        const FString Str=R->Pad.UsingPad ? R->Pad.Hint(SourceText) : SourceText;
        float TW=0,TH=0;
        if (Center) GetTextSize(Str,TW,TH,GEngine->GetMediumFont(),S*Scale);
        DrawText(Str,Color,X*S-TW*.5f,Y*S,GEngine->GetMediumFont(),Scale*S);
    };
    auto Gauge=[&](float X,float Y,float Width,float Percent,FLinearColor C)
    {
        Box(X,Y,Width,5,Track);
        Box(X,Y,Width*FMath::Clamp(Percent,0.f,1.f),5,C);
    };
    if (R->Intermission) { DrawIntermission(*R,S,W,H); return; }
    if (R->AskRestart || R->ContinueMenu)
    {
        DrawJourneys(*R,S,W,H);
        return;
    }
    if (R->Hall)
    {
        DrawEncounter(*R,S,W,H);
        return;
    }
    const auto& P=R->Spirit;
    const auto& Puzzle=R->Puzzle;
    if (R->Measuring)
    {
        const float X=W/2-330,Y=H/2-208;
        const float Bottom=H-122;
        Box(W/2-205,Y,410,351,Ink);
        Box(W/2-205,Y,410,3,Gold);
        Box(X,Bottom,660,100,Ink);
        const auto& Menu=R->CupMenu;
        const auto& Stream=Menu.Stream;
        const bool Moving=Stream.Active();
        Shrine Next=Puzzle;
        const bool Changes=Next.Pour(Moving ? Stream.Key : Menu.ResetPending ? 0 : Menu.Selection);
        Text(TEXT("双 杯 引 水"),W/2,Y+20,Gold,1.9f,true);
        Text(TEXT("大留四，小盈盏    ·    倒水至一杯空或另一杯满"),W/2,Y+66,Paper,1.15f,true);
        Text(Moving ? TEXT("引水中") : TEXT("当前"),W/2,Y+145,Jade,1.02f,true);
        Text(Moving ? TEXT("到位") : TEXT("预览"),W/2,Y+198,Gold,1.02f,true);
        Box(W/2-17,Y+174,34,4,Jade);
        Box(W/2-17,Y+226,34,3,Gold);
        for (int I=0;I<2;++I)
        {
            const int Cap=I ? 3 : 5,Now=I ? Puzzle.Small : Puzzle.Large;
            const int Future=I ? Next.Small : Next.Large, Target=I ? 3 : 4;
            const float CX=W/2-99+198*I;
            Box(CX-45,Y+253-Cap*26,90,Cap*26+3,Track);
            const float Shown=I ? Stream.Small(Puzzle) : Stream.Large(Puzzle);
            for (int J=0;J<Cap;++J)
            {
                const float Top=Y+255-(J+1)*26;
                const float WetHeight=24*FMath::Clamp(Shown-J,0.f,1.f);
                Box(CX-42,Top,84,24,FLinearColor(.019,.046,.05));
                if (WetHeight>0) Box(CX-42,Top+24-WetHeight,84,WetHeight,Jade);
            }
            const float Mark=Y+253-Target*26;
            const bool AtGoal=Now==Target && (!Moving || Future==Now);
            const auto MarkColor=AtGoal ? Jade : Faint;
            const float Side=I ? 1.f : -1.f;
            Box(CX+(I ? 45 : -55),Mark,10,2,MarkColor);
            Text(FString::Printf(TEXT("目标 %d"),Target),CX+Side*77,Mark-8,MarkColor,1.f,true);
            const float Line=Y+253-Future*26;
            Box(CX-(I ? 53 : 45),Line,98,3,Gold);
            Text(FString::FromInt(Future),CX-Side*62,Line-9,Gold,1.16f,true);
            const TCHAR* Label=I ? TEXT("小") : TEXT("大");
            const FString Amount=Moving ? FString::Printf(TEXT("%s杯   %.1f / %d"),Label,Shown,Cap)
                : FString::Printf(TEXT("%s杯   %d / %d"),Label,Now,Cap);
            Text(Amount,CX,Y+267,AtGoal ? Jade : Paper,1.22f,true);
        }
        const TCHAR* Options[]={TEXT("1  满大杯"),TEXT("2  满小杯"),TEXT("3  空大杯"),TEXT("4  空小杯"),TEXT("5  大倒小"),TEXT("6  小倒大")};
        for (int I=0;I<6;I++)
        {
            Shrine After=Puzzle;
            const bool Valid=After.Pour(I+1);
            const bool Focus=!Menu.ResetPending && (Moving ? Stream.Key : Menu.Selection)==I+1;
            const float CX=X+80+100*I;
            Box(CX-47,Bottom+13,94,34,Focus && Valid ? Gold : Valid ? Track : Ink);
            if (Focus && !Valid) Box(CX-47,Bottom+45,94,2,Gold);
            Text(Options[I]+(R->Pad.UsingPad ? 3 : 0),CX,Bottom+20,Focus && Valid ? Ink : Valid ? Paper : Faint,1.01f,true);
        }
        FString Note;
        if (Moving) Note=FString::Printf(TEXT("%s    ·    大杯 %d 格    小杯 %d 格"),
            Stream.Key ? Options[Stream.Key-1]+3 : TEXT("两杯复位"),Next.Large,Next.Small);
        else if (Menu.ResetPending) Note=TEXT("确定要倒空两杯，重新开始吗？");
        else if (!Changes)
        {
            const bool Big=Menu.Selection==1 || Menu.Selection==3 ||
                (Menu.Selection==5 ? Puzzle.Large==0 : Menu.Selection==6 && Puzzle.Small!=0);
            const int Level=Big ? Puzzle.Large : Puzzle.Small;
            Note=FString::Printf(TEXT("%s杯已%s，换一个操作"),Big ? TEXT("大") : TEXT("小"),Level ? TEXT("满") : TEXT("空"));
        }
        else Note=FString::Printf(TEXT("%s%s    ·    大杯 %d 格    小杯 %d 格"),
            Menu.Suggested ? TEXT("提示    ") : TEXT("预览    "),Options[Menu.Selection-1]+3,Next.Large,Next.Small);
        Text(Note,W/2,Y+309,Changes ? Gold : Faint,1.13f,true);
        const TCHAR* Keys=Moving ? (Stream.Leave ? TEXT("水流停止后离开") : TEXT("Esc   完成本步后离开")) :
            Menu.ResetPending ? TEXT("E 确认复位     Esc 取消") : R->Pad.UsingPad ?
            TEXT("方向键选择    E 确认    0 复位    Tab 离开") :
            TEXT("方向键选择    E 确认    H 提示一步    0 复位    Esc 离开");
        Text(Keys,W/2,Bottom+63,Paper,1.06f,true);
        return;
    }
    const auto At=R->GetActorLocation();
    const bool Low=Routes(R->Progress).MainGate;
    const auto& U=R->Below;
    const auto& Book=R->Intro;
    const auto Foot=R->Sense();
    const int Depth=Foot.Floor;
    const bool InHall=Depth==1;
    const bool NearTower=!R->WalkIn && R->Progress.Phase==PondPhase::CrossingOpen &&
        At.Y>1400 && FMath::Abs(At.Z-990)<150 && R->Passage<=0;
    const bool OnTower=NearTower && At.Y>2350;
    Box(26,24,322,105,Ink);
    Box(26,24,3,105,Gold);
    Text(TEXT("行 泉 使    沈 汀"),44,34,Gold,1.30f);
    Text(FString::Printf(TEXT("泉囊   %d / 2"),P.Drinks),242,36,Paper,1.02f);
    Text(TEXT("生命"),44,66,Paper);
    Text(TEXT("气力"),44,94,Paper);
    Gauge(93,74,192,P.Life/100.f,FLinearColor(.89,.24,.14));
    Gauge(93,102,192,P.Breath/100.f,Jade);
    Text(FString::FromInt(P.Life),296,65,Paper);
    Text(FString::FromInt(int(P.Breath)),296,93,Paper);
    const FString Zone=R->WalkIn ? (At.X<-23000 ? TEXT("山门听水") :
        At.Y>2930 ? TEXT("北院听瓦") : At.Y<-2930 ? TEXT("南院量泉") : TEXT("水镜台")) : R->Gallery ? TEXT("悬梁影") : Depth==3 ? TEXT("B3   听水潭") : Depth==2 ? TEXT("B2   引泉回廊") :
        InHall ? TEXT("B1   镇水前殿") : OnTower ? TEXT("北钟楼") : TEXT("鱼沼飞梁");
    const bool Fork=JinCiGarden::Variant().Zhijin && !R->WalkIn && !R->Gallery && !Depth && !R->Won &&
        !R->InGust && R->Passage<=0 && PlayerOwner && PlayerOwner->PlayerCameraManager &&
        BridgeGuide::AtFork(R->Progress,At.X,At.Y,At.Z);
    const float PanelHeight=Fork ? 118 : Low ? 110 : 80;
    Box(W-383,24,357,PanelHeight,Ink);
    Box(W-29,24,3,PanelHeight,Low ? Jade : Gold);
    const TCHAR* Tide=R->WalkIn ? TEXT("循水入祠") : R->Gallery ? TEXT("三层梁廊") : Depth==3 ? (U.Level==0 ? TEXT("高水") : U.Level==1 ? TEXT("中水") : TEXT("低水")) :
        Depth==2 ? (R->GalleryFlow>=1 ? TEXT("渠水已退") : TEXT("浅水")) : Depth==1 ? TEXT("四首归流") :
        JinCiGarden::Variant().Suimo && R->Progress.Phase==PondPhase::Draining ? TEXT("退水中") :
        (Low ? TEXT("低水位") : TEXT("高水位"));
    if (Fork)
    {
        using namespace BridgeGuide;
        const double Yaw=PlayerOwner->PlayerCameraManager->GetCameraRotation().Yaw;
        const FString Cue=R->LotusCue(Yaw);
        Text(Cue.IsEmpty() ? TEXT("鱼沼飞梁    /    桥心三岔") : TEXT("桥心三岔"),W-362,34,Jade);
        if (!Cue.IsEmpty()) Text(Cue,W-147,34,R->LotusRest ? Jade : Gold,1.07f,true);
#if !UE_BUILD_SHIPPING
        const int32 Mask=int(R->Progress.HasWedge)+2*int(R->Progress.PillarReady);
        if (Mask!=LastBridgeMask && (R->Capturing || R->FixedView))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_ZHIJIN_HUD mask=%d"),Mask);
            LastBridgeMask=Mask;
        }
#endif
        auto Row=[&](Way Path,float Y,const TCHAR* Label,const TCHAR* Note)
        {
            const auto D=Needle(Path,At.X,At.Y,Yaw);
            const bool Done=Path!=Way::Hall && Prepared(R->Progress,Path);
            const FLinearColor Hue=Done ? Jade : Gold;
            const float X=W-352,Mid=Y+10;
            auto Line=[&](double A,double B,double C,double E)
            {
                DrawLine((X+A*D.X-B*D.Y)*S,(Mid+A*D.Y+B*D.X)*S,
                         (X+C*D.X-E*D.Y)*S,(Mid+C*D.Y+E*D.X)*S,Hue,2.35f*S);
            };
            Line(-8,0,9,0);
            Line(1,-6,9,0);
            Line(1,6,9,0);
            Text(Label,W-327,Y,Paper,1.14f);
            Text(Note,W-178,Y,Done ? Jade : Faint,1.07f);
            if (JinCiGarden::Variant().Lanlian && !R->Pad.UsingPad && R->Locked<0 && R->Spirit.Ready() &&
                R->GetCharacterMovement()->IsMovingOnGround())
            {
                const int K=Lanlian::Exit(Path,At.X,At.Y,R->GetControlRotation().Yaw);
                static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
                    TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
                const auto* Key=K==Lanlian::Centre ? TEXT("回中") : K==Lanlian::Turn ? TEXT("转向") : Keys[K];
                Text(Key,W-66,Y,K<0 ? Faint : Hue,1.05f,true);
            }
        };
        Row(Way::Hall,62,TEXT("直入正殿"),TEXT("净泉"));
        Row(Way::Palace,88,TEXT("下水宫"),Prepared(R->Progress,Way::Palace) ? TEXT("铜楔已取") : TEXT("止浊流"));
        Row(Way::Gallery,114,TEXT("登高梁"),Prepared(R->Progress,Way::Gallery) ? TEXT("龙柱已布") : TEXT("备龙柱"));
    }
    else
    {
        Text(Zone+TEXT("    /    ")+Tide,W-362,36,Low ? Jade : Gold);
        Text(R->Objective(),W-362,64,Paper,1.22f);
        if (Low)
        {
            Text(R->Progress.HasWedge ? TEXT("铜楔  已取得") : TEXT("铜楔  未取得"),W-362,99,R->Progress.HasWedge ? Jade : Faint);
            Text(R->Progress.PillarReady ? TEXT("龙柱  已布置") : TEXT("龙柱  未布置"),W-194,99,R->Progress.PillarReady ? Gold : Faint);
        }
    }
    for (int I=0;I<2;++I)
    {
        if (!OnTower || !R->CanSee(I,950,150)) continue;
        const auto Mark=Project(R->FocusPoint(I)+FVector(0,0,112));
        if (Mark.Z<=0 || Mark.X<96*S || Mark.X>Canvas->SizeX-96*S) continue;
        const float X=Mark.X/S,Y=FMath::Max(144.f,float(Mark.Y/S)-33);
        const auto& B=R->Bells[I];
        Box(X-85,Y-4,170,48,Ink);
        const bool Active=R->Locked==I;
        Text(Active ? TEXT("【 铜铃阵卫 】") : TEXT("铜铃阵卫"),X,Y,Active ? Gold : Paper,1.07f,true);
        Gauge(X-72,Y+23,144,B.Mist/100.f,Gold);
        if (B.Warning>0)
        {
            const bool Order=R->EchoDashes.IsValid() && !R->Pad.UsingPad;
            const bool Inside=(R->ExposedBells&(1<<I))!=0;
            const int First=FirstThreat(R->Bells,R->ExposedBells);
            const TCHAR* Label=R->Seals[I].Armed ? TEXT("坠渊") : !Order ? TEXT("钟波") : !Inside ? TEXT("圈外") :
                I!=First ? TEXT("后响") : R->Bells[1-I].Warning>0 && (R->ExposedBells&3)==3 ? TEXT("先响") : TEXT("钟波");
            const auto Hue=R->Seals[I].Armed ? Jade : Order && I!=First ? (Inside ? Gold : Faint) : Red;
            Gauge(X-72,Y+32,144,1-B.Warning/1.2f,Hue);
            Box(X-66,Y+44,132,24,Ink);
            Text(FString::Printf(TEXT("%s   %.1f 秒"),Label,FMath::CeilToInt(B.Warning*10)*.1f),X,Y+46,Hue,1.04f,true);
        }
    }
    if (R->WalkIn)
    {
        // Leave a live practice wave alone. While heading back, don't ask
        // the player to turn back to a puppet they just turned away from.
        const bool Returning=JinCiGarden::Variant().Taimu && !R->Pad.UsingPad &&
            R->WalkIn->Visit.Active && R->WalkIn->Visit.Gateward && R->Locked<0 && Book.Warning<=0;
        const bool Scroll=R->FollowingScroll();
        const bool Lesson=!Scroll && FVector::Dist2D(At,River::Paper)<780 && !(Returning &&
            (R->TurningToThirdChannel() || FVector::DotProduct(R->GetControlRotation().Vector().GetSafeNormal2D(),
                                                             River::Paper-At)<=0.));
        if (Lesson)
        {
            // Keep the stage plaque and the timing rings unobstructed. The
            // lesson sits below the current objective, including on revisits.
            const bool Side=JinCiGarden::Variant().Shuying;
            const float X=Side ? W-383 : W*.5f-195;
            const float Y=Side ? (Low ? 144 : 114) : 24;
            const float Width=Side ? 357 : 390;
            const float Label=Side ? X+21 : W*.5f;
            const bool Pulse=Book.Warning>0;
            Box(X,Y,Width,Side && !Pulse ? 79 : 92,Ink);
            if (Side) Box(X+Width-3,Y,3,Pulse ? 92 : 79,Pulse ? Jade : Gold);
            Text(R->Locked==23 ? TEXT("水镜纸偶   /   已锁定") : TEXT("水 镜 纸 偶"),Label,Y+9,Gold,1.24f,!Side);
            Text(R->PaperTip(),Label,Y+43,Paper,1.14f,!Side);
            if (Pulse) Gauge(X+(Side ? 21 : 39),Y+74,Side ? Width-42 : 312,Book.Warning/Book.Duration,Jade);
        }
        const bool AtCanal=!R->Pad.UsingPad && !R->WalkIn->CrossingHint(At,R->GetControlRotation().Yaw).IsEmpty();
        if (!AtCanal && R->Prompt().IsEmpty())
        {
            const TCHAR* Yard=R->YardHint(true);
            const TCHAR* Leaf=R->Pad.UsingPad ? nullptr : R->WalkIn->LeafHint();
            const FString Lane=R->LongPoolHint(true);
            const TCHAR* Hint=!Lane.IsEmpty() && !Leaf ? *Lane : Yard ? Yard : Leaf ? Leaf :
                Scroll && R->Intro.Has(1) ? TEXT("按 Tab 翻看手记    ·    沿石道前往献殿") :
                Lesson ? TEXT("铜环只用来练习，错过不会受伤    ·    也可以直接穿过台门") :
                At.X<-23700 && R->WalkIn->HasChannels() && !R->Pad.UsingPad ?
                    (At.X<-28600 ? TEXT("WASD  沿石道前行    ·    鼠标  转动视角") :
                     TEXT("浅渠可直接走过  ·  也可助跑后按空格跃过")) :
                At.X<-23700 ? TEXT("WASD  沿石道前行    ·    鼠标  转动视角    ·    空格  跨过浅渠") :
                At.X<-16700 ? TEXT("靠近金色水纹按 E 拓印    ·    按 Tab 翻看手记") :
                TEXT("左行入南院，右行入北院    ·    沿正中石道直走可到献殿");
            Box(W/2-336,H-114,672,35,Ink);
            Text(Hint,W/2,H-108,Paper,1.10f,true);
        }
    }
    if (Low && !R->Gallery && !Depth && At.Z<520)
    {
        const auto I=R->GateSense();
        for (int Id=0;Id<9;Id++)
        {
            const auto& F=R->Watch.Foes[Id];
            const bool Active=R->Locked==14+Id;
            if (!R->Watch.CanSee(Id,I,890) || (!Active && F.Alert<1 && F.Warning<=0 && Id>2)) continue;
            const auto Mark=Project(R->FocusPoint(Id+14)+FVector(0,0,Id==2 ? 196 : 127));
            const float X=Mark.X/S,Y=FMath::Max(148.f,float(Mark.Y/S)-32);
            if (Mark.Z<=0 || X<98 || X>W-98 || Y>H-158 || (R->MessageFor>0 && FMath::Abs(X-W*.5f)<315 && Y<183)) continue;
            const TCHAR* Name=Id<2 ? TEXT("桥卫") : Id==2 ? TEXT("渊将") : TEXT("溺影");
            const TCHAR* Mode=F.Warning>0 ? (F.Fan ? TEXT("避开扇面") : TEXT("双环")) :
                F.Recover>0 ? TEXT("平息") : F.Engaged ? TEXT("警觉") : F.Alert>0 ? TEXT("察看") : TEXT("巡守");
            Box(X-89,Y-5,178,50,Ink);
            Text(FString::Printf(TEXT("%s  /  %s"),Name,Mode),X,Y,Active ? Gold : Paper,1.08f,true);
            Gauge(X-74,Y+22,148,F.Mist/(Id<2 ? 100.f : Id==2 ? 250.f : 75.f),Jade);
            Gauge(X-74,Y+32,148,F.Warning>0 ? 1-F.Warning/F.Duration : F.Alert/100.f,F.Warning>0 ? Red : Gold);
        }
    }
    if (R->Gallery)
    {
        const auto& C=R->Crown;
        const TCHAR* Names[]={TEXT("北索"),TEXT("西索"),TEXT("南索")};
        Box(W/2-199,24,398,109,Ink);
        Text(FString::Printf(TEXT("千 手 木 伶      %d / 3"),C.Count()),W/2,31,Gold,1.3f,true);
        for (int I=0;I<3;++I)
        {
            const bool Done=(C.Mask&(1<<I))!=0;
            Text(FString(Names[I])+(Done ? TEXT("  已解") : TEXT("  待解")),W/2+(I-1)*119,64,Done ? Jade : I==C.Active ? Red : Paper,1.07f,true);
        }
        const FString State=C.Won() ? TEXT("木伶归静    ·    东侧尚有一枚龙纹") :
            C.Active<0 ? FString::Printf(TEXT("雨歇   %.1f 秒"),C.Rest) :
            FString::Printf(TEXT("%s    /    %s   %.1f 秒"),Names[C.Active],C.Warning>0 ? TEXT("即将落雨") : TEXT("浊雨"),C.Warning+C.Rain);
        Text(State,W/2,96,C.Active>=0 ? Red : Jade,1.11f,true);
        for (int I=0;I<2;I++)
        {
            if (!R->CanSee(I+8,1010)) continue;
            const auto& B=C.Birds[I];
            const auto Mark=Project(R->FocusPoint(I+8)+FVector(0,0,145));
            const float X=Mark.X/S,Y=Mark.Y/S-28;
            if (Mark.Z<=0 || X<95 || X>W-95 || Y<149 || Y>H-170) continue;
            Box(X-85,Y-5,170,51,Ink);
            Text(B.Warning>0 ? TEXT("羽人  /  风痕") : B.Dwell>0 ? TEXT("羽人  /  停靠") : TEXT("羽人  /  巡游"),
                 X,Y,R->Locked==8+I ? Gold : Paper,1.06f,true);
            Gauge(X-68,Y+22,136,B.Mist/75.f,Jade);
            Gauge(X-68,Y+32,136,B.Warning>0 ? 1-B.Warning/1.5f : B.Alert/100,B.Warning>0 ? Red : Gold);
        }
        if (!C.Won() && R->Prompt().IsEmpty())
        {
            Box(W/2-340,H-117,680,36,Ink);
            Text(TEXT("避开红圈，在铃穗旁长按 E    ·    施印击中亮铃可让下一轮预警延长一秒"),W/2,H-109,Paper,1.08f,true);
        }
    }
    if (Depth>0)
    {
        if (Depth<=2)
        {
            for (int I=0;I<5;++I)
            {
                const auto& F=U.Foes[I];
                if (Palace::Zone(I)!=Depth || !F.Mist) continue;
                const bool Active=R->Locked==I+2;
                const auto Mark=Project(R->FocusPoint(I+2)+FVector(0,0,133));
                if (Mark.Z<=0 || Mark.X<94*S || Mark.X>Canvas->SizeX-94*S) continue;
                const float X=Mark.X/S,Y=FMath::Max(151.f,float(Mark.Y/S)-27);
                if ((X<455 && Y<338 && InHall && !Puzzle.Aligned()) || Y>H-132) continue;
                if (InHall && F.Alert<1 && !Active) continue;
                const TCHAR* State=F.Warning>0 ? (I==4 ? TEXT("鸣钟") : TEXT("波动")) :
                    F.Mode==UnderMode::Recover ? TEXT("平息") : F.Alert>0 ? TEXT("寻声") : TEXT("巡游");
                Box(X-82,Y-4,164,51,Ink);
                Text(FString::Printf(TEXT("%s  /  %s"),I==4 ? TEXT("背钟水鬼") : TEXT("盲影"),State),X,Y,Active ? Gold : Paper,1.06f,true);
                Gauge(X-68,Y+22,136,I==4 ? 1 : F.Mist/75.f,I==4 ? Gold : Jade);
                Gauge(X-68,Y+32,136,F.Warning>0 ? 1-F.Warning/F.Duration : F.Alert/100,F.Warning>0 ? Red : Gold);
            }
        }
        else if (!U.Won())
        {
            const auto& F=U.Foes[5];
            Box(W/2-198,26,396,94,Ink);
            Text(TEXT("溺 泉 守    ·    盲 渊 巨 鲵"),W/2,33,Gold,1.32f,true);
            Gauge(W/2-171,65,342,F.Mist/300.f,Red);
            const FString Msg=U.Open() ? FString::Printf(TEXT("伏地   %.1f 秒       浊气   %d"),F.Recover,F.Mist) :
                U.Drain>0 ? FString::Printf(TEXT("正在排水    %.1f 秒"),U.Drain) :
                F.Warning>0 ? FString::Printf(TEXT("%s    %.1f 秒"),F.Fan ? TEXT("涌浪") : TEXT("双环"),F.Warning) :
                U.Level==2 ? TEXT("水纹将至") : TEXT("循声巡游   /   水幕护身");
            Text(Msg,W/2,80,F.Warning>0 ? Red : Jade,1.12f,true);
        }
        const TCHAR* Hint=nullptr;
        const int Threat=Depth==2 ? U.GalleryThreat(Foot) : -1;
        const bool LockedWave=Threat>=0 && U.Foes[Threat].Warning<=Undercurrent::AimLock;
        // A new footfall can pull the circle back even after stepping out.
        const bool Tracking=Depth==2 && FMath::Abs(Foot.Z)<=145 &&
            ((U.Foes[2].Mist && U.Foes[2].Warning>Undercurrent::AimLock) ||
             (U.Foes[3].Mist && U.Foes[3].Warning>Undercurrent::AimLock));
        if (LockedWave)
            Hint=Foot.Grounded && R->Spirit.Ready() && R->Spirit.Breath>=25 ?
                TEXT("落点已锁定   ·   立即闪避") : TEXT("落点已锁定   ·   避开红圈");
        else if (Tracking) Hint=TEXT("盲影仍在循声   ·   红圈停住后再闪避");
        else if (Depth==2 && !Puzzle.Solved() && Foot.Grounded)
        {
            if (!Foot.Water) Hint=TEXT("沿两侧石道可避开警钟   ·   从中央残拱跃下按 E 解开钟结");
            else if (!Foot.Moving) Hint=TEXT("脚下有水   ·   按住 Ctrl 缓行可减弱水声");
            else Hint=Foot.Quiet ? TEXT("缓行涉水   ·   近处的盲影仍能听见") :
                TEXT("水声会惊动盲影   ·   按住 Ctrl 缓行");
        }
        if (Depth==3 && U.Level==2 && !U.Won())
            Hint=TEXT("伏地时可在池心施印，或从中央高台起跳，在巨鲵上方按 E 落印");
        if (Depth==3 && U.Level<2 && !U.Won() && U.Drain<=0)
            Hint=TEXT("水轮旁站定后长按 E 一秒    ·    失足会回到干台");
        if (Hint && R->Prompt().IsEmpty())
        {
            Box(W/2-320,H-117,640,36,Ink);
            Text(Hint,W/2,H-109,LockedWave || Tracking ? Gold : Paper,1.10f,true);
        }
    }
    if (InHall && !Puzzle.Aligned())
    {
        Box(26,143,336,169,Ink);
        Text(TEXT("四首归流     /     壁画残文"),45,155,Gold,1.15f);
        for (int I=0;I<4;++I)
        {
            const auto C=Palace::Channel(I,Puzzle) ? Jade : R->NearHead()==I ? Gold : Paper;
            Text(Court::Clue[I],45,187+28*I,C,1.04f);
            Text(FString::Printf(TEXT("%s柱  朝%s"),Court::Side[I],Court::Facing[Puzzle.Faces[I]]),252,187+28*I,C,1.04f);
        }
    }
    if (R->MessageFor>0)
    {
        if (R->Intro.Has(R->PageNotice))
        {
            const int Id=R->PageNotice;
            auto* Plate=R->NotesActor ? R->NotesActor->InkAtlas() : nullptr;
            const float X=R->WalkIn ? 26.f : W*.5f-250.f;
            const float Left=X+(Plate ? 118.f : 18.f);
            Box(X,138,500,78,Ink);
            Box(X,138,3,78,Gold);
            if (Plate)
                DrawTexture(Plate,(X+12)*S,145*S,94*S,64*S,(Id%4)*.25f,(Id/4)*.5f,.25f,.5f,Gold);
            Text(R->Notice,Left,148,Gold,1.21f);
            Text(Id==0 && R->WalkIn && R->WalkIn->Ruler.Clean ? TEXT("泉水已清，渠尺只剩一道墨线。") :
                River::Notes[Id],Left,180,Paper,1.24f);
        }
        else if (R->WalkIn && JinCiGarden::Variant().Yuancui)
        {
            // Keep the gateway plaque clear and leave the lesson on the right.
            const FString Caption=R->Pad.UsingPad ? R->Pad.Hint(R->Notice) : R->Notice;
            float TW=0,TH=0;
            GetTextSize(Caption,TW,TH,GEngine->GetMediumFont(),S*1.14f);
            const float Width=FMath::Max(322.f,TW/S+36.f);
            Box(26,139,Width,38,Ink);
            Box(26,139,3,38,Gold);
            Text(R->Notice,44,147,Gold,1.14f);
        }
        else
        {
            Box(W/2-231,138,462,38,Ink);
            Text(R->Notice,W/2,146,Gold,1.14f,true);
        }
    }
    bool CanUnbind=false;
    const FString Prompt=R->Prompt(&CanUnbind);
    if (!Prompt.IsEmpty())
    {
        const bool Escape=R->Wet>0 && !R->Pad.UsingPad && JinCiGarden::Variant().Feimo;
        const bool Approach=JinCiGarden::Variant().Zhaojie && Prompt.Contains(TEXT("深水 ")) && Prompt.Contains(TEXT(" m "));
        const bool Wind=R->Gallery && R->WindSeconds>0 && JinCiGarden::Variant().Liangyin &&
                        !R->Pad.UsingPad && R->Spirit.Motion!=MoveKind::Dodge;
        const bool Retreat=JinCiGarden::Variant().Genxi && Prompt.Contains(TEXT("远离水边"));
        const float Half=Escape ? (JinCiGarden::Variant().Fenshui ? 233.f : 202.f) :
            Approach ? 228.f : Retreat ? 214.f : Wind ? 202.f : 174.f;
        Box(W/2-Half,H*.755f,2*Half,48,Ink);
        if (Escape) Gauge(W/2-Half+12,H*.755f+42,2*Half-24,1.f-R->Wet/3.f,Red);
        if (Wind) Gauge(W/2-Half+12,H*.755f+3,2*Half-24,1.f-R->WindSeconds/1.5f,R->WindSeconds<=.185f ? Gold : Red);
        Text(Prompt,W/2,H*.755f+10,R->Wet>0 || (Wind && R->WindSeconds>.185f) ? Red : Gold,1.43f,true);
        if (R->Gallery && R->Crown.Hold>0) Gauge(W/2-160,H*.755f+41,320,R->Crown.Hold/.8f,Jade);
        if (U.Hold>0) Gauge(W/2-160,H*.755f+41,320,U.Hold,Jade);
    }
    if (NearTower && R->Remaining() && !R->Reading)
    {
        // Alert against the first wave still in reach. The locked warden
        // need not be the one sounding, and a ring behind the player may
        // already be harmless. No additional traces for the HUD.
        const int Urgent=FirstThreat(R->Bells,R->ExposedBells);
        const int Gap=R->SealGap();
        const float CX=W*.5f;
        const bool Guarded=Urgent>=0 && P.Motion==MoveKind::Echo && !P.SpentEcho &&
            P.Age+R->Bells[Urgent].Warning<P.ActiveWindow;
        const bool CanGuard=P.Ready() && P.Breath>=15 && R->GetCharacterMovement()->IsMovingOnGround();
        FString Advice;
        FLinearColor Accent=Gold;
        if (Urgent>=0)
        {
            const auto Delta=(Court::Guardian[Urgent]-At).GetSafeNormal2D();
            const auto Axes=FRotationMatrix(FRotator(0,R->GetControlRotation().Yaw,0));
            const double Lateral=FVector::DotProduct(Axes.GetUnitAxis(EAxis::Y),Delta);
            const double Ahead=FVector::DotProduct(Axes.GetUnitAxis(EAxis::X),Delta);
            const TCHAR* Direction=Ahead<-.75 ? TEXT("身后") : Lateral<-.25 ? TEXT("左侧") :
                Lateral>.25 ? TEXT("右侧") : TEXT("前方");
            const float Delay=R->Bells[Urgent].Warning;
            const bool Open=Delay<Resonance::EchoWindow(R->ExtendedEcho);
            const TCHAR* ActionHint=R->Nearby()==ACourtRunner::Action::Wood && R->WoodCandidate()==Urgent ? TEXT("按 E 解开木封，或移出朱环") :
                Guarded ? TEXT("回响中") :
                !CanGuard ? TEXT("移出朱环") : Open ? TEXT("现在按右键回响") :
                TEXT("朱环合拢前按右键回响，或移出圆环");
            Advice=FString::Printf(TEXT("%s钟波   %.1f 秒     ·     %s"),Direction,
                FMath::CeilToInt(Delay*10)*.1f,ActionHint);
            Accent=Guarded ? Jade : Open ? Red : Gold;
        }
        else if (R->Seals[0].Armed || R->Seals[1].Armed)
        {
            Advice=TEXT("木封已解  ·  重踏后阵卫坠渊");
            Accent=Jade;
        }
        else if (R->Quiet)
        {
            Advice=R->QuietGuide(CanUnbind);
            if (Advice.IsEmpty()) Advice=TEXT("保持缓行，绕到阵卫背后    ·    看到提示时按 E 解缚");
            else if (CanUnbind) Accent=Jade;
        }
        else if (Gap>0)
            Advice=FString::Printf(TEXT("已锁定阵卫    ·    再靠近 %.1f 米可施印"),Gap*.1);
        else if (!Gap && P.Ready() && P.Breath>=12 && R->GetCharacterMovement()->IsMovingOnGround())
        {
            Advice=TEXT("已进入施印范围    ·    按左键施印");
            Accent=Jade;
        }
        else if (!OnTower || At.Y<2570)
            Advice=TEXT("朱环合拢前按右键回响，或移出圆环    ·    按住 Ctrl 可缓行绕后");
        else if (!(Book.Lessons&1) && R->Locked<0)
        {
            Advice=R->EastLockAdvice();
            if (Advice.IsEmpty()) Advice=TEXT("靠近阵卫按 F 锁定    ·    也可按住 Ctrl 缓行绕后");
        }
        else if (!(Book.Lessons&2))
            Advice=TEXT("靠近至 4.6 米内，按左键施印    ·    看准朱环，留出回响的气力");
        else if (!(Book.Lessons&4))
            Advice=TEXT("留意阵卫脚下的朱环    ·    两环相合前按右键回响");
        else if (!(Book.Lessons&8))
            Advice=TEXT("朝空处移动并按 Shift 闪避    ·    避开合拢的钟波");
        else Advice=TEXT("双环将合时按右键回响    ·    或按住 Ctrl 绕至背面，按 E 解缚");
        Box(CX-310,H-119,620,39,Ink);
        Text(Advice,CX,H-110,Accent,1.10f,true);
        if (Urgent>=0)
        {
            const float Window=Resonance::EchoWindow(R->ExtendedEcho)/1.20f;
            Gauge(CX-294,H-86,588,1-R->Bells[Urgent].Warning/1.2f,Accent);
            Box(CX+294-588*Window,H-89,2,10,Paper);
        }
    }
    Box(26,H-64,930,39,Ink);
    Text(TEXT("WASD  移动     空格  跳跃     E  交互     左键  施印     右键  回响     Shift  闪避     F  锁定     1  饮泉     Tab  手记     Ctrl  缓行     R  返回     P  旅程     F10  暂停"),43,H-54,Paper,1.02f);
    if (R->SaveFailed) Text(TEXT("保存失败，正在重试"),W-160,H-54,Red,1.12f,true);
    else if (R->Cloak || R->LastMark)
    {
        Box(W-295,H-64,269,39,Ink);
        Text(R->Cloak ? (R->Equipped ? TEXT("黑鳞蓑衣  已穿戴   ·   F9  载入") : TEXT("黑鳞蓑衣  已收起   ·   F9  载入")) : (R->AtRest() ? TEXT("F5  保存    F8  手动    F9  自动") : TEXT("F8  手动档    ·    F9  自动档")),W-160,H-54,Jade,1.06f,true);
    }
    if (R->Riding)
    {
        const float Fade=R->Riding>0 ? R->RideTime : JinCi::ReturnLift::Duration-R->RideTime;
        Box(0,0,W,H,FLinearColor(.008,.033,.042,FMath::SmoothStep(.85f,1.45f,Fade)));
    }
    if (!R->SaveFailed && !R->LastMark && !R->Reading && !R->Measuring && !Low)
        Text(TEXT("F9   载入旅程"),W-140,H-52,Paper,1.1f,true);
    if (R->Passage>0) Box(0,0,W,H,FLinearColor(.008,.033,.042,R->Passage*1.94f));
    if (R->Reading)
    {
        Box(0,0,W,H,FLinearColor(.002,.012,.018,.62));
        const float X=W/2-330,Y=H/2-220;
        Box(X,Y,660,440,Ink);
        Box(X,Y,660,3,Gold);
        {
            if (R->ShowPages)
            {
                Text(FString::Printf(TEXT("泉 纹 拓 片    %d / 6"),Book.Count()),X+36,Y+21,Gold,1.58f);
                Text(TEXT("←  →    翻页"),X+501,Y+28,Faint,1.05f);
                for (int Id=0;Id<6;Id++)
                {
                    const float Row=Y+74+Id*38;
                    const bool Found=Book.Has(Id);
                    if (Id==R->SelectedPage) Box(X+24,Row-4,612,31,Track);
                    Text(River::Titles[Id],X+36,Row,Found ? Jade : Faint,1.10f);
                    Text(Found ? River::Notes[Id] : TEXT("尚未拓印"),X+169,Row,Found ? Paper : Faint,1.01f);
                }
                if (Book.Epilogue(R->Won))
                {
                    Text(TEXT("补记    我又沿着来路量了一遍水。山门处，渠尺上的两条墨线只剩一条。"),X+36,Y+310,Gold,1.04f);
                    Text(TEXT("等我从水里收回手，那个「归」字也跟着散了。"),X+36,Y+334,Paper,1.04f);
                    Text(TEXT("下水宫，潭后乘台返回    /    登高梁，东侧青环返回"),X+36,Y+358,Jade,1.01f);
                }
                else
                {
                    const auto Channels=Book.Branches() ?
                        FString(R->Progress.HasWedge ? TEXT("水宫已取楔") : TEXT("下水宫止浊流"))+TEXT("    /    ")+
                        (R->Progress.PillarReady ? TEXT("高梁已布柱") : TEXT("登高梁备龙柱")) : FString(TEXT("集齐两枚查看支路，四枚查看回程，六枚净泉后解锁补记"));
                    Text(Channels,X+36,Y+310,Gold,1.10f);
                    if (Book.Returns()) Text(TEXT("听水潭后方乘回程台    /    梁廊东侧青环返回设柱台"),X+36,Y+340,Paper,1.05f);
                }
                Text(TEXT("Tab    合上手记"),X+36,Y+389,Gold,1.11f);
                Text(TEXT("←  →    操作与线索"),X+435,Y+389,Jade,1.11f);
                return;
            }
            Text(TEXT("行 泉 手 记"),X+40,Y+28,Gold,1.8f);
            Text(FString::Printf(TEXT("←  →    拓片    %d / 6"),Book.Count()),X+433,Y+37,Jade,1.06f);
            if (R->WalkIn)
            {
                Text(TEXT("循 水 入 祠"),X+42,Y+88,Jade,1.23f);
                Text(TEXT("沿石径越过三道浅渠。水镜台前可随纸偶练习，也可直行。"),X+42,Y+125,Paper);
                Text(TEXT("F 锁定，左键施印。青环快合拢时按右键回响，再按 Shift 闪避。"),X+42,Y+163,Paper,1.05f);
                Text(TEXT("遇到铜台按 E，拓下水纹。通关后依旧可以回来补齐。"),X+42,Y+200,Paper);
                Text(Book.Knows(0) ? TEXT("北院    ·    瓦面传声，按住 Ctrl 可收住脚步。") : TEXT("北院    ·    尚未听瓦"),X+42,Y+256,Book.Knows(0)?Jade:Faint);
                Text(Book.Knows(1) ? TEXT("南院    ·    两杯互倒，倒到一杯满或另一杯空。") : TEXT("南院    ·    尚未量泉"),X+42,Y+292,Book.Knows(1)?Jade:Faint);
                Text(TEXT("Tab    合上手记"),X+42,Y+388,Gold,1.18f);
                return;
            }
            if (R->Gallery)
            {
                Text(TEXT("飞 羽 绕 悬 梁"),X+42,Y+87,Jade,1.2f);
                Text(TEXT("北、西、南三索，任选顺序。靠近铃穗，站稳按住 E 0.8 秒。"),X+42,Y+124,Paper);
                Text(TEXT("风铃先响，浊雨随后。内侧踏板可以避开雨圈，受击会打断解扣。"),X+42,Y+160,Paper);
                Text(TEXT("羽人停靠时按住 Ctrl 从背后缓行靠近，按 E 解缚。"),X+42,Y+196,Paper);
                Text(TEXT("失足扣 10 生命，保留三索进度。退出或生命归零时未完成的三索复位。"),X+42,Y+249,Jade,1.05f);
                Text(TEXT("木伶归静后返回东侧青环，另按 E 布置盘龙柱。"),X+42,Y+284,Paper);
                Text(TEXT("Tab    合上手记"),X+42,Y+388,Gold,1.18f);
                return;
            }
            Text(TEXT("浊 水 掩 古 桥"),X+42,Y+87,Jade,1.2f);
            Text(TEXT("循风上廊，助跑越过金边缺口。开南台，再过横桥到北钟楼。"),X+42,Y+124,Paper);
            Text(TEXT("阵卫双环将合时回响，或施印消浊。缓行可从背面解缚。"),X+42,Y+160,Paper);
            Text(TEXT("退水后按 R 回献殿。面朝正殿时，左下水宫，右乘风。"),X+42,Y+196,Paper);
            Text(TEXT("B1 转柱开祭坛    ·    B2 沿干渠量水    ·    B3 双轮退水"),X+42,Y+249,Jade);
            Text(TEXT("潭中先西后东。巨鲵伏地时施印，或跃下高台按 E 落印。"),X+42,Y+284,Paper);
            if (Book.Clues)
                Text(FString(Book.Knows(0) ? TEXT("北院 · 缓行减声    ") : TEXT(""))+
                    (Book.Knows(1) ? TEXT("南院 · 互倒至杯空或杯满") : TEXT("")),X+42,Y+318,Gold,1.02f);
            Text(TEXT("P  旅程    F5  安全点保存    F8  手动档    F9  自动档    滚轮  切换锁定"),X+42,Y+349,Faint,1.04f);
            if (R->Cloak)
                Text(R->Watch.Combat() || (Depth==3 && !U.Won()) ? TEXT("交锋中暂时无法换装") :
                    R->Equipped ? TEXT("C    卸下黑鳞蓑衣") : TEXT("C    披上黑鳞蓑衣"),X+355,Y+388,Jade,1.15f);
            Text(TEXT("Tab    合上手记"),X+42,Y+388,Gold,1.18f);
        }
    }
}
