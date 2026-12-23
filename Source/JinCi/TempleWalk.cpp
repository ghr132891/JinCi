#include "TempleWalk.h"
#include "Xianhuan.h"
#include "RiverNotes.h"
#include "PilgrimVisual.h"
#include "Sound/SoundWave.h"
#include "Kismet/GameplayStatics.h"
#include "ProfilingDebugging/CsvProfiler.h"
#include "GardenEdition.h"
#include "CypressSites.h"
#include "Lianqu.h"
#include "Shixia.h"
#include "GardenLife.h"
#include "DistantRange.h"
#include "Engine/Texture2D.h"
#include "ProceduralMeshComponent.h"
#include "GeomTools.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace WalkGarden
{
    // The painted atlas contains two rows of two flowers. Map one complete
    // row to the face, turning the border over the two raised wooden beads.
    struct FPaintedFascia
    {
        FProcMeshSection Mesh;
        int32 Beams=0,Flowers=0,Invalid=0;

        FPaintedFascia() { Mesh.bEnableCollision=false; }

        // A,B run along U, A,C along V. UE uses clockwise triangles.
        void Quad(FVector A,FVector B,FVector C,FVector D,FVector2D MinUV,FVector2D MaxUV,
                  uint8 Top,uint8 Bottom,double Left=1.,double Right=1.)
        {
            const int32 Start=Mesh.ProcVertexBuffer.Num();
            const FVector N=FVector::CrossProduct(B-A,C-A).GetSafeNormal();
            const FVector T=(B-A).GetSafeNormal();
            auto Add=[&](FVector P,double U,double V,uint8 Occlusion)
            {
                auto& Pt=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                Pt.Position=P;
                Pt.Normal=N;
                Pt.Tangent=FProcMeshTangent(T,false);
                Pt.UV0=FVector2D(U,V);
                Pt.Color=FColor(255,255,255,Occlusion);
                Mesh.SectionLocalBox+=P;
            };
            Add(A,MinUV.X,MinUV.Y,uint8(Top*Left));
            Add(B,MaxUV.X,MinUV.Y,uint8(Top*Right));
            Add(C,MinUV.X,MaxUV.Y,uint8(Bottom*Left));
            Add(D,MaxUV.X,MaxUV.Y,uint8(Bottom*Right));
            Mesh.ProcIndexBuffer.Append({Start,Start+2,Start+1,Start+1,Start+2,Start+3});
#if !UE_BUILD_SHIPPING
            if (N.IsNearlyZero() || FVector::DotProduct(N,FVector::CrossProduct(D-B,C-B))<=0 ||
                MaxUV.X<=MinUV.X || MaxUV.Y<=MinUV.Y) ++Invalid;
#endif
        }

        static double ReliefDepth(double Depth,double Height)
        {
            return FMath::Min(Depth*.16,Height*.027);
        }

        void Lay(FVector Centre,double Depth,double Width,double Height,bool SecondRow)
        {
            // An odd number of flowers centres a bloom on the building axis.
            const int32 Count=2*FMath::FloorToInt(Width/(2.*Height))+1;
            ++Beams;
            Flowers+=Count;
            const double V=SecondRow ? .5 : 0.;
            const double Half=Width*.5;
            const double Relief=ReliefDepth(Depth,Height);
            struct FStep { double Fraction,Inset; uint8 Light; };
            constexpr FStep Profile[]={
                {0,1.,180},{.038,.32,223},{.061,0,255},{.079,.02,255},
                {.105,.61,204},{.131,.62,208},{.153,.28,241},{.18,.42,234},
                {.82,.42,234},{.847,.28,241},{.869,.62,208},{.895,.61,204},
                {.921,.02,255},{.939,0,255},{.962,.32,223},{1,1.,180}
            };
            for (double S : {-1.,1.})
            {
                for (int32 I=1;I<UE_ARRAY_COUNT(Profile);++I)
                {
                    const FStep A=Profile[I-1],B=Profile[I];
                    auto Point=[&](double X,double Y,FStep Step)
                    {
                        return Centre+FVector(X*(Depth*.5-Relief*Step.Inset),Y*Half,
                                              (.5-Step.Fraction)*Height);
                    };
                    const double V0=V+A.Fraction*.5,V1=V+B.Fraction*.5;
                    if (S*Centre.X>0)
                    {
                        // Reuse the four painted cells in unequal runs. Keep all
                        // ridges on a common cut and shade both sides of it alike.
                        FRandomStream Wear(571*Count+Beams*37);
                        int32 Cell=SecondRow ? 2 : 0;
                        double Left=.73;
                        for (int32 First=0;First<Count;)
                        {
                            const int32 Run=FMath::Min(Count-First,Wear.RandRange(2,4));
                            const int32 Last=First+Run;
                            const double Right=Last==Count ? .73 : Wear.FRandRange(.68f,1.f);
                            const double L=S*(1.-2.*First/Count),R=S*(1.-2.*Last/Count);
                            const double U=(Cell%2)*.5,Row=(Cell/2)*.5;
                            Quad(Point(S,L,A),Point(S,R,A),Point(S,L,B),Point(S,R,B),
                                 {U,Row+A.Fraction*.5},{U+Run*.5,Row+B.Fraction*.5},
                                 A.Light,B.Light,Left,Right);
                            First=Last;
                            Left=Right;
                            Cell=((Cell^(Run%2))+Wear.RandRange(1,3))%4;
                        }
                    }
                    else
                    {
                        Quad(Point(S,S,A),Point(S,-S,A),Point(S,S,B),Point(S,-S,B),
                             {0,V0},{Count*.5,V1},A.Light,B.Light);
                    }
                    // The recessed end grain follows the same section as the long face.
                    const double Radius=Depth/(4.*Height);
                    Quad(Point(-S,S,A),Point(S,S,A),Point(-S,S,B),Point(S,S,B),
                         {.25-Radius,V0},{.25+Radius,V1},A.Light,B.Light);
                }
                // Soffit and top use the same centimetres per texel as the face.
                const double X=Depth*.5-Relief;
                const FVector P=Centre+FVector(0,0,S*Height*.5);
                const FVector U(0,Half,0),D(S*X,0,0);
                Quad(P-U+D,P+U+D,P-U-D,P+U-D,{0,V},{Count*.5,V+X/Height},198,198);
            }
        }
    };

    // Ordered convex rings keep the joints open down to the continuous walkable base.
    struct FPaver
    {
        FProcMeshSection Mesh;
        FRandomStream Stream;
        int32 Count=0,Slopes=0;
        bool DressSlope=false, DressCoping=false;

        explicit FPaver(int32 Seed) : Stream(Seed) { Mesh.bEnableCollision=false; }
        void Triangle(int32 A,int32 B,int32 C)
        {
            Mesh.ProcIndexBuffer.Append({A,C,B});
        }

        void Lay(FVector Centre,FVector U,FVector V,double HalfRun,double HalfWidth,bool Coping=false)
        {
            const double X=HalfRun-Stream.FRandRange(.63f,1.f);
            const double Y=Coping ? HalfWidth : HalfWidth-Stream.FRandRange(.65f,.91f);
            const double Seed=Stream.FRand();
            const double Tilt=Stream.FRandRange(-.11f,.11f);
            const double Top=1.12+.19*Seed;
            double Chips[4];
            for (double& Cut : Chips) Cut=Stream.FRandRange(1.4f,5.6f);
            const int Start=Mesh.ProcVertexBuffer.Num();
            auto Vertex=[&](double A,double B,double Z,FVector N,double Edge)
            {
                auto& Pt=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                Pt.Position=Centre+A*U+B*V+FVector::UpVector*(Z+Tilt*A/X);
                Pt.Normal=N.GetSafeNormal();
                Pt.Tangent.TangentX=FVector::VectorPlaneProject(FVector::ForwardVector,Pt.Normal).GetSafeNormal();
                Pt.UV0=FVector2D(Edge,Seed);
                Pt.Color=FColor::White;
                Mesh.SectionLocalBox+=Pt.Position;
            };
            const int Rings=Coping ? 4 : 3;
            for (int Ring=0;Ring<Rings;++Ring)
            {
                const int Layer=Ring-(Coping ? 1 : 0);
                const double Inset=Layer<=0 ? 0. : Layer==1 ? .92 : 3.1;
                const double H=Coping ? (Ring==0 ? -4.5 : Ring==1 ? 16.4 : 17.1+Top-(Ring==2 ? .34 : 0.)) :
                    (Ring==0 ? -.17 : Ring==1 ? Top-.22 : Top);
                const double Slope=Layer<0 ? 16. : Layer==0 ? (Coping ? 5.2 : 1.72) : Layer==1 ? .32 : 0.;
                for (int I=0;I<8;++I)
                {
                    const int Corner=I/2;
                    const int A=(Corner==0 || Corner==3) ? -1 : 1;
                    const int B=Corner<2 ? -1 : 1;
                    const bool OnU=I%4==1 || I%4==2;
                    const double Cut=Chips[Corner];
                    const FVector Out=OnU ? B*V+.21*A*U : A*U+.21*B*V;
                    const auto Lip=DressCoping && Coping ? JinCi::Shixia::Profile(Ring,Cut,Seed) :
                        JinCi::Shixia::Lip{Inset,H,Slope};
                    Vertex(A*(X-Lip.Inset-(OnU ? Cut : 0.)),B*(Y-Lip.Inset-(OnU ? 0. : Cut)),Lip.Height,
                           FVector::UpVector+Lip.Lean*Out,Lip.Inset);
                }
            }
            const int Cap=Start+8*(Rings-1);
            Vertex(0,0,Top+.09+(Coping ? 17.1 : 0.),FVector::UpVector,FMath::Min(X,Y));
            for (int I=0;I<8;++I)
            {
                const int A=Start+I, B=Start+(I+1)%8;
                for (int Offset=0;Offset<8*(Rings-1);Offset+=8)
                {
                    Triangle(A+Offset,B+Offset,B+Offset+8);
                    Triangle(A+Offset,B+Offset+8,A+Offset+8);
                }
                Triangle(Cap+8,Cap+I,Cap+(I+1)%8);
            }
            ++Count;
        }

        // Channel copings use centimetres. U runs along the water and V
        // points west. The narrow edge facing the channel carries the brass.
        // Extend the coping's wet limestone over the exposed part of the ramp.
        // Distances run from the crest towards the water. The sheet ends 11 cm
        // from the crest at Z=-6. Carry the last row below it to hide the join.
        void WetSlope(double Crest,double StartY,double EndY,double Bank,double Seed)
        {
            constexpr double D[]={-7.,0.,1.4,11.,16.};
            constexpr double H[]={.19,.23,-.54,-5.91,-9.25};
            constexpr double Lean[]={0.,.17,.53,.58,.6};
            constexpr double Edge[]={1.6,1.4,1.35,.25,.12};
            const double Along[]={StartY,StartY+1.6,EndY-1.6,EndY};
            const int32 Start=Mesh.ProcVertexBuffer.Num();
            for (int I=0;I<5;++I)
            {
                for (int J=0;J<4;++J)
                {
                    const bool Joint=J==0 || J==3;
                    const double Lift=Joint ? 0. : .07+.08*Seed;
                    auto& Pt=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                    Pt.Position=FVector(Crest+Bank*D[I],Along[J],H[I]+Lift);
                    Pt.Normal=FVector(Bank*Lean[I],Joint ? (J==0 ? -.085 : .085) : 0.,1.).GetSafeNormal();
                    Pt.Tangent.TangentX=FVector::VectorPlaneProject(FVector::ForwardVector,Pt.Normal).GetSafeNormal();
                    Pt.UV0=FVector2D(Joint ? 0. : Edge[I],Seed);
                    Pt.Color=FColor::White;
                    Mesh.SectionLocalBox+=Pt.Position;
                    if (!I || !J) continue;
                    const int32 A=Start+4*(I-1)+J-1;
                    const int32 B=A+(Bank>0. ? 4 : 1),C=A+(Bank>0. ? 1 : 4);
                    Triangle(A,B,A+5);
                    Triangle(A,A+5,C);
                }
            }
            ++Slopes;
        }

        void ChannelCap(double CentreX,double StartY,double EndY,double Bank,bool HasMetal)
        {
            constexpr int32 Corners=12;
            const FVector Centre(CentreX,(StartY+EndY)*.5,0.);
            const FVector U=FVector::RightVector,V=-FVector::ForwardVector,Up=FVector::UpVector;
            const double X=(EndY-StartY)*.5-Stream.FRandRange(.23f,.38f);
            const double Y=10.;
            const double Seed=Stream.FRand();
            const double Top=HasMetal ? 3.47+.05*Seed : 3.28+.31*Seed;
            const double Tilt=HasMetal ? .025 : .11;
            const double Slope=Stream.FRandRange(-1.f,1.f)*Tilt;
            const int32 Start=Mesh.ProcVertexBuffer.Num();
            auto Add=[&](double A,double B,double Z,FVector Normal,double Edge)
            {
                auto& Pt=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                Pt.Position=Centre+A*U+B*V+Up*(Z+Slope*A/X);
                Pt.Normal=Normal.GetSafeNormal();
                Pt.Tangent.TangentX=FVector::VectorPlaneProject(U,Pt.Normal).GetSafeNormal();
                Pt.UV0=FVector2D(Edge,Seed);
                Pt.Color=FColor::White;
                Mesh.SectionLocalBox+=Pt.Position;
            };
            double Chips[4],Wear[Corners];
            for (double& D:Chips) D=Stream.FRandRange(.55f,1.87f);
            for (double& D:Wear) D=Stream.FRandRange(.54f,1.36f);
            for (int Ring=0;Ring<4;++Ring)
            {
                // Follow each long arris through two intermediate wear samples.
                for (int I=0;I<Corners;++I)
                {
                    const int J=I%6;
                    const double B=I<6 ? -1. : 1.;
                    const double A=J<3 ? B : -B;
                    const bool End=J==0 || J==5;
                    const bool Middle=J==2 || J==3;
                    const bool Seat=HasMetal && B*Bank<0.;
                    const double Chip=Chips[(I/6)*2+(J>=3 ? 1 : 0)]*(Seat ? .54 : 1.);
                    const double Erosion=Seat ? .31 : Wear[I];
                    const double Inset=Ring<2 ? 0. : Ring==2 ? .42*Erosion : Erosion;
                    const double H=Ring==0 ? -.24 : Ring==1 ? Top-.76*Erosion :
                        Ring==2 ? Top-.145*Erosion : Top;
                    const double Along=Middle ? .36*X : X-Inset-(End ? 0. : Chip);
                    const double Across=Y-Inset-(End ? Chip : 0.);
                    const FVector Out=End ? A*U+.2*B*V : B*V+(Middle ? 0. : .23)*A*U;
                    const double Lean=Ring==0 ? 7. : Ring==1 ? 2.8 : Ring==2 ? .56 : .025;
                    Add(A*Along,B*Across,H,Up+Out*Lean,Ring==3 ? 1.68 : Inset);
                }
            }
            const int Cap=Start+3*Corners;
            Add(0.,0.,Top,Up,Y);
            for (int I=0;I<Corners;++I)
            {
                const int A=Start+I,B=Start+(I+1)%Corners;
                for (int J=0;J<3*Corners;J+=Corners)
                {
                    Triangle(A+J,B+J,B+J+Corners);
                    Triangle(A+J,B+J+Corners,A+J+Corners);
                }
                Triangle(Cap+Corners,Cap+I,Cap+(I+1)%Corners);
            }
            ++Count;
            if (DressSlope) WetSlope(CentreX+Bank*15.,StartY,EndY,Bank,Seed);
        }

        void ChannelBank(double CentreX,double Bank)
        {
            for (int I=0;I<8;++I)
                ChannelCap(CentreX,(I-4)*130.,(I-3)*130.,Bank,true);
            for (double Side:{-1.,1.})
            {
                double From=520.;
                for (int I=1;I<=15;++I)
                {
                    const double To=I==15 ? 2490. : 520.+1970.*I/15.+Stream.FRandRange(-9.f,9.f);
                    ChannelCap(CentreX,Side<0 ? -To : From,Side<0 ? -From : To,Bank,false);
                    From=To;
                }
            }
        }

        // The stone carries the load. Seat each worn strip slightly below its
        // surface, with a narrow bevel and two shallow hammered heads.
        void Copper(FVector Centre,FVector U,double Length,double Width)
        {
            const FVector Up=FVector::UpVector,V=FVector::CrossProduct(Up,U);
            const double X=Length*.5-Stream.FRandRange(.17f,.33f);
            const double Y=Width*.5-Stream.FRandRange(.01f,.07f);
            const double Rise=Stream.FRandRange(.38f,.49f);
            auto Add=[&](double A,double B,double Z,FVector Normal)
            {
                auto& Pt=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                Pt.Position=Centre+U*A+V*B+Up*Z;
                Pt.Normal=Normal.GetSafeNormal();
                Pt.Tangent.TangentX=FVector::VectorPlaneProject(U,Pt.Normal).GetSafeNormal();
                Pt.UV0=FVector2D(A,B);
                Pt.Color=FColor::White;
                Mesh.SectionLocalBox+=Pt.Position;
            };
            const int32 Start=Mesh.ProcVertexBuffer.Num();
            for (int Ring=0;Ring<3;++Ring)
            {
                const double Inset=Ring==2 ? .29 : Ring==1 ? .045 : 0.;
                const double H=Ring==2 ? Rise : Ring==1 ? Rise-.21 : -.12;
                for (int I=0;I<8;++I)
                {
                    const double A=I<2 || I>=6 ? -1. : 1.,B=I<4 ? -1. : 1.;
                    const bool End=I%4==0 || I%4==3;
                    const FVector Out=End ? A*U+.21*B*V : B*V+.21*A*U;
                    Add(A*(X-Inset-(End ? 0. : .37)),B*(Y-Inset-(End ? .37 : 0.)),H,
                        Up+Out*(Ring==0 ? 5. : Ring==1 ? 1.25 : .04));
                }
            }
            Add(0,0,Rise,Up);
            for (int I=0;I<8;++I)
            {
                const int A=Start+I,B=Start+(I+1)%8;
                for (int J:{0,8})
                {
                    Triangle(A+J,B+J,B+J+8);
                    Triangle(A+J,B+J+8,A+J+8);
                }
                Triangle(Start+24,A+16,B+16);
            }
            for (double Sign:{-1.,1.})
            {
                const int32 Head=Mesh.ProcVertexBuffer.Num();
                const double Along=Sign*(X-Stream.FRandRange(3.9f,4.6f));
                const double Across=Stream.FRandRange(-.09f,.09f);
                const double R=Stream.FRandRange(.62f,.76f);
                Add(Along,Across,Rise+.21,Up);
                for (int I=0;I<8;++I)
                {
                    const double Angle=I*UE_DOUBLE_PI*.25;
                    const double C=FMath::Cos(Angle),S=FMath::Sin(Angle);
                    Add(Along+C*R,Across+S*R,Rise-.018,Up+(U*C+V*S)*1.6);
                }
                for (int I=0;I<8;++I) Triangle(Head,Head+1+I,Head+1+(I+1)%8);
            }
            ++Count;
        }

        void Strip(double Length,double Width,int Lanes,bool Vertical)
        {
            const FVector U=Vertical ? FVector::RightVector : FVector::ForwardVector;
            const FVector V=FVector::CrossProduct(FVector::UpVector,U);
            const int N=FMath::Max(1,FMath::RoundToInt(Length/166.));
            const double Unit=Length/N, Step=Width/Lanes;
            for (int Lane=0;Lane<Lanes;++Lane)
            {
                const int Shift=Lane%2;
                double A=0;
                for (int I=1;I<=N+Shift;++I)
                {
                    const double B=I==N+Shift ? Length : (I-.5*Shift)*Unit+Stream.FRandRange(-13.f,13.f);
                    Lay(U*((A+B-Length)*.5)+V*((Lane+.5)*Step-Width*.5),U,V,(B-A)*.5,Step*.5);
                    A=B;
                }
            }
        }
    };

    // Tablet coordinates in cm, right and down as read from the pool.
    // The two verticals and the connected right radical share a single section.
    // Triangulate the face before expanding the rounded edge into the slate.
    static bool CastGui(FProcMeshSection& Mesh)
    {
        const TArray<FVector2D> Outlines[]={
            {
                {-47.6,-50.1},{-45.7,-50.5},{-40.1,-48.7},{-38.6,-46.5},
                {-39.7,-38.8},{-40.2,-9.2},{-39.8,22.6},{-40.7,29.5},
                {-43.4,32.2},{-46.3,28.7},{-47.1,25.8},{-46.3,-9.7},
                {-46.6,-41.8}
            },
            {
                {-28.8,-68.9},{-27.2,-69.5},{-21.8,-68.2},{-18.1,-65.8},
                {-18.7,-62.9},{-20.0,-59.8},{-20.4,-12.7},{-20.9,7.4},
                {-22.0,18.5},{-24.6,28.3},{-28.5,37.9},{-34.6,46.9},
                {-42.3,53.7},{-44.7,53.2},{-39.1,45.6},{-34.3,36.7},
                {-30.7,26.5},{-28.6,16.2},{-27.6,6.3},{-27.1,-26.1},
                {-27.3,-60.8}
            },
            {
                {-8.8,-50.1},{1.8,-49.5},{33.2,-50.5},{39.6,-51.6},
                {43.0,-54.9},{46.1,-54.2},{52.5,-49.0},{52.4,-46.9},
                {48.0,-43.1},{47.6,-6.8},{48.1,26.2},{47.8,33.3},
                {43.8,37.3},{40.4,37.0},{39.6,31.7},{4.2,32.1},
                {-4.2,33.0},{-8.7,30.1},{-10.0,26.5},{1.7,27.1},
                {39.8,26.0},{39.8,-7.6},{5.0,-6.7},{-2.2,-5.9},
                {-6.8,-8.4},{-7.8,-12.1},{2.0,-11.6},{39.8,-12.7},
                {39.8,-45.6},{4.2,-44.4},{-2.7,-43.2},{-7.8,-46.3}
            }
        };
        Mesh.bEnableCollision=false;
        auto Triangle=[&](int32 A,int32 B,int32 C)
        {
            Mesh.ProcIndexBuffer.Append({A,C,B});
        };
        for (const auto& Face:Outlines)
        {
            const int32 Count=Face.Num();
            const int32 Start=Mesh.ProcVertexBuffer.Num();
            TArray<FVector2D> Cap;
            if (!FGeomTools2D::TriangulatePoly(Cap,Face,true) || Cap.Num()!=(Count-2)*3)
                return false;
            // In world space right is +Y and down is -X. The lower edge is
            // buried 3 mm in the 16.5 cm tablet, so no underside is visible.
            // Run is measured along the cross-section from the top. Use it
            // for UVs so oxide and pitting keep their scale down the bevel.
            struct FProfile { double Offset,Height,Slope,Run; };
            constexpr FProfile Rings[]={{1.55,16.20,5.5,2.983},{1.22,17.52,1.72,1.623},
                                        {.57,18.28,.69,.623},{0.,18.53,0.,0.}};
            for (const auto& Ring:Rings)
            {
                for (int32 I=0;I<Count;++I)
                {
                    const FVector2D P=Face[I];
                    const FVector2D A=(P-Face[(I+Count-1)%Count]).GetSafeNormal();
                    const FVector2D B=(Face[(I+1)%Count]-P).GetSafeNormal();
                    const FVector2D Dir=(A+B).GetSafeNormal();
                    const FVector Out(Dir.X,Dir.Y,0.);
                    const double Miter=1./FMath::Max(.63,Dir|A);
                    auto& Vertex=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                    Vertex.Position=FVector(-P.Y,P.X,Ring.Height)+Out*(Miter*Ring.Offset);
                    Vertex.Normal=(FVector::UpVector+Out*Ring.Slope).GetSafeNormal();
                    Vertex.Tangent.TangentX=FQuat::FindBetweenNormals(FVector::UpVector,Vertex.Normal).RotateVector(FVector::RightVector);
                    Vertex.UV0=(P+FVector2D(Dir.Y,-Dir.X)*(Miter*Ring.Run))/100.;
                    Vertex.Color=FColor::White;
                    Mesh.SectionLocalBox+=Vertex.Position;
                }
            }
            const int32 Top=Start+(UE_ARRAY_COUNT(Rings)-1)*Count;
            for (int32 Row=Start;Row<Top;Row+=Count)
                for (int32 I=0;I<Count;++I)
                {
                    const int32 A=Row+I, B=Row+(I+1)%Count;
                    Triangle(A,B,B+Count);
                    Triangle(A,B+Count,A+Count);
                }
            for (int32 I=0;I<Cap.Num();I+=3)
                Triangle(Top+Face.Find(Cap[I]),Top+Face.Find(Cap[I+1]),Top+Face.Find(Cap[I+2]));
        }
        return true;
    }

    enum Form { Block, RoundPost, Bead, Roof, Eaves, Shades, Colonnade, Pagoda, Pavilion,
                Doors, Lamp, Vessel, Inscription, TunnelArch, ShapeCount, CopingTile=ShapeCount };
    enum Tint { Bank, Chalk, SlateTrim, Cedar, Planks, Scroll, Brass, InlaidJade, Ink, Flame, Spring, Native, CourtStone, Limewash, WornBrass, InkStone, TintCount };
    // The arch and steles share finishes but have different material orders.
    // Keep the source set intact if a slot or a replacement is missing.
    static void WeatherCourt(UInstancedStaticMeshComponent& Mesh)
    {
        struct FFinish { const TCHAR* Source; const TCHAR* Path; };
        static constexpr FFinish Finishes[]={
            {TEXT("M_Ritual_Stone"),TEXT("/Game/Tongxiu/M_TongxiuStone.M_TongxiuStone")},
            {TEXT("M_Pilgrim_Bronze"),TEXT("/Game/Tongxiu/M_TongxiuBronze.M_TongxiuBronze")},
            {TEXT("M_Ritual_Carving"),TEXT("/Game/Tongxiu/M_TongxiuCarving.M_TongxiuCarving")},
            {TEXT("M_Pilgrim_Lacquer"),TEXT("/Game/Tongxiu/M_TongxiuLacquer.M_TongxiuLacquer")}
        };
        int32 Slots[UE_ARRAY_COUNT(Finishes)];
        UMaterialInterface* Materials[UE_ARRAY_COUNT(Finishes)];
        for (int32 I=0;I<int32(UE_ARRAY_COUNT(Finishes));++I)
        {
            Slots[I]=INDEX_NONE;
            for (int32 S=0;S<Mesh.GetNumMaterials();++S)
                if (GetNameSafe(Mesh.GetMaterial(S))==Finishes[I].Source) { Slots[I]=S; break; }
            if (Slots[I]==INDEX_NONE) return;
            Materials[I]=LoadObject<UMaterialInterface>(nullptr,Finishes[I].Path,nullptr,LOAD_NoWarn);
            if (!Materials[I]) return;
        }
        for (int32 I=0;I<int32(UE_ARRAY_COUNT(Finishes));++I)
            Mesh.SetMaterial(Slots[I],Materials[I]);
#if !UE_BUILD_SHIPPING
        UE_LOG(LogTemp,Display,TEXT("JC_TONGXIU mesh=%s stone=%s bronze=%s carving=%s lacquer=%s"),
            *GetNameSafe(Mesh.GetStaticMesh()),*GetNameSafe(Mesh.GetMaterial(Slots[0])),
            *GetNameSafe(Mesh.GetMaterial(Slots[1])),*GetNameSafe(Mesh.GetMaterial(Slots[2])),
            *GetNameSafe(Mesh.GetMaterial(Slots[3])));
#endif
    }

    constexpr int WalkBatchCount=(int(CopingTile)+1)*int(TintCount);
    const FVector Base(0,0,3600);
}

