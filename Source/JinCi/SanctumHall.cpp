#include "SanctumHall.h"
#include "AltarView.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace Sanctuary
{
    const FVector Origin(15000,0,7000);
    constexpr double Length=1550, Width=1250;
    constexpr double LowEdge=230, Tread=55;
    // Every lower tread has to flood at 60 cm, including the one directly
    // under the upper lip. Only a landing may be a refuge in phase two.
    constexpr float Elevation[]={14,28,42,56,80};
    constexpr int Steps=UE_ARRAY_COUNT(Elevation);
    constexpr double UpperEdge=LowEdge+(Steps-1)*Tread;
    enum Form { BlockMesh, ColumnMesh, PetalMesh, Carvings, Doors, Lanterns, Eaves, Lamp, Tablet, ShrineMesh, Crown, Lattice, Lintel, Pendant, StoneStep, Landing, Foot, Dado, LacquerPost, FormCount };
    enum Tint { Flagstone, Marble, Tile, Redwood, Timber, Malachite, Copper, Indigo, Painted, Paper, Native, TintCount };
    constexpr int BatchCount=int(FormCount)*int(TintCount);
}

float ASanctumHall::Height(double /*X*/, double Y)
{
    const double A=FMath::Abs(Y);
    for (int I=Sanctuary::Steps-1;I>=0;--I)
        if (A>=Sanctuary::LowEdge+I*Sanctuary::Tread) return Sanctuary::Elevation[I];
    return 0.f;
}

int ASanctumHall::Side(double /*X*/, double Y)
{
    if (Y<=-Sanctuary::UpperEdge) return -1;
    return Y>=Sanctuary::UpperEdge ? 1 : 0;
}

