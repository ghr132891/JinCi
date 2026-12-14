#include "GardenLife.h"
#include "HAL/PlatformTime.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

namespace JinCiGarden
{
    // Each patch shares one vertex buffer per finish. Fine leaves disappear before the skyline.
    enum ELayer { Ground, Grove, Sprays, Bark, LayerCount };
    constexpr float Ranges[LayerCount]={4900.f,7600.f,12700.f,12700.f};
    constexpr double Turn=6.283185307179586, Phyllotaxis=2.39996323;
    const FVector Up(0,0,1);
    FVector Rad(double T) { return FVector(FMath::Cos(T),FMath::Sin(T),0); }
    FVector Side(const FVector& Axis) { return FVector(-Axis.Y,Axis.X,0); }
    FVector TangentFor(const FVector& N)
    {
        return FMath::Abs(N.Z)>.995 ? FVector(1,0,0) : Side(N).GetSafeNormal();
    }

    FLinearColor Dye(uint32 RGB)
    {
        return FLinearColor::FromSRGBColor(FColor(uint8(RGB>>16),uint8(RGB>>8),uint8(RGB),255));
    }

    // Coordinates below are centimetres on the corresponding paving. UE uses clockwise fronts.
    struct FBatch
    {
        FProcMeshSection Section;
        void Reserve(int32 Vertices,int32 Indices)
        {
            Section.ProcVertexBuffer.Reserve(Vertices);
            Section.ProcIndexBuffer.Reserve(Indices);
        }

        int32 Vertex(FVector P,FVector N,const FVector& Tangent,FLinearColor Color,double U=0,double V=0)
        {
            const int32 Index=Section.ProcVertexBuffer.AddDefaulted();
            FProcMeshVertex& Point=Section.ProcVertexBuffer[Index];
            Point.Position=P;
            Point.Normal=N;
            Point.UV0=FVector2D(U,V);
            Color.A=1;
            Point.Color=Color.ToFColor(false);
            Point.Tangent.TangentX=Tangent;
            Section.SectionLocalBox+=P;
            return Index;
        }

        int32 Vertex(FVector P,FVector N,FLinearColor Color)
        {
            return Vertex(P,N,TangentFor(N),Color);
        }

        void Tri(int32 A,int32 B,int32 C)
        {
            Section.ProcIndexBuffer.Add(A);
            Section.ProcIndexBuffer.Add(C);
            Section.ProcIndexBuffer.Add(B);
        }

        void Quad(int32 A,int32 B,int32 C,int32 D)
        {
            Tri(A,B,C);
            Tri(A,C,D);
        }
    };

    using FLayers=FBatch[LayerCount];

    struct FBed
    {
        FLayers& Layer;
        FRandomStream Seed;
        FBed(FLayers& Scratch,int32 Key): Layer(Scratch),Seed(Key)
        {
            // The previous bed has already been copied by SetProcMeshSection.
            // Reset the arrays, not the whole section (which would free their storage).
            for (auto& Batch:Layer)
            {
                Batch.Section.ProcVertexBuffer.Reset();
                Batch.Section.ProcIndexBuffer.Reset();
                Batch.Section.SectionLocalBox.Init();
            }
        }
        double Pick(double A,double B) { return A+(B-A)*Seed.FRand(); }

        // A folded lance with a darker root and a highlight along its central vein.
        void Leaf(FVector P,FVector D,double HalfWidth,double Arch,FLinearColor C,ELayer LayerId=Ground)
        {
            FBatch& Out=Layer[LayerId];
            const FVector Cross=Side(D).GetSafeNormal();
            const FVector Mid=P+D*.45+Up*Arch, L=Cross*HalfWidth;
            const FVector Normal=(Up-D.GetSafeNormal()*.43).GetSafeNormal();
            const FVector Tangent=TangentFor(Normal);
            const int32 K=Out.Vertex(P,Normal,Tangent,C*.43f);
            Out.Vertex(Mid-L,Normal,Tangent,C*.72f);
            Out.Vertex(Mid+Up*(HalfWidth*.36),Normal,Tangent,C);
            Out.Vertex(Mid+L,Normal,Tangent,C*.87f);
            Out.Vertex(P+D,Normal,Tangent,C*1.18f);
            Out.Tri(K,K+1,K+2);
            Out.Tri(K,K+2,K+3);
            Out.Tri(K+1,K+4,K+2);
            Out.Tri(K+2,K+4,K+3);
        }

        // Tapered woody stems. Duplicate the seam so bark UVs wrap on the hidden side.
        void Stem(FVector P,FVector Q,double R0,double R1,FLinearColor C,ELayer LayerId,int32 N=5)
        {
            FBatch& Out=Layer[LayerId];
            const FVector Axis=(Q-P).GetSafeNormal();
            const FVector A=FVector::CrossProduct(Axis,FVector(1,0,0)).GetSafeNormal();
            const FVector B=FVector::CrossProduct(Axis,A);
            const double Length=(Q-P).Size()/202.;
            const double Width=Turn*R0/142.;
            for (int32 I=0;I<=N;++I)
            {
                const double U=double(I)/N;
                const FVector V=A*FMath::Cos(U*Turn)+B*FMath::Sin(U*Turn);
                const FVector Tangent=TangentFor(V);
                const int32 K=Out.Vertex(P+V*R0,V,Tangent,C*.7f,U*Width,Length);
                Out.Vertex(Q+V*R1,V,Tangent,C,U*Width,0);
                if (I) Out.Quad(K-2,K,K+1,K-1);
            }
        }

