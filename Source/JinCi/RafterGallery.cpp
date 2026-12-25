#include "RafterGallery.h"
#include "Canopy.h"
#include "Xisuo.h"
#include "Chuishou.h"
#include "GardenEdition.h"
#include "ProceduralMeshComponent.h"
#include "TheatrePose.h"
#include "WellLayout.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace Rafter
{
    bool Theatre()
    {
#if UE_BUILD_SHIPPING
        return false;
#else
        static const bool Old=FParse::Param(FCommandLine::Get(),TEXT("JinCiOldTheatre")) ||
                              FParse::Param(FCommandLine::Get(),TEXT("JinCiTheatreReel"));
        return Old;
#endif
    }

    bool Qiansi()
    {
#if UE_BUILD_SHIPPING
        return true;
#else
        static const bool New=!Theatre() && !FParse::Param(FCommandLine::Get(),TEXT("JinCiOldNuo")) &&
                                !FParse::Param(FCommandLine::Get(),TEXT("JinCiNuoReel"));
        return New;
#endif
    }

    bool OpenShaft()
    {
#if UE_BUILD_SHIPPING
        return false;
#else
        static const bool Legacy=Theatre() || FParse::Param(FCommandLine::Get(),TEXT("JinCiOldWell")) ||
                                 FParse::Param(FCommandLine::Get(),TEXT("JinCiNuoReel"));
        return Legacy;
#endif
    }

    bool Lingguang()
    {
#if UE_BUILD_SHIPPING
        return true;
#else
        static const bool Current=!OpenShaft() && !FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLoft")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("JinCiQiansiReel")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("JinCiWellReel")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("JinCiWellStudy"));
        return Current;
#endif
    }

    // The previous comparison reels pin their original model as well as their light.
    bool Xianyin()
    {
#if UE_BUILD_SHIPPING
        return true;
#else
        static const bool Use=Lingguang() && Qiansi() && !FParse::Param(FCommandLine::Get(),TEXT("JinCiOldQiansi"));
        return Use;
#endif
    }

    bool Langying()
    {
#if UE_BUILD_SHIPPING
        return true;
#else
        static const bool Use=Xianyin() && !FParse::Param(FCommandLine::Get(),TEXT("JinCiOldLangying")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("JinCiXianyinReel"));
        return Use;
#endif
    }

    enum Form { BeamBox, Turning, RoundBead, StoneLamp, Effigy, Wing, Knot, BellWeight, Halo, Tide, Visage, Limb, RightHand, LeftHand, Votive, Pin, Nail, Droplet, LongSilk, Enclosure, Bent, Lantern, PoolSurface, ScreenBay, PillarSet, ClimbingRail, HeaderPanel, LongDeck, ShortDeck, Fascia, Forms };
    int32 ShapeCount() { return OpenShaft() ? Enclosure : !Lingguang() ? ScreenBay : Langying() ? Forms : LongDeck; }
    enum Coat { OakBoard, Vermilion, AshlarStone, PaleStone, GreyTile, ScrollWork, OldBrass, Malachite, SilkRed, Charcoal, Azure, RedShade, NativeSurface, Coats };
}

