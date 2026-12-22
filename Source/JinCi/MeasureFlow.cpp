#include "TempleWalk.h"
#include "GardenEdition.h"
#include "Quanan.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace Liangquan
{
    const FVector Table(-16100,-5934,3697);
    // Local to the cup origins. The original stone boxes and their collision
    // remain in TempleWalk, with the centre of the slab 33 cm behind the cups.
    static FProcMeshSection Carve()
    {
        constexpr double Circle=2.*UE_DOUBLE_PI;
        FProcMeshSection S;
        S.bEnableCollision=false;
        auto Put=[&](FVector P,FLinearColor Colour,FVector2D UV)
        {
            auto& V=S.ProcVertexBuffer.AddDefaulted_GetRef();
            V.Position=P;
            V.Color=Colour.ToFColor(false);
            V.UV0=UV;
            S.SectionLocalBox+=P;
        };
        auto Grid=[&](int Rows,int Columns,auto Make)
        {
            auto& B=S.ProcVertexBuffer;
            const int First=B.Num(),Stride=Columns+1;
            for (int I=0;I<=Rows;++I)
                for (int J=0;J<=Columns;++J) Make(I,double(J)/Columns);
            for (int I=0;I<=Rows;++I)
            for (int J=0;J<=Columns;++J)
            {
                const int A=First+I*Stride+J,C=A+Stride;
                const FVector U=(B[I<Rows ? C : A].Position-B[I ? A-Stride : A].Position).GetSafeNormal();
                const FVector V=(B[J<Columns ? A+1 : A].Position-B[J ? A-1 : A].Position).GetSafeNormal();
                B[A].Normal=FVector::CrossProduct(U,V).GetSafeNormal();
                B[A].Tangent.TangentX=U;
                if (I<Rows && J<Columns)
                {
                    const uint32 K=A,L=C;
                    S.ProcIndexBuffer.Append({K,K+1,L,L,K+1,L+1});
                }
            }
        };
        const FLinearColor Ash(.23f,.239f,.21f),Damp(.062f,.082f,.057f),Salt(.39f,.35f,.28f);
        struct FProfile { double Z,Out; float Shade; };
        // Overlapping the old slab by less than a centimetre keeps the stone
        // visible at grazing angles. The drip edge rolls onto the top face.
        const FProfile Bands[]={
            {-97.4,6,.43f},{-94,9,.79f},{-87,9,.88f},{-84,7,1.f},{-82,4,.89f},{-81,2,.54f},
            {-78,2,.66f},{-77,5,1.08f},{-74,5,.96f},{-72,1,.5f},{-70,1,.7f},
            {-66,1,.91f},{-62,1,1.f},{-58,1,1.f},{-54,1,1.f},{-50,1,1.f},{-46,1,1.f},
            {-42,1,1.f},{-38,1,1.f},{-34,1,.8f},{-33,1,.48f},{-31,5,1.12f},
            {-27,5,.94f},{-26,3,.55f},{-24,3,.76f},{-21,8,1.f},{-19,11,.84f},
            {-18.7,12.4,.62f},{-17,14,.89f},{-14,14,1.16f},{-13,13,.73f},
            {-12,13,.79f},{-10,14,1.16f},{-1,14,1.06f},{.32,12.6,1.12f},
            {.45,10,1.2f},{.4,7,.78f},{.24,6,.72f}
        };
        for (int Face=0;Face<4;++Face)
        {
            const bool Long=Face%2==0;
            const double A=Face*Circle*.25;
            const FVector N(FMath::Sin(A),FMath::Cos(A),0.),Along(N.Y,-N.X,0.);
            const double Span=Long ? 255. : 102.5;
            auto Cut=[&](int I,double V)
            {
                const auto& Band=Bands[I];
                const double X=(V*2.-1.)*Span;
                const double Z=Band.Z;
                const double Course=(Long ? 10. : 4.)*V*Circle;
                const double Edge=FMath::SmoothStep(0.,20.,Span-FMath::Abs(X));
                // Low flowing relief under the lip, with two interleaved crests.
                const double Y=(Z+52.)/16.;
                const double Wave=FMath::Square(Y-.48*FMath::Sin(Course));
                const double Curl=FMath::Square(Y+.45*FMath::Sin(Course+.63));
                const double Relief=FMath::Abs(Y)<1. ? Edge*(1.-Y*Y)*
                    (2.1*FMath::Exp(-19.*Wave)+1.1*FMath::Exp(-22.*Curl)) : 0.;
                const double Rain=.5+.5*FMath::Sin(.066*X+.014*Z+Face*3.+FMath::Cos(.17*X));
                const float Wet=float(1.-FMath::SmoothStep(-93.,-81.+Rain*17.,Z));
                const auto Tint=FMath::Lerp(Z> -19. ? Salt : Ash,Damp,Wet);
                const double Flare=Z>=-18.7 ? 2.5 : 0.;
                const FVector P=FVector(0.,-33.,Z)+N*((Long ? 102.5+Flare : 255.)+Band.Out+Relief)
                    +Along*((2.*V-1.)*(Span+Band.Out+(Long ? 0. : Flare)));
                Put(P,Tint*(Band.Shade*float(1.-.14*Rain+.16*Relief)),{(Z-Band.Out)/42.,X/42.});
            };
            // Keep sixteen samples per crest on the relief and four on flat
            // mouldings. The two seams follow the recessed horizontal joints.
            const int Flat=Long ? 40 : 16;
            Grid(9,Flat,Cut);
            Grid(11,Flat*4,[&](int I,double V){Cut(I+9,V);});
            Grid(UE_ARRAY_COUNT(Bands)-21,Flat,[&](int I,double V){Cut(I+20,V);});
        }
        // A low, scalloped catch dish around each bronze foot. Vary the damp
        // ring rather than baking a single circular shadow into the stone.
        for (int Bowl=0;Bowl<2;++Bowl)
        {
            const double Foot=Bowl ? 32.5 : 55.5;
            const double X=Bowl ? 97. : -97.;
            const FProfile Rim[]={{.32,0,.52f},{.4,2,.61f},{.38,5,.79f},{.54,8,1.05f},
                {1.6,11,1.12f},{1.95,13,1.22f},{1.1,15,.91f},{.47,16,.62f},
                {.52,17,.87f},{1.,18,1.14f},{.74,19,1.08f},{-.15,20,.56f}};
            Grid(UE_ARRAY_COUNT(Rim)-1,128,[&](int I,double V)
            {
                const double A=V*Circle;
                const auto& B=Rim[I];
                const double Petal=.5+.5*FMath::Cos(16.*A);
                const double Lift=(I>=3 && I<=6) ? Petal : 0.;
                const double R=Foot+B.Out+Lift;
                const double DX=R*FMath::Cos(A),DY=R*FMath::Sin(A);
                const float Dry=float(FMath::SmoothStep(0.,11.+2.*FMath::Sin(5.*A)+FMath::Cos(11.*A),B.Out));
                Put({X+DX,DY,B.Z+Lift*.7},FMath::Lerp(Damp,Salt,Dry)*(B.Shade*float(.8+.21*Lift)),
                    {DX/42.,DY/42.});
            });
        }
        return S;
    }

}