        // Folded, two-sided cypress sprays. The material's mask is rooted at UV v=1.
        void Spray(FVector P,FVector D,double W,FLinearColor C)
        {
            FBatch& Out=Layer[Sprays];
            const FVector S=Side(D).GetSafeNormal();
            const FVector N=FVector::CrossProduct(D,S).GetSafeNormal();
            const double Roll=Pick(-1.18,1.18);
            const FVector Wing=(S*FMath::Cos(Roll)+N*FMath::Sin(Roll))*(W*.5);
            const FVector T=(FVector::CrossProduct(D,Wing).GetSafeNormal()+Up*.47).GetSafeNormal();
            const FVector Tangent=TangentFor(T);
            const int32 K=Out.Vertex(P-Wing,T,Tangent,C*.65f,0,1);
            Out.Vertex(P-N*(W*.084),T,Tangent,C*.65f,.5,1);
            Out.Vertex(P+Wing,T,Tangent,C*.65f,1,1);
            Out.Vertex(P+D-Wing,T,Tangent,C,0,0);
            Out.Vertex(P+D-N*(W*.084),T,Tangent,C,.5,0);
            Out.Vertex(P+D+Wing,T,Tangent,C,1,0);
            Out.Quad(K,K+3,K+4,K+1);
            Out.Quad(K+1,K+4,K+5,K+2);
        }

        // Rough, bedded stone and mossy soil. The first ring is sunk to avoid floating rims.
        void Stone(FVector P,double R,double Ratio,double H,bool Moss=false)
        {
            FBatch& Out=Layer[Grove];
            const int32 N=Moss ? 11 : 7;
            const double A=Pick(0,Turn);
            const FLinearColor C=Dye(Moss ? 0x465133 : (Pick(0,1)<.48 ? 0x817B6B : 0x69716A))*float(Pick(.74,1.14));
            const FVector X=Rad(A),Y=Side(X);
            const int32 Start=Out.Section.ProcVertexBuffer.Num();
            for (int32 Ring=0;Ring<3;++Ring)
            {
                const double Radial=Ring==0 ? 1. : Ring==1 ? (Moss ? .72 : .94) : (Moss ? .35 : .58);
                for (int32 J=0;J<N;++J)
                {
                    const double B=J*Turn/N+Ring*.08;
                    const FVector Dir=X*FMath::Cos(B)+Y*(Ratio*FMath::Sin(B));
                    const double Z=Ring==0 ? -4. : H*((Ring==1 ? .49 : .88)+Pick(-.08,.08)+.12*FMath::Cos(B));
                    const FVector Point=P+Dir*(R*Radial*Pick(.87,1.09))+Up*Z;
                    const FVector Normal=(Dir+Up*(Ring==2 || Moss ? 2.3 : .48)).GetSafeNormal();
                    Out.Vertex(Point,Normal,C*float((.35+.31*Ring)*Pick(.91,1.1)));
                }
            }
            const int32 Tip=Out.Vertex(P+Up*H,Up,C);
            for (int32 J=0;J<N;++J)
            {
                const int32 I=Start+J,K=Start+(J+1)%N;
                Out.Quad(I,K,K+N,I+N);
                Out.Quad(I+N,K+N,K+2*N,I+2*N);
                Out.Tri(I+2*N,K+2*N,Tip);
            }
        }

        // Fountain grass near paving, rushes along the wet side of a rim.
        void Tuft(FVector P,double Size,bool Wet=false)
        {
            const double Angle=Pick(0,Turn);
            const FLinearColor C=Dye(Wet ? 0x769352 : (Pick(0,1)<.55 ? 0x70874C : 0x4B713F));
            for (int32 I=0;I<11;++I)
            {
                const FVector D=Rad(I*Phyllotaxis+Angle+Pick(-.27,.27));
                const double T=I/10.;
                const FVector Foot=P+D*((.04+.17*T)*Size)-Up*3.5;
                const FVector Tip=Foot+(D*((.16+.68*T)*Pick(.7,1.03))+Up*((1.1-.88*T)*Pick(.66,1.06)))*Size;
                const double W=Size*Pick(.032,.068);
                Leaf(Foot,Tip-Foot,W,Size*(.05+.23*T),C*float(Pick(.6,1.38)));
            }
            if (Wet && Pick(0,1)<.75)
            {
                const FVector D=Rad(Angle);
                const FVector Tip=P+(Up*1.08+D*.22)*Size;
                Stem(P,Tip,.64,.42,Dye(0x989054),Ground,3);
                const FVector End=Tip+(Up*.19+D*.08)*Size;
                Leaf(Tip,End-Tip,1.54,.38,Dye(0xBE965C));
                Leaf(Tip,End-Tip+Side(D)*1.5,1.19,.43,Dye(0xEEC887));
            }
        }

