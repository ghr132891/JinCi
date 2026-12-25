#include "GateProcession.h"
#include "GateWatch.h"
#include "Zhadao.h"
#include "Beilang.h"
#include "Houquan.h"
#include "Xiumu.h"
#include "GardenEdition.h"
#include "Longchu.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace Procession
{
    enum Shape { BellBody, Listener, Aureole, Current, Lion, Plinth, Mount, Paddle, Strip, ShapeCount };
    enum Finish { Amber, Azure, Vermilion, Ink, FinishCount };
    const FVector Upper(3090,2350,1400), Lower(3100,610,150), Stone(3250,0,0);

    // Project the two fixed circles onto each tread, continue over the
    // vertical stone faces, and cache the transforms. Keep the same XY radii
    // as the existing sluice test. Attack telegraphs still sample separately.
    static TArray<FTransform> Inlay(double Radius,double Width)
    {
        TArray<FTransform> Result;
        auto Connect=[&](FVector A,FVector B)
        {
            const FVector D=B-A;
            Result.Emplace(D.Rotation().Quaternion(),(A+B)*.5,FVector(D.Size()+1.2,Width,2.8)*.01);
        };
        // The second riser is recessed under the overhanging coping.
        // Return along its underside before climbing the outer nose.
        const double X[]={Stone.X-Radius,3096.2,3142.3,3129.2,3143.2,Stone.X+Radius};
        constexpr double Heights[]={38.6,68.6,111.1,151.4,161.8};
        for (double Side:{-1.,1.})
        {
            for (int32 I=0;I<int32(UE_ARRAY_COUNT(Heights));++I)
            {
                const double Start=FMath::Acos((X[I]-Stone.X)/Radius);
                const double End=FMath::Acos((X[I+1]-Stone.X)/Radius);
                const int32 Count=FMath::CeilToInt(FMath::Abs(Start-End)*36./UE_DOUBLE_PI);
                auto Sample=[&](double Angle)
                {
                    return Stone+FVector(Radius*FMath::Cos(Angle),Side*Radius*FMath::Sin(Angle),Heights[I]);
                };
                auto A=Sample(Start);
                if (I>0) Connect(A,FVector(A.X,A.Y,Heights[I-1]));
                for (int32 J=1;J<=Count;++J)
                {
                    const auto B=Sample(FMath::Lerp(Start,End,double(J)/Count));
                    Connect(A,B);
                    A=B;
                }
            }
        }
        return Result;
    }

    // Ground marks follow the stairs instead of disappearing into an upper
    // tread. The visible stone apron on the detailed map begins at x=3145.
    double Surface(double X,double Y,bool Basin)
    {
        if (Basin)
        {
            const double V=FMath::Abs(Y);
            if (FMath::Abs(FMath::Abs(X)-1450.)<=235 && V>=310 && V<=1810)
                return -672.+28.*FMath::Clamp(FMath::FloorToDouble((1810.-V)/60.),0.,24.);
            return -700;
        }
        if (X>=3140 || (X>=3000 && FMath::Abs(Y)>=420)) return 158;
        if (X>=3000) return FMath::FloorToDouble((X-3000.)/50.)*30.;
        return X*X+Y*Y<430.*430. ? 16. : 8.;
    }
}

