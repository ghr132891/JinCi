#include "RiverNotes.h"
#include "GardenEdition.h"
#include "Prologue.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

ARiverNotes::ARiverNotes()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("TravellersBook")));
    if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim"))) return;
    const auto& Style=JinCiGarden::Variant();
    const TCHAR* Cypress=Style.Baiyin ? TEXT("/Game/Baiyin/SM_BaiyinCypress") :
        Style.Qingbo ? TEXT("/Game/Qingbo/SM_QingboCypress") : TEXT("/Game/Prelude/SM_Cypress");
    for (const TCHAR* Path : {TEXT("/Game/Prelude/SM_Paper"),TEXT("/Game/Prelude/SM_Rubbing"),
        Cypress,TEXT("/Game/Pilgrim/SM_Halo"),TEXT("/Game/Pilgrim/SM_Tide")})
    {
        ConstructorHelpers::FObjectFinder<UStaticMesh> Asset(Path);
        Shapes.Add(Asset.Object);
    }
}

UStaticMeshComponent* ARiverNotes::Make(int Model)
{
    auto* M=NewObject<UStaticMeshComponent>(this);
    M->SetupAttachment(RootComponent);
    M->SetMobility(EComponentMobility::Movable);
    M->SetStaticMesh(Shapes[Model]);
    M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    M->SetCanEverAffectNavigation(false);
    M->SetGenerateOverlapEvents(false);
    M->SetCastShadow(Model<3);
    M->SetVisibility(false);
    M->RegisterComponent();
    return M;
}

bool ARiverNotes::Build()
{
    if (Shapes.Num()!=5 || Shapes.Contains(nullptr)) return false;
    UE_LOG(LogTemp,Display,TEXT("JC_QINGBO_TREES model=%s"),*Shapes[2]->GetName());
    Puppet=Make(0);
    Glint=Make(4);
    Ring=Make(3);
    Wave=Make(4);
    Back=Make(3);
    constexpr float Facing[]={90,-90,-90,160,90,-90};
    for (int Id=0;Id<6;++Id)
    {
        Paper[Id]=Make(1);
        Paper[Id]->SetWorldLocationAndRotation(River::Pages[Id],FRotator(0,Facing[Id],0));
        Halo[Id]=Make(3);
    }
    int Id=0;
    for (double Side:{-1.,1.})
    {
        for (const auto Point:{FVector(-28730,1710,0),FVector(-26124,1855,0),FVector(-23530,1587,0),
            FVector(-21495,1792,0),FVector(-14660,1920,0),FVector(-11030,1835,0),FVector(-15160,3700,0),
            FVector(-10210,3700,0),FVector(-15100,6865,0),FVector(-10200,6832,0)})
        {
            auto* Tree=Trees[Id]=Make(2);
            // Leave room for the wind displacement at the tips of the boughs.
            if (JinCiGarden::Variant().Baiyin) Tree->SetBoundsScale(1.01f);
            Tree->SetWorldTransform(FTransform(FRotator(0,137.51*Id,0),
                FVector(Point.X+Side*91.,Point.Y*Side,3598),FVector(.69+.06*((Id*3)%7))));
            ++Id;
        }
    }
    int32 Clear=0;
    for (const auto* Tree:Trees)
        if (Tree && Tree->IsRegistered() && Tree->GetCollisionEnabled()==ECollisionEnabled::NoCollision)
            ++Clear;
    UE_LOG(LogTemp,Display,TEXT("JC_BAIYIN_TREES count=%d nonblocking=%d"),Id,Clear);
    return Clear==UE_ARRAY_COUNT(Trees);
}

void ARiverNotes::Refresh(const JinCi::Prologue& Progress,bool Approach,bool Low,float Clock)
{
    if (!Puppet) return;
    const double T=Clock;
    auto Show=[](Part* Obj,bool Visible)
    {
        if (Obj->IsVisible()!=Visible) Obj->SetVisibility(Visible);
    };
    auto Place=[&](Part* Obj,bool Visible,FVector P,FRotator R,double Scale)
    {
        if (Visible) Obj->SetWorldTransform(FTransform(R,P,FVector(Scale)));
        Show(Obj,Visible);
    };
    if (Grove!=Approach)
    {
        Grove=Approach;
        for (auto* Tree:Trees) Show(Tree,Grove);
    }
    const auto D=River::Paper;
    const double Rise=FMath::Sin(2.34*T);
    Place(Puppet,Approach,D+FVector(0,0,11+Rise*6),{0,180+5*FMath::Sin(T*1.54),2*Rise},1);
    Place(Glint,Approach,D+FVector(-21,0,110+Rise*6),{90,0,33*T},.29+.012*Rise);
    const double Phase=Progress.Warning/Progress.Duration;
    Place(Ring,Approach,D+FVector(0,0,12),{0,28*T,0},1.31);
    Place(Wave,Approach && Progress.Warning>0,D+FVector(0,0,15),{0,-32*T,0},1.31+3.1*Phase);
    Place(Back,true,(Approach ? River::Exit : River::Return)+FVector(0,0,7),{0,-28*T,0},1.26);
    for (int Id=0;Id<6;Id++)
    {
        const bool Visible=(Id<2)==Approach && (Id<3 || Low);
        Show(Paper[Id],Visible);
        Place(Halo[Id],Visible && !Progress.Has(Id),River::Pages[Id]+FVector(0,0,96+4*Rise),
            {0,T*41+36*Id,0},.26);
    }
}
