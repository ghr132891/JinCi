#include "Court.h"
#include "Zhejie.h"
#include "Jiechu.h"
#include "WaterPalace.h"
#include "RiverNotes.h"
#include "RafterGallery.h"
#include "Components/BoxComponent.h"
#include "BridgeGuide.h"
#include "GardenEdition.h"
#include "GardenLife.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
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
        // All heights are centimetres above the west landing. Stop short
        // of the coping and keep the existing floor as the collision surface.
        void WestSocket()
        {
            const FLinearColor Brass(.51f,.285f,.09f),Dark(.044f,.061f,.056f);
            Band(150.8,4.,158.,4.25,Dark,0);
            Band(158.,4.25,159.4,5.15,Brass,76);
            Band(159.4,5.15,160.8,3.95,Dark,0);
            Band(160.8,3.7,186.,3.7,Dark,0);
            for (int I=0;I<16;++I)
            {
                const double A=Circle*(I+.5)/16.;
                const double H=5.4+.21*FMath::Cos(3.57*I);
                const float Value=.93f+.075f*FMath::Sin(7.97f*I);
                const FLinearColor Stone=FLinearColor(.178f,.185f,.157f)*Value;
                // Radial bevels, recessed joints and darker corners. Use one
                // continuous world scale for the grain across the joint.
                auto Course=[&](double R0,double Z0,double R1,double Z1,float Light)
                {
                    Grid(1,10,[&](double U,double V){
                        const double R=FMath::Lerp(R0,R1,U);
                        const double End=FMath::Min(V,1.-V);
                        const double T=V<.1 ? V*.29 : V>.9 ? 1.-(1.-V)*.29 : .029+(V-.1)*.942/.8;
                        const double Angle=A+(2.*T-1.)*(Circle/32.-.0026);
                        const double Chamfer=End<.05 ? .87 : 0.;
                        const auto P=Rad(Angle)*R+Up*(FMath::Lerp(Z0,Z1,U)-Chamfer);
                        const float Tone=Light*float(1.-.26*Chamfer+.038*FMath::Sin(Angle*37.+I));
                        Put(P,Stone*Tone,0,{P.X/94.,P.Y/94.});
                    });
                };
                Course(160.6,3.22,162.,H,.71f);
                Course(162.,H,182.,H-.23,1.f);
                Course(182.,H-.23,186.,3.76,.79f);
                Course(186.,3.76,186.4,-1.,.42f);
                // Eight bronze keys with raised pins and small jade insets.
                if ((I&1)==0)
                {
                    const FVector Along=Rad(A),Across=Rad(A+Circle*.25);
                    Grid(6,4,[&](double U,double V){
                        const double Side=2.*V-1.,Arch=FMath::Sin(UE_DOUBLE_PI*U);
                        const auto P=Along*(159.7+22.*U)+Across*(Side*(2.6+2.3*Arch))
                                    +Up*(H+.16+Arch*(1.24-.95*Side*Side));
                        Put(P,Brass*float(.68+.38*(1.-Side*Side)),76,{P.X/65.,P.Y/65.});
                    });
                    Grid(3,10,[&](double U,double V){
                        const double Rise=U*1.51;
                        const auto P=Along*171.+Rad(Circle*V)*(2.85*FMath::Cos(Rise))
                                    +Up*(H+1.08+1.52*FMath::Sin(Rise));
                        Put(P,{.054f,.21f,.162f},126,{P.X/67.,P.Y/67.});
                    });
                }
            }

            // Keep the cast leaves inside the raised paving. The first
            // pair clears the bevel before the path bends to the stair.
            for (int I=0;I<7;++I)
            {
                const FVector Stem(-15.+16.*FMath::Sin(1.2*I),209.+33.*I,3.05);
                const double Heading=-UE_DOUBLE_PI*.5+.14*FMath::Sin(I*1.86);
                Grid(3,4,[&](double U,double V){
                    const auto P=Stem+Rad(Heading)*(5.*U-4.)+
                        Rad(Heading+Circle*.25)*((V-.5)*2.1)+Up*(.26+.58*FMath::Sin(UE_DOUBLE_PI*V));
                    Put(P,Brass,76,{P.X/42.,P.Y/42.});
                });
                for (int Side:{-1,1})
                {
                    auto Fan=[&](double U,double V)
                    {
                        const double A=Heading+Side*(.38+.93*V+.045*FMath::Sin(3.*U+I));
                        const double Reach=19.4+1.8*FMath::Sin(9.*V+I)+1.5*Side;
                        const double Fold=FMath::Sin(UE_DOUBLE_PI*V);
                        return Stem+Rad(A)*(1.25+U*Reach)+Up*(.58+.82*U+
                            (2.1*Fold+.43*FMath::Cos(6.*UE_DOUBLE_PI*V))*FMath::Sin(2.72*U));
                    };
                    Grid(8,8,[&](double U,double V){
                        const auto P=Fan(U,Side>0 ? V : 1.-V);
                        const auto Dye=I%2 ? Brass : FLinearColor(.038f,.218f,.157f);
                        Put(P,Dye*float(.57+.43*U),I%2 ? 76 : 112,{U,V});
                    });
                    for (double Mid:{.16,.5,.84})
                        Grid(6,2,[&](double U,double V){
                            const auto P=Fan(.14+.82*U,Mid+Side*.041*(2.*V-1.))+
                                Up*(.11+.23*FMath::Sin(UE_DOUBLE_PI*V));
                            Put(P,Brass,76,{U,V});
                        });
                }
            }
        }

        void Dial(bool North,bool Hem=false,bool Socket=false)
        {
            const FLinearColor Ink(.032f,.046f,.045f),Patina(.066f,.151f,.127f),Gold(.58f,.304f,.077f);
            Band(154,1,151,4,Ink,0);
            Band(155,-4,154,1,Ink,0);
            Band(151,4,146,6,Patina,38);
            Band(146,6,144,6.8,Gold,Hem ? 126 : 76);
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
            if (!North && !Socket) for(int32 I=0;I<7;++I)
            {
                const FVector Stem(-59.+18.*FMath::Sin(1.2*I),153.+42.*I,3.1);
                for(int32 Side:{-1,1}) Grid(6,5,[&](double U,double V){
                    const auto P=Stem+Rad(-1.57+Side*(.5+.72*V))*(2.+U*(21.+2.*FMath::Sin(V*9.)))+Up*(U*.7);
                    Put(P,I%2?Gold:FLinearColor(.046f,.235f,.177f),I%2?76:112,{U,V});
                });
            }
        }

        void Streamers(bool North,bool Hem)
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
                    auto Strand=[&](double U,double V,double Roll){
                        const double W=2.*V-1.;
                        const double Bend=A+U*(1.71+.55*I-.45*Tail)+.14*FMath::Sin(9.*U);
                        const double Twist=2.24*FMath::Sin(U*7.1+Seed)*U;
                        const auto Width=Rad(Bend+1.570796)*FMath::Cos(Twist)+Rad(Bend)*FMath::Sin(Twist);
                        const auto Normal=Hem ? FVector::CrossProduct(Width,Up) : Rad(Bend);
                        const double Fold=Hem ? (Tail ? 1.45 : 3.6)*W*W+
                            (Tail ? .49 : 1.25)*FMath::Sin(UE_DOUBLE_PI*W)*FMath::Cos(Seed+8.*U) : 2.2*W*W;
                        auto P=Rad(Bend)*(117.+U*(41.*FMath::Sin(U*8.+Seed)+27.*Tail))
                            +Width*(W*(Tail?4.:11.)*(.49+.51*FMath::Sin(2.64*U))+Tail*8.)
                            +Normal*Fold
                            +Up*(24.+U*(Tail?194.:315.-53.*I)+U*U*U*(11.*FMath::Abs(W)-6.));
                        FLinearColor Color=Tail?FLinearColor(.54f,.29f,.067f):
                            (I?FLinearColor(.031f,.38f,.345f):FLinearColor(.018f,.295f,.306f));
                        if (Roll>=0.)
                        {
                            // Match each row of the silk and its UV displacement exactly.
                            // The round selvedge still reads when the cloth turns edge-on.
                            const double R=(Tail ? .49 : .83)*(.69+.31*FMath::Sin(UE_DOUBLE_PI*U));
                            P+=R*(Width*FMath::Cos(Roll)+Normal*FMath::Sin(Roll));
                            Color=Tail ? FLinearColor(.72f,.43f,.095f) : FLinearColor(.13f,.44f,.35f);
                        }
                        Put(P,Color,153,{U,V},{Bend,Seed},{Hem ? (Tail ? .24 : .61) : 0.,0.,0.});
                    };
                    Grid(52,Hem ? 8 : 6,[&](double U,double V){ Strand(U,V,-1.); });
                    if (Hem) for (double Edge:{0.,1.})
                        Grid(52,6,[&](double U,double V){ Strand(U,Edge,Circle*V); });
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

    // East face of LaunchLanding. The crossing boards meet the landing at
    // Y=-3160. Stop short of their rim and of the existing north fascia.
    void BuildLandingEdge(FWeave& Metal,FWeave& Wood)
    {
        const FLinearColor Ink(.039,.020,.012),Oak(.245,.092,.035),Red(.22,.045,.017);
        const FLinearColor Bronze(.34,.157,.042),Green(.048,.121,.099),Worn(.54,.29,.11);
        FRandomStream Wear(3643050);
        // The main timber is 98 cm deep, with an eased nosing rolling over
        // the last plank. Run V with the grain and darken the butt joints.
        const double Station[]={-3138.,-2804.,-2326.,-1944.};
        const double X[]={-2815.,-2811.,-2811.,-2813.,-2813.,-2810.,-2810.,-2812.,-2812.,-2809.,-2809.,-2814.,-2824.,-2844.,-2847.};
        const double Z[]={806.,810.,818.,820.,828.,830.,838.,841.,882.,885.,898.,903.6,904.9,904.7,904.45};
        for (int J=0;J<3;++J)
        {
            const float Age=.82f+.17f*Wear.FRand();
            const double Start=Station[J]+.32,End=Station[J+1]-.32;
            Wood.Grid(18,14,[&](double U,double V){
                const int K=FMath::RoundToInt(V*14.);
                const double Y=FMath::Lerp(Start,End,U);
                const double Depth=(K>=8 && K<=11 ? .44 : .16)*FMath::Sin(.094*Y+V);
                const auto Dye=K==3 || K==7 || K==13 ? Ink : K<7 ? Red : Oak;
                const float Tone=Age*(U==0. || U==1. ? .35f : .86f+.14f*Wear.FRand());
                Wood.Put({X[K]+Depth,Y,Z[K]},Dye*Tone,255,{V*1.18+J*.21,Y/292.+J*.59});
            });
        }
        // Seat the lower moulding against the recessed red rail. The
        // underside wraps into the existing joist rather than ending flat.
        // A level underside caught a white grazing highlight along the
        // entire rail. Continue the bevel down to the recessed stringer.
        const double SeatX[]={-2841.,-2822.,-2814.,-2810.,-2810.,-2815.};
        const double SeatZ[]={775.,790.,800.,805.,809.,813.};
        Wood.Grid(24,5,[&](double U,double V){
            const int K=FMath::RoundToInt(V*5.);
            const double Y=-3137.+1192.*U;
            Wood.Put({SeatX[K],Y,SeatZ[K]},K==3 ? Red*.57f : Ink,255,{V*.28,Y/265.});
        });
        // Three short, bevelled beam extensions meet the transverse beams
        // of BuildSouthLanding at X=-2870. The last ring closes the end grain.
        for (double Y : {-3050.,-2500.,-2090.})
        {
            const float Age=.74f+.24f*Wear.FRand();
            const FVector2D Section[]={{-25.,-27.},{25.,-27.},{29.5,-22.},{29.5,22.},
                {25.,27.},{-25.,27.},{-29.5,22.},{-29.5,-22.},{-25.,-27.}};
            const double Tip[]={-2872.,-2814.,-2799.,-2794.};
            for (int J=0;J<3;++J)
            {
                Wood.Grid(8,1,[&](double U,double V){
                    const auto P=Section[FMath::RoundToInt(U*8.)]*(J==2 ? 1.-.16*V : 1.);
                    const double Face=FMath::Lerp(Tip[J],Tip[J+1],V);
                    Wood.Put({Face,Y+P.X,765.+P.Y},(J==2 ? Oak : Red)*Age,255,{U*2.,Face/260.});
                });
            }
            auto EndGrain=[&](const FVector2D (&Ring)[9],double Face,double Centre,double Scale)
            {
                for (int I=0;I<8;++I)
                {
                    const int32 K=Wood.Put({Face,Y,Centre},Ink,255,{.5,.5});
                    for (int N:{I,I+1})
                    {
                        const auto P=Ring[N]*Scale;
                        Wood.Put({Face,Y+P.X,Centre+P.Y},Oak*Age,255,{.5+P.X/88.,.5+P.Y/88.});
                    }
                    for (int32 N=K;N<K+3;++N)
                    {
                        Wood.S.ProcVertexBuffer[N].Normal=FVector::ForwardVector;
                        Wood.S.ProcVertexBuffer[N].Tangent.TangentX=FVector::RightVector;
                    }
                    for (int32 N:{K,K+2,K+1}) Wood.S.ProcIndexBuffer.Add(N);
                }
            };
            EndGrain(Section,-2794.,765.,.84);
            // Seat the tenon against the overhanging stringer.
            const FVector2D Block[]={{-34.,-10.},{34.,-10.},{34.,-1.},{40.,3.},
                {40.,10.},{-40.,10.},{-40.,3.},{-34.,-1.},{-34.,-10.}};
            Wood.Grid(8,1,[&](double U,double V){
                const auto P=Block[FMath::RoundToInt(U*8.)];
                Wood.Put({-2895.+90.*V,Y+P.X,800.+P.Y},Red*(.45f+.25f*Age),255,{U,V*.32});
            });
            EndGrain(Block,-2805.,800.,1.);
            // Riveted straps wrap round the upper edge and down to the tenon.
            const double StrapX[]={-2792.,-2791.,-2791.,-2801.,-2808.,-2807.,-2807.,-2813.,-2824.,-2851.};
            const double StrapZ[]={741.,747.,786.,802.,818.,861.,897.,904.7,905.6,905.2};
            const double Half[]={25.,31.,31.,39.,26.,16.,23.,23.,21.,17.};
            for (int J=0;J<9;++J)
                Metal.Grid(8,1,[&](double U,double V){
                    const double T=2.*U-1.,D=FMath::Abs(T);
                    const double W=FMath::Lerp(Half[J],Half[J+1],V);
                    const double Face=FMath::Lerp(StrapX[J],StrapX[J+1],V);
                    const double H=FMath::Lerp(StrapZ[J],StrapZ[J+1],V);
                    const double Curl=FMath::Max(0.,D-.76)*13.;
                    const auto Dye=D>.99 ? Ink : D>.7 ? Worn : J<2 ? Bronze : Green;
                    Metal.Put({Face-(J<7 ? Curl : 0.),Y+T*W,H-(J>=7 ? Curl*.28 : 0.)},
                        Dye*Age,38,{Y/90.+U,H/90.});
                });
            // Hammered leaf sprig between the two upper bosses. Follow the
            // changing depth of the metal so the roots sit in the binding.
            for (int Leaf=-1;Leaf<=1;++Leaf)
                Metal.Grid(4,10,[&](double U,double V){
                    const double T=2.*U-1.,Arch=FMath::Sin(V*UE_DOUBLE_PI);
                    const double H=833.+V*(Leaf==0 ? 36. : 23.)+T*Leaf*1.4;
                    const double Across=Leaf*(2.+9.*V)+T*(.24+(Leaf==0 ? 3.5 : 2.8)*Arch);
                    const double Face=-2808.+FMath::Min(1.,(H-818.)/43.);
                    const auto Dye=U==.5 ? Worn : U==0. || U==1. ? Green*.42f : Bronze;
                    Metal.Put({Face+.19+1.37*Arch*(1.-T*T),Y+Across,H},Dye*Age,38,{U,V});
                });
            for (int J=0;J<3;++J)
            {
                const double H=J==0 ? 765. : J==1 ? 824. : 878.;
                const double Face=J==0 ? -2790.7 : J==1 ? -2807.6 : -2806.5;
                Metal.Grid(3,10,[&](double U,double V){
                    const double A=Circle*V,R=.09+U*(J==0 ? 9. : 6.);
                    Metal.Put({Face+3.2*(1.-U*U),Y+R*FMath::Cos(A),H+R*FMath::Sin(A)},
                        (U>.91 ? Ink : U>.55 ? Bronze : Worn)*Age,76,{U,V});
                });
            }
        }
    }

    // LaunchLanding, see timber_ways() in Tools/jinci_art.py. The six
    // joists end 32 cm beyond the deck. +Y faces the incoming gust.
    void BuildSouthLanding(FWeave& G,FWeave& Wood)
    {
        const FLinearColor Ink(.035,.023,.013),Green(.053,.165,.133),
            Gold(.58,.296,.087),Copper(.254,.103,.031),Red(.245,.042,.018);
        FRandomStream Wear(2523300);
        auto Face=[&](double X,double Y,double Z,FLinearColor Dye,uint8 Kind=38)
        {
            G.Put({X,Y,Z},Dye,Kind,{X/78.,Z/78.});
        };
        // Rounded horizontal moulding projected forward from the fascia.
        auto Lip=[&](double Z,double Width,FLinearColor Dye)
        {
            G.Grid(4,40,[&](double U,double V){
                const double T=2.*U-1.,R=1.-T*T;
                Face(-3776.+952.*V,-1918.6+3.6*R,Z+Width*T,Dye*(.47+.47*R+.12*Wear.FRand()));
            });
        };
        Lip(884.,4.,Copper);
        Lip(874.,5.,Green);
        Lip(837.,3.,Gold);
        for (int J=0;J<6;++J)
        {
            const double X=-3775.+(J+.5)*950./6.;
            const float Age=.68f+.29f*Wear.FRand();
            // A splayed shoe embraces the exposed timber beneath each band.
            const double Heights[]={778.,784.,805.,810.,825.,842.,875.,892.,903.,904.};
            const double Depths[]={-1901.,-1894.,-1894.,-1901.,-1913.,-1913.,-1913.,-1914.,-1914.,-1924.};
            const double Half[]={16.,20.,20.,32.,39.,23.,18.,26.,26.,25.};
            for (int K=0;K<9;++K)
            {
                G.Grid(1,12,[&](double U,double V){
                    const double D=2.*V-1.,A=FMath::Abs(D);
                    const double W=FMath::Lerp(Half[K],Half[K+1],U);
                    const auto C=A>.94 ? Ink : A>.76 ? Gold : K==1 ? Red : K==3 ? Copper : Green;
                    Face(X+D*W,FMath::Lerp(Depths[K],Depths[K+1],U)-FMath::Max(0.,A-.83)*51.,
                        FMath::Lerp(Heights[K],Heights[K+1],U),C*Age);
                });
            }
            // Domed bosses with a recessed rim.
            for (int Level=0;Level<2;++Level)
                G.Grid(4,12,[&](double U,double V){
                    const double A=V*Circle,R=(.02+.98*U)*(Level ? 10. : 7.);
                    Face(X+R*FMath::Cos(A),(Level ? -1913.3 : -1894.3)+4.2*(1.-U*U),
                        (Level ? 856. : 794.)-R*FMath::Sin(A),(U>.9 ? Ink : U>.63 ? Copper : Gold)*Age,76);
                });
            // Fold each small leaf toward its midrib, with the edge let
            // into the shoe rather than floating parallel to the metal.
            for (int Leaf=-1;Leaf<=1;++Leaf)
                G.Grid(7,4,[&](double U,double V){
                    const double Q=2.*V-1.,H=Leaf==0 ? 28. : 18.;
                    const double W=(Leaf==0 ? 4.2 : 3.4)*FMath::Sin(UE_DOUBLE_PI*U)+.18;
                    Face(X+Leaf*(2.8+U*11.)+Q*W,-1913.-U+2.*(1.-Q*Q),
                        869.+H*U-Leaf*Q*W*.52,(Q==0. ? Gold : Copper)*Age);
                });
            // Paired curling stems, tapering and lifted off the face.
            for (int Side : {-1,1})
                G.Grid(22,4,[&](double U,double V){
                    const double T=2.*V-1.,A=U*6.6,R=18.-14.*U+(3.6-2.5*U)*T;
                    Face(X+Side*(49.+R*FMath::Cos(A)),-1918.3+3.1*(1.-T*T),855.+Side*.81*R*FMath::Sin(A),
                        (FMath::Abs(T)>.8 ? Green : Gold)*Age);
                });
        }
        // Pair the two outriggers with the existing post under SouthWalk.
        // Keep the floor and the whole walkable space below the landing free.
        const FLinearColor Oak(.25,.101,.044),Umber(.10,.037,.016);
        auto Beam=[&](FVector A,FVector B,double Width,double Height,FLinearColor Dye)
        {
            const auto Along=(B-A).GetSafeNormal();
            const auto Across=FVector::CrossProduct(Up,Along).GetSafeNormal();
            const FVector Axis[]={Across*Width,FVector::CrossProduct(Along,Across)*Height,B-A};
            const double Seed=Wear.FRand()*5.;
            for (int K=0;K<3;++K)
                for (int Sign : {-1,1})
                {
                    const auto U=Axis[K==0 ? 1 : 0]*(K==1 ? -Sign : Sign);
                    const auto V=Axis[K==2 ? 1 : 2];
                    const auto Origin=(A+B+Axis[K]*Sign-U-V)*.5;
                    Wood.Grid(1,1,[&](double T,double R){
                        Wood.Put(Origin+T*U+R*V,K==2 ? Umber : Dye,255,
                            {Seed+T*U.Size()/125.,Seed+R*V.Size()/290.});
                    });
                }
        };
        Beam({-3710.,-3500.,743.},{-2880.,-3500.,743.},72.,82.,Red);
        Beam({-2960.,-3500.,540.},{-3625.,-3500.,725.},52.,52.,Oak);
        for (double Y : {-3050.,-2500.,-2090.})
            Beam({-3730.,Y,765.},{-2870.,Y,765.},59.,54.,Red);
        for (double X : {-3620.,-2980.})
        {
            Beam({X,-3580.,707.},{X,-2020.,707.},56.,68.,Umber);
            Beam({-2950.,-3500.,540.},{X,-2350.,696.},49.,54.,Red);
            for (double Y : {-3050.,-2500.,-2090.})
            {
                Beam({X,Y-100.,704.},{X,Y+100.,704.},72.,37.,Red);
                Beam({X,Y-71.,731.},{X,Y+71.,731.},84.,27.,Oak);
            }
        }
        // The original surface is Z=903.5. Crown individual boards slightly
        // and carry the longitudinal grain in V, as on the retractable bridge.
        for (int J=0;J<20;++J)
        {
            const double X=-3775.+(J+.5)*47.5;
            double End=-1942.;
            for (int N=0;N<4;++N)
            {
                const double Start=N==3 ? -3738. : -2380.-N*454.+(J%2 ? 85. : -74.)+65.*(Wear.FRand()-.5);
                const double Seed=Wear.FRand()*7.,Knot=Wear.FRand()*4.;
                const float Tone=.79f+.34f*Wear.FRand();
                Wood.Grid(6,6,[&](double U,double V){
                    const double T=2.*U-1.;
                    const double DX=U==0. || U==1. ? 23.35*T : T*33.2;
                    const double Y=V==0. ? Start+.25 : V==1. ? End-.25 :
                        FMath::Lerp(Start+1.95,End-1.95,(6.*V-1.)*.25);
                    const bool Edge=V==0. || V==1. || U==0. || U==1.;
                    const double Centre=1.-FMath::SmoothStep(63.,355.,FMath::Abs(X+DX+3300.));
                    const double Z=Edge ? 903.52 : 904.15+.27*(1.-T*T)+.12*FMath::Sin(Seed+V*5.);
                    const auto Finish=FLinearColor::LerpUsingHSV(Umber,Oak,.56f+.37f*Centre);
                    Wood.Put({X+DX,Y,Z},Edge ? Ink : Finish*(Tone*(1.-.18*T*T)),255,
                        {Seed+DX/115.,Knot+(Y-Start)/246.});
                });
                for (int Side : {-1,1})
                {
                    const double Peg=X+Side*(13.+Wear.FRand()*3.);
                    G.Grid(3,8,[&](double U,double V){
                        const double A=V*Circle,R=.03+U*2.25;
                        G.Put({Peg+R*FMath::Cos(A),End-9.+R*FMath::Sin(A),904.19+.84*(1.-U*U)},
                            U>.8 ? Ink : U>.5 ? Green : Copper,38,{U,V});
                    });
                    if (Wear.FRand()<.56) continue;
                    const double L=14.+Wear.FRand()*48.;
                    G.Grid(2,4,[&](double U,double V){
                        G.Put({Peg+(U-.5)*(.15+1.3*(1.-V))+Side*2.*V*V,End-10.-L*V,904.65},
                            U==0. ? Copper : Ink,0,{U,V});
                    });
                }
                End=Start;
            }
        }
    }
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
    auto* Finish=JinCiGarden::Variant().Fengjin ?
        LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengjin.M_Fengjin")) : nullptr;
    const bool Hem=Finish!=nullptr;
    if (!Finish) Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Finish) return;
    for(int32 I=0;I<2;++I)
    {
        WindEye::FWeave Geometry;
        const bool Socket=I==0 && Hem && JinCiGarden::Variant().Fengzuo;
        Geometry.Dial(I!=0,Hem,Socket);
        if (Socket)
        {
#if !UE_BUILD_SHIPPING
            const int First=Geometry.S.ProcVertexBuffer.Num(),Start=Geometry.S.ProcIndexBuffer.Num();
#endif
            Geometry.WestSocket();
#if !UE_BUILD_SHIPPING
            int Bad=0;
            for (int J=First;J<Geometry.S.ProcVertexBuffer.Num();++J)
            {
                const auto& V=Geometry.S.ProcVertexBuffer[J];
                if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero() ||
                    V.Tangent.TangentX.IsNearlyZero() || FMath::Abs(V.Position.X)>187. || V.Position.Z>8.3) ++Bad;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_FENGZUO stones=16 keys=8 leaves=14 tris=%d invalid=%d"),
                (Geometry.S.ProcIndexBuffer.Num()-Start)/3,Bad);
#endif
        }
        Geometry.Streamers(I!=0,Hem);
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
        if (Hem) WindMetal[I]=UMaterialInstanceDynamic::Create(Finish,this);
        if (Socket && JinCiGarden::Variant().Rangfeng && WindMetal[I].IsValid())
        {
            if (auto* Silk=LoadObject<UMaterialInterface>(nullptr,
                TEXT("/Game/Fengsui/M_Rangfeng.M_Rangfeng"),nullptr,LOAD_NoWarn))
            {
                WindNearSilk=UMaterialInstanceDynamic::Create(Silk,this);
                WindFarSilk=WindMetal[I].Get();
                if (WindNearSilk)
                    UE_LOG(LogTemp,Display,TEXT("JC_RANGFENG_FINISH near=%s far=%s"),
                        *Silk->GetName(),*Finish->GetName());
            }
        }
        Sign->SetMaterial(0,WindMetal[I].IsValid() ? WindMetal[I].Get() : Finish);
        Sign->SetProcMeshSection(0,Geometry.S);
#if !UE_BUILD_SHIPPING
        if (Hem)
        {
            int32 Bad=0;
            for (const auto& V:Geometry.S.ProcVertexBuffer)
                if (V.Color.A==153 && (V.Position.ContainsNaN() || V.Normal.ContainsNaN() ||
                    V.Normal.IsNearlyZero() || V.Tangent.TangentX.IsNearlyZero())) ++Bad;
            UE_LOG(LogTemp,Display,TEXT("JC_FENGJIN site=%d bound=%d invalid=%d"),
                I,int(WindMetal[I].IsValid() && Sign->GetMaterial(0)==WindMetal[I].Get()),Bad);
        }
#endif
        Sign->RegisterComponent();
        WindSigns.Add(Sign);
        UE_LOG(LogTemp,Display,TEXT("JC_FENGSUI site=%d triangles=%d collision=%d material=%s"),
               I,Geometry.S.ProcIndexBuffer.Num()/3,int(Sign->GetCollisionEnabled()),*Finish->GetName());
    }
    for(auto* Part:Old) Part->SetVisibility(false);
    UE_LOG(LogTemp,Display,TEXT("JC_FENGSUI_REPLACED discs=%d arrows=%d path=%d"),Discs,Arrows,PathPieces);
}

