#include "Court.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace WindEye
{
    constexpr double Circle=2.*UE_DOUBLE_PI;
    const FVector Up(0,0,1);
    FVector Rad(double A) { return FVector(FMath::Cos(A),FMath::Sin(A),0); }

    // Alpha selects a finish in M_Fengsui. UV1..3 carry motion, so a whole
    // wind eye can animate without ticking individual leaves or spline meshes.
    struct FWeave
    {
        FProcMeshSection S;
        int32 Put(FVector P,FLinearColor Dye,uint8 Kind,FVector2D UV,
                  FVector2D Motion=FVector2D::ZeroVector,FVector Offset=FVector::ZeroVector,double Radius=0.)
        {
            const int32 I=S.ProcVertexBuffer.AddDefaulted();
            auto& V=S.ProcVertexBuffer[I];
            V.Position=P;
            V.Color=Dye.ToFColor(false);
            V.Color.A=Kind;
            V.UV0=UV;
            V.UV1=Motion;
            V.UV2={Offset.X,Offset.Y};
            V.UV3={Offset.Z,Radius};
            S.SectionLocalBox+=P;
            return I;
        }
        template<typename F> void Grid(int32 M,int32 N,F Make)
        {
            const int32 Start=S.ProcVertexBuffer.Num();
            for(int32 I=0;I<=M;++I)
                for(int32 J=0;J<=N;++J) Make(double(I)/M,double(J)/N);
            auto& B=S.ProcVertexBuffer;
            for(int32 I=0;I<=M;++I)
            for(int32 J=0;J<=N;++J)
            {
                const int32 A=Start+I*(N+1)+J,C=A+N+1;
                const auto U=(B[I<M?C:A].Position-B[I?A-N-1:A].Position).GetSafeNormal();
                const auto V=(B[J<N?A+1:A].Position-B[J?A-1:A].Position).GetSafeNormal();
                B[A].Normal=FVector::CrossProduct(U,V).GetSafeNormal();
                B[A].Tangent.TangentX=U;
                if(I<M && J<N)
                {
                    for(int32 K:{A,A+1,C,C,A+1,C+1}) S.ProcIndexBuffer.Add(K);
                }
            }
        }
        void Band(double A,double ZA,double B,double ZB,FLinearColor Color,uint8 Kind)
        {
            Grid(1,96,[&](double U,double V){
                auto P=Rad(Circle*V)*FMath::Lerp(A,B,U)+Up*FMath::Lerp(ZA,ZB,U);
                Put(P,Color,Kind,{P.X/150.,P.Y/150.});
            });
        }
        void Dial(bool North)
        {
            const FLinearColor Ink(.032f,.046f,.045f),Patina(.066f,.151f,.127f),Gold(.58f,.304f,.077f);
            Band(154,1,151,4,Ink,0);
            Band(155,-4,154,1,Ink,0);
            Band(151,4,146,6,Patina,38);
            Band(146,6,144,6.8,Gold,76);
            Band(144,6.8,139,5,Patina,38);
            Band(139,5,128,5,Ink,0);
            Band(128,5,125,6,Gold,76);
            Band(125,6,115,7,Patina,38);
            Band(115,7,110,6,Gold,76);
            Band(110,6,38,5,Ink,0);
            Band(38,5,31,8,Patina,38);
            Band(31,8,28,8,Gold,76);
            Band(28,8,22,7,{.024f,.38f,.32f},112);
            Band(22,7,19,8,Gold,76);
            Band(19,8,.1,9,Patina,38);
            // A low lotus boss, chased rim and rivets catch light at grazing angles.
            for(int32 Petal=0;Petal<8;++Petal)
            {
                Grid(7,4,[&](double U,double V){
                    const double Bow=FMath::Sin(UE_DOUBLE_PI*U);
                    auto P=Rad(Circle*Petal/8.+(.035+.32*Bow)*(V*2.-1.))*(2.+16.*U);
                    P.Z=9.1+Bow*(2.5+1.9*FMath::Sin(UE_DOUBLE_PI*V));
                    Put(P,Gold*(.59f+.41f*float(Bow)),76,{U*.2,V*.08});
                });
            }
            for(int32 Bead=0;Bead<48;++Bead)
            {
                const double B=(Bead+.5)*Circle/48.;
                Grid(3,7,[&](double U,double V){
                    const double H=1.55*U;
                    auto P=Rad(B)*142.+Rad(Circle*V)*(1.62*FMath::Cos(H))+Up*(6.03+1.36*FMath::Sin(H));
                    Put(P,Gold,76,{P.X/70.,P.Y/70.});
                });
            }
            for(int32 I=0;I<16;++I)
            {
                const double A=I*Circle/16.;
                const float Wear=.7f+.24f*FMath::Sin(7.46f*I);
                // Twisted bronze vanes with a narrow brass rib.
                for(int32 Layer=0;Layer<2;++Layer)
                {
                    Grid(12,Layer?2:6,[&](double U,double V){
                        const double Width=.023+.125*FMath::Sin(UE_DOUBLE_PI*U);
                        const double Arc=A+.46*U+(2.*V-1.)*(Layer?.012:Width);
                        const auto P=Rad(Arc)*(39.+69.*U)+Up*(6.6+5.*FMath::Sin(UE_DOUBLE_PI*U)*(Layer?1.:1.-FMath::Abs(2.*V-1.))+.35*Layer);
                        const float Fold=Layer ? .94f : .4f+.75f*float(FMath::Sin(UE_DOUBLE_PI*V));
                        Put(P,(Layer?Gold:Patina)*(Wear*Fold),Layer?76:38,{P.X/82.,P.Y/82.});
                    });
                }
                Grid(2,2,[&](double U,double V){
                    const auto P=Rad(A+(2.*V-1.)*(.009+.042*FMath::Sin(UE_DOUBLE_PI*U)))*(129.+9.*U)+Up*6.3;
                    Put(P,I%4?Gold:FLinearColor(.04f,.48f,.38f),I%4?76:112,{U,V});
                });
            }
            // A broken line of paired brass ginkgo leaves leads off the last stair.
            if (!North) for(int32 I=0;I<7;++I)
            {
                const FVector Stem(-59.+18.*FMath::Sin(1.2*I),153.+42.*I,3.1);
                for(int32 Side:{-1,1}) Grid(6,5,[&](double U,double V){
                    const auto P=Stem+Rad(-1.57+Side*(.5+.72*V))*(2.+U*(21.+2.*FMath::Sin(V*9.)))+Up*(U*.7);
                    Put(P,I%2?Gold:FLinearColor(.046f,.235f,.177f),I%2?76:112,{U,V});
                });
            }
        }

        void Streamers(bool North)
        {
            const double Turn=North?1.57:0.;
            for(int32 I=0;I<2;++I)
            {
                const double A=Turn+(I?3.47:.23);
                const FVector Root=Rad(A)*117.+Up*16.;
                const FVector Tang=Rad(A+1.570796);
                Grid(24,6,[&](double U,double V){
                    const auto N=Up*FMath::Cos(U*Circle)+Tang*FMath::Sin(U*Circle);
                    const auto P=Root+N*(10.+2.8*FMath::Cos(V*Circle))+Rad(A)*(2.8*FMath::Sin(V*Circle));
                    Put(P,{.61f,.32f,.065f},76,{U,V});
                });
                for(int32 Tail=0;Tail<2;++Tail)
                {
                    const double Seed=2.76*I+.51*Tail+Turn;
                    Grid(52,6,[&](double U,double V){
                        const double W=2.*V-1.;
                        const double Bend=A+U*(1.71+.55*I-.45*Tail)+.14*FMath::Sin(9.*U);
                        const double Twist=2.24*FMath::Sin(U*7.1+Seed)*U;
                        const auto Width=Rad(Bend+1.570796)*FMath::Cos(Twist)+Rad(Bend)*FMath::Sin(Twist);
                        const auto P=Rad(Bend)*(117.+U*(41.*FMath::Sin(U*8.+Seed)+27.*Tail))
                            +Width*(W*(Tail?4.:11.)*(.49+.51*FMath::Sin(2.64*U))+Tail*8.)
                            +Rad(Bend)*(2.2*W*W)
                            +Up*(24.+U*(Tail?194.:315.-53.*I)+U*U*U*(11.*FMath::Abs(W)-6.));
                        const FLinearColor Color=Tail?FLinearColor(.54f,.29f,.067f):
                            (I?FLinearColor(.031f,.38f,.345f):FLinearColor(.018f,.295f,.306f));
                        Put(P,Color,153,{U,V},{Bend,Seed});
                    });
                }
            }
            // Each leaf is a creased, fluted fan. Centre and offset are stored
            // separately to let the shader fold it away at both ends of its orbit.
            FRandomStream Rand(North?2350:3210);
            for(int32 I=0;I<49;++I)
            {
                const bool Thread=I>=39;
                const double Start=Rand.FRand(),Seed=Rand.FRandRange(0,22),Radius=Rand.FRandRange(45,130);
                const double A=Seed+Start*5.43;
                const auto Centre=Rad(A)*(Radius+Start*(23.+35.*FMath::Sin(A*.79+Seed)))+Up*(17.+Start*505.);
                const double L=Rand.FRandRange(6,13.5);
                const auto Color=I%4==0 ? FLinearColor(.14f,.33f,.084f) :
                    I%3==0 ? FLinearColor(.53f,.205f,.024f) : FLinearColor(.71f,.415f,.046f);
                Grid(Thread?12:4,Thread?1:10,[&](double U,double V){
                    const auto Delta=Thread?
                        Rad(A+1.57)*((U-.5)*47.+FMath::Sin(U*4.)*7.)+Up*(U-.5)*86.+Rad(A)*((V-.5)*(.06+1.1*FMath::Sin(U*UE_DOUBLE_PI))):
                        Rad(Seed+(V-.5)*(.3+1.63*FMath::SmoothStep(.05,.53,U)))*
                            (L*(.02+U*(.85+.22*FMath::Sin(V*UE_DOUBLE_PI)-.28*FMath::Exp(-168.*(V-.5)*(V-.5))+
                            .04*FMath::Cos(32.*V))))+
                        Up*(U*L*(.32+.23*FMath::Abs(2.*V-1.)+.08*FMath::Cos(18.*V)));
                    const float Vein=.54f+.37f*float(U)+.095f*float(FMath::Cos(31.4*V));
                    Put(Centre+Delta,Thread?FLinearColor(.18f,.54f,.47f):Color*Vein,Thread?240:196,
                        {U,V},{Start,Seed},Delta,Radius);
                });
            }
            S.SectionLocalBox+=FVector(-240,-240,0);
            S.SectionLocalBox+=FVector(240,240,566);
        }
    };
}