AGateProcession::AGateProcession()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("GateSigns")));
    if (IsRunningCommandlet() && (FParse::Param(FCommandLine::Get(),TEXT("JinCiImportGrotto")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim")))) return;
    for (const TCHAR* Path : {TEXT("/Game/Pilgrim/SM_BellWarden"),TEXT("/Game/Grotto/SM_Shade"),
         TEXT("/Game/Pilgrim/SM_Halo"),TEXT("/Game/Pilgrim/SM_Tide"),TEXT("/Game/Pilgrim/SM_BeastHead"),
         TEXT("/Game/Pilgrim/SM_SealPlinth"),TEXT("/Game/Grotto/SM_Mount"),TEXT("/Game/Grotto/SM_Rotor"),
         TEXT("/Engine/BasicShapes/Cube")})
    {
        ConstructorHelpers::FObjectFinder<UStaticMesh> Asset(Path);
        Shapes.Add(Asset.Object);
    }
    for (const TCHAR* Path : {TEXT("/Game/Blockout/MI_Gold"),TEXT("/Game/Blockout/MI_Wind"),
         TEXT("/Game/Blockout/MI_Red"),TEXT("/Game/Blockout/MI_Ink")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Paint(Path);
        Paints.Add(Paint.Object);
    }
}

UStaticMeshComponent* AGateProcession::Make(int Model,int Paint,bool Instanced)
{
    Piece* Mesh=Instanced ? NewObject<UInstancedStaticMeshComponent>(this) : NewObject<UStaticMeshComponent>(this);
    Mesh->SetupAttachment(RootComponent);
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetStaticMesh(Shapes[Model]);
    if (Paint>=0) Mesh->SetMaterial(0,Paints[Paint]);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCastShadow(Model!=Procession::Aureole && Model!=Procession::Current && !Instanced);
    Mesh->SetVisibility(false);
    Mesh->RegisterComponent();
    Parts.Add(Mesh);
    return Mesh;
}

void AGateProcession::BuildSpring()
{
    using namespace JinCi::Houquan;
    using namespace Procession;
    auto Group=[&](int Paint)
    {
        auto* G=CastChecked<UInstancedStaticMeshComponent>(Make(Strip,Paint,true));
        G->SetCollisionResponseToAllChannels(ECR_Block);
        return G;
    };
    SpringWalk=Group(Ink);
    SpringRail=Group(Amber);
    SpringGate=Group(Vermilion);
    SpringPool=Group(Azure);
    auto Box=[](UInstancedStaticMeshComponent* G,FVector P,FVector Size)
    {
        G->AddInstance(FTransform(FQuat::Identity,P,Size*.01),true);
    };
    // Place the local top edge on Level(), including the two sloped pieces.
    auto Run=[&](double A,double B)
    {
        const double D=Level(B)-Level(A), L=FMath::Sqrt((B-A)*(B-A)+D*D);
        const FQuat Q=FRotator(FMath::RadiansToDegrees(FMath::Atan2(D,B-A)),0,0).Quaternion();
        const FVector P((A+B)*.5,Y,(Level(A)+Level(B))*.5);
        SpringWalk->AddInstance(FTransform(Q,P-Q.GetUpVector()*22.,{(L+2.)*.01,Half*.02,.44}),true);
        for (double S : {-1.,1.})
        {
            const FVector Edge=P+FVector(0,S*(Half-8.),0);
            for (double Z : {26.,106.,166.})
                SpringRail->AddInstance(FTransform(Q,Edge+FVector(0,0,Z),{(L+8.)*.01,.16,.16}),true);
            const int N=FMath::CeilToInt(L/144.);
            for (int I=0;I<N;++I)
            {
                const double X=A+(B-A)*I/N;
                Box(SpringRail,{X,Edge.Y,Level(X)+83.},{16,20,178});
            }
        }
    };
    Run(Start,Crest);
    Run(Crest,Bend);
    Run(Bend,End);
    Run(End,Lip);
    // A low channel is visible through the closed screen from the wall walk.
    Box(SpringPool,{Door+110.,Y,Top+1.},{170,290,2});
    for (int J=-5;J<=5;++J)
        Box(SpringGate,{Door,Y+J*40.,Top+212.},{28,13,426});
    for (double H : {35.,235.,410.})
        Box(SpringGate,{Door,Y,Top+H},{30,Half*2.,25});
    // Enclose the spring lip. The pool and the back wall are outside the walk.
    Box(SpringRail,{Lip,Y,Foot+88.},{28,Half*2.,176});
    Box(SpringPool,{(Back+Lip)*.5,Y,Foot+12.},{Back-Lip,Half*2.,28});
    for (double S : {-1.,1.})
        Box(SpringWalk,{(Back+Lip)*.5,Y+S*Half,Foot+55.},{Back-Lip,38,140});
    Box(SpringWalk,{Back,Y,Foot+215.},{90,Half*2.+40,520});
    Box(SpringPool,{Back-55.,Y,Foot+132.},{28,130,244});
}

void AGateProcession::ShowSpring(bool Shown,bool Cleared)
{
    const int State=Shown ? (Cleared ? 2 : 1) : 0;
    if (State==SpringState) return;
    SpringState=State;
    for (auto* G : {SpringWalk,SpringRail,SpringGate,SpringPool})
    {
        const bool On=Shown && (G!=SpringGate || !Cleared);
        G->SetVisibility(On);
        G->SetCollisionEnabled(On && G!=SpringPool ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
    }
    UE_LOG(LogTemp,Display,TEXT("JC_HOUQUAN_STATE state=%d screen=%d floor=%d"),State,
        int(SpringGate->IsQueryCollisionEnabled()),int(SpringWalk->IsQueryCollisionEnabled()));
}

void AGateProcession::BuildNorth()
{
    using namespace JinCi::Beilang;
    using namespace Procession;
    NorthSteps=CastChecked<UInstancedStaticMeshComponent>(Make(Strip,Ink,true));
    NorthRails=CastChecked<UInstancedStaticMeshComponent>(Make(Strip,Amber,true));
    for (auto* Group:{NorthSteps,NorthRails})
        Group->SetCollisionResponseToAllChannels(ECR_Block);
    auto Box=[](UInstancedStaticMeshComponent* Group,FVector Centre,FVector Size)
    {
        Group->AddInstance(FTransform(FQuat::Identity,Centre,Size*.01),true);
    };
    auto Floor=[&](Slab S)
    {
        const double Bottom=S.Y0>=RunY-Half ? Base-4. : S.Z-54.;
        Box(NorthSteps,{(S.X0+S.X1)*.5,(S.Y0+S.Y1)*.5,(S.Z+Bottom)*.5},
            {S.X1-S.X0,S.Y1-S.Y0,S.Z-Bottom});
    };
    for (int I=0;I<Count;++I) Floor(Tread(I));
    for (const auto& L:Landings) Floor(L);
    // Protect the long edges but leave both ends and every turn open.
    for (double Sign:{-1.,1.})
    {
        const double Y=RunY+Sign*(Half-6.);
        for (int I=0;I<Count;++I)
            Box(NorthRails,{Edge(I)+Depth*.5,Y,Height(I)+47.},{Depth,12,94});
        Box(NorthRails,{1320,Y,822},{Rest,12,94});
        Box(NorthRails,{1935,BendY+Sign*(Half-6.),1447},{810,12,94});
        const double X=HallX+Sign*(Half-6.);
        Box(NorthRails,{X,3380,1447},{12,1360,94});
        for (double PostY:{2990.,3880.})
            Box(NorthRails,{X,PostY,1610},{28,28,420});
    }
    for (double Y:{2990.,3880.})
        Box(NorthRails,{HallX,Y,1810},{280,36,34});
    Box(NorthRails,{2574,4390,1447},{12,660,94});
    Box(NorthRails,{2460,4714,1447},{240,12,94});
    Box(NorthRails,{2460,4066,1447},{240,12,94});
    Box(NorthRails,{2346,4390,1447},{12,180,94});
    Box(NorthRails,{1410,4294,1447},{240,12,94});
    Box(NorthRails,{1296,4180,1447},{12,240,94});
    Box(NorthRails,{1296,2590,1447},{12,220,94});
    Box(NorthRails,{1438,2486,1447},{295,12,94});
}

void AGateProcession::Build()
{
    using namespace Procession;
    if (Built || Shapes.Num()!=ShapeCount || Paints.Num()!=FinishCount ||
        Shapes.Contains(nullptr) || Paints.Contains(nullptr)) return;
    for (int I=0;I<9;++I)
    {
        Body[I]=Make(I<3 ? BellBody : Listener);
        Sense[I]=Make(I<3 ? Aureole : Current);
    }
    for (int I=0;I<2;++I)
    {
        Well[I]=Make(Strip,Ink);
        for (auto& Board:TowerBoards[I]) Board=Make(Strip,Vermilion);
        for (auto& Pin:Pins[I]) Pin=Make(Strip,Amber);
        Knot[I]=Make(Current);
        Masks[I]=Make(Lion);
        Closed[I]=Make(Aureole);
        Opened[I]=Make(Current);
    }
    Wheel=Make(Paddle);
    Flame=Make(Aureole);
    Inner=Make(Current);
    Housing=Make(Mount);
    Rotor=Make(Paddle);
    Control=Make(Plinth);
    Beast=Make(Lion);
    Valve=Make(Aureole);
    Breath=Make(Current);
    for (int I=0;I<FinishCount;++I)
    {
        Lines.Add(CastChecked<UInstancedStaticMeshComponent>(Make(Strip,I,true)));
        Strokes.AddDefaulted_GetRef().Reserve(240);
    }
    // Split the floor at every riser so the collision and the visible
    // surface share their limits even when reconnecting a saved journey.
    using namespace JinCi::Zhadao;
    BypassEdges=CastChecked<UInstancedStaticMeshComponent>(Make(Strip,Amber,true));
    for (const auto& B : Boards)
    {
        const double X=(B.Start+B.End)*.5,L=B.End-B.Start;
        auto* Plank=Make(Strip,Ink);
        Plank->SetWorldTransform(FTransform(FQuat::Identity,{X,Mid,B.Top-20.},{L*.01,Width*.01,.4}));
        Plank->SetCollisionResponseToAllChannels(ECR_Block);
        Bypass.Add(Plank);
        for (double Sign : {-1.,1.})
            BypassEdges->AddInstance(FTransform(FQuat::Identity,{X,Mid+Sign*(Width*.5-6.),B.Top+.4},
                {L*.01,.055,.008}),true);
    }
    BuildNorth();
    BuildSpring();
    Lantern=NewObject<UPointLightComponent>(this);
    Lantern->SetupAttachment(RootComponent);
    Lantern->SetMobility(EComponentMobility::Movable);
    Lantern->SetCastShadows(false);
    Lantern->SetAttenuationRadius(494);
    Lantern->SetVisibility(false);
    Lantern->RegisterComponent();
    if (JinCiGarden::Variant().Rangzhu) PrepareCommander();
    Built=true;
}

void AGateProcession::PrepareCommander()
{
    // Resolve every source first. Keep all original slots if one asset is absent.
    Piece* Group[]={Body[2],Sense[2],Wheel,Flame,Inner,Masks[0],Masks[1]};
    TMap<FName,UMaterialInstanceDynamic*> BySource;
    for (auto* Part:Group)
        for (int I=0;I<Part->GetNumMaterials();++I)
        {
            auto* Original=Part->GetMaterial(I);
            if (!Original) return;
            if (BySource.Contains(Original->GetFName())) continue;
            const FString Name=Original->GetName();
            const FString Path=TEXT("/Game/Rangzhu/")+Name+TEXT(".")+Name;
            auto* Parent=LoadObject<UMaterialInterface>(nullptr,*Path,nullptr,LOAD_NoWarn);
            if (!Parent) return;
            auto* Dynamic=UMaterialInstanceDynamic::Create(Parent,this);
            if (!Dynamic) return;
            BySource.Add(Original->GetFName(),Dynamic);
        }
    if (BySource.Num()!=5) return;
    for (auto* Part:Group)
        for (int I=0;I<Part->GetNumMaterials();++I)
            Part->SetMaterial(I,BySource.FindChecked(Part->GetMaterial(I)->GetFName()));
    for (const auto& Pair:BySource) CommanderView.Add(Pair.Value);
    UE_LOG(LogTemp,Display,TEXT("JC_RANGZHU slots=%d pieces=7"),CommanderView.Num());
}

// Break only the projection layer. The existing pavilion collision stays
// continuous through both side aisles and beneath the player's feet.
void AGateProcession::TowerFloor(int Id,FVector Base,const JinCi::WoodSeal& Seal,float Warning,float Time,bool Visible)
{
    if (!Built) return;
    const FVector Centre=Base-FVector(0,JinCi::WoodSeal::Reach,0);
    auto Put=[&](Piece* Part,bool Present,FVector Offset,FVector Size,double Pitch=0)
    {
        const bool Show=Visible && Present;
        if (Part->IsVisible()!=Show) Part->SetVisibility(Show);
        if (Show) Part->SetWorldTransform(FTransform(FRotator(Pitch,0,0),Centre+Offset,Size*.01));
    };
    Put(Well[Id],true,{0,0,2},{2*Seal.HalfWidth,2*Seal.HalfLength,3});
    const double Drop=Seal.Drop();
    for (int I=0;I<3;++I)
        Put(TowerBoards[Id][I],Drop<1,{0,(I-1)*46.,5-104*Drop*Drop},{154,43,4},(I==1 ? -62 : 50)*Drop);
    const bool Shake=Warning>0 && Seal.OnPlank();
    for (int I=0;I<4;++I)
    {
        const double Lift=Shake ? 4+3*FMath::Sin(42*Time+I) : 0;
        Put(Pins[Id][I],!Seal.Broken && !Seal.Armed,{I&1 ? 63. : -63.,I&2 ? 48. : -48.,9+Lift},{10,10,6});
    }
}

bool AGateProcession::Ready() const
{
    if (!Built || !IsValid(Lantern) || !Lantern->IsRegistered() ||
        Shapes.Num()!=Procession::ShapeCount || Paints.Num()!=Procession::FinishCount ||
        Shapes.Contains(nullptr) || Paints.Contains(nullptr) || Lines.Num()!=Procession::FinishCount ||
        Bypass.Num()!=int32(JinCi::Zhadao::Boards.size()) || !IsValid(BypassEdges) ||
        BypassEdges->GetInstanceCount()!=2*Bypass.Num() || Parts.Num()!=58+Lines.Num()+Bypass.Num() ||
        !IsValid(SpringWalk) || !IsValid(SpringRail) || !IsValid(SpringGate) || !IsValid(SpringPool) ||
        SpringWalk->GetInstanceCount()!=7 || SpringRail->GetInstanceCount()<24 ||
        SpringGate->GetInstanceCount()!=14 || SpringPool->GetInstanceCount()!=3 ||
        !IsValid(NorthSteps) || !IsValid(NorthRails) || NorthSteps->GetInstanceCount()!=
            JinCi::Beilang::Count+int32(JinCi::Beilang::Landings.size())) return false;
    for (const auto* Part:Parts)
        if (!IsValid(Part) || !Part->IsRegistered() || !Part->GetStaticMesh()) return false;
    return true;
}

void AGateProcession::Refresh(const JinCi::GateWatch& Watch,float Time,bool Shown,bool Sluice,bool Solved,bool Cleared,FVector Focus)
{
    using namespace Procession;
    if (!Built) return;
    auto Show=[](USceneComponent* Part,bool On)
    {
        if (Part->IsVisible()!=On) Part->SetVisibility(On);
    };
    ShowSpring(Shown,Cleared);
    if (NorthActive!=Shown)
    {
        for (auto* Group:{NorthSteps,NorthRails})
        {
            Show(Group,Shown);
            Group->SetCollisionEnabled(Shown ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
        }
        NorthActive=Shown;
        UE_LOG(LogTemp,Display,TEXT("JC_BEILANG_OPEN active=%d slabs=%d rails=%d collision=%d"),
            int(Shown),NorthSteps->GetInstanceCount(),NorthRails->GetInstanceCount(),int(NorthSteps->GetCollisionEnabled()));
    }
    const bool Open=JinCi::Zhadao::Open(Shown,Sluice);
    if (Open!=PathOpen)
    {
        for (auto* Plank:Bypass)
        {
            Show(Plank,Open);
            Plank->SetCollisionEnabled(Open ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
        }
        Show(BypassEdges,Open);
        PathOpen=Open;
        UE_LOG(LogTemp,Display,TEXT("JC_ZHADAO open=%d boards=%d edges=%d collision=%d"),int(Open),
            Bypass.Num(),BypassEdges->GetInstanceCount(),int(Bypass[0]->GetCollisionEnabled()));
    }
    if (!Shown)
    {
        if (Showing)
        {
            for (auto* Part:Parts) Show(Part,false);
            Show(Lantern,false);
        }
        Showing=false;
        return;
    }
    Showing=true;
    if (!CommanderView.IsEmpty())
    {
        const auto& Guard=Watch.Foes[2];
        if (!Guard.Mist || Focus.X<2250. || FVector::DistSquared(Focus,FVector(Guard.X,Guard.Y,Guard.Z))>900.*900.)
            Focus=FVector::ZeroVector;
        if (!LastFocus.Equals(Focus,.05))
        {
            LastFocus=Focus;
            const FLinearColor Center(Focus.X,Focus.Y,Focus.Z,0);
            for (auto& Mat:CommanderView) Mat->SetVectorParameterValue(TEXT("SightTarget"),Center);
        }
    }
    const double T=Time;
    const FVector Up=FVector::UpVector;
    const auto Turn=[](double Yaw){ return FRotator(0,Yaw,0).Quaternion(); };
    const auto Upright=FRotator(90,0,0).Quaternion();
    auto Pose=[&](Piece* Part,bool On,FVector At,FQuat Q,double Scale)
    {
        if (On) Part->SetWorldTransform(FTransform(Q,At,FVector(Scale)));
        Show(Part,On);
    };
    // A single draw group per pigment covers both live warning slots and
    // the sluice carving. The ground sample is independent of camera yaw.
    auto Line=[&](Finish Color,FVector A,FVector B,double Width,double Clearance,bool Basin)
    {
        // Carry the entire short stroke over the higher tread. Sampling
        // both endpoints and the midpoint keeps the mark clear of a riser
        // even when the aim straddles the seam at the top of the flight.
        const double Z=FMath::Max3(Surface(A.X,A.Y,Basin),Surface(B.X,B.Y,Basin),
                                   Surface(.5*(A.X+B.X),.5*(A.Y+B.Y),Basin));
        A.Z=B.Z=Z+Clearance;
        const FVector D=B-A;
        Strokes[Color].Emplace(D.Rotation().Quaternion(),(A+B)*.5,FVector(D.Size()+1.6,Width,3.5)*.01);
    };
    auto Arc=[&](Finish Color,FVector Origin,double Radius,double Start,double Span,int Count,
                 double Width,double Clearance,bool Basin)
    {
        FVector A=Origin+FRotator(0,Start,0).Vector()*Radius;
        for (int J=1;J<=Count;++J)
        {
            const FVector B=Origin+FRotator(0,Start+Span*J/Count,0).Vector()*Radius;
            Line(Color,A,B,Width,Clearance,Basin);
            A=B;
        }
    };

    for (int I=0;I<9;++I)
    {
        const auto& F=Watch.Foes[I];
        const bool Basin=I>=3, Commander=I==2;
        const bool Active=F.Mist>0 && (!Basin || Watch.Wake<=0);
        const bool Casting=Active && F.Warning>0;
        const double Beat=FMath::Sin(2.45*T+1.7*I);
        const double Alert=FMath::Clamp(F.Alert*.01,0.,1.);
        const double Ratio=Casting ? FMath::Clamp(double(F.Warning)/FMath::Max(.01,double(F.Duration)),0.,1.) : 0.;
        const double Charge=Casting ? 1.-Ratio : 0.;
        const double Size=Commander ? 2.03 : Basin ? .95 : 1.08;
        const double Z=Basin ? 18. : Commander ? 186. : 111.;
        const FVector Foot(F.X,F.Y,F.Z);
        const FVector P=Foot+Up*(Z+Beat*6+Charge*17);
        const FQuat Face=FRotator(-Charge*7,F.Yaw,Beat*2.8).Quaternion();
        Pose(Body[I],Active,P,Face,Size);
        // The smaller sensing halo sits on the body. Only incoming waves
        // draw the full two-ring countdown on the paving.
        Pose(Sense[I],Active && (Alert>.02 || Casting),P+Up*(Basin ? 87 : -22),
             Turn(-T*(26+Alert*94)),(.38+.27*Alert+.09*Charge)*Size);
        if (I<2)
            Pose(Knot[I],Active && !Casting,P+Face.RotateVector({-31,0,1}),Face*Upright*Turn(40*T),.225);
        if (Commander)
        {
            const FVector Back=P+Face.RotateVector({-78,0,21});
            const double Roll=11*T+Charge*109;
            Pose(Wheel,Active,Back,Face*FRotator(0,0,Roll).Quaternion(),1.42);
            Pose(Flame,Active,Back,Face*Upright*Turn(-Roll),1.47+.04*Beat);
            Pose(Inner,Active,Back,Face*Upright*Turn(Roll),1.20);
            for (int K=0;K<2;++K)
            {
                const double S=K==0 ? -1. : 1.;
                Pose(Masks[K],Active,P+Face.RotateVector({-24,S*90,-38+4*Beat}),
                     Face*Turn(S*37),.81);
            }
            Show(Lantern,Active);
            if (Active)
            {
                Lantern->SetWorldLocation(P+Face.RotateVector({123,0,36}));
                Lantern->SetLightColor(Casting && F.Fan ? FLinearColor(1,.13,.05) : FLinearColor(1,.61,.21));
                Lantern->SetIntensity(1230+2500*Charge);
            }
        }
        if (!Casting) continue;
        const FVector Aim(F.AimX,F.AimY,0);
        const double R=F.Radius;
        if (!F.Fan)
        {
            // Keep the final timing cue outside the silhouette of the bell.
            const double Minimum=Commander ? 114. : Basin ? 18. : 58.;
            const double Moving=Minimum+(R-Minimum)*Ratio;
            const int N=Basin ? 48 : 84;
            Arc(Vermilion,Aim,R,0,360,N,13,17,Basin);
            Arc(Amber,Aim,R,0,360,N,5,20,Basin);
            Arc(Azure,Aim,Moving,0,360,N,8,23,Basin);
        }
        else
        {
            // Unreflectable ninety-degree sector. The two edges use the
            // same locked bearing as the damage test, including its last .3s.
            const double Start=F.AimYaw-45.;
            for (int Ray=0;Ray<=8;++Ray)
            {
                const FVector Dir=FRotator(0,Start+11.25*Ray,0).Vector();
                const bool Edge=Ray==0 || Ray==8;
                for (int J=0;J<18;++J)
                {
                    const double A=J*R/18., B=(J+1)*R/18.;
                    if (Edge || (J%2==0 && J>2))
                        Line(Edge ? Vermilion : Ink,Aim+Dir*A,Aim+Dir*B,Edge ? 16. : 8.,18,false);
                }
            }
            Arc(Vermilion,Aim,R,Start,90,36,18,20,false);
            Arc(Ink,Aim,R-17,Start,90,36,8,17,false);
            Arc(Amber,Aim,85+(R-85)*Charge,Start,90,36,11,23,false);
        }
    }

    // The upper valve and the lower stone button are separate mechanisms.
    // Nothing here can block the exit to the gallery, player traces or camera.
    const bool Quiet=Watch.Foes[2].Mist<=0;
    const bool Charged=Sluice && !Quiet && Watch.Cooldown<=0;
    const bool Aligned=Charged && Watch.OnTile();
    const double Flow=Sluice ? FMath::Fmod(T*39.,360.) : 0.;
    const bool Offset=JinCiGarden::Variant().Longchu;
    const FVector Stand=Offset ? FVector(JinCi::Longchu::WheelX,JinCi::Longchu::WheelY,JinCi::Longchu::DeckZ) : Upper;
    const double Yaw=Offset ? 124. : 180.;
    Pose(Housing,true,Stand,Turn(Yaw),.77);
    Pose(Rotor,true,Stand+Up*(126*.77),FRotator(0,Yaw,Flow).Quaternion(),.77);
    Pose(Control,true,Lower,Turn(235),.80);
    Pose(Beast,true,Lower+Up*81.6,Turn(235),.68);
    for (int K=0;K<2;++K)
    {
        const FVector Center=K==0 ? Stand : Lower;
        const bool ShowRing=K!=0 || !Offset || Solved;
        const double Size=K==0 ? 1.08 : .86;
        const bool Blue=Sluice && (K==0 || Quiet || Charged);
        Pose(Closed[K],ShowRing && !Blue,Center+Up*12,Turn(16*T),Size);
        Pose(Opened[K],ShowRing && Blue,Center+Up*12,Turn(-29*T),Size);
    }
    // The opening on the valve fills back up during the six-second cooldown.
    const FVector Dial=Lower+Up*(138+3*FMath::Sin(T*2.4));
    const FQuat Axis=Turn(235)*Upright;
    Pose(Valve,Sluice && !Quiet,Dial,Axis*Turn(53*T),Aligned ? .43 : .29);
    Pose(Breath,Sluice && !Quiet,Dial+Turn(235).RotateVector({2,0,0}),Axis*Turn(-39*T),
         .04+.20*FMath::Clamp(1.-Watch.Cooldown/6.,0.,1.));

    // The edge is exactly the 175 cm tile test. Streams run from the lower
    // button to the tile only, leaving the exposed bridge and pond unchanged.
    const Finish Rim=Quiet && Sluice ? Azure : Aligned ? Amber : Charged ? Azure : Ink;
    static const TArray<FTransform> TileOuter=Inlay(175,6.5),TileInner=Inlay(161,2.5);
    Strokes[Rim].Append(TileOuter);
    Strokes[Sluice ? Rim : Ink].Append(TileInner);
    for (int K=0;K<8;++K)
    {
        const FVector D=FRotator(0,K*45.,0).Vector();
        const FVector Side(-D.Y,D.X,0);
        const FVector Tip=Stone+D*127;
        for (double Sign : {-1.,1.})
            Line(Rim,Tip,Stone+D*150+Side*(Sign*13),6,10,false);
    }
    if (Sluice)
    {
        const FVector Direction=(Stone-Lower).GetSafeNormal2D();
        const FVector Across(-Direction.Y,Direction.X,0);
        for (int I=0;I<13;++I)
        {
            const double Travel=(I+FMath::Frac(T*1.31))*26.;
            const FVector A=Lower+Direction*(102+Travel);
            for (double S : {-1.,1.})
                Line(Charged ? Azure : Ink,A+Across*(S*15),A+Direction*16+Across*(S*7),5,12,false);
        }
    }
    for (int I=0;I<Lines.Num();++I)
    {
        auto* Group=Lines[I];
        auto& Batch=Strokes[I];
        if (!Batch.IsEmpty())
        {
            if (Group->GetInstanceCount()!=Batch.Num())
            {
                Group->ClearInstances();
                Group->AddInstances(Batch,false,true,false);
            }
            else Group->BatchUpdateInstancesTransforms(0,Batch,true,true,true);
        }
        Show(Group,!Batch.IsEmpty());
        Batch.Reset();
    }
}