        // Airy, arching fronds on the shaded side of the stone.
        void Fern(FVector P,double Size)
        {
            for (int32 K=0;K<4;++K)
            {
                const FVector D=Rad(Phyllotaxis*K+Pick(-.4,.4));
                const double Length=Size*Pick(.74,1.13);
                auto Curve=[&](double T){return P+(D*T+Up*(1.39*T-.99*T*T))*Length;};
                const auto Green=Dye(K%2 ? 0x49713C : 0x63884B);
                // Three short spans carry the leaflet pairs all the way along the arch.
                for (int32 Segment=0;Segment<3;++Segment)
                {
                    const double T=Segment/3.;
                    const FVector From=Curve(T),To=Curve(T+1./3.);
                    Leaf(From,To-From,.91,.027*Length,Green);
                }
                for (int32 I=1;I<=5;++I)
                {
                    const double T=I/6., W=Length*(1-.75*T);
                    for (double Sign:{-1.,1.})
                        Leaf(Curve(T),(D*.24+Side(D)*(.29*Sign)+Up*.04)*W,W*.058,W*.052,
                             Green*float(.68+.49*T));
                }
            }
        }

        void Shrub(FVector P,double H,bool Bloom)
        {
            const auto Wood=Dye(0x674A32);
            for (int32 K=0;K<8;++K)
            {
                const FVector D=Rad(K*Phyllotaxis+Pick(-.4,.4));
                const double T=K/8.;
                const FVector Tip=P+(D*(.19+.69*T)+Up*(1.09-.54*T))*(H*Pick(.82,1.1));
                Stem(P,Tip,H*.019,H*.006,Wood,Grove,3);
                for (int32 J=0;J<11;++J)
                {
                    const double U=.28+J*.069;
                    const FVector D2=Rad(J*Phyllotaxis+K);
                    const FVector Axis=(D2*Pick(.14,.33)+Up*Pick(.01,.16))*H;
                    const auto Tint=Dye(J>=8 ? 0x8F994B : K%2 ? 0x38633E : 0x3F7154);
                    Leaf(P+(Tip-P)*U,Axis,H*.063,H*.042,Tint*float(.57+.6*U),Grove);
                }
                if (Bloom && K%2)
                {
                    for (int32 J=0;J<5;++J)
                        Leaf(Tip,(Rad(Turn*J/5.+K)*.054+Up*.02)*H,H*.025,H*.009,Dye(0xF6DFB6),Grove);
                }
            }
        }

        // Short flowering stalks wind up between the sedges. The flowers
        // sit just above the leaves, well below the lanterns and inscriptions.
        void Fleurette(FVector P,double H,double A)
        {
            const FVector Tip=P+(Up+Rad(A)*.26)*H;
            Stem(P-Up,Tip,.58,.22,Dye(0x657039),Ground,3);
            for (int32 I=0;I<5;++I)
                Leaf(Tip,(Rad(A+Turn*I/5.)+Up*.28)*3.4,1.49,.68,Dye(I%2 ? 0xEAC77A : 0xF0DEA6));
        }

        // A broken moss skirt replaces the abrupt transition from exposed
        // buttresses to paving. Its outer ring sinks below the stone plane.
        void RootBed(FVector P,double R,double A)
        {
            // Keep the original planting stream intact, including the form
            // and position of every later tree in the same bed.
            const FRandomStream SavedSeed=Seed;
            Seed.Initialize(int32(P.X)*151+int32(P.Y)*31);
            constexpr int32 Sectors=24;
            FBatch& Soil=Layer[Grove];
            const auto Moss=Dye(0x647239), Earth=Dye(0x544734);
            const int32 Hub=Soil.Vertex(P+Up*8.,Up,Earth*.42f);
            for (int32 I=0;I<Sectors;++I)
            {
                const double T=I*Turn/Sectors;
                const FVector D=Rad(A+T);
                const double Radius=R*(.91+.09*FMath::Cos(3.*T)+.07*FMath::Sin(5.*T)+Pick(-.08,.08));
                const auto Tint=FMath::Sin(T*3.)>-.54 ? Moss : Earth;
                Soil.Vertex(P+D*(Radius*.44)+Up*Pick(6.,11.),Up,Tint*float(Pick(.39,.75)));
                Soil.Vertex(P+D*(Radius*.79)+Up*Pick(2.,6.),(Up+D*.25).GetSafeNormal(),
                            Tint*float(Pick(.72,1.34)));
                Soil.Vertex(P+D*Radius-Up*2.,(Up+D*.47).GetSafeNormal(),Earth*.64f);
            }
            for (int32 I=0;I<Sectors;++I)
            {
                const int32 J=Hub+1+3*I,K=Hub+1+3*((I+1)%Sectors);
                Soil.Tri(Hub,J,K);
                Soil.Quad(J,J+1,K+1,K);
                Soil.Quad(J+1,J+2,K+2,K+1);
            }
            // Golden-green blades catch transmitted light around the denser,
            // cooler fronds. Plant in broken fans rather than a circular hedge.
            for (int32 I=0;I<10;++I)
            {
                const double T=A+(I<6 ? I*.34 : 3.4+(I-6)*.41)+Pick(-.12,.12);
                const FVector Along=Rad(T);
                const FVector Base=P+Along*(R*Pick(.62,.91))-Up*2.;
                const double H=R*Pick(.20,.44);
                const auto Tint=Dye(I%3==0 ? 0x9CAA54 : I%3==1 ? 0x50753E : 0x759548);
                for (int32 J=0;J<7;++J)
                {
                    const FVector D=Rad(T+(J-3)*.56+Pick(-.2,.2));
                    const double Reach=Pick(.33,.93);
                    Leaf(Base+D*5.,(D*Reach+Up*(1.12-Reach*.91))*H,H*Pick(.045,.084),
                         H*(.12+.3*Reach),Tint*float(Pick(.64,1.18)));
                }
            }
            Fern(P+Rad(A+2.26)*(R*.79),R*Pick(.44,.61));
            for (int32 I=0;I<2;++I)
                Fleurette(P+Rad(A+3.35+I*.19)*(R*.85),R*Pick(.34,.48),A+I);
            // Loose curled litter lies on the paving beyond the moss.
            for (int32 I=0;I<8;++I)
            {
                const FVector Q=P+Rad(A+Pick(1.9,3.6))*(R*Pick(1.06,1.31))+Up*.37;
                Leaf(Q,Rad(A+I*.83)*Pick(8,17)+Up*.63,Pick(2.7,4.6),1.23,
                     Dye(I%3==0 ? 0xC59C47 : 0x906337));
            }
            Seed=SavedSeed;
        }