// The original sixteen petals, stone discs and walkable slab stay in place.
// Follow yuzhao.deck's alternating long and short axes in world centimetres.
void ACourtRunner::InstallLotusRelief(UStaticMeshComponent* Deck)
{
    using namespace WindEye;
    if (!Deck) return;
    const int32 Slot=Deck->GetMaterialIndex(TEXT("Metal"));
    auto* Source=JinCiGarden::Variant().Liuhen ?
        LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Jilu/M_LiuhenBronze.M_LiuhenBronze")) : nullptr;
    WetLotus=Source!=nullptr;
    if (!Source) Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yurun/M_GuilianBronze.M_GuilianBronze"));
    if (!Source || Slot==INDEX_NONE) return;
    auto* CastMetal=UMaterialInstanceDynamic::Create(Source,this);
    if (!CastMetal) return;
    FWeave G;
    const FLinearColor Lip(.64,.395,.155),Oxide(.046,.142,.112),Edge(.33,.166,.071);
    // Chased bronze seed cup with a deepened channel catching the patina.
    G.Band(31,15.35,35,16.25,Lip,255);
    G.Band(35,16.25,38,14.41,Edge,255);
    G.Band(41,14.67,45,15.45,Lip,255);
    G.Band(45,15.45,49,13.93,Edge,255);
    G.Band(72,14.47,76,15.16,Oxide,255);
    G.Band(76,15.16,79,14.16,Lip,255);
    G.Band(80,13.94,82,14.68,Lip,255);
    G.Band(82,14.68,86,13.22,Edge,255);
    auto BossAt=[&](FVector At,double Size,double Height)
    {
        G.Grid(4,14,[&](double U,double V){
            const double A=U*UE_DOUBLE_PI*.5;
            const FVector P=At+Rad(Circle*V)*(Size*(.02+.98*FMath::Sin(A)))+Up*(Height*FMath::Cos(A));
            G.Put(P,FMath::Lerp(Lip,Edge,U*U),255,{P.X/50.,P.Y/50.});
        });
    };
    BossAt({0,0,14.9},6.1,2.65);
    for (int J=0;J<8;++J) BossAt(Rad(Circle*J/8.)*20.+Up*14.8,4.85,2.24);
    for (int J=0;J<16;++J)
    {
        const double Angle=J*Circle/16.,Length=295.-39.*(J%2);
        const FVector D=Rad(Angle),T=Rad(Angle+Circle*.25);
        // End each pair of veins inside the bronze edge of the original petal.
        for (int Side:{-1,1})
        for (int K=0;K<3;++K)
        {
            const double Start=101.+K*(Length-164.)*.34;
            G.Grid(8,4,[&](double U,double V){
                const double Offset=U*(2.-U)*(11.5+K*3.65)*(J%2 ? .79 : 1.);
                const double Bend=(2.*V-1.)*1.67*(1.-.93*U);
                const FVector P=D*(Start+U*(43.-K*3.))+T*(Offset*Side+Bend)+
                    Up*(12.29+(.84-.33*U)*FMath::Sin(UE_DOUBLE_PI*V));
                G.Put(P,FMath::Lerp(Edge,Lip,FMath::Sin(UE_DOUBLE_PI*V)),255,{P.X/50.,P.Y/50.});
            });
        }
        // Folded border on the inner band. The gold crest rises just
        // above the green recess, with chamfered contacts at both ends.
        G.Grid(16,6,[&](double U,double V){
            const double R=49.1+23.*U, S=FMath::Sin(UE_DOUBLE_PI*U);
            const double W=(V*2.-1.)*(.16+6.64*S);
            const FVector P=D*R+T*W+Up*(14.18+S*(.21+1.2*FMath::Sin(UE_DOUBLE_PI*V)));
            G.Put(P,FMath::Lerp(Edge,Lip,S),255,{P.X/50.,P.Y/50.});
        });
        BossAt(D*360.+Up*7.88,4.75,2.35);
    }
    auto* Trim=NewObject<UProceduralMeshComponent>(this);
    Trim->SetupAttachment(RootComponent);
    Trim->SetAbsolute(true,true,true);
    Trim->SetWorldLocation(FVector::ZeroVector);
    Trim->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Trim->SetCanEverAffectNavigation(false);
    Trim->SetGenerateOverlapEvents(false);
    Trim->SetCastShadow(false);
    Trim->SetVisibility(false);
    Trim->SetMaterial(0,CastMetal);
    Trim->SetProcMeshSection(0,G.S);
    Trim->RegisterComponent();
    Deck->SetMaterial(Slot,CastMetal);
    LotusBronze=CastMetal;
    LotusRelief=Trim;
    UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_RELIEF triangles=%d slot=%d bound=%d collision=%d"),
        G.S.ProcIndexBuffer.Num()/3,Slot,int(Trim->GetMaterial(0)==Deck->GetMaterial(Slot)),
        int(Trim->GetCollisionEnabled()));
}

// One smooth convex walking surface following the low crown of the inlay.
// The original deck collision is at zero, up to 17 cm below the bronze.
// Keep the ribs, studs and three direction markers out of movement queries.
void ACourtRunner::InstallLotusSupport()
{
    if (!LotusRelief.IsValid()) return;
    auto* Plinth=GetWorld()->SpawnActor<AActor>();
    if (!Plinth) return;
    auto* Skin=NewObject<UProceduralMeshComponent>(Plinth);
    Plinth->SetRootComponent(Skin);
    Skin->bUseComplexAsSimpleCollision=false;
    Skin->bUseAsyncCooking=false;
    Skin->SetCanEverAffectNavigation(false);
    Skin->SetGenerateOverlapEvents(false);
    Skin->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Skin->SetCollisionResponseToAllChannels(ECR_Ignore);
    Skin->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Skin->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    Skin->CanCharacterStepUpOn=ECB_Yes;
    TArray<FVector> Hull;
    for (int32 I=0;I<32;++I)
    {
        const FVector D=WindEye::Rad(WindEye::Circle*I/32.);
        for (const auto Ring:{FVector2D(424.,-3.),FVector2D(424.,4.),FVector2D(308.,12.),FVector2D(91.,15.5)})
            Hull.Add(D*Ring.X+WindEye::Up*Ring.Y);
    }
    Skin->AddCollisionConvexMesh(Hull);
    Skin->RegisterComponent();
    // The existing court switch enables entries after the bell guards only
    // at low water and releases the independent actors with this character.
    Plinth->SetActorEnableCollision(false);
    CollisionPosts.Add(Plinth);
    UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_SUPPORT hull=%d registered=%d"),
        Hull.Num(),int(Skin->IsRegistered()));
}

// One static section for the three bronze seals beyond the lotus border.
// The surrounding stone is at z=2.4 cm and the centre seam reaches 4.1 cm.
void ACourtRunner::InstallBridgeInlays()
{
    using namespace JinCi::BridgeGuide;
    using namespace WindEye;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Finish) return;
    FWeave G;
    const FLinearColor Rim(.65,.36,.103),Dark(.025,.049,.042),Jade(.04,.25,.21),Gold(.92,.58,.18);
    for (Way Path : {Way::Hall,Way::Palace,Way::Gallery})
    {
        const auto D=Axis(Path);
        const FVector Along(D.X,D.Y,0),Across(-D.Y,D.X,0);
        auto Point=[&](double X,double Y,double Z,FLinearColor Dye,uint8 Kind)
        {
            G.Put(Along*(524.+X)+Across*Y+Up*Z,Dye,Kind,{X/93.,Y/93.});
        };
        auto Ring=[&](double R0,double R1,double Z0,double Z1,FLinearColor Dye,uint8 Kind)
        {
            G.Grid(1,64,[&](double U,double V){
                const double R=FMath::Lerp(R0,R1,U);
                Point(R*FMath::Cos(Circle*V),R*FMath::Sin(Circle*V),FMath::Lerp(Z0,Z1,U),Dye,Kind);
            });
        };
        Ring(62,66,4.8,1.4,Dark,0);
        Ring(58,62,5.4,4.8,Rim,76);
        Ring(49,58,5.4,5.4,Dark,0);
        Ring(47,49,5.1,5.4,Gold,76);
        Ring(.1,47,4.9,5.1,Jade,38);
        // A crowned strip with shaded shoulders, also used for the raised glyphs.
        auto Stroke=[&](double X,double Y,double X1,double Y1,double W,double H=5.9)
        {
            const double A=FMath::Atan2(Y1-Y,X1-X);
            G.Grid(1,2,[&](double U,double V){
                const double Q=2.*V-1.;
                Point(FMath::Lerp(X,X1,U)-W*Q*FMath::Sin(A),FMath::Lerp(Y,Y1,U)+W*Q*FMath::Cos(A),
                      H-.62*FMath::Abs(Q),Q==0 ? Gold : Rim,76);
            });
        };
        for (double S : {-1.,1.})
        {
            Stroke(64,36*S,92,0,3.7,5.15);
            Stroke(-64,26*S,-46,0,2.6);
            for (int J=0;J<3;++J) Stroke(-8+J*9,52*S,-6+J*9,55*S,1.35,6.1);
        }
        if (Path==Way::Palace)
        {
            // Tapered bronze wedge over two lines of water.
            for (double S : {-1.,1.}) Stroke(30,14*S,-13,2*S,3.8);
            Stroke(29,-15,29,15,3.5);
            Stroke(17,-12,17,12,2.4);
            for (double X : {-20.,-30.})
                for (int J=-6;J<6;++J)
                    Stroke(X+3.*FMath::Sin(J*.92),J*4.,X+3.*FMath::Sin((J+1)*.92),(J+1)*4.,1.9);
        }
        else if (Path==Way::Gallery)
        {
            // Three rising curls echo the silks at the wind eye.
            for (int I=-1;I<=1;++I)
                G.Grid(16,2,[&](double U,double V){
                    const double Q=2.*V-1.;
                    Point(-27+U*54+I*5,I*17+7*FMath::Sin(Circle*U)+Q*(1.+3.*FMath::Sin(U*UE_DOUBLE_PI)),
                          6.-.71*FMath::Abs(Q),Q==0 ? Gold : Rim,76);
                });
        }
        else
        {
            for (int I=0;I<8;++I)
                G.Grid(8,2,[&](double U,double V){
                    const double A=I*Circle/8.,R=6.+30.*U;
                    const double W=(2.*V-1.)*(.35+5.*FMath::Sin(U*UE_DOUBLE_PI));
                    Point(R*FMath::Cos(A)-W*FMath::Sin(A),R*FMath::Sin(A)+W*FMath::Cos(A),
                          6.3-.17*FMath::Abs(W),V==.5 ? Gold : Rim,76);
                });
            Ring(.1,5.8,6.9,5.5,Gold,76);
        }
    }
    auto* Marks=NewObject<UProceduralMeshComponent>(this);
    Marks->SetupAttachment(RootComponent);
    Marks->SetAbsolute(true,true,true);
    Marks->SetWorldLocation(FVector::ZeroVector);
    Marks->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Marks->SetCanEverAffectNavigation(false);
    Marks->SetGenerateOverlapEvents(false);
    Marks->SetCastShadow(false);
    Marks->SetVisibility(false);
    Marks->SetMaterial(0,Finish);
    Marks->SetProcMeshSection(0,G.S);
    Marks->RegisterComponent();
    BridgeInlays=Marks;
    UE_LOG(LogTemp,Display,TEXT("JC_ZHIJIN seals=3 triangles=%d collision=%d"),
        G.S.ProcIndexBuffer.Num()/3,int(Marks->GetCollisionEnabled()));
}

// The original terrace owns the walking surface and collision. Extend the
// facing by a few centimetres, with mitred returns along the two long walls.
static void DressOfferingBase(WindEye::FWeave& G)
{
    FRandomStream Seed(85931);
    const FVector Centre(-4825.,0.,0.);
    struct FWall { FVector Out; double Depth,Start,End; bool JoinStart,JoinEnd; };
    const FWall Runs[]={
        {{ 1,0,0},1065.,-875.,-430.,true,false},
        {{ 1,0,0},1065., 430., 875.,false,true},
        {{0,-1,0}, 875.,-1065.,1065.,true,true},
        {{0, 1,0}, 875.,-1065.,1065.,true,true},
        {{-1,0,0},1065.,-875.,875.,true,true}
    };
    const double Zs[]={146.,181.,238.,296.,354.,405.};
    const int Counts[][5]={{3,3,2,3,3},{13,11,12,11,13},{10,11,9,10,11}};
    const FLinearColor Foot(.091f,.104f,.078f),Moss(.102f,.123f,.056f),Joint(.064f,.067f,.059f);
    int Blocks=0;
    for (int Side=0;Side<5;++Side)
    {
        const FWall& Run=Runs[Side];
        const FVector Across(Run.Out.Y,-Run.Out.X,0.);
        for (int Row=0;Row<5;++Row)
        {
            const int Count=Counts[Side<2 ? 0 : Side==4 ? 2 : 1][Row];
            const double Span=(Run.End-Run.Start)/Count;
            const double Rise=Zs[Row+1]-Zs[Row];
            double Left=Run.Start;
            for (int I=0;I<Count;++I)
            {
                ++Blocks;
                const double Right=I+1==Count ? Run.End : Run.Start+Span*(I+1+
                    (Row%2 ? -.19 : .14)+Seed.FRandRange(-.117f,.117f));
                const auto Tone=FMath::Lerp(FLinearColor(.193,.207,.194),FLinearColor(.288,.263,.219),
                    Seed.FRand())*Seed.FRandRange(.82f,1.06f);
                const double Protrusion=Seed.FRandRange(-.4f,.6f);
                const double Nick=Seed.FRandRange(0.f,2.2f);
                G.Grid(5,7,[&](double U,double V){
                    const int R=FMath::RoundToInt32(U*5.),K=FMath::RoundToInt32(V*7.);
                    const double Band[]={0.,1.9,Rise*.31,Rise*.72,Rise-2.1,Rise};
                    const double Bottom[]={1.,7.,8.4,8.1,4.,1.};
                    const double Body[]={1.,3.1,3.7,3.6,3.,1.};
                    const double Cap[]={1.,5.,9.2,10.8,10.6,8.};
                    const bool End=K==0 || K==7;
                    const bool Seam=End || R==0 || R==5;
                    const double Z=Zs[Row]+Band[R];
                    const double Course=(Row==0 ? Bottom : Row==4 ? Cap : Body)[R];
                    const double Projection=End ? (Row==4 && R>1 ? 7.6 : 1.) : Course+
                        (Seam ? 0. : Protrusion+Seed.FRandRange(-.21f,.21f));
                    const double Edge=K==1 || K==6 ? Nick : 0.;
                    const double Position=End ? FMath::Lerp(Left,Right,V) :
                        FMath::Lerp(Left+1.7+Edge,Right-1.7-Edge,(K-1)/5.);
                    const double Offset=K==0 && !I && Run.JoinStart ? -Projection :
                        K==7 && I+1==Count && Run.JoinEnd ? Projection : 0.;
                    const FVector P=Centre+Run.Out*(Run.Depth+Projection)+Across*(Position+Offset)+FVector(0.,0.,Z);
                    const double Tide=Z+8.*FMath::Sin(.027*Position)+3.*FMath::Sin(.113*Position);
                    const float Damp=float(1.-FMath::SmoothStep(150.,228.,Tide));
                    const float Growth=float(FMath::SmoothStep(.2,1.,FMath::Sin(.078*Position+.021*Z)));
                    const float Runoff=float(1.-FMath::SmoothStep(0.,27.,FMath::Min(Position-Left,Right-Position)));
                    auto C=FMath::Lerp(Tone,FMath::Lerp(Foot,Moss,.45f*Growth),Damp);
                    C*=float((Row==4 ? 1.18 : 1.)*(1.-.19*Runoff)*(R==1 ? .73 : R==4 ? 1.11 : 1.));
                    G.Put(P,FMath::Lerp(C,Joint,Seam ? .71f : 0.f),0,
                        {(Position+Offset)/44.,(Z+Row*77.)/44.});
                });
                Left=Right;
            }
        }
    }
#if !UE_BUILD_SHIPPING
    UE_LOG(LogTemp,Display,TEXT("JC_QITAI runs=5 courses=5 blocks=%d"),Blocks);
#endif
}

// The wind eye sits below and to the left of the landing. From the
// original entry camera the screen hides it. Tie the same colours to
// the inside of the southern post; leave the open bay clear.
// Keep the existing nine 40 cm treads and their collision. Close the
// visible underside from both banks and dress the eight exposed noses.
void ACourtRunner::InstallOfferingStair()
{
    using namespace WindEye;
    auto* Stone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuzhao/M_YuZhaoStone.M_YuZhaoStone"));
    if (!Stone || OfferingStair.IsValid()) return;
    FWeave G;
    FRandomStream Seed(9318);
    const FLinearColor Grey(.247,.246,.214),Warm(.317,.299,.252),Foot(.093,.114,.087),
        Mortar(.066,.069,.055),Lichen(.121,.148,.057);
    auto Ashlar=[&](){
        return FMath::Lerp(Grey,Warm,Seed.FRand())*Seed.FRandRange(.81f,1.09f);
    };
    constexpr double Start=-3760.;
    for (int S:{-1,1})
    {
        // Courses of varying length die into the diagonal edging. Each
        // outer face rolls back into the bed joint along all four edges.
        for (int I=0;I<5;++I)
        {
            const double Bottom=146.+I*47.;
            const int Blocks[]={4,3,3,2,1};
            // Only the end block is cut to the rake. All other joints
            // are upright and staggered like the masonry of the terrace.
            const double Cuts[][4]={{0.,68.,155.,231.},{0.,99.,165.,0.},
                                    {0.,53.,111.,0.},{0.,47.,0.,0.},{0.,0.,0.,0.}};
            for (int J=0;J<Blocks[I];++J)
            {
                const auto Tint=Ashlar();
                const double Shift=Seed.FRandRange(-.25f,.25f);
                G.Grid(6,8,[&](double U,double V){
                    const double T=S>0 ? V : 1.-V;
                    const bool Edge=U==0. || U==1. || T==0. || T==1.;
                    const double Z=Bottom+(U==0. || U==1. ? U*47. : 1.8+(6.*U-1.)*10.85);
                    const double Left=Start-2.+Cuts[I][J];
                    const double Right=Start-2.+(J+1==Blocks[I] ? (389.-Z)/.75 : Cuts[I][J+1]);
                    const double X=T==0. || T==1. ? FMath::Lerp(Left,Right,T) :
                        FMath::Lerp(Left+2.,Right-2.,(8.*T-1.)/6.);
                    const double Rise=Edge ? 0. : 1.37+Shift+Seed.FRandRange(-.21f,.27f);
                    const double Y=S*(426.5+Rise);
                    const float Stain=float(FMath::SmoothStep(146.,203.,Z+6.*FMath::Sin(.13*X)));
                    const auto Dry=FMath::Lerp(Foot,Tint,Stain);
                    G.Put({X,Y,Z},Edge ? FMath::Lerp(Dry,Mortar,.63f) : Dry,0,{X/34.,Z/34.});
                });
            }
        }
        // Three long sloping stones with a rounded crown and a drip mould.
        // The lower arris penetrates the side wall and the existing treads.
        constexpr double Span=344.;
        struct FProfile { double Width,Drop; float Light; };
        const FProfile Rim[]={{404.,54.,.43f},{404.,6.,.85f},{406.,2.,.99f},{410.,0.,1.09f},
            {425.,0.,1.03f},{430.,2.,.95f},{432.,5.,.91f},{432.,12.,.82f},
            {429.9,14.,.62f},{430.,16.,.83f},{431.,18.,.92f},{431.,41.,.77f},
            {429.,45.,.64f},{425.,48.,.52f},{421.,51.,.45f}};
        constexpr int Last=UE_ARRAY_COUNT(Rim)-1;
        for (int I=0;I<3;++I)
        {
            const auto C=Ashlar();
            G.Grid(16,Last,[&](double U,double V){
                const auto& K=Rim[FMath::RoundToInt((S>0 ? V : 1.-V)*Last)];
                const double Partial=U==0. || U==1. ? U : .018+.964*(16.*U-1.)/14.;
                const double Run=(I+Partial)*Span/3.;
                const double Joint=FMath::Max(0.,1.-FMath::Min(U,1.-U)*24.);
                const double Chip=Seed.FRandRange(0.f,.57f)+Joint*1.37;
                const FVector P(Start+Run,S*(K.Width-Chip*.62),426.-Run*.75-K.Drop-Chip);
                const auto Age=FMath::Lerp(C,Foot,float(.61*FMath::SmoothStep(252.,352.,Run)));
                G.Put(P,FMath::Lerp(Age*K.Light,Mortar,float(Joint*.74)),0,
                    {Run/32.,(K.Width+K.Drop)/44.});
            });
        }
        // Short square return at the foot, and the end against the terrace.
        for (int End:{0,1})
            G.Grid(3,4,[&](double U,double V){
                const double Run=End ? Span-.5 : .3;
                const double T=(End ? 1 : -1)==S ? U : 1.-U;
                const double Z=FMath::Lerp(380.,422.,V)-Run*.75;
                G.Put({Start+Run,S*(405.+25.*T),Z},End ? Foot : Grey,0,{T*.3,Z/45.});
            });
        // Damp broken joints at the stone foot, outside the line of travel.
        for (int I=0;I<23;++I)
        {
            const double X=Start+Seed.FRandRange(6.f,297.f);
            const double W=Seed.FRandRange(4.f,18.f),H=Seed.FRandRange(4.f,13.f);
            G.Grid(5,8,[&](double U,double V){
                const double T=S>0 ? V : 1.-V;
                const double D=FMath::Sin(T*UE_DOUBLE_PI)*Seed.FRandRange(.76f,1.18f);
                const auto P=FVector(X+(2.*T-1.)*W,S*(424.+(5.+D*7.)*(1.-U*U)),148.+H*U);
                G.Put(P,FMath::Lerp(Foot,Lichen,float(U*D)),0,{P.X/18.,P.Z/17.});
            });
        }
    }
    for (int I=0;I<8;++I)
    {
        const double X=Start+I*40.,Z=390.-30.*I;
        const int Blocks=I%2 ? 6 : 7;
        for (int J=0;J<Blocks;++J)
        {
            const auto C=Ashlar();
            G.Grid(8,12,[&](double U,double V){
                const double Split=V==0. || V==1. ? V : .012+.976*(12.*V-1.)/10.;
                const double Y=-412.+824.*(J+Split)/Blocks;
                const double Joint=V==0. || V==1. ? 1. : 0.;
                const double Wear=FMath::Exp(-Y*Y/32400.);
                const double Nick=Seed.FRandRange(.06f,.36f)+.41*Joint;
                struct FEdge { double Run,Height; float Light; };
                const FEdge Profile[]={{-.35,.92,.65f},{6.,1.14,.92f},{35.,1.08,1.f},
                    {39.,.89,1.12f},{40.57,-.36,.96f},{41.04,-2.5,.84f},
                    {40.75,-6.,.76f},{40.76,-26.,.7f},{40.56,-30.4,.48f}};
                const auto& K=Profile[FMath::RoundToInt(8.*U)];
                const auto P=FVector(X+K.Run-.49*Nick,Y,Z+K.Height-Nick*.47-Wear*.21);
                auto Color=C*(K.Light*float(.92+Wear*.12));
                if (J==0 || J==Blocks-1) Color=FMath::Lerp(Color,Foot,.24f);
                G.Put(P,FMath::Lerp(Color,Mortar,float(.76*Joint)),0,{(P.X-P.Z)/38.,Y/38.});
            });
        }
    }
#if !UE_BUILD_SHIPPING
    const int32 StepVertices=G.S.ProcVertexBuffer.Num();
#endif
    if (JinCiGarden::Variant().Qitai) DressOfferingBase(G);
    auto* View=NewObject<UProceduralMeshComponent>(this);
    View->SetupAttachment(RootComponent);
    View->SetAbsolute(true,true,true);
    View->SetWorldLocation(FVector::ZeroVector);
    View->SetMobility(EComponentMobility::Movable);
    View->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    View->SetCanEverAffectNavigation(false);
    View->SetGenerateOverlapEvents(false);
    View->SetAffectDistanceFieldLighting(false);
    View->SetMaterial(0,Stone);
    View->SetProcMeshSection(0,G.S);
    View->RegisterComponent();
    OfferingStair=View;
#if !UE_BUILD_SHIPPING
    int Bad=0;
    for (int32 I=0;I<G.S.ProcVertexBuffer.Num();++I)
    {
        const auto& V=G.S.ProcVertexBuffer[I];
        const auto& P=V.Position;
        const bool Outside=I<StepVertices ? P.X> -3415. || FMath::Abs(P.Y)>439. || P.Z>427. :
            P.X< -5902. || P.X> -3748. || FMath::Abs(P.Y)>887. || P.Z<146. || P.Z>405. ||
            (P.X> -3760. && FMath::Abs(P.Y)<430.);
        if (Outside || V.Normal.IsNearlyZero() || V.Normal.ContainsNaN() || P.ContainsNaN()) ++Bad;
    }
    UE_LOG(LogTemp,Display,TEXT("JC_CHENGJIE steps=8 walls=2 tris=%d east=%.2f invalid=%d collision=%d"),
        G.S.ProcIndexBuffer.Num()/3,G.S.SectionLocalBox.Max.X,Bad,int(View->GetCollisionEnabled()));
#endif
}

void ACourtRunner::InstallSilkGuide()
{
    using namespace WindEye;
    if (WindSigns.Num()!=2 || SilkGuide.IsValid()) return;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Qingdai/M_Qingdai.M_Qingdai"));
    if (!Finish) return;
    FWeave G;
    const FLinearColor Bronze(.27f,.119f,.036f),Rim(.73f,.406f,.099f),Jade(.035f,.28f,.235f);
    // Chased bands disappear into the openwork screen at each end.
    for (int32 I=-1;I<=1;++I)
        G.Grid(44,6,[&](double U,double V)
        {
            const double A=UE_DOUBLE_PI*(.52+.96*U);
            const double Radius=I ? 32.1+1.05*FMath::Sin(V*UE_DOUBLE_PI) : 31.65+.48*FMath::Cos(24.*A);
            G.Put(Rad(A)*Radius+Up*(I*7.+(V-.5)*(I?2.4:13.5)),I?Rim:Bronze,40,{U,V});
        });
    // Cast eight lobes around an inset stone and thread the cloth
    // through a vertical ring, just outside the bronze collar.
    const FVector Rosette(-64.,-12.,0.);
    const auto Face=[](double A){return FVector(0,FMath::Cos(A),FMath::Sin(A));};
    G.Grid(48,3,[&](double U,double V)
    {
        G.Put(FVector(-50.-15.*V,-12.,0.)+Face(U*Circle)*(10.8+2.2*V),Bronze,40,{U,V});
    });
    G.Grid(64,10,[&](double U,double V)
    {
        const double A=Circle*U,R=.22+V*(12.+1.6*FMath::Cos(8.*A));
        const auto P=Rosette+Face(A)*R-FVector(5.4+1.65*FMath::Sin(4.*V*UE_DOUBLE_PI)-5.7*V*V,0,0);
        G.Put(P,V<.35?Jade:V>.81?Bronze:Rim,40,{U,V});
    });
    G.Grid(40,8,[&](double U,double V)
    {
        const double A=Circle*U,B=Circle*V;
        const FVector Ring(0,FMath::Cos(A),FMath::Sin(A));
        G.Put(FVector(-71.,-12.,-9.)+Ring*(8.7+1.3*FMath::Cos(B))+FVector(1.3*FMath::Sin(B),0,0),
              Rim,40,{U,V});
    });
    G.Grid(24,6,[&](double U,double V)
    {
        const double A=U*Circle;
        G.Put(FVector(-71.,-7.-10.*V,-18.)+FVector(FMath::Cos(A),0,FMath::Sin(A))*
              (3.15+.5*FMath::Cos(Circle*V*3.)),Rim,40,{U,V});
    });
    for (int32 I=0;I<3;++I)
    {
        const double Bias=1.-I;
        const double Span=I==0?133.:I==1?142.:114.;
        const double Width=I==0?9.5:I==1?4.5:7.;
        const FLinearColor Dye=I==0?FLinearColor(.022f,.49f,.455f):I==1?
            FLinearColor(.88f,.51f,.12f):FLinearColor(.025f,.313f,.346f);
        G.Grid(56,8,[&](double U,double V)
        {
            const double W=V*2.-1.;
            const double Roll=.66*FMath::Sin(12.*U+I*.9)+Bias*.46+.18*FMath::Sin(17.*U+2.*W);
            const double Sweep=1.-FMath::Exp(-6.*U);
            const double Length=Span*U+(FMath::Abs(W)-1.)*10.*FMath::Pow(U,14.);
            const double Edge=Width*W*(.14+.86*Sweep);
            const double Fold=U*(7.*FMath::Sin(11.*U+.47*I)+2.3*W*W);
            const double X=-71.-20.*Sweep+Fold+Edge*FMath::Sin(Roll)+Bias*7.*U;
            const double Y=-12.-3.*Bias-Length;
            const double Z=-18.-23.*Sweep+Bias*(22.*Sweep+10.*U)+7.*FMath::Sin(U*8.5)
                -14.*U*U+Edge*FMath::Cos(Roll);
            const float Shade=.85f+.13f*float(FMath::Cos(10.*U+I*.7+W))+.06f*float(FMath::Sin(W*6.+U*4.));
            G.Put({X,Y,Z},Dye*Shade,205,{U,V},{I*.57,1.-.095*I});
        });
    }
    G.S.SectionLocalBox+=FVector(-124,-211,-122);
    G.S.SectionLocalBox+=FVector(8,41,34);
    auto* Sign=NewObject<UProceduralMeshComponent>(this);
    Sign->SetupAttachment(RootComponent);
    Sign->SetAbsolute(true,true,true);
    Sign->SetWorldLocation({-3890,-307,694});
    Sign->SetMobility(EComponentMobility::Movable);
    Sign->SetVisibility(false);
    Sign->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Sign->SetCanEverAffectNavigation(false);
    Sign->SetGenerateOverlapEvents(false);
    Sign->SetReceivesDecals(false);
    Sign->SetAffectDistanceFieldLighting(false);
    Sign->SetCastShadow(false);
    Sign->SetMaterial(0,Finish);
    Sign->SetProcMeshSection(0,G.S);
    Sign->RegisterComponent();
    SilkGuide=Sign;
    UE_LOG(LogTemp,Display,TEXT("JC_QINGDAI tails=3 triangles=%d collision=%d material=%s"),
           G.S.ProcIndexBuffer.Num()/3,int(Sign->GetCollisionEnabled()),*Finish->GetName());
}