void ACourtRunner::InstallWindSigns(FVector SouthEye,FVector UpperEye)
{
    // Identify only the non-colliding marker parts. The authored actors
    // and the six tagged upper-vent links stay in place for Sync().
    TArray<UStaticMeshComponent*> Old;
    int32 Discs=0,Arrows=0,PathPieces=0;
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        UStaticMeshComponent* Part=It->GetStaticMeshComponent();
        if (!Part || !Part->GetStaticMesh() || Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) continue;
        const FVector At=It->GetActorLocation(),Scale=It->GetActorScale3D(),P=At-SouthEye;
        const auto Path=Part->GetStaticMesh()->GetPathName();
        if (Path==TEXT("/Engine/BasicShapes/Cylinder.Cylinder"))
        {
            const auto D=At-(It->ActorHasTag("Vent") ? UpperEye : SouthEye);
            if (D.SizeSquared2D()<.01 && ((FMath::Abs(D.Z)<.1 && Scale.Equals({3.3,3.3,.12},.001)) ||
                (FMath::Abs(D.Z-6.)<.1 && Scale.Equals({2.9,2.9,.08},.001)) ||
                (FMath::Abs(D.Z-10.)<.1 && Scale.Equals({2.48,2.48,.08},.001))))
            { Old.Add(Part); ++Discs; }
        }
        else if (Path==TEXT("/Engine/BasicShapes/Cube.Cube"))
        {
            if (Scale.Equals({.28,1.4,.24},.001) && FMath::Abs(P.X)<.1 && FMath::Abs(FMath::Abs(P.Y)-55.)<.1 &&
                P.Z>=229.9 && P.Z<=614.1 && FMath::Abs(FMath::GridSnap(P.Z-230.,96.)-P.Z+230.)<.1)
            { Old.Add(Part); ++Arrows; }
            if (Scale.Equals({.90,.44,.07},.001) && FMath::Abs(P.X+70.)<.1 && FMath::Abs(P.Z-4.)<.1 &&
                P.Y>=114.9 && P.Y<=425.1 && FMath::Abs(FMath::GridSnap(P.Y-115.,155.)-P.Y+115.)<.1)
            { Old.Add(Part); ++PathPieces; }
        }
    }
    if (Discs!=6 || Arrows!=10 || PathPieces!=3)
    {
        UE_LOG(LogTemp,Warning,TEXT("JC_FENGSUI_SKIP discs=%d arrows=%d path=%d"),Discs,Arrows,PathPieces);
        return;
    }
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Finish) return;
    for(int32 I=0;I<2;++I)
    {
        WindEye::FWeave Geometry;
        Geometry.Dial(I!=0);
        Geometry.Streamers(I!=0);
        auto* Sign=NewObject<UProceduralMeshComponent>(this);
        Sign->SetupAttachment(RootComponent);
        Sign->SetAbsolute(true,true,true);
        Sign->SetWorldLocation(I ? UpperEye : SouthEye);
        Sign->SetMobility(EComponentMobility::Movable);
        Sign->SetVisibility(false);
        Sign->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Sign->SetCanEverAffectNavigation(false);
        Sign->SetGenerateOverlapEvents(false);
        Sign->SetReceivesDecals(false);
        Sign->SetAffectDistanceFieldLighting(false);
        Sign->SetCastShadow(!PerformanceMode);
        Sign->SetMaterial(0,Finish);
        Sign->SetProcMeshSection(0,Geometry.S);
        Sign->RegisterComponent();
        WindSigns.Add(Sign);
        UE_LOG(LogTemp,Display,TEXT("JC_FENGSUI site=%d triangles=%d collision=%d material=%s"),
               I,Geometry.S.ProcIndexBuffer.Num()/3,int(Sign->GetCollisionEnabled()),*Finish->GetName());
    }
    for(auto* Part:Old) Part->SetVisibility(false);
    UE_LOG(LogTemp,Display,TEXT("JC_FENGSUI_REPLACED discs=%d arrows=%d path=%d"),Discs,Arrows,PathPieces);
}