ATempleWalk::ATempleWalk()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Approach")));
    if (IsRunningCommandlet() && (FParse::Param(FCommandLine::Get(),TEXT("JinCiImportGrotto"))
        || FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim")))) return;
    for (const TCHAR* Name : {TEXT("/Engine/BasicShapes/Cube"),TEXT("/Engine/BasicShapes/Cylinder"),
         TEXT("/Engine/BasicShapes/Sphere"),TEXT("/Game/Detail/Geometry/SM_XianDian_Roof"),
         TEXT("/Game/Detail/Geometry/SM_ShengMu_Eaves"),TEXT("/Game/Detail/Geometry/SM_Shades"),
         TEXT("/Game/Detail/Geometry/SM_North_Gallery"),TEXT("/Game/Detail/Geometry/SM_North_Pavilion"),
         TEXT("/Game/Detail/Geometry/SM_South_Pavilion"),TEXT("/Game/Detail/Geometry/SM_ShengMu_Doors"),
         TEXT("/Game/Grotto/SM_Lamp"),TEXT("/Game/Grotto/SM_Cup"),TEXT("/Game/Grotto/SM_Stele"),
         TEXT("/Game/Grotto/SM_Arch")})
    {
        // These meshes are also used by the main court. Only the walk
        // gets distance tiers. Keep its original paths as a fallback.
        if (JinCiGarden::Variant().Guihuan && !IsRunningCommandlet())
        {
            const int Type=Shapes.Num();
            if (JinCiGarden::Variant().Taimu && (Type==WalkGarden::Inscription || Type==WalkGarden::TunnelArch))
            {
                const bool Arch=Type==WalkGarden::TunnelArch;
                const TCHAR* Copy=Arch ? TEXT("/Game/Taimu/SM_TaimuArch.SM_TaimuArch") :
                    TEXT("/Game/Taimu/SM_TaimuStele.SM_TaimuStele");
                if (auto* Tiered=LoadObject<UStaticMesh>(nullptr,Copy,nullptr,LOAD_NoWarn);
                    Tiered && Tiered->GetStaticMaterials().Num()==(Arch ? 7 : 5) && Tiered->GetNumLODs()==3)
                {
                    Shapes.Add(Tiered);
                    continue;
                }
            }
            const bool Jinglang=JinCiGarden::Variant().Jinglang;
            const TCHAR* Path=Jinglang && Type==WalkGarden::Eaves ? TEXT("/Game/Jinglang/SM_JinglangEaves.SM_JinglangEaves") :
                Jinglang && Type==WalkGarden::Colonnade ? TEXT("/Game/Jinglang/SM_JinglangGallery.SM_JinglangGallery") :
                Type==WalkGarden::Pagoda ? TEXT("/Game/Guihuan/SM_GuihuanNorth.SM_GuihuanNorth") :
                Type==WalkGarden::Pavilion ? TEXT("/Game/Guihuan/SM_GuihuanSouth.SM_GuihuanSouth") :
                Type==WalkGarden::Roof ? TEXT("/Game/Guihuan/SM_GuihuanRoof.SM_GuihuanRoof") :
                Type==WalkGarden::Shades ? TEXT("/Game/Guihuan/SM_GuihuanLights.SM_GuihuanLights") : nullptr;
            if (Path)
                if (auto* Tiered=LoadObject<UStaticMesh>(nullptr,Path,nullptr,LOAD_NoWarn);
                    Tiered && Tiered->GetStaticMaterials().Num()==(Type==WalkGarden::Colonnade ? 7 : 6))
                {
                    Shapes.Add(Tiered);
                    continue;
                }
        }
        ConstructorHelpers::FObjectFinder<UStaticMesh> Asset(Name);
        Shapes.Add(Asset.Object);
    }
    for (const TCHAR* Name : {TEXT("/Game/Detail/Materials/M_Bank"),TEXT("/Game/Detail/Materials/M_Plaster"),
         TEXT("/Game/Detail/Materials/M_Coping"),TEXT("/Game/Detail/Materials/M_Posts"),
         TEXT("/Game/Detail/Materials/M_Boards"),TEXT("/Game/Detail/Materials/M_Scroll"),
         TEXT("/Game/Blockout/MI_Gold"),TEXT("/Game/Blockout/MI_Jade"),TEXT("/Game/Blockout/MI_Ink"),
         TEXT("/Game/Grotto/M_Grotto_Radiance"),TEXT("/Game/Detail/Materials/M_Spring")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Surface(Name);
        Surfaces.Add(Surface.Object);
    }
}

void ATempleWalk::GuardCypresses(const TArray<FVector>& Points,const TArray<FVector>& Gate,const TArray<FVector>& North,
                          const TArray<FVector>& Ginkgo)
{
    if (GuardedTrees || Points.Num()!=10) return;
    GuardedTrees=true;
    // The walk owns these, so unloading the courtyard releases them even
    // when the cosmetic foliage buffers are kept for a return visit.
    const FTransform Space=GetActorTransform();
    auto Install=[&](const TArray<FVector>& Axes,bool Entry,double OldScale=0.)
    {
        int32 Registered=0;
        for (int32 Root=0;Root+4<Axes.Num();Root+=5)
        for (int32 K=0;K<4;++K)
        {
            const FVector A=Axes[Root+K], B=Axes[Root+K+1];
            const double Height=(Axes[Root+4].Z-Axes[Root].Z)*1.5;
            constexpr double RindRadii[]={69.,60.,54.,49.};
            const double Radius=OldScale>0. ? OldScale*RindRadii[K] : Entry ? Height*(.0445-K*.0068) : 18.-K*2.75;
            auto* Bole=NewObject<UCapsuleComponent>(this);
            Bole->SetupAttachment(RootComponent);
            Bole->SetMobility(EComponentMobility::Movable);
            Bole->InitCapsuleSize(Radius,Radius+(B-A).Size()*.5);
            Bole->SetRelativeTransform(FTransform(FRotationMatrix::MakeFromZ(B-A).ToQuat(),(A+B)*.5)
                .GetRelativeTransform(Space));
            Bole->SetCanEverAffectNavigation(false);
            Bole->SetGenerateOverlapEvents(false);
            Bole->CanCharacterStepUpOn=ECB_No;
            Bole->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Bole->SetCollisionResponseToAllChannels(ECR_Ignore);
            Bole->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
            Bole->RegisterComponent();
            Parts.Add(Bole);
            if (Bole->IsRegistered() && Bole->GetCollisionResponseToChannel(ECC_Pawn)==ECR_Block &&
                Bole->GetCollisionResponseToChannel(ECC_Camera)==ECR_Ignore) ++Registered;
        }
        return Registered;
    };
    if (Ginkgo.Num()==10)
    {
        const int32 Guards=Install(Ginkgo,true);
        UE_LOG(LogTemp,Display,TEXT("JC_GINKGO trees=2 guards=%d camera=0"),Guards);
    }
    const int32 South=Install(Points,false);
    UE_LOG(LogTemp,Display,TEXT("JC_QUANBAI trees=2 guards=%d camera=0"),South);
    if (Gate.Num()==20)
    {
        const int32 Entry=Install(Gate,true);
        UE_LOG(LogTemp,Display,TEXT("JC_MENBAI trees=4 guards=%d camera=0"),Entry);
    }
    if (North.Num()==10)
    {
        const int32 Pavilion=Install(North,true);
        UE_LOG(LogTemp,Display,TEXT("JC_TINGBAI trees=2 guards=%d camera=0"),Pavilion);
    }
    if (JinCiGarden::Variant().Rangbai)
    {
        int32 Large=0;
        for (int32 Id:JinCiGarden::PondCypresses)
        {
            TArray<FVector> Axes;
            const auto Pose=JinCiGarden::CypressPose(Id,JinCiGarden::Variant().Taigen);
            for (const FVector& P:JinCiGarden::RindAxis) Axes.Add(Pose.TransformPosition(P));
            Large+=Install(Axes,false,JinCiGarden::CypressScale(Id));
        }
        UE_LOG(LogTemp,Display,TEXT("JC_RANGBAI trees=2 guards=%d camera=0"),Large);
    }
}

bool ATempleWalk::Ready() const
{
    if (!Built || Shapes.Num()!=WalkGarden::ShapeCount || Surfaces.Num()!=WalkGarden::Native ||
        Shapes.Contains(nullptr) || Surfaces.Contains(nullptr) || GroundCount<22) return false;
    for (const auto* Part : Parts)
    {
        if (!IsValid(Part) || !Part->IsRegistered()) return false;
        if (const auto* Mesh=Cast<UStaticMeshComponent>(Part); Mesh && !Mesh->GetStaticMesh()) return false;
    }
    return true;
}

// Read the actual component after the lesson has animated. Keep this independent
// of wake emission, so standing at the lip still shows the puppet moving.
void ATempleWalk::ReflectPaper(const FTransform& Pose)
{
    if (!ApronWater) return;
    const FVector Foot=Pose.GetLocation();
    const FVector Y=Pose.GetUnitAxis(EAxis::Y), Z=Pose.GetUnitAxis(EAxis::Z);
    static const FName Origin(TEXT("PaperFoot")), Width(TEXT("PaperY")), Height(TEXT("PaperZ"));
    ApronWater->SetVectorParameterValue(Origin,FLinearColor(Foot));
    ApronWater->SetVectorParameterValue(Width,FLinearColor(Y));
    ApronWater->SetVectorParameterValue(Height,FLinearColor(Z));
#if !UE_BUILD_SHIPPING
    static const bool Verify=FParse::Param(FCommandLine::Get(),TEXT("JinCiTest")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")) || FParse::Param(FCommandLine::Get(),TEXT("JinCiBench"));
    if (Verify && (PaperFrames++%30)==0)
    {
        const FVector Front=FVector::CrossProduct(Y,Z);
        UE_LOG(LogTemp,Display,TEXT("JC_YINGLING x=%.1f y=%.1f z=%.2f nx=%.4f ny=%.4f roll=%.4f"),
            Foot.X,Foot.Y,Foot.Z,Front.X,Front.Y,Y.Z);
    }
#endif
}

void ATempleWalk::PrintRipple(FVector Scroll)
{
    if (!ApronWater || !HasPrintWave) return;
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLianguangStudy")) &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiLianguangStill"))) return;
#endif
    // The scroll is on the dry rim. Start just inside the closest wet edge.
    const FVector2D Limit=ApronSpan-FVector2D(12.,12.);
    PrintWave=FLinearColor(FMath::Clamp(Scroll.X-ApronCentre.X,-Limit.X,Limit.X),
        FMath::Clamp(Scroll.Y-ApronCentre.Y,-Limit.Y,Limit.Y),0.f,0.f);
}

void ATempleWalk::MissedEcho(FVector Origin)
{
    if (!ApronWater || !HasLessonPulse) return;
    LessonPulse=FLinearColor(Origin.X-ApronCentre.X,Origin.Y-ApronCentre.Y,0.f,0.f);
}