ARafterGallery::ARafterGallery()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("BentFrame")));
    if (IsRunningCommandlet() && (FParse::Param(FCommandLine::Get(),TEXT("JinCiImportGrotto"))
        || FParse::Param(FCommandLine::Get(),TEXT("JinCiImportRafters"))
        || FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim")))) return;
    const bool Old=Rafter::Theatre();
    const bool Current=Rafter::Xianyin();
    const bool New=Rafter::Qiansi();
    for (const TCHAR* Name : {TEXT("/Engine/BasicShapes/Cube"),TEXT("/Engine/BasicShapes/Cylinder"),
        TEXT("/Engine/BasicShapes/Sphere"),TEXT("/Game/Grotto/SM_Lamp"),
        Old ? TEXT("/Game/Theatre/SM_TheatreBody") : Current ? TEXT("/Game/Xianyin/SM_XianyinBody") : New ? TEXT("/Game/Qiansi/SM_QiansiBody") : TEXT("/Game/Nuo/SM_NuoBody"),TEXT("/Game/Rafters/SM_Feather"),
        TEXT("/Game/Rafters/SM_Tassel"),TEXT("/Game/Loom/SM_MulingWeight"),
        TEXT("/Game/Pilgrim/SM_Halo"),TEXT("/Game/Pilgrim/SM_Tide"),
        Old ? TEXT("/Game/Theatre/SM_TheatreMask") : Current ? TEXT("/Game/Xianyin/SM_XianyinMask") : New ? TEXT("/Game/Qiansi/SM_QiansiMask") : TEXT("/Game/Nuo/SM_NuoMask"),
        Old ? TEXT("/Game/Loom/SM_MulingLink") : Current ? TEXT("/Game/Xianyin/SM_XianyinLink") : New ? TEXT("/Game/Qiansi/SM_QiansiLink") : TEXT("/Game/Nuo/SM_NuoLink"),
        Old ? TEXT("/Game/Theatre/SM_TheatreHand") : Current ? TEXT("/Game/Xianyin/SM_XianyinHand") : New ? TEXT("/Game/Qiansi/SM_QiansiHand") : TEXT("/Game/Nuo/SM_NuoHand"),
        Old ? TEXT("/Game/Theatre/SM_TheatreLeft") : Current ? TEXT("/Game/Xianyin/SM_XianyinLeft") : New ? TEXT("/Game/Qiansi/SM_QiansiLeft") : TEXT("/Game/Nuo/SM_NuoLeft"),
        Old ? TEXT("/Game/Theatre/SM_TheatreVotive") : Current ? TEXT("/Game/Xianyin/SM_XianyinVotive") : New ? TEXT("/Game/Qiansi/SM_QiansiVotive") : TEXT("/Game/Nuo/SM_NuoVotive"),
        Old ? TEXT("/Game/Theatre/SM_TheatrePin") : Current ? TEXT("/Game/Xianyin/SM_XianyinPin") : New ? TEXT("/Game/Qiansi/SM_QiansiPin") : TEXT("/Game/Nuo/SM_NuoPin"),
        Old ? TEXT("/Game/Theatre/SM_TheatreNail") : Current ? TEXT("/Game/Xianyin/SM_XianyinNail") : New ? TEXT("/Game/Qiansi/SM_QiansiNail") : TEXT("/Game/Nuo/SM_NuoNail"),
        Old ? TEXT("/Engine/BasicShapes/Sphere") : Current ? TEXT("/Game/Xianyin/SM_XianyinDew") : New ? TEXT("/Game/Qiansi/SM_QiansiDew") : TEXT("/Game/Nuo/SM_NuoDew"),
        Current ? TEXT("/Game/Xianyin/SM_XianyinSilk") : New ? TEXT("/Game/Qiansi/SM_QiansiSilk") : TEXT("/Engine/BasicShapes/Sphere")})
    {
        ConstructorHelpers::FObjectFinder<UStaticMesh> Found(Name);
        Shapes.Add(Found.Object);
    }
    if (!Rafter::OpenShaft())
    {
        for (const TCHAR* Name : {TEXT("/Game/Well/SM_WellEnclosure"),TEXT("/Game/Well/SM_WellBent"),
                                  TEXT("/Game/Well/SM_WellLamp"),TEXT("/Game/Well/SM_WellWater")})
        {
            ConstructorHelpers::FObjectFinder<UStaticMesh> Found(Name);
            Shapes.Add(Found.Object);
        }
    }
    if (Rafter::Lingguang())
    {
        for (const TCHAR* Name : {TEXT("/Game/Lingguang/SM_LingguangShutter"),Rafter::Langying() ?
                                  TEXT("/Game/Langying/SM_LangyingBent") : TEXT("/Game/Lingguang/SM_LingguangBent"),
                                  TEXT("/Game/Lingguang/SM_LingguangRail"),TEXT("/Game/Lingguang/SM_LingguangFrieze")})
        {
            ConstructorHelpers::FObjectFinder<UStaticMesh> Found(Name);
            Shapes.Add(Found.Object);
        }
    }
    if (Rafter::Langying())
    {
        for (const TCHAR* Name : {TEXT("/Game/Langying/SM_LangyingLong"),TEXT("/Game/Langying/SM_LangyingShort"),
                                  TEXT("/Game/Langying/SM_LangyingFascia")})
        {
            ConstructorHelpers::FObjectFinder<UStaticMesh> Found(Name);
            Shapes.Add(Found.Object);
        }
    }

    for (const TCHAR* Name : {TEXT("/Game/Detail/Materials/M_Boards"),TEXT("/Game/Detail/Materials/M_Posts"),
        TEXT("/Game/Detail/Materials/M_Bank"),TEXT("/Game/Detail/Materials/M_Plaster"),
        TEXT("/Game/Detail/Materials/M_Coping"),TEXT("/Game/Detail/Materials/M_Scroll"),
        TEXT("/Game/Blockout/MI_Gold"),TEXT("/Game/Blockout/MI_Jade"),
        TEXT("/Game/Blockout/MI_Red"),TEXT("/Game/Blockout/MI_Ink"),TEXT("/Game/Blockout/MI_Wind"),
        Rafter::Lingguang() ? TEXT("/Game/Lingguang/M_LingguangSilk") : TEXT("/Game/Blockout/MI_Red")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Found(Name);
        Finishes.Add(Found.Object);
    }
}

int ARafterGallery::PendingPaint(bool Prepare,int* Cursor) const
{
#if WITH_EDITOR
    if (!FApp::CanEverRender() || IsRunningCommandlet()) return 0;
    const double Start=FPlatformTime::Seconds();
    int Pending=0,Busy=0,Requests=0;
    TSet<UMaterialInterface*> Seen;
    // These slots carry the well, shutters, painted brackets and gallery deck.
    // Reading static material slots on a compiling mesh can block the game thread.
    for (int I=Rafter::Enclosure; I<Shapes.Num(); ++I)
    {
        const auto* Shape=Shapes[I].Get();
        if (!Shape) continue;
        if (Shape->IsCompiling()) { ++Busy; continue; }
        for (const auto& Slot : Shape->GetStaticMaterials())
        {
            auto* Mat=Slot.MaterialInterface.Get();
            if (!Mat || Seen.Contains(Mat)) continue;
            Seen.Add(Mat);
            if (Mat->IsComplete()) continue;
            ++Pending;
            // Walk the stable slot order once in the approach. Submit at most
            // one warmup per tick. The door check does not use the cursor,
            // so it also covers a mesh which was still compiling on approach.
            if (Cursor && (Requests || Seen.Num()<=*Cursor)) continue;
            if (Prepare && !Mat->IsCompiling())
            {
                Mat->CacheShaders(EMaterialShaderPrecompileMode::Background);
                if (Cursor) *Cursor=Seen.Num();
                ++Requests;
            }
        }
    }
    if (Cursor && !Requests) *Cursor=INDEX_NONE;
    if (Prepare)
        UE_LOG(LogTemp,Display,TEXT("JC_DANCAI materials=%d missing=%d busy=%d requested=%d ms=%.3f frame=%llu"),
            Seen.Num(),Pending,Busy,Requests,(FPlatformTime::Seconds()-Start)*1000.,GFrameCounter);
    return Pending+Busy;
#else
    return 0;
#endif
}

bool ARafterGallery::HasWestGap()
{
#if UE_BUILD_SHIPPING
    return true;
#else
    static const bool Enabled=Rafter::Langying() && !FParse::Param(FCommandLine::Get(),TEXT("JinCiOldXisuo"));
    return Enabled;
#endif
}

void ARafterGallery::Build()
{
    using namespace Rafter;
    const bool Legacy=OpenShaft();
    const bool Carved=Lingguang();
    const bool Deck=Langying();
    if (Built || Shapes.Num()!=ShapeCount() || Finishes.Num()!=NativeSurface) return;
    for (const auto& Shape : Shapes) if (!Shape) return;
    for (const auto& Material : Finishes) if (!Material) return;
    const FVector Origin(2900,3950,4600);
    // Detailed joinery is instanced separately from the walkable boxes.
    TArray<FTransform> Batches[int(Forms)*int(Coats)];
    auto Put=[&](Form Shape,Coat Material,FVector Position,FVector Dimensions,FQuat Rotation=FQuat::Identity)
    {
        const FTransform T(Rotation,Position,Dimensions*.01);
        Batches[int(Shape)*Coats+int(Material)].Add(T.GetRelativeTransform(GetActorTransform()));
    };
    auto Block=[&](FVector Position,FVector Size,FQuat Rotation,bool CameraOnly=false)
    {
        if (CameraOnly) ++CameraBoxes; else ++SolidBoxes;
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
        Put(RoundBead,Carved ? RedShade : SilkRed,Center,{89,89,86});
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

    // Catch short falls at each end of the shaft. Leave the centre
    // open for the counterweight and for falls past the shelves.
    if (HasWestGap())
    {
        using namespace JinCi::Xisuo;
        for (int S : {-1,1})
        {
            const double Y=(S>0 ? NorthLip : SouthLip)-S*JinCi::Xisuo::Depth*.5;
            auto Step=[&](double A,double B,double Z,Coat Material)
            {
                const FVector Center((A+B)*.5,Y,Z-16.), Size(B-A,JinCi::Xisuo::Depth,32.);
                Put(BeamBox,Material,Center,Size);
                Block(Center,Size,FQuat::Identity);
                Put(BeamBox,OldBrass,{A+2.,Y,Z+.35},{4.,Size.Y-6.,.7});
            };
            Step(ShelfStart,ShelfEnd,Bottom,OakBoard);
            for (int I=0;I<Treads;++I)
                Step(ShelfEnd+Going*I,ShelfEnd+Going*(I+1),Bottom+(I+1)*Rise,OakBoard);
            Step(Landing,Landing+160.,Top,Malachite);
        }
        UE_LOG(LogTemp,Display,TEXT("JC_JIETAI shelves=2 depth=%.0f steps=%d"),JinCi::Xisuo::Depth,Treads);
    }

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
        // Local +X points south on the west arm. End its original mesh
        // and sweep at the same board. Keep a narrow return by the shaft.
        const bool Cut=Side==3 && HasWestGap();
        const double Removed=Cut ? JinCi::Xisuo::North-JinCi::Xisuo::South : 0.;
        Block(P(Removed*.5,-300,-42),{Run-Removed,600,84},Basis);
        if (Cut)
        {
            using namespace JinCi::Xisuo;
            auto Slab=[&](double A,double B,double Z,double Thick,Coat Mat)
            {
                const FVector Pos((A+B)*.5,(North+South)*.5,Z-Thick*.5);
                const FVector Size(B-A,North-South,Thick);
                Put(BeamBox,Mat,Pos,Size);
                Block(Pos,Size,FQuat::Identity);
            };
            Slab(Inside,Walk,Top,84.,OakBoard);
            Slab(Foot,Rail,Bottom,36.,OakBoard);
            Slab(Rail,4300.,Top,Top-Bottom+36.,Vermilion);
            for (int I=0;I<Treads;++I)
            {
                const double X=Foot-I*Going,Z=Bottom+(I+1)*Rise;
                Slab(X-Going,X,Z,Z-Bottom+36.,OakBoard);
                Put(BeamBox,OldBrass,{X-2.,(North+South)*.5,Z+.4},{4.,North-South-4.,.8});
            }
            for (double Y : {South-7.,North+7.})
                Put(BeamBox,OldBrass,{(Walk+Rail)*.5,Y,Top+1.7},{Rail-Walk,9.,1.});
            Put(BeamBox,Malachite,{Inside+12.,(North+South)*.5,Top+.8},{10.,North-South,1.6});
            UE_LOG(LogTemp,Display,TEXT("JC_XISUO gap=%.0f drop=%.0f steps=%d strip=%.0f"),
                North-South,Top-Bottom,Treads,Walk-Inside);
        }
        if (Deck)
        {
            // Only the central 16 m of a long run face the well. The boards
            // continue round its two corners without narrowing the aperture.
            Put(Long ? LongDeck : ShortDeck,NativeSurface,P(Removed*.5,0,0),
                {100.*(Run-Removed)/Run,100.,100.},Basis);
            const int32 Panels=Long ? 8 : 6;
            const double Aperture=Long ? 1600. : 1100.;
            const double Span=Aperture/Panels;
            for (int32 I=0;I<Panels;++I)
                Put(Fascia,NativeSurface,P(Span*(I+.5)-Aperture*.5,-600,0),
                    FVector(Span*.5,100.,100.),Basis);
        }
        else
        {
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
        }
        // The 1.24 open frame remains available for matched camera tests.
        if (Legacy)
        {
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
        }
        const int Bays=Long ? 6 : 5;
        const double Line=Half-58, Span=2*Line/Bays;
        // Corner returns keep the dark timber behind the brackets.
        for (double S : {-1.,1.}) Bar(S*(Half+12),76,253,160,Carved ? 22. : 24.,650,OakBoard);
        // A continuous outer balustrade and solid plinths on its outboard line.
        Block(P(0,-48,54),{2*Line,20,108},Basis);
        // A four-metre boom can reach the outside of the shutters from
        // the landing. Clip only the camera and keep the rail navigable.
        Block(P(0,12,270),{2*Half+125,16,624},Basis,true);
        if (!Carved)
        {
            Bar(0,-48,18,2*Line,30,32,AshlarStone);
            Bar(0,-48,36,2*Line,35,6,PaleStone);
            Bar(0,-48,94,2*Line,17,12,Vermilion);
            Bar(0,-48,103,2*Line,21,8,OakBoard);
            Bar(0,-48,86,2*Line,13,4,OldBrass);
        }
        for (int I=0;I<Bays;++I)
        {
            const double X=-Line+I*Span;
            const double Mid=X+Span*.5;
            if (Carved)
            {
                // Span differs by only 2% between the returns and the long sides.
                const FVector Size(Span*100./440.,100.,100.);
                Put(ScreenBay,NativeSurface,P(Mid,0,0),Size,Basis);
                Put(HeaderPanel,NativeSurface,P(Mid,-58,0),Size,Basis);
                Put(PillarSet,NativeSurface,P(X,-58,0),FVector(100.),Basis);
            }
            else
            {
                // Recessed shutters behind the old balustrade. Leave a band of
                // borrowed light between the carved head boards and sill.
                Bar(Mid,76,134,Span+1,24,324,OakBoard);
                Bar(Mid,76,508,Span+1,24,119,OakBoard);
                for (double Z : {110.,295.,448.})
                {
                    Bar(Mid,54,Z,Span+2,25,18,Vermilion);
                    Bar(Mid,40,Z-8,Span+2,4,3,OldBrass);
                }
                for (int K=0;K<20;++K)
                {
                    const double W=Span/20, U=X+W*(K+.5);
                    Bar(U,73,370,W-3.8,22,151,OakBoard);
                    if (K%4==0) Bar(U-W*.5,46,327,8,23,436,OakBoard);
                }
                for (int K=0;K<5;++K)
                {
                    const double U=X+Span*(K+.5)/5;
                    Put(BeamBox,ScrollWork,P(U,52,371),{43,9,43},Basis*FRotator(45,0,0).Quaternion());
                }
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
            }
            // Each corner post is emitted once. Crossed bracket tiers carry
            // the short flying rafters and the painted perimeter lintels.
            Block(P(X,-58,269),{75,75,538},Basis);
            if (!Carved)
            {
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
            }
            Block(P(X,-174,491),{55,260,220},Basis,true);
            if (I%2==0)
            {
                Shade(P(Mid,-140,403));
                Block(P(Mid,-140,403),{85,85,106},Basis,true);
                if (Carved) Light(P(Mid,-243,351),FLinearColor(1,.415,.17),3780,505);
                else Light(P(Mid,-178,377),FLinearColor(1,.43,.12),4490,568);
            }
            else
            {
                Put(StoneLamp,NativeSurface,P(Mid,-95,0),FVector(66.),Basis);
                Block(P(Mid,-95,51),{43,43,102},Basis);
            }
        }
        if (!Carved)
        {
            Bar(0,-58,554,2*Half+60,79,56,OakBoard);
            Bar(0,-100,555,2*Half+60,9,34,ScrollWork);
            for (double Z : {535.,575.}) Bar(0,-106,Z,2*Half+60,8,4,OldBrass);
        }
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
        if (Carved) Light(P(0,-240,380),FLinearColor(.52,.71,.94),10400,1150);
        else Light(P(0,-471,462),FLinearColor(.54,.73,.93),5220,995);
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
    // Two round climbing beams sit inside the void, hung from the truss.
    // They belong to the same visual batches as the balustrade.
    for (double Sign : {-1.,1.})
    {
        using namespace JinCi::Muling;
        auto Rail=[&](double X){return Origin+FVector(X,RailY*Sign,RailZ);};
        if (Carved) Light(Origin+FVector(-96.,Sign*313.,555.),FLinearColor(1,.68,.34),11300,349);
        else Light(Origin+FVector(-21.,Sign*339.,575.),FLinearColor(1,.64,.31),14100,349);
        if (Carved)
        {
            // The full timber, both end sockets and the two strands are
            // one mesh. Turn the other rail, keeping a right-handed basis.
            Put(ClimbingRail,NativeSurface,Rail(57),FVector(100.),FRotator(0,Sign>0 ? 0. : 180.,0).Quaternion());
            continue;
        }
        Rod(Rail(-194),Rail(308),RailRadius*2,OakBoard);
        for (double End : {-1.,1.})
        {
            const double X=57.+End*213.;
            const FVector Cap=Origin+FVector(X,Sign*48,856);
            Rod(Rail(X),Cap,7,OakBoard);
            for (double Shift : {-13.,0.,13.,29.})
            {
                const double A=X+End*Shift;
                Rod(Rail(A-3.),Rail(A+3.),Shift==0 ? 39 : 30,Shift==0 ? Malachite : OldBrass);
            }
        }
    }
    // Raised lantern roof. Keep narrow slots between the slats, and leave
    // the upper gallery open to daylight above the outer shutters.
    Put(BeamBox,OakBoard,Origin+FVector(0,0,984),{1890,1360,45});
    for (double S : {-1.,1.})
    {
        for (int I=-10;I<=10;++I)
        {
            Put(BeamBox,OakBoard,Origin+FVector(86.*I,S*630,838),{82,38,260});
            Put(BeamBox,Vermilion,Origin+FVector(S*857,63.*I,838),{38,60,260});
        }
        for (double Z : {736.,928.})
        {
            Put(BeamBox,ScrollWork,Origin+FVector(0,S*602,Z),{1700,32,33});
            Put(BeamBox,ScrollWork,Origin+FVector(S*828,0,Z),{32,1250,33});
        }
    }
    for (int I=-8;I<=8;++I)
        Put(BeamBox,Vermilion,Origin+FVector(I*98.,0,947),{16,1310,36});
    if (Qiansi())
        Light(Origin+FVector(-299,147,204),FLinearColor(1,.79,.57),21700,602);
    else Light(Origin+FVector(-321,104,247),FLinearColor(1,.71,.44),18600,674);
    if (!Theatre()) Light(Origin+FVector(-205,-362,346),FLinearColor(.47,.79,.91),12800,621);
    if (Qiansi())
        Light(Origin+FVector(330,-196,338),FLinearColor(.41,.75,1),26400,783);
    else Light(Origin+FVector(307,-195,423),FLinearColor(.38,.72,1),25250,832);
    if (!Legacy)
    {
        using namespace JinCi::Well;
        Put(Enclosure,NativeSurface,Origin,FVector(100.));
        Put(PoolSurface,NativeSurface,Origin+FVector(0,0,Water),FVector(100.));
        for (const Site& S : Frames)
            Put(Bent,NativeSurface,Origin+FVector(S.X,S.Y,0),FVector(100.),FRotator(0,90.*S.Quarter,0).Quaternion());
        for (const Site& S : Lanterns)
        {
            const FVector Base=Origin+FVector(S.X,S.Y,Shelf);
            const auto Q=FRotator(0,90.*S.Quarter,0).Quaternion();
            Put(Lantern,NativeSurface,Base,FVector(100.),Q);
            Light(Base+Q.RotateVector(FVector(0,-32,69)),FLinearColor(1,.425,.133),3560,302);
        }
        Light(Origin+FVector(-280,0,-290),FLinearColor(.58,.84,.93),14150,495);
        // Raking light under the deck, clipped well below the combat floor.
        for (double S : {-1.,1.})
            Light(Origin+FVector(S*615,-S*222,-409),FLinearColor(.34,.68,.82),18900,599);
    }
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
        const int32 Index=I/Coats;
        if (Index>=LongDeck)
        {
            DeckParts[Index-LongDeck]=Mesh;
            // Fascia detail below the deck falls inside its own shadow.
            if (Index==Fascia) Mesh->SetCastShadow(false);
        }
        else if (Index>=ScreenBay)
        {
            LoftParts[Index-ScreenBay]=Mesh;
            // The relief sits flush against the load-bearing lintel.
            if (Index==HeaderPanel) Mesh->SetCastShadow(false);
        }
        else if (Index>=Enclosure)
        {
            WellParts[Index-Enclosure]=Mesh;
            // This room is shaded by its own deck. Its added lights have
            // limited radii and the submerged pieces need no sun cascades.
            Mesh->SetCastShadow(false);
            if (Index==PoolSurface) Pool=Mesh->CreateDynamicMaterialInstance(0);
        }
        Mesh->AddInstances(Set,false,false,false);
        Mesh->RegisterComponent();
        Drawn+=Set.Num();
    }
    BuildEffects();
    Built=Drawn>0;
    if (Deck)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_LANGYING original=0 ready=%d long=%d short=%d edges=%d posts=%d solid=%d camera=%d"),
            int(Ready()),DeckParts[0]->GetInstanceCount(),DeckParts[1]->GetInstanceCount(),DeckParts[2]->GetInstanceCount(),
            LoftParts[1]->GetInstanceCount(),SolidBoxes,CameraBoxes);
    }
    else if (Carved)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_LANGYING original=1 solid=%d camera=%d"),SolidBoxes,CameraBoxes);
    }
    if (Carved)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_LINGGUANG original=0 ready=%d bays=%d bents=%d rails=%d friezes=%d solid=%d camera=%d"),
            int(Ready()),LoftParts[0]->GetInstanceCount(),LoftParts[1]->GetInstanceCount(),LoftParts[2]->GetInstanceCount(),
            LoftParts[3]->GetInstanceCount(),SolidBoxes,CameraBoxes);
    }
    else UE_LOG(LogTemp,Display,TEXT("JC_LINGGUANG original=1 solid=%d camera=%d"),SolidBoxes,CameraBoxes);
    if (Legacy) { UE_LOG(LogTemp,Display,TEXT("JC_WELL original=1")); }
    else UE_LOG(LogTemp,Display,TEXT("JC_WELL original=0 ready=%d bents=%d lamps=%d water=%.0f"),
        int(Ready()),WellParts[1]->GetInstanceCount(),WellParts[2]->GetInstanceCount(),JinCi::Well::Water);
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
        Part->SetCastShadow(Shape==Effigy || Shape==BellWeight || Shape==Wing || Shape==Knot ||
                            Shape==Visage || Shape==Limb || Shape==LeftHand || Shape==RightHand);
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
    MaskFace=Create(Visage);
    if (Qiansi()) Streamer=Create(LongSilk);
    auto Instances=[&](Form Shape)
    {
        return CastChecked<UInstancedStaticMeshComponent>(Create(Shape,NativeSurface,true));
    };
    Links=Instances(Limb);
    Palms[0]=Instances(RightHand);
    Palms[1]=Instances(LeftHand);
    Votives=Instances(Votive);
    Pins=Instances(Pin);
    Nails=Instances(Nail);
    if (!Theatre()) Dew=Instances(Droplet);
    if (!OpenShaft()) Splashes=Instances(Droplet);
    auto* Imprint=Langying() && JinCiGarden::Variant().Liangyin ?
        LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Liangyin/M_Liangyin.M_Liangyin")) : nullptr;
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
        if (Imprint)
            Wings[I].Trace=Wings[I].Flash->CreateDynamicMaterialInstance(0,Imprint);
    }
    if (Langying() && JinCiGarden::Variant().Lingxi) PrepareWingView();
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
    if (Langying() && JinCiGarden::Variant().Chuishou) WeaveSashes();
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
    Scratch.Reserve(126);
    UE_LOG(LogTemp,Display,TEXT("JC_%s body=%s mask=%s link=%s votive=%s"),Xianyin() ? TEXT("XIANYIN") : Qiansi() ? TEXT("QIANSI") : TEXT("NUO"),
           *Doll->GetStaticMesh()->GetName(),*MaskFace->GetStaticMesh()->GetName(),
           *Links->GetStaticMesh()->GetName(),*Votives->GetStaticMesh()->GetName());
}

