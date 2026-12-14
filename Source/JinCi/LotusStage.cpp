#include "LotusStage.h"
#include "YiJiangPose.h"
#include "AltarView.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace Lotus
{
    enum Model { Figure, Base, Leaf, Clasp, Pool, Visage, GraceL, GraceR, EddyL, EddyR, DropLamp,
                 GoldRing, GreenRing, Dragon, PlaneBox, Wedge, Spill, ModelCount };
    enum Finish { CleanWater, SiltWater, Glint, MaterialCount };
}

const TCHAR* ALotusStage::FigureFolder() const
{
    if (OriginalGold) return TEXT("/Game/Regalia/");
    if (LotusGold) return TEXT("/Game/Lotus/");
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldXuanbo")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiXuanboReel"))) return TEXT("/Game/Xuanbo/");
#endif
    return TEXT("/Game/Chengyi/");
}

ALotusStage::ALotusStage()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("LotusCore")));
    if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportSanctum"))) return;
#if !UE_BUILD_SHIPPING
    OriginalGold=FParse::Param(FCommandLine::Get(),TEXT("JinCiOldRegalia"));
    LotusGold=FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLotus")) ||
              FParse::Param(FCommandLine::Get(),TEXT("JinCiLotusReel"));
#endif
    for (const TCHAR* Name : {TEXT("/Game/Xuanbo/SM_YiVesture"),TEXT("/Game/Sanctum/SM_Throne"),
        TEXT("/Game/Sanctum/SM_Petal"),TEXT("/Game/Sanctum/SM_Lock"),TEXT("/Game/Xuanbo/SM_YiSpate"),
        TEXT("/Game/Xuanbo/SM_YiVisage"),TEXT("/Game/Xuanbo/SM_YiGraceL"),TEXT("/Game/Xuanbo/SM_YiGraceR"),
        TEXT("/Game/Xuanbo/SM_YiEddyL"),TEXT("/Game/Xuanbo/SM_YiEddyR"),TEXT("/Game/Xuanbo/SM_YiSpring"),
        TEXT("/Game/Pilgrim/SM_Halo"),TEXT("/Game/Pilgrim/SM_Tide"),TEXT("/Game/Loom/SM_MulingWeight"),
        TEXT("/Engine/BasicShapes/Cube"),TEXT("/Game/Pilgrim/SM_SealPlinth"),TEXT("/Game/Altar/SM_AltarSpill")})
    {
        const FString Path=FString(Name).Replace(TEXT("/Game/Xuanbo/"),FigureFolder());
        ConstructorHelpers::FObjectFinder<UStaticMesh> Asset(*Path);
        Shapes.Add(Asset.Object);
    }
    const bool Old=AltarView::Original();
    for (const TCHAR* Name : {Old ? TEXT("/Game/Sanctum/M_ClearTide") : (AltarView::Qiguang() ? TEXT("/Game/Qiguang/M_ClearPool") : AltarView::Zhaoying() ? TEXT("/Game/Zhaoying/M_ClearPool") : TEXT("/Game/Altar/M_ClearPool")),
        Old ? TEXT("/Game/Regalia/M_InkCrest") : (AltarView::Qiguang() ? TEXT("/Game/Qiguang/M_InkPool") : AltarView::Zhaoying() ? TEXT("/Game/Zhaoying/M_InkPool") : TEXT("/Game/Altar/M_InkPool")),
        TEXT("/Game/Blockout/MI_Wind")})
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
    M->SetCastShadow(Id<=Lotus::GraceR);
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
    Head=Create(Visage);
    Spring=Create(DropLamp);
    Arms[0]=Create(GraceL);
    Arms[1]=Create(GraceR);
    Eddies[0]=Create(EddyL);
    Eddies[1]=Create(EddyR);
    for (const auto* Part : {Idol,Head,Spring,Arms[0],Arms[1],Stain,Eddies[0],Eddies[1]})
        if (!Part->IsRegistered() || Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
            Part->GetGenerateOverlapEvents()) return false;
    const FString RootPath=FigureFolder();
    for (const auto* Part : {Idol,Head,Spring,Arms[0],Arms[1],Stain,Eddies[0],Eddies[1]})
        if (!Part->GetStaticMesh()->GetPathName().StartsWith(RootPath)) return false;
    UE_LOG(LogTemp,Display,TEXT("JC_REGALIA ready=1 meshes=8 radius=%.0f source=%s"),CoreBlock->GetUnscaledCapsuleRadius(),*RootPath);
    for (auto& P:Petals) P=Create(Leaf);
    for (auto& P:Flood) P=Create(PlaneBox,SiltWater);
    if (!AltarView::Original())
    {
        for (auto& P:Falls)
        {
            P=Create(Spill);
            if (P->GetCollisionEnabled()!=ECollisionEnabled::NoCollision || P->GetGenerateOverlapEvents()) return false;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_SILL spill=2 collision=0 tide=%s"),*Surfaces[SiltWater]->GetPathName());
    }
    for (auto& P:Pads) P=Create(GreenRing);
    for (auto& P:Foam) P=Create(PlaneBox,Glint);
    Edge=Create(GoldRing);
    Ring=Create(GreenRing);
    Halo=Create(GreenRing);
    Afterglow=Create(GoldRing);
    Impact=Create(GreenRing);
    Pillar=Create(Dragon);
    if (Pillar->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
        Pillar->GetGenerateOverlapEvents()) return false;
    Bronze=Create(Wedge);
    Heart=Create(GreenRing);
    Glow=NewObject<UPointLightComponent>(this);
    Glow->SetupAttachment(RootComponent);
    Glow->SetRelativeLocation(Center+FVector(-267,139,330));
    Glow->SetMobility(EComponentMobility::Movable);
    Glow->SetLightColor(FLinearColor(1,.75,.43));
    Glow->SetAttenuationRadius(557);
    Glow->SetSourceRadius(32);
    Glow->SetCastShadows(false);
    Glow->SetIntensity(OriginalGold ? 3650 : 3260);
    Glow->RegisterComponent();
    // Confine the cool light to the lamp and wet relief in front of it.
    SpringLight=NewObject<UPointLightComponent>(this);
    SpringLight->SetupAttachment(RootComponent);
    SpringLight->SetRelativeLocation(Center+FVector(-191,-39,226));
    SpringLight->SetMobility(EComponentMobility::Movable);
    SpringLight->SetLightColor(FLinearColor(.48,.82,1));
    SpringLight->SetSourceRadius(21);
    SpringLight->SetAttenuationRadius(283);
    SpringLight->SetCastShadows(false);
    SpringLight->SetIntensity(395);
    SpringLight->RegisterComponent();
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
    const double Face=180+1.4*FMath::Sin(T*.77);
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
    const auto Pose=JinCi::YiJiangPose::Sample(B,ImpactTime,PurifyTime);
    constexpr double Size=.86;
    const FVector Rise(0,0,1.5*FMath::Sin(T*1.24)+1.1*Bloom);
    const FQuat Facing=FRotator(0,Face,0).Quaternion();
    // All four FBX pieces share a rest frame. Rotate about the socket, then
    // carry the whole assembly by the same small drift, keeping the seat fixed.
    auto Pivot=[&](Piece* P,FVector Socket,FRotator Rotation)
    {
        const FQuat Q=Rotation.Quaternion();
        const FVector Offset=Facing.RotateVector((Socket-Q.RotateVector(Socket))*Size);
        Place(P,true,Rise+Offset,(Facing*Q).Rotator(),FVector(Size));
    };
    Place(Idol,true,Rise,{0,Face,0},FVector(Size));
    Pivot(Head,{0,0,465},{-Pose.Bow+.75*FMath::Cos(.82*T),2.3*FMath::Sin(.65*T),.86*FMath::Sin(.58*T)});
    Place(Throne,true,{0,0,0},{0,180,0});
    Place(Lock,!Open && LotusAngle<.05f,{0,0,0},{0,180,0});
    // Fixed seal axis. The old hand-held flame is now suspended above the
    // front petal, clear of the fingers even while the mantle is lifting.
    Place(Spring,true,{-120,0,210+1.1*FMath::Sin(1.7*T)},{0,180,0},FVector(1.+.08*Bloom));
#if !UE_BUILD_SHIPPING
    if (ImpactTime>=.45 && ImpactTime-Dt<.45)
        UE_LOG(LogTemp,Display,TEXT("JC_REGALIA_STRIKE t=%.3f z=%.2f bow=%.2f"),
            ImpactTime,JinCi::YiJiangPose::DrumBase(ImpactTime),Pose.Bow);
#endif
    const bool Flow=Pose.Veil>.001;
    const double Sink=-(1.-Pose.Veil)*290.;
    Place(Stain,Flow,{0,0,Sink},{0,180+1.7*FMath::Sin(.84*T),0},FVector(Size));
    for (int I=0;I<2;++I)
    {
        const double Side=I ? -1. : 1.;
        const double Wave=FMath::Sin(T*1.46+Side*.91);
        Pivot(Arms[I],{0,55*Side,436},{1.5*Wave,Side*1.2*FMath::Cos(T*.76+Side),
            -Side*(Pose.Gesture+.97*Wave)});
        // Pressure travels from the impact into the short curl, then the tall one.
        // Only compress the waves. Their swept envelope remains inside the capsule.
        const double Dip=OriginalGold ? 0. : JinCi::YiJiangPose::Recoil(ImpactTime,I);
        const double Reach=1.+.085*Pose.Current+.014*Wave-Dip;
        Place(Eddies[I],Flow,{0,0,1.32*Sink},{0,180+Side*(2.7*Wave+1.1*Pose.Current),0},
              FVector(Size,Size,Size*Reach));
    }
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
        // The full-width crest rolls over the upper stone lip at y=450.
        // Scale only the visual nappe, never the supporting steps or the wet test.
        if (Falls[I])
        {
            const double FlowRate=FMath::Clamp((High-80.)/30.,0.,1.);
            Place(Falls[I],High>80,{0,Side*450.,H},{0,I ? 0. : 180.,0},
                  {1.,.15+.85*FMath::Sqrt(FlowRate),FMath::Max(.01,(High-H)/50.)});
        }
        Place(Foam[I],B.Fighting() && B.Time>=6 && B.Time<10 && (!Falls[I] || High<=80),
              {0,Side*446.,FMath::Max(80.,High)+4},{0,0,0},{29,.07,.045});
    }
    const bool Warn=B.Fighting() && B.Time<2;
    // Stay above the 80 cm treads and clear of the opened 241 cm petals.
    Circle(Edge,B.Fighting() && B.Time<5.65,{0,0,89},460,30*T);
    Circle(Ring,Warn,{0,0,96},460-104*B.Time,-67*T);
    Circle(Halo,Warn || Open,{0,0,Warn ? 96. : 125+Lift},Warn ? 252. : 163+3*FMath::Sin(4*T),-30*T);
    Circle(Afterglow,PurifyTime>=0 && PurifyTime<1.45f,{0,0,26+FMath::Max(0.,H)},195+715*PurifyTime,42*T);
    Place(Heart,Open,{-132,0,210},{90,0,0},FVector(.365+.018*FMath::Sin(5*T)));
    Place(Bronze,B.Clean && Clear,{-266,-186,6},{0,210,0},FVector(.64));
    const bool Drop=ImpactTime>=0 && ImpactTime<1.28f;
    // The relief drum has its origin at the base. Arrest it at the shell
    // above the crown. A ceiling-height cylinder used to swallow the face.
    const double Z=JinCi::YiJiangPose::DrumBase(ImpactTime);
    Place(Pillar,Drop,{0,0,Z},{0,175.+13.*ImpactTime,0},FVector(.91,.91,1.27));
    Circle(Impact,ImpactTime>=.42f && ImpactTime<=1.5f,{0,0,84},153+667*(ImpactTime-.42),100*T);
    Glow->SetLightColor(Clear ? FLinearColor(.47,.88,1) : FLinearColor(1,.635,.326));
    SpringLight->SetIntensity(365+148*Bloom+190*(1.-Pose.Veil));
    Glow->SetIntensity(3150+1440*Bloom+(Drop ? 4610*FMath::Max(0.,1.-FMath::Abs(ImpactTime-.45)*4) : 0.));
}
