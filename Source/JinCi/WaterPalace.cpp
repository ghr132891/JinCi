#include "WaterPalace.h"
#include "GardenEdition.h"
#include "Undercurrent.h"
#include "Engine/PointLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Resonance.h"
#include "BowlProfile.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
enum Piece { Cube, Drum, Halo, Tide, Seal, Shade, Chime, Mount, Arch, Lantern, Stele, Cup, Rotor,
             TarnSteps, TarnPier, TarnLight, Count };
enum Finish { Stone, Limestone, Edge, Beam, Wood, Water, Gold, Jade, Red, Inlay, Deep, PoolWater, Basin, NumFinishes };
// Only for fixed-camera comparisons with the previous edition.
bool OldCistern()
{
#if !UE_BUILD_SHIPPING
    static const bool Old=FParse::Param(FCommandLine::Get(),TEXT("JinCiOldMire"));
    return Old;
#else
    return false;
#endif
}
const TCHAR* CisternCreaturePath()
{
#if !UE_BUILD_SHIPPING
    if (OldCistern()) return TEXT("/Game/Mire/SK_Mire.SK_Mire");
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldAbyss")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiAbyssReel")))
        return TEXT("/Game/Abyss/SK_Abyss.SK_Abyss");
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldDeep")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiOldTarn")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiDeepReel")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiTarnReel")))
        return TEXT("/Game/Deep/SK_Deep.SK_Deep");
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldChenyuan")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiOldHanguang")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiChenyuanReel")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiHanguangReel")))
        return TEXT("/Game/Chenyuan/SK_Chenyuan.SK_Chenyuan");
#endif
    return TEXT("/Game/Futan/SK_Futan.SK_Futan");
}
bool CarvedCistern()
{
#if !UE_BUILD_SHIPPING
    static const bool Prior=OldCistern() ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiOldTarn")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiOldAbyss")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiAbyssReel")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiDeepReel"));
    return !Prior;
#else
    return true;
#endif
}
bool HanguangCistern()
{
#if !UE_BUILD_SHIPPING
    static const bool Prior=!CarvedCistern() ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiOldHanguang")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiOldDeep")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiTarnReel")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiChenyuanReel"));
    return !Prior;
#else
    return true;
#endif
}

constexpr FLinearColor Teal(.22,.82,1), Honey(1,.49,.15);
}

bool Palace::Channel(int I,const JinCi::Shrine& P)
{
    switch (I)
    {
        case 0: return P.Faces[0]==0;
        case 1: return P.Faces[1]==(P.Faces[0]+2)%4;
        case 2: return P.Faces[2]==(P.Faces[1]+1)%4;
        default: return P.Faces[3]==1;
    }
}