        // Run each inset parallel to a wall or pool lip. The lane-side
        // clusters are shallower so the stone thresholds stay readable.
        void Verge(FVector P,FVector Axis,double Span,double H)
        {
            const FVector Across=Side(Axis);
            for (int32 I=0;I<3;++I)
            {
                const FVector Foot=P+Axis*((I-1)*Span*.31)+Across*Pick(-8,8);
                Stone(Foot,Span*Pick(.14,.19),.83,Pick(5.,11.),true);
                for (int32 J=0;J<3;++J)
                {
                    const FVector Q=Foot+Axis*((J-1)*Span*.093)+Across*Pick(-19,19);
                    Tuft(Q,H*Pick(.51,1.22));
                }
                if (I!=1) Fern(Foot+Across*21.,H*Pick(.99,1.45));
                Fleurette(Foot-Across*24.,H*Pick(.8,1.07),I*2.3);
            }
            for (int32 I=0;I<11;++I)
            {
                const FVector Q=P+Axis*(Span*Pick(-.65,.57))+Across*Pick(38.,94.)+Up*.42;
                Leaf(Q,Rad(I*1.04)*Pick(9.,17.)+Up*.48,Pick(2.4,4.2),1.06,Dye(I%4 ? 0x99672B : 0xC19D53));
            }
        }

        void Island(FVector P,double Scale,bool Flowers=false,bool Trunk=false)
        {
            Stone(P,126*Scale,.77,13*Scale,true);
            const double A=Pick(0,Turn);
            for (int32 I=0;I<5;++I)
            {
                const double R=Scale*Pick(21,49);
                const FVector Q=P+Rad(A+I*1.26)*(Pick(58,94)*Scale);
                Stone(Q,R,Pick(.65,.87),R*Pick(.39,.9)*(Trunk ? .51 : 1.));
                Tuft(Q+Rad(A+I*1.26+.6)*R,Scale*Pick(19,47));
            }
            // Move understory out of the trunk without perturbing the seed.
            const double Skirt=Trunk ? 1.54 : 1.;
            Shrub(Trunk ? P+Rad(A+.6)*(139*Scale) : P,Scale*Pick(72,109),Flowers);
            Fern(P+Rad(A+1.)*(77*Scale*Skirt),Scale*52);
            Fern(P+Rad(A-1.8)*(75*Scale*Skirt),Scale*41);
            if (Trunk) RootBed(P,154*Scale,A);
        }

        // Junipers form low, off-centre shelves. A few golden trees frame the courtyard turns.
        void Tree(FVector P,double H,bool Pine)
        {
            const double Phase=Pick(0,Turn);
            const FVector Drift=Rad(Phase)*H*(Pine ? .21 : .1);
            auto Axis=[&](double T)
            {
                return P+T*(Up*H+Drift)+Side(Drift)*(.22*FMath::Sin(9.*T));
            };
            const auto Wood=Dye(Pine ? 0x674939 : 0x705442);
            for (int32 I=0;I<8;++I)
            {
                const double T=I/8.;
                Stem(Axis(T)-Up,Axis(T+.125)+Up,H*(.047-.041*T),H*(.041-.04*T),Wood,Bark,7);
            }
            for (int32 I=0;I<5;++I)
                Stem(P+Up*H*.13,P+Rad(Phase+1.25*I)*H*.116-Up*3,H*.031,2,Wood,Bark,5);

            for (int32 I=0;I<14;++I)
            {
                const double T=I/14., A=Phase+Phyllotaxis*I+Pick(-.24,.24);
                const FVector D=Rad(A);
                const FVector Base=Axis((Pine ? .21 : .37)+T*(Pine ? .73 : .57));
                const double Span=H*Pick(.32,.54)*(1.-.71*T);
                const FVector Bend=Base+D*Span*.46+Up*(Span*.19);
                const FVector End=Bend+D*Span*.54+Up*(Span*(Pine ? .04 : .42));
                Stem(Base,Bend,H*.021,H*.013,Wood,Bark);
                Stem(Bend,End,H*.014,H*.005,Wood,Bark);
                for (int32 J=0;J<5;++J)
                {
                    const double B=A+(J-2)*.84;
                    const FVector Joint=Bend+(End-Bend)*Pick(.23,.93);
                    const FVector Tip=Joint+(Rad(B)*Pick(.058,.144)+Up*Pick(.036,.108))*H;
                    Stem(Joint,Tip,.008*H,.002*H,Wood,Bark,4);
                    for (int32 K=0;K<4;++K)
                    {
                        const FVector D2=Rad(B+K*Phyllotaxis);
                        const double Lift=Pine ? Pick(-.03,.11) : Pick(-.065,.19);
                        const FVector Extent=(D2*Pick(.137,.212)+Up*Lift)*H;
                        const FLinearColor Tint=Pine ? Dye(0x719674) :
                            Dye(I%4==0 ? 0xF68B23 : I%3==0 ? 0xE9C22E : 0xFFAC26);
                        Spray(Tip,Extent,Pick(.18,.29)*H,Tint*float(Pick(.71,1.35)*(.79+.39*T)));
                    }
                    if (Pine) continue;
                    // Slender warm outer leaves break up the larger masked sprays.
                    for (int32 K=0;K<9;++K)
                    {
                        const FVector D2=Rad(B+K*Phyllotaxis);
                        const FVector Q=Joint+(Tip-Joint)*Pick(.45,1.0);
                        Leaf(Q,(D2*Pick(.031,.062)+Up*Pick(-.015,.04))*H,
                            H*.012,H*.007,Dye(K%3 ? 0xC68228 : 0xE5B83F),Grove);
                    }
                }
            }
            if (!Pine)
            {
                for (int32 I=0;I<41;++I)
                {
                    const FVector D=Rad(Phase+I*Phyllotaxis);
                    const FVector Q=P+D*Pick(.12,.44)*H+Up*Pick(.65,1.21);
                    Leaf(Q,Rad(I*1.51)*Pick(8,16)+Up*1.44,Pick(2.6,4.5),1.43,
                         Dye(I%3 ? 0xBC7129 : 0xD9A838));
                }
            }
            Island(P,.94,false,true);
        }

