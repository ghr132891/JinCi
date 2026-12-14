#include "RafterGallery.h"
#include "Canopy.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace Rafter
{
    enum Form { BeamBox, Turning, RoundBead, StoneLamp, Effigy, Wing, Knot, BellWeight, Halo, Tide, Forms };
    enum Coat { OakBoard, Vermilion, AshlarStone, PaleStone, GreyTile, ScrollWork, OldBrass, Malachite, SilkRed, Charcoal, Azure, NativeSurface, Coats };
}

ARafterGallery::ARafterGallery()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("BentFrame")));
    if (IsRunningCommandlet() && (FParse::Param(FCommandLine::Get(),TEXT("JinCiImportGrotto"))
        || FParse::Param(FCommandLine::Get(),TEXT("JinCiImportRafters"))
        || FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim")))) return;
    for (const TCHAR* Name : {TEXT("/Engine/BasicShapes/Cube"),TEXT("/Engine/BasicShapes/Cylinder"),
        TEXT("/Engine/BasicShapes/Sphere"),TEXT("/Game/Grotto/SM_Lamp"),
        TEXT("/Game/Rafters/SM_Puppet"),TEXT("/Game/Rafters/SM_Feather"),
        TEXT("/Game/Rafters/SM_Tassel"),TEXT("/Game/Rafters/SM_Counterweight"),
        TEXT("/Game/Pilgrim/SM_Halo"),TEXT("/Game/Pilgrim/SM_Tide")})
    {
        ConstructorHelpers::FObjectFinder<UStaticMesh> Found(Name);
        Shapes.Add(Found.Object);
    }
    for (const TCHAR* Name : {TEXT("/Game/Detail/Materials/M_Boards"),TEXT("/Game/Detail/Materials/M_Posts"),
        TEXT("/Game/Detail/Materials/M_Bank"),TEXT("/Game/Detail/Materials/M_Plaster"),
        TEXT("/Game/Detail/Materials/M_Coping"),TEXT("/Game/Detail/Materials/M_Scroll"),
        TEXT("/Game/Blockout/MI_Gold"),TEXT("/Game/Blockout/MI_Jade"),
        TEXT("/Game/Blockout/MI_Red"),TEXT("/Game/Blockout/MI_Ink"),TEXT("/Game/Blockout/MI_Wind")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Found(Name);
        Finishes.Add(Found.Object);
    }
}

void ARafterGallery::Build()
{
    using namespace Rafter;
    if (Built || Shapes.Num()!=Forms || Finishes.Num()!=NativeSurface) return;
    for (const auto& Shape : Shapes) if (!Shape) return;
    for (const auto& Material : Finishes) if (!Material) return;
    const FVector Origin(2900,3950,4600);
    // Keep the detailed joinery instanced and separate from the few gameplay
    // collision primitives. Movement sweeps see a continuous four-sided floor.
    TArray<FTransform> Batches[int(Forms)*int(Coats)];
    auto Put=[&](Form Shape,Coat Material,FVector Position,FVector Dimensions,FQuat Rotation=FQuat::Identity)
    {
        const FTransform T(Rotation,Position,Dimensions*.01);
        Batches[int(Shape)*Coats+int(Material)].Add(T.GetRelativeTransform(GetActorTransform()));
    };
    auto Block=[&](FVector Position,FVector Size,FQuat Rotation,bool CameraOnly=false)
    {
        auto* Box=NewObject<UBoxComponent>(this);
        Box->SetupAttachment(RootComponent);
        Box->InitBoxExtent(Size*.5);
        Box->SetMobility(EComponentMobility::Movable);
        Box->SetCanEverAffectNavigation(false);
        Box->SetGenerateOverlapEvents(false);
        Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Box->SetCollisionResponseToAllChannels(CameraOnly ? ECR_Ignore : ECR_Block);
        Box->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
        Box->SetRelativeTransform(FTransform(Rotation,Position).GetRelativeTransform(GetActorTransform()));
        Box->RegisterComponent();
    };
    auto Rod=[&](FVector A,FVector B,double D,Coat Mat)
    {
        const FVector Axis=B-A;
        Put(Turning,Mat,(A+B)*.5,{D,D,Axis.Size()},FQuat::FindBetweenNormals(FVector::UpVector,Axis.GetSafeNormal()));
    };
    auto Light=[&](FVector Location,FLinearColor Tint,float Power,float Reach)
    {
        auto* L=NewObject<UPointLightComponent>(this);
        L->SetupAttachment(RootComponent);
        L->SetMobility(EComponentMobility::Movable);
        L->SetRelativeLocation(GetActorTransform().InverseTransformPosition(Location));
        L->SetCastShadows(false);
        L->SetLightColor(Tint);
        L->SetIntensity(Power);
        L->SetAttenuationRadius(Reach);
        L->RegisterComponent();
    };
    auto Shade=[&](FVector Center)
    {
        // Warm silk globes with two brass caps, nested wooden collars,
        // suspended bead and a short fringe of overlapping tassels.
        auto Ring=[&](double Z,double D,double H,Coat Paint)
        {
            Put(Turning,Paint,Center+FVector(0,0,Z),{D,D,H});
        };
        Put(RoundBead,SilkRed,Center,{89,89,86});
        for (double Sign : {-1.,1.})
        {
            Ring(33*Sign,59,3,OldBrass);
            Ring(38*Sign,50,8,Vermilion);
            Ring(43*Sign,45,3,OldBrass);
            Ring(49*Sign,32,10,OakBoard);
            Ring(55*Sign,20,3,OldBrass);
        }
        Ring(99,3,86,OakBoard);
        Ring(-66,4,23,OldBrass);
        Put(RoundBead,Malachite,Center-FVector(0,0,64),{14,14,18});
        for (int I=0;I<12;++I)
        {
            const double A=I*UE_DOUBLE_PI/6;
            const FVector V(FMath::Cos(A),FMath::Sin(A),0);
            for (int J=-3;J<3;++J)
            {
                auto Rib=[&](double T)
                {
                    return Center+V*(44.9*FMath::Cos(T*.31))+FVector(0,0,43.4*FMath::Sin(T*.31));
                };
                Rod(Rib(J),Rib(J+1),1.6,Vermilion);
            }
            Rod(Center+V*2-FVector(0,0,76),Center+V*7-FVector(0,0,109+I%3*2),2.6,SilkRed);
        }
    };

    // The two long strips own all corners. The short strips close the sides.
    // Hole in world coordinates: x (2100,3700), y (3400,4500), no inner rail.
    for (int Side=0;Side<4;++Side)
    {
        const bool Long=(Side%2)==0;
        const double Half=Long ? 1400 : 1150;
        const double Depth=Long ? 1150 : 1400;
        const double Run=Long ? 2800 : 1100;
        const FQuat Basis=FRotator(0,90.*Side,0).Quaternion();
        auto P=[&](double X,double Y,double Z)
        {
            return Origin+Basis.RotateVector(FVector(X,Depth+Y,Z));
        };
        auto Bar=[&](double X,double Y,double Z,double A,double B,double H,Coat M)
        {
            Put(BeamBox,M,P(X,Y,Z),{A,B,H},Basis);
        };
        auto Disc=[&](double X,double Y,double Z,double D,double H,Coat M)
        {
            Put(Turning,M,P(X,Y,Z),{D,D,H},Basis);
        };
        auto Brace=[&](FVector A,FVector B,double W,double H,Coat M)
        {
            Put(BeamBox,M,(A+B)*.5,{(A-B).Size(),W,H},(B-A).Rotation().Quaternion());
        };

        // Flush sleepers under a continuous board surface. Board lines stay
        // in the visual layer, so jumping across the corners cannot snag.
        Block(P(0,-300,-42),{Run,600,84},Basis);
        Bar(0,-300,-45,Run,600,74,OakBoard);
        for (int J=0;J<15;++J)
        {
            const double Y=-20-40*J;
            Bar(0,Y,-4.5,Run-.45,39.25,9,OakBoard);
            for (int K=-1;K<=1;K++)
            {
                const double X=Run*(K*.29+.078*((J*2)%5-2));
                Bar(X,Y,.09,.85,38,.18,Charcoal);
                for (double S : {-1.,1.}) Disc(X+S*4,Y,.15,1.55,.3,GreyTile);
            }
        }
        Bar(0,-569,1,Run,24,2,Malachite);
        Bar(0,-553,1.2,Run,2.8,2.4,OldBrass);
        Bar(0,-584,1.2,Run,2.8,2.4,OldBrass);
        Bar(0,-586,-49,Run,28,99,Vermilion);
        Bar(0,-571,-94,Run,64,17,Malachite);
        Bar(0,-575,-104,Run,54,4,OldBrass);
        for (int I=-2;I<=2;++I)
        {
            const double X=I*Run/5.;
            Bar(X,-569,1.65,62,15,1.2,ScrollWork);
            Put(BeamBox,OldBrass,P(X,-569,2.1),{12,12,1.5},Basis*FRotator(0,45,0).Quaternion());
        }
        // Looking down from the opposite lip reveals the load path into
        // the lower building. Everything beneath the walking surface is
        // decorative, with the open shaft clear all the way down.
        const double Aperture=Long ? 1600 : 1100;
        const int Arches=Long ? 4 : 3;
        const double Spacing=Aperture/Arches;
        Bar(0,-553,-150,Aperture,70,101,OakBoard);
        Bar(0,-592,-152,Aperture,15,43,ScrollWork);
        Bar(0,-589,-187,Aperture,12,7,OldBrass);
        Bar(0,-467,-716,Aperture+450,62,82,Vermilion);
        Bar(0,-467,-763,Aperture+450,73,12,Malachite);
        for (int J=0;J<Arches;++J)
        {
            const double X=Spacing*J-Aperture*.5;
            const double X0=X+128;
            Disc(X0,-465,-1157,72,2150,Vermilion);
            Disc(X0,-465,-219,86,30,Malachite);
            Disc(X0,-465,-239,90,10,OldBrass);
            Disc(X0,-465,-801,79,35,OakBoard);
            Disc(X0,-465,-828,83,16,OldBrass);
            Bar(X0,-465,-280,153,96,44,OakBoard);
            for (double S : {-1.,1.})
            {
                Brace(P(X0+S*19,-465,-458),P(X0+S*183,-465,-272),38,42,Malachite);
                Bar(X0+S*60,-465,-229,39,126,61,Vermilion);
            }
            Brace(P(X0,-461,-392),P(X0,-565,-177),40,44,ScrollWork);
            Bar(X0,-312,-134,109,557,97,Vermilion);
            Rod(P(X0,-502,-796),P(X0+Spacing*.50,-502,-253),6,OakBoard);
        }
        const int Bays=Long ? 6 : 5;
        const double Line=Half-58, Span=2*Line/Bays;
        // A continuous outer balustrade and solid plinths on its outboard line.
        Block(P(0,-48,54),{2*Line,20,108},Basis);
        Bar(0,-48,18,2*Line,30,32,AshlarStone);
        Bar(0,-48,36,2*Line,35,6,PaleStone);
        Bar(0,-48,94,2*Line,17,12,Vermilion);
        Bar(0,-48,103,2*Line,21,8,OakBoard);
        Bar(0,-48,86,2*Line,13,4,OldBrass);
        for (int I=0;I<Bays;++I)
        {
            const double X=-Line+I*Span;
            const double Mid=X+Span*.5;
            for (int J=1;J<8;J++)
            {
                const double X0=X+J*Span/8;
                Bar(X0,-48,61,8,9,52,Vermilion);
                Bar(X0,-48,52,13,15,8,Malachite);
            }
            for (double S : {-1.,1.})
            {
                const double A=Mid+S*Span*.25;
                Put(BeamBox,Malachite,P(A,-53,61),{35,5,35},Basis*FRotator(45,0,0).Quaternion());
                Put(BeamBox,OldBrass,P(A,-57,61),{16,3,16},Basis*FRotator(45,0,0).Quaternion());
            }

            // Each corner post is emitted once. Crossed bracket tiers carry
            // the short flying rafters and the painted perimeter lintels.
            Block(P(X,-58,269),{75,75,538},Basis);
            Bar(X,-58,9,100,100,18,AshlarStone);
            Disc(X,-58,24,95,13,PaleStone);
            Disc(X,-58,37,83,15,GreyTile);
            Disc(X,-58,47,74,8,PaleStone);
            Disc(X,-58,270,60,442,Vermilion);
            for (double Z : {58.,77.,395.,412.})
            {
                Disc(X,-58,Z,64,7,OakBoard);
                Disc(X,-58,Z+4.5,65,2,OldBrass);
            }
            Disc(X,-58,441,73,29,Malachite);
            Bar(X,-58,459,84,84,21,Vermilion);
            Bar(X,-58,472,88,88,5,OldBrass);
            Bar(X,-58,492,183,42,28,Malachite);
            Bar(X,-58,512,46,194,31,ScrollWork);
            for (double S : {-1.,1.})
            {
                Bar(X+S*73,-58,516,44,58,21,Vermilion);
                Bar(X+S*73,-58,530,51,60,8,OldBrass);
                Bar(X,-58+S*78,537,53,44,27,Malachite);
                Brace(P(X+S*21,-58,485),P(X+S*150,-58,559),29,24,ScrollWork);
                Brace(P(X,-58+S*21,495),P(X,-58+S*159,573),30,24,Vermilion);
            }

            // Tie beam above the clear path, with a short diagonal knee.
            Bar(X,-329,601,48,1000,44,OakBoard);
            Bar(X,-329,575,36,999,9,Malachite);
            Brace(P(X,-58,369),P(X,-335,586),30,33,Vermilion);
            Block(P(X,-174,491),{55,260,220},Basis,true);
            if (I%2==0)
            {
                Shade(P(Mid,-140,403));
                Block(P(Mid,-140,403),{85,85,106},Basis,true);
                Light(P(Mid,-178,377),FLinearColor(1,.43,.12),1500,650);
            }
            else
            {
                Put(StoneLamp,NativeSurface,P(Mid,-95,0),FVector(66.),Basis);
                Block(P(Mid,-95,51),{43,43,102},Basis);
            }
        }
        Bar(0,-58,554,2*Half+60,79,56,OakBoard);
        Bar(0,-100,555,2*Half+60,9,34,ScrollWork);
        for (double Z : {535.,575.}) Bar(0,-106,Z,2*Half+60,8,4,OldBrass);
        Bar(0,-587,621,2*Half-810,68,66,Vermilion);
        Bar(0,-623,617,2*Half-810,7,39,ScrollWork);
        Bar(0,-626,592,2*Half-810,9,5,OldBrass);
        // Folded roof section and an eased corner profile. The open sky well
        // above the puppet admits direct sunlight into the hollow center.
        const int Rafters=Bays*12;
        const double Width=2*Half+340;
        for (int I=0;I<Rafters;++I)
        {
            const double X=(I+.5)*Width/Rafters-Width*.5;
            const double Edge=FMath::SmoothStep(Half-390,Half+170,FMath::Abs(X));
            const double Rise=Edge*96;
            const double Start=-620+Edge*496;
            const double Over=150+Edge*65;
            const double Shadow=Width/Rafters+1;
            Brace(P(X,Start,720),P(X,Over,617+Rise),Shadow,38,GreyTile);
            Brace(P(X,Start,691),P(X,Over+20,586+Rise),19,27,Vermilion);
            Rod(P(X,Start,739),P(X,Over+24,635+Rise),20,GreyTile);
            Rod(P(X,Over+20,635+Rise),P(X,Over+27,635+Rise),21,Malachite);
            Rod(P(X,Over+27,635+Rise),P(X,Over+29,635+Rise),9,OldBrass);
        }
        for (double S : {-1.,1.})
        {
            // Outboard diagonal stays frame the knots without crossing
            // eye height, movement paths or the strands animated in combat.
            Rod(P(S*(Half-100),-58,531),P(S*(Half-650),-594,712),7,OldBrass);
            Rod(P(S*(Half-100),-79,531),P(S*(Half-650),-615,712),8,OakBoard);
        }
        Block(P(0,-245,625),{2*Half,900,102},Basis,true);
        Light(P(0,-471,462),FLinearColor(.54,.73,.93),1940,1010);
    }
    // A king post truss carries the overhead tackle. Keep its entire span
    // above the clear sightline from the eastern landing to the puppet.
    for (double S : {-1.,1.})
    {
        const FVector D(0,S*32,0);
        Put(BeamBox,Vermilion,Origin+FVector(0,0,874)+D,{1740,40,76});
        Put(BeamBox,OldBrass,Origin+FVector(0,0,843)+D,{1744,42,6});
        for (double T : {-1.,1.})
        {
            const FVector A=Origin+FVector(T*575,0,857)+D;
            const FVector B=Origin+FVector(T*765,0,635)+D;
            Put(BeamBox,Malachite,(A+B)*.5,{(B-A).Size(),41,39},(B-A).Rotation().Quaternion());
            Put(BeamBox,ScrollWork,Origin+FVector(T*763,0,754)+D,{74,46,272});
            Put(BeamBox,OldBrass,Origin+FVector(T*760,0,802)+D,{80,54,12});
        }
        Rod(Origin+FVector(0,S*538,645),Origin+FVector(0,S*127,861),12,OakBoard);
        Rod(Origin+FVector(0,S*95,865),Origin+FVector(0,S*247,819),7,OldBrass);
    }
    Put(BeamBox,OakBoard,Origin+FVector(0,0,837),{51,589,43});
    for (double Y : {-220.,0.,220.})
    {
        for (double X : {-15.,15.})
            Rod(Origin+FVector(X-4,Y,805),Origin+FVector(X+4,Y,805),67,OldBrass);
        Rod(Origin+FVector(-16,Y,805),Origin+FVector(16,Y,805),48,Malachite);
    }
    Light(Origin+FVector(-342,128,365),FLinearColor(1,.65,.37),2800,895);
    Light(Origin+FVector(307,-195,423),FLinearColor(.35,.69,1),2450,937);
    int32 Drawn=0;
    for (int I=0;I<int(Forms)*int(Coats);++I)
    {
        auto& Set=Batches[I];
        if (Set.IsEmpty()) continue;
        auto* Mesh=NewObject<UInstancedStaticMeshComponent>(this);
        Mesh->SetupAttachment(RootComponent);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetStaticMesh(Shapes[I/Coats]);
        if (I%Coats!=NativeSurface) Mesh->SetMaterial(0,Finishes[I%Coats]);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->AddInstances(Set,false,false,false);
        Mesh->RegisterComponent();
        Drawn+=Set.Num();
    }
    BuildEffects();
    Built=Drawn>0;
    UE_LOG(LogTemp,Display,TEXT("JC_RAFTERS %d pieces, deck Z=4600"),Drawn);
}

void ARafterGallery::BuildEffects()
{
    using namespace Rafter;
    auto Create=[&](Form Shape,Coat Material=NativeSurface,bool Instanced=false)->Piece*
    {
        Piece* Part=Instanced ? NewObject<UInstancedStaticMeshComponent>(this) :
                               NewObject<UStaticMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCanEverAffectNavigation(false);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetStaticMesh(Shapes[Shape]);
        if (Material!=NativeSurface) Part->SetMaterial(0,Finishes[Material]);
        Part->SetCastShadow(Shape==Effigy || Shape==BellWeight || Shape==Wing || Shape==Knot);
        Part->SetVisibility(false);
        Part->RegisterComponent();
        Drawables.Add(Part);
        return Part;
    };
    auto Batch=[&](Coat Material)
    {
        return CastChecked<UInstancedStaticMeshComponent>(Create(BeamBox,Material,true));
    };
    Doll=Create(Effigy);
    Weight=Create(BellWeight);
    LiftCord=Create(Turning,OakBoard);
    for (int I=0;I<2;++I)
    {
        Hands[I]=Create(Turning,OldBrass);
        Burst[I]=Create(I ? Tide : Halo);
        Wings[I].Figure=Create(Wing);
        Wings[I].Wake=Create(Tide);
        Wings[I].Flash=Create(BeamBox,OldBrass);
        Wings[I].Stripe=Batch(SilkRed);
    }
    for (auto& Line : Knots)
    {
        Line.Bell=Create(Knot);
        Line.Cord=Create(Turning,Vermilion);
        Line.Tether=Create(Turning,OldBrass);
        Line.Mark=Create(Halo);
        Line.Released=Create(Tide);
    }
    Danger=Create(Halo,SilkRed);
    ClockFace=Create(Halo);
    Cloud=Create(Halo,Charcoal);
    Drops=Batch(Charcoal);
    Spray=Batch(Azure);
    ExitMark=Create(Tide);
    ExitPulse=Create(Tide);
    WarningLamp=NewObject<UPointLightComponent>(this);
    WarningLamp->SetupAttachment(RootComponent);
    WarningLamp->SetMobility(EComponentMobility::Movable);
    WarningLamp->SetLightColor(FLinearColor(1,.22,.045));
    WarningLamp->SetIntensity(1480);
    WarningLamp->SetAttenuationRadius(445);
    WarningLamp->SetCastShadows(false);
    WarningLamp->SetVisibility(false);
    WarningLamp->RegisterComponent();
    Scratch.Reserve(84);
}

bool ARafterGallery::Ready() const
{
    if (!Built || !WarningLamp || Shapes.Num()!=Rafter::Forms || Finishes.Num()!=Rafter::NativeSurface)
        return false;
    for (const auto& Shape : Shapes) if (!Shape) return false;
    for (const auto& Material : Finishes) if (!Material) return false;
    for (const auto* Part : Drawables)
        if (!IsValid(Part) || !Part->IsRegistered() || !Part->GetStaticMesh()) return false;
    return Drawables.Num()==3+2*6+3*5+7 && WarningLamp->IsRegistered();
}

void ARafterGallery::Refresh(const JinCi::Canopy& C,float Time,float FallTime)
{
    if (!Built) return;
    const FVector Center(2900,3950,4600), Up=FVector::UpVector;
    const double T=Time;
    auto Reveal=[](Piece* Part,bool Visible)
    {
        if (Part->IsVisible()!=Visible) Part->SetVisibility(Visible);
    };
    auto Place=[&](Piece* Part,bool Visible,FVector Where,FQuat Rotation,FVector Scale=FVector::OneVector)
    {
        if (Visible) Part->SetWorldTransform(FTransform(Rotation,Where,Scale));
        Reveal(Part,Visible);
    };
    auto Ring=[&](Piece* Part,bool Visible,FVector Where,double Angle,double Radius)
    {
        Place(Part,Visible,Where,FRotator(0,Angle,0).Quaternion(),FVector(FMath::Max(.03,Radius*.01)));
    };
    auto Cord=[&](Piece* Part,bool Visible,FVector Start,FVector End,double Diameter)
    {
        const FVector D=End-Start;
        if (!Visible || D.SizeSquared()<4) { Reveal(Part,false); return; }
        Place(Part,true,(Start+End)*.5,FQuat::FindBetweenNormals(Up,D.GetSafeNormal()),
              FVector(Diameter,Diameter,D.Size())*.01);
    };
    // All transient lines of one material are uploaded together. Each pass
    // has a fixed instance count; outside its active window it is hidden.
    auto Paint=[&](UInstancedStaticMeshComponent* Batch)
    {
        const bool Draw=!Scratch.IsEmpty();
        if (Draw)
        {
            if (!Batch->GetInstanceCount()) Batch->AddInstances(Scratch,false,true,false);
            else Batch->BatchUpdateInstancesTransforms(0,Scratch,true,true,true);
        }
        Reveal(Batch,Draw);
        Scratch.Reset();
    };

    // The initial gap from the weight to the crown is 130 cm. At impact
    // the suspended figure starts dropping with the weight. Both move as
    // rigid bodies and leave the sightline through the center of the well.
    const bool Falling=FallTime>=0 && FallTime<1.2f;
    const bool Alive=FallTime<0 && !C.Won();
    const bool OnStage=Alive || Falling;
    const double Elapsed=FMath::Clamp(double(FallTime),0.,1.2);
    const double Descent=65.*Elapsed+490.*Elapsed*Elapsed;
    const double HitDepth=FMath::Max(0.,Descent-130.);
    const double After=FMath::Clamp((Elapsed-.453)/.747,0.,1.);
    const double Bob=8*FMath::Sin(1.74*T);
    const double Yaw=180.+2.2*FMath::Sin(.94*T);
    const FVector Silhouette=Center+FVector(0,9*FMath::Sin(.77*T),-53+Bob-HitDepth);
    const FQuat DollPose=FRotator(-8*After,Yaw+22*After,2*FMath::Sin(1.22*T)+14*After).Quaternion();
    const FVector Cap=Center+FVector(0,0,542+Bob-Descent);
    const FQuat CapPose=FRotator(0,180-6*After,0).Quaternion();
    Place(Doll,OnStage,Silhouette,DollPose);
    Place(Weight,OnStage,Cap,CapPose);
    Cord(LiftCord,Alive,Center+805*Up,Cap+217*Up,12.);
    for (int I=0;I<2;++I)
    {
        const double S=I==0 ? 1. : -1.;
        const FVector Grip=Silhouette+DollPose.RotateVector(FVector(-31,-149*S,389));
        Cord(Hands[I],OnStage && HitDepth<=0,Center+FVector(0,220*S,805),Grip,5.2);
        const double Pulse=(Elapsed-.45-.10*I)/.58;
        Ring(Burst[I],Falling && Pulse>0 && Pulse<1,Center+Up*(395-320*Pulse),
             100*T*(I ? 1. : -1.),55+435*Pulse);
    }

    // One anchored knot on each outer half of the gallery. Retraction is
    // visual only, so a restored save doesn't replay an old release event.
    for (int I=0;I<3;++I)
    {
        auto& Line=Knots[I];
        const FVector Root(C.KnotX(I),C.KnotY(I),4600);
        const FVector Outward=(Root-Center).GetSafeNormal2D();
        const FVector Pivot=Root+Outward*103+Up*597;
        const bool Open=(C.Mask&(1<<I))!=0;
        if (LastMask>=0 && Open && !(LastMask&(1<<I))) Line.RecoilAt=Time;
        if (!Open || Time<Line.RecoilAt) Line.RecoilAt=-1;
        const double Age=Line.RecoilAt>=0 ? double(Time-Line.RecoilAt) : 1.;
        const bool Hanging=!Open || Age<.54;
        const bool Chime=C.Active==I && C.Warning>0;
        const double Lift=Open ? 315*FMath::SmoothStep(0.,.54,Age) : 0.;
        const double Swing=(Chime ? 9. : 2.3)*FMath::Sin((Chime ? 8. : 2.)*T+I*1.7);
        const FQuat Pose=FRotator(Swing*.32,(-Outward).Rotation().Yaw+4*FMath::Sin(T+I),Swing).Quaternion();
        const FVector Hook=Pivot-Up*(231-Lift*.75);
        const FVector Foot=Hook-Pose.RotateVector(Up*285);
        Place(Line.Bell,Hanging,Foot,Pose);
        Cord(Line.Cord,Hanging,Pivot,Hook,6.4);
        Cord(Line.Tether,!Open && Alive,Pivot,Cap+Up*212+Outward*48,5);
        Ring(Line.Mark,!Open,Root+Up*7,29*T+48*I,81+4*FMath::Sin(2.5*T+I));
        Ring(Line.Released,Open,Root+Up*7,-38*T,44+125*FMath::Max(0.,1.-Age*1.5));
    }
    LastMask=C.Mask;

    // Flight follows the actual patrol. The warning rectangle uses gameplay's
    // LAST tracked center, yaw and local extents, including its final lock.
    for (int I=0;I<2;++I)
    {
        const auto& B=C.Birds[I];
        auto& W=Wings[I];
        const bool Flying=B.Mist>0;
        const bool Warn=Flying && B.Warning>0;
        const bool Still=B.Dwell>0;
        const FVector Site(B.X,B.Y,4600);
        const double Hover=(Warn ? 118. : Still ? 49. : 79.)+8*FMath::Sin(3.4*T+2*I);
        const double WingYaw=Warn ? B.AimYaw : B.Yaw;
        const FQuat Rotation=FRotator(Still ? 1.5 : -7.,WingYaw,4*FMath::Sin(3*T+I)).Quaternion();
        Place(W.Figure,Flying,Site+Up*Hover,Rotation);
        Ring(W.Wake,Flying && Still && !Warn,Site+Up*9,55*T,43+5*FMath::Sin(4*T));
        const FQuat Frame=FRotator(0,B.AimYaw,0).Quaternion();
        const FVector Aim(B.AimX,B.AimY,4610+3*I);
        if (Warn)
        {
            auto Stripe=[&](double X,double Y,double L,double Width,double A)
            {
                const FQuat Q=Frame*FRotator(0,A,0).Quaternion();
                Scratch.Emplace(Q,Aim+Frame.RotateVector(FVector(X,Y,0)),FVector(L,Width,2.8)*.01);
            };
            for (double S : {-1.,1.})
            {
                Stripe(0,67*S,420,6,0);
                Stripe(207*S,0,6,128,0);
            }
            for (int J=-3;J<=3;++J)
                for (double S : {-1.,1.}) Stripe(52*J,27*S,59,4,-58*S);
        }
        Paint(W.Stripe);
        const double Advance=1.-B.Warning/1.5;
        Place(W.Flash,Warn,Aim+Frame.RotateVector(FVector(-203+406*Advance,0,3)),Frame,{.10,1.32,.032});
    }

    // The outer red ring always describes exactly the 145 cm rain hazard.
    // Its inner brass circle contracts during warning, then pulses once per hit interval.
    const bool Hazard=C.Active>=0 && C.Active<3 && (C.Warning>0 || C.Rain>0) && !C.Won();
    const bool Wet=Hazard && C.Rain>0;
    const FVector Storm=Hazard ? FVector(C.KnotX(C.Active),C.KnotY(C.Active),4600) : Center;
    const double Remaining=Wet ? FMath::Frac(C.Rain*2.) : C.Warning/FMath::Max(C.Duration,.01f);
    Ring(Danger,Hazard,Storm+Up*12,-45*T,145);
    Ring(ClockFace,Hazard,Storm+Up*15,81*T,15+128*Remaining);
    Ring(Cloud,Wet,Storm+Up*405,90*T,136);
    if (Hazard)
    {
        WarningLamp->SetWorldLocation(Storm+Up*180);
        WarningLamp->SetIntensity((Wet ? 1750. : 1130.)+300*FMath::Sin(T*12));
    }
    if (WarningLamp->IsVisible()!=Hazard) WarningLamp->SetVisibility(Hazard);
    if (Wet)
    {
        // A sunflower distribution avoids concentric rows at any viewing angle.
        for (int J=0;J<80;++J)
        {
            const double Angle=2.39996323*J;
            const double R=131.*FMath::Sqrt((J+.5)/80.);
            const double Phase=FMath::Frac(T*(2.19+.07*(J%7))+.37581*J);
            const FVector D(R*FMath::Cos(Angle),R*FMath::Sin(Angle),0);
            const double Length=21+7*(J%5);
            Scratch.Emplace(FQuat::Identity,Storm+D+Up*(38+333*(1-Phase)),
                            FVector(.026,.026,Length*.01));
        }
    }
    Paint(Drops);
    if (Wet)
    {
        for (int J=0;J<32;++J)
        {
            const double A=2.39996323*J;
            const double R=128.*FMath::Sqrt((J+.5)/32.);
            const double Phase=FMath::Frac(2.7*T+.66271*J);
            const FVector D(R*FMath::Cos(A),R*FMath::Sin(A),0);
            const FVector P=Storm+D+Up*(9+14*FMath::Sin(UE_DOUBLE_PI*Phase*.5));
            Scratch.Emplace(FRotator(58.-100.*Phase,137.51*J,0).Quaternion(),P,FVector(.135,.018,.016));
        }
    }
    Paint(Spray);

    const FVector Return(1800,3950,4600);
    const double Cycle=FMath::Frac(.75*T);
    Ring(ExitMark,true,Return+Up*8,31*T,116);
    Ring(ExitPulse,true,Return+Up*(15+79*Cycle),-47*T,105-79*Cycle);
}