AWaterPalace::AWaterPalace()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Foundation")));
    const bool Import=IsRunningCommandlet() && (FParse::Param(FCommandLine::Get(),TEXT("JinCiImportGrotto"))
        || FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim")));
    Mire=CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Mire"));
    Mire->SetupAttachment(RootComponent);
    Mire->SetMobility(EComponentMobility::Movable);
    Mire->SetVisibility(false);
    Mire->SetCanEverAffectNavigation(false);
    Mire->SetGenerateOverlapEvents(false);
    Mire->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mire->SetBoundsScale(1.31f);
    if (Import) return;
    static ConstructorHelpers::FObjectFinder<USkeletalMesh> Rig(CisternCreaturePath());
    Mire->SetSkinnedAssetAndUpdate(Rig.Object);
    for (const TCHAR* Name : {TEXT("/Engine/BasicShapes/Cube"),TEXT("/Engine/BasicShapes/Cylinder"),
        TEXT("/Game/Pilgrim/SM_Halo"),TEXT("/Game/Pilgrim/SM_Tide"),TEXT("/Game/Pilgrim/SM_SealPlinth"),
        TEXT("/Game/Grotto/SM_Shade"),TEXT("/Game/Grotto/SM_Chime"),
        TEXT("/Game/Grotto/SM_Mount"),TEXT("/Game/Grotto/SM_Arch"),TEXT("/Game/Grotto/SM_Lamp"),
        TEXT("/Game/Grotto/SM_Stele"),TEXT("/Game/Grotto/SM_Cup"),TEXT("/Game/Grotto/SM_Rotor")})
    {
        ConstructorHelpers::FObjectFinder<UStaticMesh> Asset(Name);
        Shapes.Add(Asset.Object);
    }
    if (CarvedCistern())
    {
        const bool NewShore=HanguangCistern();
        for (const TCHAR* Name : {
            NewShore ? TEXT("/Game/Hanguang/SM_HanguangSteps") : TEXT("/Game/Tarn/SM_TarnSteps"),
            NewShore ? TEXT("/Game/Hanguang/SM_HanguangPier") : TEXT("/Game/Tarn/SM_TarnPier"),
            NewShore ? TEXT("/Game/Hanguang/SM_HanguangLight") : TEXT("/Game/Tarn/SM_TarnLight")})
        {
            ConstructorHelpers::FObjectFinder<UStaticMesh> Asset(Name);
            Shapes.Add(Asset.Object);
        }
    }
    for (const TCHAR* Name : {TEXT("/Game/Detail/Materials/M_Bank"),TEXT("/Game/Detail/Materials/M_Plaster"),
        TEXT("/Game/Detail/Materials/M_Coping"),TEXT("/Game/Detail/Materials/M_Posts"),
        TEXT("/Game/Detail/Materials/M_Boards"),TEXT("/Game/Detail/Materials/M_Spring"),
        TEXT("/Game/Blockout/MI_Gold"),TEXT("/Game/Blockout/MI_Jade"),TEXT("/Game/Blockout/MI_Red"),
        TEXT("/Game/Blockout/MI_Wind"),TEXT("/Game/Blockout/MI_Ink"),
        HanguangCistern() ? TEXT("/Game/Hanguang/M_HanguangWater") :
        CarvedCistern() ? TEXT("/Game/Tarn/M_TarnWater") :
            OldCistern() ? TEXT("/Game/Mire/M_MireWater") : TEXT("/Game/Abyss/M_AbyssWater"),
        HanguangCistern() ? TEXT("/Game/Hanguang/M_HanguangBed") :
        CarvedCistern() ? TEXT("/Game/Tarn/M_TarnBed") :
            OldCistern() ? TEXT("/Game/Detail/Materials/M_Bank") : TEXT("/Game/Abyss/M_AbyssBed")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(Name);
        Surfaces.Add(Material.Object);
    }
}

bool AWaterPalace::Ready() const
{
    if (Shapes.Num()!=(CarvedCistern() ? Count : TarnSteps) ||
        Surfaces.Num()!=NumFinishes || Figures.Num()!=5 || !MireReady) return false;
    if (CarvedCistern() && (CoveredSupports!=51 || TidalSurfaces.Num()!=5)) return false;
    for (auto S: Shapes) if (!S) return false;
    if (!IsValid(Mire) || !Mire->IsRegistered() || Mire->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
        !Pool || Pool->GetMaterial(0)!=Surfaces[PoolWater]) return false;
    for (auto M: Surfaces) if (!M) return false;
    return true;
}

void AWaterPalace::RegisterPart(USceneComponent* Part)
{
    if (BuildingFloor)
    {
        Chambers[BuildingFloor-2].Add(Part);
        Part->SetHiddenInGame(true);
    }
    Part->RegisterComponent();
}

UStaticMeshComponent* AWaterPalace::Make(int Kind,int Mat)
{
    AActor* Host=BuildingShell ? BuildingShell : this;
    auto* Part=NewObject<UStaticMeshComponent>(Host);
    Part->SetupAttachment(Host->GetRootComponent());
    Part->SetMobility(EComponentMobility::Movable);
    Part->SetStaticMesh(Shapes[Kind]);
    if (Mat>=0) Part->SetMaterial(0,Surfaces[Mat]);
    Part->SetCanEverAffectNavigation(false);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetGenerateOverlapEvents(false);
    const bool Detail=BuildingFloor && (Kind==Stele || Kind==Lantern || Kind==Cup || Mat==Gold);
    Part->SetCastShadow(!Detail && Kind!=Halo && Kind!=Tide && Mat!=Water && Mat!=PoolWater);
    RegisterPart(Part);
    return Part;
}

void AWaterPalace::Box(FVector Place,FVector Size,int Mat,bool Solid,float Yaw)
{
    if (CoverStone && !Solid) return;
    auto* Part=Make(Cube,Mat);
    Part->SetWorldTransform(FTransform(FRotator(0,Yaw,0),Place,Size*.01));
    if (Mat==Basin && CarvedCistern()) ShareTide(Part);
    if (CoverStone)
    {
        // The original query shapes still carry the character and camera.
        Part->SetVisibility(false);
        Part->SetCastShadow(false);
        ++CoveredSupports;
    }
    if (Solid)
    {
        Part->SetCollisionResponseToAllChannels(ECR_Block);
        Part->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    }
}

void AWaterPalace::Decor(int Kind,FVector Place,float Yaw,double Scale)
{
    Make(Kind)->SetWorldTransform(FTransform(FRotator(0,Yaw,0),Place,FVector(Scale)));
    // Camera-only blockers keep the lintel and stone jambs out of the view.
    if (Kind==Arch)
    {
        auto Stop=[&](FVector Offset,FVector Size)
        {
            const auto R=FRotator(0,Yaw,0);
            auto* Part=Make(Cube);
            Part->SetVisibility(false);
            Part->SetCastShadow(false);
            Part->SetWorldTransform(FTransform(R,Place+R.RotateVector(Offset*Scale),Size*(Scale*.01)));
            Part->SetCollisionResponseToAllChannels(ECR_Ignore);
            Part->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
            Part->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        };
        Stop({0,0,465},{170,620,108});
        for (int S : {-1,1}) Stop({0,267*S,210},{112,92,420});
    }
}

void AWaterPalace::Glow(FVector Place,FLinearColor Tint,float Power,float Range)
{
    AActor* Host=BuildingShell ? BuildingShell : this;
    auto* L=NewObject<UPointLightComponent>(Host);
    L->SetupAttachment(Host->GetRootComponent());
    if (BuildingShell) CanalLights.Emplace(L,Power);
    L->SetMobility(EComponentMobility::Movable);
    L->SetCastShadows(false);
    L->SetLightColor(Tint);
    L->SetIntensity(Power);
    L->SetAttenuationRadius(Range);
    RegisterPart(L);
    L->SetWorldLocation(Place);
}

void AWaterPalace::Lamp(FVector Place,double Scale)
{
    Decor(Lantern,Place,90,Scale);
    Glow(Place+FVector(0,0,120*Scale),Honey,880*Scale,565*Scale);
}

// Enclosed, collidable chambers. Recessed shrines, arches and inset lines
// share world-projected materials with the existing above-ground masonry.
void AWaterPalace::Room(int Floor,int HalfX,int HalfY)
{
    const auto O=Palace::Origin(Floor);
    const double H=Floor==3 ? 1110 : 970;
    const double X=HalfX,Y=HalfY;
    Box(O-FVector(0,0,46),{2*X,2*Y,92},Floor==3 ? Basin : Stone,true);
    Box(O+FVector(0,0,H+40),{2*X+100,2*Y+100,80},Wood,true);
    for (int Sign : {-1,1})
    {
        const double SX=Sign*X,SY=Sign*Y;
        Box(O+FVector(SX+Sign*40,0,H*.5),{80,2*Y+80,H},Stone,true);
        Box(O+FVector(0,SY+Sign*40,H*.5),{2*X,80,H},Stone,true);
        for (double Z : {50.,545.,H-100})
        {
            Box(O+FVector(SX,0,Z),{98,2*Y,64},Z>500 ? Wood : Edge);
            Box(O+FVector(0,SY,Z),{2*X,98,64},Z>500 ? Wood : Edge);
            Box(O+FVector(SX,0,Z+32),{103,2*Y,5},Gold);
            Box(O+FVector(0,SY,Z+32),{2*X,103,5},Gold);
        }
        for (int K=-2;K<=2;K++)
        {
            const double A=K*.42;
            CoverStone=Floor==3 && CarvedCistern();
            Box(O+FVector(SX-Sign*55,A*Y,H*.5),{95,100,H},Beam,true);
            Box(O+FVector(A*X,SY-Sign*55,H*.5),{100,95,H},Beam,true);
            Box(O+FVector(SX-Sign*65,A*Y,498),{175,172,48},Wood);
            Box(O+FVector(A*X,SY-Sign*65,498),{172,175,48},Wood);
            CoverStone=false;
            if (Sign==1) Box(O+FVector(A*X,0,H-90),{84,2*Y,110},Wood);
        }
        for (double Offset : {-0.63,-0.21,0.21,0.63})
        {
            Decor(Stele,O+FVector(SX-Sign*30,Offset*Y,91),Sign>0 ? 180 : 0,.91);
            Decor(Stele,O+FVector(Offset*X,SY-Sign*30,91),-90*Sign,.91);
        }
        for (double Side : {-1.,1.})
        {
            const auto Foot=O+FVector(Sign*(X-275),Side*(Y-265),0);
            Lamp(Foot,1.15);
            Glow(Foot+FVector(-Sign*220,-Side*270,480),Teal,2350,1120);
        }
    }
    Glow(O+FVector(0,10,H*.62),Teal,3900,1660);
}

void AWaterPalace::BuildShrine()
{
    const auto O=Palace::First;
    for (int S : {-1,1})
    {
        for (int T : {-1,1})
        {
            const auto Foot=O+FVector(582*S,582*T,0);
            Box(Foot,{385,385,12},Water);
            Lamp(Foot+FVector(114*S,114*T,8),.79);
        }
        Decor(Stele,O+FVector(760*S,0,50),S>0 ? 180 : 0);
        Decor(Stele,O+FVector(335*S,-760,50),90);
        Box(O+FVector(0,790*S,537),{1600,80,75},Wood);
        Box(O+FVector(S*774,0,537),{80,1600,75},Wood);
    }
    Decor(Arch,O+FVector(0,760,0),-90,1.02);
    Glow(O+FVector(0,-100,415),Teal,1150,920);
    for (int I=0;I<4;I++)
    {
        const double A=I*90;
        const auto P=O+FRotator(0,A,0).RotateVector(FVector(-315,0,14));
        auto* Part=Make(Cube,Inlay);
        Part->SetWorldTransform(FTransform(FRotator(0,A,0),P,FVector(2.65,.11,.032)));
        Channels.Add(Part);
    }
}

void AWaterPalace::BuildCanal(UMaterialInterface* WetStone)
{
    if (!AlignedCanal)
    {
        for (int S : {-1,1}) Lamp(Palace::Canal+FVector(S*175,0,0),.76);
        Decor(Arch,Palace::Canal,180,.78);
        return;
    }

    // Line the threshold up with the north-east return flight. Both lamps
    // sit beside the gate, clear of the marker and the character's landing.
    const FVector Center=CanalEntry();
    const FVector ArchFoot=Center+FVector(0,95,0);
    // Keep only the exterior visible through the end of the drain. Reuse
    // the actual arch and its camera stops so there is no mesh swap on unlock.
    auto* Cap=WetStone ? LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chulan/SM_Chulan.SM_Chulan")) : nullptr;
    if (Cap && Cap->GetMaterialIndex(TEXT("Stone"))!=INDEX_NONE)
        CanalShell=GetWorld()->SpawnActor<AActor>();
    TGuardValue<AActor*> DuringAssembly(BuildingShell,CanalShell.Get());
    if (CanalShell)
    {
        auto* Roof=NewObject<UStaticMeshComponent>(CanalShell.Get());
        CanalShell->SetRootComponent(Roof);
        Roof->SetMobility(EComponentMobility::Movable);
        Roof->SetStaticMesh(Cap);
        Roof->SetMaterial(Cap->GetMaterialIndex(TEXT("Stone")),WetStone);
        Roof->SetCanEverAffectNavigation(false);
        Roof->SetGenerateOverlapEvents(false);
        Roof->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Roof->SetWorldLocation(ArchFoot+FVector(0,0,402));
        Roof->RegisterComponent();
        CrestZ=Roof->Bounds.GetBox().Max.Z;
        UE_LOG(LogTemp,Display,TEXT("JC_CHULAN roof=%s top=%.2f collision=%d"),
            *Cap->GetName(),CrestZ,int(Roof->GetCollisionEnabled()));
    }
    Decor(Arch,ArchFoot,-90,.78);
    for (int S : {-1,1})
    {
        const FVector Foot=Center+FVector(S*222,-57,0);
        Box(Foot+FVector(0,0,1),{94,94,10},Stone);
        Box(Foot+FVector(0,0,7),{82,82,5},Edge);
        Decor(Lantern,Foot+FVector(0,0,9),90,.81);
        Glow(Foot+FVector(-S*22,8,106),Honey,184,359);
        Box(ArchFoot+FVector(S*212,0,1),{106,122,11},Stone);
        Box(ArchFoot+FVector(S*208,0,8),{87,101,5},Edge);
        Box(Center+FVector(S*164,0,2),{10,295,6},Edge);
    }
    for (int I=-1;I<=1;++I)
        Box(Center+FVector(I*105,0,-1),{104,291,8},Stone);
    Glow(Center+FVector(0,40,138),Teal,87,251);
    UE_LOG(LogTemp,Display,TEXT("JC_YINGUI entry=%s exit=%s range=%.0f arch=%s lamps=2"),
        *Center.ToString(),*CanalExit().ToString(),CanalRange(),*ArchFoot.ToString());
}

void AWaterPalace::EndPlay(const EEndPlayReason::Type Reason)
{
    if (IsValid(CanalShell)) CanalShell->Destroy();
    Super::EndPlay(Reason);
}

void AWaterPalace::UpdateCanal(double Tide,bool InCourt,bool Open)
{
    if (!IsValid(CanalShell)) return;
    const bool Show=InCourt && Tide<=CrestZ;
    if (CanalShell->IsHidden()==Show) CanalShell->SetActorHiddenInGame(!Show);
    const bool BlockCamera=Show && Open;
    if (CanalShell->GetActorEnableCollision()!=BlockCamera)
        CanalShell->SetActorEnableCollision(BlockCamera);
    if (!Show || Tide==PreviousTide) return;
    PreviousTide=Tide;
    // No point light leaking through opaque water before its source emerges.
    for (const auto& Pair:CanalLights)
    {
        auto* Light=Pair.Key;
        const double Lift=Light->GetComponentLocation().Z-Tide;
        Light->SetVisibility(Lift>0);
        Light->SetIntensity(Pair.Value*FMath::SmoothStep(0.,40.,Lift));
    }
}

#if !UE_BUILD_SHIPPING
void AWaterPalace::TraceCanal(int Frame,double Tide,bool Open) const
{
    const AActor* Shell=CanalShell ? CanalShell.Get() : this;
    int Lit=0;
    for (const auto& Pair:CanalLights)
        if (!Shell->IsHidden() && Pair.Key->IsVisible() && Pair.Key->Intensity>0) ++Lit;
    UE_LOG(LogTemp,Display,TEXT("JC_CHULAN_VIEW frame=%d tide=%.2f gate=%d lights=%d camera=%d open=%d mark=%d"),
        Frame,Tide,int(!Shell->IsHidden()),Lit,int(Shell->GetActorEnableCollision()),int(Open),
        int(!IsHidden() && Marks[0]->IsVisible() && Indicators[0]->IsVisible()));
}
#endif

void AWaterPalace::Balcony(FVector Center,float Height)
{
    // Crescent overlook and ascending run. Tops are separated by <45cm.
    const int Steps=FMath::CeilToInt(Height/38);
    const float Tread=490.f/Steps;
    for (int I=0;I<Steps;I++)
    {
        const float Z=Height*(I+1)/Steps;
        Box(Center+FVector(0,750-(I+.5)*Tread,Z-35),{344,Tread,70},Limestone,true);
        Box(Center+FVector(0,750-I*Tread-4,Z+.8),{334,7,2},Gold);
    }
    for (int S : {-1,1})
        Box(Center+FVector(144*S,340,Height*.5),{50,70,Height},Beam);
    Decor(Tide,Center+FVector(0,330,Height+6),0,.60);
}

void AWaterPalace::BuildGallery()
{
    const auto O=Palace::Second;
    Room(2,1500,1600);
    UMaterialInterface* Waterline=nullptr;
#if !UE_BUILD_SHIPPING
    if (!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLiuzhan")))
#endif
        Waterline=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Pujing/M_Liuzhan.M_Liuzhan"));
    for (int S : {-1,1})
    {
        Box(O+FVector(1060*S,0,-8),{520,1610,56},Limestone,true);
        Box(O+FVector(0,1147*S,-8),{2640,685,56},Limestone,true);
        Box(O+FVector(820*S,0,21),{10,1610,3},Gold);
        Box(O+FVector(0,826*S,21),{1610,10,3},Gold);
        for (int K : {-1,1})
        {
            Lamp(O+FVector(S*720,K*878,20),.82);
            Decor(Arch,O+FVector(1090*S,520*K,20),-90,.80);
        }
        Decor(Seal,O+FVector(540*S,0,0),90,.86);
        Decor(Lantern,O+FVector(540*S,0,80),90,.68);
        Decor(Tide,O+FVector(S*565,0,18),0,1.35);
        const FVector Foot=O+Palace::Cups+FVector(132*S,-138,20);
        const double Size=S==1 ? .88 : 1.16;
        auto* Bowl=Make(Cup);
        Bowl->SetWorldTransform(FTransform(FRotator(0,90,0),Foot,FVector(Size)));
        // Only these two cups. The same mesh also represents the B3 reward.
        if (Waterline && Bowl->GetNumMaterials()==4 &&
            GetNameSafe(Bowl->GetMaterial(2))==TEXT("M_Ritual_Inlay") &&
            GetNameSafe(Bowl->GetMaterial(3))==TEXT("M_Pilgrim_Lacquer"))
        {
            auto* Surface=UMaterialInstanceDynamic::Create(Waterline,this);
            Surface->SetVectorParameterValue(TEXT("Bowl"),FLinearColor(Foot.X,Foot.Y,Foot.Z,Size));
            Bowl->SetMaterial(2,Surface);
            Bowl->SetMaterial(3,Surface);
            BowlWater[S==1 ? 1 : 0]=Surface;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("JC_LIUZHAN bowls=%d"),int(BowlWater[0]!=nullptr)+int(BowlWater[1]!=nullptr));
    Balcony(O,255);
    Decor(Arch,O+FVector(0,-1350,20),90,1.02);
    Decor(Arch,O+FVector(0,1340,20),-90);
    Glow(O+FVector(0,-1160,279),Honey,1520,834);
    Flood=Make(Cube,Water);
    // The outdoor spring fades its panorama below ground. B2 uses a room-local
    // reflection so the same shallow pool can descend with the drain animation.
    bool UseGalleryWater=true;
#if !UE_BUILD_SHIPPING
    UseGalleryWater=!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldYinqu"));
#endif
    UMaterialInterface* SourceWater=Flood->GetMaterial(0);
    bool UseFootsteps=UseGalleryWater;
#if !UE_BUILD_SHIPPING
    UseFootsteps&=!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldXinglan"));
#endif
    if (UseFootsteps)
    {
        SurgeWater=true;
#if !UE_BUILD_SHIPPING
        SurgeWater=!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldJingyi"));
#endif
        UMaterialInterface* Source=SurgeWater ? LoadObject<UMaterialInterface>(
            nullptr,TEXT("/Game/Pujing/M_JingyiWater.M_JingyiWater")) : nullptr;
        if (!Source)
        {
            SurgeWater=false;
            Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Pujing/M_XinglanWater.M_XinglanWater"));
        }
        if (Source)
        {
            GalleryWater=UMaterialInstanceDynamic::Create(Source,this);
            if (GalleryWater)
            {
                Flood->SetMaterial(0,GalleryWater);
                SourceWater=Source;
            }
        }
    }
    if (UseGalleryWater && !GalleryWater)
    {
        if (auto* LocalWater=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Pujing/M_YinquWater.M_YinquWater")))
        {
            Flood->SetMaterial(0,LocalWater);
            SourceWater=LocalWater;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("JC_YINQU water=%s collision=%d"),
        *GetNameSafe(SourceWater),int32(Flood->GetCollisionEnabled()));
}

void AWaterPalace::StepGallery(float Dt,bool Flooded,float X,float Y,float Gain,FVector2D Motion)
{
    if (!GalleryWater) return;
    static const FName Slots[]={TEXT("LeftTrace"),TEXT("MiddleTrace"),TEXT("RightTrace")};
    // Short bow wave stays near the player even when a sprint takes the
    // last point of contact out of the third-person camera's field of view.
    if (!Motion.IsNearlyZero() || GalleryWake.B!=0 || GalleryWake.A!=0)
    {
        if (!Motion.IsNearlyZero()) GalleryWake=FLinearColor(X,Y,Motion.X,Motion.Y);
        else
        {
            const float Speed=FMath::Sqrt(GalleryWake.B*GalleryWake.B+GalleryWake.A*GalleryWake.A);
            const float Fade=Flooded && Speed>.001f ? FMath::Max(0.f,1-4*Dt/Speed) : 0.f;
            GalleryWake.B*=Fade;
            GalleryWake.A*=Fade;
        }
        GalleryWater->SetVectorParameterValue(TEXT("BowWake"),GalleryWake);
    }
    const int Write=Flooded && Gain>0 ? NextFootprint : -1;
    if (Write>=0) NextFootprint=(Write+1)%3;
    for (int K=0;K<3;++K)
    {
        auto& Wave=Footprints[K];
        if (K==Write) Wave=FLinearColor(X,Y,0,Gain);
        else if (Wave.B<0) continue;
        else if (!Flooded || Wave.B+Dt>=1.16f) Wave=FLinearColor(0,0,-1,0);
        else Wave.B+=Dt;
        GalleryWater->SetVectorParameterValue(Slots[K],Wave);
    }
}

void AWaterPalace::ShareTide(Mesh* Part)
{
    for (int I=0; I<Part->GetNumMaterials(); ++I)
    {
        auto* Source=Part->GetMaterial(I);
        if (!Source || Source->GetFName()==TEXT("M_TarnSky") || Source->GetFName()==TEXT("M_HanguangSky")) continue;
        auto*& Instance=TidalSurfaces.FindOrAdd(Source);
        if (!Instance) Instance=UMaterialInstanceDynamic::Create(Source,this);
        Part->SetMaterial(I,Instance);
    }
}

void AWaterPalace::DressCistern()
{
    auto* Stair=Make(TarnSteps);
    Stair->SetWorldLocation(Palace::Third);
    ShareTide(Stair);
    for (int Kind : {int(TarnPier),int(TarnLight)})
    {
        auto* Part=NewObject<UInstancedStaticMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetStaticMesh(Shapes[Kind]);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        ShareTide(Part);
        TArray<FTransform> Spots;
        for (int Side=0;Side<4;++Side)
        {
            const FRotator Turn(0,Side*90.,0);
            const bool Pier=Kind==TarnPier;
            for (int K=0;K<(Pier ? 5 : 4);++K)
            {
                const FVector Offset((K-(Pier ? 2. : 1.5))*756.,Pier ? 1745. : 1800.,0.);
                Spots.Emplace(Turn,Palace::Third+Turn.RotateVector(Offset));
            }
        }
        Part->AddInstances(Spots,false,true,false);
        RegisterPart(Part);
        if (Part->GetInstanceCount()!=Spots.Num() || Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision)
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL tarn supports"));
    }
    // A cool shaft off the landing axis, with warm bounce by the wheel.
    if (HanguangCistern())
    {
        // Rake the step noses and landing edges. No extra dynamic lights per bay.
        Glow(Palace::Third+FVector(738,258,636),FLinearColor(.68,.86,1.),4950,1010);
        Glow(Palace::Third+FVector(-874,545,329),FLinearColor(1.,.56,.27),2640,812);
    }
    else
    {
        Glow(Palace::Third+FVector(714,335,596),FLinearColor(.57,.79,1.),4380,962);
        Glow(Palace::Third+FVector(-913,638,348),FLinearColor(.94,.49,.22),2120,746);
    }
}

void AWaterPalace::BuildCistern()
{
    const auto O=Palace::Third;
    Room(3,1800,1800);
    CoverStone=CarvedCistern();
    Box(O+FVector(0,1230,135),{2980,680,270},Limestone,true);
    Box(O+FVector(0,915,271),{2920,9,3},Gold);
    // West machinery is above high water. The lower east dais appears at mid water.
    for (int S : {-1,1})
    {
        const auto Station=O+(S==1 ? Palace::West : Palace::East);
        const double Z=S==1 ? 270 : 150;
        Box(Station+FVector(0,-70,-Z*.5),{515,570,Z},Limestone,true);
        Decor(Mount,Station+FVector(0,-155,0),90,1.16);
        auto* Wheel=Make(Rotor);
        Wheel->SetWorldLocation(Station+FVector(0,-155,146.16));
        Wheel->SetWorldScale3D(FVector(1.16));
        Wheels[S==1 ? 0 : 1]=Wheel;
        Glow(Station+FVector(50,-85,223),S==1 ? Honey : Teal,1920,780);
        Lamp(Station+FVector(-190*S,-142,0),.85);
        Lamp(O+FVector(S*825,1520,270),.84);
        for (int K=0;K<9;K++)
        {
            const double Top=240-30*K;
            Box(O+FVector(680*S,859-62*K,Top-34),{350,62,68},Stone,true);
            Box(O+FVector(680*S,886-62*K,Top+1),{344,6,2},Gold);
        }
        Lamp(O+FVector(S*433,-1070,0));
        Decor(Arch,O+FVector(920*S,-665,0),90);
    }
    for (int I=0;I<4;I++) Box(O+FVector(-1240,865-50*I,235-30*I),{300,50,10},Stone,true);
    Balcony(O+FVector(0,140,270),200);
    CoverStone=false;
    if (CarvedCistern()) DressCistern();
    UE_LOG(LogTemp,Display,TEXT("JC_TARN original=%d piers=%d screens=%d supports=%d wet=%d water=%s"),
        int32(!CarvedCistern()),CarvedCistern() ? 20 : 0,CarvedCistern() ? 16 : 0,
        CoveredSupports,TidalSurfaces.Num(),*GetNameSafe(Surfaces[PoolWater]));
    Decor(Arch,O+FVector(0,-1300,0),90,1.3);
    for (int K=0;K<4;K++) Decor(K%2 ? Tide : Halo,O+FVector(0,0,3+K*1.1),K*30,2.25+.68*K);
    for (int K=0;K<12;K++)
    {
        const double A=K*30;
        const auto Pos=O+FRotator(0,A,0).RotateVector(FVector(455,0,4));
        Box(Pos,{52,14,5},Gold,false,A);
    }
    Car=Make(Drum,Wood);
    Trim=Make(Drum,Gold);
    Pool=Make(Cube,PoolWater);
    Reward=Make(Cup);
    LightColumn=Make(Tide);
    // Light the wet shoulder from the side. Leave the two wheels and
    // the path between their platforms to the existing amber lamps.
    if (OldCistern()) Glow(O+FVector(0,200,390),Honey,1930,845);
    else Glow(O+FVector(-188,246,512),FLinearColor(.78,.88,1.),3710,952);
    Glow(O+FVector(0,-1130,295),Teal,2440,956);
}

void AWaterPalace::LightDescent()
{
    // Only the two map lights nearest the open stair. Leave the altar and
    // puzzle lighting alone. Resolve both positions before changing either.
    UPointLightComponent* Mouth=nullptr;
    UPointLightComponent* Passage=nullptr;
    for (TActorIterator<APointLight> It(GetWorld());It;++It)
    {
        auto* L=It->FindComponentByClass<UPointLightComponent>();
        if (!L || L->Mobility!=EComponentMobility::Movable) continue;
        const FVector P=L->GetComponentLocation();
        if (P.Equals(FVector(0,-2950,-220),.1)) Mouth=L;
        if (P.Equals(FVector(0,-3650,-220),.1)) Passage=L;
    }
    if (!Mouth || !Passage)
    {
        UE_LOG(LogTemp,Warning,TEXT("JC_YINDENG_SKIP original lights not found"));
        return;
    }

    Mouth->SetIntensity(39.f);
    Mouth->SetLightColor(FLinearColor(1.f,.71f,.43f));
    Mouth->SetAttenuationRadius(532.f);
    Passage->SetIntensity(178.f);
    Passage->SetLightColor(FLinearColor(.61f,.81f,1.f));
    Passage->SetAttenuationRadius(581.f);

    // Dress the two existing door frames. Decor(Arch) would add another
    // camera blocker. Keep the original passage width and collision owners.
    for (double Y : {-2950.,-3650.})
    {
        auto* DoorFrame=Make(Arch);
        DoorFrame->SetWorldTransform(FTransform(FRotator(0,90,0),FVector(0,Y,-700),FVector(.94,1.02,1.25)));
        DoorFrame->SetCastShadow(false);
    }
    // Place the foot on tread 20 (80 cm run, 28 cm drop). Limit each pool
    // of light to the stair, well below the top of the retaining wall.
    for (int Sign : {-1,1})
    {
        const FVector Foot(Sign*238.,-2640.,-560.);
        Decor(Lantern,Foot,90,.83);
        Glow(Foot+FVector(-Sign*29.,0,100),Honey,154,327);
    }
    UE_LOG(LogTemp,Display,TEXT("JC_YINDENG lamps=2 arches=2 mouth=%.1f passage=%.1f"),
        Mouth->Intensity,Passage->Intensity);
}

void AWaterPalace::Build(bool GuideDescent,bool AlignCanal,UMaterialInterface* WetStone)
{
    AlignedCanal=AlignCanal;
    BuildShrine();
    BuildCanal(WetStone);
    if (GuideDescent)
    {
        LightDescent();
        if (JinCiGarden::Variant().Xiejie) DressDescent();
    }
    BuildingFloor=2;
    BuildGallery();
    BuildingFloor=3;
    BuildCistern();
    BuildingFloor=0;
    for (int I=0;I<6;I++)
    {
        if (I<5) Figures.Add(Make(I==4 ? Chime : Shade));
        Rim.Add(Make(Halo,Red));
        Clock.Add(Make(Halo));
        Wake.Add(Make(Tide));
    }
    MireReady=Creature.Bind(Mire);
    if (!MireReady) UE_LOG(LogTemp,Error,TEXT("JC_FAIL mire rig"));
    for (int I=0;I<8;I++) Fan.Add(Make(Halo,Red));
    for (int I=0;I<11;I++)
    {
        Marks.Add(Make(Tide));
        Indicators.Add(Make(Halo));
    }
}

#if !UE_BUILD_SHIPPING
void AWaterPalace::ShowStudyWater(bool Show)
{
    Pool->SetVisibility(Show);
}
#endif

void AWaterPalace::Refresh(int Floor,bool Exposed,bool Collected,const JinCi::Shrine& Puzzle,
                           const JinCi::Undercurrent& Sounds,float Now,float Flow,float CarHeight,
                           const JinCi::CupStream* Stream)
{
    // Keep the landing collision live across teleports. HiddenInGame is independent
    // of the camera blockers' visibility and the lift/reward's own puzzle flags.
    const int Chamber=Exposed && (Floor==2 || Floor==3) ? Floor : 0;
    if (Chamber!=VisibleFloor)
    {
        if (VisibleFloor)
            for (auto* Part : Chambers[VisibleFloor-2]) Part->SetHiddenInGame(true);
        if (Chamber)
            for (auto* Part : Chambers[Chamber-2]) Part->SetHiddenInGame(false);
        VisibleFloor=Chamber;
    }
    auto Draw=[](Mesh* Part,bool On,FVector P,double Yaw,double Scale)
    {
        if (On) Part->SetWorldTransform(FTransform(FRotator(0,Yaw,0),P,FVector(Scale)));
        if (Part->IsVisible()!=On) Part->SetVisibility(On);
    };
    for (int I=0;I<4;I++) Channels[I]->SetVisibility(Palace::Channel(I,Puzzle));
    const double Surface=Sounds.Height();
    if (Chamber==3)
    {
        for (int I=0;I<2;I++)
        {
            const double Turns=I==Sounds.Level && Sounds.Drain>0 ? FMath::SmoothStep(0.,3.,3.-Sounds.Drain) : 0.;
            Wheels[I]->SetWorldRotation(FRotator(0,90,720*Turns*(I ? -1 : 1)));
        }
        Pool->SetWorldTransform(FTransform(FRotator::ZeroRotator,Palace::Third+FVector(0,0,Surface-6),FVector(36,36,.12)));
        if (CarvedCistern() && LastWaterline!=float(Surface))
        {
            LastWaterline=float(Surface);
            for (const auto& Pair:TidalSurfaces)
                Pair.Value->SetScalarParameterValue(TEXT("Waterline"),LastWaterline);
#if !UE_BUILD_SHIPPING
            if (Surface==240 || Surface==110 || Surface==-30)
                UE_LOG(LogTemp,Display,TEXT("JC_TARN_LINE level=%d"),int32(Surface));
#endif
        }
    }
    else if (Chamber==2)
    {
        Flood->SetWorldTransform(FTransform(FRotator::ZeroRotator,Palace::Second+FVector(0,0,6-35*Flow),FVector(16,16,.12)));
        if (SurgeWater && GalleryWater)
        {
            static const FName Names[]={TEXT("WestSurge"),TEXT("EastSurge")};
            for (int I=0;I<2;++I)
            {
                const auto Wave=Sounds.GallerySurge(2+I,Flow);
                const FLinearColor Value(Wave.X,Wave.Y,Wave.Time,Wave.Radius);
                if (LastSurge[I]==Value) continue;
                GalleryWater->SetVectorParameterValue(Names[I],Value);
                LastSurge[I]=Value;
            }
        }
        const float Fill[]={(Stream ? Stream->Large(Puzzle) : Puzzle.Large)/5.f,
                            (Stream ? Stream->Small(Puzzle) : Puzzle.Small)/3.f};
        for (int I=0;I<2;++I)
        {
            if (!BowlWater[I] || LastFill[I]==Fill[I]) continue;
            const double Z=JinCi::BowlProfile::Height(Fill[I]);
            const double Radius=JinCi::BowlProfile::Radius(Z)+.08;
            BowlWater[I]->SetVectorParameterValue(TEXT("Level"),FLinearColor(Z,Radius,Fill[I],0));
            LastFill[I]=Fill[I];
        }
    }
    const auto& Boss=Sounds.Foes[5];
    for (int K=0;K<Fan.Num();K++)
    {
        const float Alpha=(K+1.f)/9;
        Draw(Fan[K],Floor==3 && Boss.Fan && Boss.Mist>0 && Boss.Warning>0,
            Palace::Third+FVector(FMath::Lerp(Boss.X,Boss.AimX,Alpha),
                FMath::Lerp(Boss.Y,Boss.AimY,Alpha),Surface+8+K*.9),0,1.2*Alpha);
    }
    for (int I=0;I<6;I++)
    {
        const auto& F=Sounds.Foes[I];
        const auto O=Palace::Origin(Palace::Zone(I));
        const bool Active=Exposed && Floor==Palace::Zone(I) && F.Mist>0;
        const bool Show=Active && F.Warning>0;
        if (I==5)
        {
            if (Mire->IsVisible()!=Active) Mire->SetVisibility(Active && MireReady);
            if (Active && MireReady) Creature.Animate(Mire,F,O,Now,Surface);
        }
        else
        {
            const double Z=(I>1 ? 28. : 14.)+8+7*FMath::Sin(2.9*Now+I);
            Draw(Figures[I],Active,O+FVector(F.X,F.Y,Z),F.Yaw,I<2 ? .78 : 1.);
        }
        const double H=I==5 ? FMath::Max(14.,Surface+7) : I>1 ? 27. : 14.;
        const FVector Aim=O+FVector(F.AimX,F.AimY,I==5 && Sounds.Level<2 ? FMath::Max(H,F.AimY>=885 || (F.AimX>980 && F.AimY>=320) ? 279. : F.AimX<-980 && F.AimY>=320 ? 159. : H) : H);
        const double Radius=F.Radius/100.;
        Draw(Rim[I],Show,Aim,0,Radius);
        Draw(Clock[I],Show,Aim+FVector(0,0,2),Now*55,Radius*FMath::Max(.06f,F.Warning/FMath::Max(.01f,F.Duration)));
        Draw(Wake[I],Active && (I!=5 || Sounds.Level<2 || Sounds.Open()),
             O+FVector(F.X,F.Y,H),-Now*45,(I==5 ? 2.4 : .76)+.12*FMath::Sin(Now*4));
    }
    auto Marker=[&](int Index, bool On, FVector At, float Scale=1)
    {
        const double Phase=FMath::Frac(Now*.67);
        Draw(Marks[Index],On,At+FVector(0,0,8),Now*15,1.32*Scale);
        Draw(Indicators[Index],On,At+FVector(0,0,17+68*Phase),-Now*50,(1.15-.72*Phase)*Scale);
    };
    Marker(0,Exposed,CanalEntry());
    Marker(1,Floor==1,Palace::First+Palace::Branch,.65);
    Marker(2,Floor==2,Palace::Second+Palace::Upstairs);
    Marker(3,Floor==2 && !Stream && !Puzzle.Solved(),Palace::Second+Palace::Cups);
    Marker(4,Floor==2 && Flow>=1,Palace::Second+Palace::Descent);
    Marker(5,Floor==3,Palace::Third+Palace::Back);
    Marker(6,Floor==3 && Sounds.Level==0 && Sounds.Drain<=0,Palace::Third+Palace::West);
    Marker(7,Floor==3 && Sounds.Level==1 && Sounds.Drain<=0,Palace::Third+Palace::East);
    const FVector Landing=Palace::Third+Palace::Lift+FVector(0,0,CarHeight);
    Marker(8,Floor==3 && Sounds.Won(),Palace::Third+Palace::Lift,CarHeight>0 ? .8 : 1.35);
    if (Chamber==3)
    {
        const bool Visible=Sounds.Won() && CarHeight<285.f;
        Car->SetVisibility(Visible);
        Trim->SetVisibility(Visible);
        if (Sounds.Won())
        {
            Car->SetWorldTransform(FTransform(FRotator::ZeroRotator,Landing-FVector(0,0,20),FVector(3.98,3.98,.44)));
            Trim->SetWorldTransform(FTransform(FRotator::ZeroRotator,Landing-FVector(0,0,9),FVector(4.04,4.04,.048)));
        }
    }
    Marker(9,Exposed && Sounds.Won(),Palace::Landing,CarHeight>=285.f ? 1.25 : .8);
    Marker(10,Floor==3 && !Collected && Sounds.Won(),Palace::Third+Palace::Reward,.77);
    Draw(Reward,Floor==3 && Sounds.Won() && !Collected,Palace::Third+Palace::Reward+FVector(0,0,36+6*FMath::Sin(3*Now)),Now*50,1.05);
    Draw(LightColumn,Floor==3 && Sounds.Open(),Palace::Third+FVector(0,0,OldCistern() ? 186 : 225),Now*40,1.08);
}