        void Pads(FVector P)
        {
            for (int32 J=0;J<7;++J)
            {
                const FVector D=Rad(J*Phyllotaxis);
                const FVector C=P+D*(J*9.)+Up*Pick(1.31,2.41);
                const double R=Pick(12,23);
                auto& Out=Layer[Ground];
                const auto Green=Dye(J%2 ? 0x3A7954 : 0x68924E);
                const int32 K=Out.Vertex(C,Up,Green*.51f);
                for (int32 I=0;I<=10;++I)
                {
                    const double A=(Turn-.49)*I/10.+J;
                    const FVector Q=C+Rad(A)*R+Up*(1.75+.91*FMath::Sin(A*3));
                    Out.Vertex(Q,Up,Green*float(Pick(.82,1.13)));
                    if (I) Out.Tri(K,K+I,K+I+1);
                }
            }
        }

        void Pond(double X,double Y,double Length,double Span)
        {
            // Confine growth to the corners. Preserve the five original flower markers and stone lip.
            for (double SX:{-1.,1.})
            {
                for (double SY:{-1.,1.})
                {
                    const double Inset=Pick(55,81);
                    const FVector Q(X+SX*(Length*.5-Inset),Y+SY*(Span*.5-78.),0);
                    const int32 Count=Pick(0,1)<.5 ? 4 : 7;
                    for (int32 I=0;I<Count;++I)
                    {
                        const FVector At=Q-FVector(SX*(I%3)*31.,SY*(I/3)*24.,0);
                        Tuft(At,Pick(42,87),true);
                    }
                    if (SX==SY) Pads(Q-FVector(149*SX,71*SY,-3.2));
                }
            }
        }

        // Broken, low ribbons just outside masonry joints. Gaps preserve the dressed edge.
        void Seam(FVector A,FVector B,int32 Count,double Size)
        {
            const FVector N=Side((B-A).GetSafeNormal());
            for (int32 I=0;I<Count;++I)
            {
                const FVector P=A+(B-A)*((I+Pick(.09,.91))/Count);
                const double S=Pick(.54,1.37)*Size;
                Tuft(P,S);
                if (I%3==1) Tuft(P+N*(S*.27),S*.71);
            }
        }
    };

    using FFinish=TFunctionRef<void(FBed&,double)>;
    void PlantWalk(FFinish Finish);
    void PlantCourt(FFinish Finish);
    constexpr int32 WalkBatches=10*LayerCount, CourtBatches=4*2;

    bool Registered(const TArray<TObjectPtr<UProceduralMeshComponent>>& Group,int32 Expected)
    {
        if (Group.Num()!=Expected) return false;
        for (const auto& Patch:Group)
            if (!IsValid(Patch.Get()) || !Patch->IsRegistered() || Patch->GetNumSections()!=1 ||
                !Patch->GetMaterial(0) || Patch->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) return false;
        return true;
    }
}

AGardenLife::AGardenLife()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("GardenAnchor")));
    SetActorEnableCollision(false);
    if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim"))) return;
    for (const TCHAR* Name:{TEXT("/Game/Detail/Materials/M_Leaf"),
                         TEXT("/Game/Detail/Materials/M_Spray"),TEXT("/Game/Detail/Materials/M_Bark")})
    {
        ConstructorHelpers::FObjectFinder<UMaterialInterface> Mat(Name);
        Pigments.Add(Mat.Object);
    }
}

bool AGardenLife::Ready() const
{
    using namespace JinCiGarden;
    return Initialized && (!WalkRequested || Registered(WalkPatches,WalkBatches)) &&
        (!CourtRequested || Registered(CourtPatches,CourtBatches));
}