// Bronze shoes on the ends of the two timber spans. The original deck
// supplies the wood and all collision. Leave the full jump visible.
void ACourtRunner::InstallJumpTrim()
{
    using namespace WindEye;
    auto* Brass=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Brass || WindSigns.Num()!=2) return;
    FWeave G;
    FRandomStream R(218771);
    const FLinearColor Iron(.037,.047,.039),Aged(.064,.155,.124),Edge(.57,.29,.082),
        Sun(.89,.53,.17),Jade(.055,.425,.35),Bark(.043,.017,.007);
    auto Put=[&](double X,double Y,double Z,FLinearColor C,uint8 K)
    {
        G.Put({X,Y-3500.,Z},C,K,{X/94.,Y/94.});
    };
    // A tapered raised ridge, darkened where the two sides meet the wood.
    auto Ridge=[&](double X,double Y,double A,double B,double W,double Z,double H,FLinearColor C,uint8 K)
    {
        const double L=FMath::Sqrt(A*A+B*B);
        G.Grid(2,4,[&](double U,double V){
            const double Q=2.*V-1.,D=Q*W*(1.-.55*U);
            const float F=1.-.71*FMath::Square(Q);
            Put(X+U*A-D*B/L,Y+U*B+D*A/L,Z+H*F,C*F,K);
        });
    };
    auto Stud=[&](double X,double Y,double Z,double S)
    {
        G.Grid(4,10,[&](double U,double V){
            const double Radius=S*(.035+.965*U);
            Put(X+Radius*FMath::Cos(Circle*V),Y+Radius*FMath::Sin(Circle*V),
                Z+S*(.53-.52*U*U),U>.8 ? Iron : U>.55 ? Edge : Sun,76);
        });
    };
    for (int Side : {-1,1})
    {
        const double End=Side<0 ? -2210. : -1915.;
        const double X=Side<0 ? -2250. : -1870.;
        // Crown, recessed channel, a worn rim and an apron turning over
        // the vertical beam. Vertices on successive panels have distinct patina.
        for (int Panel=0;Panel<10;++Panel)
        {
            const double Y=-340.+Panel*68.;
            const float Age=.73f+.27f*R.FRand();
            G.Grid(12,4,[&](double U,double V){
                const double T=2.*U-1.,D=FMath::Abs(T);
                const float F=Age*((V==0. || V==1.)?.47f:1.f);
                Put(X+30.*T,Y+.21+67.58*V,905.32+1.12*(1.-D)+.76*(D>.75),
                    (D>.95 ? Iron : D>.75 ? Edge : D>.24 ? Aged : Iron)*F,38);
            });
            for (int J : {-1,1}) Stud(X+J*14.,Y+9.,906.1,3.3);
            for (int J : {-1,1})
                Ridge(X-10.,Y+34.,20.,J*12.,2.6,906.4,.62,Edge,76);
            if (Panel%3!=0) continue;
            for (int J=0;J<3;++J)
            {
                const double Zs[]={816.,864.,899.,906.};
                const double Ds[]={10.1,12.8,13.1,9.};
                G.Grid(1,6,[&](double U,double V){
                    const double D=FMath::Lerp(Ds[J],Ds[J+1],U);
                    Put(End-Side*D,Y+34.+Side*(V-.5)*34.,FMath::Lerp(Zs[J],Zs[J+1],U),
                        (V<.2 || V>.8 ? Edge : Aged)*Age,38);
                });
            }
            Ridge(End+Side*18.,Y+34.,Side*106.,0,10.,904.,1.55,Aged,38);
            Stud(End+Side*102.,Y+34.,905.2,4.);
        }
    }
    // Swept, mirrored pinions at the actual takeoff window. A smaller fan
    // marks the far lip. The feather taper follows the wind-eye streamers.
    for (int Set=0;Set<3;++Set)
    {
        const double X=Set==2 ? -1760. : -2430.+Set*85.;
        for (int J : {-1,1})
        {
            for (int K=0;K<3;++K)
            {
                const double L=Set==2 ? 58. : 95.;
                G.Grid(10,4,[&](double U,double V){
                    const double Q=V*2.-1.,W=.55+10.*FMath::Sin(UE_DOUBLE_PI*U);
                    const double DX=K*17.+.51*U*L+10.*U*(1.-U);
                    Put(X+32.-DX+J*Q*W,J*(4.+L*U+K*6.)+Q*W*.54,
                        904.+1.6*(1.-Q*Q)+.48*FMath::Sin(UE_DOUBLE_PI*U),
                        V==0. || V==1. ? Iron : V==.5 ? (K ? Edge : Jade) : Aged,
                        V==.5 && !K ? 112 : 38);
                });
            }
        }
        Stud(X+24.,0,904.,5.);
    }
    // Split fibres, nail heads and curled ginkgo leaves gather near the
    // side strips. No transparent planes, moving parts or collision proxies.
    int Leaves=0;
    for (int Span=0;Span<2;++Span)
    {
        const double Length=Span ? 1590. : 640., Start=Span ? -1915. : -2850.;
        const int Boards=Span ? 34 : 14;
        for (int I=0;I<Boards;++I)
        {
            const double X=Start+(I+.5)*Length/Boards;
            if (X> -2320. && X< -1805.) continue;
            for (int J : {-1,1})
            {
                const double Y=J*(266.+R.FRand()*8.);
                Stud(X,Y,903.55,2.05);
                const double DX=R.FRand()*28.-14.;
                Ridge(X+DX,Y,-DX*.44,-J*(12.+46.*R.FRand()),.24+R.FRand()*.65,903.64,.05,Bark,0);
                if (R.FRand()>.29) continue;
                const int Count=R.RandRange(2,5);
                for (int N=0;N<Count;++N)
                {
                    const double A=R.FRand()*Circle,S=7.+R.FRand()*7.;
                    const double CX=X+R.FRand()*32.-16.,CY=J*(253.-R.FRand()*42.);
                    const auto Dye=FLinearColor::LerpUsingHSV(FLinearColor(.24,.069,.012),Sun,R.FRand());
                    G.Grid(4,12,[&](double U,double V){
                        const double Q=2.*V-1.,Arc=A+1.03*Q;
                        const double D=S*(.035+U*(.84+.14*FMath::Cos(5.*Q)-.22*(V==.5)));
                        const float Vein=.72f+.16f*FMath::Cos(12.*UE_DOUBLE_PI*V)+.1f*U;
                        Put(CX+D*FMath::Cos(Arc),CY+D*FMath::Sin(Arc),
                            903.74+U*S*(.034+.26*Q*Q+.046*FMath::Cos(6.*UE_DOUBLE_PI*V))+.16*N,
                            Dye*Vein,0);
                    });
                    Ridge(CX,CY,-.55*S*FMath::Cos(A),-.55*S*FMath::Sin(A),.28,903.72,.12,Dye,0);
                    ++Leaves;
                }
            }
        }
    }
    auto* Trim=NewObject<UProceduralMeshComponent>(this);
    Trim->SetupAttachment(RootComponent);
    Trim->SetAbsolute(true,true,true);
    Trim->SetWorldLocation(FVector::ZeroVector);
    Trim->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Trim->SetCanEverAffectNavigation(false);
    Trim->SetGenerateOverlapEvents(false);
    Trim->SetCastShadow(false);
    Trim->SetCullDistance(4100.f);
    Trim->SetMaterial(0,Brass);
    Trim->SetProcMeshSection(0,G.S);
    Trim->RegisterComponent();
    JumpTrim=Trim;
    UE_LOG(LogTemp,Display,TEXT("JC_GUOSUN material=%s leaves=%d tris=%d collision=%d"),
        *Brass->GetName(),Leaves,G.S.ProcIndexBuffer.Num()/3,int(Trim->GetCollisionEnabled()));

    if (!JinCiGarden::Variant().Wangshui) return;
    auto* Timber=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Detail/Materials/M_Carved.M_Carved"));
    if (!Timber) return;
    // Keep the jump markers' original bounds and cull distance unchanged.
    FWeave Metal,Wood;
    BuildSouthLanding(Metal,Wood);
    const bool EdgeOn=JinCiGarden::Variant().Liangkou;
#if !UE_BUILD_SHIPPING
    const int32 LandingWood=Wood.S.ProcIndexBuffer.Num()/3,LandingMetal=Metal.S.ProcIndexBuffer.Num()/3;
    const int32 WoodStart=Wood.S.ProcVertexBuffer.Num(),MetalStart=Metal.S.ProcVertexBuffer.Num();
#endif
    if (EdgeOn) BuildLandingEdge(Metal,Wood);
    auto* Deck=NewObject<UProceduralMeshComponent>(this);
    Deck->SetupAttachment(RootComponent);
    Deck->SetAbsolute(true,true,true);
    Deck->SetWorldLocation(FVector::ZeroVector);
    Deck->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Deck->SetCanEverAffectNavigation(false);
    Deck->SetGenerateOverlapEvents(false);
    Deck->SetCastShadow(true);
    Deck->SetCullDistance(7200.f);
    Deck->SetMaterial(0,Timber);
    Deck->SetMaterial(1,Brass);
    Deck->SetProcMeshSection(0,Wood.S);
    Deck->SetProcMeshSection(1,Metal.S);
    Deck->RegisterComponent();
#if !UE_BUILD_SHIPPING
    int32 Invalid=0,OutsideEdge=0;
    for (const auto* Section : {&Wood.S,&Metal.S})
    {
        const auto& V=Section->ProcVertexBuffer;
        const auto& Indices=Section->ProcIndexBuffer;
        for (const auto& Vertex:V)
        {
            const FVector P=Vertex.Position;
            Invalid+=P.ContainsNaN() || !Vertex.Normal.IsNormalized() || Vertex.UV0.ContainsNaN() ||
                P.Z<500. || P.Z>906. || P.X< -3790. || P.X> (EdgeOn ? -2787. : -2810.) || P.Y< -3750. || P.Y> -1880.;
            if (&Vertex-V.GetData()>=(Section==&Wood.S ? WoodStart : MetalStart))
                OutsideEdge+=P.X< -2896. || P.X> -2787. || P.Y< -3139. || P.Y> -1943. ||
                    P.Z<737. || P.Z>906. || !Vertex.Tangent.TangentX.IsNormalized();
        }
        for (int32 I=0;I<Indices.Num();I+=3)
        {
            const auto A=V[Indices[I]].Position;
            Invalid+=FVector::CrossProduct(V[Indices[I+1]].Position-A,V[Indices[I+2]].Position-A).SizeSquared()<1.e-10;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("JC_WANGSHUI beams=6 boards=80 wood=%d metal=%d sections=%d invalid=%d collision=%d"),
        LandingWood,LandingMetal,Deck->GetNumSections(),Invalid,int(Deck->GetCollisionEnabled()));
    if (EdgeOn)
        UE_LOG(LogTemp,Display,TEXT("JC_LIANGKOU tenons=3 wood=%d metal=%d outside=%d invalid=%d sections=%d collision=%d cast=%d"),
            Wood.S.ProcIndexBuffer.Num()/3-LandingWood,Metal.S.ProcIndexBuffer.Num()/3-LandingMetal,
            OutsideEdge,Invalid,Deck->GetNumSections(),int(Deck->GetCollisionEnabled()),int(Deck->CastShadow));
#endif
}

// The retractable high-water crossing is distinct from the stone bridge
// below. Keep the map's slab, both edge colliders and their original shadows.
void ACourtRunner::InstallCrossTimber()
{
    using namespace WindEye;
    TArray<UStaticMeshComponent*> Stripes;
    int Slabs=0;
    for (auto Ref:Linked)
    {
        auto* Actor=Cast<AStaticMeshActor>(Ref.Get());
        if (!Actor || !Actor->ActorHasTag(TEXT("Crosswalk"))) continue;
        auto* Part=Actor->GetStaticMeshComponent();
        const auto P=Actor->GetActorLocation(),S=Actor->GetActorScale3D();
        if (!Part || !Part->GetStaticMesh() || Part->GetStaticMesh()->GetName()!=TEXT("Cube") ||
            !Actor->GetActorRotation().IsNearlyZero()) return;
        if (P.Equals({300.,0.,867.5},.1) && S.Equals({5.1,60.,.65},.001)) ++Slabs;
        else if (FMath::Abs(FMath::Abs(P.X-300.)-240.)<.1 && FMath::Abs(P.Y)<.1 &&
            FMath::Abs(P.Z-900.)<.1 && S.Equals({.2,60.,.18},.001)) Stripes.Add(Part);
    }
    if (Slabs!=1 || Stripes.Num()!=2) return;
    auto* Timber=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Detail/Materials/M_Carved.M_Carved"));
    auto* Metal=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Timber || !Metal) return;
    FWeave Boards,Copper;
    FRandomStream R(220680);
    const FLinearColor Oak(.243,.098,.046),Lacquer(.173,.042,.019),Shade(.039,.021,.012),
        Bronze(.315,.149,.048),Rim(.69,.398,.125),Moss(.061,.139,.118),Jade(.048,.32,.252);
    auto Plate=[&](FVector P,FLinearColor C,uint8 Kind=38){
        Copper.Put(P,C,Kind,{(P.X+P.Z*.4)/87.,(P.Y-P.Z*.67)/87.});
    };
    auto Pin=[&](double X,double Y,double Z,double Size){
        Copper.Grid(3,8,[&](double U,double V){
            const double D=Size*(.04+.96*U);
            Plate({X+D*FMath::Cos(Circle*V),Y+D*FMath::Sin(Circle*V),Z+Size*(.41-.47*U*U)},
                U>.9 ? Shade : U>.5 ? Bronze : Rim,76);
        });
    };
    // Timber has longitudinal fibres in V. Offset each board independently
    // and let the traffic polish the centre, leaving dirt along both edges.
    for (int I=0;I<120;++I)
    {
        const double Y=-2975.+I*50.,Seed=R.FRand(),Knot=R.FRand(),H=1.56+.58*R.FRand();
        const float Age=.73f+.34f*R.FRand();
        Boards.Grid(6,4,[&](double U,double V){
            const double X=300.+(U-.5)*508.;
            const double D=V==0 ? -24.77 : V==1 ? 24.77 : (V-.5)*92.;
            const double Edge=FMath::Abs(2.*U-1.);
            const bool Seam=V==0 || V==1;
            const double Top=Seam ? 900.06 : 900.+H+.25*FMath::Cos(Seed*10.+U*5.+V);
            const float Wear=1.08f-.41f*Edge*Edge+.055f*FMath::Sin(X*.05+D*.4);
            Boards.Put({X,Y+D,Top},Seam ? Shade : Oak*(Age*Wear),255,{Seed-D/145.,Knot+X/282.});
        });
        for (int J : {-1,1})
        {
            const double X=300.+J*(211.+R.FRand()*5.);
            Pin(X,Y,902.25,2.24);
            if (R.FRand()<.52)
            {
                const double L=34.+59.*R.FRand(),Split=6.*R.FRand()-3.;
                Copper.Grid(3,2,[&](double U,double V){
                    Plate({X-J*U*L,Y+Split*U+1.3*FMath::Sin(6.*U)+J*(.5-V)*(1.76-1.7*U),902.54},
                        Shade,0);
                });
            }
        }
    }
    // Low edge beams, no waist-high false rail. Each six metre length is
    // scarfed under a wrap. The old bright long yellow guides are hidden last.
    for (int J : {-1,1})
    {
        const double Axis=300.+240.*J;
        for (int I=0;I<10;++I)
        {
            const double Base=-3000.+I*600.;
            const float Age=.85f+.22f*R.FRand();
            Boards.Grid(6,3,[&](double U,double V){
                const double Xs[]={-14.,-14.,-11.,0.,11.,14.,14.};
                const double Zs[]={898.,910.,913.,913.6,913.,910.,898.};
                const int K=FMath::RoundToInt(U*6.);
                Boards.Put({Axis+Xs[K],Base+.4+599.2*V,Zs[K]},Lacquer*(Age*(K==3 ? 1.42f : K%6 ? 1.f : .48f)),
                    255,{U*.29+I*.33,V*2.17});
            });
            for (int L : {-1,1})
                Copper.Grid(2,1,[&](double U,double V){
                    Plate({Axis+L*9.+(U-.5)*2.35,Base+.5+599.*V,913.55+.52*FMath::Sin(UE_DOUBLE_PI*U)},
                        U==.5 ? Rim : Bronze,76);
                });
            for (int K=0;K<3;++K)
            {
                const double Y=Base+200.*K+(I==0 && K==0 ? 19. : 0.);
                const double W=K ? 7.5 : 18.;
                Copper.Grid(6,4,[&](double U,double V){
                    const double Xs[]={-15.,-15.,-12.,0.,12.,15.,15.};
                    const double Zs[]={901.,911.,914.8,915.2,914.8,911.,901.};
                    const int N=FMath::RoundToInt(U*6.);
                    Plate({Axis+Xs[N],Y+(2.*V-1.)*W,Zs[N]},V==0 || V==1 ? Rim : Moss);
                });
                Pin(Axis,Y,915.15,K ? 3. : 4.8);
            }
            // The return of each cast bracket laps the side of the bearer.
            Copper.Grid(4,4,[&](double U,double V){
                const double Z=833.+70.*U,W=16.+14.*U;
                Plate({300.+J*(255.6+1.6*FMath::Sin(UE_DOUBLE_PI*U)),Base+300.+J*(1.-2.*V)*W,Z},
                    V==0 || V==1 || U==1 ? Rim : Bronze);
            });
        }
    }
    // The whitebox slab overlaps the pavilions by 80 cm. Cover both
    // intersections with a shallow saddle that belongs to the moving deck.
    if (JinCiGarden::Variant().Luochao)
        for (int Dir:{-1,1})
        {
            Copper.Grid(24,8,[&](double U,double V){
                const double X=300.+Dir*(U-.5)*453.;
                const double Y=Dir*(2896.+V*110.);
                const double Z=902.62+1.15*FMath::Sin(V*UE_DOUBLE_PI);
                Plate({X,Y,Z},V==.125 || V==.875 ? Rim : V==.5 ? Moss : Bronze,76);
            });
            for (int Side:{-1,1})
                Copper.Grid(4,6,[&](double U,double V){
                    const double X=V*2.-1.;
                    const double H=12.1-3.2*X*X;
                    Plate({300.+Side*240.+Dir*X*14.2,Dir*(3000.+.87*FMath::Sin(UE_DOUBLE_PI*U)),
                        901.8+U*H},U==1. || V==.5 ? Rim : Bronze,76);
                });
            for (int J=-3;J<=3;++J)
                for (int End:{-1,1}) Pin(300.+J*66.,Dir*(2951.+End*28.),903.55,4.1);
        }
    // Projecting transverse ties with paired finials. A bell hangs clear
    // of the fascia at each ten metre joint, visible from the lower bank.
    for (int I=-2;I<=2;++I)
    {
        const double Y=I*1000.;
        Boards.Grid(1,4,[&](double U,double V){
            const int K=FMath::RoundToInt(V*4);
            const double Dy[]={-17.,-17.,17.,17.,-17.},Z[]={805.,845.,845.,805.,805.};
            Boards.Put({-5.+610.*U,Y+Dy[K],Z[K]},Lacquer,255,{V,U*2.55});
        });
        for (int J : {-1,1})
        {
            const double X=300.+J*283.;
            Copper.Grid(1,1,[&](double U,double V){
                Plate({300.+J*305.2,Y+J*(U-.5)*34.,805.+40.*V},Bronze);
            });
            Copper.Grid(12,12,[&](double U,double V){
                const double Z[]={747.,750.,751.,756.,758.,761.,764.,783.,790.,794.,795.,802.,807.};
                const double Radius[]={.2,4.,4.,2.,14.,15.,12.,9.,6.,2.,3.,2.,2.};
                const int K=FMath::RoundToInt(U*12.);
                const double A=-Circle*V;
                const auto Dye=K==5 || K==8 || K==1 ? Rim : K==4 || K>9 ? Shade : Moss;
                Plate({X+FMath::Cos(A)*Radius[K],Y+FMath::Sin(A)*Radius[K],Z[K]},Dye);
            });
            // Paired feathers point towards the bell tower without covering
            // the central travel line. The middle pair holds a jade spine.
            for (int L=0;L<3;++L)
                Copper.Grid(8,4,[&](double U,double V){
                    const double Q=2.*V-1.,W=.7+7.*FMath::Sin(UE_DOUBLE_PI*U);
                    Plate({300.+J*(195.-U*82.)-Q*W,Y-47.+U*78.+L*19.-J*Q*W,
                        902.65+(1.-Q*Q)*1.38},V==0 || V==1 ? Shade : V==.5 ? (L==1 ? Jade : Rim) : Moss,
                        L==1 && V==.5 ? 112 : 38);
                });
        }
    }
    auto* Skin=NewObject<UProceduralMeshComponent>(this);
    Skin->SetupAttachment(RootComponent);
    Skin->SetAbsolute(true,true,true);
    Skin->SetWorldLocation(FVector::ZeroVector);
    Skin->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Skin->SetCanEverAffectNavigation(false);
    Skin->SetGenerateOverlapEvents(false);
    Skin->SetCastShadow(false);
    Skin->SetVisibility(false);
    Skin->SetMaterial(0,Timber);
    Skin->SetMaterial(1,Metal);
    Skin->SetProcMeshSection(0,Boards.S);
    Skin->SetProcMeshSection(1,Copper.S);
    Skin->RegisterComponent();
    if (!Skin->IsRegistered()) return;
    CrossTimber=Skin;
    for (auto* Part:Stripes) Part->SetVisibility(false);
    UE_LOG(LogTemp,Display,TEXT("JC_MINGLIANG boards=120 bells=10 tris=%d timber=%s bronze=%s collision=%d"),
        (Boards.S.ProcIndexBuffer.Num()+Copper.S.ProcIndexBuffer.Num())/3,
        *Timber->GetName(),*Metal->GetName(),int(Skin->GetCollisionEnabled()));
}

// The level's original 136 cm square bases still own all collision.
// Dress their exposed faces without replacing the structural posts.
static void FitSouthPlinths(UProceduralMeshComponent& Fixed)
{
    using namespace WindEye;
    auto* Stone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Detail/Materials/M_Limestone.M_Limestone"));
    if (!Stone) return;
    FWeave Rock;
    const FLinearColor Ash(.27f,.259f,.22f),Edge(.39f,.375f,.32f),Wet(.155f,.157f,.131f),
        Lichen(.117f,.147f,.072f),Joint(.09f,.083f,.065f);
    struct FCourse { double Z,R; FLinearColor Dye; };
    // Chamfered shoe, recessed waist and a narrow weathered lip.
    const FCourse Square[]={{148.,73.,Wet},{155.,73.,Wet},{159.,71.,Ash},{161.,69.,Edge},
        {162.,68.8,Joint},{165.,68.9,Wet},{168.,69.6,Ash},{188.,69.6,Ash},
        {191.,68.9,Wet},{193.,68.9,Joint},{194.,71.7,Ash},{198.,71.7,Edge},
        {201.5,68.8,Ash}};
    const FCourse Drum[]={{201.,56.,Joint},{204.,57.,Wet},{206.,57.,Edge},{208.,54.,Ash},
        {209.,51.,Joint},{211.,51.,Wet},{213.,52.,Ash},{217.,53.,Ash},{221.,52.,Ash},
        {224.,50.,Ash},{225.,47.,Wet},{226.,47.,Joint},{228.,48.,Edge},{230.,47.,Ash},
        {231.,44.,Wet},{231.4,41.,Joint}};
    constexpr int Foot=UE_ARRAY_COUNT(Square)-1,Head=UE_ARRAY_COUNT(Drum)-1;
    for (double X:{-2950.,-2380.,-1580.,-780.,1350.,2110.,2820.})
    {
        const FVector O(X,-3500.,0.);
        const double Phase=X*.057;
        // Share the wear field across courses. Close the UV seam with
        // integer angular frequencies, including the 12 shallow flutes.
        for (int Face=0;Face<4;++Face)
        {
            const FVector N=Rad(Face*Circle/4.),T=Rad((Face+1)*Circle/4.);
            Rock.Grid(Foot,12,[&](double U,double V)
            {
                const auto& C=Square[FMath::RoundToInt(U*Foot)];
                const double A=(Face+.5-V)*Circle/4.;
                const double Scar=FMath::Max(0.,FMath::Sin(13.*A+Phase)-.62);
                const float Moss=FMath::Clamp(float(.45+.58*FMath::Cos(5.*A+Phase)+
                    .26*FMath::Sin(A*17.)-.031*(C.Z-153.)),0.f,.78f);
                const double R=C.R-Scar;
                const auto Dye=FMath::Lerp(C.Dye,Lichen,Moss);
                Rock.Put(O+(N+T*(1.-2.*V))*R+Up*(C.Z-.62*Scar),Dye,255,
                    {V*1.24+Phase,C.Z/116.});
            });
            // Split at the arris. A vertical UV projection squeezes the
            // entire ledge into a half-centimetre strip of limestone.
            Rock.Grid(1,12,[&](double U,double V)
            {
                const double A=(Face+.5-V)*Circle/4.;
                const double Scar=FMath::Max(0.,FMath::Sin(13.*A+Phase)-.62);
                const FVector Side=N+T*(1.-2.*V);
                const auto Offset=U==1. ? Rad(A)*(56.-Scar) : Side*(Square[Foot].R-Scar);
                const double Z=U==1. ? 202. : Square[Foot].Z;
                Rock.Put(O+Offset+Up*(Z-.62*Scar),Ash,255,
                    {(X+Offset.X)/116.,Offset.Y/116.});
            });
        }
        Rock.Grid(Head,72,[&](double U,double V)
        {
            const auto& C=Drum[FMath::RoundToInt(U*Head)];
            const double A=-V*Circle;
            const double Rib=.5+.5*FMath::Cos(12.*A);
            const double Relief=FMath::Clamp(1.-FMath::Abs(C.Z-217.)/7.,0.,1.);
            const double Cut=FMath::Max(0.,FMath::Cos(A*19.+Phase)-.82);
            const double R=C.R+2.1*Rib*Relief-Cut*2.;
            const auto Dye=C.Dye*float(1.-.3*Relief*(1.-Rib)-.56*Cut);
            Rock.Put(O+Rad(A)*R+Up*(C.Z-Cut),Dye,255,{V*2.81+Phase,C.Z/116.});
        });
    }
    Fixed.SetMaterial(1,Stone);
    Fixed.SetProcMeshSection(1,Rock.S);
#if !UE_BUILD_SHIPPING
    int Bad=0;
    for (const auto& V:Rock.S.ProcVertexBuffer)
    {
        const auto& P=V.Position;
        if (P.ContainsNaN() || !V.Normal.IsNormalized() || FMath::Abs(P.Y+3500.)>73.1 ||
            P.Z<147. || P.Z>232. || (P.X> -700. && P.X<1270.)) ++Bad;
    }
    UE_LOG(LogTemp,Display,TEXT("JC_SHIGU feet=7 triangles=%d invalid=%d collision=%d"),
        Rock.S.ProcIndexBuffer.Num()/3,Bad,int(Fixed.GetCollisionEnabled()));
#endif
}