// Both flyers share the same player sight line. Match by original slot name
// and keep all six original materials if a cooked sibling is missing.
void ARafterGallery::PrepareWingView()
{
    auto* Figure=Wings[0].Figure;
    const auto Slots=Figure->GetMaterialSlotNames();
    if (Slots.Num()!=6 || Slots.Num()!=Figure->GetNumMaterials()) return;
    for (const auto& Slot:Slots)
    {
        const FString Name=TEXT("M_Lingxi_")+Slot.ToString();
        const FString Path=TEXT("/Game/Lingxi/")+Name+TEXT(".")+Name;
        auto* Parent=LoadObject<UMaterialInterface>(nullptr,*Path);
        if (!Parent) { WingView.Reset(); return; }
        auto* Mat=UMaterialInstanceDynamic::Create(Parent,this);
        if (!Mat) { WingView.Reset(); return; }
        WingView.Add(Mat);
    }
    for (int I=0;I<Slots.Num();++I)
        for (auto& W:Wings) W.Figure->SetMaterialByName(Slots[I],WingView[I]);
    UE_LOG(LogTemp,Display,TEXT("JC_LINGXI slots=%d wings=2"),WingView.Num());
}

void ARafterGallery::ViewThroughWings(FVector Focus)
{
    if (WingView.IsEmpty() || LastWingFocus.Equals(Focus,.05)) return;
    LastWingFocus=Focus;
    const FLinearColor Center(Focus.X,Focus.Y,Focus.Z,0);
    for (auto& Mat:WingView) Mat->SetVectorParameterValue(TEXT("SightTarget"),Center);
}