bool AGardenLife::Build()
{
    if (!Initialized) Initialized=Pigments.Num()==3 && !Pigments.Contains(nullptr);
    return Ready();
}

bool AGardenLife::EnsureZone(bool Approach,bool Fast)
{
    using namespace JinCiGarden;
    auto& Patches=Approach ? WalkPatches : CourtPatches;
    bool& Requested=Approach ? WalkRequested : CourtRequested;
    const int32 Expected=Approach ? WalkBatches : CourtBatches;
    if (Requested) return Registered(Patches,Expected);

    const double Start=FPlatformTime::Seconds();
    Requested=true;
    Patches.Reserve(Expected);
    if (Approach) WalkTrees.Reserve(Expected/2);
    int32 Triangles=0;
    const FTransform Space=GetActorTransform();
    double Generate=0.,Copy=0.,Registration=0.;
    double BedStart=FPlatformTime::Seconds();
    auto Finish=[&](FBed& Bed,double Height)
    {
        Generate+=FPlatformTime::Seconds()-BedStart;
        for (int32 I=0;I<LayerCount;++I)
        {
            FProcMeshSection& Section=Bed.Layer[I].Section;
            if (Section.ProcIndexBuffer.IsEmpty()) continue;
            const FVector Pivot=Section.SectionLocalBox.GetCenter();
            for (auto& V:Section.ProcVertexBuffer) V.Position-=Pivot;
            Section.SectionLocalBox=Section.SectionLocalBox.ShiftBy(-Pivot);
            Section.bEnableCollision=false;
            auto* Patch=NewObject<UProceduralMeshComponent>(this);
            Patch->SetupAttachment(RootComponent);
            Patch->SetMobility(EComponentMobility::Movable);
            Patch->SetRelativeTransform(FTransform(Pivot+Up*Height).GetRelativeTransform(Space));
            Patch->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Patch->SetCanEverAffectNavigation(false);
            Patch->SetGenerateOverlapEvents(false);
            Patch->SetReceivesDecals(false);
            Patch->SetAffectDistanceFieldLighting(false);
            const bool Tree=Approach && (I==Sprays || I==Bark);
            Patch->SetCastShadow(Tree && !Fast);
            Patch->SetMaterial(0,Pigments[I==Sprays ? 1 : I==Bark ? 2 : 0]);
            const double CopyStart=FPlatformTime::Seconds();
            Patch->SetProcMeshSection(0,Section);
            Copy+=FPlatformTime::Seconds()-CopyStart;
            // Cull is measured to the batch centre. Keep a margin for the longer avenue beds.
            const double Radius=Section.SectionLocalBox.GetExtent().Size2D();
            Patch->SetCullDistance(Ranges[I]+float(FMath::Max(0.,Radius-2000.)));
            Triangles+=Section.ProcIndexBuffer.Num()/3;
            const double RegisterStart=FPlatformTime::Seconds();
            Patch->RegisterComponent();
            Registration+=FPlatformTime::Seconds()-RegisterStart;
            if (Tree) WalkTrees.Add(Patches.Num());
            Patches.Add(Patch);
        }
        BedStart=FPlatformTime::Seconds();
    };

    if (Approach) PlantWalk(Finish);
    else PlantCourt(Finish);
    const bool Valid=Registered(Patches,Expected);
    const double Total=FPlatformTime::Seconds()-Start;
    const TCHAR* ZoneName=Approach ? TEXT("walk") : TEXT("court");
    UE_LOG(LogTemp,Display,TEXT("JC_GARDEN_ZONE zone=%s batches=%d triangles=%d ready=%d build_ms=%.3f"),
        ZoneName,Patches.Num(),Triangles,int32(Valid),Total*1000.);
    UE_LOG(LogTemp,Display,TEXT("JC_GARDEN_COST zone=%s generate_ms=%.3f copy_ms=%.3f register_ms=%.3f other_ms=%.3f"),
        ZoneName,Generate*1000.,Copy*1000.,Registration*1000.,(Total-Generate-Copy-Registration)*1000.);
    return Valid;
}