// Fixed east walk of the north pavilion. Its original struts run from the
// post at Z=551 to Y +/-267 at Z=791. Keep clear of the retractable deck.
void ACourtRunner::InstallTuoliang()
{
    using namespace WindEye;
    auto* Timber=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Detail/Materials/M_Carved.M_Carved"));
    auto* Metal=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Timber || !Metal || !CrossTimber.IsValid() || SideTimber.IsValid()) return;

    FWeave Wood,Iron;
    const FLinearColor Red(.241,.061,.024),Oak(.24,.104,.044),Dark(.079,.029,.014),
        Patina(.043,.096,.081),Brass(.49,.236,.069);
    FRandomStream Wear(326175);
    // Eight flat-shaded sides. Long grain follows V even on the diagonal braces.
    auto CutBeam=[&](FWeave& Mesh,FVector A,FVector B,double W,double H,FLinearColor Dye)
    {
        const auto Along=(B-A).GetSafeNormal();
        const auto Side=FVector::CrossProduct(Up,Along).GetSafeNormal();
        const auto Rise=FVector::CrossProduct(Along,Side);
        const double X=W*.5,Y=H*.5,C=FMath::Min(W,H)*.075;
        const FVector2D Cut[]={{X,-Y+C},{X,Y-C},{X-C,Y},{-X+C,Y},
            {-X,Y-C},{-X,-Y+C},{-X+C,-Y},{X-C,-Y}};
        const double Offset=Wear.FRand()*4.,Length=(B-A).Size();
        const float Age=Wear.FRandRange(.86f,1.07f);
        for (int J=0;J<8;++J)
        {
            const auto P=Cut[J],Q=Cut[(J+1)%8];
            Mesh.Grid(1,4,[&](double U,double V){
                const auto Point=P+(Q-P)*U;
                const float Shading=(J==6 ? .55f : J%2 ? 1.23f : .93f)*(V==0 || V==1 ? .72f : 1.f);
                Mesh.Put(A+(B-A)*V+Side*Point.X+Rise*Point.Y,Dye*(Age*Shading),255,
                    {Offset+U*(Q-P).Size()/121.,Offset+Length*V/282.});
            });
            for (int End:{-1,1})
            {
                const auto Normal=Along*End;
                const int First=Mesh.Put(End<0 ? A : B,Dark,255,{Offset,Offset});
                for (auto T:{End<0 ? Q : P,End<0 ? P : Q})
                    Mesh.Put((End<0 ? A : B)+T.X*Side+T.Y*Rise,Oak*(Age*.67f),255,
                        {Offset+T.X/91.,Offset+T.Y/91.});
                for (int K=0;K<3;++K)
                {
                    auto& Vertex=Mesh.S.ProcVertexBuffer[First+K];
                    Vertex.Normal=Normal;
                    Vertex.Tangent.TangentX=Side;
                }
                for (int K:{0,2,1}) Mesh.S.ProcIndexBuffer.Add(First+K);
            }
        }
    };
    auto Beam=[&](FVector A,FVector B,double W,double H,FLinearColor Dye)
    {
        CutBeam(Wood,A,B,W,H,Dye);
    };
    for (int S:{-1,1})
    {
        const double Y=3500.+S*298.;
        Beam({-2910.,Y,699.},{-353.,Y,699.},46.,57.,Red);
        Beam({-2910.,Y+S*23.,711.},{-353.,Y+S*23.,711.},7.,8.,Oak);
    }
    for (double X:{-2380.,-1580.,-780.})
    {
        Beam({X,3136.,752.},{X,3864.,752.},61.,59.,Red);
        for (int S:{-1,1})
        {
            const double Y=3500.+S*298.;
            // A stepped bearing over the girder, supported from the post on both sides.
            Beam({X-91.,Y,741.},{X+91.,Y,741.},64.,29.,Dark);
            Beam({X-67.,Y,768.},{X+67.,Y,768.},81.,28.,Oak);
            for (int D:{-1,1})
                Beam({X+D*15.,3500.+S*16.,511.},{X+D*176.,Y,695.},25.,29.,Oak);
            // Recessed patinated straps with a clipped foot and two turned studs.
            const auto Face=FVector(X,3500.+S*364.,752.);
            const FVector Out(0.,S,0.),Right(-S,0.,0.);
            Iron.Grid(4,6,[&](double U,double V){
                const double H=V*50.-25.;
                const double W=V<.2 ? 14.+V*53. : 24.;
                Iron.Put(Face+Right*((2.*U-1.)*W)+Up*H+Out*(U==0 || U==1 ? .15 : 1.),
                    V==0 || V==1 ? Brass : Patina,38,{U,V});
            });
            // Low, dished flower on the strap. The vein catches grazing light.
            for (int Petal=0;Petal<6;++Petal)
                Iron.Grid(5,2,[&](double U,double V){
                    const double Bow=FMath::Sin(UE_DOUBLE_PI*U);
                    const double A=Circle*Petal/6.+(2.*V-1.)*(.05+.37*Bow);
                    const auto P=Face+Right*(FMath::Cos(A)*(1.+9.*U))+Up*(FMath::Sin(A)*(1.+17.*U))+
                        Out*(1.08+Bow*(V==.5 ? 1.5 : .36));
                    Iron.Put(P,Brass*(V==.5 ? .92f : .36f),76,{U,V});
                });
            for (int D:{-1,1})
                Iron.Grid(4,12,[&](double U,double V){
                    const double A=Circle*V,R=3.95*FMath::Cos(1.54*U);
                    const auto P=Face+Right*(D*16.+R*FMath::Cos(A))-Up*(R*FMath::Sin(A))+
                        Out*(.8+3.2*FMath::Sin(1.54*U));
                    Iron.Put(P,Brass*(.59f+.38f*float(U)),76,{U,V});
                });
        }
    }
    // Follow all 55 joints of BellWalk. Keep the original pinstripes and
    // end faces visible. Reuse the two fixed sections below the deck.
    const bool Treads=JinCiGarden::Variant().Lvmu;
    [[maybe_unused]] const int TimberBase=Wood.S.ProcIndexBuffer.Num()/3,MetalBase=Iron.S.ProcIndexBuffer.Num()/3;
    [[maybe_unused]] const int WoodStart=Wood.S.ProcVertexBuffer.Num(),IronStart=Iron.S.ProcVertexBuffer.Num();
    if (Treads)
    {
        FRandomStream Grain(327701);
        constexpr double Pitch=2635./55.;
        const FLinearColor Rim(.052,.025,.014),Dry(.303,.141,.063),Damp(.114,.049,.026);
        for (int Board=0;Board<55;++Board)
        {
            const double X=-2957.5+(Board+.5)*Pitch;
            const double Offset=Grain.FRand()*4.,V0=Grain.FRand()*6.,Warp=Grain.FRandRange(.1f,.24f);
            const float Tint=Grain.FRandRange(.86f,1.09f);
            const double Half=Pitch*.5-.66;
            Wood.Grid(6,10,[&](double U,double V){
                const double T=2.*U-1.,Q=2.*V-1.;
                const double DX=T*(FMath::Abs(T)>.99 ? Half : (Half-1.6)*1.5);
                const double DY=Q*(FMath::Abs(Q)>.99 ? 282.8 : 350.);
                const double Walk=1.-FMath::SmoothStep(48.,275.,FMath::Abs(DY+11.*FMath::Sin(X*.013)));
                const double Rib=FMath::Sin(V*8.+V0+T*.44);
                const bool Seam=U==0. || U==1. || V==0. || V==1.;
                const double Z=Seam ? 903.72 : 904.43+Warp*Rib+.17*(1.-T*T);
                const float Dryness=float(.23+.61*Walk+.074*Rib+.035*T);
                const auto Dye=FMath::Lerp(Damp,Dry,Dryness)*(Tint*float(1.-.15*T*T));
                Wood.Put({X+DX,3500.+DY,Z},Seam ? Rim : Dye,255,
                    {Offset+DX/104.+.006*Rib,V0+DY/244.});
            });
            for (int S:{-1,1})
            {
                const double Y=3500.+S*Grain.FRandRange(245.f,252.f);
                const double CX=X+Grain.FRandRange(-2.f,2.f);
                const double Radius=Grain.FRandRange(1.48f,2.08f);
                Iron.Grid(3,8,[&](double U,double V){
                    const double A=Circle*V,R=Radius*(.05+U*1.22);
                    const auto P=FVector(CX+R*FMath::Cos(A),Y+R*FMath::Sin(A),905.29-.96*U*U);
                    Iron.Put(P,U>.9 ? Rim : U>.6 ? Patina : Brass*.52f,76,{U,V});
                });
            }
        }
    }
    auto* Part=NewObject<UProceduralMeshComponent>(this);
    Part->SetupAttachment(RootComponent);
    Part->SetAbsolute(true,true,true);
    Part->SetWorldLocation(FVector::ZeroVector);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetCanEverAffectNavigation(false);
    Part->SetGenerateOverlapEvents(false);
    Part->SetReceivesDecals(false);
    Part->SetCastShadow(true);
    Part->SetMaterial(0,Timber);
    Part->SetMaterial(1,Metal);
    Part->SetProcMeshSection(0,Wood.S);
    Part->SetProcMeshSection(1,Iron.S);
    Part->RegisterComponent();
    if (!Part->IsRegistered()) return;
    SideTimber=Part;
#if !UE_BUILD_SHIPPING
    int Bad=0,BoardBad=0;
    for (const auto* G:{&Wood,&Iron})
        for (int I=0;I<G->S.ProcVertexBuffer.Num();++I)
        {
            const auto& V=G->S.ProcVertexBuffer[I];
            const auto P=V.Position;
            if (I>=(G==&Wood ? WoodStart : IronStart))
            {
                if (P.ContainsNaN() || !V.Normal.IsNormalized() || P.X< -2957.5 || P.X> -322.5 ||
                    FMath::Abs(P.Y-3500.)>283. || P.Z<903.7 || P.Z>905.3) ++BoardBad;
                continue;
            }
            if (P.ContainsNaN() || !V.Normal.IsNormalized() || P.X< -2911. || P.X> -352. ||
                P.Z<480. || P.Z>790. || FMath::Abs(P.Y-3500.)>369.) ++Bad;
        }
    UE_LOG(LogTemp,Display,TEXT("JC_TUOLIANG posts=3 wood=%d iron=%d invalid=%d collision=%d cast=%d"),
        TimberBase,MetalBase,Bad,int(Part->GetCollisionEnabled()),int(Part->CastShadow));
    if (Treads)
        UE_LOG(LogTemp,Display,TEXT("JC_LVMU boards=55 pins=110 wood=%d metal=%d invalid=%d sections=%d collision=%d"),
            Wood.S.ProcIndexBuffer.Num()/3-TimberBase,Iron.S.ProcIndexBuffer.Num()/3-MetalBase,BoardBad,
            Part->GetNumSections(),int(Part->GetCollisionEnabled()));
#endif
    if (!JinCiGarden::Variant().Chengfang) return;

    // Build a separate fixed south section. Keep the launch and landing
    // completely apart, including all the knees below the copper shoes.
    FWeave South;
    auto Rail=[&](double X1,double X2,double Y,double Z,double W,double H,FLinearColor Color)
    {
        CutBeam(South,{X1,Y,Z},{X2,Y,Z},W,H,Color);
    };
    auto Span=[&](double Start,double End,double Half)
    {
        for (int S:{-1,1})
        {
            const double Y=-3500.+S*Half;
            Rail(Start,End,Y,693.,53.,65.,Red);
            Rail(Start+2.,End-2.,Y+S*26.,713.,6.,8.,Oak);
            Rail(Start+5.,End-5.,Y+S*26.,669.,5.,9.,Dark);
        }
    };
    Span(-2838.,-2223.,298.);
    Span(-1902.,-338.,298.);
    Span(928.,2832.,288.);
    // The return walk has three stone-supported posts in the detail mesh.
    for (double X:{-2380.,-1580.,-780.,1350.,2110.,2820.})
    {
        // The terminal post has a shorter overhang. Inset its shoulders,
        // leaving the open end clear instead of cantilevering past the rim.
        const bool Last=X==2820.;
        const double Centre=Last ? X-13. : X;
        const double Half=X<0. ? 298. : 288.;
        const double Tip=Half+67.;
        CutBeam(South,{Centre,-3500.-Tip,752.},{Centre,-3500.+Tip,752.},66.,58.,Red);
        CutBeam(South,{Centre,-3500.-Half,640.},{Centre,-3500.+Half,640.},60.,44.,Dark);
        for (int S:{-1,1})
        {
            const double Y=-3500.+S*Half;
            Rail(X-82.,Last ? X+19. : X+82.,Y,738.,72.,27.,Dark);
            Rail(X-64.,Last ? X+19. : X+64.,Y,765.,89.,32.,Oak);
            Rail(X-45.,Last ? X+19. : X+45.,Y,652.,68.,19.,Oak);
            // Two short splayed braces distribute the load along the sill.
            // The outermost post leaves less room towards the end of its span.
            for (int D:{-1,1})
            {
                if (Last && D>0) continue;
                const double Reach=X==-2380. && D>0 ? 108. : 191.;
                CutBeam(South,{X+D*12.,-3500.+S*13.,491.},
                    {X+D*Reach,Y,685.},32.,36.,Oak);
            }
            // Two stepped shoulders project out from the ends of the crossbeam.
            Rail(X-46.,Last ? X+19. : X+46.,Y+S*44.,743.,32.,29.,Dark);
            Rail(X-36.,Last ? X+19. : X+36.,Y+S*52.,765.,32.,23.,Oak);
        }
    }
    auto* Fixed=NewObject<UProceduralMeshComponent>(this);
    Fixed->SetupAttachment(RootComponent);
    Fixed->SetAbsolute(true,true,true);
    Fixed->SetWorldLocation(FVector::ZeroVector);
    Fixed->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Fixed->SetCanEverAffectNavigation(false);
    Fixed->SetGenerateOverlapEvents(false);
    Fixed->SetReceivesDecals(false);
    Fixed->SetCastShadow(true);
    Fixed->SetMaterial(0,Timber);
    Fixed->SetProcMeshSection(0,South.S);
    if (JinCiGarden::Variant().Shigu) FitSouthPlinths(*Fixed);
    Fixed->RegisterComponent();
    if (!Fixed->IsRegistered()) return;
    SouthBearing=Fixed;
#if !UE_BUILD_SHIPPING
    int Invalid=0;
    for (const auto& V:South.S.ProcVertexBuffer)
    {
        const auto P=V.Position;
        if (P.ContainsNaN() || !V.Normal.IsNormalized() || FMath::Abs(P.Y+3500.)>369. ||
            P.Z<460. || P.Z>782. || P.X< -2850. || P.X>2845. ||
            (P.X> -2210. && P.X< -1915.) || (P.X> -325. && P.X<915.)) ++Invalid;
    }
    UE_LOG(LogTemp,Display,TEXT("JC_CHENGFANG spans=3 posts=6 triangles=%d invalid=%d sections=%d collision=%d cast=%d"),
        South.S.ProcIndexBuffer.Num()/3,Invalid,Fixed->GetNumSections(),int(Fixed->GetCollisionEnabled()),int(Fixed->CastShadow));
#endif
}

// Fit the two existing halves to a low spindle. The upper pavilion is
// traversable, so no ornament should extend through a standing character.
void ACourtRunner::InstallLuochao()
{
    using namespace WindEye;
    auto* Bronze=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    auto* Film=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingbo/M_FeimoSplash.M_FeimoSplash"));
    auto* Leaf=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yeju/M_YejuLeaf.M_YejuLeaf"));
    if (!Bronze || !Film || !Leaf || !WheelMarks.IsValid() || !CrossTimber.IsValid()) return;

    // Identify the original nonblocking marker() discs on each pavilion.
    // Leave the existing platform and collision intact.
    TArray<UStaticMeshComponent*> Discs;
    UStaticMeshComponent* SouthParts[3]={};
    bool Ambiguous=false;
    for (TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        const auto P=It->GetActorLocation();
        if (FMath::Abs(P.X-300.)>.1 || FMath::Abs(FMath::Abs(P.Y)-3500.)>.1) continue;
        auto* Part=It->GetStaticMeshComponent();
        if (!Part || !Part->GetStaticMesh() || Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
            Part->GetStaticMesh()->GetPathName()!=TEXT("/Engine/BasicShapes/Cylinder.Cylinder")) continue;
        const auto Size=It->GetActorScale3D();
        const int Slot=FMath::Abs(P.Z-900.)<.1 && Size.Equals({3.30,3.30,.12},.001) ? 0 :
            FMath::Abs(P.Z-906.)<.1 && Size.Equals({2.90,2.90,.08},.001) ? 1 :
            FMath::Abs(P.Z-910.)<.1 && Size.Equals({2.48,2.48,.08},.001) ? 2 : -1;
        if (Slot<0) continue;
        if (P.Y>0.) Discs.Add(Part);
        else
        {
            Ambiguous|=SouthParts[Slot]!=nullptr;
            SouthParts[Slot]=Part;
        }
    }
    FWeave Dial,Water,Backwash;
    const FLinearColor Dark(.019,.031,.026),Moss(.037,.132,.103),Edge(.72,.413,.146),
        Copper(.384,.182,.048),Blue(.106,.468,.346);
    Dial.Band(.06,919.,12.,918.,Copper,76);
    Dial.Band(12.,918.,15.,916.,Edge,76);
    Dial.Band(15.,916.,44.,916.,Moss,38);
    Dial.Band(44.,916.,47.,917.,Edge,76);
    Dial.Band(47.,917.,49.,914.3,Dark,38);
    Dial.Band(49.,914.3,118.,914.3,Moss,38);
    Dial.Band(118.,914.3,120.,916.,Copper,76);
    Dial.Band(120.,916.,124.,916.,Edge,76);
    Dial.Band(124.,916.,126.,913.,Moss,38);
    Dial.Band(126.,913.,154.,913.,Dark,38);
    Dial.Band(154.,913.,158.,914.,Edge,76);
    Dial.Band(158.,914.,164.,906.3,Copper,76);
    for (int J=0;J<12;++J)
    {
        Dial.Grid(8,4,[&](double U,double V){
            const double T=FMath::Sin(UE_DOUBLE_PI*U);
            const auto P=Rad(Circle*J/12.+U*.51+(.025+.153*T)*(V*2.-1.))*(15.1+28.6*U)
                +Up*(916.4+T*(.8+1.56*FMath::Sin(UE_DOUBLE_PI*V)));
            Dial.Put(P,V==.5 ? Edge : Copper,76,{U,V});
        });
    }
    // Three long polished teeth and a green index in each quarter. Shadows
    // between ribs are actual gaps in the relief, not painted radial lines.
    for (int J=0;J<48;++J)
        Dial.Grid(4,4,[&](double U,double V){
            const bool Index=J%12==0;
            const double H=FMath::Sin(UE_DOUBLE_PI*V);
            const double R=127.+U*(Index ? 26. : J%4 ? 15. : 23.);
            const auto P=Rad(Circle*J/48.+.022*U+(V-.5)*.077)*(R)+Up*(913.2+H*(1.4+1.8*U));
            Dial.Put(P,Index ? Blue : V==.5 ? Edge : Copper,Index ? 112 : 76,{U,V});
        });

    // Tangents run around the inner wall. Two trains of broken crests use the
    // splash shader's vertex density (R) and aeration (G), faded at both ends.
    const bool Broken=JinCiGarden::Variant().Suimo;
    FRandomStream Froth(803164);
    FRandomStream R(490776);
    auto Pick=[&](double A,double B){return A+(B-A)*R.FRand();};
    for (int I=0;I<4;++I)
    {
        const FVector N=Rad(I*Circle*.25),D=Rad((I+1)*Circle*.25);
        for (int J=-11;J<=11;++J)
        {
            if (!J || (I%2==0 && FMath::Abs(J)<3)) continue;
            const double Along=J*244.+Pick(-57.,57.);
            const double L=Pick(127.,275.),Phase=Pick(.4,6.2),Gap=Pick(11.,38.);
            for (int K=0;K<3;++K)
            {
                const double Reach=K==0 ? L : L*Pick(.32,.81);
                const double W=K==0 ? Pick(5.8,14.) : Pick(3.,8.);
                const double Start=Along+Pick(-42.,42.);
                const double Push=Gap+K*Pick(23.,35.);
                auto& Line=K ? Backwash : Water;
                const double Bend=Pick(3.8,9.3),Frequency=Pick(11.,31.),Seed=Pick(.1,6.);
                Line.Grid(13,4,[&](double U,double V){
                    const double Wave=FMath::Sin(Phase+U*Bend+K*.67);
                    const double Foam=FMath::Sin(Seed+U*Frequency+K);
                    const double Bow=FMath::Sin(U*UE_DOUBLE_PI),Lip=FMath::Sin(V*UE_DOUBLE_PI);
                    const double Height=Bow*Lip*(2.9+Wave+Foam*.57);
                    const auto P=D*(Start+(U-.5)*Reach)+N*(2973.-Push-12.*Wave-4.*Foam-
                        W*(2.*V-1.)*(1.+.34*Foam))+Up*(.66+Height);
                    const float Density=float(Bow*Lip*(.55+.36*Foam-.085*K));
                    // Leave gaps along the thick lip where smaller threads break off.
                    const double Lace=Broken && !K ? .72+.24*FMath::Sin(Seed+U*17.+Wave*1.8) : 1.;
                    Line.Put(P,{Density*float(Lace),float(K ? .22 : .52+.24*Wave),0.f},0,{U,V});
                });
                if (!Broken || K) continue;
                // Use the same crest centreline and scale. Curl two short
                // trailing tongues into the pool at irregular intervals.
                for (int Piece=0;Piece<2;++Piece)
                {
                    const double T=.10+.41*Piece+Froth.FRandRange(0.f,.24f);
                    const double Span=Froth.FRandRange(.13f,.24f);
                    const double Peel=Froth.FRandRange(8.f,24.f);
                    const double Width=Froth.FRandRange(1.1f,3.f);
                    Water.Grid(7,2,[&](double U,double V){
                        const double AlongU=T+U*Span;
                        const double Wave=FMath::Sin(Phase+AlongU*Bend);
                        const double Foam=FMath::Sin(Seed+AlongU*Frequency);
                        const double Bow=FMath::Sin(U*UE_DOUBLE_PI);
                        const double Lip=FMath::Sin(V*UE_DOUBLE_PI);
                        const double Edge=W*(1.+.34*Foam)*.58+U*Peel+Bow*3.+(2.*V-1.)*Width;
                        const auto P=D*(Start+(AlongU-.5)*Reach)+N*(2973.-Push-12.*Wave-4.*Foam-Edge)
                            +Up*(.74+1.35*Bow*Lip);
                        Water.Put(P,{float(Bow*Lip*(.62+.29*Foam)),.49f,0.f},0,{U,V});
                    });
                }
            }
        }
    }
    auto Make=[&](FWeave& G,UMaterialInterface* M,FVector Centre){
        auto* Part=NewObject<UProceduralMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetAbsolute(true,true,true);
        Part->SetWorldLocation(Centre);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCanEverAffectNavigation(false);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCastShadow(false);
        Part->SetReceivesDecals(false);
        Part->SetVisibility(false);
        Part->SetMaterial(0,M);
        Part->SetProcMeshSection(0,G.S);
        Part->RegisterComponent();
        return Part;
    };
    auto* Head=Make(Dial,Bronze,{300.,3500.,0.});
    auto* Ripples=Make(Water,Film,FVector::ZeroVector);
    if (Discs.Num()==3)
    {
        const FTransform FlushMount(FQuat::Identity,FVector(300.,3500.,902.55-906.3*.32),FVector(1.,1.,.32));
        Head->SetWorldTransform(FlushMount);
        WheelMarks->SetWorldTransform(FlushMount);
        for (auto* Disc:Discs) Disc->SetVisibility(false);
    }
    WinchFace=Head;
    if (JinCiGarden::Variant().Nanjian && !Ambiguous && SouthParts[0] && SouthParts[1] && SouthParts[2])
    {
        // Concentric rebates and hammered lotus ribs, centimetres above the original floor.
        FWeave Plate,Amber,Jade;
        Plate.Band(.05,4.1,31.,3.5,Moss,38);
        Plate.Band(31.,3.5,35.,4.2,Edge,76);
        Plate.Band(35.,4.2,39.,2.9,Copper,76);
        Plate.Band(39.,2.9,116.,2.9,Dark,38);
        Plate.Band(116.,2.9,120.,4.2,Copper,76);
        Plate.Band(120.,4.2,123.,4.2,Edge,76);
        Plate.Band(123.,4.2,126.,3.1,Moss,38);
        Plate.Band(126.,3.1,149.,3.1,Dark,38);
        Plate.Band(149.,3.1,151.,4.,Edge,76);
        Plate.Band(151.,4.,157.,3.7,Moss,38);
        Plate.Band(157.,3.7,160.,3.4,Copper,76);
        Plate.Band(160.,3.4,164.,.1,Dark,38);
        for (int I=0;I<16;++I)
        {
            const double A=Circle*I/16.;
            const float Wear=.72f+.23f*FMath::Cos(13.7f*I);
            for (int Rib=0;Rib<2;++Rib)
                Plate.Grid(10,Rib ? 2 : 6,[&](double U,double V){
                    const double Bow=FMath::Sin(UE_DOUBLE_PI*U);
                    const double Fold=1.-FMath::Abs(V*2.-1.);
                    const double W=Rib ? .013 : .018+.162*Bow;
                    const auto P=Rad(A+W*(V*2.-1.))*(40.+U*(I%2 ? 58. : 74.))+
                        Up*(3.1+Bow*(Rib ? 1.54 : .5+.91*Fold)+.11*Rib);
                    Plate.Put(P,(Rib ? Edge : I%2 ? Moss : Copper)*Wear*float(.55+.45*Fold),
                        Rib || !(I%2) ? 76 : 38,{P.X/88.,P.Y/88.});
                });
            Plate.Grid(3,8,[&](double U,double V){
                const auto P=Rad(A)*137.+Rad(Circle*V)*(4.5*FMath::Cos(U*1.54))+Up*(3.08+1.43*FMath::Sin(U*1.54));
                Plate.Put(P,Edge*Wear,76,{U,V});
            });
            // The amber ring breaks at the studs. Jade replaces it on the northern arc only.
            auto Inlay=[&](FWeave& G,FLinearColor Tint){
                G.Grid(2,6,[&](double U,double V){
                    const auto P=Rad(A+.049+V*.294)*(132.+10.*U)+Up*(3.18+U*(1.-U)*2.4);
                    G.Put(P,Tint,112,{P.X/180.,P.Y/180.});
                });
            };
            Inlay(Amber,{.71f,.34f,.074f});
            if (I>=1 && I<=6) Inlay(Jade,Blue);
        }
        Amber.Band(14.,4.32,24.,4.32,Edge,112);
        // Paired chevrons on the north petals. The cue remains legible without colour.
        for (double Tip:{69.,111.})
            Jade.Grid(2,12,[&](double U,double V){
                const double X=(.5-V)*75.;
                const auto P=FVector(X,Tip-FMath::Abs(X)*.78+U*10.,4.85+.19*FMath::Sin(UE_DOUBLE_PI*U));
                Jade.Put(P,{.12f,.72f,.56f},112,{V,U});
            });
        auto* Seal=Make(Plate,Bronze,{300.,-3500.,900.});
        Seal->SetMaterial(1,Bronze);
        Seal->SetMaterial(2,Bronze);
        Seal->SetProcMeshSection(1,Amber.S);
        Seal->SetProcMeshSection(2,Jade.S);
        if (Seal->IsRegistered() && Seal->GetNumSections()==3)
        {
            SouthSeal=Seal;
            for (auto* Disc:SouthParts) Disc->SetVisibility(false);
        }
#if !UE_BUILD_SHIPPING
        int Invalid=0;
        for (const auto* Mesh:{&Plate,&Amber,&Jade})
            for (const auto& V:Mesh->S.ProcVertexBuffer)
                if (V.Position.ContainsNaN() || !V.Normal.IsNormalized() ||
                    V.Position.Size2D()>164.01 || V.Position.Z<0. || V.Position.Z>5.05) ++Invalid;
        UE_LOG(LogTemp,Display,TEXT("JC_NANJIAN ready=%d plate=%d amber=%d jade=%d invalid=%d collision=%d"),
            int(SouthSeal.IsValid()),Plate.S.ProcIndexBuffer.Num()/3,Amber.S.ProcIndexBuffer.Num()/3,
            Jade.S.ProcIndexBuffer.Num()/3,Invalid,int(Seal->GetCollisionEnabled()));
#endif
    }
    ReturnFoam=Make(Backwash,Film,FVector::ZeroVector);
    EbbLines=Ripples;
    FProcMeshSection S;
    [[maybe_unused]] const int32 FirstFrond=JinCiGarden::MakeLuochaoBank(S);
    FProcMeshSection Far;
    if (JinCiGarden::Variant().Linying) JinCiGarden::MakeLuochaoBank(Far,true);
    SouthReeds=MakeReeds(S,Leaf,8200.f,&Far);
#if !UE_BUILD_SHIPPING
    int Bad=0;
    for (int I=0;I<S.ProcVertexBuffer.Num();++I)
    {
        const auto& V=S.ProcVertexBuffer[I];
        if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || FMath::Abs(V.Position.X)<490. ||
            V.Position.Z<(I<FirstFrond ? 115. : 40.) || V.Position.Y> -2850.) ++Bad;
    }
    UE_LOG(LogTemp,Display,TEXT("JC_LUOCHAO face=%d top=%.2f water=%d reeds=%d invalid=%d collision=%d/%d/%d/%d discs=%d"),
        Dial.S.ProcIndexBuffer.Num()/3,Head->GetComponentTransform().TransformPosition(Dial.S.SectionLocalBox.Max).Z,
        (Water.S.ProcIndexBuffer.Num()+Backwash.S.ProcIndexBuffer.Num())/3,S.ProcIndexBuffer.Num()/3,Bad,
        int(Head->GetCollisionEnabled()),int(Ripples->GetCollisionEnabled()),int(ReturnFoam->GetCollisionEnabled()),
        int(SouthReeds->GetCollisionEnabled()),Discs.Num());