// Cosmetic displacement only. Pausing and leaving the approach do not
// create a new footfall or write any progress to the player's journal.
void ATempleWalk::UpdateApron(FVector Position,bool Grounded,float Dt)
{
    if (!ApronWater || Dt<=0) return;
    if (PrintWave.B>=0.f)
    {
        static const FName Parameter(TEXT("PrintWave"));
        PrintWave.B+=Dt;
        if (PrintWave.B>=1.35f) PrintWave.B=-1.f;
        ApronWater->SetVectorParameterValue(Parameter,PrintWave);
#if !UE_BUILD_SHIPPING
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLianguangStudy")))
        {
            const auto Actual=ApronWater->K2_GetVectorParameterValue(Parameter);
            UE_LOG(LogTemp,Display,TEXT("JC_LIANGUANG_WAVE x=%.1f y=%.1f age=%.4f"),Actual.R,Actual.G,Actual.B);
        }
#endif
    }
    if (LessonPulse.B>=0.f)
    {
        static const FName Parameter(TEXT("LessonPulse"));
        LessonPulse.B+=Dt;
        if (LessonPulse.B>=1.02f) LessonPulse.B=-1.f;
        ApronWater->SetVectorParameterValue(Parameter,LessonPulse);
#if !UE_BUILD_SHIPPING
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiJinglanStudy")))
        {
            const auto Actual=ApronWater->K2_GetVectorParameterValue(Parameter);
            UE_LOG(LogTemp,Display,TEXT("JC_JINGLAN_PULSE x=%.1f y=%.1f time=%.4f"),
                Actual.R,Actual.G,Actual.B);
        }
#endif
    }
    const FVector2D Here(Position.X-ApronCentre.X,Position.Y-ApronCentre.Y);
    const bool Wet=Grounded && FMath::Abs(Here.X)<ApronSpan.X-5. && FMath::Abs(Here.Y)<ApronSpan.Y-5.;
    const bool Emit=Wet && (!InApron || FVector2D::DistSquared(LastStep,Here)>=88.*88.);
    InApron=Wet;
    if (!Emit && Wake[0].B<0 && Wake[1].B<0) return;
    static const FName StepNames[]={TEXT("StepA"),TEXT("StepB")};
    for (int32 I=0;I<2;++I)
    {
        auto& Wave=Wake[I];
        if (Emit && NextWake==I)
        {
            Wave=FLinearColor(Here.X,Here.Y,0.f,0.f);
            LastStep=Here;
#if !UE_BUILD_SHIPPING
            static const bool Verify=FParse::Param(FCommandLine::Get(),TEXT("JinCiTest"));
            if (Verify) UE_LOG(LogTemp,Display,TEXT("JC_JIANBO_STEP slot=%d x=%.1f y=%.1f"),I,Here.X,Here.Y);
#endif
        }
        else if (Wave.B>=0)
        {
            Wave.B+=Dt;
            if (Wave.B>=.94f) Wave.B=-1.f;
        }
        else continue;
        ApronWater->SetVectorParameterValue(StepNames[I],Wave);
#if !UE_BUILD_SHIPPING
        if (ApronControl) ApronControl->SetVectorParameterValue(StepNames[I],Wave);
#endif
    }
    if (Emit) NextWake=1-NextWake;
}

#if !UE_BUILD_SHIPPING
CSV_DEFINE_CATEGORY(JinCiWater,true);

// Both meshes stay registered during the paired capture. Toggle just the
// shadow source, leaving the visible pass, water and vegetation untouched.
void ATempleWalk::ProfileRoofs(bool Simplify)
{
    if (RoofBodies.Num()!=2 || RoofProxies.Num()!=2)
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL roof casters not loaded"));
        return;
    }
    if (bool(RoofProxies[0]->CastShadow)==Simplify) return;
    for (int32 I=0;I<2;++I)
    {
        RoofBodies[I]->SetCastShadow(!Simplify);
        RoofProxies[I]->SetCastShadow(Simplify);
        check(RoofBodies[I]->CastShadow!=RoofProxies[I]->CastShadow);
    }
    UE_LOG(LogTemp,Display,TEXT("JC_ROOF_PAIR proxy=%d sources=2"),int32(Simplify));
}

bool ATempleWalk::ProfileApron(int32 Frame,bool Shadows)
{
    if (!ApronSheet || !ApronWater)
    {
        if (!Frame) UE_LOG(LogTemp,Error,TEXT("JC_FAIL no apron for paired profile"));
        return false;
    }
    UMaterialInterface* Control=Shadows ? static_cast<UMaterialInterface*>(ApronWater.Get()) :
        ApronControl ? static_cast<UMaterialInterface*>(ApronControl.Get()) : Surfaces[WalkGarden::Spring].Get();
    return ProfileWater(Frame,ApronSheet,Control,ApronWater.Get());
}

void ATempleWalk::ProfileTiles(int32 Frame)
{
    if (!TilePanel || PlainTiles.Num()!=(JinCiGarden::Variant().Tongqin ? 1 : 3))
    {
        if (!Frame) UE_LOG(LogTemp,Error,TEXT("JC_FAIL incomplete tile comparison"));
        return;
    }
    // Use the same clock and CSV tags as the other paired captures.
    auto* Fixed=TilePanel->GetMaterial(0);
    const bool Detailed=ProfileWater(Frame,TilePanel,Fixed,Fixed);
    if (!Frame || TilePanel->IsVisible()!=Detailed)
    {
        TilePanel->SetVisibility(Detailed);
        for (auto* Piece:PlainTiles) Piece->SetVisibility(!Detailed);
    }
    if (Frame>=120 && Frame<920 && (Frame-120)%100==0)
    {
        int32 Plain=0;
        for (auto* Piece:PlainTiles) if (Piece->IsVisible()) Plain+=Piece->GetInstanceCount();
        UE_LOG(LogTemp,Display,TEXT("JC_TINGWA_PAIR plain=%d detailed=%d"),
            Plain,TilePanel->IsVisible() ? TilePanel->GetInstanceCount() : 0);
    }
}

bool ATempleWalk::ProfileWater(int32 Frame,UStaticMeshComponent* Sheet,
                               UMaterialInterface* Control,UMaterialInterface* Candidate)
{
    if (!Sheet || !Control || !Candidate)
    {
        if (!Frame) UE_LOG(LogTemp,Error,TEXT("JC_FAIL invalid water profile inputs"));
        return false;
    }
    // Warm both materials before two counterbalanced ABBA / BAAB blocks.
    constexpr int32 Order[]={0,1,1,0,1,0,0,1};
    const int32 Block=Frame<120 ? -1 : (Frame-120)/100;
    if (Block>=UE_ARRAY_COUNT(Order)) return true;
    const int32 Mode=Block<0 ? int32(Frame>=60) : Order[Block];
    UMaterialInterface* Surface=Mode ? Candidate : Control;
    if (Sheet->GetMaterial(0)!=Surface) Sheet->SetMaterial(0,Surface);
    const int32 Phase=Block<0 ? 0 : (Frame-120)%100;
    if (Block>=0 && !Phase)
        UE_LOG(LogTemp,Display,TEXT("JC_WATER_PAIR block=%d mode=%d bound=%d material=%s"),
            Block,Mode,int32(Sheet->GetMaterial(0)==Surface),*GetNameSafe(Surface));
    CSV_CUSTOM_STAT(JinCiWater,Block,Block+1,ECsvCustomStatOp::Set);
    CSV_CUSTOM_STAT(JinCiWater,Phase,Phase,ECsvCustomStatOp::Set);
    CSV_CUSTOM_STAT(JinCiWater,Mode,Mode+1,ECsvCustomStatOp::Set);
    return Mode!=0;
}
#endif