bool ARafterGallery::Ready() const
{
    if (!Built || !WarningLamp || Shapes.Num()!=Rafter::ShapeCount() || Finishes.Num()!=Rafter::NativeSurface)
        return false;
    for (const auto& Shape : Shapes) if (!Shape) return false;
    for (const auto& Material : Finishes) if (!Material) return false;
    for (const auto* Part : Drawables)
        if (!IsValid(Part) || !Part->IsRegistered() || !Part->GetStaticMesh() ||
            Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) return false;
    if (!Rafter::OpenShaft())
    {
        constexpr int32 Counts[]={1,14,14,1};
        if (!IsValid(Pool) || !IsValid(Splashes)) return false;
        for (int32 I=0;I<4;++I)
            if (!IsValid(WellParts[I]) || !WellParts[I]->IsRegistered() ||
                WellParts[I]->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
                WellParts[I]->GetInstanceCount()!=Counts[I]) return false;
    }
    if (SolidBoxes!=40+(HasWestGap() ? JinCi::Xisuo::ExtraBoxes : 0) || CameraBoxes!=42) return false;
    if (Rafter::Lingguang())
    {
        constexpr int32 Counts[]={22,22,2,22};
        for (int32 I=0;I<4;++I)
        {
            const auto* Part=LoftParts[I];
            if (!IsValid(Part) || !Part->IsRegistered() || Part->GetInstanceCount()!=Counts[I] ||
                Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
                Part->GetStaticMesh()!=Shapes[Rafter::ScreenBay+I]) return false;
        }
    }
    if (Rafter::Langying())
    {
        constexpr int32 Counts[]={2,2,28};
        for (int32 I=0;I<3;++I)
        {
            const auto* Part=DeckParts[I];
            if (!IsValid(Part) || !Part->IsRegistered() || Part->GetInstanceCount()!=Counts[I] ||
                Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
                Part->GetStaticMesh()!=Shapes[Rafter::LongDeck+I]) return false;
        }
    }
    if (Rafter::Qiansi() && (!IsValid(Streamer) || Streamer->IsVisible()!=Doll->IsVisible())) return false;
    if (Doll->IsVisible())
    {
        const UInstancedStaticMeshComponent* Parts[]={Links,Palms[0],Palms[1],Votives,Pins,Nails,Dew};
        const int32 Counts[]={24,6,6,6,Dew ? 126 : 120,60,12};
        for (int I=0;I<(Dew && Dew->IsVisible() ? 7 : 6);++I)
        {
            FTransform Prev;
            const int32 Count=Counts[I];
            if (Parts[I]->GetInstanceCount()!=Count || PreviousPose[I].Num()!=Count ||
                !Parts[I]->GetInstancePrevTransform(Count-1,Prev) || !Prev.IsValid()) return false;
        }
    }
    return Drawables.Num()==3+2*6+3*5+7+7+(Dew ? 1 : 0)+(Splashes ? 1 : 0)+(Streamer ? 1 : 0) && WarningLamp->IsRegistered();
}