#endif
}

// The belfry sits over the north winch. Preserve its two original simple
// collision solids and expose the mouth only if both map parts are present.
void ACourtRunner::InstallTowerBell()
{
    using namespace WindEye;
    TArray<UStaticMeshComponent*> Body,Foot;
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        const FVector P=It->GetActorLocation(),S=It->GetActorScale3D();
        if (FMath::Abs(P.X-300.)>.1 || FMath::Abs(P.Y-3500.)>.1) continue;
        auto* Part=It->GetStaticMeshComponent();
        if (!Part || !Part->GetStaticMesh() || !It->GetActorRotation().IsNearlyZero() ||
            Part->GetStaticMesh()->GetPathName()!=TEXT("/Engine/BasicShapes/Cylinder.Cylinder")) continue;
        if (FMath::Abs(P.Z-1615.)<.1 && S.Equals({2.7,2.7,3.35},.001)) Body.Add(Part);
        if (FMath::Abs(P.Z-1447.5)<.1 && S.Equals({3.3,3.3,.45},.001)) Foot.Add(Part);
    }
    if (Body.Num()!=1 || Foot.Num()!=1) return;
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Material) return;
    const FLinearColor Dark(.036,.033,.021),Ink(.017,.024,.022),Bronze(.307,.147,.045),
        Edge(.64,.359,.094),Green(.058,.18,.141),Blue(.041,.078,.064),Turquoise(.061,.43,.32);
    FWeave BellMesh,Halves[2];
    // Continuous section from inner crown down to the scalloped return,
    // rolled lip, outward taper, double waist cords and the cast shoulder.
    struct FCourse { double R,Z; FLinearColor Tint; };
    const FCourse CastingProfile[]={
        {.01,1708,Ink},{69,1708,Ink},{96,1681,Dark},{111,1529,Blue},{127,1460,Dark},
        {142,1437,Dark},{145,1427,Bronze},{149,1424,Edge},{160,1425,Bronze},{165,1429,Edge},
        {165,1434,Edge},{162,1436,Green},{159,1440,Dark},{154,1450,Green},{152,1453,Bronze},
        {153,1456,Edge},{152,1459,Bronze},{148,1460,Blue},{139,1480,Green},{136,1493,Blue},
        {138,1496,Bronze},{138,1500,Edge},{134,1503,Dark},{131,1524,Green},{130,1530,Dark},
        {132,1532,Edge},{132,1536,Bronze},{128,1538,Blue},{120,1648,Green},{119,1651,Dark},
        {123,1654,Bronze},{123,1659,Edge},{117,1662,Blue},{116,1670,Green},{119,1673,Edge},
        {119,1676,Bronze},{114,1678,Blue},{105,1707,Green},{89,1726,Bronze},{64,1736,Blue},
        {60,1740,Edge},{60,1745,Bronze},{.01,1745,Dark}};
    auto Vertex=[&](FVector P,FLinearColor C,uint8 Kind=38){
        // Broken warm islands of exposed alloy under streaks of verdigris.
        const double A=FMath::Atan2(P.Y,P.X);
        const float Run=.43*FMath::Sin(A*11.+P.Z*.027)+.32*FMath::Cos(A*23.-P.Z*.043)
            +.23*FMath::Sin(A*51.+P.Z*.092)+.19*FMath::Cos(A*39.+P.Z*.32);
        if (C.G>C.R && C.G>.045f)
        {
            const float W=FMath::Clamp((Run+.21f)*.86f,0.f,.87f);
            C=C*(1.f-W)+Bronze*(W*.7f);
        }
        BellMesh.Put(P,C*(.96f+.26f*Run),Kind,{(P.X+.84*P.Y)/48.,(P.Z+.37*P.Y)/53.});
    };
    constexpr int Steps=UE_ARRAY_COUNT(CastingProfile)-1;
    BellMesh.Grid(Steps,112,[&](double U,double V){
        const auto& T=CastingProfile[FMath::RoundToInt(U*Steps)];
        const double A=-V*Circle;
        const double Z=T.Z+(1.+FMath::Cos(8.*A)) * 6.7*FMath::Clamp((1492.-T.Z)/40.,0.,1.);
        const float Wear=.86f+.11f*FMath::Sin(13.*A+T.Z*.022)+.09f*FMath::Cos(31.*A+T.Z*.061);
        Vertex(Rad(A)*T.R+Up*Z,T.Tint*Wear);
    });
    // Petals on the shoulder, continuous waves above the lip, vertical
    // borders between panels and three staggered rows of raised studs.
    for (int I=0;I<16;++I)
    {
        const double A=Circle*I/16.;
        BellMesh.Grid(10,6,[&](double U,double V){
            const double Bow=FMath::Sin(UE_DOUBLE_PI*U),L=2.*V-1.;
            const double R=114.-11.*U+2.*Bow+Bow*(1.-L*L)*9.;
            Vertex(Rad(A+L*(.012+.165*Bow))*R+Up*(1680.+31.*U),
                V==.5 ? Edge : V==0 || V==1 ? Green : Bronze);
        });
        BellMesh.Grid(18,4,[&](double U,double V){
            const double Angle=A+(U-.5)*Circle/16.,Z=1516.+9.*FMath::Sin(Circle*U)+7.*(V-.5);
            Vertex(Rad(Angle)*(134.5-(Z-1503.)*.14+2.6*FMath::Sin(UE_DOUBLE_PI*V))+Up*Z,
                V==.5 ? Edge : Bronze);
        });
        BellMesh.Grid(4,2,[&](double U,double V){
            Vertex(Rad(A+(V-.5)*.042)*(128.3-8.*U+3.*FMath::Sin(UE_DOUBLE_PI*V))+Up*(1538.+112.*U),
                V==.5 ? Bronze : Blue);
        });
        for (int J=0;J<3;++J)
        {
            const double Angle=A+Circle/32.,Z=1556.+37.*J;
            const auto N=Rad(Angle),Side=Rad(Angle+Circle*.25);
            BellMesh.Grid(6,16,[&](double U,double V){
                const double R[]={12.,10.8,9.,8.4,6.8,4.,.05};
                const double H[]={-1.,2.,3.6,2.9,6.4,9.,10.6};
                const int K=FMath::RoundToInt(6.*U);
                const auto Disc=Side*FMath::Cos(Circle*V)-Up*FMath::Sin(Circle*V);
                Vertex(Disc*R[K]+N*(128.-(Z-1538.)*.072+H[K])+Up*Z,
                    K==0 ? Dark : K==2 || K==6 ? Edge : K==3 ? Green : Bronze);
            });
        }
    }
    for(int I=0;I<2;++I)
    {
        BellMesh.Grid(24,10,[&](double U,double V){
            const double T=UE_DOUBLE_PI*U;
            const FVector Axis=Rad(I*Circle*.25),N=Axis*FMath::Cos(T)+Up*FMath::Sin(T);
            Vertex(N*(45.+9.*FMath::Cos(Circle*V))+Rad((I+1)*Circle*.25)*(9.*FMath::Sin(Circle*V))+
                Up*(1742.+11.*I),V==.5 ? Edge : Bronze);
        });
        auto& Half=Halves[I];
        // Each cleared guardian reveals its own semicircle of the waterwheel.
        const double Base=(I ? -.25 : .25)*Circle;
        for (double R:{54.,112.})
            Half.Grid(4,48,[&](double U,double V){
                const auto P=Rad(Base+V*UE_DOUBLE_PI)*(R+10.*(U-.5))+Up*(915.+2.4*FMath::Sin(UE_DOUBLE_PI*U));
                Half.Put(P,U==.5 ? Edge : Bronze,76,{P.X/100.,P.Y/100.});
            });
        for (int J=0;J<8;++J)
            Half.Grid(7,4,[&](double U,double V){
                const auto P=Rad(Base+(J+.5)*Circle/16.+.19*(U-.5)+(.21-.08*U)*(V-.5))*
                    (56.+U*54.)+Up*(915.6+2.*FMath::Sin(UE_DOUBLE_PI*V));
                Half.Put(P,V==.5 ? Turquoise : V==1 ? Edge : Green,V==.5 ? 112 : 38,{U,V});
            });
    }
    auto Create=[&](FWeave& G,bool Casts){
        auto* Part=NewObject<UProceduralMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetAbsolute(true,true,true);
        Part->SetWorldLocation({300.,3500.,0.});
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCastShadow(Casts);
        Part->SetMaterial(0,Material);
        Part->SetProcMeshSection(0,G.S);
        return Part;
    };
    auto* Metal=Create(BellMesh,true);
    auto* Wheel=Create(Halves[0],false);
    Wheel->SetMaterial(1,Material);
    Wheel->SetProcMeshSection(1,Halves[1].S);
    Wheel->SetMeshSectionVisible(0,false);
    Wheel->SetMeshSectionVisible(1,false);
    Metal->RegisterComponent();
    Wheel->RegisterComponent();
    if (!Metal->IsRegistered() || !Wheel->IsRegistered())
    {
        Metal->DestroyComponent();
        Wheel->DestroyComponent();
        return;
    }
    TowerBell=Metal;
    WheelMarks=Wheel;
    Body[0]->SetVisibility(false);
    Foot[0]->SetVisibility(false);
    UE_LOG(LogTemp,Display,TEXT("JC_ZHUSHENG metal=%s bell=%d wheel=%d collision=%d/%d"),
        *Material->GetName(),BellMesh.S.ProcIndexBuffer.Num()/3,2*Halves[0].S.ProcIndexBuffer.Num()/3,
        int(Metal->GetCollisionEnabled()),int(Wheel->GetCollisionEnabled()));
}

// Stone sleeves at the *upper* deck. The old lower plinths and structural
// columns are still part of the pavilion, including their collision proxies.
void ACourtRunner::InstallTingzhen(FVector Left,FVector Right)
{
    using namespace WindEye;
    auto* Stone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Detail/Materials/M_Limestone.M_Limestone"));
    auto* Alloy=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Stone || !Alloy || !TowerBell.IsValid()) return;
    FWeave Rock,Trim;
    FRandomStream R(22204);
    const FLinearColor Ash(.32,.283,.226),Shade(.075,.066,.05),Light(.45,.393,.318),
        Moss(.077,.112,.051),Edge(.5,.278,.084),Bronze(.18,.084,.031),Oxide(.035,.116,.094);
    struct FLevel { double Height,Radius; FLinearColor Tint; };
    const FLevel Courses[]={
        {-.4,54,Shade},{2,55,Shade},{4,55,Ash},{7,52,Light},{7.5,48,Shade},
        {9,47,Ash},{12,49,Light},{15,49,Ash},{19,46,Ash},{27,43,Ash},
        {29,44,Light},{31,46,Light},{34,46,Ash},{36,44,Light},{36.5,36,Shade}};
    for (int SX:{-1,1})
    for (int SY:{-1,1})
    {
        const FVector O(300.+500.*SX,3500.+460.*SY,900.);
        const double Offset=R.FRand()*Circle;
        // Cut an octagonal foot, then blend back into turned stone. Chips
        // follow the rim instead of changing from one course to the next.
        constexpr int Last=UE_ARRAY_COUNT(Courses)-1;
        Rock.Grid(Last,64,[&](double U,double V){
            const int K=FMath::RoundToInt(U*Last);
            const auto& Course=Courses[K];
            const double A=-Circle*V;
            const double Face=FMath::UnwindRadians(A*8.)/8.;
            const double Chip=FMath::Max(0.,FMath::Cos(13.*A+Offset)-.83)*5.;
            const double D=Course.Radius*(K<5 ? .92388/FMath::Cos(Face) : 1.)-Chip;
            const float Green=FMath::Clamp(float(.21+.38*FMath::Sin(A*3.+Offset)+.24*FMath::Cos(A*11.)-.02*Course.Height),0.f,.72f);
            const auto C=Course.Tint*(1.f-Green)+Moss*Green;
            Rock.Put(O+Rad(A)*D+Up*(Course.Height-.31*Chip),C,255,{Offset+V*2.6,Course.Height/111.});
        });
        for (int I=0;I<16;++I)
        {
            const double B=I*Circle/16.;
            Rock.Grid(7,6,[&](double U,double V){
                const double L=2.*V-1.,Arch=FMath::Sin(UE_DOUBLE_PI*U);
                const double A=B-L*(.03+.158*Arch);
                const double H=15.5+13.*U;
                // Sink the entire boundary into the turned profile, including
                // the steeper return under the lower cord.
                const double Skin=H<19. ? 49.-.75*(H-15.) : H<27. ? 46.-.375*(H-19.) : 43.+.5*(H-27.);
                const double D=Skin-.58+Arch*(1.-L*L)*(2.8+.61*FMath::Cos(9.*L));
                Rock.Put(O+Rad(A)*D+Up*H,V==.5 ? Light : V==0 || V==1 ? Shade : Ash*(.78f+.21f*float(Arch)),255,
                    {Offset+(I+.95-V)*.15,H/111.});
            });
        }
        // Dark lap under the timber, a rolled bronze edge and shallow studs.
        Trim.Grid(6,48,[&](double U,double V){
            const int K=FMath::RoundToInt(6.*U);
            const double Radius[]={43.,44.,42.,41.,42.,42.,36.};
            const double Z[]={35.,37.,39.,46.,47.,49.,50.};
            Trim.Put(O+Rad(-Circle*V)*Radius[K]+Up*Z[K],(K==1 || K==4 ? Edge : K==3 ? Oxide : Bronze)*
                    float(.83+.16*FMath::Sin(13.*Circle*V+Offset)+.12*FMath::Cos(18.*Circle*V+K)),38,
                {V*3.,Z[K]/80.});
        });
        for (int I=0;I<12;++I)
        {
            const auto N=Rad(I*Circle/12.),T=Rad(I*Circle/12.+Circle*.25);
            Trim.Grid(4,12,[&](double U,double V){
                auto P=O+N*(41.14+1.92*(1.-U*U))+Up*42.5+
                    (T*FMath::Cos(V*Circle)+Up*FMath::Sin(V*Circle))*(2.45*U+.03);
                Trim.Put(P,U>.95 ? Bronze : U>.65 ? Oxide : Edge,76,{U,V});
            });
        }
        // Windblown fan leaves collect in the sheltered quarter of each post.
        for (int I=0;I<18;++I)
        {
            // The upper stone flags finish at 902 cm, two above the collider.
            const double A=FMath::Atan2(-double(SY),-double(SX))+R.FRandRange(-1.53f,1.53f);
            const double B=R.FRand()*Circle,Length=R.FRandRange(7.f,14.f);
            const auto N=Rad(B),Side=Rad(B+Circle*.25);
            const auto Start=O+Rad(A)*R.FRandRange(58.f,99.f);
            const auto Hue=I%3==0 ? Moss : I%3==1 ? FLinearColor(.47,.246,.043) : FLinearColor(.29,.114,.028);
            Trim.Grid(5,6,[&](double U,double V){
                const double L=V*2.-1.,Fan=FMath::Max(0.,(U-.2)*1.25);
                const double Notch=1.-Fan*(.15*(1.-FMath::Abs(L))+.21*L*L);
                const auto P=Start+N*(U*Length*Notch)+Side*(L*(.12+Fan*Length*.56))+
                    Up*(2.13+.09*(I%4)+Fan*(1.5*L*L+.41*(1.+FMath::Cos(9.*L))));
                Trim.Put(P,V==.5 ? Hue*1.38f : Hue,0,{U,V});
            });
        }
    }
    auto Make=[&](bool Shadow){
        auto* Part=NewObject<UProceduralMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetAbsolute(true,true,true);
        Part->SetWorldLocation(FVector::ZeroVector);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCastShadow(Shadow);
        return Part;
    };
    auto* Bases=Make(true);
    Bases->SetMaterial(0,Stone);
    Bases->SetMaterial(1,Alloy);
    Bases->SetProcMeshSection(0,Rock.S);
    Bases->SetProcMeshSection(1,Trim.S);
    Bases->SetCullDistance(5200.);
    Bases->RegisterComponent();
    if (!Bases->IsRegistered()) return;
    TowerBases=Bases;

    auto* Lines=Make(false);
    for (int I=0;I<2;++I)
    {
        FWeave Dashes;
        for (int J=0;J<40;++J)
            Dashes.Grid(2,4,[&](double U,double V){
                const double A=Circle*(J+V*.64)/40.;
                const auto P=(I ? Right : Left)+Rad(A)*(317.+6.*U)+Up*19.;
                Dashes.Put(P,U==.5 ? FLinearColor(.92,.165,.037) : FLinearColor(.46,.061,.013),
                    112,{.35,V});
            });
        Lines->SetMaterial(I,Alloy);
        Lines->SetProcMeshSection(I,Dashes.S);
        Lines->SetMeshSectionVisible(I,false);
    }
    Lines->RegisterComponent();
    if (!Lines->IsRegistered()) return;
    EchoDashes=Lines;
    UE_LOG(LogTemp,Display,TEXT("JC_TINGZHEN posts=4 leaves=72 triangles=%d dashes=80 collision=%d/%d"),
        (Rock.S.ProcIndexBuffer.Num()+Trim.S.ProcIndexBuffer.Num())/3,
        int(Bases->GetCollisionEnabled()),int(Lines->GetCollisionEnabled()));
}

// Feathered rim for the return wind. The leaf vanes have a thick bronze
// leading edge and a free silk end, animated by the existing wind material.
void ACourtRunner::InstallReturnWind(FVector Start,FVector End)
{
    using namespace WindEye;
    auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Mat || !TowerBell.IsValid() || WindSigns.Num()!=2) return;
    const FLinearColor Jade(.027,.39,.34),Bronze(.32,.141,.043),Rim(.62,.368,.116),
        Ink(.054,.061,.034),Oxide(.044,.141,.121);
    FWeave ReturnDial,LandingTrim;
    ReturnDial.Dial(true);
    auto Leaf=[&](FWeave& G,FVector P,double Angle,double Length,double Width,bool Lit){
        const auto D=Rad(Angle),Side=Rad(Angle+Circle*.25);
        G.Grid(12,6,[&](double U,double V){
            const double A=2.*V-1.,Rise=FMath::Sin(UE_DOUBLE_PI*U);
            const auto Q=P+D*(Length*U)+Side*(A*(.36+Width*Rise)+Width*.24*Rise*Rise)
                +Up*(.11+Rise*(.16+.83*(1.-A*A)));
            const bool Border=V==0 || V==1;
            G.Put(Q,Border ? Ink : V==.5 ? Rim : Lit ? Jade : Oxide,
                Border ? 0 : V==.5 ? 76 : Lit ? 112 : 38,{U,V});
        });
    };
    for (int J:{-1,1})
    {
        // Low ribs fan out from each eye. Keep the sight line between them.
        for (int I=0;I<6;++I)
        {
            const double H=36.+I*11.,L=43.+10.*I;
            ReturnDial.Grid(14,6,[&](double U,double V){
                const double W=2.*V-1.,Bow=FMath::Sin(UE_DOUBLE_PI*U);
                const FVector P(J*(120.+(.14+.105*I)*L*U+7.*Bow),
                    23.-I*12.-U*L*.72+W*(1.2+10.*Bow),6.+H*U+14.*Bow+W*W*4.*Bow);
                ReturnDial.Put(P,V==0 || V==1 ? Bronze : V==.5 ? Rim : Oxide,38,{U,V});
            });
        }
        for (int I=0;I<2;++I)
        {
            ReturnDial.Grid(38,6,[&](double U,double V){
                const double W=2.*V-1.,T=I ? .76 : 1.,A=U*6.45+J*.46+I;
                const double Width=(I ? 4. : 9.)*(1.-.57*U)*W;
                const FVector P(J*(120.+T*(21.*U+13.*FMath::Sin(A)*U)+Width*FMath::Cos(A)),
                    -22.-326.*U+Width*FMath::Sin(A),
                    22.+T*(164.*FMath::Sin(U*2.58)-122.*U*U)+Width*FMath::Sin(.78*A)+U*U*W*W*8.);
                ReturnDial.Put(P,I ? Rim : Jade,153,{U,V},{J*1.62,2.2*I+J});
            });
        }
        for (int I=0;I<3;++I)
            Leaf(ReturnDial,{J*(70.-I*14.),-145.-I*23.,.22},-1.57-J*.85,52.,7.,I==1);
        // Paired feathers inset just beyond the landing, outside the lotus.
        for (int I=0;I<6;++I)
        {
            const double Y=119.-I*100.;
            Leaf(LandingTrim,{J*234.,Y,2.15},-1.57-J*.64,65.,6.,I%3==0);
            Leaf(LandingTrim,{J*247.,Y-24.,2.15},-1.57-J*.52,38.,4.5,false);
        }
    }
    const FVector From(300.-Start.X,3500.-Start.Y,0.);
    const double Axis=FMath::Atan2(-From.Y,-From.X);
    for (int I=0;I<3;++I)
        for (int J:{-1,1})
            Leaf(ReturnDial,From+Rad(Axis)*(171.+I*38.)+Rad(Axis+J*Circle*.25)*28.+Up*.32,
                Axis-J*.89,33.,5.,I==1);

    auto Make=[&](FWeave& G,FVector P,bool Shadow){
        auto* Marker=NewObject<UProceduralMeshComponent>(this);
        Marker->SetupAttachment(RootComponent);
        Marker->SetAbsolute(true,true,true);
        Marker->SetWorldLocation(P);
        Marker->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Marker->SetCanEverAffectNavigation(false);
        Marker->SetGenerateOverlapEvents(false);
        Marker->SetCastShadow(Shadow);
        Marker->SetVisibility(false);
        Marker->SetMaterial(0,Mat);
        Marker->SetProcMeshSection(0,G.S);
        Marker->SetBoundsScale(1.32f);
        Marker->SetCullDistance(4800.f);
        Marker->RegisterComponent();
        return Marker;
    };
    auto* Dial=Make(ReturnDial,Start+Up*2.1,true);
    auto* Marks=Make(LandingTrim,End,false);
    if (!Dial->IsRegistered() || !Marks->IsRegistered())
    {
        Dial->DestroyComponent();
        Marks->DestroyComponent();
        return;
    }
    ReturnWind=Dial;
    ReturnMarks=Marks;
    if (JinCiGarden::Variant().Pingshi)
    {
        // A flush, aged bronze rim identifies the footprint during drawdown.
        // The raised dial, animated silk and landing feathers remain exclusive
        // to the active lift. Keep the centre open to the original paving.
        FWeave Inlay;
        Inlay.Band(124.,.40,129.,.56,Ink,0);
        Inlay.Band(129.,.56,132.,.88,Bronze,0);
        Inlay.Band(132.,.88,147.,.88,Oxide,0);
        Inlay.Band(147.,.88,150.,.99,Rim,0);
        Inlay.Band(150.,.99,155.,.35,Ink,0);
        for (int I=0;I<24;++I)
        {
            const double A=Circle*I/24.;
            const FVector D=Rad(A),T=Rad(A+Circle*.25);
            Inlay.Grid(5,2,[&](double U,double V){
                const double Rise=FMath::Sin(UE_DOUBLE_PI*U);
                const FVector P=D*(136.+7.*U+(.5-V)*(1.+7.*Rise))+T*(24.*U-12.)+Up*(1.20+.32*Rise);
                Inlay.Put(P,V==.5 ? Rim : Bronze,0,{U,V});
            });
        }
        auto* Ring=Make(Inlay,Start+Up*2.1,false);
        if (Ring->IsRegistered())
        {
            ReturnInlay=Ring;
            UE_LOG(LogTemp,Display,TEXT("JC_PINGSHI ring=%d collision=%d cast=0"),
                Inlay.S.ProcIndexBuffer.Num()/3,int(Ring->GetCollisionEnabled()));
        }
        else Ring->DestroyComponent();
    }
    UE_LOG(LogTemp,Display,TEXT("JC_GUITING cast=%d marks=%d collision=%d/%d"),
        ReturnDial.S.ProcIndexBuffer.Num()/3,LandingTrim.S.ProcIndexBuffer.Num()/3,
        int(Dial->GetCollisionEnabled()),int(Marks->GetCollisionEnabled()));
}

