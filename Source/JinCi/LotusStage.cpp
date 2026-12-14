#include "LotusStage.h"
#include "Sanctum.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace Lotus
{
    enum Model { Figure, Base, Leaf, Clasp, Pool, GoldRing, GreenRing, Disc, PlaneBox, Wedge, ModelCount };
    enum Finish { CleanWater, SiltWater, Wood, Brass, Lapis, Glint, Copper, MaterialCount };
}

ALotusStage::ALotusStage()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("LotusCore")));
    if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportSanctum"))) return;
    for (const TCHAR* Name : {TEXT("/Game/Sanctum/SM_YiJiang"),TEXT("/Game/Sanctum/SM_Throne"),
        TEXT("/Game/Sanctum/SM_Petal"),TEXT("/Game/Sanctum/SM_Lock"),TEXT("/Game/Sanctum/SM_Silt"),
        TEXT("/Game/Pilgrim/SM_Halo"),TEXT("/Game/Pilgrim/SM_Tide"),TEXT("/Engine/BasicShapes/Cylinder"),
        TEXT("/Engine/BasicShapes/Cube"),TEXT("/Game/Pilgrim/SM_SealPlinth")})
    {
        ConstructorHelpers::FObjectFinder<UStaticMesh> Asset(Name);
        Shapes.Add(Asset.Object);
    }
    for (const TCHAR* Name : {TEXT("/Game/Sanctum/M_ClearTide"),TEXT("/Game/Sanctum/M_BlackTide"),
        TEXT("/Game/Detail/Materials/M_Posts"),TEXT("/Game/Detail/Materials/M_Gilt"),
        TEXT("/Game/Blockout/MI_Jade"),TEXT("/Game/Blockout/MI_Wind"),TEXT("/Game/Blockout/MI_Gold")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Asset(Name);
        Surfaces.Add(Asset.Object);
    }
}

UStaticMeshComponent* ALotusStage::Create(int Id,int Paint)
{
    auto* M=NewObject<UStaticMeshComponent>(this);
    M->SetupAttachment(RootComponent);
    M->SetMobility(EComponentMobility::Movable);
    M->SetStaticMesh(Shapes[Id]);
    if (Paint>=0) M->SetMaterial(0,Surfaces[Paint]);
    M->SetCanEverAffectNavigation(false);
    M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    M->SetGenerateOverlapEvents(false);
    M->SetCastShadow(Id<=Lotus::Pool);
    M->SetVisibility(false);
    M->RegisterComponent();
    return M;
}

bool ALotusStage::Build()
{
    using namespace Lotus;
    if (Throne) return true;
    if (Shapes.Num()!=ModelCount || Surfaces.Num()!=MaterialCount ||
        Shapes.Contains(nullptr) || Surfaces.Contains(nullptr)) return false;
    auto* CoreBlock=NewObject<UCapsuleComponent>(this);
    CoreBlock->SetupAttachment(RootComponent);
    CoreBlock->SetRelativeLocation(Center+FVector(0,0,180));
    CoreBlock->InitCapsuleSize(205,377);
    CoreBlock->SetCanEverAffectNavigation(false);
    CoreBlock->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    CoreBlock->SetCollisionResponseToAllChannels(ECR_Ignore);
    CoreBlock->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    CoreBlock->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
    CoreBlock->SetGenerateOverlapEvents(false);
    CoreBlock->CanCharacterStepUpOn=ECB_No;
    CoreBlock->RegisterComponent();

    Idol=Create(Figure);
    Throne=Create(Base);
    Lock=Create(Clasp);
    Stain=Create(Pool);
    for (auto& P:Petals) P=Create(Leaf);
    for (auto& P:Flood) P=Create(PlaneBox,SiltWater);
    for (auto& P:Pads) P=Create(GreenRing);
    for (auto& P:Foam) P=Create(PlaneBox,Glint);
    Edge=Create(GoldRing);
    Ring=Create(GreenRing);
    Halo=Create(GreenRing);
    Afterglow=Create(GoldRing);
    Impact=Create(GreenRing);
    Pillar=Create(Disc,Wood);
    for (int I=0;I<7;I++) Bands[I]=Create(Disc,I%3 ? Brass : Lapis);
    Bronze=Create(Wedge);
    Heart=Create(GreenRing);
    Glow=NewObject<UPointLightComponent>(this);
    Glow->SetupAttachment(RootComponent);
    Glow->SetRelativeLocation(Center+FVector(-369,136,390));
    Glow->SetMobility(EComponentMobility::Movable);
    Glow->SetLightColor(FLinearColor(1,.75,.43));
    Glow->SetAttenuationRadius(810);
    Glow->SetCastShadows(false);
    Glow->SetIntensity(3650);
    Glow->RegisterComponent();
    return true;
}