void ATempleWalk::Build()
{
    using namespace WalkGarden;
    if (Built || Shapes.Num()!=ShapeCount || Surfaces.Num()!=Native ||
        Shapes.Contains(nullptr) || Surfaces.Contains(nullptr)) return;
    TArray<FTransform> Batch[WalkBatchCount];
    const FTransform Space=GetActorTransform();
    const FVector Up=FVector::UpVector;
    auto Turn=[](double Angle){ return FRotator(0,Angle,0).Quaternion(); };
    auto Place=[&](Form Shape,FVector P,FVector Scale,FQuat R=FQuat::Identity,Tint M=Native)
    {
        Batch[int(Shape)*TintCount+int(M)].Add(FTransform(R,Base+P,Scale).GetRelativeTransform(Space));
    };
    auto Box=[&](FVector P,FVector Size,Tint M,FQuat R=FQuat::Identity){ Place(Block,P,Size*.01,R,M); };
    auto Post=[&](FVector P,double D,double H,Tint M){ Place(RoundPost,P,FVector(D,D,H)*.01,FQuat::Identity,M); };
    auto Beam=[&](FVector A,FVector B,double W,double H,Tint M)
    {
        Box((A+B)*.5,{(B-A).Size()+1,W,H},M,(B-A).Rotation().Quaternion());
    };
    auto Solid=[&](FVector P,FVector Size,FQuat R=FQuat::Identity)
    {
        auto* Floor=NewObject<UBoxComponent>(this);
        Floor->SetupAttachment(RootComponent);
        Floor->SetMobility(EComponentMobility::Movable);
        Floor->InitBoxExtent(Size*.5);
        Floor->SetRelativeTransform(FTransform(R,Base+P).GetRelativeTransform(Space));
        Floor->SetCanEverAffectNavigation(false);
        Floor->SetGenerateOverlapEvents(false);
        Floor->SetCollisionResponseToAllChannels(ECR_Block);
        Floor->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Floor->RegisterComponent();
        Parts.Add(Floor);
        ++GroundCount;
    };
    auto Light=[&](FVector P,FLinearColor Color,float Energy,float Radius)
    {
        auto* L=NewObject<UPointLightComponent>(this);
        L->SetupAttachment(RootComponent);
        L->SetMobility(EComponentMobility::Movable);
        L->SetRelativeLocation(Space.InverseTransformPosition(Base+P));
        L->SetLightColor(Color);
        L->SetIntensity(Energy);
        L->SetAttenuationRadius(Radius);
        L->SetCastShadows(false);
        L->RegisterComponent();
    };
    const auto& Style=JinCiGarden::Variant();
    // The paper lesson has its own shallow surface, independent of the channels.
    const TCHAR* TheatrePath=TEXT("/Game/Jianbo/M_JianboWater.M_JianboWater");
    auto* Inlay=Style.Wenjin ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Wenjin/M_WenjinBrass.M_WenjinBrass")) : nullptr;
    auto* PatinatedStone=Inlay ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Wenjin/M_WenjinStone.M_WenjinStone")) : nullptr;
    auto* MirrorSurface=Style.Lianguang ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Lianguang/M_LianguangWater.M_LianguangWater"),nullptr,LOAD_NoWarn) : nullptr;
    HasPrintWave=MirrorSurface!=nullptr;
    if (!MirrorSurface && Style.Suiying)
        MirrorSurface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Suiying/M_SuiyingWater.M_SuiyingWater"));
    if (!MirrorSurface && Style.Yishi)
        MirrorSurface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yishi/M_YishiWater.M_YishiWater"));
    if (!MirrorSurface && Style.Wenjin)
        MirrorSurface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Wenjin/M_WenjinWater.M_WenjinWater"));
    if (!MirrorSurface && Style.Jinglan)
        MirrorSurface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Jinglan/M_JinglanWater.M_JinglanWater"));
    HasLessonPulse=MirrorSurface!=nullptr;
    if (!MirrorSurface && Style.Yingling)
        MirrorSurface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingling/M_YinglingWater.M_YinglingWater"));
    if (!MirrorSurface && Style.Jianbo)
        MirrorSurface=LoadObject<UMaterialInterface>(nullptr,TheatrePath);
    // Only the nine rimmed pools have local depth, lilies and bank reflections.
    auto* PoolSurface=Surfaces[Spring].Get();
    auto* BankStone=Style.Xili ? LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xili/M_XiliBank.M_XiliBank")) : nullptr;
    // Prefer the final water first. Keep the older materials as fallbacks
    // without loading two unused packages on every first visit.
    int32 Fallback=0;
#if !UE_BUILD_SHIPPING
    if (Style.Shoujing && FParse::Param(FCommandLine::Get(),TEXT("JinCiEntryProbe")))
        FParse::Value(FCommandLine::Get(),TEXT("JinCiWaterFallback="),Fallback);
#endif
    int32 LegacyLoads=0,ShallowLoads=0;
    auto LegacyPool=[&]()
    {
        if (Style.Quanting)
        {
            ++LegacyLoads;
            const TCHAR* WaterPath=Style.Taigen ? TEXT("/Game/Taigen/M_HanfangWater.M_HanfangWater") :
                Style.Hanfang ? TEXT("/Game/Hanfang/M_HanfangWater.M_HanfangWater") :
                Style.Linting ? TEXT("/Game/Linting/M_LintingWater.M_LintingWater") :
                Style.Baiyin ? TEXT("/Game/Baiyin/M_BaiyinWater.M_BaiyinWater") :
                TEXT("/Game/Quanting/M_QuantingWater.M_QuantingWater");
            if (auto* M=LoadObject<UMaterialInterface>(nullptr,WaterPath)) PoolSurface=M;
            else if (Style.Hanfang)
            {
                if (auto* Prior=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Linting/M_LintingWater.M_LintingWater")))
                    PoolSurface=Prior;
            }
        }
    };
    if (!Style.Shoujing) LegacyPool();
    auto Shallow=[&]()
    {
        ++ShallowLoads;
        return LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xili/M_XiliWater.M_XiliWater"));
    };
    UMaterialInterface* BedWater=BankStone && !Style.Shoujing ? Shallow() : nullptr;
    UTexture2D* Profile=nullptr;
    int32 Reflections=0;
    if ((BedWater || (BankStone && Style.Shoujing)) && Style.Yunbo && !Fallback)
    {
        auto* Reflection=LoadObject<UMaterialInterface>(nullptr,Style.Qiuying ?
            TEXT("/Game/Qiuying/M_QiuyingWater.M_QiuyingWater") : Style.Yanbo ?
            TEXT("/Game/Yanbo/M_YanboWater.M_YanboWater") : TEXT("/Game/Yunbo/M_YunboWater.M_YunboWater"));
        if (Reflection) Profile=JinCi::CreateRangeProfile();
        if (Profile) BedWater=Reflection;
    }
    if (Style.Shoujing && !BedWater)
    {
        if (BankStone && Fallback<2) BedWater=Shallow();
        if (!BedWater) LegacyPool();
    }
    if (BedWater) PoolSurface=BedWater;
    auto* AxisWater=Style.Chiwen && Profile ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Chiwen/M_ChiwenWater.M_ChiwenWater"),nullptr,LOAD_NoWarn) : nullptr;
    auto* RaftWater=Style.Lianqu && AxisWater ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Lianqu/M_LianquWater.M_LianquWater"),nullptr,LOAD_NoWarn) : nullptr;
    auto* WestShelf=Style.Puze && RaftWater ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Puze/M_PuzeWater.M_PuzeWater"),nullptr,LOAD_NoWarn) : nullptr;
    auto* EastShelf=Style.Hanan && RaftWater ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Hanan/M_HananWater.M_HananWater"),nullptr,LOAD_NoWarn) : nullptr;
    if (Style.Tanwen && EastShelf)
    {
        if (auto* PlantedEnd=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Tanwen/M_TanwenWater.M_TanwenWater"),nullptr,LOAD_NoWarn))
            EastShelf=PlantedEnd;
        if (Style.Tingjing)
            if (auto* Rushes=LoadObject<UMaterialInterface>(nullptr,
                TEXT("/Game/Tingjing/M_TingjingWater.M_TingjingWater"),nullptr,LOAD_NoWarn))
                EastShelf=Rushes;
    }
    UE_LOG(LogTemp,Display,TEXT("JC_POOL_LOAD legacy=%d shallow=%d fallback=%d material=%s"),
        LegacyLoads,ShallowLoads,Fallback,*GetNameSafe(PoolSurface));
    // Only the three measuring pools receive this material. The long pool
    // across the lane and the other gardens keep their original optics.
    auto* GaugeFinish=(Profile && Style.Lianyao) ? LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Pujing/M_LianyaoWater.M_LianyaoWater")) : nullptr;
    if (!GaugeFinish && Profile && Style.Lianpan)
        GaugeFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Pujing/M_LianpanWater.M_LianpanWater"));
    if (!GaugeFinish && Profile && Style.Puqing)
        GaugeFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Pujing/M_PuqingWater.M_PuqingWater"));
    if (!GaugeFinish && Profile && Style.Pujing)
        GaugeFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Pujing/M_PujingWater.M_PujingWater"));
    if (!GaugeFinish && Profile && Style.Lianxi)
        GaugeFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Lianxi/M_LianxiWater.M_LianxiWater"));
    if (!GaugeFinish && Profile && Style.Quanyi)
        GaugeFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Quanyi/M_QuanyiWater.M_QuanyiWater"));
    auto* NorthFinish=(Profile && Style.Yeying) ? LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Xingying/M_YeyingWater.M_YeyingWater")) : nullptr;
    if (!NorthFinish && Profile && Style.Suibo)
        NorthFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Xingying/M_SuiboWater.M_SuiboWater"));
    if (!NorthFinish && Profile && Style.Xingying)
        NorthFinish=LoadObject<UMaterialInterface>(nullptr,
            Style.Lianmai ? TEXT("/Game/Xingying/M_LianmaiWater.M_LianmaiWater") :
            Style.Anpu ? TEXT("/Game/Xingying/M_AnpuWater.M_AnpuWater") :
            TEXT("/Game/Xingying/M_XingyingWater.M_XingyingWater"));
    int32 NorthCount=0;
    int32 GaugeCount=0;
    const bool Bare=FParse::Param(FCommandLine::Get(),TEXT("JinCiBare"));
    auto* ChannelSurface=Style.Chengli ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Chengli/M_ChengliWater.M_ChengliWater")) : nullptr;
    // Keep the original channel finish on the two upstream crossings.
    // If either optional finish is missing, leave both the wake and the fans off.
    auto* DriftLeaf=Style.Piaoxing && ChannelSurface ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Piaoxing/M_PiaoxingLeaf.M_PiaoxingLeaf")) : nullptr;
    auto* DriftSurface=DriftLeaf && Style.Huilan ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Piaoxing/M_HuilanWater.M_HuilanWater")) : nullptr;
    if (DriftLeaf && !DriftSurface)
        DriftSurface=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Piaoxing/M_PiaoxingWater.M_PiaoxingWater"));
    if (!ChannelSurface && Style.Quying)
        ChannelSurface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Quying/M_QuyingWater.M_QuyingWater"));
    bool Ripples=false;
    if (Style.Shequ && ChannelSurface && DriftSurface)
    {
        auto* First=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Piaoxing/M_ShequFanWater.M_ShequFanWater"));
        auto* Upper=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Chengli/M_ShequWater.M_ShequWater"));
        if (First && Upper)
        {
            DriftSurface=First;
            ChannelSurface=Upper;
            Ripples=true;
        }
    }
    if (Style.Quchi && Ripples)
    {
        if (auto* First=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Quchi/M_QuchiWater.M_QuchiWater"),nullptr,LOAD_NoWarn))
            DriftSurface=First;
    }
    auto* MiddleInk=Style.Yingqu && Ripples ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Yingqu/M_YingquWater.M_YingquWater"),nullptr,LOAD_NoWarn) : nullptr;
    auto* ThirdInk=Style.Mohui && Ripples ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Mohui/M_MohuiWater.M_MohuiWater"),nullptr,LOAD_NoWarn) : nullptr;
    if (Style.Huiguang && ThirdInk)
    {
        if (auto* Finished=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Huiguang/M_HuiguangWater.M_HuiguangWater"),nullptr,LOAD_NoWarn))
            ThirdInk=Finished;
    }
    const auto* ReflectedChannel=ChannelSurface;
    if (!ChannelSurface && Style.Suhen)
        ChannelSurface=LoadObject<UMaterialInterface>(nullptr,
            Style.Taigen ? TEXT("/Game/Taigen/M_SuhenWater.M_SuhenWater") :
            TEXT("/Game/Suhen/M_SuhenWater.M_SuhenWater"));
    int32 Pools=0, Channels=0, InkTraces=0;
    auto Water=[&](FVector P,double X,double Y,bool Rimmed=false,int Marks=0,bool Gauge=false,
                   TArray<FTransform>* Planted=nullptr)
    {
        auto* Sheet=NewObject<UStaticMeshComponent>(this);
        Sheet->SetupAttachment(RootComponent);
        Sheet->SetMobility(EComponentMobility::Movable);
        Sheet->SetStaticMesh(Shapes[Block]);
        Sheet->SetMaterial(0,Surfaces[Spring]);
#if !UE_BUILD_SHIPPING
        UMaterialInterface* VerifiedPool=nullptr;
#endif
        bool Flowing=false;
        if (ChannelSurface && Marks>0)
        {
            const bool Floating=DriftSurface && Marks==2 && P.X==-27900.;
            const bool Third=Marks==9 && P.X==JinCi::FShequ::Centre(2);
            const bool Second=Marks==5 && P.X==JinCi::FShequ::Centre(1);
            auto* Finish=Floating ? DriftSurface : (Third && ThirdInk) ? ThirdInk :
                (Second && MiddleInk) ? MiddleInk : ChannelSurface;
            if (auto* Surface=Sheet->CreateDynamicMaterialInstance(0,Finish))
            {
                const float Load=Marks==2 ? 0.f : Marks==5 ? .49f : 1.f;
                Surface->SetVectorParameterValue(TEXT("Channel"),FLinearColor(P.X,X*.5,Marks,Load));
                if (Ripples) FordWater[Marks==2 ? 0 : Marks==5 ? 1 : 2]=Surface;
#if !UE_BUILD_SHIPPING
                if (Ripples && Sheet->GetMaterial(0)==Surface &&
                    Surface->K2_GetVectorParameterValue(TEXT("Channel")).Equals(FLinearColor(P.X,X*.5,Marks,Load),.0001f))
                    UE_LOG(LogTemp,Display,TEXT("JC_MOHUI x=%.0f marks=%d material=%s"),P.X,Marks,*GetNameSafe(Finish));
#endif
                ++Channels;
                InkTraces+=Marks;
                if (Floating)
                {
                    FProcMeshSection Fans;
                    JinCiGarden::MakeFloatingFans(Fans);
                    auto* Drift=NewObject<UProceduralMeshComponent>(this);
                    Drift->SetupAttachment(RootComponent);
                    Drift->SetMobility(EComponentMobility::Movable);
                    Drift->SetRelativeTransform(FTransform(Base+P+FVector(76,-1800,0)).GetRelativeTransform(Space));
                    Drift->SetCanEverAffectNavigation(false);
                    Drift->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                    Drift->SetGenerateOverlapEvents(false);
                    Drift->SetCastShadow(false);
                    Drift->SetAffectDistanceFieldLighting(false);
                    Drift->SetProcMeshSection(0,Fans);
                    Drift->SetMaterial(0,DriftLeaf);
                    Drift->RegisterComponent();
                    Parts.Add(Drift);
                    const auto* Mesh=Drift->GetProcMeshSection(0);
                    UE_LOG(LogTemp,Display,TEXT("JC_PIAOXING channel=%.0f vertices=%d triangles=%d water=%s leaf=%s collision=%d"),
                        P.X,Mesh->ProcVertexBuffer.Num(),Mesh->ProcIndexBuffer.Num()/3,
                        *DriftSurface->GetName(),*GetNameSafe(Drift->GetMaterial(0)),int(Drift->GetCollisionEnabled()));
                }
                Flowing=true;
            }
        }
        else if (Rimmed)
        {
            const bool NorthPond=P.X==-12650. && P.Y==3970.;
            // Puqing specialises the reflection graph for these three PoolBox centres.
            const bool SouthGauge=Gauge && P.Y==-6940. && (P.X==-14220. || P.X==-12650. || P.X==-11080.);
            // The two pairs of axial pools share the original profile.
            // Neither the gauges nor the listening pond use this surface.
            const auto* Bed=JinCi::Lianqu::Find(P.X,P.Y,X,Y);
            const bool LongPool=Bed!=nullptr;
            const bool Grouped=LongPool && RaftWater && Planted;
            auto* LilyWater=EastShelf && P.X==-12650. ? EastShelf :
                WestShelf && P.X==-22600. ? WestShelf : RaftWater;
            auto* Finish=Grouped ? LilyWater : (LongPool && AxisWater) ? AxisWater : (NorthPond && NorthFinish) ? NorthFinish :
                (SouthGauge && GaugeFinish) ? GaugeFinish : PoolSurface;
            if (Finish==Surfaces[Spring]) ++Pools;
            else if (auto* Surface=Sheet->CreateDynamicMaterialInstance(0,Finish))
            {
                // Centimetres. XY is the centre, ZW are the half-extents.
                Surface->SetVectorParameterValue(TEXT("PoolBox"),FLinearColor(P.X,P.Y,.5*X,.5*Y));
                if (Grouped)
                {
                    // Supply the same scaled basis to the water and the ISM.
                    // Source mesh, shadow, ripples and bud reflection share one pose.
                    for (int K=0;K<5;++K)
                    {
                        const auto& R=Bed->Rafts[K];
                        const FTransform Pose(FQuat(Up,R.Angle),Base+P+FVector(R.X,R.Y,0.),FVector(R.Scale));
                        Planted->Add(Pose.GetRelativeTransform(Space));
                        const auto Axis=Pose.TransformVector(FVector::ForwardVector);
                        const FName Key(*FString::Printf(TEXT("Lianqu%d"),K));
                        const FLinearColor Value(R.X,R.Y,Axis.X,Axis.Y);
                        Surface->SetVectorParameterValue(Key,Value);
#if !UE_BUILD_SHIPPING
                        const auto Read=Surface->K2_GetVectorParameterValue(Key);
                        UE_LOG(LogTemp,Display,TEXT("JC_LIANQU x=%.0f y=%.0f id=%d dx=%.1f dy=%.1f scale=%.3f match=%d"),
                            P.X,P.Y,K,R.X,R.Y,R.Scale,int(Read.Equals(Value,.0001f)));
#endif
                    }
                }
                if (Profile && PoolSurface==BedWater)
                {
                    Surface->SetTextureParameterValue(TEXT("RangeProfile"),Profile);
                    if (Surface->K2_GetTextureParameterValue(TEXT("RangeProfile"))==Profile)
                    {
                        ++Reflections;
#if !UE_BUILD_SHIPPING
                        if (LongPool && Style.Chiwen && Sheet->GetMaterial(0)==Surface)
                            VerifiedPool=Finish;
#endif
                        if (GaugeFinish && Finish==GaugeFinish) ++GaugeCount;
                        if (NorthFinish && Finish==NorthFinish) ++NorthCount;
                    }
                }
                if (Bare) Surface->SetScalarParameterValue(TEXT("Reeds"),0.f);
                ++Pools;
            }
        }
        else if (Marks==0 && MirrorSurface)
        {
            ApronWater=Sheet->CreateDynamicMaterialInstance(0,MirrorSurface);
            if (ApronWater)
            {
#if !UE_BUILD_SHIPPING
                ApronSheet=Sheet;
#endif
                ApronCentre=FVector2D(P.X,P.Y);
                ApronSpan=FVector2D(X*.5,Y*.5);
                const FLinearColor Bounds(P.X,P.Y,X*.5,Y*.5);
                ApronWater->SetVectorParameterValue(TEXT("Apron"),Bounds);
#if !UE_BUILD_SHIPPING
                if (Style.Yingling && FParse::Param(FCommandLine::Get(),TEXT("JinCiPaperPair")))
                {
                    auto* Legacy=LoadObject<UMaterialInterface>(nullptr,TheatrePath);
                    if (Legacy) ApronControl=UMaterialInstanceDynamic::Create(Legacy,this);
                    if (!ApronControl) { UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing paper reflection control")); }
                    else ApronControl->SetVectorParameterValue(TEXT("Apron"),Bounds);
                }
#endif
            }
        }
        Sheet->SetRelativeTransform(FTransform(FQuat::Identity,Base+P-Up*4,FVector(X,Y,8)*.01).GetRelativeTransform(Space));
        Sheet->SetCanEverAffectNavigation(false);
        Sheet->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Sheet->SetGenerateOverlapEvents(false);
        Sheet->SetCastShadow(false);
        Sheet->RegisterComponent();
        Parts.Add(Sheet);
#if !UE_BUILD_SHIPPING
        if (VerifiedPool && Sheet->IsRegistered())
            UE_LOG(LogTemp,Display,TEXT("JC_CHIWEN x=%.0f y=%.0f size=%.0fx%.0f material=%s collision=%d"),
                P.X,P.Y,X,Y,*GetNameSafe(VerifiedPool),int(Sheet->GetCollisionEnabled()));
#endif
        if (Style.Jianbo && !Rimmed && Marks==0)
            UE_LOG(LogTemp,Display,TEXT("JC_JIANBO material=%s size=%.0fx%.0f collision=%d"),
                *GetNameSafe(ApronWater ? MirrorSurface : nullptr),X,Y,int(Sheet->GetCollisionEnabled()));
        return Flowing;
    };
    auto Ramp=[&](FVector A,FVector B,double Width,Tint Stone)
    {
        const auto Q=(B-A).Rotation().Quaternion();
        const auto Size=FVector((B-A).Size(),Width,30);
        const auto Center=(A+B)*.5-Q.RotateVector(Up*15);
        Solid(Center,Size,Q);
        if (B.Z-A.Z<100) { Box(Center,Size,Stone,Q); return; }
        // Keep the walkable slope continuous beneath shallow dressed treads.
        constexpr int Risers=18;
        const FVector Step=(B-A)/Risers;
        const double Run=FMath::Abs(Step.X);
        for (int J=0;J<Risers;J++)
        {
            const FVector Edge=A+(J+.5)*Step;
            const double Top=Edge.Z+.5*Step.Z;
            Box({Edge.X,Edge.Y,Top*.5},{Run+.12,Width,Top},Bank);
            for (int K=-2;K<=2;K++)
            {
                const double Span=(Width-65)*.2;
                Box({Edge.X,Edge.Y+K*Span,Top-2},{Run+1,Span-1,6},Stone);
            }
        }
        for (double Sign : {-1.,1.})
        {
            const FVector Side(0,Sign*(Width*.5-16),0);
            Beam(A+Side+Up*12,B+Side+Up*12,34,37,SlateTrim);
            Beam(A+Side+Up*32,B+Side+Up*32,38,7,Chalk);
            for (int J=0;J<=Risers;J+=6)
            {
                const FVector Foot=A+Side+Step*J;
                Box(Foot+Up*38,{46,46,93},Bank);
                Box(Foot+Up*78,{54,54,9},Chalk);
                Box(Foot+Up*87,{47,47,10},SlateTrim);
                Post(Foot+Up*97,34,13,Chalk);
                Place(Bead,Foot+Up*110,{.28,.28,.24},FQuat::Identity,Stone);
                Solid(Foot+Up*53,{42,42,102});
            }
        }
    };
    const FLinearColor Warm(1,.45,.15), Cool(.32,.78,1);
    auto Surface=[](const TCHAR* Path){ return LoadObject<UMaterialInterface>(nullptr,Path); };
    auto* RoadMaterial=Style.Qingjie ? LoadObject<UMaterialInterface>(nullptr,
        JinCiGarden::RoadPath(),nullptr,LOAD_NoWarn) : nullptr;
    if (!RoadMaterial && Style.Lushi)
        RoadMaterial=Surface(TEXT("/Game/Qingjie/M_QingjieRoad.M_QingjieRoad"));
    auto* CourtMaterial=Style.Qingjie ? Surface(Style.Taigen ? TEXT("/Game/Taigen/M_QingjieCourt.M_QingjieCourt") :
        TEXT("/Game/Qingjie/M_QingjieCourt.M_QingjieCourt")) : nullptr;
    if (Style.Taigen)
    {
        int32 Aligned=0;
        for (const auto* M:{PoolSurface,ChannelSurface,CourtMaterial})
            // Both gate material generators preserve the Taigen tree positions.
            if (M && (M==BedWater || M==ReflectedChannel || M->GetPathName().StartsWith(TEXT("/Game/Taigen/"))))
                ++Aligned;
        UE_LOG(LogTemp,Display,TEXT("JC_TAIGEN_ANCHORS materials=%d"),Aligned);
    }
    if (Style.Shilu && Style.Taigen && CourtMaterial)
    {
        // The copy retains Taigen's ground mask and all three limestone samples.
        auto* Flags=Style.Jieyin ? LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Jieyin/M_JieyinCourt.M_JieyinCourt"),nullptr,LOAD_NoWarn) : nullptr;
        if (!Flags) Flags=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Shilu/M_ShiluCourt.M_ShiluCourt"),nullptr,LOAD_NoWarn);
        if (Flags) CourtMaterial=Flags;
    }
    const bool Paved=RoadMaterial && CourtMaterial;
#if WITH_EDITOR && PLATFORM_MAC
    // Overlap the active road and lamp finishes with laying the paving.
    // A compiling mesh can block on slot access. The three names below
    // match quandeng_import.py and are only looked up if already resident.
    const bool PrepareEntry=Style.Yingcui && !GIsEditor && FApp::CanEverRender() && !IsRunningCommandlet();
    auto QueueFinish=[](UMaterialInterface* Finish)
    {
        if (!Finish || Finish->IsComplete() || Finish->IsCompiling()) return false;
        Finish->CacheShaders(EMaterialShaderPrecompileMode::Background);
        return true;
    };
    if (PrepareEntry && Paved)
    {
        const double Started=FPlatformTime::Seconds();
        const bool RoadQueued=QueueFinish(RoadMaterial);
        const bool CourtQueued=QueueFinish(CourtMaterial);
        UE_LOG(LogTemp,Display,TEXT("JC_YINGCUI paved=%s court=%s roadQueued=%d courtQueued=%d ms=%.3f"),
            *GetNameSafe(RoadMaterial),*GetNameSafe(CourtMaterial),int(RoadQueued),int(CourtQueued),
            (FPlatformTime::Seconds()-Started)*1000.);
    }
#endif
    int Slabs=0, Strips=0;
    const bool Edging=Paved && Style.Chentong && Inlay;
    const bool StoneCaps=Edging && Style.Qushi && BankStone;
    int32 CapSections=0,CapCount=0,CapFaces=0,BadStone=0,SlopeCount=0;
    int32 Returns=0,MetalSections=0,CopperPieces=0,CopperFaces=0,BadMetal=0;
    auto Pave=[&](FVector Centre,double Length,double Width,int Lanes,bool Vertical,
                   int RoadUnits=0,bool StartBank=false,bool EndBank=false)
    {
        FPaver Tiles(15900+Strips);
        Tiles.Strip(Length,Width,Lanes,Vertical);
        auto* Patch=NewObject<UProceduralMeshComponent>(this);
        Patch->SetupAttachment(RootComponent);
        Patch->SetMobility(EComponentMobility::Movable);
        Patch->SetRelativeTransform(FTransform(Base+Centre).GetRelativeTransform(Space));
        Patch->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Patch->SetGenerateOverlapEvents(false);
        Patch->SetCanEverAffectNavigation(false);
        Patch->SetCastShadow(false);
        Patch->SetProcMeshSection(0,Tiles.Mesh);
        Patch->SetMaterial(0,RoadMaterial);
#if !UE_BUILD_SHIPPING
        UE_LOG(LogTemp,Display,TEXT("JC_LUSHI_ROAD strip=%d count=%d material=%s collision=%d"),
            Strips,Tiles.Count,*GetNameSafe(Patch->GetMaterial(0)),int(Patch->GetCollisionEnabled()));
#endif
        if (Edging && RoadUnits>0)
        {
            FPaver Metal(38191+Strips),Caps(63217+Strips);
            Caps.DressSlope=Style.Runpo;
            const double Unit=Length/RoadUnits;
            // The stone cap ends 25 cm inside each road (135 + 10 - 120).
            // Leave a narrow bedding joint and keep the last pin exposed.
            constexpr double Setback=25.4;
            for (double S:{-1.,1.})
            {
                for (int I=0;I<RoadUnits;++I)
                {
                    const double A=-Length*.5+I*Unit+(I==0 && StartBank ? Setback : 0.);
                    const double B=-Length*.5+(I+1)*Unit-(I==RoadUnits-1 && EndBank ? Setback : 0.);
                    Metal.Copper({(A+B)*.5,S*472.,2.},FVector::ForwardVector,B-A,3.6);
                }
                if (S<0 ? StartBank : EndBank)
                {
                    for (int I=0;I<8;++I)
                        Metal.Copper({S*(Length*.5-7.5),(I-3.5)*130.,3.5},FVector::RightVector,130.,4.1);
                    if (StoneCaps) Caps.ChannelBank(S*(Length*.5-15.),S);
                    ++Returns;
                }
            }
            Patch->SetProcMeshSection(1,Metal.Mesh);
            Patch->SetMaterial(1,Inlay);
            const auto& Section=*Patch->GetProcMeshSection(1);
            CopperPieces+=Metal.Count;
            CopperFaces+=Section.ProcIndexBuffer.Num()/3;
            ++MetalSections;
            auto CheckTrim=[&](int32 Slot,UMaterialInterface* Material,int32& Invalid)
            {
                const auto& Trim=*Patch->GetProcMeshSection(Slot);
                if (Trim.bEnableCollision || Patch->GetMaterial(Slot)!=Material ||
                    Patch->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) ++Invalid;
#if !UE_BUILD_SHIPPING
                if (FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")))
                {
                    const auto& V=Trim.ProcVertexBuffer;
                    for (const auto& Pt:V)
                        if (Pt.Position.ContainsNaN() || !Pt.Normal.IsNormalized() ||
                            !Pt.Tangent.TangentX.IsNormalized()) ++Invalid;
                    for (int32 K=0;K<Trim.ProcIndexBuffer.Num();K+=3)
                    {
                        const auto* T=Trim.ProcIndexBuffer.GetData()+K;
                        if (!V.IsValidIndex(T[0]) || !V.IsValidIndex(T[1]) || !V.IsValidIndex(T[2]))
                        {
                            ++Invalid;
                            continue;
                        }
                        const auto& A=V[T[0]];
                        const auto& B=V[T[1]];
                        const auto& C=V[T[2]];
                        const FVector Face=FVector::CrossProduct(C.Position-A.Position,B.Position-A.Position);
                        if (FVector::DotProduct(Face,A.Normal+B.Normal+C.Normal)<1.e-7) ++Invalid;
                    }
                }
#endif
            };
            CheckTrim(1,Inlay,BadMetal);
            if (StoneCaps && Caps.Count)
            {
                Patch->SetProcMeshSection(2,Caps.Mesh);
                Patch->SetMaterial(2,BankStone);
                ++CapSections;
                CapCount+=Caps.Count;
                SlopeCount+=Caps.Slopes;
                CapFaces+=Patch->GetProcMeshSection(2)->ProcIndexBuffer.Num()/3;
                CheckTrim(2,BankStone,BadStone);
            }
        }
        Patch->RegisterComponent();
        Parts.Add(Patch);
        Slabs+=Tiles.Count;
        ++Strips;
    };
    auto Road=[&](double X0,double X1,bool StartBank,bool EndBank)
    {
        const double Run=X1-X0, X=(X1+X0)*.5;
        Box({X,0,-60},{Run,5060,120},Paved ? CourtStone : Bank);
        Solid({X,0,-60},{Run,5060,120});
        // Inlaid limestone paving. Vertical seams alternate along the avenue.
        const int N=FMath::Max(1,int(FMath::RoundToInt(Run/184)));
        const double Unit=Run/N;
        if (Paved) Pave({X,0,0},Run,924,7,false,N,StartBank,EndBank);
        else for (int Lane=-3;Lane<=3;++Lane)
        {
            const bool Shift=Lane%2!=0;
            for (int I=0;I<N+int(Shift);++I)
            {
                const double A=X0+Unit*FMath::Max(0.,I-(Shift ? .5 : 0.));
                const double B=FMath::Min(X1,X0+Unit*(I+(Shift ? .5 : 1.)));
                Box({(A+B)*.5,Lane*132.,-.74},{B-A-1.9,130,4},Chalk);
            }
        }
        for (double S : {-1.,1.})
        {
            Box({X,S*487,0},{Run,47,4},SlateTrim);
            if (!Edging) Box({X,S*472,2},{Run,4,2},Brass);
            for (int K=0;K<N;++K)
                Box({X0+(K+.5)*Unit,S*488,2.2},{15,15,1.5},InlaidJade,Turn(45));
        }
    };
    double Previous=-31700;
    bool HasPriorChannel=false;
    for (double X : {-27900.,-26400.,-24900.})
    {
        Road(Previous,X-120,HasPriorChannel,true);
        HasPriorChannel=true;
        Previous=X+120;
        // The 36 cm channel is walkable at either lip, even without jumping.
        // Its bed and ramps are physical, the moving water has no collision.
        Box({X,0,-96},{120,5060,120},SlateTrim);
        Solid({X,0,-96},{120,5060,120});
        for (double S : {-1.,1.})
        {
            Ramp({X+60*S,0,-36},{X+120*S,0,0},5060,Bank);
            // Recess the old continuous backing so joints have a dark bed.
            if (StoneCaps) Box({X+135*S,0,.38},{18.8,4980,1.76},SlateTrim);
            else Box({X+135*S,0,1.5},{20,4980,4},SlateTrim);
            if (!Edging) Box({X+126*S,0,3.5},{5,1040,2},Brass);
            // Continue the wall plinth down through the sheet to the trough
            // floor. Its existing collision extends to -46 cm at both ends.
            if (Style.Quying) Box({X,S*2462.,-18},{240,16,40},SlateTrim);
        }
        const int Marks=X<-27000 ? 2 : X<-26000 ? 5 : 9;
        if (Water({X,0,-6},218,4930,false,Marks)) continue;
        // Preserve the original ink markers if the material is unavailable.
        for (int J=0;J<Marks;++J)
        {
            const double Y=135*J-60*Marks;
            Place(Bead,{X+22*FMath::Sin(Y),Y,-6},{.25,.91,.018},Turn(J*13),Ink);
        }
    }
    if (Style.Suhen)
        UE_LOG(LogTemp,Display,TEXT("JC_SUHEN channels=%d traces=%d material=%s"),Channels,InkTraces,*GetNameSafe(ChannelSurface));
    Road(Previous,-6220,true,false);
    for (double S : {-1.,1.})
    {
        Box({-12650,S*5515,-70},{10100,5970,140},Paved ? CourtStone : Bank);
        Solid({-12650,S*5515,-70},{10100,5970,140});
    }

    // Brick screen walls and slate copings. Leave two real entrances to
    // each side garden so that a full loop returns to the central axis.
    auto* Tiles=Style.Yuyuan ? LoadObject<UStaticMesh>(nullptr,
        TEXT("/Game/Yuyuan/SM_YuyuanTiles.SM_YuyuanTiles")) : nullptr;
    auto* Lime=Style.Yuyuan ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Yuyuan/M_YuyuanLime.M_YuyuanLime")) : nullptr;
    const bool Capped=Tiles && Lime;
    int32 WallCount=0;
    auto Wall=[&](FVector A,FVector B,double H)
    {
        const FQuat Q=(B-A).Rotation().Quaternion();
        const double Length=(B-A).Size();
        const FVector Mid=(A+B)*.5;
        Solid(Mid+Up*(H*.5),{Length,92,H+92},Q);
        Box(Mid+Up*(H*.5),{Length,78,H},Capped ? Limewash : Chalk,Q);
        Box(Mid+Up*38,{Length,95,79},Capped ? Limewash : SlateTrim,Q);
        Box(Mid+Up*(H-14),{Length,102,16},Cedar,Q);
        if (Capped)
        {
            ++WallCount;
            Box(Mid+Up*77,{Length,101,5},SlateTrim,Q);
            Box(Mid+Up*9,{Length,103,18},SlateTrim,Q);
            Box(Mid+Up*(H-4),{Length,118,9},SlateTrim,Q);
            // The continuous roof bed casts the shadow and remains at distance.
            // Fit whole modules between jambs without moving either entrance.
            for (double Side : {-1.,1.})
                Box(Mid+Q.RotateVector({0,Side*33.,H+12.5}),{Length,71,9},SlateTrim,
                    Q*FQuat(FVector::ForwardVector,-Side*FMath::Atan(.355)));
            Box(Mid+Up*(H+27),{Length,15,24},SlateTrim,Q);
            const int32 Runs=FMath::RoundToInt(Length/288.);
            for (int32 I=0;I<Runs;++I)
                Place(CopingTile,A+(B-A)*((I+.5)/Runs)+Up*H,{Length/(288.*Runs),1,1},Q);
        }
        else
        {
            Box(Mid+Up*(H+10),{Length,136,32},SlateTrim,Q);
            Box(Mid+Up*(H+34),{Length,58,19},InlaidJade,Q);
        }
        const int N=FMath::Max(1,int(FMath::RoundToInt(Length/650)));
        for (int I=0;I<N;++I)
        {
            const FVector C=A+(B-A)*((I+.5)/N);
            Box(C+Up*(H*.5),{62,92,H},Bank,Q);
            if (Capped)
            {
                Box(C+Up*44,{76,107,72},Limewash,Q);
                Box(C+Up*82,{82,112,7},Bank,Q);
                Box(C+Up*(H-28),{74,102,12},SlateTrim,Q);
                Box(C+Up*(H-18),{84,112,9},Bank,Q);
            }
            else
            {
                Box(C+Up*(H+29),{86,149,23},SlateTrim,Q);
                Box(C+Up*(H+46),{48,88,17},InlaidJade,Q);
            }
        }
    };
    Wall({-31600,-2500,0},{-31600,2500,0},565);
    Wall({-6310,-2500,0},{-6310,2500,0},648);
    for (double S : {-1.,1.})
    {
        const double Y=2500*S;
        Wall({-31600,Y,0},{-16800,Y,0},344);
        Wall({-15400,Y,0},{-9900,Y,0},278);
        Wall({-8500,Y,0},{-6310,Y,0},338);
        for (double X : {-17650.,-7650.}) Wall({X,Y,0},{X,8450*S,0},389);
        Wall({-17650,8450*S,0},{-7650,8450*S,0},420);
        Place(Colonnade,{-23780,2900*S,-3},{1.15,.98,1});
        Place(Colonnade,{-12650,8850*S,-3},{.94,.92,.96});
    }

    // Hand-laid gold strokes keep the plaques readable on a clean install
    // without depending on a particular system font or font atlas.
    auto Letter=[&](const TCHAR* Paths,FVector Anchor,FVector Across,FVector Down,double Width,Tint Finish=Brass)
    {
        const FVector N=FVector::CrossProduct(Across,Down).GetSafeNormal();
        FVector Last(0,0,0);
        bool Joined=false;
        while (*Paths)
        {
            if (*Paths==' ') { Joined=false; ++Paths; continue; }
            auto Digit=[](TCHAR D){ return double(D<='9' ? D-'0' : D-'a'+10); };
            const FVector P=Anchor+Across*Digit(Paths[0])+Down*Digit(Paths[1]);
            if (Joined && !P.Equals(Last))
            {
                const FVector Axis=P-Last;
                const FQuat R=FQuat::FindBetweenNormals(Up,Axis.GetSafeNormal());
                Place(RoundPost,(P+Last)*.5+N*.5,FVector(Width,Width,Axis.Size()+Width*.46)*.01,R,Finish);
            }
            Last=P;
            Joined=true;
            Paths+=2;
        }
    };
    // A full sequence of blocks, short arms, intermediate pads and crossed
    // cantilevers joins each column head to the projecting painted lintel.
    auto Capital=[&](FVector P,FQuat Q,double Scale)
    {
        auto Pad=[&](double X,double Y,double Z,double W,double D,double H,Tint Color)
        {
            Box(P+Q.RotateVector(FVector(X,Y,Z)*Scale),FVector(W,D,H)*Scale,Color,Q);
        };
        Pad(0,0,0,96,92,42,Cedar);
        Pad(0,0,19,104,99,7,Brass);
        for (int Tier=0;Tier<3;++Tier)
        {
            const double Half=61+27*Tier, Z=34+46*Tier, X=Tier*30;
            Pad(X,0,Z,39,Half*2,20,Tier==1 ? Cedar : Scroll);
            Pad(X+24,0,Z+18,100,27,20,InlaidJade);
            for (double S : {-1.,1.})
            {
                Pad(X,S*(Half-13),Z+17,34,31,17,Cedar);
                Pad(X,S*(Half-13),Z+27,38,35,5,Brass);
                Pad(X+14,S*(Half-13),Z+35,66,26,14,Scroll);
            }
        }
        Beam(P+Q.RotateVector(FVector(-35,0,48)*Scale),P+Q.RotateVector(FVector(166,0,155)*Scale),
             Scale*28,Scale*31,Cedar);
    };
    // Four front bases share a single limestone section. Keep the original
    // foot and bearing as thin, solid courses at either end of the profile.
    FProcMeshSection Sockets;
    Sockets.bEnableCollision=false;
    auto CarveBase=[&](FVector At)
    {
        struct FCourse { double R,Z,Relief,Edge; };
        static constexpr FCourse Profile[]={
            {59.,4.,0.,.06},{63.,6.,0.,.23},{63.,10.,0.,1.6},{61.,13.,0.,2.2},
            {57.,14.,0.,.38},{56.,16.,0.,.07},{56.,19.,0.,.38},{60.,20.,0.,1.3},
            {61.,23.,.24,2.},{60.,28.,.72,2.},{57.,34.,1.13,2.},{53.,39.,.89,2.},
            {48.,43.,0.,1.4},{46.,44.,0.,.2},{46.,46.,0.,.15},{49.,47.,0.,1.2},
            {50.,49.,0.,2.},{50.,52.,0.,1.6},{47.,55.,0.,.72},{44.,56.,0.,.1}
        };
        constexpr int Segments=72;
        const int First=Sockets.ProcVertexBuffer.Num();
        const double Phase=At.Y*.149;
        const double Seed=.52+.32*FMath::Cos(Phase);
        for (int Row=0;Row<int(UE_ARRAY_COUNT(Profile));++Row)
        {
            const FCourse& C=Profile[Row];
            const FCourse& A=Profile[FMath::Max(0,Row-1)];
            const FCourse& B=Profile[FMath::Min(int(UE_ARRAY_COUNT(Profile))-1,Row+1)];
            for (int I=0;I<Segments;++I)
            {
                const double Angle=2.*UE_DOUBLE_PI*I/Segments;
                const FVector Across(FMath::Cos(Angle),FMath::Sin(Angle),0.);
                const FVector Along(-Across.Y,Across.X,0.);
                const double Petal=12.*Angle+Phase;
                const double Flute=FMath::Cos(Petal);
                const double Wear=.27*FMath::Sin(7.*Angle+Phase)+.14*FMath::Cos(17.*Angle-Phase+C.Z*.27);
                const double Radius=C.R+C.Relief*Flute+Wear;
                const double Rise=(A.R-B.R+(A.Relief-B.Relief)*Flute)/(B.Z-A.Z);
                auto& V=Sockets.ProcVertexBuffer.AddDefaulted_GetRef();
                V.Position=At+Across*Radius+Up*(C.Z+Wear*.47);
                V.Normal=(Across+Up*Rise+Along*(12.*C.Relief*FMath::Sin(Petal)/Radius)).GetSafeNormal();
                V.Tangent.TangentX=FVector::VectorPlaneProject(Along,V.Normal).GetSafeNormal();
                V.UV0=FVector2D(C.Edge,Seed);
                V.Color=FColor::White;
                Sockets.SectionLocalBox+=V.Position;
                if (!Row) continue;
                const int J=First+(Row-1)*Segments+I,K=First+(Row-1)*Segments+(I+1)%Segments;
                Sockets.ProcIndexBuffer.Append({J,J+Segments,K,K,J+Segments,K+Segments});
            }
        }
    };
    auto Pillar=[&](FVector At,double H,double D,FQuat Q,bool Front=false)
    {
        Solid(At+Up*(H*.5),{D*1.26,D*1.26,H});
        if (Front && Style.Xianchu && BankStone)
        {
            Post(At+Up*2.5,D*1.61,5.,SlateTrim);
            CarveBase(At);
            Post(At+Up*56.,D*1.18,6.,Chalk);
        }
        else
        {
            Post(At+Up*19,D*1.64,38,SlateTrim);
            Post(At+Up*48,D*1.4,22,Chalk);
        }
        Post(At+Up*((H+54)*.5),D,H-54,Cedar);
        for (double Z : {66.,H-46.})
        {
            Post(At+Up*Z,D*1.10,19,Scroll);
            Post(At+Up*(Z+11),D*1.13,4,Brass);
        }
        Capital(At+Up*H,Q,D/84.);
    };

    // A shadow-only mesh shares all instance transforms and has no collision.
    // On failure the detailed mesh keeps casting instead of losing the shadow.
    auto ShadowBatch=[&](const TCHAR* Path,const TArray<FTransform>& Group,bool Lantern)
        -> UInstancedStaticMeshComponent*
    {
        auto* Shape=LoadObject<UStaticMesh>(nullptr,Path);
        if (!Shape) return nullptr;
        auto* Proxy=NewObject<UInstancedStaticMeshComponent>(this);
        Proxy->SetupAttachment(RootComponent);
        Proxy->SetMobility(EComponentMobility::Movable);
        Proxy->SetStaticMesh(Shape);
        Proxy->SetCanEverAffectNavigation(false);
        Proxy->SetGenerateOverlapEvents(false);
        Proxy->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Proxy->SetAffectDistanceFieldLighting(false);
        Proxy->SetHiddenInGame(true);
        Proxy->SetCastHiddenShadow(true);
        Proxy->SetCastShadow(true);
        if (Lantern) Proxy->SetCullDistances(6900,9000);
        Proxy->AddInstances(Group,false,false,false);
        Proxy->RegisterComponent();
        if (!Proxy->IsRegistered() || Proxy->GetInstanceCount()!=Group.Num())
        {
            Proxy->DestroyComponent();
            return nullptr;
        }
        Parts.Add(Proxy);
        return Proxy;
    };

    struct FMountedFascia { UProceduralMeshComponent* Panel; UInstancedStaticMeshComponent* Caster; };
    auto MountFascia=[&](const FPaintedFascia& Fascia,const TArray<FTransform>& BeamCores,const FTransform& World)
    {
        auto* Panel=NewObject<UProceduralMeshComponent>(this);
        Panel->SetupAttachment(RootComponent);
        Panel->SetMobility(EComponentMobility::Movable);
        Panel->SetRelativeTransform(World.GetRelativeTransform(Space));
        Panel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Panel->SetGenerateOverlapEvents(false);
        Panel->SetCanEverAffectNavigation(false);
        Panel->SetProcMeshSection(0,Fascia.Mesh);
        Panel->SetMaterial(0,Surfaces[Scroll]);
        auto* Caster=BeamCores.Num()==Fascia.Beams ?
            ShadowBatch(TEXT("/Engine/BasicShapes/Cube.Cube"),BeamCores,false) : nullptr;
        Panel->SetCastShadow(!Caster);
        Panel->RegisterComponent();
        Parts.Add(Panel);
        return FMountedFascia{Panel,Caster};
    };

    // The theatre is an open pass-through stage. The upper storey and balcony
    // sit above the playable arch, with the paper reflection in front of it.
    int32 PaintedBeams=0;
    auto Gate=[&](double X,bool Theatre,bool End)
    {
        const double Inside=Theatre ? 695. : 482.;
        const double Outside=Theatre ? 1510. : 1060.;
        const double Depth=Theatre ? 452. : 284.;
        const double H=Theatre ? 595. : 527.;
        const double W=Outside+228;
        const bool Painted=Style.Caifang && (!End || Style.Xianfang);
        FPaintedFascia Fascia;
        TArray<FTransform> BeamCores;
        auto Frieze=[&](FVector At,FVector Size,bool SecondRow)
        {
            if (!Painted)
            {
                Box(At,Size,Scroll);
                return;
            }
            Fascia.Lay(At-FVector(X,0,H),Size.X,Size.Y,Size.Z,SecondRow);
            if (Style.Fangying)
            {
                // Fit the caster inside the narrowest part of both mouldings.
                // Keep the visible profile, its surface normals and UVs intact.
                Size.X-=2.*FPaintedFascia::ReliefDepth(Size.X,Size.Z);
                BeamCores.Add(FTransform(FQuat::Identity,Base+At,Size*.01).GetRelativeTransform(Space));
            }
        };
        for (double S : {-1.,1.})
        {
            for (double T : {-1.,1.})
            {
                for (double Y : {Inside,Outside})
                    Pillar({X+Depth*T,Y*S,0},H,Theatre ? 97. : 78.,Turn(T>0 ? 0 : 180),End && T<0.);
                if (Theatre)
                    Pillar({X+Depth*T,S*(Inside+Outside)*.5,0},H,81,Turn(T>0 ? 0 : 180));
            }
            const double Span=Outside-Inside, Mid=S*(Outside+Inside)*.5;
            Box({X,Mid,245},{96,Span,491},Cedar);
            Solid({X,Mid,245},{108,Span,491});
            Box({X-56,Mid,263},{22,Span-75,351},InlaidJade);
            for (int Bar=-7;Bar<=7;++Bar)
                Box({X-73,Mid+Bar*(Span-96)/15,260},{23,12,362},Planks);
            for (double Z : {84.,311.,441.})
                Box({X-81,Mid,Z},{31,Span-35,19},Cedar);
            // Horizontal framing and coloured cloud bands.
            for (double Z : {H-31,H+115})
            {
                Box({X+S*Depth,0,Z},{98,2*W,77},Cedar);
                Frieze({X+S*(Depth+52),0,Z},{9,2*W-54,48},(S>0)!=(Z>H));
                Box({X+S*(Depth+58),0,Z-26},{6,2*W,5},Brass);
                Box({X,S*Outside,Z},{2*Depth+85,89,71},Planks);
            }
            Light({X-Depth-135,S*Inside,365},Warm,1820,627);
            if (!End) Place(Lamp,{X-Depth-245,S*(Inside+213),0},FVector(1.08),Turn(180));
        }
        const double Header=H+169;
        Box({X,0,Header},{2*Depth+217,2*W,72},Planks);
        Solid({X,0,H+57},{2*Depth+132,2*Outside,164});
        for (int I=-13;I<=13;++I)
            Box({X,W*I/14,Header-56},{2*Depth+388,36,41},Cedar);
        const double Mirror=Theatre ? 1. : .72;
        Place(Shades,{X-Depth-90,0,H-169},{.92,Mirror,.94});
        if (Theatre)
        {
            // Deep lower skirt, open balcony and upper roof of the theatre.
            Place(Eaves,{X+21,0,137},{.58,.96,.754});
            Box({X,0,969},{818,2924,380},Cedar);
            Box({X-416,0,985},{24,2820,320},Ink);
            Box({X-497,0,866},{260,3050,59},Planks);
            for (int J=-5;J<=5;++J)
            {
                Box({X-469,J*272.,1022},{62,46,322},Cedar);
                Box({X-473,J*272.,1139},{88,64,43},Scroll);
                if (J==5) continue;
                for (int K=1;K<6;++K)
                    Box({X-447,J*272.+K*45.,1032},{21,10,254},Planks);
            }
            for (int I=-22;I<=22;++I)
                Box({X-615,I*65.,931},{19,19,105},Cedar);
            Box({X-615,0,984},{25,2960,17},Brass);
            Frieze({X-480,0,1170},{171,3157,89},true);
            Place(Roof,{X-37,0,592},{.68,1.47,.88});
        }
        else
        {
            Place(Roof,{X-28,0,165},{.51,1.24,.85});
        }
        if (Painted)
        {
            if (End) PaintedBeams+=Fascia.Beams;
            [[maybe_unused]] const auto [Panel,Caster]=MountFascia(Fascia,BeamCores,FTransform(Base+FVector(X,0,H)));
#if !UE_BUILD_SHIPPING
            if (End)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_XIANFANG x=%.0f beams=%d flowers=%d faces=%d invalid=%d material=%s collision=%d shadow=%d cores=%d"),
                    X,Fascia.Beams,Fascia.Flowers,Fascia.Mesh.ProcIndexBuffer.Num()/3,Fascia.Invalid,
                    *GetNameSafe(Panel->GetMaterial(0)),int(Panel->GetCollisionEnabled()),int(Panel->CastShadow),
                    Caster && Caster->bHiddenInGame && Caster->CastShadow && Caster->bCastHiddenShadow ?
                        Caster->GetInstanceCount() : 0);
            }
            else if (Caster)
            {
                UE_LOG(LogTemp,Display,TEXT("JC_FANGYING x=%.0f cores=%d faces=%d hidden=%d cast=%d collision=%d"),
                    X,Caster->GetInstanceCount(),Caster->GetStaticMesh()->GetNumTriangles(0)*Caster->GetInstanceCount(),
                    int(Caster->bHiddenInGame),int(Caster->CastShadow && Caster->bCastHiddenShadow),
                    int(Caster->GetCollisionEnabled()));
            }
            if (!End) UE_LOG(LogTemp,Display,TEXT("JC_CAIFANG x=%.0f beams=%d flowers=%d faces=%d invalid=%d material=%s collision=%d shadow=%d"),
                X,Fascia.Beams,Fascia.Flowers,Fascia.Mesh.ProcIndexBuffer.Num()/3,Fascia.Invalid,
                *GetNameSafe(Panel->GetMaterial(0)),int(Panel->GetCollisionEnabled()),int(Panel->CastShadow));
#endif
        }
        if (End) Place(Doors,{X+62,0,313},{1.46,1.44,1.02});
        const double Face=X-Depth-118, Top=H-8;
        // Keep the original blocks and lettering as missing-asset fallbacks.
        if (End ? Style.Xianbian : Style.Yunbian)
        {
            const TCHAR* Path=End ? TEXT("/Game/Xianbian/SM_Xianbian.SM_Xianbian") :
                Theatre ? TEXT("/Game/Yunbian/SM_YunbianStage.SM_YunbianStage") :
                TEXT("/Game/Yunbian/SM_YunbianGate.SM_YunbianGate");
            auto* Board=LoadObject<UStaticMesh>(nullptr,Path);
            if (Board && Board->GetStaticMaterials().Num()==2 && Board->GetMaterial(0) && Board->GetMaterial(1))
            {
                auto* Sign=NewObject<UStaticMeshComponent>(this);
                Sign->SetupAttachment(RootComponent);
                Sign->SetMobility(EComponentMobility::Movable);
                Sign->SetStaticMesh(Board);
                Sign->SetCanEverAffectNavigation(false);
                Sign->SetGenerateOverlapEvents(false);
                Sign->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Sign->SetRelativeTransform(FTransform(Base+FVector(Face,0,Top)).GetRelativeTransform(Space));
                Sign->RegisterComponent();
                Parts.Add(Sign);
#if !UE_BUILD_SHIPPING
                UE_LOG(LogTemp,Display,TEXT("JC_%s mesh=%s x=%.0f z=%.0f slots=%d collision=%d shadow=%d"),
                    End ? TEXT("XIANBIAN") : TEXT("YUNBIAN"),*Board->GetName(),Face,Top,Sign->GetNumMaterials(),
                    int(Sign->GetCollisionEnabled()),int(Sign->CastShadow));
#endif
                return;
            }
        }
        Box({Face,0,Top},{39,548,162},Ink);
        for (double S : {-1.,1.})
        {
            Box({Face-19,0,Top+S*79},{13,560,10},Brass);
            Box({Face-19,S*269,Top},{13,9,164},Brass);
        }
        auto Glyph=[&](const TCHAR* Path,double U)
        {
            Letter(Path,{Face-25,U-58,Top+57},{0,8.2,0},{0,0,-8.2},7.6);
        };
        if (Theatre)
        {
            Glyph(TEXT("717c5d 145447391b 7479bd 86c3 8799db"),-154);
            Glyph(TEXT("3113 2343 1545 1747 353c5b 91a2 62c2 7384 b3a4 55d5 6669 66c6c969 67c7 897b5d a9adcddb"),0);
            Glyph(TEXT("6124b4 a2c6 37b7bd3d37"),154);
        }
        else if (!End)
        {
            Glyph(TEXT("21c1 5156 9196 2335 b395 16d6 383d 38b8bd 3aba 3cbc"),-81);
            Glyph(TEXT("2132 1343271a 373d 3749 62d2ddbd 64b4 66a6aa6a66"),81);
        }
        else
            for (int I=-3;I<=3;++I) Box({Face-25,I*62.,Top},{9,42,42},I ? InlaidJade : Brass,FRotator(0,0,45).Quaternion());
    };
    Gate(-29300,false,false);
    Gate(-18800,true,false);
    Gate(-6530,false,true);
    if (Style.Xianhuan)
    {
        auto* Bronze=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Tongxiu/M_TongxiuBronze.M_TongxiuBronze"),nullptr,LOAD_NoWarn);
        auto* Lacquer=LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Tongxiu/M_TongxiuLacquer.M_TongxiuLacquer"),nullptr,LOAD_NoWarn);
        if (Bronze && Lacquer)
        {
            FOfferingTrim Trim;
            Trim.Make();
            auto* Hardware=NewObject<UProceduralMeshComponent>(this);
            Hardware->SetupAttachment(RootComponent);
            Hardware->SetMobility(EComponentMobility::Movable);
            Hardware->SetRelativeTransform(FTransform(Base+FVector(-6530.,0.,0.)).GetRelativeTransform(Space));
            Hardware->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Hardware->SetGenerateOverlapEvents(false);
            Hardware->SetCanEverAffectNavigation(false);
            Hardware->SetProcMeshSection(0,Trim.Bronze);
            Hardware->SetMaterial(0,Bronze);
            Hardware->SetProcMeshSection(1,Trim.Wood);
            Hardware->SetMaterial(1,Lacquer);
            Hardware->RegisterComponent();
            Parts.Add(Hardware);
#if !UE_BUILD_SHIPPING
            int Invalid=0;
            for (const auto* Section:{&Trim.Bronze,&Trim.Wood})
            {
                for (const auto& V:Section->ProcVertexBuffer)
                {
                    const FVector P=V.Position;
                    if (P.ContainsNaN() || !V.Normal.IsNormalized() || !V.Tangent.TangentX.IsNormalized() ||
                        P.X< -128. || P.X> -20. || FMath::Abs(P.Y)>1001. || P.Z<130. || P.Z>455.) ++Invalid;
                }
                for (uint32 Id:Section->ProcIndexBuffer)
                    if (!Section->ProcVertexBuffer.IsValidIndex(Id)) ++Invalid;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_XIANHUAN plates=%d studs=%d diamonds=%d bronze=%d timber=%d invalid=%d materials=%s,%s collision=%d"),
                Trim.Rosettes,Trim.Studs,Trim.Diamonds,Trim.Bronze.ProcIndexBuffer.Num()/3,Trim.Wood.ProcIndexBuffer.Num()/3,
                Invalid,*GetNameSafe(Hardware->GetMaterial(0)),*GetNameSafe(Hardware->GetMaterial(1)),
                int(Hardware->GetCollisionEnabled()));
#endif
        }
    }
    if (Sockets.ProcVertexBuffer.Num())
    {
        auto* Bases=NewObject<UProceduralMeshComponent>(this);
        Bases->SetupAttachment(RootComponent);
        Bases->SetMobility(EComponentMobility::Movable);
        Bases->SetRelativeTransform(FTransform(Base).GetRelativeTransform(Space));
        Bases->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Bases->SetCanEverAffectNavigation(false);
        Bases->SetGenerateOverlapEvents(false);
        Bases->SetProcMeshSection(0,Sockets);
        Bases->SetMaterial(0,BankStone);
        Bases->RegisterComponent();
        Parts.Add(Bases);
#if !UE_BUILD_SHIPPING
        int Invalid=0;
        double Radius=0.;
        for (const auto& V:Sockets.ProcVertexBuffer)
        {
            const FVector P=V.Position;
            const double Y=FMath::Abs(P.Y);
            const double R=FVector2D(P.X+6814.,Y-(Y<771. ? 482. : 1060.)).Size();
            Radius=FMath::Max(Radius,R);
            if (P.ContainsNaN() || !V.Normal.IsNormalized() || R<43. || R>64. || P.Z<3.5 || P.Z>56.5) ++Invalid;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_XIANCHU bases=%d faces=%d radius=%.2f invalid=%d stone=%s collision=%d"),
            Sockets.ProcVertexBuffer.Num()/1440,Sockets.ProcIndexBuffer.Num()/3,Radius,Invalid,
            *GetNameSafe(Bases->GetMaterial(0)),int(Bases->GetCollisionEnabled()));
#endif
    }
    // The outer brass fillet follows the actual interaction radius. Lay the
    // lotus tips inside it, on a low stone bed just above the uneven pavers.
    if (Style.Huanwen && Inlay && PatinatedStone && Paved)
    {
        FProcMeshSection Bed,Lines;
        Bed.bEnableCollision=Lines.bEnableCollision=false;
        constexpr int Segments=192;
        constexpr double R=River::EntryRadius;
        auto Course=[](FProcMeshSection& Mesh,double Inner,double Outer,double Low,double High,
                       double Slope,double Petal=0.)
        {
            const int First=Mesh.ProcVertexBuffer.Num();
            for (int I=0;I<Segments;++I)
            {
                const double A=2.*UE_DOUBLE_PI*I/Segments;
                const FVector Radial(FMath::Cos(A),FMath::Sin(A),0.);
                const double Tip=Petal*FMath::Square(FMath::Sin(12.*A));
                const FVector N=(FVector::UpVector+Slope*Radial).GetSafeNormal();
                for (int Edge=0;Edge<2;++Edge)
                {
                    auto& V=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                    V.Position=Radial*((Edge ? Outer : Inner)-Tip)+FVector::UpVector*(Edge ? High : Low);
                    V.Normal=N;
                    V.Tangent.TangentX=FVector::VectorPlaneProject(FVector::ForwardVector,N).GetSafeNormal();
                    V.UV0=FVector2D(V.Position.X,V.Position.Y)*.01;
                    V.Color=FColor::White;
                    Mesh.SectionLocalBox+=V.Position;
                }
                const int J=First+2*I,K=First+2*((I+1)%Segments);
                Mesh.ProcIndexBuffer.Append({J,K,J+1,J+1,K,K+1});
            }
        };
        Course(Bed,R-38.,R-35.,.7,2.,-.43);
        Course(Bed,R-35.,R-3.,2.,2.,0.);
        Course(Bed,R-3.,R,2.,.7,.43);
        Course(Lines,R-34.,R-32.,2.12,2.32,-.1);
        Course(Lines,R-15.,R-11.,2.22,2.22,0.,14.);
        Course(Lines,R-10.,R-7.,2.28,2.52,-.08);
        Course(Lines,R-7.,R-3.,2.52,2.2,.08);
        auto* Border=NewObject<UProceduralMeshComponent>(this);
        Border->SetupAttachment(RootComponent);
        Border->SetMobility(EComponentMobility::Movable);
        Border->SetRelativeTransform(FTransform(River::Exit).GetRelativeTransform(Space));
        Border->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Border->SetGenerateOverlapEvents(false);
        Border->SetCanEverAffectNavigation(false);
        Border->SetCastShadow(false);
        Border->SetProcMeshSection(0,Bed);
        Border->SetMaterial(0,PatinatedStone);
        Border->SetProcMeshSection(1,Lines);
        Border->SetMaterial(1,Inlay);
        Border->RegisterComponent();
        Parts.Add(Border);
#if !UE_BUILD_SHIPPING
        UE_LOG(LogTemp,Display,TEXT("JC_HUANWEN radius=%.1f stone=%d brass=%d materials=%s,%s collision=%d"),
            R,Bed.ProcIndexBuffer.Num()/3,Lines.ProcIndexBuffer.Num()/3,
            *GetNameSafe(Border->GetMaterial(0)),*GetNameSafe(Border->GetMaterial(1)),
            int(Border->GetCollisionEnabled()));
#endif
    }

    Solid({-6530,0,305},{95,918,610});

    // Carved level gauge on the dry stone immediately before the first cut.
    // Two black lines at consecutive divisions are the first rubbing clue.
    Solid({-28077,-586,96},{46,74,198});
    auto* Gauge=Style.Quming ? LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Quming/SM_Quming.SM_Quming")) : nullptr;
    if (Gauge && Gauge->GetStaticMaterials().Num()==2 && Gauge->GetMaterial(0) && Gauge->GetMaterial(1))
    {
        auto* Stone=NewObject<UStaticMeshComponent>(this);
        Stone->SetupAttachment(RootComponent);
        Stone->SetMobility(EComponentMobility::Movable);
        Stone->SetStaticMesh(Gauge);
        if (Style.Huimo)
        {
            const int Slot=Stone->GetMaterialIndex(TEXT("Stone"));
            if (Slot!=INDEX_NONE)
                if (auto* InkFinish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Quming/M_HuimoGauge.M_HuimoGauge")))
                    RulerMID=Stone->CreateDynamicMaterialInstance(Slot,InkFinish);
            UE_LOG(LogTemp,Display,TEXT("JC_HUIMO slot=%d bound=%d"),Slot,int(RulerMID && Stone->GetMaterial(Slot)==RulerMID));
        }
        Stone->SetCanEverAffectNavigation(false);
        Stone->SetGenerateOverlapEvents(false);
        Stone->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Stone->SetRelativeTransform(FTransform(Base+FVector(-28077,-586,0)).GetRelativeTransform(Space));
        Stone->SetCullDistance(12000);
        Stone->RegisterComponent();
        Parts.Add(Stone);
#if !UE_BUILD_SHIPPING
        UE_LOG(LogTemp,Display,TEXT("JC_QUMING mesh=%s slots=%d collision=%d shadow=%d"),
            *GetNameSafe(Stone->GetStaticMesh()),Stone->GetNumMaterials(),
            int(Stone->GetCollisionEnabled()),int(Stone->CastShadow));
#endif
    }
    else
    {
        Box({-28077,-586,96},{42,68,192},Chalk);
        Box({-28077,-586,203},{57,95,26},SlateTrim);
        Box({-28077,-586,218},{33,66,7},Brass);
        for (int J=0;J<13;++J)
            Box({-28100,-586,21+13.*J},{6,J%3 ? 18. : 49.,3},J==5 || J==6 ? Ink : Brass);
        for (double H : {86.,99.})
            Box({-28077,-551,H},{44,3,4},Ink);
    }
    Place(Lamp,{-28100,-815,0},FVector(.74));

    // An ankle-deep reflecting apron sits in front of the raised stage.
    // Its flat collision is shared with the main road, including the paper
    // figure at (-19800,0). The reversed writing is a real inset on the rim.
    Water({-19695,0,3.9},796,1008);
    for (double S : {-1.,1.})
    {
        Box({-19695,S*521,3},{860,35,4},SlateTrim);
        Box({-19695,S*510,5.2},{857,3,2},Inlay ? WornBrass : Brass);
        Box({-19695+S*408,0,3},{28,1012,4},SlateTrim);
        for (double Y : {777.,1065.})
            Box({-19696,Y*S,1},{1250,17,4},SlateTrim);
    }
    // Keep the entire tablet clear of the 79.54 cm plinth at (-19252,695).
    // Its centre remains inside the existing 175 cm rubbing radius.
    const FVector Tablet=Inlay ? FVector(-19442,687,0) : FVector(-19366,707,0);
    Box(Tablet+Up*6,Inlay ? FVector(201,208,14) : FVector(252,256,14),SlateTrim);
    Box(Tablet+Up*14,Inlay ? FVector(181,186,5) : FVector(227,230,5),PatinatedStone ? InkStone : Ink);
    // 归 extends the reflection beyond the three characters on the plaque.
    auto* CastBrass=Inlay && PatinatedStone && Style.Zhuzi ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Wenjin/M_ZhuziBrass.M_ZhuziBrass")) : nullptr;
    FProcMeshSection Glyph;
    if (CastBrass && CastGui(Glyph))
    {
        auto* CastLetter=NewObject<UProceduralMeshComponent>(this);
        CastLetter->SetupAttachment(RootComponent);
        CastLetter->SetMobility(EComponentMobility::Movable);
        CastLetter->SetRelativeTransform(FTransform(Base+Tablet).GetRelativeTransform(Space));
        CastLetter->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        CastLetter->SetGenerateOverlapEvents(false);
        CastLetter->SetCanEverAffectNavigation(false);
        CastLetter->SetProcMeshSection(0,Glyph);
        CastLetter->SetMaterial(0,CastBrass);
        CastLetter->RegisterComponent();
        Parts.Add(CastLetter);
#if !UE_BUILD_SHIPPING
        UE_LOG(LogTemp,Display,TEXT("JC_ZHUZI faces=%d vertices=%d material=%s collision=%d"),
            Glyph.ProcIndexBuffer.Num()/3,Glyph.ProcVertexBuffer.Num(),*GetNameSafe(CastLetter->GetMaterial(0)),
            int(CastLetter->GetCollisionEnabled()));
#endif
    }
    else
    {
        const double Pitch=Inlay ? 9.6 : 12.;
        const FVector Start=Inlay ? Tablet+FVector(8*Pitch,-7.5*Pitch,14.9) : FVector(-19282,620,20);
        Letter(TEXT("333b 515a4d 73c3cb7b 77c7"),Start,{0,Pitch,0},{-Pitch,0,0},
               Inlay ? 8.4 : 10.,Inlay ? WornBrass : Brass);
    }
    Light({-19553,356,337},Cool,1200,675);

    // Pools frame the axial road without cutting across its side entries.
    auto* Lily=PoolSurface!=Surfaces[Spring].Get() ?
        LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Quanting/SM_QuantingLily.SM_QuantingLily")) : nullptr;
    if (!Lily) PoolSurface=Surfaces[Spring].Get();
    TArray<FTransform> Flowers;
    auto* EastBank=Style.Shixia && BankStone && EastShelf ? LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Shixia/M_ShixiaBank.M_ShixiaBank"),nullptr,LOAD_NoWarn) : nullptr;
    int32 RimBlocks=0,FinishedPools=0,RimFaces=0;
    auto Pool=[&](FVector P,double Length,double Span,bool Gauge=false)
    {
        const int FirstFlower=Flowers.Num();
        Water(P+Up*3.2,Length,Span,true,0,Gauge,Lily ? &Flowers : nullptr);
        if (BedWater && PoolSurface==BedWater)
        {
            FPaver Rim(17330+FinishedPools);
            Rim.DressCoping=EastBank && P.X==-12650. && FMath::Abs(P.Y)==1110. && Length==4410. && Span==845.;
            auto* Stone=Rim.DressCoping ? EastBank : BankStone;
            // The long courses own the corners. Keep the inner faces 21.5 cm
            // from PoolBox, matching the reflected ray in xili_import.py.
            auto Course=[&](FVector Centre,FVector U,FVector V,double Run)
            {
                const int32 N=FMath::Max(1,FMath::RoundToInt(Run/105.));
                const double Pitch=Run/N;
                for (int32 I=0;I<N;++I)
                    Rim.Lay(Centre+U*(Pitch*(I+.5)-Run*.5),U,V,.5*Pitch,21.5,true);
            };
            for (double S : {-1.,1.})
            {
                const FVector Along(0,S*Span*.5,0),End(S*Length*.5,0,0);
                Course(Along,FVector::ForwardVector,FVector::RightVector,Length+43.);
                Course(End,FVector::RightVector,-FVector::ForwardVector,Span-43.);
                // Recessed joint backing and a simple caster for each side.
                Box(P+Along+Up*5,{Length+40,40,21},SlateTrim);
                Box(P+End+Up*5,{40,Span-40,21},SlateTrim);
            }
            auto* Edge=NewObject<UProceduralMeshComponent>(this);
            Edge->SetupAttachment(RootComponent);
            Edge->SetMobility(EComponentMobility::Movable);
            Edge->SetRelativeTransform(FTransform(Base+P).GetRelativeTransform(Space));
            Edge->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Edge->SetGenerateOverlapEvents(false);
            Edge->SetCanEverAffectNavigation(false);
            Edge->SetCastShadow(false);
            Edge->SetProcMeshSection(0,Rim.Mesh);
            Edge->SetMaterial(0,Stone);
            Edge->RegisterComponent();
            Parts.Add(Edge);
            if (Edge->IsRegistered() && Edge->GetCollisionEnabled()==ECollisionEnabled::NoCollision &&
                Edge->GetMaterial(0)==Stone && !Edge->CastShadow)
            {
                ++FinishedPools;
#if !UE_BUILD_SHIPPING
                if (Rim.DressCoping)
                    UE_LOG(LogTemp,Display,TEXT("JC_SHIXIA y=%.0f stones=%d vertices=%d triangles=%d material=%s"),
                        P.Y,Rim.Count,Rim.Mesh.ProcVertexBuffer.Num(),Rim.Mesh.ProcIndexBuffer.Num()/3,*GetNameSafe(Stone));
#endif
            }
            RimBlocks+=Rim.Count;
            RimFaces+=Rim.Mesh.ProcIndexBuffer.Num()/3;
        }
        else
        {
            for (double S : {-1.,1.})
            {
                Box(P+FVector(0,S*Span*.5,7),{Length+42,43,23},SlateTrim);
                Box(P+FVector(S*Length*.5,0,7),{43,Span,23},SlateTrim);
                Box(P+FVector(0,S*(Span*.5-21),12),{Length,4,5},InlaidJade);
            }
        }
        if (Flowers.Num()!=FirstFlower) return;
        for (int I=-2;I<=2;++I)
        {
            const double Angle=I*85.;
            const FVector C=P+FVector(I*Length*.168,Span*.28*FMath::Sin(Angle),6);
            if (Lily)
            {
                // Keep the pad footprints in quanting_water.py aligned with the instances.
                const double Phase=I*2.39996323+P.X*.0021+P.Y*.0037;
                const double Scale=.88+.1*FMath::Cos(Phase*1.73)+.035*I;
                Flowers.Add(FTransform(FQuat(Up,Phase),Base+C-Up*2.8,FVector(Scale)).GetRelativeTransform(Space));
                continue;
            }
            Post(C,54+4*I,3,InlaidJade);
            for (int J=0;J<8;++J)
            {
                const FQuat Q=Turn(Angle+J*45.);
                Place(Bead,C+Q.RotateVector({9,0,4}),{.28,.092,.065},Q,Chalk);
            }
            Post(C+Up*7,9,6,Brass);
        }
    };
    for (double S : {-1.,1.})
    {
        Pool({-22600,1020*S,0},2780,610);
        Pool({-12650,1110*S,0},4410,845);
        for (double X : {-30300.,-27530.,-25920.,-24100.,-21040.,-17350.,-15000.,-12650.,-10300.,-7870.})
        {
            Place(Lamp,{X,S*603,0},FVector(.92),Turn(S>0 ? -90 : 90));
            Solid({X,S*603,68},{47,47,138});
        }
    }

    // Covered side gates, with the path kept clear along each centreline.
    for (double S : {-1.,1.})
    {
        for (double X : {-16100.,-9200.})
        {
            FPaintedFascia Fascia;
            TArray<FTransform> Cores;
            for (double D : {-1.,1.})
            {
                for (double K : {-1.,1.})
                    Pillar({X+K*595,2500*S+D*162,0},404,65,Turn(D*90));
                const FVector At(X,2500*S+D*162,416);
                const FVector Size(1420,67,42);
                if (Style.Mencai)
                {
                    // Local depth runs north/south. Both beams have a weathered outer face.
                    Fascia.Lay({D*162,0,0},Size.Y,Size.X,Size.Z,D*S>0.);
                    const double Inset=FPaintedFascia::ReliefDepth(Size.Y,Size.Z);
                    Cores.Add(FTransform(FQuat::Identity,Base+At,(Size-FVector(0,2.*Inset,0))*.01).GetRelativeTransform(Space));
                }
                else Box(At,Size,Scroll);
                Box({X,2500*S+D*162,448},{1480,84,18},Cedar);
                Box({X+D*317,4060*S,0},{24,3800,5},SlateTrim);
            }
            if (Fascia.Beams)
            {
                [[maybe_unused]] const auto [Panel,Proxy]=MountFascia(Fascia,Cores,FTransform(Turn(90),Base+FVector(X,2500*S,416)));
                PaintedBeams+=Fascia.Beams;
#if !UE_BUILD_SHIPPING
                UE_LOG(LogTemp,Display,TEXT("JC_MENCAI x=%.0f y=%.0f beams=%d flowers=%d faces=%d invalid=%d material=%s collision=%d shadow=%d cores=%d"),
                    X,S*2500,Fascia.Beams,Fascia.Flowers,Fascia.Mesh.ProcIndexBuffer.Num()/3,Fascia.Invalid,
                    *GetNameSafe(Panel->GetMaterial(0)),int(Panel->GetCollisionEnabled()),int(Panel->CastShadow),Proxy ? Proxy->GetInstanceCount() : 0);
#endif
            }
            Box({X,2500*S,520},{1500,545,59},Planks);
            Solid({X,2500*S,504},{1480,533,148});
            Place(Roof,{X,2500*S-15,205},{.28,.724,.475},Turn(90));
            Place(Shades,{X,(2500-236)*S,344},{.61,.45,.66},Turn(90*S));
            if (Paved) Pave({X,S*3707,0},3204,613,5,true);
            else for (int J=0;J<22;++J)
                Box({X,S*(2180+J*152.),-.72},{613,149,4},Chalk);
            for (double Y : {3460.,4670.,6230.})
                for (double K : {-1.,1.}) Place(Lamp,{X+K*446,Y*S,0},FVector(.83));
        }
        if (Paved) Pave({-12661.5,5600*S,0},6343,576,5,false);
        else for (int I=0;I<38;++I)
        {
            const double X=-15751.+I*167.;
            Box({X,5600*S,-.67},{164,576,4},Chalk);
        }
        for (double K : {-1.,1.}) Box({-12650,5600*S+K*296,0},{6310,21,6},SlateTrim);

        // A framed skyline behind the side walls reads above the galleries.
        for (int J=-1;J<=1;++J)
        {
            const double Scale=(J==0 ? 1.12 : .79)+(S>0 ? .09 : 0.);
            Place(S>0 ? Pagoda : Pavilion,{-12650+2720.*J,9770*S,135},FVector(Scale));
        }
        // A second wall and a row of roofs behind the end doors prevent
        // a view straight into the lower courtyard while approaching the gate.
        Place(Pavilion,{-5050,S*1530,80},FVector(.95));
        Place(Pavilion,{-32640,S*1395,0},FVector(.84));
    }
    Box({-5180,0,152},{2185,7100,674},SlateTrim);
    Box({-32640,0,108},{2150,5900,588},SlateTrim);

    // North court. The patterned stones are a short listening path. An
    // optional pair of ramps leads to the timber lookout on the far side.
    Place(Inscription,{-16104,6260,0},FVector(.84),Turn(-90));
    Solid({-16104,6260,159},{306,58,320});
    auto TileGroup=[this](UStaticMesh* Geometry)
    {
        auto* Group=NewObject<UInstancedStaticMeshComponent>(this);
        Group->SetupAttachment(RootComponent);
        Group->SetMobility(EComponentMobility::Movable);
        Group->SetCanEverAffectNavigation(false);
        Group->SetGenerateOverlapEvents(false);
        Group->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Group->SetStaticMesh(Geometry);
        Group->SetCastShadow(true);
        return Group;
    };
    UInstancedStaticMeshComponent* Listening=nullptr;
    const TCHAR* Original=TEXT("/Game/Tingwa/SM_Tingwa.SM_Tingwa");
    if (Style.Tingwa)
    {
        auto* Plate=Style.Tongqin ? LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Tongqin/SM_Tongqin.SM_Tongqin")) : nullptr;
        if (!Plate) Plate=LoadObject<UStaticMesh>(nullptr,Original);
        auto* TapSound=LoadObject<USoundWave>(nullptr,TEXT("/Game/Tingwa/S_Tingwa.S_Tingwa"));
        if (Plate && TapSound)
        {
            TileVoice=TapSound;
            Listening=TileGroup(Plate);
        }
    }
    bool IncludeBlocks=!Listening;
#if !UE_BUILD_SHIPPING
    if (Listening && FParse::Param(FCommandLine::Get(),TEXT("JinCiTingwaPair")) &&
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")))
    {
        TilePanel=Listening;
        if (Style.Tongqin)
        {
            if (auto* Control=LoadObject<UStaticMesh>(nullptr,Original)) PlainTiles.Add(TileGroup(Control));
        }
        else
        {
            // Isolate the old stone, inlay and stud from all other courtyard batches.
            IncludeBlocks=true;
            for (const Tint Finish:{SlateTrim,InlaidJade,Brass})
            {
                auto* Piece=TileGroup(Shapes[Finish==Brass ? RoundPost : Block]);
                Piece->SetMaterial(0,Surfaces[Finish]);
                PlainTiles.Add(Piece);
            }
        }
    }
#endif
    for (int I=-2;I<=2;++I)
    {
        for (int J=0;J<4;++J)
        {
            const double X=JinCi::ListeningTiles::X(I), Y=JinCi::ListeningTiles::Y(J);
            if (Listening)
            {
                // Alternate the orientation of worn rims and let the stones settle by a few mm.
                const int Seed=(I+2)*7+J*3;
                const double Yaw=(Seed%2)*180.+(Seed%5-2)*.22;
                const FTransform Pose(Turn(Yaw),Base+FVector(X,Y,-.08*(Seed%6)));
                const auto LocalPose=Pose.GetRelativeTransform(Space);
                Listening->AddInstance(LocalPose);
#if !UE_BUILD_SHIPPING
                if (PlainTiles.Num()==1) PlainTiles[0]->AddInstance(LocalPose);
#endif
            }
            if (!IncludeBlocks) continue;
            Box({X,Y,5},{66,93,10},SlateTrim);
            Box({X,Y,12},{16,77,6},InlaidJade);
            Place(RoundPost,{X,Y-38,13},{.18,.18,.06},FRotator(0,0,90).Quaternion(),Brass);
#if !UE_BUILD_SHIPPING
            if (TilePanel)
            {
                PlainTiles[0]->AddInstance(Batch[Block*TintCount+SlateTrim].Pop(EAllowShrinking::No));
                PlainTiles[1]->AddInstance(Batch[Block*TintCount+InlaidJade].Pop(EAllowShrinking::No));
                PlainTiles[2]->AddInstance(Batch[RoundPost*TintCount+Brass].Pop(EAllowShrinking::No));
            }
#endif
        }
    }
    if (Listening)
    {
#if !UE_BUILD_SHIPPING
        for (auto* Piece:PlainTiles)
        {
            Piece->SetVisibility(false);
            Piece->RegisterComponent();
        }
#endif
        Listening->RegisterComponent();
        Parts.Add(Listening);
        if (Style.Tingqiu) SetFans();
        UE_LOG(LogTemp,Display,TEXT("JC_TINGWA tiles=%d mesh=%s voice=%s slots=%d collision=%d"),
            Listening->GetInstanceCount(),*Listening->GetStaticMesh()->GetName(),*TileVoice->GetName(),
            Listening->GetNumMaterials(),int(Listening->GetCollisionEnabled()));
    }
    Box({-12650,6830,111},{2620,1360,222},Bank);
    Solid({-12650,6830,111},{2620,1360,222});
    Box({-12650,6830,219},{2620,1360,10},Chalk);
    for (double Sign : {-1.,1.})
    {
        const double Y=6830+Sign*680;
        for (int I=-6;I<=6;I++)
        {
            const double X=-12650.+I*199.;
            Box({X,Y,25},{198,54,50},SlateTrim);
            Box({X,Y,57},{196,42,16},Chalk);
            Box({X,Y,186},{198,47,20},SlateTrim);
            Box({X,Y,209},{198,62,30},Bank);
            Box({X,Y,121},{173,16,95},SlateTrim);
            Box({X,Y,121},{148,19,79},Chalk);
            Place(RoundPost,{X,Y+Sign*11,121},{.51,.51,.055},FRotator(0,0,90).Quaternion(),SlateTrim);
            Box({X,Y+Sign*15,121},{24,6,24},Chalk,FRotator(45,0,0).Quaternion());
        }
        Beam({-13960,Y,220},{-11340,Y,220},76,10,Chalk);
    }
    for (double S : {-1.,1.})
    {
        Ramp({-12650+S*2200,6830,0},{-12650+S*1310,6830,222},1230,Chalk);
        for (double X : {-13710.,-11590.}) Pillar({X,6830+S*436,222},546,74,Turn(S*90));
        Box({-12650,6830+S*436,802},{2640,72,81},Scroll);
    }
    Box({-12650,6830,906},{2460,1090,90},Planks);
    Place(Roof,{-12650,6800,427},{.66,1.32,.71},Turn(90));
    Place(Shades,{-12650,6340,676},{.74,.855,.79},Turn(90));
    Light({-12650,6710,626},Warm,2100,820);
    Pool({-12650,3970,0},3610,1570);

    // South court. Two different vessels share one broad stone lip. Three
    // springs lead through the stone arch back to the second side entrance.
    Box({-16100,-5967,41},{510,205,82},SlateTrim);
    Box({-16100,-5967,88},{534,234,18},Chalk);
    Solid({-16100,-5967,48},{522,217,96});
    if (Style.Liangquan) BuildMeasure();
    for (double S : {-1.,1.})
    {
        if (!MeasureSurface)
            Place(Vessel,{-16100+S*111,-5934,97},FVector(S<0 ? 1.51 : 1.03),Turn(90));
        Place(Lamp,{-16100+S*350,-5998,0},FVector(.97));
    }
    Light({-16100,-5830,289},Cool,1530,503);
    for (int J=-1;J<=1;++J)
    {
        const double X=-12650.+J*1570.;
        Pool({X,-6940,0},1460,1840,true);
        Place(Inscription,{X,-7890,0},FVector(.95),Turn(90));
        for (int I=0;I<=J+2;++I)
            Box({X,-7854,88.+I*42},{174,6,8},InlaidJade);
    }
    Pool({-12650,-4000,0},3810,1460);
    if (NorthFinish)
        UE_LOG(LogTemp,Display,TEXT("JC_XINGYING pond=%d material=%s"),NorthCount,*NorthFinish->GetName());
    if (GaugeFinish)
        UE_LOG(LogTemp,Display,TEXT("JC_QUANYI gauges=%d others=%d material=%s"),
            GaugeCount,Pools-GaugeCount,*GaugeFinish->GetName());
    if (Style.Yunbo)
        UE_LOG(LogTemp,Display,TEXT("%s pools=%d profile=%dx%d material=%s"),
            Style.Qiuying ? TEXT("JC_QIUYING") : Style.Yanbo ? TEXT("JC_YANBO") : TEXT("JC_YUNBO"),Reflections,
            Profile ? Profile->GetSizeX() : 0,Profile ? Profile->GetSizeY() : 0,*GetNameSafe(PoolSurface));
    if (Style.Xili)
        UE_LOG(LogTemp,Display,TEXT("JC_XILI pools=%d stones=%d triangles=%d bank=%s"),
            FinishedPools,RimBlocks,RimFaces,*GetNameSafe(BankStone));
    UE_LOG(LogTemp,Display,TEXT("JC_QUANTING_POOLS count=%d material=%s"),Pools,*PoolSurface->GetName());
    Place(TunnelArch,{-10520,-5600,0},FVector(1.23));
    Solid({-10520,-5600,582},{190,774,156});
    for (double S : {-1.,1.}) Solid({-10520,-5600+S*328,244},{119,118,489});

    // Count converted beam instances once, irrespective of shadow proxies.
    int32 Instances=PaintedBeams+(Listening ? Listening->GetInstanceCount() : 0);
    if (Lily)
    {
        auto* Mesh=NewObject<UInstancedStaticMeshComponent>(this);
        Mesh->SetupAttachment(RootComponent);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCastShadow(false); // Pool material supplies the contact shadows.
        Mesh->SetStaticMesh(Lily);
        Mesh->AddInstances(Flowers,false,false,false);
        Mesh->RegisterComponent();
        Parts.Add(Mesh);
        Instances+=Mesh->GetInstanceCount();
        UE_LOG(LogTemp,Display,TEXT("JC_QUANTING_LILIES count=%d mesh=%s collision=%d"),
            Mesh->GetInstanceCount(),*Lily->GetName(),int32(Mesh->GetCollisionEnabled()));
    }
    auto* StoneLamp=Style.Quandeng ? LoadObject<UStaticMesh>(nullptr,
        TEXT("/Game/Quandeng/SM_Quandeng.SM_Quandeng")) : nullptr;
#if WITH_EDITOR && PLATFORM_MAC
    if (PrepareEntry && StoneLamp)
    {
        int Found=0,Queued=0;
        for (const TCHAR* Path:{
            TEXT("/Game/Quandeng/M_QuandengStone.M_QuandengStone"),
            TEXT("/Game/Quandeng/M_QuandengPaper.M_QuandengPaper"),
            TEXT("/Game/Quandeng/M_QuandengBronze.M_QuandengBronze")})
            if (auto* Mat=FindObject<UMaterialInterface>(nullptr,Path))
            {
                ++Found;
                Queued+=int(QueueFinish(Mat));
            }
        UE_LOG(LogTemp,Display,TEXT("JC_YINGCUI lamp=%s found=%d queued=%d"),*StoneLamp->GetName(),Found,Queued);
    }
#endif
    int32 ShadowGroups=0,ShadowInstances=0;
    for (int I=0;I<WalkBatchCount;++I)
    {
        const auto& Group=Batch[I];
        if (Group.IsEmpty()) continue;
        auto* Mesh=NewObject<UInstancedStaticMeshComponent>(this);
        Mesh->SetupAttachment(RootComponent);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        const int Type=I/TintCount;
        // The lantern mesh spans six separate shades and the empty bays
        // between them. Select its existing LODs by the size of the lamps,
        // with a gentler bias for the continuous eaves and distant pavilions.
        const bool GateDetail=Type==Pagoda || Type==Pavilion || Type==Roof || Type==Shades;
        if (Style.Mendao && GateDetail)
            Mesh->SetLODDistanceScale(Type==Shades ? .25f : Type==Roof ? .66f : .75f);
        // The roof and main posts project the silhouette. Avoid drawing the
        // small tassels, ground lanterns and remote backdrop in every cascade.
        if (Type==Shades || (Type==Lamp && !StoneLamp) || Type==Bead || Type==Pagoda || Type==Pavilion)
            Mesh->SetCastShadow(false);
        if (Type==Lamp || Type==Bead) Mesh->SetCullDistances(6900,9000);
        if (Type==Shades) Mesh->SetCullDistances(10500,14700);
        if (Type==CopingTile)
        {
            Mesh->SetCastShadow(false);
            Mesh->SetCullDistances(0,8200);
            Mesh->SetStaticMesh(Tiles);
        }
        else if (Type==Lamp && StoneLamp) Mesh->SetStaticMesh(StoneLamp);
        else Mesh->SetStaticMesh(Shapes[Type]);
        if (I%TintCount==WornBrass) Mesh->SetMaterial(0,Inlay);
        else if (I%TintCount==InkStone) Mesh->SetMaterial(0,PatinatedStone);
        else if (I%TintCount==Limewash) Mesh->SetMaterial(0,Lime);
        else if (I%TintCount==CourtStone) Mesh->SetMaterial(0,CourtMaterial);
        else if (I%TintCount!=Native) Mesh->SetMaterial(0,Surfaces[I%TintCount]);
        if (Type==Shades)
        {
            // M_Silk in the original hall uses a fixed world origin. The approach
            // carries rotated, scaled and mirrored copies of the same six lanterns.
            auto* Silk=Style.Dengsha ? LoadObject<UMaterialInterface>(nullptr,
                TEXT("/Game/Dengsha/M_DengshaSilk.M_DengshaSilk"),nullptr,LOAD_NoWarn) : nullptr;
            Mesh->SetMaterial(2,Silk ? Silk : Surfaces[Flame].Get());
        }
        if (Style.Tongxiu && (Type==Inscription || Type==TunnelArch)) WeatherCourt(*Mesh);
        Mesh->AddInstances(Group,false,false,false);
#if !UE_BUILD_SHIPPING
        if (I%TintCount==CourtStone)
            UE_LOG(LogTemp,Display,TEXT("JC_SHILU court=%s count=%d bound=%d"),
                *GetNameSafe(CourtMaterial),Mesh->GetInstanceCount(),int(Mesh->GetMaterial(0)==CourtMaterial));
        if (I%TintCount==WornBrass || I%TintCount==InkStone)
            UE_LOG(LogTemp,Display,TEXT("JC_WENJIN part=%s count=%d material=%s collision=%d"),
                I%TintCount==InkStone ? TEXT("tablet") : Type==Block ? TEXT("rim") : TEXT("glyph"),
                Mesh->GetInstanceCount(),
                *GetNameSafe(Mesh->GetMaterial(0)),int(Mesh->GetCollisionEnabled()));
#endif
        if (Style.Yanying && (Type==Roof || Type==Eaves))
        {
            // The smoothed fascia follows the original curved tile bed in the
            // same pivot space. Failure must keep the detailed roof casting.
            const TCHAR* Path=Type==Roof ? TEXT("/Game/Yanying/SM_YanyingRoof.SM_YanyingRoof") :
                TEXT("/Game/Yanying/SM_YanyingSkirt.SM_YanyingSkirt");
            if (auto* Proxy=ShadowBatch(Path,Group,false))
            {
                Mesh->SetCastShadow(false);
                ++ShadowGroups;
                ShadowInstances+=Group.Num();
#if !UE_BUILD_SHIPPING
                RoofBodies.Add(Mesh);
                RoofProxies.Add(Proxy);
#endif
            }
        }
        if (Type==Lamp && StoneLamp)
        {
            auto* Shade=ShadowBatch(TEXT("/Game/Quandeng/SM_QuandengShade.SM_QuandengShade"),Group,true);
            if (Shade) Mesh->SetCastShadow(false);
            UE_LOG(LogTemp,Display,TEXT("JC_QUANDENG lamps=%d mesh=%s shadow=%d collision=%d"),
                Mesh->GetInstanceCount(),*StoneLamp->GetName(),Shade ? Shade->GetInstanceCount() : 0,
                int32(Mesh->GetCollisionEnabled()));
        }
        Mesh->RegisterComponent();
#if !UE_BUILD_SHIPPING
        if (Type==Inscription || Type==TunnelArch)
            UE_LOG(LogTemp,Display,TEXT("JC_TAIMU mesh=%s pieces=%d slots=%d lods=%d collision=%d shadow=%d"),
                *GetNameSafe(Mesh->GetStaticMesh()),Mesh->GetInstanceCount(),Mesh->GetNumMaterials(),
                Mesh->GetStaticMesh()->GetNumLODs(),int(Mesh->GetCollisionEnabled()),int(Mesh->CastShadow));
        if (Style.Jinglang && (Type==Eaves || Type==Colonnade))
            UE_LOG(LogTemp,Display,TEXT("JC_JINGLANG mesh=%s pieces=%d slots=%d collision=%d shadow=%d"),
                *GetNameSafe(Mesh->GetStaticMesh()),Mesh->GetInstanceCount(),Mesh->GetNumMaterials(),
                int(Mesh->GetCollisionEnabled()),int(Mesh->CastShadow));
        if (Style.Dengsha && Type==Shades)
            UE_LOG(LogTemp,Display,TEXT("JC_DENGSHA groups=%d slot=%d material=%s ready=%d"),
                Mesh->GetInstanceCount(),Mesh->GetMaterialIndex(TEXT("Silk")),*GetNameSafe(Mesh->GetMaterial(2)),
                int(Mesh->IsRegistered() && Mesh->GetMaterial(2)!=nullptr));
        if (Style.Mendao && GateDetail)
            UE_LOG(LogTemp,Display,TEXT("JC_MENDAO mesh=%s pieces=%d scale=%.2f lods=%d ready=%d"),
                *GetNameSafe(Mesh->GetStaticMesh()),Mesh->GetInstanceCount(),Mesh->GetLODDistanceScale(),
                Mesh->GetStaticMesh()->GetNumLODs(),
                int(Mesh->IsRegistered() && (Type!=Shades || (Style.Dengsha ?
                    Mesh->GetMaterial(2)!=nullptr : Mesh->GetMaterial(2)==Surfaces[Flame]))));
        if (Style.Guihuan && GateDetail)
            UE_LOG(LogTemp,Display,TEXT("JC_GUIHUAN mesh=%s pieces=%d slots=%d collision=%d shadow=%d"),
                *GetNameSafe(Mesh->GetStaticMesh()),Mesh->GetInstanceCount(),Mesh->GetNumMaterials(),
                int(Mesh->GetCollisionEnabled()),int(Mesh->CastShadow));
#endif
        if (Type==Colonnade && Style.Chengyan)
        {
            // Match the existing roof transforms and reuse its shadow silhouette.
            if (auto* FrameMesh=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Chengyan/SM_Chengyan.SM_Chengyan")))
            {
                auto* Eaves=NewObject<UInstancedStaticMeshComponent>(this);
                Eaves->SetupAttachment(RootComponent);
                Eaves->SetMobility(EComponentMobility::Movable);
                Eaves->SetStaticMesh(FrameMesh);
                Eaves->SetCanEverAffectNavigation(false);
                Eaves->SetGenerateOverlapEvents(false);
                Eaves->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Eaves->SetCastShadow(false);
                Eaves->AddInstances(Group,false,false,false);
                Eaves->RegisterComponent();
                Parts.Add(Eaves);
                Instances+=Eaves->GetInstanceCount();
                UE_LOG(LogTemp,Display,TEXT("JC_CHENGYAN groups=1 galleries=%d material=%s collision=%d shadow=%d"),
                    Eaves->GetInstanceCount(),*GetNameSafe(FrameMesh->GetMaterial(0)),
                    int32(Eaves->GetCollisionEnabled()),int32(Eaves->CastShadow));
            }
        }
        if (Type==CopingTile)
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YUYUAN walls=%d modules=%d lime=%s collision=%d shadow=%d"),
                WallCount,Mesh->GetInstanceCount(),*Lime->GetName(),int32(Mesh->GetCollisionEnabled()),int32(Mesh->CastShadow));
        }
        Parts.Add(Mesh);
        Instances+=Group.Num();
    }
    if (Style.Yanying)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_YANYING groups=%d instances=%d"),ShadowGroups,ShadowInstances);
    }
    if (StoneCaps && Style.Runpo)
        UE_LOG(LogTemp,Display,TEXT("JC_RUNPO slopes=%d triangles=%d material=%s invalid=%d"),
            SlopeCount,CapFaces-84*CapCount,*GetNameSafe(BankStone),BadStone);
    if (StoneCaps)
        UE_LOG(LogTemp,Display,TEXT("JC_QUSHI sections=%d stones=%d triangles=%d material=%s invalid=%d"),
            CapSections,CapCount,CapFaces-24*SlopeCount,*GetNameSafe(BankStone),BadStone);
    if (Edging)
        UE_LOG(LogTemp,Display,TEXT("JC_CHENTONG sections=%d edges=%d pieces=%d triangles=%d material=%s invalid=%d"),
            MetalSections,Returns,CopperPieces,CopperFaces,*GetNameSafe(Inlay),BadMetal);
    if (Paved) UE_LOG(LogTemp,Display,TEXT("JC_QINGJIE strips=%d slabs=%d triangles=%d"),Strips,Slabs,40*Slabs);
    Built=true;
    UE_LOG(LogTemp,Display,TEXT("JC_TEMPLE_WALK pieces=%d supports=%d ready=%d"),Instances,GroundCount,Ready());
}

void ATempleWalk::UpdateTiles(FVector Position,bool Grounded,bool Moving,bool Slow,float Gain,float Dt)
{
    if (!TileVoice) return;
    using Tiles=JinCi::ListeningTiles;
    const bool OnGround=Grounded && FMath::Abs(Position.Z-3692.)<40.;
    const int Cell=TileSteps.Step(Position.X,Position.Y,OnGround,Moving,Dt);
    if (JinCiGarden::Variant().Tingqiu)
    {
        const int Changed=EchoSteps.Advance(Dt,Cell,Slow,OnGround && Tiles::Within(Position.X,Position.Y),
            Position.X,Position.Y);
        if (Changed && FallenFans) UpdateFans(Changed);
    }
    if (Cell<0) return;
    const float Level=Gain*Tiles::Gain(Slow), Pitch=Tiles::Pitch(Cell);
    if (Level>0.f)
        UGameplayStatics::PlaySoundAtLocation(this,TileVoice,FVector(Tiles::X(Cell%5-2),Tiles::Y(Cell/5),3604.),Level,Pitch);
#if !UE_BUILD_SHIPPING
    UE_LOG(LogTemp,Display,TEXT("JC_TINGWA_STEP cell=%d quiet=%d gain=%.2f pitch=%.3f"),Cell,int(Slow),Level,Pitch);
#endif
}

void ATempleWalk::ResetRuler(bool Clear)
{
    CanalSide=0;
    if (!RulerMID) return;
    Ruler.Arrive(Clear);
    RefreshInk();
}

void ATempleWalk::ReadRuler(bool Clear,bool Hold,FVector Player)
{
    if (!RulerMID) return;
    // Keep this eye fixed even when a sidestep interrupts the return.
    if (Ruler.Lens.Blend==0.) ReadingEye=ChooseRulerEye(Player);
    Ruler.Read(Clear,Hold);
    RefreshInk();
}

void ATempleWalk::RefreshInk()
{
    RulerMID->SetScalarParameterValue(TEXT("Clean"),Ruler.Clean ? 1.f : 0.f);
    RulerMID->SetScalarParameterValue(TEXT("Rise"),0.f);
}

void ATempleWalk::StepRuler(double Dt,bool Held,bool Still)
{
    if (RulerMID && Ruler.Advance(Dt,Held,Still))
        RulerMID->SetScalarParameterValue(TEXT("Rise"),Ruler.Rise());
}

FVector ATempleWalk::ChooseRulerEye(FVector Player) const
{
    // Pick an unobstructed ray across the bevel. Retain the ordinary pawn,
    // boom, shadow and movement collision for the whole observation.
    const FVector Mark(-28095,-576,3693);
    FVector Best=Mark;
    double Clearance=-1.;
    for (const FVector& Offset:{FVector(-84,66,23),FVector(-91,-28,23),FVector(-33,93,26)})
    {
        const double Along=FMath::Clamp(FVector::DotProduct(Player-Mark,Offset.GetSafeNormal2D()),0.,Offset.Size2D());
        const double Gap=FVector::Dist2D(Player,Mark+Offset.GetSafeNormal2D()*Along);
        if (Gap>Clearance) { Best=Mark+Offset; Clearance=Gap; }
        if (Gap>60.) break;
    }
    return Best;
}

static void WriteChannelStep(UMaterialInstanceDynamic* Surface,int Slot,const JinCi::FShequ::Ring& S)
{
    static const FName Parameters[]={TEXT("StepA"),TEXT("StepB"),TEXT("StepC")};
    Surface->SetVectorParameterValue(Parameters[Slot],FLinearColor(S.X,S.Y,S.Age,S.Gain));
}

float ATempleWalk::UpdateChannels(FVector Foot,bool Ground,bool Slow,double Dt)
{
    float Gain=0.f;
    for (int I=0;I<3;++I)
    {
        auto* Surface=FordWater[I].Get();
        if (!Surface) continue;
        auto& State=Ford[I];
        const bool Live=State.Active();
        const int Slot=State.Advance(Dt,Foot.X-State.Centre(I),Foot.Y,Foot.Z,Ground,Slow,JinCiGarden::Variant().Lvbo);
        if (!Live && Slot<0) continue;
        for (int K=0;K<3;++K) WriteChannelStep(Surface,K,State.Steps[K]);
        if (Slot>=0)
        {
            Gain=Slow ? .17f : .42f;
#if !UE_BUILD_SHIPPING
            const auto& S=State.Steps[Slot];
            UE_LOG(LogTemp,Display,TEXT("JC_SHEQU_STEP channel=%d slot=%d x=%.2f y=%.2f z=%.2f power=%.2f sound=%.2f"),
                I,Slot,S.X,S.Y,Foot.Z,S.Gain,Gain);
#endif
        }
    }
    return Gain;
}

float ATempleWalk::ChannelBoots(FVector Player,const FPilgrimVisual& Pose,bool Slow,FVector& Hit,float (&Soak)[2])
{
    static const FName Boots[]={TEXT("BootL"),TEXT("BootR")};
    float Gain=0.f;
    for (int I=0;I<3;++I)
    {
        if (!FordWater[I]) continue;
        auto& State=Ford[I];
        const double X=State.Centre(I);
        const bool Near=FMath::Abs(Player.X-X)<174. && FMath::Abs(Player.Y)<2480. && Player.Z<3730.;
        if (Near || State.WasNear)
        {
            JinCi::FShequ::Boot Feet[2];
            for (int Foot=0;Foot<2;++Foot)
            {
                const auto Line=Near ? Pose.BootWaterline(Foot,X,3594.) : FLinearColor::Transparent;
                Feet[Foot]={Line.R,Line.G,Line.B};
                if (Near && Feet[Foot].InWater(Player.X-X,Player.Y))
                    Soak[Foot]=Line.B;
                FordWater[I]->SetVectorParameterValue(Boots[Foot],Line);
#if !UE_BUILD_SHIPPING
                static const bool Probe=FParse::Param(FCommandLine::Get(),TEXT("JinCiShequStudy"));
                if (Probe && Line.B>0.)
                    UE_LOG(LogTemp,Display,TEXT("JC_SHEQU_BOOT channel=%d foot=%d x=%.2f y=%.2f depth=%.2f"),
                        I,Foot,Line.R,Line.G,Line.B);
#endif
            }
            const int Slot=State.Resolve(Feet,Player.X-X,Player.Y,Slow);
            if (Slot>=0)
            {
                const auto& S=State.Steps[Slot];
                WriteChannelStep(FordWater[I].Get(),Slot,S);
                Gain=float(S.Gain*(Slow ? .17/.49 : .42));
                Hit=FVector(S.X+X,S.Y,3594.);
#if !UE_BUILD_SHIPPING
                if (FParse::Param(FCommandLine::Get(),TEXT("JinCiShequStudy")))
                    UE_LOG(LogTemp,Display,TEXT("JC_LVBO_STEP channel=%d slot=%d foot=%d x=%.2f y=%.2f power=%.3f sound=%.3f"),
                        I,Slot,State.LastFoot,S.X,S.Y,S.Gain,Gain);
#endif
            }
        }
        State.WasNear=Near;
    }
    return Gain;
}

FString ATempleWalk::CrossingHint(FVector Player,double Yaw) const
{
    static const TCHAR* Forward[]={TEXT("已过第一渠  ·  前往第二渠"),TEXT("已过第二渠  ·  前往第三渠"),
        TEXT("三渠尽头  ·  沿石道前往水镜台")};
    static const TCHAR* Back[]={TEXT("已回到山门一侧"),TEXT("回程  ·  下一道是第一渠"),TEXT("回程  ·  下一道是第二渠")};
    for (int I=0;I<3;++I)
    {
        if (!FordWater[I]) continue;
        const auto& State=Ford[I];
        const double Delta=Player.X-State.Centre(I);
        static const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
            TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
        if (State.Wet)
        {
            const int K=JinCi::FInkReading::Bearing(1.,0.,Yaw);
            return FString::Printf(TEXT("%s 去水镜台  ·  %s 回山门"),Keys[K],Keys[(K+4)%8]);
        }
        if (State.Show>0.)
        {
            if (JinCiGarden::Variant().Lvbo)
            {
                using Landing=JinCi::FShequ::Landing;
                if (State.Result==Landing::Return && ((I==2 && JinCiGarden::Variant().Mohui) ||
                    (I==1 && JinCiGarden::Variant().Qupan) || (I==0 && JinCiGarden::Variant().Quchi)))
                {
                    const int K=JinCi::FInkReading::Bearing(-State.Side,0.,Yaw);
                    return FString::Printf(TEXT("退回原岸  ·  按 %s 再过%s"),Keys[K],
                        I==2 ? TEXT("第三渠") : I==1 ? TEXT("第二渠") : TEXT("第一渠"));
                }
                if (State.Result==Landing::Return)
                    return State.Side<0 ? TEXT("已退回原岸  ·  过渠后前往水镜台") : TEXT("已退回原岸  ·  过渠后返回山门");
                if (State.Result==Landing::Jump)
                {
                    static const TCHAR* Jump[]={TEXT("跃过第一渠  ·  前往第二渠"),TEXT("跃过第二渠  ·  前往第三渠"),
                        TEXT("跃过第三渠  ·  沿石道前往水镜台")};
                    static const TCHAR* ReverseJump[]={TEXT("跃过第一渠  ·  已回到山门一侧"),TEXT("跃过第二渠  ·  返回第一渠"),
                        TEXT("跃过第三渠  ·  返回第二渠")};
                    return State.Exit>0 ? Jump[I] : ReverseJump[I];
                }
            }
            return State.Exit>0 ? Forward[I] : Back[I];
        }
        if (State.Entered || FMath::Abs(Delta)<=120.) return TEXT("浅渠两岸都有缓坡");
    }
    return {};
}