// Pavilion front and side beams in jinci_art.pavilion. Carved returns sit
// below the tie, leaving the bell, bell swing space and playable deck clear.
void ACourtRunner::InstallLiangcai(UStaticMeshComponent* Frame,int Side)
{
    using namespace WindEye;
    const FVector Origin(300.,3500.*Side,900.);
    if (!Frame || !Frame->GetComponentLocation().Equals(Origin,.5) ||
        !Frame->GetComponentScale().Equals(FVector::OneVector,.001) ||
        !Frame->GetComponentRotation().IsNearlyZero(.1)) return;
    auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Mat) return;
    FWeave Trim;
    const FLinearColor Ink(.025,.024,.018),Tea(.148,.046,.018),Red(.344,.069,.028),
        Blue(.035,.119,.136),Green(.059,.205,.162),Celadon(.21,.343,.245),
        Ochre(.54,.273,.079),Gold(.83,.558,.217);
    for (int Face=0;Face<4;++Face)
    {
        const bool Front=Face%2==0;
        const auto Out=Rad((Face-1)*Circle*.25),Across=FVector::CrossProduct(Up,Out);
        const double Bay=Front ? 500. : 460.,Line=Front ? 460. : 500.;
        const double Skin=Front ? 42.5 : 44.,Z=Front ? 705. : 706.;
        const auto Point=[&](double X,double Y,double H){
            return Across*X+Out*(Line+Y)+Up*(Z+H);
        };
        auto Paint=[&](double X,double Y,double H,FLinearColor Color,uint8 Kind=0)
        {
            // UV follows the length of the beam. Break up the surviving
            // pigment at different intervals on each of the eight exposures.
            const float Age=.89f+.13f*FMath::Sin(.023*X+Face*5.+Side)+
                .082f*FMath::Cos(.072*X+.074*H+Face);
            Trim.Put(Point(X,Y,H),Color*Age,Kind,{H/82.+Face*.53,X/187.+Side*.72});
        };
        // A rounded projecting moulding. The two ends die into the post blocks.
        auto Rail=[&](double L,double R,double Y,double H,double Radius,FLinearColor Color){
            Trim.Grid(6,4,[&](double U,double V){
                const double A=(V-.5)*UE_DOUBLE_PI;
                Paint(FMath::Lerp(L,R,U),Y+Radius*FMath::Cos(A),H+Radius*FMath::Sin(A),
                    Color*(V<.24 ? .48f : V>.74 ? 1.15f : 1.f));
            });
        };
        const double End=Bay-50.;
        Trim.Grid(16,8,[&](double U,double V){
            const double X=End*(2.*U-1.);
            Paint(X,Skin+.62,64.*V-32.,V==0 || V==1 ? Ink : V==.125 || V==.875 ? Green : Blue);
        });
        for (int S:{-1,1})
        {
            Rail(-End,End,Skin+.18,36.*S,5.,Red);
            Rail(-End,End,Skin+.6,27.*S,2.6,Ochre);
            // Alternating pairs of water scrolls with a raised inner fillet.
            for (int J=0;J<3;++J)
            {
                const double Mid=S*(.5+J)*End/3.;
                for (int D:{-1,1})
                    Trim.Grid(12,3,[&](double U,double V){
                        const double T=U*Circle*.5,Bow=FMath::Sin(T);
                        const double H=D*(14.*Bow+4.2*FMath::Sin(3.*T))+(V-.5)*(3.+6.*Bow);
                        Paint(Mid+End/3.*(U-.5),Skin+1.+2.*FMath::Sin(V*UE_DOUBLE_PI),H,
                            V==0 ? Ink : V==1 ? Ochre : Celadon);
                    });
                Trim.Grid(3,12,[&](double U,double V){
                    const double A=-V*Circle,R=(.03+.97*U)*(9.+1.7*FMath::Cos(A*6.));
                    Paint(Mid+R*FMath::Cos(A),Skin+1.+6.*(1.-U*U),R*FMath::Sin(A),
                        U==1 ? Ink : U>.5 ? Gold : Ochre,49);
                });
            }
            // Upper and lower projecting blocks lock the painted tie to
            // the post. Bevel the visible sides and expose the end grain.
            auto Block=[&](double X,double Y,double H,double W,double D,double T,FLinearColor C){
                const double A=W*.5,B=D*.5,Q=FMath::Min(A,B)*.21;
                const double PX[]={-A+Q,A-Q,A,A,A-Q,-A+Q,-A,-A,-A+Q};
                const double PY[]={B,B,B-Q,-B+Q,-B,-B,-B+Q,B-Q,B};
                Trim.Grid(8,3,[&](double U,double V){
                    const int I=FMath::RoundToInt(U*8.);
                    const double K=V==0 || V==1 ? .89 : 1.;
                    const double Z0=V==0 ? -.5 : V==1 ? .5 : V<.5 ? -.38 : .38;
                    Paint(X+PX[I]*K,Y+PY[I]*K,H+T*Z0,C*(V==0 ? .47f : V==1 ? 1.22f : 1.f));
                });
                for (int K:{-1,1})
                    Trim.Grid(8,1,[&](double U,double V){
                        const int I=FMath::RoundToInt((K>0 ? 1.-U : U)*8.);
                        const double R=.89*(1.-.998*V);
                        Paint(X+R*PX[I],Y+R*PY[I],H+K*T*.5,C*(K>0 ? .92f : .47f));
                    });
            };
            // The intersecting 1090 and 1120 cm ties project by 85 and
            // 60 cm past the respective post axes. Cap their actual ends.
            const double Tip=Front ? 85. : 60.;
            Block(S*Bay,Tip-2.,0.,94.,18.,91.,Tea);
            Block(S*Bay,Tip+7.,0.,77.,9.,73.,Green);
            Block(S*Bay,Tip+12.,0.,57.,6.,53.,Blue);
            Trim.Grid(4,24,[&](double U,double V){
                const double A=-Circle*V,R=(.03+.97*U)*(19.+4.5*FMath::Cos(6.*A));
                Paint(S*Bay+R*FMath::Cos(A),Tip+14.+9.*(1.-U*U),R*FMath::Sin(A),
                    U==1 ? Tea : U==.75 ? Ochre : U==.5 ? Celadon : Gold,49);
            });
            Block(S*(Bay-36.),19.,-50.,113.,57.,21.,Tea);
            Block(S*(Bay-33.),20.,-64.,80.,49.,12.,Green);
            Block(S*(Bay-25.),15.,-75.,60.,50.,12.,Red);
            // Curved knee brace under the beam. Two carved faces and a
            // curved soffit wrap the same hollowed profile at the post.
            auto Lower=[](double U){ return -51.-131.*FMath::Pow(1.-U,2.6)-8.*FMath::Sin(3.*UE_DOUBLE_PI*U); };
            for (int D:{-1,1})
                Trim.Grid(18,5,[&](double U,double V){
                    const double T=S*D==1 ? 1.-U : U;
                    const double X=S*(Bay-20.-T*180.);
                    const double H=FMath::Lerp(Lower(T),-40.,V);
                    Paint(X,D*(16.+2.7*FMath::Sin(V*UE_DOUBLE_PI)),H,
                        V==0 ? Tea : V<.3 ? Ochre : V>.75 ? Tea : Red);
                });
            Trim.Grid(18,3,[&](double U,double V){
                const double T=S==1 ? U : 1.-U;
                Paint(S*(Bay-20.-T*180.),32.*V-16.,Lower(T),V==0 || V==1 ? Tea : Ink);
            });
            for (int D:{-1,1})
                Trim.Grid(16,2,[&](double U,double V){
                    const double T=.17+.64*(S*D==1 ? 1.-U : U);
                    const double L=Lower(T),H=FMath::Lerp(L,-40.,.37+.13*FMath::Sin(T*15.));
                    Paint(S*(Bay-20.-180.*T),D*(19.+1.1*FMath::Sin(UE_DOUBLE_PI*V)),
                        H+3.4*(V-.5),V==0 ? Tea : V==1 ? Ochre : Gold);
                });
        }
    }
    auto* Part=NewObject<UProceduralMeshComponent>(this);
    Part->SetupAttachment(RootComponent);
    Part->SetAbsolute(true,true,true);
    Part->SetWorldLocation(Origin);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetGenerateOverlapEvents(false);
    Part->SetCanEverAffectNavigation(false);
    // The mapped pavilion silhouette remains the only shadow caster.
    Part->SetCastShadow(false);
    Part->SetMaterial(0,Mat);
    Part->SetProcMeshSection(0,Trim.S);
    Part->RegisterComponent();
    if (!Part->IsRegistered()) return;
    PaintedBeams.Add(Part);
#if !UE_BUILD_SHIPPING
    int Invalid=0;
    for (const auto& V:Trim.S.ProcVertexBuffer)
        if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero()) ++Invalid;
    UE_LOG(LogTemp,Display,TEXT("JC_LIANGCAI side=%d tris=%d bottom=%.1f top=%.1f invalid=%d collision=%d shadow=%d"),
        Side,Trim.S.ProcIndexBuffer.Num()/3,Origin.Z+Trim.S.SectionLocalBox.Min.Z,
        Origin.Z+Trim.S.SectionLocalBox.Max.Z,Invalid,int(Part->GetCollisionEnabled()),int(Part->CastShadow));
#endif
}

// A chased bronze sleeve fits over the existing octagonal cap. Keep the
// lotus crown below high water and inside the width of the stone plinth.
void ACourtRunner::InstallLanlian()
{
    using namespace WindEye;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Finish) return;
    FWeave G;
    const FLinearColor Fleck(.55f,.303f,.091f),Shadow(.062f,.038f,.018f),
        Jade(.037f,.149f,.126f),Oxide(.036f,.072f,.059f),Brass(.32f,.151f,.043f);
    struct FCast { double Z,R,Relief; FLinearColor Tint; };
    const FCast Moulding[]={
        {101.6,15.8,0.,Shadow},{102.4,17.35,.35,Brass},{103.8,17.75,.54,Fleck},
        {104.5,17.65,.37,Brass},{105.2,16.9,.36,Shadow},{106.9,14.8,1.3,Brass},
        {109.4,12.4,2.5,Jade},{112.4,10.3,2.9,Jade},{114.1,10.1,1.6,Oxide},
        {115.1,10.3,.1,Fleck},{116.3,9.7,.1,Shadow},{118.4,8.6,.85,Brass},
        {120.4,6.8,1.12,Fleck},{122.1,4.3,.68,Brass},{123.2,1.7,.17,Fleck},
        {123.3,.04,0.,Brass}};
    // Only the eight inside posts carry fine beading. Keep the rest
    // in this section with a simpler profile and the same eight lobes.
    const FCast Chased[]={
        {101.,16.25,0.,Shadow},{101.45,16.85,.1,Brass},{102.,17.5,.16,Fleck},
        {102.35,17.65,.15,Shadow},{103.35,17.68,.35,Jade},{103.62,17.85,.35,Shadow},
        {104.,17.92,.36,Fleck},{104.45,17.9,.28,Brass},{104.9,16.65,.3,Shadow},
        {105.25,16.45,.35,Oxide},{105.9,15.8,.58,Brass},{106.25,15.6,.66,Fleck},
        {106.65,14.8,.83,Oxide},{107.45,13.64,1.84,Jade},{109.9,11.43,3.09,Jade},
        {112.8,9.71,2.98,Jade},{113.9,9.85,1.5,Oxide},{114.22,10.13,.33,Shadow},
        {114.62,11.05,.1,Brass},{115.21,11.15,.1,Fleck},{115.65,10.71,.1,Brass},
        {115.92,9.57,.08,Shadow},{116.31,9.32,.4,Oxide},{117.7,8.34,1.18,Jade},
        {119.9,6.26,1.46,Brass},{120.56,5.25,.64,Fleck},{121.03,4.47,.1,Shadow},
        {121.46,4.71,.1,Brass},{122.07,4.47,.1,Fleck},{123.15,2.14,.02,Brass},
        {123.3,.04,0.,Fleck}};
    FRandomStream Wear(23221);
    auto Rail=[&](FVector First,FVector Along,int32 Count,double Span)
    {
        const auto Side=FVector::CrossProduct(Up,Along);
        for (int32 I=0;I<=Count;++I)
        {
            const auto Centre=First+Along*(I*Span);
            const double Phase=Wear.FRand()*Circle;
            const auto* Form=I==0 ? Chased : Moulding;
            const int32 Steps=I==0 ? UE_ARRAY_COUNT(Chased)-1 : UE_ARRAY_COUNT(Moulding)-1;
            G.Grid(Steps,I==0 ? 48 : 32,[&](double U,double V){
                const int32 J=FMath::RoundToInt(U*Steps);
                const auto& C=Form[J];
                const double A=-Circle*V;
                const double Petal=.5+.5*FMath::Cos(8.*A);
                const double D=C.R+C.Relief*Petal*(.98+.065*FMath::Cos(5.*A+Phase));
                const float Age=float(FMath::Clamp(.21+.22*FMath::Cos(3.*A+Phase)+.1*FMath::Sin(13.*A+Phase),0.,.49));
                auto Tint=FMath::Lerp(C.Tint,Oxide,Age);
                if (C.Z>=106.65 && C.Z<=114.1)
                {
                    Tint=FMath::Lerp(Shadow,Tint,float(FMath::Min(1.,Petal*2.)));
                    Tint=FMath::Lerp(Tint,Fleck,float((.81-Age)*FMath::Pow(Petal,7.)));
                }
                const FVector P=Centre+Rad(A)*D+Up*C.Z;
                G.Put(P,Tint,76,{V+Phase,P.Z/70.+.11*Phase});
            });
            if (I==Count) continue;
            // Rosettes on both faces of each crossed brace.
            for (int32 Sign:{-1,1})
            {
                const auto N=Side*Sign;
                G.Grid(4,16,[&](double U,double V){
                    const double A=-V*Circle;
                    const double R=(1.-U)*7.55+.08;
                    const double Flute=.5+.5*FMath::Cos(8.*A);
                    const double H=6.18+5.2*FMath::Sin(U*UE_DOUBLE_PI*.5)+Flute*U*(1.-U)*3.2;
                    const FVector P=Centre+Along*(Span*.5)+Up*55.+N*H+
                        (Up*FMath::Cos(A)+Along*(Sign*FMath::Sin(A)))*R;
                    G.Put(P,U==0. ? Shadow : U>=.74 ? Fleck : FMath::Lerp(Brass,Jade,float(1.-Flute)),
                        76,{P.X/33.+Phase,P.Y/33.+P.Z/24.});
                });
            }
        }
    };
    // Centre runs from Tools/yuzhao.py. The short arm has three bays
    // and the long arm continues beyond the first three.
    for (int32 X:{-1,1})
    {
        for (int32 Y:{-1,1})
            Rail({438.*X,292.*Y,0.},{double(X),0.,0.},4,748./4.);
        Rail({292.*X,448.,0.},{0.,1.,0.},3,2080./11.);
        Rail({292.*X,-428.5,0.},{0.,-1.,0.},3,545./3.);
    }
    auto* Caps=NewObject<UProceduralMeshComponent>(this);
    Caps->SetupAttachment(RootComponent);
    Caps->SetAbsolute(true,true,true);
    Caps->SetWorldLocation(FVector::ZeroVector);
    Caps->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Caps->SetCanEverAffectNavigation(false);
    Caps->SetGenerateOverlapEvents(false);
    Caps->SetCastShadow(false);
    Caps->SetHiddenInGame(true);
    Caps->SetMaterial(0,Finish);
    Caps->SetProcMeshSection(0,G.S);
    Caps->RegisterComponent();
    RailCaps=Caps;
#if !UE_BUILD_SHIPPING
    int32 Invalid=0;
    for (const auto& V:G.S.ProcVertexBuffer)
        if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero() ||
            V.Position.Z>124. || V.Position.Z<45. || FMath::Min(FMath::Abs(V.Position.X),FMath::Abs(V.Position.Y))<273.)
            ++Invalid;
    UE_LOG(LogTemp,Display,TEXT("JC_LANLIAN tris=%d invalid=%d collision=%d shadow=%d max=%.2f"),
        G.S.ProcIndexBuffer.Num()/3,Invalid,int(Caps->GetCollisionEnabled()),int(Caps->CastShadow),Caps->Bounds.GetBox().Max.Z);
#endif
}

// Match the 25 treads in build_court.py. Keep clear of the existing
// lantern bases on step 20 and of both jambs at the bottom of the stair.
void AWaterPalace::DressDescent()
{
    using namespace WindEye;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Finish) return;
    FWeave G;
    FRandomStream Wear(23309),Grain(23391),Sprig(23340);
    const FLinearColor Seam(.038,.044,.034),Stone(.291,.295,.252),Wet(.074,.104,.094),
        Patina(.031,.153,.128),Lip(.365,.17,.044),Gold(.81,.454,.115);
    int32 Fronds=0;
    for (int32 Sign:{-1,1})
    for (int32 I=0;I<24;++I)
    {
        const double Z=-28.*I,Y=-1040.-I*80.;
        const double Face=(I==20 ? 281. : 259.)+Wear.FRandRange(-1.f,1.f);
        const auto Slab=FMath::Lerp(Stone,Wet,Wear.FRandRange(.02f,.23f)+I*.007f);
        // Crown, worn bevel and dark heel. Each segment returns over
        // the riser so the profile also reads on the way back up.
        struct FEdge { double X,H; FLinearColor Color; };
        const FEdge Silhouette[]={
            {Face,-36.,Seam},{Face,3.,Wet},{Face-1.,6.,Seam},{Face-1.,9.,Slab},
            {Face+1.,10.,Wet},{Face+1.,17.,Slab},{Face-1.,19.,Wet},
            {Face-2.,22.,Slab},{Face+1.,25.,Stone},{Face+5.,26.,Slab},
            {Face+7.,25.,Wet},{Face+9.,26.,Slab},{Face+11.,26.,Slab},
            {FMath::Lerp(Face,305.,.57),26.,Slab},{FMath::Lerp(Face,305.,.74),26.,Slab},
            {FMath::Lerp(Face,305.,.87),26.,Wet},{306.,24.,Wet}};
        constexpr int32 Last=UE_ARRAY_COUNT(Silhouette)-1;
        auto Edge=[&](double U,double V)
        {
            const auto& E=Silhouette[FMath::RoundToInt(U*Last)];
            const double B=FMath::Max(0.,1.-FMath::Min(V,1.-V)*10.);
            const double Chip=Grain.FRandRange(.05f,.81f);
            return FVector(Sign*(E.X+1.6*B+Chip),Y+Sign*39.94*(2.*V-1.),Z+E.H-2.1*B-Chip);
        };
        G.Grid(Last,12,[&](double U,double V){
            const auto P=Edge(U,V);
            const auto C=Silhouette[FMath::RoundToInt(U*Last)].Color*Grain.FRandRange(.72f,1.08f);
            G.Put(P,V==0. || V==1. ? Seam : C,0,{P.Y/59.,(P.Z+Sign*P.X)/59.});
        });
        const int32 Start=G.S.ProcVertexBuffer.Num()-(Last+1)*13;
        // Join the exposed end underneath the bevel with a recessed
        // riser. The top moulding has horizontal segments and cannot be
        // projected onto the wall without folding the end face back.
        G.Grid(3,2,[&](double U,double V){
            const double W=Sign>0 ? 1.-V : V;
            const FVector Q(Sign*FMath::Lerp(Face+1.1,305.,W),Y-39.3,Z-32.+55.*U);
            G.Put(Q,U==0. ? Seam : W==1. ? Wet : Slab,0,{Q.X/65.,Q.Z/65.});
        });

        // A smaller version of the bridge wedge and double wave, on
        // alternate courses along the outer edges of the usable steps.
        if (I%4==0 && I!=20)
        {
            const FVector At(Sign*194.,Y,Z+5.8);
            G.Grid(9,40,[&](double U,double V){
                const double R[]={.02,19.,20.,21.,22.,23.8,24.5,26.5,28.5,30.};
                const double H[]={0.,0.,.24,.14,-.12,-.14,.38,.6,.14,-1.15};
                const FLinearColor Bands[]={Patina,Patina,Gold,Lip,Seam,Patina,Lip,Gold,Lip,Seam};
                const int32 J=FMath::RoundToInt(9.*U);
                const auto P=At+Rad(Circle*V)*R[J]+Up*H[J];
                const auto C=FMath::Lerp(Bands[J],Wet,Grain.FRandRange(.04f,.45f));
                G.Put(P,C,76,{P.X/40.,P.Y/40.});
            });
            auto Stroke=[&](double X,double D,double B,double T,double Width){
                const FVector A(X,-D,0.),Delta(B-X,D-T,0.);
                const auto Side=FVector::CrossProduct(Up,Delta).GetSafeNormal();
                G.Grid(1,2,[&](double U,double V){
                    const auto P=At+A+Delta*U+Delta.GetSafeNormal()*((U-.5)*1.4)+
                        Side*((2.*V-1.)*Width)+Up*(V==.5 ? 1.3 : .34);
                    G.Put(P,V==.5 ? Gold : Lip,76,{P.X/50.,P.Y/50.});
                });
            };
            for (int S:{-1,1}) Stroke(S*8.,14.,S*.85,-6.,2.2);
            Stroke(-9.,14.,9.,14.,2.);
            Stroke(-6.,8.,6.,8.,1.35);
            for (double D:{-10.,-15.})
                for (int J=-4;J<4;++J)
                    Stroke(J*3.,D+1.7*FMath::Sin(J*1.26),(J+1)*3.,D+1.7*FMath::Sin((J+1)*1.26),1.15);
        }
        if (I==0 || I>=19 || (Wear.FRand()>.4 && I!=4)) continue;
        // Fold individual leaflets around an arching spine. The root
        // sits inside the capping stone, with no transparent cards.
        const FVector Base(292.*Sign,Y+Wear.FRandRange(-20.f,20.f),Z+23.);
        // Darken the damp stone under the arching leaves and break up
        // the wall joint with low cushions of moss around the rhizome.
        for (int32 J=Start;J<Start+13*(Last+1);++J)
        {
            auto& Vertex=G.S.ProcVertexBuffer[J];
            const FVector D=Vertex.Position-Base;
            const double Occlusion=FMath::Clamp(1.-D.SizeSquared()/1950.,0.,1.);
            const auto Shade=FMath::Lerp(Vertex.Color.ReinterpretAsLinear(),
                FLinearColor(.035,.055,.016),float(Occlusion*Grain.FRandRange(.73f,1.f)));
            Vertex.Color=Shade.ToFColor(false);
            Vertex.Color.A=0;
        }
        for (int J=-3;J<=3;++J)
        {
            const auto Root=Base+FVector(Sign*Grain.FRandRange(-5.f,6.f),J*4.5,.65);
            const double W=Grain.FRandRange(5.f,10.f),H=Grain.FRandRange(3.6f,5.3f);
            G.Grid(3,7,[&](double U,double V){
                const double A=U*1.52,Angle=-V*Circle;
                const auto P=Root+Rad(Angle)*(W*FMath::Cos(A)*(.92+.12*FMath::Sin(3.*Angle+J)))+
                    Up*(H*FMath::Sin(A));
                G.Put(P,FMath::Lerp(Seam,FLinearColor(.061,.112,.023),U*Grain.FRandRange(.41f,1.f)),
                    0,{P.X/12.,P.Y/12.});
            });
            // Short shoots interrupt the edge of the moss cushions.
            for (int Shoot=0;Shoot<6;++Shoot)
            {
                const auto Aim=Rad(Sprig.FRand()*Circle);
                const auto Width=FVector::CrossProduct(Up,Aim)*Sprig.FRandRange(.52f,1.26f);
                const FVector Seat=Root+Aim*Sprig.FRandRange(1.f,5.f);
                const double Reach=Sprig.FRandRange(2.f,7.f),Rise=Sprig.FRandRange(5.f,11.f);
                auto Top=FMath::Lerp(FLinearColor(.048,.113,.024),FLinearColor(.23,.34,.048),Sprig.FRand());
                G.Grid(2,1,[&](double U,double V){
                    const auto P=Seat+Aim*(Reach*U*U)+Up*(Rise*U)+Width*((V-.5)*(1.25-U));
                    G.Put(P,FMath::Lerp(Seam,Top,U*U),0,{U,V});
                });
            }
        }
        for (int N=0;N<6;++N)
        {
            ++Fronds;
            const auto Dir=Rad((Sign>0 ? UE_DOUBLE_PI : 0.)+Wear.FRandRange(-1.43f,1.43f));
            const auto Side=FVector::CrossProduct(Up,Dir);
            const double L=Wear.FRandRange(20.f,54.f),H=Wear.FRandRange(18.f,48.f);
            const double Sag=Wear.FRandRange(.38f,1.18f);
            const FLinearColor Tip=FMath::Lerp(FLinearColor(.031,.119,.052),FLinearColor(.263,.414,.067),Wear.FRand());
            auto Stem=[&](double T){ return Base+Dir*(L*T*T)+Up*(H*T*(2.-(1.+Sag)*T)); };
            G.Grid(10,2,[&](double U,double V){
                const auto P=Stem(U)+Side*((V-.5)*(1.3-U))+Up*(.28*FMath::Sin(V*UE_DOUBLE_PI));
                G.Put(P,FMath::Lerp(Wet,Tip,U),0,{U,V});
            });
            for (int K=2;K<=9;++K)
            for (int S:{-1,1})
            {
                const double T=.1*K+.016*S;
                const double Size=(.35+.65*FMath::Sin(UE_DOUBLE_PI*T))*Grain.FRandRange(.85f,1.13f);
                const FVector Root=Stem(T),Reach=Side*(S*L*.23*Size)+Dir*(L*.15)+Up*(H*.13);
                const double Curl=Grain.FRandRange(3.f,8.f);
                G.Grid(3,2,[&](double U,double V){
                    const double W=(.04+FMath::Sin(UE_DOUBLE_PI*U))*Size;
                    const auto P=Root+Reach*U+Dir*((V-.5)*W*4.3)+Up*(W*(V==.5 ? 1.55 : .81)-U*U*Curl);
                    const auto Leaf=FMath::Lerp(Seam,Tip,.18+.57*U+.25*T);
                    const float Light=V==.5 ? 1.22f : V==0. ? .76f : .58f;
                    G.Put(P,Leaf*Light,0,{T+U*.15,V*.16});
                });
            }
        }
    }
    auto* Border=NewObject<UProceduralMeshComponent>(this);
    Border->SetupAttachment(RootComponent);
    Border->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Border->SetCanEverAffectNavigation(false);
    Border->SetGenerateOverlapEvents(false);
    Border->SetCastShadow(false);
    Border->SetMaterial(0,Finish);
    Border->SetProcMeshSection(0,G.S);
    Border->RegisterComponent();
#if !UE_BUILD_SHIPPING
    int32 Bad=0;
    for (const auto& V:G.S.ProcVertexBuffer)
        if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero() ||
            FMath::Abs(V.Position.X)<163. || V.Position.Y> -999. || V.Position.Y< -2921.)
        {
            if (!Bad) UE_LOG(LogTemp,Warning,TEXT("JC_XIEJIE_VERTEX p=%s n=%s"),*V.Position.ToString(),*V.Normal.ToString());
            ++Bad;
        }
    UE_LOG(LogTemp,Display,TEXT("JC_XIEJIE fronds=%d tris=%d invalid=%d collision=%d shadow=%d"),
        Fronds,G.S.ProcIndexBuffer.Num()/3,Bad,int(Border->GetCollisionEnabled()),int(Border->CastShadow));
#endif
}

// The outside of the two joined high decks has eleven posts, with
// narrow clear openings between the mid rail and the red handrail.
void ACourtRunner::InstallLinglan()
{
    using namespace WindEye;
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Finish) return;
    FWeave G;
    const FLinearColor Bronze(.29,.136,.044),Bright(.66,.35,.098),Verde(.036,.143,.114),
        Dark(.045,.032,.017),Lacquer(.212,.042,.013);
    FRandomStream Wear(23411);
    for (int I=0;I<=10;++I)
    {
        const double X=1610.+224.*I,Phase=Wear.FRand()*Circle;
        struct FProfile {double H,R,Flute; FLinearColor Dye;};
        const FProfile Cap[]={
            {1524.,16.7,0.,Dark},{1526.,21.6,0.,Bronze},{1527.,23.1,0.,Bright},
            {1528.,23.,0.,Dark},{1530.,22.,0.,Verde},{1530.7,22.8,0.,Bright},
            {1532.,22.6,0.,Bronze},{1533.,20.7,.7,Dark},{1536.,18.3,2.,Verde},
            {1541.,14.8,3.4,Verde},{1544.,11.7,2.1,Verde},{1546.,10.,.4,Dark},
            {1547.,11.1,.1,Bright},{1548.5,10.6,.1,Bronze},{1549.,8.4,.1,Dark},
            {1552.,7.7,1.,Bronze},{1555.,5.1,1.2,Bright},{1557.,.08,0.,Bronze}};
        constexpr int32 Last=UE_ARRAY_COUNT(Cap)-1;
        G.Grid(Last,48,[&](double U,double V){
            const auto& C=Cap[FMath::RoundToInt(U*Last)];
            const double A=-Circle*V;
            const double Leaf=.5+.5*FMath::Cos(A*8.+.16*(C.H-1537.));
            const auto P=FVector(X,2750.,C.H)+Rad(A)*(C.R+C.Flute*Leaf);
            const auto Dye=FMath::Lerp(C.Dye,Bright,float(C.Flute>.64 ? .76*FMath::Pow(Leaf,5.) : 0.));
            G.Put(P,FMath::Lerp(Dye,Verde,float(.13+.12*FMath::Cos(A*5.+Phase))),76,{V+Phase,P.Z/64.});
        });
        if (I==10) break;
        // Raised lattice fibres wrap around the stiles with gold worn edges.
        auto Bar=[&](double A,double B,double C,double D,double Radius,FLinearColor Tone)
        {
            const FVector Begin(X+A,2750.,B),Axis(C-A,0.,D-B);
            const auto Normal=FVector::CrossProduct(Axis,FVector::RightVector).GetSafeNormal();
            G.Grid(4,8,[&](double U,double V){
                const double Angle=V*Circle;
                const auto P=Begin+Axis*U+(Normal*FMath::Cos(Angle)+FVector::RightVector*FMath::Sin(Angle))*Radius;
                const auto Tint=FMath::Lerp(Tone,Bronze,Wear.FRandRange(.04f,.21f));
                G.Put(P,U==0. || U==1. ? Dark : V==.625 ? Bright : Tint,76,{P.X/108.,P.Z/63.+Phase});
            });
        };
        for (double S:{-1.,1.})
        {
            Bar(112.+95.*S,1472.,112.+62.*S,1472.,4.2,Lacquer);
            for (double H:{-1.,1.})
            {
                Bar(112.+65.*S,1472.,112.+33.*S,1472.+22.*H,4.1,Verde);
                Bar(112.+33.*S,1472.+22.*H,112.,1472.,4.1,Verde);
                Bar(112.+87.*S,1472.,112.+68.*S,1472.+22.*H,2.5,Bronze);
            }
        }
        for (double X0:{-64.,0.,64.})
        {
            G.Grid(7,24,[&](double U,double V){
                const double A=Circle*V;
                const double R=(9.4+1.3*FMath::Cos(A*6.))*FMath::Sin(.01+U*(UE_DOUBLE_PI-.02));
                const FVector P(X+112.+X0+R*FMath::Cos(A),2750.-10.8*FMath::Cos(U*UE_DOUBLE_PI),1472.+R*FMath::Sin(A));
                G.Put(P,U<.2 || U>.8 ? Bright : U<.34 || U>.66 ? Bronze : Verde,76,{P.X/44.,P.Z/42.});
            });
        }
    }
    auto* Rail=NewObject<UProceduralMeshComponent>(this);
    Rail->SetupAttachment(RootComponent);
    Rail->SetAbsolute(true,true,true);
    Rail->SetWorldLocation(FVector::ZeroVector);
    Rail->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Rail->SetCanEverAffectNavigation(false);
    Rail->SetGenerateOverlapEvents(false);
    Rail->SetCastShadow(false);
    Rail->SetCullDistance(5400.f);
    Rail->SetMaterial(0,Finish);
    Rail->SetProcMeshSection(0,G.S);
    Rail->RegisterComponent();
    UpperRail=Rail;