void JinCiGarden::PlantWalk(FFinish Finish)
{
    // Capacity hints for the largest bed per layer. The sections live for this zone build only.
    FLayers Scratch;
    Scratch[Ground].Reserve(30600,73600);
    Scratch[Grove].Reserve(20600,55920);
    Scratch[Sprays].Reserve(5040,10080);
    Scratch[Bark].Reserve(3672,9018);

    // The prologue is a separate plane at z=3600. Avoid the central 10.2 m avenue,
    // transverse cut channels, gauge, rubbings, stair runs, brass mirror and lesson target.
    for (double S:{-1.,1.})
    {
        FBed Gate(Scratch,S>0 ? 1121 : 1122);
        Gate.Tree({-30870,S*1530,0},S>0 ? 635 : 394,S<0);
        Gate.Tree({-27234,S*1490,0},S>0 ? 406 : 660,S>0);
        Gate.Island({-29990,S*1420,0},1.19,true);
        // The paired root beds here and below follow ARiverNotes::Build.
        // Offset one skirt away from the second cut and its sloping lip.
        Gate.Island({-28730+S*91,S*1710,0},1.22,false,true);
        Gate.Island({-28340,S*1030,0},.81);
        Gate.Island({S>0 ? -26033. : -26067.,S*1855,0},S>0 ? 1.25 : .89,false,true);
        Gate.Island({-25330,S*1370,0},.97,true);
        Gate.Seam({-30970,511*S,0},{-29860,511*S,0},7,17);
        Gate.Seam({-29000,511*S,0},{-28450,511*S,0},5,16);
        for (double X:{-27900.,-26400.,-24900.})
            for (double D:{-1.,1.})
                Gate.Seam({X+148*D,S*922,0},{X+148*D,S*2020,0},8,21);
        Gate.Verge({-29515,S*797,0},{0,1,0},356,S>0 ? 46 : 59);
        Gate.Verge({-29644,S*960,0},{0,1,0},183,S>0 ? 39 : 33);
        Finish(Gate,3600);

        FBed Stage(Scratch,S>0 ? 3171 : 3172);
        Stage.Pond(-22600,S*1020,2780,610);
        Stage.Island({-23530+S*91,S*1628,0},1.18,false,true);
        Stage.Island({-21495+S*91,S*1792,0},1.18,true,true);
        Stage.Island({-24452,S*1220,0},1.26);
        Stage.Tree({-20410,S*1570,0},S>0 ? 666 : 476,S<0);
        Stage.Island({-19950,S*1287,0},.92,true);
        Stage.Island({-19490,S*1620,0},.88);
        Stage.Island({-18020,S*1635,0},1.15);
        Stage.Island({-17710,S*860,0},.95,true);
        Stage.Seam({-20116,546*S,0},{-19684,546*S,0},5,17);
        Stage.Seam({-24030,S*676,0},{-21172,S*676,0},14,18);
        Stage.Seam({-24050,S*1367,0},{-21150,S*1367,0},18,24);
        // Behind the reversed characters and away from the lectern at Y=550.
        Stage.Verge({-19026,S*1065,0},{0,1,0},538,S>0 ? 62 : 51);
        Stage.Verge({-19325,S*1304,0},{0,1,0},220,S>0 ? 46 : 64);
        Finish(Stage,3600);

        FBed Lane(Scratch,S>0 ? 8233 : 8234);
        Lane.Pond(-12650,S*1110,4410,845);
        Lane.Island({-14660+91*S,1920*S,0},1.15,true,true);
        Lane.Island({-11030+91*S,1835*S,0},1.12,false,true);
        Lane.Tree({-12790,2010*S,0},379,true);
        Lane.Island({-9890,S*1020,0},.96);
        Lane.Island({-15090,S*960,0},.92);
        Lane.Island({-8610,S*1720,0},1.26);
        Lane.Tree({-7730,S*1520,0},S>0 ? 436 : 610,S>0);
        Lane.Seam({-14788,S*649,0},{-10530,S*649,0},18,19);
        Lane.Seam({-14788,S*1580,0},{-10530,S*1580,0},18,21);
        Lane.Seam({-8750,S*511,0},{-7120,S*511,0},9,17);
        Finish(Lane,3600);
    }

    // Both loop paths run at x=-16100/-9200 and y=+/-5600. Keep their stone strips and
    // the turn into the listening path / two measuring bowls free of tree silhouettes.
    for (double S:{-1.,1.})
    {
        FBed Yard(Scratch,S>0 ? 4793 : 4812);
        const bool North=S>0;
        Yard.Pond(-12650,S*(North ? 3970 : 4000),North ? 3610 : 3810,North ? 1570 : 1460);
        Yard.Island({-15160+S*91,S*3700,0},1.36,true,true);
        Yard.Island({-10210+S*91,S*3700,0},1.22,false,true);
        Yard.Tree({-15058,S*4740,0},North ? 706 : 405,!North);
        Yard.Tree({-9945,S*4650,0},North ? 402 : 640,North);
        Yard.Island({-14500,S*4990,0},.92,true);
        Yard.Island({-13340,S*5030,0},1.16);
        Yard.Island({-11550,S*4990,0},1.26,true);
        Yard.Island({-10850,S*2914,0},1.05);
        Yard.Island({-13930,S*2870,0},1.29,true);
        Yard.Tree({-12410,S*2850,0},318,true);
        Yard.Seam({-14350,S*4802,0},{-10800,S*4802,0},23,28);
        Yard.Seam({-14430,S*5281,0},{-10840,S*5281,0},13,16);
        for (double X:{-16100.,-9200.})
        {
            for (double T:{-1.,1.})
                Yard.Seam({X+T*334,S*2860,0},{X+T*334,S*5300,0},12,19);
            Yard.Island({X+(X< -12000 ? -925 : 928),S*4224,0},1.49,true);
        }
        Finish(Yard,3600);
    }

    FBed Lookout(Scratch,7126);
    Lookout.Tree({-16834,7250,0},642,false);
    Lookout.Tree({-8470,7200,0},510,true);
    Lookout.Tree({-11390,8050,0},358,true);
    Lookout.Island({-15086,6865,0},1.04,true,true);
    Lookout.Island({-10109,6832,0},1.21,false,true);
    Lookout.Island({-15649,6680,0},1.13);
    Lookout.Island({-9600,7260,0},1.35,true);
    Lookout.Island({-14360,7900,0},1.56);
    Lookout.Island({-12430,7890,0},1.45,true);
    Lookout.Island({-10360,7900,0},1.32);
    Lookout.Island({-16527,6515,0},.94,true);
    Lookout.Island({-15742,6370,0},.67);
    for (double X:{-14414.,-13791.,-13120.,-12278.,-11643.,-10911.})
        Lookout.Island({X,6022,0},.64,X< -12500);
    Lookout.Seam({-14800,6108,0},{-10550,6108,0},34,29);
    Lookout.Seam({-14800,7561,0},{-10550,7561,0},31,31);
    Lookout.Seam({-13728,6193,222},{-11572,6193,222},14,14);
    for (const double X:{-14520.,-14290.,-13720.,-12950.,-12760.,-11900.,-11600.,-10810.})
    {
        Lookout.Shrub({X,6046,0},56.+18.*FMath::Sin(X),false);
        Lookout.Fern({X+68.,6008,0},49.);
    }
    Lookout.Verge({-14540,6103,0},{-1,0,0},412,46);
    Lookout.Verge({-11430,6045,0},{-1,0,0},318,38);
    Finish(Lookout,3600);

    FBed Springs(Scratch,1327);
    for (int32 J=-1;J<=1;++J)
    {
        const double X=-12650.+J*1570.;
        Springs.Pond(X,-6940,1460,1840);
        Springs.Seam({X-704,-5984,0},{X+697,-5984,0},9,16);
        for (double T:{-1.,1.})
            Springs.Island({X+T*511,-8105,0},1.13,T>0);
    }
    Springs.Tree({-16692,-7250,0},405,true);
    Springs.Tree({-8520,-7120,0},650,false);
    // Bias the planting away from the pool edges, especially the last
    // cypress whose roots are less than a metre from the water.
    Springs.Island({-15219,-6865,0},1.14,false,true);
    Springs.Island({-10144,-6832,0},.89,true,true);
    Springs.Island({-9580,-7130,0},1.41);
    Springs.Island({-15690,-6550,0},.96,true);
    Springs.Island({-16501,-6420,0},.9);
    Springs.Island({-15480,-7800,0},1.32,true);
    Springs.Island({-9780,-7840,0},1.28);
    // Reeds of uneven height flank the pond lips. Keep a clear sight line to
    // each of the three gauges and leave the central approach walkable.
    for (double X:{-14220.,-12650.,-11080.})
    {
        const double Side=X==-12650. ? 1. : -1.;
        for (int32 K=0;K<12;++K)
        {
            const double T=K/11.;
            Springs.Tuft({X+Side*(612.-T*396.),-6110.+37.*FMath::Sin(K*2.4),0},
                         44.+63.*FMath::Sin(T*3.14),true);
        }
        Springs.Pads({X+Side*347,-6280,4});
        Springs.Pads({X+Side*114,-6368,4});
    }
    Springs.Shrub({-15362,-6990,0},137,true);
    Springs.Shrub({-15458,-6790,0},95,false);
    Springs.Fern({-15254,-6774,0},84);
    Springs.Verge({-15158,-6100,0},{1,0,0},264,55);
    Springs.Verge({-12942,-5963,0},{1,0,0},297,37);
    Finish(Springs,3600);
}

