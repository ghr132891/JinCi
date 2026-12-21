#include "TempleWalk.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace Liangquan
{
    const FVector Table(-16100,-5934,3697);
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
    return MeasureSurface && FVector::DistSquared2D(Position,Liangquan::Table)<475.*475. &&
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
                const auto Normal=(FVector::UpVector-Gradient).GetSafeNormal();
                // Alpha distinguishes the water discs from the jet and spray.
                const double Glint=.026*U*U+((!Shaped || Receiving) ? .62*Wave*FMath::Max(0.,1.-D/12.) : 0.);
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