#if !UE_BUILD_SHIPPING
    int32 Bad=0;
    for (const auto& V:G.S.ProcVertexBuffer)
        if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero() ||
            V.Position.Y<2726. || V.Position.Y>2774. || V.Position.Z<1445. || V.Position.Z>1558.) ++Bad;
    UE_LOG(LogTemp,Display,TEXT("JC_LINGLAN tris=%d invalid=%d collision=%d shadow=%d"),
        G.S.ProcIndexBuffer.Num()/3,Bad,int(Rail->GetCollisionEnabled()),int(Rail->CastShadow));
#endif
}

// The bell is behind the original page stand. Keep the path to the
// gallery clear and attach the moving mesh at the suspension pin.
void ACourtRunner::InstallYuling()
{
    using namespace WindEye;
    auto* Metal=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    auto* BasinFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuling/M_Yuling.M_Yuling"));
    if (!Metal || !BasinFinish) return;
    auto* Basin=UMaterialInstanceDynamic::Create(BasinFinish,this);
    if (!Basin) return;
    FWeave Stand,Body,Mirror;
    const FLinearColor Bronze(.351,.177,.052),Glint(.78,.407,.104),Ink(.027,.043,.033),
        Green(.039,.142,.117),Jade(.065,.275,.239),Cinnabar(.329,.045,.012),
        Blackwood(.105,.031,.013),Slate(.176,.193,.162),Ash(.303,.313,.264);
    struct FCourse {double Z,R; FLinearColor Tint;};
    auto Lathe=[&](FWeave& G,const FVector& Origin,const auto& ProfileRows,int32 Sides,bool Fluted,uint8 Kind){
        const int32 Last=UE_ARRAY_COUNT(ProfileRows)-1;
        G.Grid(Last,Sides,[&](double U,double V){
            const auto& C=ProfileRows[FMath::RoundToInt(U*Last)];
            const double A=-V*Circle,Pleat=.5+.5*FMath::Cos(8.*A);
            const double Wave=Fluted ? FMath::Clamp((-C.Z-88.)/16.,0.,1.) : 0.;
            const double Chisel=Kind==0 && C.R>60. ? .25*FMath::Cos(17.*A+.3*C.Z) : 0.;
            const auto P=Origin+Rad(A)*(C.R+Wave*Pleat+Chisel)+Up*(C.Z+Wave*(Pleat-1.)*2.6);

            const auto Patched=FMath::Lerp(C.Tint,Kind==0 ? Slate : Green,
                float(.12+.085*FMath::Cos(3.*A+C.Z*.09)+.035*FMath::Sin(13.*A)));
            const FVector2D UV=Kind==0 ? FVector2D((P.X+P.Z)/61.,(P.Y+.6*P.Z)/61.) : FVector2D(V*2.,C.Z/71.);
            G.Put(P,Patched,Kind,UV);
        });
    };
    const FCourse Foot[]={
        {0.,69.,Ink},{6.,79.,Slate},{9.,81.,Ash},{12.,80.,Slate},{14.,72.,Ink},
        {18.,69.,Ash},{22.,67.,Slate},{25.,69.,Ink},{28.,72.,Ash},
        {38.,79.,Slate},{49.,84.,Slate},{52.,84.,Ink},{54.,87.,Ash},
        {56.,87.,Slate},{59.,88.,Slate},{63.,88.,Ash},{65.,85.,Ash},
        {65.,79.,Slate},{63.,76.,Ink},{56.,74.,Ink}};
    Lathe(Stand,FVector::ZeroVector,Foot,72,false,0);
    const FCourse Trim[]={{54.,86.,Ink},{55.5,88.,Bronze},{56.,88.,Glint},
        {57.,87.8,Green},{58.,88.,Bronze},{59.,88.4,Glint},{59.7,87.,Ink}};
    Lathe(Stand,FVector::ZeroVector,Trim,72,false,76);
    for (int J=0;J<24;++J)
    {
        const double A=J*Circle/24.;
        Stand.Grid(8,8,[&](double U,double V){
            const double Breadth=.013+.109*FMath::Sin(UE_DOUBLE_PI*U);
            const double Rib=1.-FMath::Abs(2.*V-1.);
            const auto P=Rad(A+Breadth*(1.-2.*V))*(71.+13.*U+5.4*FMath::Sin(UE_DOUBLE_PI*U)*Rib)+
                Up*(25.+27.*U);
            Stand.Put(P,FMath::Lerp(Slate,Ash,float(.76*Rib)),0,{P.X/53.,(P.Y+P.Z)/53.});
        });
    }
    auto Rod=[&](FWeave& G,FVector P,FVector Q,double R,FLinearColor Dye,uint8 Kind,int32 Sides=12){
        const auto Axis=(Q-P).GetSafeNormal();
        const auto W=FVector::CrossProduct(Axis,FMath::Abs(Axis.Z)>.85 ? FVector::RightVector : Up).GetSafeNormal();
        const auto Other=FVector::CrossProduct(W,Axis);
        G.Grid(4,Sides,[&](double U,double V){
            const double Angle=Circle*V;
            const auto Point=P+(Q-P)*U+(W*FMath::Cos(Angle)+Other*FMath::Sin(Angle))*R;
            G.Put(Point,(U==0. || U==1.) ? Dye*.46f : Dye,Kind,{V,U*(Q-P).Size()/96.});
        });
        if (&G==&Stand)
            for (int S:{-1,1})
                G.Grid(2,Sides,[&](double U,double V){
                    const double Angle=-S*Circle*V;
                    const auto Edge=W*FMath::Cos(Angle)+Other*FMath::Sin(Angle);
                    const auto Point=(S>0 ? Q : P)+Edge*(R*(.002+.998*U))+Axis*(S*R*(1.-U)*.19);
                    G.Put(Point,U==1. ? Bronze : U==.5 ? Green : Glint,76,{Point.X/46.,(Point.Y+Point.Z)/46.});
                });
    };
    for (int Sign:{-1,1})
    {
        const double X=Sign*103.;
        const FCourse Base[]={{1.,19.,Ink},{6.,20.,Ash},{8.,19.,Slate},{12.,17.,Ink},
            {19.,13.,Slate},{21.,17.,Ash},{26.,17.,Slate},{29.,10.,Ink}};
        Lathe(Stand,FVector(X,75.,0.),Base,16,false,0);
        Rod(Stand,{X,75.,24.},{X,75.,247.},9.,Blackwood,0);
        for (double Z:{32.,180.,211.,237.})
        {
            const FCourse Collar[]={{-5.,10.,Ink},{-4.,12.,Bronze},{-3.,12.,Glint},
                {-2.,11.,Green},{2.,11.,Green},{3.,12.,Bronze},{4.,12.,Glint},{5.,10.,Ink}};
            Lathe(Stand,FVector(X,75.,Z),Collar,20,false,76);
        }
        Rod(Stand,{X,85.,232.},{X,-16.,232.},7.,Cinnabar,0);
        Rod(Stand,{X,74.,175.},{X,7.,232.},5.1,Blackwood,0);
        Rod(Stand,{X,74.,201.},{X,31.,232.},3.4,Bronze,76);
        Rod(Stand,{X,75.,184.},{X*.58,75.,231.},4.8,Blackwood,0);
        Rod(Stand,{X,0.,234.},{X*1.2,0.,244.},6.2,Bronze,76);
        Rod(Stand,{X,-1.,237.},{X*.67,0.,227.},3.,Green,76);
    }
    Rod(Stand,{-118.,75.,232.},{118.,75.,232.},7.,Blackwood,0);
    Rod(Stand,{-112.,0.,232.},{112.,0.,232.},8.1,Cinnabar,0,20);
    Rod(Stand,{-113.,-2.,239.},{113.,-2.,239.},2.,Bronze,76);
    Rod(Stand,{0.,0.,230.},{0.,0.,220.},4.,Glint,76);
    const FCourse Bell[]={
        {-112.,31.,Ink},{-112.,35.,Bronze},{-111.,36.,Glint},{-109.,36.,Bronze},
        {-108.,34.,Ink},{-106.,34.,Green},{-104.,33.,Green},{-103.,33.,Glint},
        {-101.,32.,Bronze},{-100.,31.,Ink},{-97.,30.,Bronze},{-94.,28.,Green},
        {-86.,26.,Green},{-84.,26.,Ink},{-83.,27.,Glint},{-82.,27.,Bronze},
        {-81.,26.,Ink},{-66.,24.,Green},{-63.,24.,Ink},{-62.,25.,Glint},
        {-60.,25.,Bronze},{-59.,24.,Ink},{-54.,23.,Green},{-51.,20.,Bronze},
        {-49.,19.,Glint},{-48.,15.,Ink},{-47.,15.,Bronze},{-44.,8.,Glint},
        {-42.,5.,Ink},{-41.,.1,Bronze}};
    Lathe(Body,FVector::ZeroVector,Bell,64,true,76);
    const FCourse Hollow[]={{-50.,.1,Ink},{-52.,17.,Ink},{-92.,25.,Ink},{-112.,31.,Blackwood}};
    Lathe(Body,FVector::ZeroVector,Hollow,64,true,76);
    Rod(Body,{0.,0.,1.},{0.,0.,-46.},1.95,Bronze,76);
    Rod(Body,{0.,0.,-70.},{0.,0.,-126.},1.4,Bronze,76);
    const FCourse Tongue[]={{-136.,.1,Bronze},{-133.,5.,Glint},{-129.,6.,Bronze},
        {-126.,5.5,Green},{-124.,4.,Glint},{-120.,.7,Bronze}};
    Lathe(Body,FVector::ZeroVector,Tongue,24,false,76);
    for (int I=0;I<16;++I)
    {
        const double A=I*Circle/16.;
        const auto D=Rad(A),Tangent=Rad(A+UE_DOUBLE_PI*.5);
        Body.Grid(6,12,[&](double U,double V){
            const double T=.02+U*(UE_DOUBLE_PI-.04),B=Circle*V;
            const auto P=D*(25.-3.4*FMath::Cos(T))+Up*(-73.+5.*FMath::Sin(T)*FMath::Sin(B))+
                Tangent*(3.3*FMath::Sin(T)*FMath::Cos(B));
            Body.Put(P,U>.6 ? Glint : Bronze,76,{U,V});
        });
        if (I%2) continue;
        for (int Sign:{-1,1})
            Rod(Body,Rad(A+.24*Sign)*30.+Up*(-98.),D*26.+Up*(-85.),1.25,Bronze,76,8);
    }
    const FCourse Ring[]={{-40.,2.,Ink},{-38.,4.,Bronze},{-36.,4.,Glint},{-35.,2.,Bronze},
        {-13.,2.,Green},{-11.,4.,Glint},{-9.,4.,Bronze},{-7.,2.,Ink}};
    Lathe(Body,FVector::ZeroVector,Ring,16,false,76);
    Mirror.Grid(1,96,[&](double U,double V){
        const auto P=Rad(V*Circle)*(.01+76.1*U);
        Mirror.Put(P,Jade,0,{P.X,P.Y});
    });
    const FVector Centre(2470.,2554.,1400.);
    auto Create=[&](FWeave& G,FVector Pivot,UMaterialInterface* Finish){
        auto* Part=NewObject<UProceduralMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetAbsolute(true,true,true);
        Part->SetWorldLocation(Pivot);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCastShadow(false);
        Part->SetCullDistance(4600.f);
        Part->SetMaterial(0,Finish);
        Part->SetProcMeshSection(0,G.S);
        Part->SetVisibility(false);
        Part->RegisterComponent();
        return Part;
    };
    ChimeStand=Create(Stand,Centre,Metal);
    ChimeBody=Create(Body,Centre+Up*224.,Metal);
    ChimeWater=Create(Mirror,Centre+Up*60.,Basin);
    ChimeImage=Basin;
    // A separate map-owned blocker keeps the pawn out of the stone and
    // posts. Do not block the spring arm, visibility traces or the desk.
    auto* Guard=NewObject<UBoxComponent>(NotesActor.Get());
    Guard->SetupAttachment(NotesActor->GetRootComponent());
    Guard->SetAbsolute(true,true,true);
    Guard->SetWorldLocation(Centre+FVector(0.,13.,106.));
    Guard->SetBoxExtent({115.,99.,105.});
    Guard->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Guard->SetGenerateOverlapEvents(false);
    Guard->SetCanEverAffectNavigation(false);
    Guard->CanCharacterStepUpOn=ECB_No;
    Guard->SetCollisionResponseToAllChannels(ECR_Ignore);
    Guard->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Guard->RegisterComponent();
    ChimeGuard=Guard;
    ChimeStand->SetCastShadow(!PerformanceMode);
    ChimeBody->SetCastShadow(!PerformanceMode);
#if !UE_BUILD_SHIPPING
    int32 Bad=0;
    for (const auto* G:{&Stand,&Body,&Mirror})
        for (const auto& V:G->S.ProcVertexBuffer)
            if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero()) ++Bad;
    UE_LOG(LogTemp,Display,TEXT("JC_YULING frame=%d bell=%d water=%d invalid=%d collision=%d"),
        Stand.S.ProcIndexBuffer.Num()/3,Body.S.ProcIndexBuffer.Num()/3,Mirror.S.ProcIndexBuffer.Num()/3,Bad,
        int(ChimeStand->GetCollisionEnabled())+int(ChimeBody->GetCollisionEnabled())+int(ChimeWater->GetCollisionEnabled()));
#endif
}

void ACourtRunner::RingYuling()
{
    if (!ChimeStrike.Ring(Time)) return;
    Sound(Cue::Chime,ChimeBody->GetComponentLocation()-FVector(0.,0.,84.),.84f);
#if !UE_BUILD_SHIPPING
    UE_LOG(LogTemp,Display,TEXT("JC_YULING_HIT t=%.3f"),Time);
#endif
}

