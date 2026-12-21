#include "TempleWalk.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

namespace ListeningGrove
{
    const FVector Up(0,0,1);
    struct FFans
    {
        FProcMeshSection Mesh;
        FRandomStream Stream{82014};
        int Leaves=0;
        double Pick(double A,double B) { return A+(B-A)*Stream.GetFraction(); }

        void Fan(FVector P,double Angle,double L)
        {
            const FVector Ahead(FMath::Cos(Angle),FMath::Sin(Angle),0.),Side(-Ahead.Y,Ahead.X,0.);
            const FVector2D Seed(Pick(0,30),Pick(0,35));
            const double Twist=Pick(-.41,.41),Cup=Pick(.11,.32),Span=Pick(.93,1.38);
            const double Split=Pick(.12,.40);
            const FLinearColor Gold=FLinearColor::FromSRGBColor(FColor::FromHex(
                Pick(0,1)<.21 ? TEXT("B26B26") : Pick(0,1)<.39 ? TEXT("F2A22D") : TEXT("EFC448")));
            const auto Dye=Gold*float(Pick(.67,1.04));
            auto Put=[&](FVector Q,FVector Normal,double U,double V,float Light)
            {
                FProcMeshVertex& Vert=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                Vert.Position=Q;
                Vert.Normal=Normal.GetSafeNormal();
                Vert.Tangent=FProcMeshTangent((Side-Vert.Normal*FVector::DotProduct(Side,Vert.Normal)).GetSafeNormal(),false);
                Vert.UV0={U,V};
                Vert.UV1={P.X,P.Y};
                Vert.UV2=Seed;
                Vert.Color=(Dye*Light).ToFColor(false);
                Mesh.SectionLocalBox+=Q;
            };
            // The petiole lies on the stone. Fan ribs turn up and out from a
            // common shoulder. The split and curled tips vary on each leaf.
            const int K=Mesh.ProcVertexBuffer.Num();
            Put(P-Ahead*(L*.66)-Side*.069,Up,-.02,0.,.42f);
            Put(P-Ahead*(L*.66)+Side*.069,Up,.02,0.,.52f);
            Put(P+Ahead*.25-Side*.12,Up,-.02,.06,.66f);
            Put(P+Ahead*.25+Side*.12,Up,.02,.06,.76f);
            // Match GardenLife's clockwise front faces. The two-sided
            // foliage shader flips shading normals on the underside.
            Mesh.ProcIndexBuffer.Append({K,K+3,K+2,K,K+1,K+3});
            Put(P,Up,0.,.02,.65f);
            constexpr int Ribs=14;
            for (int Row=1; Row<=3; ++Row)
            {
                const double T=Row/3.;
                for (int I=0; I<=Ribs; ++I)
                {
                    const double U=2.*I/Ribs-1.;
                    const double A=Span*U+.12*Twist;
                    const double Flute=FMath::Sin(2.46*I+Seed.Y);
                    const double Cleft=I==Ribs/2 ? Split : 0.;
                    const double R=L*T*(1.-.24*U*U+.029*Flute+.12*Twist*U-T*T*Cleft);
                    const FVector Rad=Ahead*FMath::Cos(A)+Side*FMath::Sin(A);
                    const double Rise=Cup*FMath::Square(U+Twist)+.056*(1.+Flute);
                    const FVector Q=P+Rad*R+Up*(R*T*Rise+L*T*(1.-T)*.14);
                    const FVector Normal=Up-Rad*(2.*T*Rise)-Side*(2.*Cup*T*(U+Twist));
                    Put(Q,Normal,U,T,float(.73+.23*T+.09*Flute+.054*U));
                    if (I)
                    {
                        const int Q1=Mesh.ProcVertexBuffer.Num()-1;
                        if (Row==1) Mesh.ProcIndexBuffer.Append({K+4,Q1,Q1-1});
                        else
                        {
                            const int Q0=Q1-Ribs-1;
                            Mesh.ProcIndexBuffer.Append({Q0-1,Q1,Q1-1,Q0-1,Q0,Q1});
                        }
                    }
                }
            }
            ++Leaves;
        }

        void Drift()
        {
            // Keep the raised lotus and guide studs legible. Match the
            // underlying Tongqin instances' sub-centimetre settlement.
            for (int I=0; I<5; ++I)
            for (int J=0; J<4; ++J)
            {
                const int N=Stream.RandRange(3,7);
                for (int K=0; K<N; ++K)
                {
                    const double X=(I-2)*72.+Pick(-23.,23.);
                    const double Y=J*99.+(Stream.GetFraction()<.5 ? -1. : 1.)*Pick(28.,39.);
                    const double A=Pick(-3.14,3.14),Length=Pick(4.6,8.1);
                    Fan({X,Y,3.27-.08*((I*7+J*3)%6)},A,Length);
                }
            }
            // Little wakes of leaves against the edges, densest on the
            // northern tree side. Keep the approach and all collisions free.
            for (int I=0; I<23; ++I)
            {
                const bool Ends=I>=13;
                const double X=Ends ? Pick(-196.,196.) : (I%3 ? -1. : 1.)*Pick(213.,255.);
                const double Y=Ends ? (I%4 ? Pick(382.,441.) : Pick(-126.,-80.)) : Pick(-42.,325.);
                const int N=Stream.RandRange(4,10);
                for (int K=0; K<N; ++K)
                {
                    const double A=Pick(-3.14,3.14),Length=Pick(4.4,8.6);
                    const double DX=Pick(-20.,20.),DY=Pick(-29.,29.);
                    Fan({X+DX,Y+DY,.18+.022*K},A,Length);
                }
            }
        }
    };
}

void ATempleWalk::SetFans()
{
    auto* Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingwa/M_TingqiuFan.M_TingqiuFan"));
    if (!Source) return;
    FallenFans=UMaterialInstanceDynamic::Create(Source,this);
    if (!FallenFans) return;
    ListeningGrove::FFans F;
    F.Drift();
    F.Mesh.SectionLocalBox=F.Mesh.SectionLocalBox.ExpandBy(14.);
    auto* Cover=NewObject<UProceduralMeshComponent>(this);
    Cover->SetupAttachment(RootComponent);
    Cover->SetRelativeTransform(FTransform(FVector(JinCi::ListeningTiles::X(0),JinCi::ListeningTiles::Y(0),3600.))
        .GetRelativeTransform(GetActorTransform()));
    Cover->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Cover->SetGenerateOverlapEvents(false);
    Cover->SetCanEverAffectNavigation(false);
    Cover->SetCastShadow(true);
    Cover->SetMaterial(0,FallenFans);
    Cover->SetProcMeshSection(0,F.Mesh);
    Cover->RegisterComponent();
    Parts.Add(Cover);
    UE_LOG(LogTemp,Display,TEXT("JC_TINGQIU leaves=%d triangles=%d material=%s shadow=%d collision=%d"),
        F.Leaves,F.Mesh.ProcIndexBuffer.Num()/3,*Source->GetName(),int(Cover->CastShadow),int(Cover->GetCollisionEnabled()));
}

void ATempleWalk::UpdateFans(int Changed)
{
    static const FName Names[]={TEXT("Step0"),TEXT("Step1"),TEXT("Step2"),TEXT("Step3"),TEXT("Step4"),TEXT("Step5")};
    for (int I=0; I<6; ++I)
    {
        if (!(Changed & (1<<I))) continue;
        const auto& W=EchoSteps.Wave[I];
        FallenFans->SetVectorParameterValue(Names[I],FLinearColor(W.X,W.Y,W.Lift(),0));
    }
}