ASanctumHall::ASanctumHall()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("StoneTerraces")));
    if (IsRunningCommandlet() && (FParse::Param(FCommandLine::Get(),TEXT("JinCiImportGrotto"))
        || FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim")))) return;
    for (const TCHAR* Path : {TEXT("/Engine/BasicShapes/Cube"),TEXT("/Engine/BasicShapes/Cylinder"),
        TEXT("/Engine/BasicShapes/Sphere"),TEXT("/Game/Detail/Geometry/SM_Wood_Dragons"),
        TEXT("/Game/Detail/Geometry/SM_ShengMu_Doors"),TEXT("/Game/Detail/Geometry/SM_Shades"),
        TEXT("/Game/Detail/Geometry/SM_ShengMu_Eaves"),TEXT("/Game/Grotto/SM_Lamp"),
        TEXT("/Game/Grotto/SM_Stele"),TEXT("/Game/Altar/SM_AltarShrine"),
        TEXT("/Game/Altar/SM_AltarBent"),TEXT("/Game/Altar/SM_AltarLattice"),
        TEXT("/Game/Zhaoying/SM_ZhaoyingBeam"),TEXT("/Game/Zhaoying/SM_ZhaoyingLamp"),
        TEXT("/Game/Qiguang/SM_QiguangStep"),TEXT("/Game/Qiguang/SM_QiguangLanding"),
        TEXT("/Game/Qiguang/SM_QiguangBase"),TEXT("/Game/Qiguang/SM_QiguangDado"),
        TEXT("/Game/Qiguang/SM_QiguangPost")})
    {
        ConstructorHelpers::FObjectFinder<UStaticMesh> Shape(Path);
        Shapes.Add(Shape.Object);
    }
    for (const TCHAR* Path : {TEXT("/Game/Detail/Materials/M_Bank"),TEXT("/Game/Detail/Materials/M_Plaster"),
        TEXT("/Game/Detail/Materials/M_Coping"),TEXT("/Game/Detail/Materials/M_Posts"),
        TEXT("/Game/Detail/Materials/M_Boards"),TEXT("/Game/Blockout/MI_Jade"),
        TEXT("/Game/Blockout/MI_Gold"),TEXT("/Game/Blockout/MI_Ink"),
        TEXT("/Game/Detail/Materials/M_Scroll"),TEXT("/Game/Regalia/M_AltarSilk")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Surface(!AltarView::Original() && Surfaces.IsEmpty()
            ? (AltarView::Qiguang() ? TEXT("/Game/Qiguang/M_Paving") :
              AltarView::Zhaoying() ? TEXT("/Game/Zhaoying/M_Paving") : TEXT("/Game/Altar/M_Paving")) : Path);
        Surfaces.Add(Surface.Object);
    }
}

bool ASanctumHall::Ready() const
{
    if (Shapes.Num()!=Sanctuary::FormCount || Surfaces.Num()!=Sanctuary::Native ||
        Sections.IsEmpty() || Supports.Num()<1+2*Sanctuary::Steps+4) return false;
    for (const auto& Asset : Shapes) if (!Asset) return false;
    for (const auto& Surface : Surfaces) if (!Surface) return false;
    for (const auto* Piece : Sections)
        if (!IsValid(Piece) || !Piece->IsRegistered() || !Piece->GetStaticMesh() || !Piece->GetInstanceCount()) return false;
    for (const auto* Step : Supports)
        if (!IsValid(Step) || !Step->IsRegistered() || Step->GetCollisionEnabled()!=ECollisionEnabled::QueryOnly) return false;
    return true;
}

void ASanctumHall::Build()
{
    using namespace Sanctuary;
    if (!Sections.IsEmpty() || Shapes.Num()!=FormCount || Surfaces.Num()!=Native) return;
    for (const auto& Asset : Shapes) if (!Asset) return;
    for (const auto& Surface : Surfaces) if (!Surface) return;

    // Render each mesh/material combination as a batch. The stone and wood
    // shaders use world-space grain so adjoining pieces keep the same scale.
    const bool Old=AltarView::Original();
    const bool PaintedHall=AltarView::Zhaoying();
    const bool Stone=AltarView::Qiguang();
    TArray<FTransform> Batches[BatchCount];
    auto Instance=[&](Form Type,Tint Color,FVector At,FVector Scale,FQuat Q=FQuat::Identity)
    {
        const FTransform World(Q,Origin+At,Scale);
        Batches[int(Type)*TintCount+int(Color)].Add(World.GetRelativeTransform(GetActorTransform()));
    };
    auto Box=[&](FVector P,FVector Size,Tint M,FQuat Q=FQuat::Identity)
    {
        Instance(BlockMesh,M,P,Size*.01,Q);
    };
    auto Pill=[&](FVector P,double D,double H,Tint M,FQuat Q=FQuat::Identity)
    {
        Instance(ColumnMesh,M,P,FVector(D,D,H)*.01,Q);
    };
    auto Rod=[&](FVector A,FVector B,double D,Tint M)
    {
        const auto Axis=B-A;
        Pill((A+B)*.5,D,Axis.Size(),M,FQuat::FindBetweenNormals(FVector::UpVector,Axis.GetSafeNormal()));
    };
    auto Beam=[&](FVector A,FVector B,double W,double H,Tint M)
    {
        Box((A+B)*.5,{(B-A).Size(),W,H},M,(B-A).Rotation().Quaternion());
    };
    auto Solid=[&](FVector At,FVector Size,bool CameraOnly=false)
    {
        auto* Body=NewObject<UBoxComponent>(this);
        Body->SetupAttachment(RootComponent);
        Body->SetMobility(EComponentMobility::Movable);
        Body->SetRelativeTransform(FTransform(Origin+At).GetRelativeTransform(GetActorTransform()));
        Body->InitBoxExtent(Size*.5);
        Body->SetCanEverAffectNavigation(false);
        Body->SetGenerateOverlapEvents(false);
        Body->SetCollisionResponseToAllChannels(CameraOnly ? ECR_Ignore : ECR_Block);
        Body->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
        Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Body->RegisterComponent();
        Supports.Add(Body);
    };
    auto Light=[&](FVector At,FLinearColor TintColor,float Power,float Range)
    {
        auto* L=NewObject<UPointLightComponent>(this);
        L->SetupAttachment(RootComponent);
        L->SetMobility(EComponentMobility::Movable);
        L->SetRelativeLocation(GetActorTransform().InverseTransformPosition(Origin+At));
        L->SetLightColor(TintColor);
        L->SetIntensity(Power);
        L->SetAttenuationRadius(Range);
        L->SetCastShadows(false);
        L->RegisterComponent();
    };
    auto ZTurn=[](double Yaw){ return FRotator(0,Yaw,0).Quaternion(); };
    const FVector Up=FVector::UpVector;
    const FLinearColor Amber(1,.46,.16), Moon(.44,.69,1);

    // The low lane and each raised band have their own query-only slab.
    // These are the exact edges used in Height(), including the top nose.
    Solid({0,0,-51},{2*Length,2*LowEdge,102});
    Box({0,0,-51},{2*Length,2*LowEdge,102},Flagstone);
    for (double S : {-1.,1.})
    {
        for (int I=0;I<Steps;++I)
        {
            const double A=LowEdge+I*Tread;
            const double B=I==Steps-1 ? Width : A+Tread;
            const double H=Height(0,A);
            const FVector At(0,S*(A+B)*.5,(H-96)*.5), Size(2*Length,B-A,H+96);
            Solid(At,Size);
            if (Stone)
            {
                // Each cap includes the riser. The top slab starts behind
                // its nose so it cannot cover the narrow brass inlay.
                const bool Last=I==Steps-1;
                for (int J=0;J<10;++J)
                    Instance(Last ? Landing : StoneStep,Native,{(J-4.5)*310.,S*A,H},
                             FVector::OneVector,ZTurn(S>0. ? 0. : 180.));
                if (Last)
                    Box(At+FVector(0,S*14.99,0),Size-FVector(0,29.98,0),Flagstone);
                else
                    Box(At+FVector(0,S*1.,-1.),Size-FVector(0,2.,2.),Flagstone);
                continue;
            }
            Box(At,Size,I==Steps-1 ? Flagstone : Marble);
            Box({0,S*(A+4),H+.25},{2*Length,8,.5},I==Steps-1 ? Marble : Tile);
            Box({0,S*(A+9),H+.36},{2*Length,1.8,.72},Copper);
            Box({0,S*(A-.4),H-7},{2*Length,.85,4},Malachite);
        }
        // Pale bands and repeated diamond studs distinguish the two landing
        // edges even if the centerline disappears beneath the rising tide.
        for (double Y : {492.,988.})
        {
            if (Stone && Y>900.) continue;
            Box({0,S*Y,80.35},{2*Length,27,.7},Tile);
            for (double T : {-1.,1.})
                Box({0,S*Y+T*12,80.8},{2*Length,2,1},Marble);
            for (int I=-11;I<=11;++I)
                Box({124.*I,Y*S,81},{12,12,1.4},Copper,ZTurn(45));
        }
        if (!Stone) for (int J=-8;J<=8;++J)
            Box({J*166.,S*736,80.3},{1.8,457,.6},Tile);
        Box({0,S*211,1},{2*Length,13,2},Marble);
        Box({0,S*199,1},{2*Length,2,2},Copper);
        for (int I=-3;I<=3;++I)
        {
            const double X=I*360;
            for (double T : {-1.,1.})
                Beam({X-18*T,172*S,1.2},{X,188*S,1.2},4,1.2,Marble);
        }
    }

    // Shallow floral inlay on the approach stone. Its collision remains
    // flush with the center aisle and it has no trigger or gameplay meaning.
    const FVector StepStone(-360,0,0);
    Pill(StepStone,218,2.2,Marble);
    Pill(StepStone+Up,209,1.1,Tile);
    Pill(StepStone+Up*1.45,205,1,Marble);
    for (int J=0;J<12;++J)
    {
        const FQuat Q=ZTurn(J*30.);
        Instance(PetalMesh,Malachite,StepStone+Q.RotateVector({57,0,2}),{.68,.18,.012},Q);
        Instance(PetalMesh,Copper,StepStone+Q.RotateVector({62,0,2.5}),{.43,.032,.011},Q);
    }
    Pill(StepStone+Up*2.8,49,1.2,Tile);
    Pill(StepStone+Up*3.6,40,1,Malachite);
    for (int I=0;I<6;++I)
        Pill(StepStone+ZTurn(I*60.).RotateVector({11,0,4.2}),4,1,Copper);

    // Wall faces, deep reveals, rear screen and low entrance. The footprint
    // of the carved pilasters stays outside the unobstructed central field.
    for (double S : {-1.,1.})
    {
        Solid({S*(Length+50),0,570},{100,2*Width+200,1400});
        Solid({0,S*(Width+50),570},{2*Length,100,1400});
        Box({S*(Length+48),0,550},{95,2*Width+100,1150},Timber);
        Box({0,S*(Width+48),520},{2*Length,95,1060},Timber);
        // The camera stops at the front plane of decoration instead of
        // passing through the relief work when the player faces the aisle.
        Solid({S*1490,0,450},{154,2480,1010},true);
        Solid({0,S*1173,460},{3020,165,956},true);
    }
    Solid({1450,0,408},{200,2496,856});
    Solid({-1495,0,412},{110,2470,866});
    Solid({0,0,1124},{3100,2500,86},true);

    Instance(Doors,Native,{-1568,0,319},{1.2,1.04,1.04},ZTurn(180));
    Box({-1514,0,667},{90,901,86},Redwood);
    Box({-1466,0,674},{9,878,48},Painted);
    for (double S : {-1.,1.})
    {
        Box({-1497,S*380,331},{97,68,662},Redwood);
        for (int I=0;I<18;++I)
            Box({-1526,S*(441+43*I),402},{47,17,684},Redwood);
        for (double Z : {159.,367.,617.})
            Box({-1490,S*823,Z},{30,795,28},Timber);
    }
    // Leave the dragons at the portico. A dark timber niche takes the place
    // of the bright discs behind the moving hands and the high curl.
    if (Old) Instance(Carvings,Native,{1462,0,0},{.77,.635,1.09});
    else Instance(ShrineMesh,Native,FVector::ZeroVector,Stone ? FVector(1.,1.044,1.046) : FVector::OneVector);
    Box({1509,0,397},{44,2378,801},Redwood);
    for (double Z : {130.,160.,682.,742.})
        Box({1469,0,Z},{50,2480,24},Timber);
    for (double S : {-1.,1.})
    {
        if (Old) for (double Y : {363.,659.,968.})
        {
            Instance(Tablet,Native,{1461,S*Y,182},{.77,.65,1.05},ZTurn(180));
            Box({1478,Y*S,643},{43,247,31},Painted);
            Box({1449,Y*S,660},{16,263,6},Copper);
        }
        for (double Y : {357.,965.})
        {
            Instance(Lamp,Native,{1365,S*Y,Y<450 ? 57. : 80.},FVector(1.04));
            Light({1232,S*Y,235},Amber,PaintedHall ? (Y<450 ? 910.f : 495.f) : 583.f,497);
        }
    }
    Box({1480,0,115},{124,527,230},Tile);
    for (int I=0;I<4;++I)
    {
        Box({1442,0,90+I*50.},{166,570-I*30.,24},I%2 ? Marble : Redwood);
        Box({1357,0,96+I*50.},{6,574-I*30.,4},Copper);
    }
    // Raised lotus medallion assembled from paired overlapping petals.
    auto Lotus=[&](FVector Base,double Radius,FQuat Frame)
    {
        auto At=[&](FVector V){ return Base+Frame.RotateVector(V*Radius); };
        Pill(Base,Radius*2.08,Radius*.074,Copper,Frame);
        Pill(At({0,0,.04}),Radius*2.03,Radius*.04,Indigo,Frame);
        for (int I=0;I<16;++I)
        {
            const FQuat R=ZTurn(I*22.5);
            const FQuat Inner=ZTurn(I*22.5+11.25);
            const double S=Radius*.01;
            Instance(PetalMesh,Malachite,At(R.RotateVector({.59,0,.069})),FVector(.78,.217,.082)*S,Frame*R);
            Instance(PetalMesh,Copper,At(R.RotateVector({.64,0,.114})),FVector(.48,.027,.019)*S,Frame*R);
            Instance(PetalMesh,Redwood,At(Inner.RotateVector({.38,0,.113})),FVector(.54,.176,.112)*S,Frame*Inner);
            Instance(PetalMesh,Marble,At(Inner.RotateVector({.41,0,.17})),FVector(.32,.031,.017)*S,Frame*Inner);
        }
        Pill(At({0,0,.145}),Radius*.53,Radius*.13,Copper,Frame);
        Pill(At({0,0,.22}),Radius*.44,Radius*.055,Malachite,Frame);
        for (int I=0;I<9;++I)
            Instance(PetalMesh,Copper,At(ZTurn(40*I).RotateVector({.151,0,.246})),FVector(Radius*.00048));
    };
    if (Old) Lotus({1465,0,478},179,FQuat::FindBetweenNormals(Up,-FVector::ForwardVector));

    // Interlocked bracket sets. Each successive pair of arms steps inward
    // under the rafters. The painted tie beam rests on the last cap.
    auto Brackets=[&](FVector Seat,FQuat Frame)
    {
        if (!Old)
        {
            Instance(Crown,Native,Seat,FVector::OneVector,Frame);
            return;
        }
        auto P=[&](double X,double Y,double Z){ return Seat+Frame.RotateVector({X,Y,Z}); };
        Box(Seat,{74,70,32},Redwood,Frame);
        Box(P(0,0,15),{83,79,10},Copper,Frame);
        for (int I=0;I<3;++I)
        {
            const double WidthArm=126+I*62, Y=I*42, Z=32+I*54;
            Box(P(0,Y,Z),{WidthArm,32,23},I==1 ? Redwood : Painted,Frame);
            Box(P(0,Y+29,Z+21),{25,108,23},Malachite,Frame);
            for (double E : {-1.,1.})
            {
                const double X=E*(WidthArm*.5-12);
                Box(P(X,Y,Z+20),{31,36,19},Redwood,Frame);
                Box(P(X,Y,Z+32),{38,43,6},Copper,Frame);
                Box(P(X,Y+19,Z+42),{25,78,16},Painted,Frame);
            }
        }
        Beam(P(0,-24,62),P(0,214,179),34,30,Redwood);
        Box(P(0,185,174),{56,72,24},Painted,Frame);
    };
    for (double S : {-1.,1.})
    {
        // All immovable decoration beside a terrace is behind this plinth.
        Solid({0,S*1184,440},{2980,160,853});
        if (!Stone)
        {
            Box({0,S*1178,127},{2990,146,98},Tile);
            Box({0,S*1178,180},{2990,146,12},Marble);
        }
        if (Stone) Box({0,S*1223,253},{2970,64,220},Redwood);
        else Box({0,S*1223,274},{2970,64,178},Redwood);
        for (double Z : {222.,367.,611.})
            Box({0,S*1199,Z},{2970,51,20},Timber);
        // Nine columns define eight bays with diamond grille transoms.
        for (int I=-4;I<=4;++I)
        {
            const double X=340.*I;
            const FVector Base(X,S*1165,0);
            if (Stone)
            {
                const FQuat Face=ZTurn(S>0 ? 0. : 180.);
                Instance(Dado,Native,{X,S*1178,80},FVector::OneVector,Face);
                Instance(Foot,Native,Base+Up*145,FVector::OneVector,Face);
                Instance(LacquerPost,Native,Base+Up*217,FVector::OneVector,Face);
            }
            else
            {
                Pill(Base+Up*158,117,96,Tile);
                Pill(Base+Up*207,103,20,Marble);
                Pill(Base+Up*413,86,414,Redwood);
                for (double Z : {225.,558.,587.})
                {
                    Pill(Base+Up*Z,93,16,Painted);
                    Pill(Base+Up*(Z+9),95,3,Copper);
                }
            }
            Brackets(Base+Up*610,ZTurn(S>0 ? 180. : 0.));
            if (I==4) continue;
            const double Mid=X+170;
            if (!Old)
            {
                Instance(Lattice,Native,{Mid,1210*S,486},FVector::OneVector,ZTurn(S>0 ? 180. : 0.));
                continue;
            }
            Box({Mid,1231*S,486},{303,20,246},Marble);
            for (double Z : {382.,522.,594.})
                Box({Mid,1197*S,Z},{302,26,13},Redwood);
            for (int Bar=-4;Bar<=4;++Bar)
                Box({Mid+Bar*31,1202*S,451},{8,20,136},Timber);
            for (int Bar=-1;Bar<=1;++Bar)
            {
                const FVector C(Mid+Bar*82,1197*S,558);
                for (double E : {-1.,1.})
                    for (double F : {-1.,1.})
                        Beam(C+FVector(E*40,0,0),C+Up*(F*36),13,7,Timber);
                Instance(PetalMesh,Copper,C,{.14,.14,.14});
            }
        }
        for (double Z : {641.,752.,814.})
        {
            const double A=(Z-600)*.82;
            Box({0,S*(1160-A),Z},{3050,61,49},Redwood);
            Box({S*(1432-A),0,Z},{68,2320,56},Redwood);
            if (PaintedHall && Z==641.)
            {
                // Eight side bays and six end bays. Seat their backs inside
                // the long tie and orient the carved face towards the nave.
                for (int I=0;I<8;++I)
                    Instance(Lintel,Native,{(I-3.5)*340.,S*(1122-A),Z},
                             FVector::OneVector,ZTurn(S>0 ? 180. : 0.));
                for (int I=0;I<6;++I)
                    Instance(Lintel,Native,{S*(1391-A),(I-2.5)*334.,Z},
                             {334./340.,1.,1.},ZTurn(S*90.));
            }
            else
            {
                Box({0,S*(1127-A),Z},{3040,7,32},Painted);
                Box({0,S*(1121-A),Z-17},{3040,7,4},Copper);
                Box({S*(1395-A),0,Z},{8,2308,35},Old || S<0 ? Painted : Timber);
                if (Old || S<0) Box({S*(1392-A),0,Z-23},{13,2310,5},Copper);
            }
        }
        for (int I=-3;I<=3;++I)
            Brackets({S*1452,I*334.,610},ZTurn(S*90));
        // Splayed rafters between the lower lintels and the upper lantern.
        for (int I=-17;I<=17;++I)
            Beam({I*85.,S*1241,802},{I*64.,S*635,1026},22,32,Timber);
        for (int I=-14;I<=14;++I)
            Beam({S*1546,I*85.,802},{S*990,I*46.,1026},22,32,Timber);

        if (PaintedHall)
        {
            // Independent suspension at the underside of the tie. Leave
            // the centre of the back curtain unlit behind the gilt figure.
            auto Hang=[&](FVector Eye,FVector Seat,double Size,double Angle)
            {
                Rod(Eye,Seat,5,Redwood);
                Instance(Pendant,Native,Eye-Up*(105.*Size),FVector(Size),ZTurn(Angle));
            };
            for (double X : {-1190.,-510.,510.,1190.})
                Hang({X,S*1032,624},{X,S*1127,624},FMath::Abs(X)>800 ? .84 : 1.02,S*X*.13);
            for (double Y : {-501.,501.})
                Hang({S*1281,Y,624},{S*1394,Y,624},S>0 ? .91 : 1.03,Y*.27);
            if (S<0)
                for (double Y : {-835.,835.})
                    Hang({S*1281,Y,624},{S*1394,Y,624},.81,Y*.14);
        }
        else
        {
            Instance(Lanterns,Native,{S*1280,0,520},{.79,.67,.93},ZTurn(S>0 ? 0. : 180.));
            Instance(Lanterns,Native,{0,S*979,509},{.82,.80,.94},ZTurn(S*90));
            for (double U : {-1520.,-1042.,-564.,564.,1042.,1520.})
            {
                Rod({S*1355,.67*U,630},{S*1400,.67*U,660},10,Redwood);
                Rod({S*1355,.67*U,676},{S*1303,.67*U,741},8,Copper);
                Rod({.80*U,S*1056,620},{.80*U,S*1128,654},10,Redwood);
                Rod({.80*U,S*1056,666},{.80*U,S*1034,742},8,Copper);
            }
        }
        for (double X : {-821.,821.})
            if (Stone)
                Light({X-168.,S*931,447},FLinearColor(.725,.829,1.),S>0 ? 6000 : 3810,977);
            else if (PaintedHall)
                Light({X,S*1037,531},FLinearColor(.68,.81,1.),S>0 ? 5150 : 2800,849);
            else if (Old) Light({X,S*879,429},Amber,840,581);
            else Light({X,S*1058,474},FLinearColor(.65,.79,1.),S>0 ? 3600 : 2150,792);
        Light({-1275,S*361,408},Amber,1540,605);
    }
    // The two hollow eaves rings reuse the carved tile ends from Shengmu.
    // Keep the middle unroofed for real directional skylight over the altar.
    Instance(Eaves,Native,{46,0,0},{1.15,.677,1});
    Instance(Eaves,Native,{27,0,660},{.68,.483,.70});
    for (double S : {-1.,1.})
    {
        for (double Z : {1015.,1194.})
        {
            Box({0,694*S,Z},{2310,50,67},Redwood);
            Box({1078*S,0,Z},{73,1354,67},Redwood);
            Box({0,666*S,Z},{2220,7,47},Painted);
            Box({1038*S,0,Z},{8,1334,47},Painted);
        }
        for (int I=-7;I<=7;++I)
            Box({I*148.,S*681,1110},{28,32,144},Redwood);
        for (int I=-4;I<=4;++I)
            Box({S*1068,I*143.,1110},{32,28,144},Redwood);
        // Deep crossbeams framing the octagonal caisson.
        Box({S*756,0,901},{92,2098,133},Timber);
        Box({S*705,0,901},{14,2098,95},Painted);
        Box({S*701,0,845},{20,2098,9},Copper);
        Box({0,S*618,946},{1590,88,103},Redwood);
        Box({0,S*570,946},{1590,12,61},Painted);
        Box({0,S*569,905},{1590,14,7},Copper);
        for (double T : {-1.,1.})
        {
            Beam({S*746,T*220,961},{S*320,T*632,961},88,92,Timber);
            Beam({S*725,T*199,917},{S*299,T*611,917},19,13,Copper);
        }
    }
    for (int Tier=0;Tier<4;++Tier)
    {
        const double R=629-Tier*85, Z=997+Tier*64;
        for (int I=0;I<8;++I)
        {
            auto Rim=[&](double Half){ return ZTurn(45*I+Half).RotateVector({R,0,Z}); };
            const FVector A=Rim(-22.5), B=Rim(22.5);
            Beam(A,B,107,52,Tier%2 ? Malachite : Painted);
            Beam(A-Up*25,B-Up*25,111,8,Copper);
            const FQuat Q=ZTurn(45*I);
            Box(A-Up*8,{114,84,70},Redwood,ZTurn(45*I-22.5));
            Beam(A,A-Q.RotateVector({96,-39,-67}),26,26,Redwood);
            if (!Tier && Old) Lotus((A+B)*.5-Up*31,44,Q*FQuat(FVector::ForwardVector,UE_DOUBLE_PI));
        }
    }
    if (PaintedHall)
    {
        Light({-252,-254,639},FLinearColor(1,.761,.531),8150,813);
        Light({169,208,505},FLinearColor(.52,.737,1.),10800,692);
    }
    else
    {
        Light({-292,-223,643},FLinearColor(1,.724,.457),Old ? 7100 : 6450,811);
        Light({121,241,483},Moon,Old ? 7640 : 8950,705);
    }

    int32 Count=0,DecorationCollisions=0,StoneCollisions=0;
    for (int I=0;I<BatchCount;++I)
    {
        auto& Group=Batches[I];
        if (Group.IsEmpty()) continue;
        auto* Piece=NewObject<UInstancedStaticMeshComponent>(this);
        Piece->SetupAttachment(RootComponent);
        Piece->SetMobility(EComponentMobility::Movable);
        Piece->SetStaticMesh(Shapes[I/TintCount]);
        if (I%TintCount!=Native) Piece->SetMaterial(0,Surfaces[I%TintCount]);
        if (I/TintCount==Lanterns) Piece->SetMaterial(2,Surfaces[Paper]);
        if ((!Old && I/TintCount==Lattice) || I/TintCount==Pendant || I/TintCount==Lintel)
            Piece->SetCastShadow(false);
        Piece->SetCanEverAffectNavigation(false);
        Piece->SetGenerateOverlapEvents(false);
        Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Piece->AddInstances(Group,false,false,false);
        Piece->RegisterComponent();
        Sections.Add(Piece);
        Count+=Group.Num();
        if (I/TintCount>=StoneStep &&
            (Piece->GetCollisionEnabled()!=ECollisionEnabled::NoCollision || Piece->GetGenerateOverlapEvents()))
            ++StoneCollisions;
        if ((I/TintCount==Pendant || I/TintCount==Lintel) &&
            (Piece->GetCollisionEnabled()!=ECollisionEnabled::NoCollision || Piece->GetGenerateOverlapEvents()))
            ++DecorationCollisions;
    }
    if (Stone)
    {
        auto Total=[&](Form Type){ return Batches[int(Type)*int(TintCount)+int(Native)].Num(); };
        UE_LOG(LogTemp,Display,TEXT("JC_ALTAR_POST lacquer=%d"),Total(LacquerPost));
        UE_LOG(LogTemp,Display,TEXT("JC_QIGUANG steps=%d landings=%d bases=%d dado=%d collision=%d"),
               Total(StoneStep),Total(Landing),Total(Foot),Total(Dado),StoneCollisions);
    }
    if (PaintedHall)
        UE_LOG(LogTemp,Display,TEXT("JC_ZHAOYING beams=%d lamps=%d collision=%d"),
               Batches[int(Lintel)*int(TintCount)+int(Native)].Num(),
               Batches[int(Pendant)*int(TintCount)+int(Native)].Num(),DecorationCollisions);
    UE_LOG(LogTemp,Display,TEXT("JC_ALTAR original=%d niche=%d corbels=%d grilles=%d"),
           Old,Batches[int(ShrineMesh)*int(TintCount)+int(Native)].Num(),Batches[int(Crown)*int(TintCount)+int(Native)].Num(),
           Batches[int(Lattice)*int(TintCount)+int(Native)].Num());
    UE_LOG(LogTemp,Display,TEXT("JC_SANCTUM_HALL pieces=%d batches=%d supports=%d ready=%d"),
           Count,Sections.Num(),Supports.Num(),Ready());
}