void ALotusStage::Refresh(const JinCi::Sanctum& B,float Clock,float Dt)
{
    using namespace Lotus;
    if (!Throne) return;
    const bool Done=B.Won();
    const bool Broken=B.Broken && B.State!=JinCi::SanctumState::Defeat;
    const bool Open=B.Open() || Broken || Done;
    const bool Clear=(B.Clean && B.State!=JinCi::SanctumState::Defeat) || Done;
    const double T=Clock;
    const double Face=180+2.5*FMath::Sin(T*.77);
    auto Place=[](Piece* P,bool Show,FVector Offset,FRotator R=FRotator::ZeroRotator,FVector Scale=FVector::OneVector)
    {
        if (Show) P->SetWorldTransform(FTransform(R,Lotus::Center+Offset,Scale));
        if (P->IsVisible()!=Show) P->SetVisibility(Show);
    };
    auto Circle=[&](Piece* P,bool Show,FVector Offset,double Radius,double Angle)
    {
        Place(P,Show,Offset,{0,Angle,0},FVector(FMath::Max(.01,Radius*.01)));
    };
    LotusAngle=FMath::FInterpConstantTo(LotusAngle,Open ? 1.f : 0.f,Dt,2.9f);
    const float Bloom=FMath::SmoothStep(0.f,1.f,LotusAngle);
    if (Broken && !WasBroken) ImpactTime=0;
    if (Clear && !WasClean) PurifyTime=0;
    if (!Broken) ImpactTime=-1;
    if (!Clear) PurifyTime=-1;
    if (ImpactTime>=0) ImpactTime+=Dt;
    if (PurifyTime>=0) PurifyTime+=Dt;
    if (Clear!=WasClean)
        for (auto* Water:Flood) Water->SetMaterial(0,Surfaces[Clear ? CleanWater : SiltWater]);
    WasClean=Clear;
    WasBroken=Broken;
    const double Lift=4*FMath::Sin(T*2.3)+2*Bloom;
    Place(Idol,true,{0,0,114+Lift},{0,Face,0});
    Place(Throne,true,{0,0,0},{0,180,0});
    Place(Lock,!Open && LotusAngle<.05f,{0,0,0},{0,180,0});
    Place(Stain,!Clear || PurifyTime<.8f,{0,0,-(Clear ? 165*FMath::SmoothStep(0.f,.8f,PurifyTime) : 0.)},
        {0,180+4*FMath::Sin(.84*T),0});
    for (int I=0;I<8;I++)
    {
        const double A=45.*I;
        Place(Petals[I],true,FRotator(0,A,0).Vector()*124+FVector(0,0,42),{-66.*Bloom,A,0});
    }
    const auto H=B.WaterHeight(0);
    Place(Flood[1],H>0,{0,0,H-70},{0,0,0},{31,9,1.4});
    for (int I=0;I<2;I++)
    {
        const int Side=I==0 ? -1 : 1;
        const double High=B.WaterHeight(Side);
        Place(Flood[I*2],High>80,{0,850.*Side,High-70},{0,0,0},{31,8,1.4});
        const bool Safe=B.Fighting() && (!B.SafeSide() || B.SafeSide()==Side);
        Circle(Pads[I],Safe,{-360,Side*640.,87},144+9*FMath::Sin(3*T),Side*33*T);
        Place(Foam[I],B.Fighting() && B.Time>=6 && B.Time<10,{0,Side*446.,FMath::Max(80.,High)+4},
            {0,0,0},{29,.07,.045});
    }
    const bool Warn=B.Fighting() && B.Time<2;
    // Stay above the 80 cm treads and clear of the opened 241 cm petals.
    Circle(Edge,B.Fighting() && B.Time<5.65,{0,0,89},460,30*T);
    Circle(Ring,Warn,{0,0,96},460-104*B.Time,-67*T);
    Circle(Halo,Warn || Open,{0,0,Warn ? 96. : 125+Lift},Warn ? 252. : 163+3*FMath::Sin(4*T),-30*T);
    Circle(Afterglow,PurifyTime>=0 && PurifyTime<1.45f,{0,0,26+FMath::Max(0.,H)},195+715*PurifyTime,42*T);
    Place(Heart,Open,{-139,0,154+Lift},{90,0,0},FVector(.41+.035*FMath::Sin(5*T)));
    Place(Bronze,B.Clean && Clear,{-266,-186,6},{0,210,0},FVector(.64));
    const bool Drop=ImpactTime>=0 && ImpactTime<1.28f;
    const double Z=384+829*(1-FMath::SmoothStep(0.f,.45f,ImpactTime))+1070*FMath::SmoothStep(.54f,1.28f,ImpactTime);
    Place(Pillar,Drop,{0,0,Z},{0,0,0},{1.73,1.73,5.92});
    for (int I=0;I<7;I++)
        Place(Bands[I],Drop,{0,0,Z-289+I*34},{0,16*T,0},{1.83,1.83,I==0 ? .18 : .068});
    Circle(Impact,ImpactTime>=.42f && ImpactTime<=1.5f,{0,0,84},153+667*(ImpactTime-.42),100*T);
    Glow->SetLightColor(Clear ? FLinearColor(.45,.94,1) : FLinearColor(1,.75,.43));
    Glow->SetIntensity(3450+1460*Bloom+(Drop ? 3290*FMath::Max(0.,1.-FMath::Abs(ImpactTime-.45)*4) : 0.));
}
