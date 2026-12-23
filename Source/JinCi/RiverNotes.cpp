#include "RiverNotes.h"
#include "GardenEdition.h"
#include "CypressSites.h"
#include "Prologue.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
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
    if (JinCiGarden::Variant().Liumo)
    {
        Silk=Shapes[1]->GetMaterialIndex(TEXT("Silk"));
        auto* Stamped=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Liumo/M_LiumoPaper.M_LiumoPaper"));
        Prints=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Liumo/T_Liumo.T_Liumo"));
        if (Stamped && Prints && Silk!=INDEX_NONE)
        {
            for (int Id=0;Id<6;++Id)
            {
                auto* Mark=UMaterialInstanceDynamic::Create(Stamped,this);
                if (!Mark) break;
                Mark->SetScalarParameterValue(TEXT("Plate"),float(Id));
                Ink.Add(Mark);
            }
        }
        UE_LOG(LogTemp,Display,TEXT("JC_LIUMO atlas=%d plates=%d silk=%d"),int(Prints!=nullptr),Ink.Num(),Silk);
    }
    for (int Id=0;Id<6;++Id)
    {
        Paper[Id]=Make(1);
        Paper[Id]->SetWorldLocationAndRotation(River::Pages[Id],FRotator(0,River::Facing[Id],0));
        if (Ink.Num()==6)
        {
            // Bind once, before the first interaction. Revealing a rubbing
            // must never wait for a replacement material or a new PSO.
            Paper[Id]->SetMaterial(Silk,Ink[Id]);
            Paper[Id]->PrecachePSOs();
        }
        Halo[Id]=Make(3);
    }
    static_assert(UE_ARRAY_COUNT(Trees)==JinCiGarden::CypressCount);
    const int32 Spray=Shapes[2]->GetMaterialIndex(TEXT("Spray"));
    auto* East=JinCiGarden::Variant().Baiyi && Spray!=INDEX_NONE ?
        LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Baiyi/M_BaiyiSpray.M_BaiyiSpray"),nullptr,LOAD_NoWarn) : nullptr;
    uint32 Changed=0;
    int Id=0;
    for (;Id<JinCiGarden::CypressCount;++Id)
    {
        auto* Tree=Trees[Id]=Make(2);
        if (East && (Id%10==4 || Id%10==5))
        {
            Tree->SetMaterial(Spray,East);
            if (Tree->GetMaterial(Spray)==East) Changed|=1u<<Id;
            Tree->PrecachePSOs();
        }
        // Leave room for the wind displacement at the tips of the boughs.
        if (JinCiGarden::Variant().Baiyin) Tree->SetBoundsScale(1.01f);
        // Keep the shaded silhouette and all branch tiers. At 55 m only
        // the sub-pixel motion of the tips drops out of the velocity pass.
        if (JinCiGarden::Variant().Jinglang) Tree->SetWorldPositionOffsetDisableDistance(5500);
        Tree->SetWorldTransform(JinCiGarden::CypressPose(Id,JinCiGarden::Variant().Taigen));
    }
    UE_LOG(LogTemp,Display,TEXT("JC_BAIYI mask=%u material=%s lods=%d"),
        Changed,*GetNameSafe(East),Shapes[2]->GetNumLODs());
    if (JinCiGarden::Variant().Rangbai)
    {
        RindSlot=Shapes[2]->GetMaterialIndex(TEXT("Rind"));
        if (RindSlot!=INDEX_NONE)
            if (auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Baiyin/M_RangbaiRind.M_RangbaiRind")))
                Rind=UMaterialInstanceDynamic::Create(Material,this);
        UE_LOG(LogTemp,Display,TEXT("JC_RANGBAI_RIND bound=%d slot=%d"),int(Rind!=nullptr),RindSlot);
    }
    int32 Clear=0;
    for (const auto* Tree:Trees)
        if (Tree && Tree->IsRegistered() && Tree->GetCollisionEnabled()==ECollisionEnabled::NoCollision)
            ++Clear;
    UE_LOG(LogTemp,Display,TEXT("JC_BAIYIN_TREES count=%d nonblocking=%d"),Id,Clear);
    return Clear==UE_ARRAY_COUNT(Trees);
}

void ARiverNotes::RevealTrunk(FVector Eye,FVector Target,FVector ArmEnd)
{
    if (!Rind) return;
    // The static cypresses are separate from procedural beds. Keep their
    // original opaque bark unless the boom passes near a low trunk section.
    int32 Next=INDEX_NONE;
    if (Target.Z>3000.)
    {
        if (FVector::DistSquared(Eye,Target)>600.*600.) Eye=ArmEnd;
        for (int32 Id:JinCiGarden::PondCypresses)
        {
            const auto& Pose=Trees[Id]->GetComponentTransform();
            if (FVector::DistSquared2D(Target,Pose.GetLocation())>720.*720.) continue;
            // Include the edges of the silhouette and use hysteresis at the
            // edge of the view. The material performs the final per-pixel test.
            const double Pad=Id==Through ? 90. : 63.;
            for (const FVector& Local:JinCiGarden::RindAxis)
            {
                const FVector Point=Pose.TransformPosition(Local);
                const double Radius=Pad+JinCiGarden::CypressScale(Id)*(Local.Z<50. ? 92. : 76.);
                if (FMath::PointDistToSegmentSquared(Point,Eye,Target)<Radius*Radius ||
                    FMath::PointDistToSegmentSquared(Point,ArmEnd,Target)<Radius*Radius)
                {
                    Next=Id;
                    break;
                }
            }
            if (Next!=INDEX_NONE) break;
        }
    }
    if (Through!=Next)
    {
        if (Through!=INDEX_NONE) Trees[Through]->SetMaterial(RindSlot,nullptr);
        Through=Next;
        if (Next!=INDEX_NONE) Trees[Next]->SetMaterial(RindSlot,Rind);
    }
    if (Through==INDEX_NONE || Target.Equals(LastTarget,.01)) return;
    Rind->SetVectorParameterValue(TEXT("SightTarget"),FLinearColor(Target.X,Target.Y,Target.Z,0));
    LastTarget=Target;
}

FTransform ARiverNotes::PaperPose() const
{
    return Puppet ? Puppet->GetComponentTransform() : FTransform::Identity;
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
        if (!Grove) RevealTrunk(FVector::ZeroVector,FVector::ZeroVector,FVector::ZeroVector);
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
        // The journal owns the state. A new journey or an earlier save
        // must remove impressions even on desks which are currently hidden.
        const uint8 Bit=uint8(1u<<Id);
        if (Ink.Num()==6 && bool(Printed & Bit)!=Progress.Has(Id))
        {
            Ink[Id]->SetScalarParameterValue(TEXT("Printed"),Progress.Has(Id) ? 1.f : 0.f);
            Printed^=Bit;
            UE_LOG(LogTemp,Display,TEXT("JC_LIUMO_PAPER id=%d ink=%d visible=%d"),Id,int(Progress.Has(Id)),int(Visible));
        }
        Show(Paper[Id],Visible);
        Place(Halo[Id],Visible && !Progress.Has(Id),River::Pages[Id]+FVector(0,0,96+4*Rise),
            {0,T*41+36*Id,0},.26);
    }
}