void ATempleWalk::BuildMeasure()
{
    auto* Model=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Liangquan/SM_Liangquan.SM_Liangquan"));
    UMaterialInterface* Water=nullptr;
#if !UE_BUILD_SHIPPING
    if (!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldGuanquan")))
#endif
        Water=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Liangquan/M_LiangquanWater_Guanquan.M_LiangquanWater_Guanquan"));
    ProfiledWater=Water!=nullptr;
    if (!Water) Water=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Liangquan/M_LiangquanWater.M_LiangquanWater"));
    if (!Model || !Water) return;
    auto Attach=[this](UPrimitiveComponent* Body)
    {
        Body->SetupAttachment(RootComponent);
        Body->SetMobility(EComponentMobility::Movable);
        Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Body->SetCanEverAffectNavigation(false);
        Body->SetRelativeTransform(FTransform(Liangquan::Table).GetRelativeTransform(GetActorTransform()));
        Body->RegisterComponent();
        Parts.Add(Body);
    };
    auto* Cups=NewObject<UStaticMeshComponent>(this);
    Cups->SetStaticMesh(Model);
    Attach(Cups);
    if (JinCiGarden::Variant().Quanan)
    {
        if (auto* Stone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuzhao/M_YuZhaoStone.M_YuZhaoStone")))
        {
            auto* Plinth=NewObject<UProceduralMeshComponent>(this);
            Plinth->SetMaterial(0,Stone);
            const auto Facing=Liangquan::Carve();
            Plinth->SetProcMeshSection(0,Facing);
            Plinth->SetGenerateOverlapEvents(false);
            Plinth->SetAffectDistanceFieldLighting(false);
            Attach(Plinth);
#if !UE_BUILD_SHIPPING
            int Bad=0;
            for (const auto& V:Facing.ProcVertexBuffer)
            {
                const auto& P=V.Position;
                if (P.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero() ||
                    FMath::Abs(P.X)>269.01 || FMath::Abs(P.Y+33.)>119.01 || P.Z< -98. || P.Z>2.7) ++Bad;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_QUANAN trays=2 tris=%d invalid=%d collision=%d"),
                Facing.ProcIndexBuffer.Num()/3,Bad,int(Plinth->GetCollisionEnabled()));
#endif
        }
    }
    MeasureSurface=NewObject<UProceduralMeshComponent>(this);
    MeasureSurface->SetMaterial(0,Water);
    MeasureSurface->SetCastShadow(false);
    Attach(MeasureSurface);
    DrawMeasure();
    UE_LOG(LogTemp,Display,TEXT("JC_LIANGQUAN cups=%s water=%s"),*Model->GetName(),*Water->GetName());
}

FVector ATempleWalk::MeasureOrigin() const { return Liangquan::Table; }

bool ATempleWalk::NearMeasures(FVector Position) const
{
    return MeasureSurface && FVector::DistSquared2D(Position,Liangquan::Table)<JinCi::Quanan::Reach*JinCi::Quanan::Reach &&
        FMath::Abs(Position.Z-Liangquan::Table.Z)<130.;
}

bool ATempleWalk::AdvanceMeasure(float Dt)
{
    if (!Demo.Busy || Dt<=0.f) return false;
    const bool Finished=Demo.Step(Dt);
    DrawMeasure();
    return Finished;
}

void ATempleWalk::DrawMeasure()
{
    using Cup=JinCi::SpringLesson;
    FProcMeshSection Section;
    Section.bEnableCollision=false;
    Section.ProcVertexBuffer.Reserve(1400);
    Section.ProcIndexBuffer.Reserve(7800);
    auto Vertex=[&](FVector P,FVector N,FLinearColor Tint)
    {
        auto& V=Section.ProcVertexBuffer.AddDefaulted_GetRef();
        V.Position=P;
        V.Normal=N;
        V.Tangent.TangentX=(FMath::Abs(N.Z)>.9 ? FVector::RightVector : FVector::UpVector).Cross(N).GetSafeNormal();
        V.Color=Tint.ToFColor(false);
        Section.SectionLocalBox+=P;
    };
    auto Triangle=[&](uint32 A,uint32 B,uint32 C)
    {
        Section.ProcIndexBuffer.Append({A,B,C});
    };
    auto Band=[&](int Ring,int Count)
    {
        for (int i=0;i<Count;++i)
        {
            const int A=Ring+i,B=Ring+(i+1)%Count;
            Triangle(A-Count,B,A);
            Triangle(A-Count,B-Count,B);
        }
    };
    const double Time=Demo.Clock-Cup::Lead;
    const double Fall=Demo.Flight();
    const double Arrival=Time-Fall;
    const double Strength=Cup::Ease(Arrival/.12)*(1.-Cup::Ease((Arrival-Cup::Run)/.34));
    const FVector Hit(26.6+Cup::Speed*Fall,0,Cup::Outlet-Cup::HalfGravity*Fall*Fall);
    const bool Shaped=ProfiledWater;
    const bool Plunge=Shaped && JinCiGarden::Variant().Quanan;
    auto Pool=[&](double X,double Z,double Scale,double Fraction,bool Receiving)
    {
        if (Fraction<=0.) return;
        const double H=Cup::Height(Fraction);
        const double R=Cup::Radius(H)*Scale+.12;
        const FVector Centre(X,0,Z+H*Scale);
        const auto Origin=Receiving ? Hit : Centre;
        const double Weight=Receiving ? Strength : .22*Cup::Ease(Time/.18)*(1.-Cup::Ease((Time-Cup::Run)/.28));
        constexpr int N=48;
        const int Start=Section.ProcVertexBuffer.Num();
        // As the level falls the water sees more of the bronze inner wall.
        const double Shade=Shaped ? .22+.47*Cup::Ease((72.-H)/38.) : 0.;
        for (int j=0;j<=10;++j)
        {
            const int Ring=Section.ProcVertexBuffer.Num();
            const double U=j*.1;
            for (int i=0;i<(j ? N : 1);++i)
            {
                const double A=2.*UE_PI*i/N;
                FVector P=Centre+FVector(FMath::Cos(A),FMath::Sin(A),0)*R*U;
                const auto Offset=P-Origin;
                const double D=Offset.Size2D();
                const double Phase=D*.36-Arrival*10.;
                const double Wave=Weight*(1.-U*U)/(1.+D*.03);
                P.Z+=.92*Wave*FMath::Sin(Phase)+.32*FMath::Pow(U,12.);
                auto Gradient=Offset.GetSafeNormal2D()*(.33*Wave*FMath::Cos(Phase));
                if (Shaped)
                {
                    // Differentiate the displaced disc along both the impact
                    // radius and the bowl radius, including the raised meniscus.
                    const double Sine=FMath::Sin(Phase);
                    const double Slope=.92*Wave*(.36*FMath::Cos(Phase)-.03*Sine/(1.+D*.03));
                    const double Rim=(3.84*FMath::Pow(U,11.)-1.84*Weight*U*Sine/(1.+D*.03))/R;
                    Gradient=Offset.GetSafeNormal2D()*Slope+(P-Centre).GetSafeNormal2D()*Rim;
                }
                const auto Dent=Plunge && Receiving ? JinCi::Quanan::Impact(Arrival,D,U,R) : JinCi::Quanan::Profile{};
                P.Z+=Dent.Height;
                Gradient+=Offset.GetSafeNormal2D()*Dent.Radial+(P-Centre).GetSafeNormal2D()*Dent.Edge;
                const auto Normal=(FVector::UpVector-Gradient).GetSafeNormal();
                // Alpha distinguishes the water discs from the jet and spray.
                const double Glint=.026*U*U+Dent.Foam+((!Shaped || Receiving) ? .62*Wave*FMath::Max(0.,1.-D/12.) : 0.);
                const double Occlusion=Shade*(.19+.81*U*U*U);
                Vertex(P,Normal,FLinearColor((.013+Glint)*(1.-Occlusion*.35)+.013*Occlusion,
                    (.094+Glint)*(1.-Occlusion),(.086+Glint)*(1.-Occlusion*1.09),Shaped ? 0.f : 1.f));
                if (j==1) Triangle(Start,Ring+(i+1)%N,Ring+i);
            }
            if (j>=2) Band(Ring,N);
        }
    };
    Pool(-97.,57.,1.447,Demo.Large/5.,false);
    Pool(97.,0.,1.22,Demo.Small/3.,true);

    // Each cross-section represents water released t seconds earlier.
    const double First=FMath::Max(0.,Time-Cup::Run),Last=FMath::Min(Time,Fall);
    if (First<Last)
    {
        constexpr int N=12;
        for (int j=0;j<=24;++j)
        {
            const double T=FMath::Lerp(First,Last,j/24.);
            const FVector P(26.6+Cup::Speed*T,0,Cup::Outlet-Cup::HalfGravity*T*T);
            const auto Up=FVector(2.*Cup::HalfGravity*T,0,Cup::Speed).GetSafeNormal();
            const double Rate=FMath::Clamp((Time-T)/Cup::Run,0.,1.);
            const double R=.26+5.15*FMath::Sqrt(4.*Rate*(1.-Rate)*Up.Z);
            const int Ring=Section.ProcVertexBuffer.Num();
            for (int i=0;i<N;++i)
            {
                const double A=2.*UE_PI*i/N;
                const auto Normal=Up*FMath::Cos(A)+FVector::RightVector*FMath::Sin(A);
                const double Streak=FMath::Pow(.5+.5*FMath::Sin(A*3.+T*9.-Time*5.),4.);
                Vertex(P+Normal*R,Normal,FLinearColor(.032+.49*Streak,.25+.42*Streak,.24+.45*Streak,1));
            }
            if (j) Band(Ring,N);
        }
    }
    if (Strength>.01)
    {
        for (int k=0;k<11;++k)
        {
            const double U=FMath::Frac(Arrival*3.4+k*.38197);
            const double A=k*2.4;
            const double W=Strength*4.*U*(1.-U);
            const FVector P=Hit+FVector(17.*U*FMath::Cos(A),17.*U*FMath::Sin(A),(6.+k%5)*W);
            const int B=Section.ProcVertexBuffer.Num();
            const FLinearColor Tint(.52,.86,.9);
            for (const FVector& D : {FVector::ForwardVector,FVector::RightVector,-FVector::ForwardVector,-FVector::RightVector})
                Vertex(P+D*W,D,Tint);
            Vertex(P+FVector::UpVector*1.6*W,FVector::UpVector,Tint);
            Vertex(P-FVector::UpVector*1.6*W,-FVector::UpVector,Tint);
            for (int i=0;i<4;++i)
            {
                Triangle(B+4,B+(i+1)%4,B+i);
                Triangle(B+5,B+i,B+(i+1)%4);
            }
        }
    }
    MeasureSurface->SetProcMeshSection(0,Section);
}