void ACourtRunner::RefreshYuling(bool Show)
{
    if (!ChimeBody.IsValid() || !ChimeWater.IsValid() || !ChimeImage.IsValid()) return;
    if (bool(ChimeStand->CastShadow)==PerformanceMode)
    {
        ChimeStand->SetCastShadow(!PerformanceMode);
        ChimeBody->SetCastShadow(!PerformanceMode);
    }
    if (ChimeStand->IsVisible()!=Show)
    {
        for (auto* Part:{ChimeStand.Get(),ChimeBody.Get(),ChimeWater.Get()}) Part->SetVisibility(Show);
        if (auto* Guard=ChimeGuard.Get())
            Guard->SetCollisionEnabled(Show ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
    }
    if (!Show) { ChimeStrike.Cancel(); return; }
    const double Age=Time-ChimeStrike.Start;
    if (ChimeStrike.Echo(Time))
    {
        Sound(Cue::Chime,ChimeWater->GetComponentLocation()-FVector(0.,0.,102.),.39f);
#if !UE_BUILD_SHIPPING
        UE_LOG(LogTemp,Display,TEXT("JC_YULING_ECHO dt=%.3f"),Age);
#endif
    }
    if (Age>JinCi::Yuling::End+JinCi::Yuling::Delay && !ChimeBody->WasRecentlyRendered(.25f) &&
        !ChimeWater->WasRecentlyRendered(.25f)) return;
    auto Sway=[&](double Delay){
        return JinCi::Yuling::Angle(Age-Delay)+1.7*FMath::Sin(2.38*(Time-Delay));
    };
    ChimeBody->SetWorldRotation(FRotator(Sway(0.),0.,0.));
    const double Lag=JinCi::Yuling::Delay;
    ChimeImage->SetVectorParameterValue(TEXT("Echo"),FLinearColor(
        FMath::Sin(FMath::DegreesToRadians(Sway(Lag))),Age<Lag ? 5. : FMath::Min(5.,Age-Lag),Time,0.));
}

// Use the wind-eye grid with a separate woven finish and no travelling glow.
// UV.x is arc progress, so the WPO wind stays zero at the copper eyelet.
void ARafterGallery::WeaveSashes()
{
    using namespace WindEye;
    auto* Cloth=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Chuishou/M_Chuishou.M_Chuishou"));
    if (!Cloth) return;
    int32 Triangles=0,Bad=0,Blocking=0;
    auto Sew=[&](int Id,bool Open)
    {
        FWeave G;
        const double Seed=Id*2.31;
        const FLinearColor Gold(.63,.32,.061),Shadow(.21,.072,.012);
        // A small spool at the original suspension eye. The yarn emerges
        // under the lower rim so it cannot float when the silk billows.
        for (int J=0;J<4;++J)
        {
            const double Z[]={2.,-3.,-12.,-15.,-19.};
            const double R[]={6.,14.,10.,14.,7.};
            G.Grid(1,24,[&](double U,double V){
                const auto P=Rad(Circle*V)*FMath::Lerp(R[J],R[J+1],U)+Up*FMath::Lerp(Z[J],Z[J+1],U);
                G.Put(P,J==1 ? Shadow : Gold,76,{V,U*.11});
            });
        }
        for (double Side:{-1.,1.})
        {
            const double Length=Open ? 486.+Side*21. : 204.+Side*19.;
            const double Phase=Seed+Side*1.71;
            G.Grid(Open ? 64 : 36,12,[&](double U,double V){
                const double Edge=2.*V-1.;
                const double Twist=Side*(.52+.53*FMath::Sin(7.*U+Phase)+.83*U);
                const double Width=FMath::Lerp(2.2,Open ? 18.5 : 14.,FMath::SmoothStep(0.,.2,U));
                const double Fold=FMath::Sin(9.*V+U*6.+Phase)*Width*.114;
                const double Ease=FMath::SmoothStep(0.,Open ? .34 : .31,U);
                const double Flare=Open ? 33.+U*17. : 73.+9.*FMath::Sin(6.*U);
                const double X=(Open ? 25. : -25.)*Ease+U*18.*FMath::Sin(10.*U+Phase);
                const double Y=Side*(4.+Flare*Ease)+U*11.*FMath::Sin(8.*U+Phase);
                const double Bite=FMath::SmoothStep(.79,1.,U)*(1.-FMath::Abs(Edge))*Width*1.21;
                const FVector P=FVector(X,Y,-14.-Length*U+Bite)+
                    Rad(Twist+UE_HALF_PI)*(Edge*Width)+Rad(Twist)*Fold;
                const auto Dye=Open ? FLinearColor(.029,.42,.336) : FLinearColor(.61,.056,.021);
                G.Put(P,Dye*(.83f+.16f*float(FMath::Cos(9.*V+U*6.+Phase))),
                    151,{U,V},{Side*Length/(Open ? 37. : 28.),Phase});
            });
        }
        // Account for material displacement when culling near the camera.
        G.S.SectionLocalBox=G.S.SectionLocalBox.ExpandBy(41.);
        Triangles+=G.S.ProcIndexBuffer.Num()/3;
        for (const auto& V:G.S.ProcVertexBuffer)
            Bad+=int(V.Position.ContainsNaN() || !V.Normal.IsNormalized() || !V.Tangent.TangentX.IsNormalized());
        auto* Part=NewObject<UProceduralMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCanEverAffectNavigation(false);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetMaterial(0,Cloth);
        Part->SetProcMeshSection(0,G.S);
        Part->SetCastShadow(false);
        Part->SetVisibility(false);
        Part->RegisterComponent();
        Blocking+=int(Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision);
        return Part;
    };
    for (int I=0;I<3;++I)
    {
        Knots[I].Pennant=Sew(I,false);
        Knots[I].Sash=Sew(I,true);
    }
    UE_LOG(LogTemp,Display,TEXT("JC_CHUISHOU pairs=3 triangles=%d invalid=%d collision=%d"),Triangles,Bad,Blocking);
}

// A shallow chased casting seated just above the deck boards. The original
// three marker cylinders stay in the map and are hidden only as a complete set.
void ACourtRunner::InstallLongchu(FVector Foot)
{
    using namespace WindEye;
    UStaticMeshComponent* Old[3]={};
    const double Z[]={0.,6.,10.},D[]={3.30,2.90,2.48};
    for (TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        auto* Part=It->GetStaticMeshComponent();
        if (!Part || !Part->GetStaticMesh() || !Part->IsVisible() ||
            Part->GetCollisionEnabled()!=ECollisionEnabled::NoCollision ||
            Part->GetStaticMesh()->GetPathName()!=TEXT("/Engine/BasicShapes/Cylinder.Cylinder")) continue;
        const FVector P=It->GetActorLocation()-Foot;
        if (P.SizeSquared2D()>.01) continue;
        for (int I=0;I<3;++I)
            if (FMath::Abs(P.Z-Z[I])<.1 && It->GetActorScale3D().Equals({D[I],D[I],I ? .08 : .12},.001))
            {
                if (Old[I]) return;
                Old[I]=Part;
            }
    }
    auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Finish || !Old[0] || !Old[1] || !Old[2]) return;
    FWeave Base,Keys,Seal;
    const FLinearColor Ink(.025,.034,.028),Verdigris(.035,.135,.108),Bronze(.272,.118,.041),
        Rim(.61,.328,.104),Jade(.042,.399,.308),Ivory(.64,.532,.265);
    Base.Band(163.,2.,161.,4.7,Ink,0);
    Base.Band(159.,5.1,161.,4.7,Bronze,38);
    Base.Band(156.,5.8,159.,5.1,Rim,76);
    Base.Band(142.,5.1,156.,5.8,Verdigris,38);
    Base.Band(140.,5.7,142.,5.1,Bronze,76);
    Base.Band(137.,5.7,140.,5.7,Rim,76);
    Base.Band(134.,4.5,137.,5.7,Ink,0);
    Base.Band(65.,4.6,134.,4.5,Ink,0);
    Base.Band(62.,5.5,65.,4.6,Bronze,76);
    Base.Band(58.,5.8,62.,5.5,Rim,76);
    Base.Band(54.,4.6,58.,5.8,Verdigris,38);
    Base.Band(.1,4.6,54.,4.6,Ink,0);

    auto Stud=[&](FWeave& G,FVector At,double Radius,double Rise,FLinearColor Dye,uint8 Kind)
    {
        G.Grid(3,10,[&](double U,double V){
            const auto P=At+Rad(Circle*V)*(.05+U*Radius)+Up*(Rise*(1.-U*U));
            G.Put(P,Dye*(1.05f-.28f*float(U)),Kind,{P.X/43.,P.Y/43.});
        });
    };
    // Three locks are spaced between the three pairs of rim fasteners.
    for (int I=0;I<24;++I)
    {
        const double A=Circle*I/24.;
        if (I%8==0)
        {
            for (int Layer=0;Layer<3;++Layer)
            {
                auto& G=Layer==2 ? Keys : Base;
                G.Grid(6,4,[&](double U,double V){
                    const double H=.12+.88*FMath::Sin(UE_DOUBLE_PI*U);
                    const double W=(2.*V-1.)*H*(.11-Layer*.022);
                    auto P=Rad(A+W)*(139.+Layer*2.+U*(21.-Layer*4.));
                    P.Z=5.76+Layer*.33+H*(.3+.38*FMath::Sin(UE_DOUBLE_PI*V));
                    G.Put(P,Layer==2 ? Jade : Layer ? Ink : Rim,Layer==2 ? 112 : 76,{U,V});
                });
            }
        }
        else if (!(I%4)) Stud(Base,Rad(A)*149.+Up*5.5,3.6,1.35,Rim,76);
        else
        {
            Base.Grid(3,4,[&](double U,double V){
                const double T=FMath::Sin(UE_DOUBLE_PI*U);
                auto P=Rad(A+(V-.5)*(.038+.13*T)+.053*U)*(144.+10.*U);
                P.Z=5.62+.61*T*FMath::Sin(UE_DOUBLE_PI*V);
                Base.Put(P,Bronze,76,{U,V});
            });
        }
    }

    // The relief narrows from the brow to the tail. Offset the spine and
    // overlap the rows of scales so the highlights follow the coil.
    auto Radius=[](double T){ return 97.+10.*FMath::Sin(T*Circle*2.-.74); };
    auto Width=[](double T){ return 3.+18.*FMath::Sqrt(1.-T); };
    auto Coil=[&](double T,double R){
        auto P=Rad(.38+5.44*T)*(Radius(T)+Width(T)*R);
        P.Z=4.72+(1.-T*.52)*(1.-R*R)*2.15;
        return P;
    };
    Base.Grid(8,96,[&](double U,double V){
        const auto P=Coil(V,2.*U-1.);
        Base.Put(P,Verdigris,38,{P.X/96.,P.Y/96.});
    });
    for (int J=0;J<44;++J)
    for (int Side:{-1,1})
    {
        Base.Grid(3,4,[&](double U,double V){
            const double T=(J+.35+V*.72+.47*U+.27*FMath::Sin(UE_DOUBLE_PI*U))/45.;
            auto P=Coil(T,Side*(.03+.92*U));
            P.Z+=.14+.55*FMath::Sin(UE_DOUBLE_PI*V);
            const float Wear=.64f+.25f*float(FMath::Cos(13.5*J+Side))+.11f*float(U);
            Base.Put(P,(V==0. ? Rim : Bronze)*Wear,76,{P.X/48.,P.Y/48.});
        });
    }
    const auto Brow=Rad(.32)*92.;
    Stud(Base,Brow+Up*4.8,23.,2.4,Verdigris,38);
    // Chased scrolls use a raised centre and taper to a fine point.
    auto Trace=[&](FVector A,FVector B,FVector C,double Wide,FLinearColor Tone)
    {
        Base.Grid(3,12,[&](double U,double V){
            const double T=1.-V;
            const auto Tangent=((B-A)*T+(C-B)*V).GetSafeNormal2D();
            const auto Across=FVector::CrossProduct(Tangent,Up);
            auto P=Brow+A*T*T+B*2.*T*V+C*V*V+Across*((U-.5)*Wide*(.13+T));
            P.Z+=.36*FMath::Sin(UE_DOUBLE_PI*U);
            Base.Put(P,Tone*float(.72+.28*FMath::Sin(UE_DOUBLE_PI*U)),76,{P.X/51.,P.Y/51.});
        });
    };
    Base.Grid(8,10,[&](double U,double V){
        const double W=2.*U-1.;
        auto P=Brow+FVector(W*(7.+3.*FMath::Cos(V*Circle)), -8.-30.*V+4.*W*W,
            6.94+.76*(1.-W*W)-1.33*V+.49*FMath::Cos(V*Circle));
        Base.Put(P,FMath::Abs(W)>.74 ? Rim : Bronze,76,{P.X/46.,P.Y/46.});
    });
    for (int Side:{-1,1})
    {
        auto L=[&](double X,double Y,double H){ return FVector(Side*X,Y,H); };
        const auto Eye=Brow+L(11.,-6.,6.8);
        Stud(Base,Eye,4.8,.64,Rim,76);
        Stud(Base,Eye+Up*.66,3.1,.53,Jade,112);
        Stud(Base,Eye+Up*1.21,1.23,.28,Ink,0);
        Trace(L(4,-5,7.7),L(14,7,7.6),L(24,-2,6.4),4.5,Rim);
        Trace(L(7,4,7.2),L(33,14,6.9),L(17,48,6.6),6.8,Rim);
        Trace(L(20,17,7.3),L(32,20,7.3),L(31,33,6.2),3.6,Ivory);
        Trace(L(9,-11,7.),L(28,-24,6.4),L(26,7,6.8),5.7,Verdigris);
        Trace(L(8,-13,7.1),L(15,-31,6.8),L(22,-21,6.5),3.2,Rim);
        Trace(L(5,-30,7.1),L(24,-22,6.7),L(19,-49,6.3),3.6,Rim);
        Trace(L(19,-48,6.3),L(12,-72,5.9),L(25,-68,5.6),1.92,Ivory);
        Trace(L(3,-35,7.1),L(10,-41,6.9),L(5,-53,6.4),3.5,Bronze);
        Trace(L(2,-29,7.2),L(8,-26,7.3),L(6,-33,7.2),2.,Ink);
    }

    // The triangular key turns a sixth of a revolution when the pillar seats.
    Seal.Band(.1,5.5,21.,5.5,Bronze,76);
    Seal.Band(21.,5.5,24.,6.2,Rim,76);
    Seal.Band(24.,6.2,50.,5.1,Verdigris,38);
    Seal.Band(50.,5.1,53.,4.9,Bronze,76);
    Stud(Seal,Up*5.6,15.,1.6,Jade,112);
    for (int I=0;I<3;++I)
        Seal.Grid(5,4,[&](double U,double V){
            auto P=Rad(I*Circle/3.+(V-.5)*(.12+.9*(1.-U)))*(25.+24.*U);
            P.Z=6.27-.54*U+.6*FMath::Sin(UE_DOUBLE_PI*V);
            Seal.Put(P,Rim,76,{P.X/46.,P.Y/46.});
        });

    for (const auto* G:{&Base,&Keys,&Seal})
        for (const auto& Vertex:G->S.ProcVertexBuffer)
            if (Vertex.Position.ContainsNaN() || Vertex.Position.Z>8.8 ||
                !Vertex.Normal.IsNormalized() || !Vertex.Tangent.TangentX.IsNormalized()) return;
    auto Mount=[&](FWeave& G)
    {
        auto* Part=NewObject<UProceduralMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetAbsolute(true,true,true);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetWorldLocation(Foot);
        Part->SetVisibility(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCastShadow(false);
        Part->SetMaterial(0,Finish);
        Part->SetProcMeshSection(0,G.S);
        Part->RegisterComponent();
        return Part;
    };
    PillarBase=Mount(Base);
    PillarLocks=Mount(Keys);
    PillarSeal=Mount(Seal);
    for(auto* Disc:Old) Disc->SetVisibility(false);
    UE_LOG(LogTemp,Display,TEXT("JC_LONGCHU base=%d keys=%d seal=%d old=3 collision=%d"),
        Base.S.ProcIndexBuffer.Num()/3,Keys.S.ProcIndexBuffer.Num()/3,Seal.S.ProcIndexBuffer.Num()/3,
        int(PillarBase->GetCollisionEnabled())+int(PillarLocks->GetCollisionEnabled())+int(PillarSeal->GetCollisionEnabled()));
}

void ACourtRunner::RefreshLongchu(bool Visible)
{
    auto Show=[](UPrimitiveComponent* Part,bool On){
        if (Part->IsVisible()!=On) Part->SetVisibility(On);
    };
    Show(PillarBase.Get(),Visible);
    Show(PillarSeal.Get(),Visible);
    Show(PillarLocks.Get(),Visible && Crown.Won());
    const float Turn=Progress.PillarReady ? FMath::SmoothStep(0.f,.64f,Time-PillarStart) : 0.f;
    if (PillarTurn!=Turn)
    {
        PillarTurn=Turn;
        PillarSeal->SetWorldRotation(FRotator(0.,Turn*60.,0.));
    }
}

namespace WindEye
{
    // Keep the original square shaft inside the same 29 cm envelope.
    // Separate chamfers retain a hard plane on either side of each edge.
    static void StairTimber(FWeave& Wood,FVector Top,double Seed)
    {
        const FVector P(Top.X,Top.Y,-705.);
        const double Length=Top.Z-P.Z;
        const FLinearColor Fir(.218,.088,.034),Wet(.042,.032,.016),Edge(.32,.162,.067);
        for (int Face=0;Face<4;++Face)
        {
            const auto Out=Rad(Face*Circle*.25),Side=FVector::CrossProduct(Up,Out);
            const auto A=Out*14.5+Side*12.7,B=Out*14.5-Side*12.7,C=Out*12.7-Side*14.5;
            const double Phase=Seed+Face*.83;
            for (int Bevel=0;Bevel<2;++Bevel)
            {
                const auto L=Bevel ? B : A,R=Bevel ? C : B;
                Wood.Grid(7,Bevel ? 1 : 6,[&](double U,double V){
                    const double H=Length*U;
                    const auto Q=P+Up*H+L+(R-L)*V;
                    const float Damp=1.-FMath::SmoothStep(69.,256.,H+21.*FMath::Sin(Phase+V*8.));
                    const float Fibre=.72+.17*FMath::Sin(V*23.+Phase)+.10*FMath::Cos(V*33.+U*2.+Phase);
                    auto Tone=FMath::Lerp(Fir,Wet,Damp)*Fibre;
                    if (Bevel) Tone=FMath::Lerp(Tone,Edge,float(.21+.09*FMath::Sin(H*.09+Phase)));
                    Wood.Put(Q,Tone,0,{Phase+H/187.,Phase+(Bevel ? 25.4+V*2.55 : V*25.4)/37.});
                });
            }
            Wood.Grid(1,1,[&](double U,double V){
                const auto Q=Top+(V>.5 ? (U>.5 ? B : A) : (U>.5 ? C : FVector::ZeroVector));
                Wood.Put(Q,Fir,0,{Q.X/52.,Q.Y/52.});
            });
        }
    }

    // Low hummocks break up the wet line. Keep the long leaves on the
    // outer half of each stone, away from the clear strip between posts.
    static void SiltPlants(FWeave& Stone,FWeave& Leaves,FVector P,FRandomStream& Stream)
    {
        const double Outer=P.X<JinCi::Jiechu::Axis ? UE_DOUBLE_PI : 0.;
        const FLinearColor Soil(.034,.041,.021),Lichen(.144,.179,.042);
        for (int Pad=0;Pad<10;++Pad)
        {
            const double A=Outer+Pad*Circle*.1+Stream.FRandRange(-.14f,.14f);
            const auto F=Rad(A),Side=FVector::CrossProduct(Up,F);
            const auto Root=P+F*Stream.FRandRange(32.f,38.f)-Up*1.4;
            const double RX=Stream.FRandRange(8.f,16.f),RY=Stream.FRandRange(7.f,17.f);
            const double H=Stream.FRandRange(3.1f,6.8f);
            Stone.Grid(3,9,[&](double U,double V){
                const double R=(1.-.94*U)*(1.+.14*FMath::Sin(V*Circle*3.+A));
                const auto Q=Root+F*(RX*R*FMath::Cos(-V*Circle))+Side*(RY*R*FMath::Sin(-V*Circle))+
                    Up*(H*U*(2.-U)+.43*FMath::Cos(A+4.*V*Circle));
                const float Light=FMath::Clamp(.14+.38*U+.31*FMath::Cos(V*Circle)+.15*FMath::Sin(A),0.,1.);
                Stone.Put(Q,FMath::Lerp(Soil,Lichen,Light),0,{Q.X/18.,Q.Y/18.});
            });
        }
        for (int Bunch=0;Bunch<5;++Bunch)
        {
            const double A=Outer+(Bunch-2)*.60+Stream.FRandRange(-.15f,.15f);
            const auto Root=P+Rad(A)*Stream.FRandRange(40.f,56.f)-Up*1.8;
            const double Scale=Stream.FRandRange(.57f,1.32f);
            for (int I=0;I<9;++I)
            {
                const double Phase=A+I*2.40,Reach=Scale*Stream.FRandRange(11.f,27.f);
                const double Height=Scale*Stream.FRandRange(14.f,29.f);
                const double Width=Stream.FRandRange(1.35f,3.42f),Drop=Stream.FRandRange(.21f,.78f);
                const auto Axis=Rad(Phase),Base=Root+Axis*Stream.FRandRange(1.f,4.f);
                const FLinearColor Tip=I==7 ? FLinearColor(.36,.214,.047) :
                    FMath::Lerp(FLinearColor(.058,.151,.025),FLinearColor(.314,.422,.081),Stream.FRand());
                Leaves.Grid(5,2,[&](double U,double V){
                    const double Rib=1.-FMath::Abs(V*2.-1.);
                    const auto Cross=Rad(Phase+Circle*.25+.58*U);
                    const double Span=Width*(.06+FMath::Sin(UE_DOUBLE_PI*U));
                    const auto Q=Base+Axis*(Reach*U*U)+Cross*((V*2.-1.)*Span)+
                        Up*(Height*U*(1.-Drop*U*U)+Span*(.29*Rib+.23*(V-.5)*FMath::Sin(Phase+U*3.)));
                    Leaves.Put(Q,FMath::Lerp(FLinearColor(.019,.038,.006),Tip,float(.06+.77*U+.16*Rib)),0,{U,V});
                });
            }
        }
    }

    // A wet footblock, a fluted drum and a thin drip moulding below the wood.
    // Follow the colours of the original bridge piers. Keep the centre lane free.
    static void StairShoe(FWeave& Stone,FWeave& Trim,FWeave& Leaves,FVector P,FRandomStream& Seed)
    {
        struct Course { double Z,R; FLinearColor Tone; };
        const FLinearColor Moss(.088,.112,.078),Ash(.232,.222,.177),Rim(.438,.388,.286),
            Slate(.166,.175,.14),Verdigris(.055,.147,.117),Brass(.453,.245,.086);
        const Course Profile[]={{-5.,34.,Moss},{3.,34.,Moss},{6.,33.,Slate},{7.,29.,Ash},
            {10.,29.,Rim},{11.,26.,Slate},{14.,24.,Slate},{17.,25.,Ash},{22.,27.,Ash},
            {26.,24.,Rim},{28.,22.,Slate},{30.,20.,Slate},{43.,19.,Ash},{46.,21.,Ash},
            {47.,24.,Rim},{51.,24.,Ash},{53.,22.,Rim},{53.2,.05,Ash}};
        const double Phase=Seed.FRand()*Circle;
        Stone.Grid(UE_ARRAY_COUNT(Profile)-1,32,[&](double U,double V){
            const auto& K=Profile[FMath::RoundToInt(U*(UE_ARRAY_COUNT(Profile)-1))];
            const double A=-Circle*V;
            const double Sector=FMath::Fmod(Circle*V,UE_DOUBLE_PI/4.)-UE_DOUBLE_PI/8.;
            const double Scale=K.Z<14. ? FMath::Cos(UE_DOUBLE_PI/8.)/FMath::Cos(Sector) : 1.;
            const double Flute=.5+.5*FMath::Cos(A*12.);
            const double Relief=K.Z>14. && K.Z<27. ? 2.45*Flute : K.Z>=30. && K.Z<=43. ? .7*Flute : 0.;
            const double Damp=FMath::Clamp(.43+.22*FMath::Cos(Phase+3.*A)+.19*FMath::Sin(Phase+9.*A)-K.Z*.011,0.,.87);
            const auto Dye=FMath::Lerp(K.Tone,Moss,float(Damp));
            const double R=K.R*Scale+Relief;
            const auto X=P+Rad(A)*R+Up*K.Z;
            Stone.Put(X,Dye,0,K.Z>53. ? FVector2D(X.X/48.,X.Y/48.) : FVector2D(Phase+V*3.,K.Z/49.));
        });
        const Course Collar[]={{53.,23.,Verdigris},{55.,23.,Brass},{56.,21.,Verdigris},
            {67.,21.,Verdigris},{68.,22.,Brass},{70.,22.,Brass},{71.,20.,Verdigris},{71.1,.05,Verdigris}};
        Trim.Grid(7,24,[&](double U,double V){
            const auto& K=Collar[FMath::RoundToInt(U*7.)];
            Trim.Put(P+Rad(-V*Circle)*K.R+Up*K.Z,K.Tone,76,{V+Phase,K.Z/45.});
        });

        // Stranded river stones, each sunk below the silt. Grow clumps
        // between them on the outer faces, away from the running line.
        const double Outer=P.X<JinCi::Jiechu::Axis ? UE_DOUBLE_PI : 0.;
        for (int I=0;I<17;++I)
        {
            const double A=Outer+Seed.FRandRange(-2.05f,2.05f);
            const double D=Seed.FRandRange(34.f,63.f),L=Seed.FRandRange(3.f,9.5f);
            const auto Centre=P+Rad(A)*D-Up*.8;
            const auto Dye=FMath::Lerp(Slate,Ash,Seed.FRand());
            Stone.Grid(3,7,[&](double U,double V){
                const double T=U*1.72-.18,R=L*FMath::Cos(T);
                const auto Q=Centre+Rad(A)*(R*FMath::Cos(-Circle*V))+
                    Rad(A+UE_DOUBLE_PI*.5)*(R*.64*FMath::Sin(-Circle*V))+Up*(L*.59*FMath::Sin(T));
                Stone.Put(Q,Dye,0,{Q.X/46.,Q.Y/46.});
            });
        }
        for (int Patch=0;Patch<4;++Patch)
        {
            const auto Root=P+Rad(Outer+(Patch-1.5)*.94+Seed.FRandRange(-.23f,.23f))*Seed.FRandRange(31.f,46.f);
            const double Height=Seed.FRandRange(16.f,41.f);
            for (int Blade=0;Blade<12;++Blade)
            {
                const double A=Seed.FRand()*Circle,H=Height*Seed.FRandRange(.44f,1.15f);
                const auto F=Rad(A),Base=Root+F*Seed.FRandRange(.2f,7.f)-Up*2.;
                const double W=Seed.FRandRange(.54f,1.43f),Bend=Seed.FRandRange(.15f,.82f);
                const auto Tip=Blade%7 ? FLinearColor(.195,.259,.064) : FLinearColor(.36,.251,.083);
                Leaves.Grid(4,2,[&](double U,double V){
                    const auto Side=Rad(A+UE_DOUBLE_PI*.5+.59*U);
                    const double Fold=1.-FMath::Abs(2.*V-1.);
                    const auto Q=Base+Up*(H*(U-.43*Bend*U*U*U)+.31*Fold*(1.-U))+
                        F*(H*Bend*U*U)+Side*((2.*V-1.)*W*(.04+1.-U*U));
                    const auto Tint=FMath::Lerp(FLinearColor(.021,.032,.006),Tip,float(.12+.78*U+.10*Fold));
                    Leaves.Put(Q,Tint,0,{U,V});
                });
            }
        }
    }
}

// Fold the return stair along the west side of the existing NE escape steps.
// The rails and wood share two sections. Only the running surfaces and outer
// rails have simple collision, so chasing, pins and tread lips cannot snag feet.
void ACourtRunner::InstallZhejie()
{
    using namespace JinCi::Zhejie;
    using namespace WindEye;
    auto* Grain=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuzhao/M_YuZhaoWood.M_YuZhaoWood"));
    auto* Metal=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Fengsui/M_Fengsui.M_Fengsui"));
    if (!Grain || !Metal) return;
    auto* Frame=GetWorld()->SpawnActor<AActor>();
    if (!Frame) return;
    auto* Mesh=NewObject<UProceduralMeshComponent>(Frame);
    Frame->SetRootComponent(Mesh);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetMaterial(0,Grain);
    Mesh->SetMaterial(1,Metal);
    Mesh->RegisterComponent();

    FWeave Wood,Trim,Stone,Leaves,LeafBoards,LeafTrim;
    const auto& First=Runs[0];
    const FVector Pivot(First.X,First.Y,First.Z);
    UProceduralMeshComponent* Hinge=nullptr;
    bool Moving=false;
    if (JinCiGarden::Variant().Diaojie)
    {
        Hinge=NewObject<UProceduralMeshComponent>(Frame);
        Hinge->SetupAttachment(Mesh);
        Hinge->SetRelativeLocation(Pivot);
        Hinge->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Hinge->SetGenerateOverlapEvents(false);
        Hinge->SetCanEverAffectNavigation(false);
        Hinge->SetMaterial(0,Grain);
        Hinge->SetMaterial(1,Metal);
        Hinge->RegisterComponent();
        DrawFlight=Hinge;
    }
    FRandomStream Riverbed(72143),Marsh(31591);
    const bool NewFeet=JinCiGarden::Variant().Jiechu;
    auto* Limestone=NewFeet ? LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuzhao/M_YuZhaoStone.M_YuZhaoStone")) : nullptr;
    auto* Sedge=NewFeet ? LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yuzhao/M_YuZhaoLeaf.M_YuZhaoLeaf")) : nullptr;
    const bool ShoesReady=Limestone && Sedge;
    const bool Chutai=ShoesReady && JinCiGarden::Variant().Chutai;
    FRandomStream Age(72104);
    const FLinearColor Fir(.206,.084,.036),Umber(.086,.035,.016),Red(.284,.051,.019),
        Bronze(.38,.187,.052),Patina(.054,.149,.119),Glint(.59,.339,.116);
    const FVector E(1,0,0),N(0,1,0);
    int32 Bodies=0;
    auto Solid=[&](FVector A,FVector B,double W,double Height,bool Guard)
    {
        const auto Turn=(B-A).Rotation();
        auto* Box=NewObject<UBoxComponent>(Frame);
        Box->SetupAttachment(Moving ? Hinge : Mesh);
        if (Moving)
        {
            A-=Pivot;
            B-=Pivot;
            FlightBoxes.Add(Box);
        }
        Box->InitBoxExtent({(B-A).Size()*.5,W*.5,Height*.5});
        Box->SetRelativeLocationAndRotation((A+B)*.5-Turn.RotateVector(Up)*(Height*.5),Turn);
        Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Box->SetCollisionResponseToAllChannels(ECR_Ignore);
        Box->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        if (!Guard) Box->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
        Box->SetGenerateOverlapEvents(false);
        Box->SetCanEverAffectNavigation(false);
        Box->CanCharacterStepUpOn=Guard ? ECB_No : ECB_Yes;
        Box->RegisterComponent();
        ++Bodies;
    };
    auto Beam=[&](FVector A,FVector B,double W,double H,FLinearColor Dye,bool Brass=false)
    {
        auto& G=Brass ? Trim : Wood;
        const auto X=(B-A).GetSafeNormal();
        const auto Y=FMath::Abs(X.Z)>.999 ? N : FVector::CrossProduct(Up,X).GetSafeNormal();
        const FVector Axis[]={B-A,Y*W,FVector::CrossProduct(X,Y)*H};
        const double Seed=Age.FRand()*6.;
        for (int K=0;K<3;++K)
        for (int S:{-1,1})
        {
            const auto U=Axis[K==0 ? 1 : 0];
            const auto V=Axis[K==2 ? 1 : 2]*(K==1 ? -S : S);
            const auto O=(A+B+Axis[K]*S-U-V)*.5;
            G.Grid(1,1,[&](double T,double R){
                const FVector P=O+T*U+R*V;
                auto Finish=Dye;
                if (Hinge && !Brass && P.Z<180.)
                {
                    // Persistent stain below the high-water mark. Modulate
                    // the edge in world space without changing the grain UVs.
                    const double H=P.Z+8.*FMath::Sin(.043*P.X+.029*P.Y);
                    const float WetEdge=1.-FMath::SmoothStep(90.,163.,H);
                    Finish*=FMath::Lerp(FLinearColor::White,FLinearColor(.47f,.66f,.68f),WetEdge);
                }
                G.Put(P,Finish,Brass ? 76 : 0,{Seed+T*U.Size()/52.,Seed+R*V.Size()/49.});
            });
        }
    };
    auto Finial=[&](FVector P)
    {
        struct Ring { double H,R; };
        static constexpr Ring Profile[]={{-4,9.1},{0,9.1},{1.4,7.4},{3,7.4},{4,9.2},{6,8.8},
            {7,6.3},{10,5.5},{12,6.8},{16,4.4},{19,.06}};
        Trim.Grid(10,12,[&](double U,double V){
            const auto& K=Profile[FMath::RoundToInt(10.*U)];
            const double A=-Circle*V;
            Trim.Put(P+Up*K.H+Rad(A)*(K.R*(1.+.065*FMath::Cos(A*6.))),
                K.H==4. || K.H>=16. ? Glint : K.H>6. ? Patina : Bronze,76,{V,U});
        });
    };
    auto Rail=[&](FVector A,FVector B,int Bays,bool End,bool Start=true)
    {
        const FVector D=(B-A)/Bays;
        Solid(A+Up*98.,B+Up*98.,13.,91.,true);
        Beam(A+Up*94.,B+Up*94.,11.,10.,Red);
        Beam(A+Up*86.,B+Up*86.,7.,4.,Bronze,true);
        Beam(A+Up*29.,B+Up*29.,7.,8.,Umber);
        for (int I=0;I<=Bays;++I)
        {
            const auto P=A+D*I;
            if ((I || Start) && (I<Bays || End))
            {
                Beam(P-Up*28.,P+Up*103.,13.,13.,Red);
                Beam(P+Up*9.,P+Up*15.,16.,16.,Patina,true);
                Finial(P+Up*102.);
            }
            if (I==Bays) break;
            const auto Mid=P+D*.5;
            for (double S:{-1.,1.})
            {
                const auto H=Mid+S*D*.31+Up*57.;
                Beam(Mid+Up*30.,H,5.,5.,Red);
                Beam(Mid+Up*84.,H,5.,5.,Red);
            }
            Beam(Mid+Up*31.,Mid+Up*85.,4.,4.,Bronze,true);
        }
    };
    for (const auto& R:Runs)
    {
        Moving=Hinge && &R==&First;
        const FVector A(R.X,R.Y,R.Z),Run(R.DX,R.DY,0),B=A+Run-Up*Rise*R.Steps;
        const auto Along=Run.GetSafeNormal(),Across=FVector::CrossProduct(Up,Along);
        const double Span=Run.Size()/R.Steps;
        Solid(A,B,250.,22.,false);
        for (int I=0;I<R.Steps;++I)
        {
            const auto P=A+(B-A)*(double(I)/R.Steps);
            const auto T=P+Along*(Span*.5)-Up*15.5;
            const auto L=P+Along*(Span-1.)-Up*11.;
            Beam(T-Across*125.,T+Across*125.,Span-.7,9.,Fir*Age.FRandRange(.79f,1.13f));
            Beam(L-Across*125.,L+Across*125.,3.,3.,I%4 ? Red : Bronze,I%4==0);
            const auto Back=P+Along*3.-Up*5.;
            Beam(Back-Across*123.,Back+Across*123.,5.,15.,Umber);
        }
        for (double S:{-1.,1.})
        {
            const auto J=Across*(S*116.);
            Beam(A+J-Up*26.,B+J-Up*26.,20.,33.,Umber);
            Beam(A+J-Up*4.,B+J-Up*4.,17.,7.,Red);
            Rail(A+J,B+J,R.Steps/4,true);
        }
        Beam(A-Up*34.,B-Up*34.,17.,26.,Umber);
        if (Moving)
        {
            // Reuse the same tread, lattice and rail builders in the same
            // seed order. Only this flight has a local frame at its axle.
            Swap(LeafBoards.S,Wood.S);
            Swap(LeafTrim.S,Trim.S);
            for (auto* G:{&LeafBoards,&LeafTrim})
            {
                G->S.SectionLocalBox.Init();
                for (auto& V:G->S.ProcVertexBuffer)
                {
                    V.Position-=Pivot;
                    G->S.SectionLocalBox+=V.Position;
                }
            }
            Moving=false;
        }
    }
    auto Landing=[&](double Y,double Z,double Length,double Right)
    {
        const FVector P(875.,Y,Z),Q(Right,Y,Z);
        Solid(P,Q,Length,24.,false);
        const int Count=FMath::CeilToInt(Length/27.);
        for (int I=0;I<Count;++I)
        {
            const auto J=N*(Length*((I+.5)/Count-.5))-Up*6.;
            Beam(P+J,Q+J,Length/Count-.8,12.,Fir*Age.FRandRange(.86f,1.21f));
        }
        for (double S:{-1.,1.})
        {
            const auto J=N*(S*(Length*.5-12.))-Up*28.;
            Beam(P+J,Q+J,24.,34.,Red);
            const FVector Top(West+S*JinCi::Jiechu::Offset,Y,Z-26.);
            if (Chutai) WindEye::StairTimber(Wood,Top,Age.FRand()*6.);
            else Beam({Top.X,Y,-705.},Top,29.,29.,Umber);
            if (ShoesReady)
            {
                const FVector Socket(Top.X,Y,-700.);
                WindEye::StairShoe(Stone,Trim,Leaves,Socket,Riverbed);
                if (Chutai) WindEye::SiltPlants(Stone,Leaves,Socket,Marsh);
                constexpr double R=JinCi::Jiechu::Footprint;
                Solid(Top-E*R,Top+E*R,2.*R,Top.Z+700.,true);
            }
            else Beam({Top.X,Y,-704.},{Top.X,Y,-625.},43.,43.,Patina,true);
            Beam(Top-Up*204.,Top+N*(Length*.5+66.),14.,17.,Red);
            Beam(Top-Up*204.,Top-N*(Length*.5+66.),14.,17.,Red);
            Beam(Top-Up*82.,Top-Up*64.,36.,36.,Bronze,true);
        }
    };
    Landing(North,TurnZ,250.,1125.);
    Landing(1450.,RestZ,110.,1125.);
    Landing(Foot,FootZ,250.,1216.);
    Rail({1125,2446,TurnZ},{884,2446,TurnZ},2,false,false);
    Rail({884,2446,TurnZ},{884,2205,TurnZ},2,false);
    Rail({884,695,FootZ},{884,454,FootZ},2,false,false);
    Rail({884,454,FootZ},{1210,454,FootZ},3,true);
    Rail({1116,695,FootZ},{1210,695,FootZ},1,true,false);
    for (double X:{884.,1116.})
    {
        Beam({X,1505,RestZ+94.},{X,1395,RestZ+94.},11.,10.,Red);
        Beam({X,1505,RestZ+29.},{X,1395,RestZ+29.},7.,8.,Umber);
        Solid({X,1505,RestZ+98.},{X,1395,RestZ+98.},13.,91.,true);
    }
    if (Hinge)
    {
        // Turned copper journals on the outer stringers. Lacquered rims,
        // verdigris in the recesses and a fluted end cap rotate together.
        struct FCollar { double Depth,Radius; FLinearColor Dye; };
        const FCollar Rings[]={{107.,11.,Patina},{120.,11.,Patina},{120.,18.,Bronze},
            {126.,18.,Glint},{128.,15.,Patina},{129.,15.,Bronze},{130.,16.,Glint},
            {132.,16.,Bronze},{132.,9.,Patina},{136.,8.,Glint},{137.,.1,Umber}};
        for (double Side:{-1.,1.})
            LeafTrim.Grid(10,32,[&](double T,double V){
                const auto& Ring=Rings[FMath::RoundToInt(T*10.)];
                const double A=V*Circle*Side;
                const auto Spoke=E*FMath::Cos(A)+Up*FMath::Sin(A);
                const double Flute=Ring.Depth>132. ? .065*FMath::Cos(A*8.) : 0.;
                LeafTrim.Put(N*(Side*Ring.Depth)+Spoke*(Ring.Radius*(1.+Flute)),Ring.Dye,76,{V,T});
            });
        Hinge->SetProcMeshSection(0,LeafBoards.S);
        Hinge->SetProcMeshSection(1,LeafTrim.S);
    }
    Mesh->SetProcMeshSection(0,Wood.S);
    Mesh->SetProcMeshSection(1,Trim.S);
    if (ShoesReady)
    {
        Mesh->SetMaterial(2,Limestone);
        Mesh->SetMaterial(3,Sedge);
        Mesh->SetProcMeshSection(2,Stone.S);
        Mesh->SetProcMeshSection(3,Leaves.S);
    }
    Frame->SetActorEnableCollision(false);
    Frame->SetActorHiddenInGame(true);
    NorthStair=Frame;
#if !UE_BUILD_SHIPPING
    int32 Bad=0;
    for (const auto* G:{&Wood,&Trim,&Stone,&Leaves,&LeafBoards,&LeafTrim})
        for (const auto& V:G->S.ProcVertexBuffer)
            if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero()) ++Bad;
    if (Chutai)
        UE_LOG(LogTemp,Display,TEXT("JC_CHUTAI posts=6 pads=60 blades=270"));
    if (NewFeet)
        UE_LOG(LogTemp,Display,TEXT("JC_JIECHU stone=%d sedge=%d ready=%d"),
            Stone.S.ProcIndexBuffer.Num()/3,Leaves.S.ProcIndexBuffer.Num()/3,int(ShoesReady));
    const int32 DrawWood=LeafBoards.S.ProcIndexBuffer.Num()/3,DrawMetal=LeafTrim.S.ProcIndexBuffer.Num()/3;
    if (Hinge)
        UE_LOG(LogTemp,Display,TEXT("JC_DIAOJIE boards=%d metal=%d boxes=%d"),DrawWood,DrawMetal,FlightBoxes.Num());
    UE_LOG(LogTemp,Display,TEXT("JC_ZHEJIE wood=%d fittings=%d boxes=%d invalid=%d"),
        Wood.S.ProcIndexBuffer.Num()/3+DrawWood,Trim.S.ProcIndexBuffer.Num()/3+DrawMetal,Bodies,Bad);
#endif
}