void JinCiGarden::PlantCourt(FFinish Finish)
{
    FLayers Scratch;
    Scratch[Ground].Reserve(4800,11400);
    Scratch[Grove].Reserve(2800,8100);

    // The lower court already has mature cypresses. Only edge the raised aprons and
    // galleries. The combat bridge, flooded floor and all movable mechanisms stay bare.
    for (double S:{-1.,1.})
    {
        FBed Apron(Scratch,S>0 ? 6211 : 6212);
        Apron.Seam({-5540,886*S,148},{-3980,886*S,148},11,26);
        Apron.Seam({-3077,614*S,149},{-3077,1680*S,149},10,19);
        Apron.Island({-3770,1250*S,149},.88,true);
        Apron.Island({-4520,1810*S,149},1.24);
        Apron.Island({-1880,3980*S,149},1.01);
        Apron.Island({-670,4200*S,149},1.14,true);
        Finish(Apron,0);

        FBed HallEdge(Scratch,S>0 ? 6341 : 6342);
        HallEdge.Seam({3296,980*S,150},{3296,1718*S,150},6,16);
        HallEdge.Seam({3570,1909*S,149},{5020,1909*S,149},15,20);
        HallEdge.Island({3840,2134*S,149},1.02,true);
        HallEdge.Island({2210,4140*S,149},1.11);
        HallEdge.Island({3200,3950*S,149},1.29);
        Finish(HallEdge,0);
    }
}

void AGardenLife::Refresh(bool Approach,bool Enabled,bool Fast)
{
    const int32 Zone=Enabled ? (Approach ? (Fast ? 3 : 1) : 2) : 0;
    if (!Initialized || Zone==LastZone) return;

    const bool Active=Enabled && EnsureZone(Approach,Fast);
    if ((LastZone==1)!=(Zone==1))
        for (const int32 I:WalkTrees)
            if (IsValid(WalkPatches[I].Get())) WalkPatches[I]->SetCastShadow(Active && Zone==1);
    LastZone=Zone;
    auto Show=[](const TArray<TObjectPtr<UProceduralMeshComponent>>& Group,bool Visible)
    {
        for (const auto& Patch:Group)
            if (IsValid(Patch.Get()) && Patch->IsVisible()!=Visible) Patch->SetVisibility(Visible);
    };
    Show(WalkPatches,Active && Approach);
    Show(CourtPatches,Active && !Approach);
}