void ARafterGallery::Refresh(const JinCi::Canopy& C,float Time,float FallTime)
{
    if (!Built) return;
    const FVector Center(2900,3950,4600), Up=FVector::UpVector;
    double T=Time;
#if !UE_BUILD_SHIPPING
    // Reproduce the old left-wrist overreach only in an explicit close-up test.
    static const bool Probe=FParse::Param(FCommandLine::Get(),TEXT("JinCiTheatreStudy")) &&
                            FParse::Param(FCommandLine::Get(),TEXT("JinCiQiansiReach"));
    const bool CheckGrip=Probe && Rafter::Qiansi() && StudyTime<0 && FallTime<0;
    if (CheckGrip) T=19./3.;
#endif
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
    auto Paint=[&](UInstancedStaticMeshComponent* Batch,TArray<FTransform>* Motion=nullptr)
    {
        const bool Draw=!Scratch.IsEmpty();
        if (Draw)
        {
            // The arms can sweep through several pixels per frame. Give the
            // temporal filter each joint's velocity in addition to the root.
            if (!Batch->GetInstanceCount())
            {
                Batch->AddInstances(Scratch,false,true,false);
                if (Motion) Batch->SetHasPerInstancePrevTransforms(true);
            }
            else if (Motion)
            {
                const auto& Prev=Batch->IsVisible() && Motion->Num()==Scratch.Num() ? *Motion : Scratch;
                // UE 5.9 already marks the changed instances dirty. Rebuilding
                // the whole scene proxy every frame would lose its history.
                Batch->BatchUpdateInstancesTransforms(0,Scratch,Prev,true,false,false);
            }
            else Batch->BatchUpdateInstancesTransforms(0,Scratch,true,true,true);
            if (Motion) *Motion=Scratch;
        }
        Reveal(Batch,Draw);
        Scratch.Reset();
    };

    using namespace JinCi::Muling;
    namespace Well=JinCi::Well;
    // Keep the encounter and the input clock independent from the last
    // visual second. A completed save comes back with FallTime == -1.
    if (FallTime<0) LastFall=-1.;
    else if (FallTime<1.2f) LastFall=T-FallTime;
    const double Motion=(Pool && FallTime>=1.2f && LastFall>=0.) ? T-LastFall : double(FallTime);
    const bool Falling=FallTime>=0 && Motion<(Pool ? Well::End : 1.2);
    const bool Alive=FallTime<0 && !C.Won();
    const bool OnStage=Alive || Falling;
    const double Elapsed=FMath::Clamp(Motion,0.,Well::End);
    auto DropPose=Drop::Sample(Elapsed);
    DropPose.BodyFall+=Well::ExtraDepth(Elapsed);
    DropPose.Descent+=Well::ExtraDepth(Elapsed);
    const double After=DropPose.Collapse;
    // Feed the instantaneous game state through a small lag. A knot can
    // cancel a warning on any frame, including right at the top of a reach.
    const double Blend=LastPoseTime<0 || T<LastPoseTime ? 1. : 1.-FMath::Exp(-10.*(T-LastPoseTime));
    LastPoseTime=T;
    Gesture+=Blend*(Signal(C.Warning,C.Duration,C.Rain)-Gesture);
    if (Alive)
    {
        Lean+=Blend*(7.5*((C.Mask&1)-((C.Mask>>2)&1))-Lean);
        Tip+=Blend*((C.Mask&2 ? 6. : 0.)-Tip);
    }
    double Clock=FMath::Max(0.,T-(Pool && Motion>0 ? Motion : Elapsed));
#if !UE_BUILD_SHIPPING
    if (StudyTime>=0) Clock=StudyTime;
    if (CheckGrip) Gesture=1.;
#endif
    const Contact Step[]={Traverse(0,Clock),Traverse(1,Clock)};
    const double Travel=(Step[0].X+Step[1].X)*.5-57.;
    const double Release=Ease((Elapsed-.14)/.28);
    const double Bob=8*FMath::Sin(1.74*Clock);
    const double Yaw=180.+2.2*FMath::Sin(.94*T);
    const FVector Silhouette=Center+FVector(Travel,11*FMath::Sin(.77*Clock),-53+Bob-DropPose.BodyFall);
    const double Rock=4*FMath::Sin(1.22*Clock);
    const double Bank=Rafter::Qiansi() ? QiansiRoll(Rock,Gesture,After) : Rock+14*After;
    const FQuat DollPose=FRotator(-8*After,Yaw+22*After,Bank).Quaternion();
    const FTransform Body(DollPose,Silhouette);
    // The weight is centred above the top of the arched back. The suspension
    // points follow their actual cast lugs, even as released lines tilt it.
    const FVector Cap=Center+FVector(57+Travel,0,523+Bob-DropPose.Descent);
    const FQuat CapPose=FRotator(Tip*(1.-After),180-6*After,Lean*(1.-After)).Quaternion();
    Place(Doll,OnStage,Silhouette,DollPose);
    Place(Weight,OnStage,Cap,CapPose);
    Cord(LiftCord,Alive,Center+805*Up,Cap+CapPose.RotateVector(217*Up),11.);
    const bool Old=Rafter::Theatre();
    const bool New=Rafter::Qiansi();
    // The mask turns around the socket behind the temple. Maintain the
    // sideways tilt even at the lightest point in its nod.
    const double Cant=Old ? -6.+6.*FMath::Cos(Clock*1.26) : (New ? -18.+5.*Gesture : -13.)+4.*FMath::Cos(Clock*1.26);
    const FQuat Nod=FRotator(-19.-7.*Gesture-12.*After+3.*FMath::Sin(Clock*1.31),
                             (Old ? 6. : New ? 14.-8.*Gesture : 10.)+11.*FMath::Sin(Clock*.82),Cant).Quaternion();
    const FVector Neck(98,0,190);
    Place(MaskFace,OnStage,Body.TransformPosition(Neck+Nod.RotateVector(FVector(21,0,-14))),DollPose*Nod,FVector(.91));

    if (Streamer)
    {
        // A separate hinge under the collar. The strip trails the lean of the
        // head while the plunging body carries the brass eye down with it.
        const Point& Hook=QiansiThroat;
        const FRotator Sway(2.+3.*FMath::Sin(Clock*1.74-.5)-8.*After,
                            Yaw+12.+19.*FMath::Sin(Clock*1.03)+22.*After,
                            -6.+(5.+4.*Gesture)*FMath::Sin(Clock*1.48+.3)+14.*After);
        Place(Streamer,OnStage,Body.TransformPosition(FVector(Hook.X,Hook.Y,Hook.Z)),Sway.Quaternion());
    }

    FTransform Fingers[2][6], Paper[6], Supports[6];
    int Pennants=0;
    for (int I=0;I<2;++I)
    {
        const int Side=I==0 ? 1 : -1;
        const FVector Grip=Body.TransformPosition(FVector(-48,-35*Side,420));
        Cord(Hands[I],OnStage && DropPose.BodyFall<=0,Center+FVector(0,220*Side,805),Grip,5.2);
        const double Pulse=(Elapsed-.45-.10*I)/.58;
        Ring(Burst[I],Falling && Pulse>0 && Pulse<1,Center+Up*(395-320*Pulse),
             100*T*(I ? 1. : -1.),55+435*Pulse);
        if (!OnStage) continue;
        auto Mirror=[&](Point V){ return FVector(V.X,V.Y*Side,V.Z); };
        auto Rotate=[&](FVector V,double Degrees)
        {
            return FQuat(FVector::ForwardVector,FMath::DegreesToRadians(Side*Degrees)).RotateVector(V);
        };
        for (int J=0;J<6;++J)
        {
            const auto& A=Arms[J];
            const auto Angle=Flex(J,Side,Clock,Gesture,After);
            constexpr double Widths[]={1.05,1.,1.09,1.,.86,.89};
            const double Width=New ? QiansiWidth[J] : Widths[J];
            const FVector Shoulder=Mirror(A.Base);
            // Open the lower fan away from the mouth. Keep the climbing pair
            // entirely on its two-bone solve and fold all arms on impact.
            const double Lilt=(1.-After)*(Side*(J==1 ? -12. : J==2 ? 8. : -6.)+(Old ? 0. : New ? QiansiFan[J] : NuoFan[J]));
            FVector Elbow=Shoulder+Rotate(Mirror(A.Elbow)-Shoulder,Angle.Shoulder+Lilt);
            FVector Wrist=Elbow+Rotate(Mirror(A.Wrist)-Mirror(A.Elbow),Angle.Elbow+Lilt*1.31);
            if (!J)
            {
                // Solve the elbow on its original two rod lengths. A planted
                // wrist is stationary in world space even when the spine rolls.
                const auto& S=Step[I];
                const FVector Anchor=Center+FVector(S.X,-Side*(195.-S.Inward-Release*13.),
                                      423.-S.Down-Release*47.-DropPose.BodyFall);
                Wrist=Body.InverseTransformPosition(Anchor);
                const FVector Axis=(Wrist-Shoulder).GetSafeNormal();
                const double U=(Mirror(A.Elbow)-Shoulder).Size();
                const double V=(Mirror(A.Wrist)-Mirror(A.Elbow)).Size();
                const double Reach=FMath::Clamp((Wrist-Shoulder).Size(),FMath::Abs(U-V)+.01,U+V-.01);
                Wrist=Shoulder+Axis*Reach;
#if !UE_BUILD_SHIPPING
                if (New && Alive)
                {
                    const double Error=FVector::Dist(Body.TransformPosition(Wrist),Anchor);
                    if (Error>.001) UE_LOG(LogTemp,Error,TEXT("JC_FAIL wrist side=%d error=%.6f"),Side,Error);
                    if (CheckGrip && !I)
                        UE_LOG(LogTemp,Display,TEXT("JC_QIANSI_REACH time=%.3f bank=%.3f error=%.6f"),Clock,Bank,Error);
                    if (CheckGrip && I)
                        UE_LOG(LogTemp,Display,TEXT("JC_QIANSI_LEFT time=%.3f hold=%.2f error=%.6f"),Clock,S.Hold,Error);
                }
#endif
                const double Along=(U*U-V*V+Reach*Reach)/(2.*Reach);
                const FVector Pole=FVector::VectorPlaneProject(FVector(-1.,0,.25),Axis).GetSafeNormal();
                Elbow=Shoulder+Axis*Along+Pole*FMath::Sqrt(FMath::Max(0.,U*U-Along*Along));
            }
            auto Frame=[](const FVector& Axis)
            {
                return FRotationMatrix::MakeFromZX(Axis,FVector::ForwardVector).ToQuat();
            };
            auto Rod=[&](FVector A0,FVector A1)
            {
                const FVector D=A1-A0;
                Scratch.Emplace(DollPose*Frame(D),Body.TransformPosition(A0),FVector(Width,Width,D.Size()*.01));
            };
            Rod(Shoulder,Elbow);
            Rod(Elbow,Wrist);
            const double TurnIn=New && J ? (1.-After)*(J==5 ? 37. : J==2 ? -23. : 14.) : 0.;
            const FQuat Curl=FQuat(Up,FMath::DegreesToRadians((Angle.Twist+TurnIn)*Side));
            const FQuat Palm=J ? DollPose*Frame(Rotate(Mirror(A.Reach),Angle.Palm+Lilt))*Curl :
                                  FRotator(After*66.,-90.*Side,After*23.*Side).Quaternion();
            Fingers[I][J]=FTransform(Palm,Body.TransformPosition(Wrist),FVector(Width));
            if (J%2)
            {
                // Pendants hang in world gravity, not in the spinning rod frame.
                const double Phase=Clock*2.34+Side*1.17+J-(Old ? 0. : .38*J);
                const double Turn=Old ? 0. : Side*7.*FMath::Sin(1.7*Clock+.73*J);
                const FRotator Swing((Old ? 6. : 3.)*FMath::Cos(Phase)+After*(Old ? 37. : -8.),
                                      Yaw+Side*17.+9*FMath::Sin(Phase)+Turn+(Old ? 0. : 22.*After),
                                      (Old ? 6.+12.*Gesture : 4.+3.*Gesture)*FMath::Sin(Phase)+
                                          After*(Old ? -Side*25. : 14.));
                FVector Eye=Elbow;
                if (!Old)
                {
                    // Mount each hanger behind the swinging forearm on a
                    // short pin. The lowest pair must also clear the cheeks.
                    Eye+=Mirror(New ? QiansiHang[J/2] : NuoHang[J/2]);
                    const FVector Socket=FMath::Lerp(Elbow,Wrist,NuoSocket[J/2]);
                    const FVector Stem=Eye-Socket;
                    Supports[Pennants]=FTransform(DollPose*FRotationMatrix::MakeFromZX(Stem,Up).ToQuat(),
                                                  Body.TransformPosition(Socket),FVector(2.84,2.84,Stem.Size()*.1));
                }
                const Point& S=QiansiScale[Pennants];
                const FVector Size=New ? FVector(S.X,S.Y,S.Z) : FVector(NuoScale[J/2]);
                Paper[Pennants++]=FTransform(Swing,Body.TransformPosition(Eye),Size);
            }
        }
    }
    Paint(Links,&PreviousPose[0]);
    for (int I=0;I<2;++I)
    {
        if (OnStage) Scratch.Append(Fingers[I],6);
        Paint(Palms[I],&PreviousPose[1+I]);
    }
    Scratch.Append(Paper,Pennants);
    Paint(Votives,&PreviousPose[3]);

    // The two instance buffers keep a stable ordering for velocity history.
    FTransform Tips[60];
    int N=0;
    if (OnStage) for (int I=0;I<2;++I) for (int J=0;J<6;++J)
    {
        const auto& Palm=Fingers[I][J];
        const int Side=I==0 ? 1 : -1;
        const auto Right=Palm.GetRotation().GetRightVector();
        for (int K=0;K<5;++K)
        {
            const Digit& Finger=Digits[K];
            const Point P=Finger.Root;
            FVector Top=Palm.TransformPosition(FVector(P.X,Side*P.Y,P.Z));
            const double Curve=Clasp(J,K,Side,Clock,Gesture,Step[I].Hold*(1.-Release),After);
            for (int H=0;H<3;++H)
            {
                const Point B=Bone(K,H,Side,Curve,J==0);
                const FVector D=Palm.TransformVector(FVector(B.X,B.Y,B.Z));
                const double R=Finger.Radius*Palm.GetScale3D().X*(H==0 ? 1. : H==1 ? .83 : .65);
                const FTransform Knuckle(FRotationMatrix::MakeFromZY(D,Right).ToQuat(),Top,FVector(R,R,D.Size()*.1));
                if (H==2) Tips[N++]=Knuckle;
                else Scratch.Add(Knuckle);
                Top+=D;
            }
        }
    }
    if (!Old) Scratch.Append(Supports,Pennants);
    Paint(Pins,&PreviousPose[4]);
    Scratch.Append(Tips,N);
    Paint(Nails,&PreviousPose[5]);

    if (Dew)
    {
        // Water accumulates at the two finials. On shedding, retain the
        // velocity of the swinging bell and fall independently into the well.
        const double Dt=T-LastDewTime;
        if (Alive) for (int I=0;I<12;++I)
        {
            Runoff& Bead=Beads[I];
            const Point& End=NuoFinial[I%2];
            const FVector Finial=Paper[I/2].TransformPosition(FVector(End.X,End.Y,End.Z));
            const double Period=1.26+.109*(I%5);
            const double Age=FMath::Frac(T/Period+.381966*I)*Period;
            const double Air=FMath::Max(0.,Age-(Period-.68));
            const double Size=Ease(Age/.31)*(1.-Ease((Air-.52)/.16));
            const bool Reset=LastDewTime<0. || Dt<=0. || Dt>.15;
            if (Reset || Air<=0. || Bead.Age<=0.)
            {
                Bead.Velocity=Reset ? FVector::ZeroVector : ((Finial-Bead.Previous)/Dt).GetClampedToMaxSize(75.);
                Bead.Start=Finial-Bead.Velocity*(Reset ? 0. : Air);
            }
            const bool Emitted=Bead.Age>Air;
            Bead.Previous=Finial;
            Bead.Age=Air;
            const FVector Pos=Bead.Start+Air*Bead.Velocity-Up*(490.*Air*Air);
            const double Radius=FMath::Max(.02,Size);
            Scratch.Emplace(FQuat::Identity,Pos,FVector(Radius,Radius,Radius*(1.+2.4*Air)));
            // Do not draw a velocity streak from a spent drop to a new one.
            if ((Emitted || Reset) && PreviousPose[6].IsValidIndex(I)) PreviousPose[6][I]=Scratch.Last();
        }
        LastDewTime=Alive ? T : -1.;
        Paint(Dew,&PreviousPose[6]);
    }

    if (Pool && Splashes)
    {
        const bool Disturb=Motion>=Well::First && Motion<Well::RippleEnd;
        if (Disturb)
        {
            // The elbows reach the water before the bronze weight. The
            // second wave starts at the exact bottom-plane crossing.
            const double Strike=Well::Contact(523.+Bob);
            Pool->SetVectorParameterValue(TEXT("Wake"),FLinearColor(57.+Travel,0.,Motion-Well::First,Motion-Strike));
            constexpr int Count=84;
            for (int I=0;I<Count;++I)
            {
                const double Angle=I*2.39996323;
                const double Age=Motion-(I%3 ? Strike : Well::First)-.021*(I%7);
                const double V=185.+22.*(I%10);
                const double H=Age*(V-490.*Age);
                const double R=(I%3 ? 47. : 132.)+Age*(94.+24.*(I%8));
                const FVector Dir(FMath::Cos(Angle),FMath::Sin(Angle),0);
                const FVector P=Center+FVector(57.+Travel,0,Well::Water+FMath::Max(-23.,H))+Dir*R;
                const double Size=H>0 ? FMath::Min(1.,H*.09) : .02;
                const FVector D=Dir*(94.+24.*(I%8))+Up*(V-980.*Age);
                Scratch.Emplace(FQuat::FindBetweenNormals(-Up,D.GetSafeNormal()),P,
                                FVector(1.45,1.45,2.65)*Size);
            }
        }
        else if (PoolActive) Pool->SetVectorParameterValue(TEXT("Wake"),FLinearColor(0,0,-1,-1));
        if (Disturb && !PoolActive) UE_LOG(LogTemp,Display,TEXT("JC_WELL splash=1 t=%.3f"),Motion);
        PoolActive=Disturb;
        Paint(Splashes);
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
        if (Line.Pennant && Line.Sash)
        {
            // Braid follows the animated bell eye until it clears the beam.
            // The loose silk unwinds from the fixed eye, even on a restored mask.
            if (Hanging)
                Line.Pennant->SetWorldTransform(FTransform(Pose,Hook));
            if (Line.Pennant->IsVisible()!=Hanging) Line.Pennant->SetVisibility(Hanging);
            const double Drop=Open ? JinCi::Chuishou::Unfurl(Age) : 0.;
            if (Drop>0.)
            {
                const auto Twist=FRotator(1.2*FMath::Sin(2.3*T+I),(-Outward).Rotation().Yaw,
                    (3.+7.*(1.-Drop))*FMath::Sin(3.*T+I));
                Line.Sash->SetWorldTransform(FTransform(Twist,Pivot,FVector(1.,1.,Drop)));
            }
            if (Line.Sash->IsVisible()!=(Drop>0.)) Line.Sash->SetVisibility(Drop>0.);
        }
        Cord(Line.Cord,Hanging,Pivot,Hook,6.4);
        Cord(Line.Tether,!Open && Alive,Pivot,Cap+CapPose.RotateVector(Up*217),5);
        Ring(Line.Mark,!Open,Root+Up*7,29*T+48*I,81+4*FMath::Sin(2.5*T+I));
        Ring(Line.Released,Open,Root+Up*7,-38*T,44+125*FMath::Max(0.,1.-Age*1.5));
    }
#if !UE_BUILD_SHIPPING
    static const bool TraceSash=FParse::Param(FCommandLine::Get(),TEXT("JinCiChuishouStudy"));
    if (TraceSash && Knots[0].Sash)
    {
        int RedMask=0,GreenMask=0;
        for (int I=0;I<3;++I)
        {
            if (Knots[I].Pennant->IsVisible()) RedMask|=1<<I;
            if (Knots[I].Sash->IsVisible()) GreenMask|=1<<I;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_CHUISHOU_DROP mask=%d red=%d green=%d scale=%.4f"),
            C.Mask,RedMask,GreenMask,Knots[2].Sash->GetComponentScale().Z);
    }
#endif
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
        if (W.Trace)
        {
            // One thin, non-colliding cuboid. Only the upper face shades
            // the boards. The yaw and remaining time come straight from Patrol.
            if (Warn)
            {
                W.Trace->SetVectorParameterValue(TEXT("Anchor"),
                    FLinearColor(B.AimX,B.AimY,FMath::DegreesToRadians(B.AimYaw),0.f));
                W.Trace->SetScalarParameterValue(TEXT("Seconds"),B.Warning);
            }
            Place(W.Flash,Warn,Aim,Frame,{4.2,1.4,.004});
#if !UE_BUILD_SHIPPING
            static const bool Study=FParse::Param(FCommandLine::Get(),TEXT("JinCiLiangyinStudy"));
            if (Study && Warn)
            {
                const auto A=W.Trace->K2_GetVectorParameterValue(TEXT("Anchor"));
                const auto Size=W.Flash->GetComponentScale();
                UE_LOG(LogTemp,Display,TEXT("JC_LIANGYIN_STRIPE id=%d age=%.4f span=%.1f width=%.1f xy=%.3f yaw=%.5f collision=%d"),
                    I,W.Trace->K2_GetScalarParameterValue(TEXT("Seconds")),Size.X*100.,Size.Y*100.,
                    FMath::Abs(A.R-B.AimX)+FMath::Abs(A.G-B.AimY),FMath::Abs(A.B-FMath::DegreesToRadians(B.AimYaw)),
                    int(W.Flash->GetCollisionEnabled()));
            }
#endif
            continue;
        }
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
