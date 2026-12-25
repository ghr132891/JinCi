#include "GardenLife.h"
#include "GardenEdition.h"
#include "UnrealEngine.h"
#include "CanopyRange.h"
#include "CypressSites.h"
#include "NorthBank.h"
#include "SouthPads.h"
#include "Tasks/Task.h"
#include "HAL/PlatformTime.h"
#include "Misc/App.h"
#if !UE_BUILD_SHIPPING
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#endif
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"
#include "Components/ActorComponent.h"
#if WITH_EDITOR
#include "StaticMeshCompiler.h"
#endif
#include "ProceduralMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

namespace JinCiGarden
{
    // Each patch shares one vertex buffer per finish. Fine leaves disappear before the skyline.
    enum ELayer { Ground, Grove, Sprays, Bark, LayerCount };
    constexpr float Ranges[LayerCount]={4900.f,7600.f,12700.f,12700.f};
    constexpr int32 DriftCount=480,DriftSteps=16;
    constexpr int32 DriftVerticesPerLeaf=5+2*(DriftSteps+1),DriftFacesPerLeaf=2+3*DriftSteps;
    // Keep the resolution of the highly curved outer leaves. Straighter
    // shoots and the short blades under them need fewer cross sections.
    constexpr int32 BankInner=8,BankOuter=12,BankLateral=9,BankShort=5;
    constexpr int32 BankTuftRows=5*BankInner+6*BankOuter+6*BankLateral;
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
        FVector Pivot=FVector::ZeroVector;
        TArray<FVector> BoleAxis,GinkgoAxis;
        TArray<FBox> SightBounds;
        // Negative UVs label stationary details. -2: rock, -3: loam, -4: petals.
        // Dry leaf U spans [-.9,-.1], keeping it out of wind displacement.
        // Cards and bark always supply explicit coordinates.
        double StillUV=0.;
        int32 GaugeLeaves=0,StageGrains=0;
        uint32 RootMask=0;
        int32 JointRoots=0,JointBeds=0,Grains=0,TuftBeds=0;
        int32 ChannelBeds=0,ChannelTufts=0,ChannelFaces=0,ChannelGrains=0;
        int32 Drift=0,Stranded=0,DriftVertices=0,DriftFaces=0;
        int32 RootFaces=0,BadRoots=0,Fans=0,Fringes=0,Litter=0,Seams=0,Rushes=0,Heads=0,Asters=0;
        void Reserve(int32 Vertices,int32 Indices)
        {
            Section.ProcVertexBuffer.Reserve(Vertices);
            Section.ProcIndexBuffer.Reserve(Indices);
        }

        int32 Vertex(FVector P,FVector N,const FVector& Tangent,FLinearColor Color,double U=0,double V=0,uint8 Alpha=255)
        {
            const int32 Index=Section.ProcVertexBuffer.AddDefaulted();
            FProcMeshVertex& Point=Section.ProcVertexBuffer[Index];
            Point.Position=P;
            Point.Normal=N;
            Point.UV0=FVector2D(U,V);
            Color.A=1;
            Point.Color=Color.ToFColor(false);
            Point.Color.A=Alpha;
            Point.Tangent.TangentX=Tangent;
            Section.SectionLocalBox+=P;
            return Index;
        }

        int32 Vertex(FVector P,FVector N,FLinearColor Color)
        {
            return Vertex(P,N,TangentFor(N),Color,StillUV,StillUV);
        }

        // Build once after centring the near mesh, using its exact local
        // coordinates and bounds. A narrow crown seen edge-on must not vanish.
        FProcMeshSection Distant;
        // Full/reduced pairs. Ground holds the banks and Grove the gate fans.
        TArray<FProcMeshSection> DetailMeshes;

        // Only corners 2 and 6 belong to a single triangle in the 3x3 fan.
        // Sliding along the outer edge preserves the plane and UV mapping.
        static double InsetU(int32 Corner,bool Pine)
        {
            if (Corner==2) return Pine ? .72 : .94;
            if (Corner==6) return Pine ? .36 : .23;
            return .5*(Corner%3);
        }
        static void InsetCorner(FProcMeshVertex* V,int32 Corner,int32 Axis)
        {
            auto& A=V[Corner];
            const auto& B=V[Axis];
            const double U=InsetU(Corner,A.Color.A==255);
            const double T=2.*FMath::Abs(A.UV0.X-U);
            A.Position=FMath::Lerp(A.Position,B.Position,T);
            A.Normal=FMath::Lerp(A.Normal,B.Normal,T).GetSafeNormal();
            const FVector X=FMath::Lerp(A.Tangent.TangentX,B.Tangent.TangentX,T);
            A.Tangent.TangentX=(X-A.Normal*FVector::DotProduct(A.Normal,X)).GetSafeNormal();
            // Colours are already linear UNorm. Preserve the species tag in A.
            auto Mix=[T](uint8 L,uint8 R){ return uint8(FMath::RoundToInt(L+(int32(R)-L)*T)); };
            A.Color=FColor(Mix(A.Color.R,B.Color.R),Mix(A.Color.G,B.Color.G),
                Mix(A.Color.B,B.Color.B),A.Color.A);
            A.UV0.X=U;
        }

        void PrepareCanopy()
        {
            if (!Variant().Yuancui) return;
            Distant.Reset();
            auto& Source=Section.ProcVertexBuffer;
            const bool Autumn=Variant().Qiuzhi;
            if (!Autumn && !Source.ContainsByPredicate([](const FProcMeshVertex& V){return V.Color.A==255;})) return;
            Distant.bEnableCollision=false;
            Distant.bSectionVisible=false;
            Distant.SectionLocalBox=Section.SectionLocalBox;
            auto& Vertices=Distant.ProcVertexBuffer;
            auto& Indices=Distant.ProcIndexBuffer;
            Vertices.Reserve(Source.Num()*2/3);
            Indices.Reserve(Section.ProcIndexBuffer.Num()/2);
            for (int32 I=0;I<Source.Num();)
            {
                const bool Folded=Autumn || Source[I].Color.A==255;
                const int32 Count=Folded ? 9 : 6;
                check(I+Count<=Source.Num());
                const int32 Start=Vertices.Num();
                // Retain all four sprays. Keep the centre root and tip pinned
                // and approximate each folded wing by its chord. Legacy gold
                // sprays already have two rows and pass through intact.
                for (int32 Row=0;Row<2;++Row)
                    for (int32 Col=0;Col<3;++Col)
                    {
                        FProcMeshVertex V=Source[I+Row*(Count-3)+Col];
                        if (Folded && Col!=1)
                        {
                            const FVector Mid=Source[I+3+Col].Position;
                            const FVector Chord=(Source[I+Col].Position+Source[I+6+Col].Position)*.5;
                            V.Position+=(Mid-Chord)*.55;
                            V.Position=Section.SectionLocalBox.GetClosestPointTo(V.Position);
                        }
                        Vertices.Add(V);
                    }
                for (const int32 Offset:{0,4,3,0,1,4,1,5,4,1,2,5}) Indices.Add(Start+Offset);
                if (Variant().Jianye && Folded)
                {
                    // Preserve the original distant mesh, bounds and wind V.
                    InsetCorner(Source.GetData()+I,2,1);
                    InsetCorner(Source.GetData()+I,6,7);
                }
                I+=Count;
            }
        }

        void FinishFans()
        {
            if (DetailMeshes.IsEmpty()) return;
            check(DetailMeshes.Num()==1);
            DetailMeshes.AddDefaulted();
            const auto& Near=DetailMeshes[0].ProcVertexBuffer;
            auto& Far=DetailMeshes[1];
            check(Near.Num()%15==0);
            Far.ProcVertexBuffer.Reserve(Near.Num()/15*6);
            Far.ProcIndexBuffer.Reserve(Near.Num()/15*12);
            // Copy the actual petiole, outer edges, lobes and central notch.
            // Their UVs keep the same phase and displacement on either side of a switch.
            for (int32 I=0;I<Near.Num();I+=15)
            {
                const int32 K=Far.ProcVertexBuffer.Num();
                for (int32 J:{0,2,4,7,10,12}) Far.ProcVertexBuffer.Add(Near[I+J]);
                for (int32 J=1;J<=4;++J) Far.ProcIndexBuffer.Append({K,K+J+1,K+J});
            }
        }

        void Centre()
        {
            if (Section.ProcIndexBuffer.IsEmpty()) return;
            for (auto& Sub:DetailMeshes)
            {
                Sub.SectionLocalBox.Init();
                for (const auto& V:Sub.ProcVertexBuffer) Sub.SectionLocalBox+=V.Position;
                Section.SectionLocalBox+=Sub.SectionLocalBox;
            }
            Pivot=Section.SectionLocalBox.GetCenter();
            for (auto& Sub:DetailMeshes)
            {
                for (auto& V:Sub.ProcVertexBuffer) V.Position-=Pivot;
                Sub.SectionLocalBox=Sub.SectionLocalBox.ShiftBy(-Pivot);
                Sub.bEnableCollision=false;
            }
            for (auto& V:Section.ProcVertexBuffer) V.Position-=Pivot;
            Section.SectionLocalBox=Section.SectionLocalBox.ShiftBy(-Pivot);
            Section.bEnableCollision=false;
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
        FBatch* ReducedBank=nullptr;
        FRandomStream Seed;
        const bool Qingbo=Variant().Qingbo;
        const bool Quanting=Variant().Quanting;
        const bool Linting=Variant().Linting;
        const bool Hanfang=Variant().Hanfang;
        const bool Qinglu,Qiye,Shuying,Cuiyu,Baigu,Puying,Qiuzhi,Yeju;
        FBed(FLayers& Scratch,int32 Key,bool Approach=true):
            Layer(Scratch),Seed(Key),Qinglu(Approach && Variant().Qinglu),Qiye(Approach && Variant().Qiye),
            Shuying(Approach && Variant().Shuying),Cuiyu(Approach && Variant().Cuiyu),
            Baigu(Approach && Variant().Baigu),Puying(Approach && Variant().Puying),
            Qiuzhi(Approach && Variant().Qiuzhi),Yeju(Approach && Variant().Yeju)
        {
            // Serial builds reuse storage. Concurrent beds each have their own layers.
            for (auto& Batch:Layer)
            {
                Batch.Fans=Batch.Fringes=Batch.Litter=Batch.Seams=Batch.Rushes=Batch.Heads=Batch.Asters=0;
                Batch.Drift=Batch.Stranded=Batch.DriftVertices=Batch.DriftFaces=0;
                Batch.JointRoots=Batch.JointBeds=Batch.Grains=Batch.TuftBeds=0;
                Batch.ChannelBeds=Batch.ChannelTufts=Batch.ChannelFaces=Batch.ChannelGrains=0;
                Batch.DetailMeshes.Reset();
                Batch.StageGrains=0;
                Batch.BoleAxis.Reset();
                Batch.GinkgoAxis.Reset();
                Batch.SightBounds.Reset();
                Batch.RootMask=0;
                Batch.RootFaces=Batch.BadRoots=0;
                Batch.StillUV=Qingbo ? -1. : 0.;
                Batch.Section.ProcVertexBuffer.Reset();
                Batch.Section.ProcIndexBuffer.Reset();
                Batch.Section.SectionLocalBox.Init();
            }
        }
        double Pick(double A,double B) { return A+(B-A)*Seed.FRand(); }

        // Allocate the triangles along the bend on longer leaves. Across the
        // width the paired normals roll in opposite directions. The material
        // reads the midrib between them rather than at a hard centre seam.
        template<bool Joint=false>
        void Arc(FVector P,FVector D,double W,double Arch,FLinearColor C,ELayer Id,int32 Rows)
        {
            FBatch& Out=Layer[Id];
            const FVector Sideways=Side(D).GetSafeNormal();
            const double Twist=FMath::Sin(P.X*.123+P.Y*.16+D.X*.61+D.Y*.41);
            const bool Broad=Id==Grove;
            const bool Narrow=Joint || (Qinglu && Id==Ground);
            const FVector Bend=Up*Arch+Sideways*(W*Twist*(Narrow ? 1.22 : .82));
            const FVector RootN=FVector::CrossProduct(D+Bend*(Narrow ? 2.8 : 4.),Sideways).GetSafeNormal();
            // On dressed stone keep the first segment inside the joint.
            // P is the collar above the bevel. The root reaches the bed below.
            const FVector Foot=Joint ? P-Up*6.3 : P;
            int32 Prev=Out.Vertex(Foot,RootN,Sideways,C*.37f,.5,1.);
            for (int32 I=1;I<=Rows;++I)
            {
                const double T=Joint ? double(I-1)/Rows : double(I)/(Rows+1);
                const double Sweep=T*(1.-T);
                const FVector A=D+Bend*(Narrow ? 2.8-.8*T-7.2*T*T : 4.-8.*T);
                const FVector N=FVector::CrossProduct(A,Sideways).GetSafeNormal();
                const FVector Mid=P+D*T+Bend*(4.*Sweep*(Narrow ? .7+.6*T : 1.));
                const FVector X=(Sideways+N*(Twist*(.97*T-.36))).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(A,X).GetSafeNormal();
                const double Width=W*(Broad ? 4.*Sweep*(.83+.28*T) :
                    Narrow ? (1.-T)*(.58+1.37*T) : (1.-T)*(.85+1.16*T));
                const float Light=float(.57+.74*T-.17*T*T);
                auto Edge=[&](int32 J)
                {
                    const FVector Normal=(Face+X*(J*.32)+Up*.23).GetSafeNormal();
                    const FVector Tangent=(X-Normal*FVector::DotProduct(Normal,X)).GetSafeNormal();
                    const double Half=Joint && I==1 ? FMath::Min(Width,.35) : Width;
                    return Out.Vertex(Mid+X*(Half*J),Normal,Tangent,C*Light*float(1.+J*.067),(J+1)*.5,1.-T);
                };
                const int32 K=Edge(-1);
                Edge(1);
                if (I==1) Out.Tri(Prev,K,K+1);
                else Out.Quad(Prev,K,K+1,Prev+1);
                Prev=K;
            }
            const FVector TipN=(FVector::CrossProduct(D-Bend*(Narrow ? 5.2 : 4.),Sideways)+Up*W).GetSafeNormal();
            const int32 Tip=Out.Vertex(P+D,TipN,Sideways,C*FLinearColor(1.22f,1.1f,.93f),.5,0.);
            Out.Tri(Prev,Tip,Prev+1);
        }

        // Sink the stems into a broken fringe of small, overlapping shoots.
        // The collar hides bare stem ends where the pavers meet a planting bed.
        void RootCollar(FVector P,double H)
        {
            FBatch& Soil=Layer[Grove];
            const double LoamUV=Quanting ? -3. : Soil.StillUV;
            auto EarthPoint=[&](FVector Q,FVector N,FLinearColor C)
            {
                return Soil.Vertex(Q,N,TangentFor(N),C,LoamUV,LoamUV);
            };
            const auto Moss=Dye(0x556336),Loam=Dye(0x43392B);
            const double A=P.X*.23-P.Y*.15;
            const double Radius=H*.41;
            const int32 Hub=EarthPoint(P+Up*(H*.082),Up,Loam*.51f);
            constexpr int32 Count=14;
            for (int32 J=0;J<Count;++J)
            {
                const double T=Turn*J/Count;
                const FVector D=Rad(A+T);
                const double Spread=.92+.19*FMath::Sin(3.*T)+.13*FMath::Cos(5.*T);
                const auto Tint=J%3 ? Moss : Loam;
                EarthPoint(P+D*(Radius*Spread*.65)+Up*(H*.052),Up,Tint*float(.76+.23*FMath::Sin(4.*T)));
                EarthPoint(P+D*(Radius*Spread)-Up*1.9,Up,Loam*.83f);
                const FVector Root=P+D*(Radius*Spread*.67)-Up*1.3;
                const double Size=H*(.13+.06*FMath::Cos(A+J*2.61));
                const FVector Aim=Rad(A+T+.67*FMath::Cos(5.*T));
                Arc(Root,(Aim*.94+Up*.56)*Size,Size*.126,Size*.48,
                    Dye(J%3==0 ? 0x849C4A : 0x507842),Ground,4);
            }
            for (int32 J=0;J<Count;++J)
            {
                const int32 V=Hub+1+2*J,W=Hub+1+2*((J+1)%Count);
                Soil.Tri(Hub,V,W);
                Soil.Quad(V,V+1,W+1,W);
            }
        }

        // Sweep two creased sections through the blade. Normals turn with both
        // the spine and the edge roll. All variation is local, so later trees
        // still consume the exact same planting stream as the old garden.
        void Blade(FVector P,FVector D,double W,double Arch,FLinearColor C,ELayer Id,bool Flutter)
        {
            FBatch& Out=Layer[Id];
            const FVector S=Side(D).GetSafeNormal();
            const double Twist=FMath::Sin(P.X*.17+P.Y*.21+D.X*.61+D.Y*.19);
            const bool Rush=Id==Ground && W*7.<D.Size();
            const double Sway=W*Twist*(Rush ? .82 : .32);
            const double Ridge=W*(Rush ? .25 : .17);
            const FVector Drift=S*Sway+Up*Arch;
            const FVector RootN=(FVector::CrossProduct(D+Drift*4.,S)+Up*(W*.82)).GetSafeNormal();
            const int32 K=Out.Vertex(P,RootN,S,C*.36f,Flutter ? .5 : -1.,Flutter ? 1. : -1.);
            for (int32 I=0;I<2;++I)
            {
                const double T=I ? .719 : .286;
                const FVector A=D+Drift*(4.-8.*T);
                const FVector N=FVector::CrossProduct(A,S).GetSafeNormal();
                const FVector Mid=P+D*T+Drift*(4.*T*(1.-T));
                const FVector X=(S+N*(Twist*(I ? .49 : -.17))).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(A,X).GetSafeNormal();
                const double Width=W*(I ? (Rush ? .58 : .85) : (Rush ? .93 : .87));
                const float Light=I ? 1.06f : .79f;
                for (int32 J=-1;J<=1;++J)
                {
                    const FVector Normal=(Face+X*(J*.39)+Up*.22).GetSafeNormal();
                    const FVector Tangent=(X-Normal*FVector::DotProduct(Normal,X)).GetSafeNormal();
                    const FVector Q=Mid+X*(Width*J)+Face*(J ? 0. : Ridge);
                    const auto Tone=C*Light*(J ? (J>0 ? .89f : .75f) : 1.17f);
                    Out.Vertex(Q,Normal,Tangent,Tone,Flutter ? (J+1)*.5 : -1.,Flutter ? 1.-T : -1.);
                }
            }
            const FVector TipN=(FVector::CrossProduct(D-Drift*4.,S)+Up*W).GetSafeNormal();
            Out.Vertex(P+D,TipN,S,C*FLinearColor(1.32f,1.13f,.93f),Flutter ? .5 : -1.,Flutter ? 0. : -1.);
            for (int32 J=K+1;J<=K+2;++J)
            {
                Out.Tri(K,J,J+1);
                Out.Quad(J,J+3,J+4,J+1);
                Out.Tri(J+3,K+7,J+4);
            }
        }

        // A closed pollen cushion with two shared rings. Both the rim and
        // the petal outline wind counterclockwise in the flower's local X,Y.
        void Flower(FVector P,double Size,double Angle,ELayer Id,bool Cream)
        {
            FBatch& Out=Layer[Id];
            TGuardValue<double> PetalUV(Out.StillUV,Quanting ? -4. : Out.StillUV);
            const FVector N=(Up+Rad(Angle)*.62).GetSafeNormal();
            const FVector X=Rad(Angle+Turn*.25),Y=FVector::CrossProduct(N,X);
            auto Across=[&](double A){return X*FMath::Cos(A)+Y*FMath::Sin(A);};
            const auto Lip=Dye(Cream ? 0xFFF4E3 : 0xFFF0B3);
            const auto Core=Dye(Cream ? 0xDC9181 : 0xD98431);
            const auto Gold=Dye(0xE49524),Pollen=Dye(0xFFE480);
            const int32 Count=Cream ? 5 : 7;
            constexpr int32 Sectors=12;
            const int32 Center=Out.Vertex(P+N*(Size*.315),N,Dye(0xF5AC28));
            Out.Vertex(P-N*(Size*.119),-N,Dye(0x819446));
            for (int32 I=0;I<Sectors;++I)
            {
                const double A=Turn*I/Sectors;
                const FVector D=Across(A);
                const double Rise=I%2 ? .244 : .279;
                Out.Vertex(P+(N*.11+D*.307)*Size,(N+D*1.16).GetSafeNormal(),Gold);
                Out.Vertex(P+(N*Rise+D*.208)*Size,(N+D*.48).GetSafeNormal(),I%2 ? Gold : Pollen);
            }
            for (int32 I=0;I<Sectors;++I)
            {
                const int32 V=Center+2+I*2,W=Center+2+((I+1)%Sectors)*2;
                Out.Tri(Center+1,W,V);
                Out.Quad(V,W,W+1,V+1);
                Out.Tri(Center,V+1,W+1);
            }
            // A narrow throat opens into a rounded lip. Vary the roll and cup
            // independently, keeping the throat inside the pollen cushion.
            constexpr int32 Steps=14;
            for (int32 I=0;I<Count;++I)
            {
                const double A=Turn*I/Count;
                const FVector D=Across(A),S=Across(A+Turn*.25);
                const double L=Size*(1.+.082*FMath::Cos(A*2.+Angle));
                const double Width=Cream ? .432 : .312;
                const double Cup=.265+.121*FMath::Sin(A*3.+Angle);
                const double Roll=.062*FMath::Cos(A*2.+Angle);
                const int32 Mid=Out.Vertex(P+(D*.607+N*(Cup*.51))*L,
                    (N-D*Cup-S*Roll).GetSafeNormal(),Core*.21f+Lip*.79f);
                for (int32 J=0;J<Steps;++J)
                {
                    const double B=Turn*J/Steps;
                    const double U=.5+.5*FMath::Cos(B);
                    const double V=FMath::Sin(B)*(.66+.57*U);
                    const double Height=Cup*U*(1.56-.56*U)+V*(.098*V+Roll);
                    const FVector Q=P+(D*(.048+1.027*U)+S*(Width*V)+N*Height)*L;
                    const FVector Face=(N-S*(.47*V+Roll)-D*(Cup*(1.56-1.12*U))).GetSafeNormal();
                    const float Blush=float((1.-U)*(1.-U)*.77);
                    Out.Vertex(Q,Face,Lip*(1.f-Blush)+Core*Blush);
                }
                for (int32 J=0;J<Steps;++J)
                    Out.Tri(Mid,Mid+1+J,Mid+1+(J+1)%Steps);
            }
        }

        // Three rows along the woody midrib. V=1 is stationary in the grove
        // material, V=.5 receives a quarter of the displacement at the tip.
        void ScaleFan(FVector Root,FVector Step,FVector Across,double Width,
                      FLinearColor Tint,double Curl,double Twist,bool Gold=false,bool Feather=false)
        {
            auto& Leaves=Layer[Sprays];
            const FVector Dir=Step.GetSafeNormal();
            FVector Wing=(Across-Dir*FVector::DotProduct(Across,Dir)).GetSafeNormal();
            if (Wing.IsNearlyZero()) Wing=TangentFor(Dir);
            const FVector Face=FVector::CrossProduct(Dir,Wing).GetSafeNormal();
            // A golden spray opens out from its petiole and sags under the fan leaves.
            const FVector Bow=Gold ? (Face*(.12+.044*Curl)+Wing*(.11*Twist)+Up*.087)*Step.Size() :
                (Face*(.11+.064*Curl)+Wing*(.074*Twist))*Step.Size();
            const int32 First=Leaves.Section.ProcVertexBuffer.Num();
            for (int32 Row=0;Row<3;++Row)
            {
                const double T=.5*Row;
                const FVector Spine=Root+Step*T+Bow*(4.*T*(1.-T));
                const FVector Along=(Step+Bow*(4.-8.*T)).GetSafeNormal();
                const FVector Sweep=Wing+Face*((T-.35)*Twist*.86);
                const FVector SideAxis=(Sweep-Along*FVector::DotProduct(Sweep,Along)).GetSafeNormal();
                const FVector N=FVector::CrossProduct(Along,SideAxis);
                const double Spread=Feather ? (Row==0 ? .18 : Row==1 ? .46+.054*Curl : .28+.04*Twist) :
                    Gold ? (Row==0 ? .22 : Row==1 ? .54 : .42) :
                    (Row==0 ? .31 : Row==1 ? .46 : .33);
                const double Fold=Feather ? (Row==0 ? .06 : Row==1 ? .235+.05*Curl : .13) :
                    Row==0 ? .07 : Row==1 ? .17 : .105;
                const double Retreat=Feather ? (Row==0 ? -.045 : Row==1 ? .06*Curl : .116-.063*Twist) :
                    Gold ? (Row==0 ? -.04 : Row==1 ? .08 : .17-.081*Twist) :
                    (Row==0 ? -.055 : Row==1 ? .04 : .11);
                for (int32 Col=-1;Col<=1;++Col)
                {
                    const double Edge=FMath::Abs(Col);
                    const double Reach=Col*Spread*(1.+.13*Curl*Col);
                    const FVector Position=Spine+Width*(SideAxis*Reach+N*(Edge*Fold*(1.+.39*Col*Twist)))
                        -Step*(Edge*Retreat);
                    const FVector Normal=(N*.73-SideAxis*(Col*.35)+Up*.54+Along*(.26*T-.08)).GetSafeNormal();
                    const FVector Tangent=(SideAxis-Normal*FVector::DotProduct(SideAxis,Normal)).GetSafeNormal();
                    // The scale mask already brightens the young tips. Let the
                    // outer wing catch more sky and shade the rolled underside.
                    const float Gain=Feather ? float(.54+.46*T+.085*Edge+.13*Col*SideAxis.Z) :
                        float(.46+.72*T+.09*Edge+.055*Col*Twist);
                    const FLinearColor Light=Tint*Gain;
                    Leaves.Vertex(Position,Normal,Tangent,Light,.5+.5*Col,1.-T,Gold ? 0 : 255);
                }
            }
            for (const int32 Index:{0,1,3,4})
            {
                const int32 K=First+Index;
                Leaves.Quad(K,K+3,K+4,K+1);
            }
        }

        struct FLeader
        {
            FVector Origin,Shoulder;
            double Radius;
            FLinearColor Colour;
        };

        // Continue the same three-sided shaft through the bud and out to
        // the terminal shoot. Four spans share their rings (24 faces).
        void LongSpur(const FLeader& Leader,FVector Bud,FVector Bend,FVector End)
        {
            auto& Wood=Layer[Bark];
            const double R=Leader.Radius;
            const FVector Lower=(Leader.Shoulder-Leader.Origin).GetSafeNormal();
            const FVector Upper=(Bud-Leader.Shoulder).GetSafeNormal();
            const FVector Shoot=(Bend-Bud).GetSafeNormal(),Tip=(End-Bend).GetSafeNormal();
            const FVector Path[]={Leader.Origin-Lower*R,Leader.Shoulder,Bud,Bend,End};
            const FVector Axes[]={Lower,(Lower+Upper).GetSafeNormal(),(Upper+Shoot).GetSafeNormal(),
                (Shoot+Tip).GetSafeNormal(),Tip};
            const double Radius[]={R*1.58,R*1.38,R*.99,R*.49,R*.12};
            FVector Rail=TangentFor(Lower);
            double V=0.;
            for (int32 Row=0;Row<5;++Row)
            {
                const FVector Axis=Axes[Row];
                Rail=FVector::VectorPlaneProject(Rail,Axis).GetSafeNormal();
                const FVector Across=FVector::CrossProduct(Axis,Rail);
                if (Row) V-=FVector::Distance(Path[Row-1],Path[Row])/202.;
                for (int32 I=0;I<=3;++I)
                {
                    const double Angle=Turn*I/3.;
                    const FVector N=Rail*FMath::Cos(Angle)+Across*FMath::Sin(Angle);
                    const int32 K=Wood.Vertex(Path[Row]+N*Radius[Row],N,FVector::CrossProduct(Axis,N),
                        Leader.Colour*float(.78+.055*Row),Angle*R/142.,V);
                    if (Row && I) Wood.Quad(K-5,K-4,K,K-1);
                }
            }
        }

        // Replace one masked spray by a tapered woody shoot. The petiole of
        // each fan starts on a real segment, even on the back of the crown.
        void FanShoot(FVector Root,FVector Blade,FVector Wing,FLinearColor C,double Bias,double Twist,
                      const FLeader* Leader)
        {
            const FVector Axis=Blade.GetSafeNormal();
            FVector Sideways=FVector::VectorPlaneProject(Wing,Axis).GetSafeNormal();
            if (Sideways.IsNearlyZero()) Sideways=TangentFor(Axis);
            const FVector Normal=FVector::CrossProduct(Axis,Sideways);
            const FVector Bend=Root+Blade*.44+Blade.Size()*(Sideways*(.079*Twist)+Up*.056);
            const FVector End=Root+Blade*.89;
            if (Leader) LongSpur(*Leader,Root,Bend,End);
            else
            {
                const auto Wood=Dye(0x735137);
                Stem(Root,Bend,.54,.33,Wood,Bark,3);
                Stem(Bend,End,.34,.13,Wood*.88f,Bark,3);
            }
            auto& Leaves=Layer[Grove];
            const bool Range=Variant().Yuanxing;
            if (Range)
            {
                if (Leaves.DetailMeshes.IsEmpty())
                {
                    auto& Full=Leaves.DetailMeshes.AddDefaulted_GetRef();
                    Full.ProcVertexBuffer.Reserve(8400*15);
                    Full.ProcIndexBuffer.Reserve(8400*36);
                }
                Swap(Leaves.Section,Leaves.DetailMeshes[0]);
            }
            for (int32 I=0;I<10;++I)
            {
                const double Phase=Phyllotaxis*I+Twist*1.75+Bias;
                const double Ripple=FMath::Sin(Phase*1.43+Bias*2.);
                const double T=.095+.098*I+.017*Ripple;
                const FVector Anchor=T<.5 ? FMath::Lerp(Root,Bend,T*2.) : FMath::Lerp(Bend,End,T*2.-1.);
                const FVector Out=Sideways*FMath::Cos(Phase)+Normal*FMath::Sin(Phase);
                const FVector Dir=(Out+Axis*(.24+.57*T)+Up*(.3*Ripple-.17)).GetSafeNormal();
                const double Size=FMath::Clamp(Blade.Size()*.17+10.+3.1*Ripple,13.,23.);
                const auto Shade=FLinearColor(.74f,float(.91+.19*Ripple),.83f)*
                    float(.61+.38*T+.13*Dir.Z);
                FanLeaf(Anchor,Dir*Size,C*Shade,Ripple,true);
            }
            if (Range) Swap(Leaves.Section,Leaves.DetailMeshes[0]);
        }

        // Six distinct attachment sites on the two segments of a detailed
        // cypress spur. Keep the original 3x3 topology for both wind and LOD.
        void CypressTips(FVector P,FVector Base,FVector End,FVector D,FVector Wing,
                         double W,FLinearColor Tint,double Roll,double Bias)
        {
            const double Length=D.Size();
            const FVector Axis=D.GetSafeNormal();
            const FVector Face=FVector::CrossProduct(Axis,Wing).GetSafeNormal();
            const double Phase=.134*P.X+.079*P.Y+.107*P.Z+Roll*3.7;
            const double Hand=Bias<0. ? -1. : 1.;
            // Low lateral shoots droop, the upper pair follows the light.
            // The penultimate spray cups up behind the narrower leader.
            constexpr double Nodes[]={.63,.94,1.26,1.56,1.81,2.};
            constexpr double Angles[]={1.14,-.96,-.57,.72,-.32,.04};
            constexpr double Pitch[]={-.32,-.17,.095,-.044,.42,.135};
            constexpr double Reach[]={.48,.56,.54,.49,.385,.61};
            constexpr double Breadth[]={.27,.32,.3,.26,.205,.345};
            for (int32 I=0;I<6;++I)
            {
                const double Wave=FMath::Sin(Phase+I*2.19);
                const double Curl=FMath::Cos(.71*Phase-I*1.74);
                const double U=Nodes[I]+(I==5 ? 0. : .068*Curl);
                const FVector Root=U<1. ? FMath::Lerp(P,Base,U) : FMath::Lerp(Base,End,U-1.);
                const double Yaw=Angles[I]*Hand+.18*Wave;
                const FVector Ray=Axis*FMath::Cos(Yaw)+Wing*FMath::Sin(Yaw);
                const FVector Right=Wing*FMath::Cos(Yaw)-Axis*FMath::Sin(Yaw);
                const FVector Tip=(Ray+Face*(Pitch[I]+.16*Curl)+Up*(.15*Wave+.033*I-.103)).GetSafeNormal();
                const double Bank=.64*Curl+.26*Hand*(I%2 ? -1. : 1.);
                const FVector Across=Right*FMath::Cos(Bank)+Face*FMath::Sin(Bank);
                const double Span=Length*Reach[I]*(1.+.18*Wave);
                const double Width=FMath::Min(W,Length)*Breadth[I]*(1.+.21*Curl);
                const float Light=float(.77+.182*U+.145*Tip.Z+.087*Wave);
                // Some tips are new growth, others retain the older blue-green.
                const float Growth=I>=4 ? float(.5+.5*Curl) : 0.f;
                const auto Hue=FLinearColor(.90f+.245f*Growth,.91f+.118f*Growth,1.18f-.26f*Growth);
                ScaleFan(Root,Tip*Span,Across,Width,Tint*Hue*Light,Curl,.78*Wave+.29*Roll,false,true);
            }
        }

        void Fork(FVector P,FVector D,double W,FLinearColor C,double Roll,bool Pine,bool SplitTips,bool GateFan,bool Feather)
        {
            FBatch& Wood=Layer[Bark];
            FBatch& Leaves=Layer[Sprays];
            const double Length=D.Size();
            const FVector X=Side(D).GetSafeNormal();
            const FVector Z=FVector::CrossProduct(D,X).GetSafeNormal();
            const double Bias=FMath::Sin(.12*P.X+.07*P.Y+.047*P.Z+Roll);
            const FVector Base=P+D*.21+Up*(Length*.042);
            const FVector End=P+D*.43+(Up*.083+X*(.048*Bias))*Length;
            const FVector Axis=(End-P).GetSafeNormal();
            const FVector A=FVector::CrossProduct(X,Axis).GetSafeNormal();
            const FVector B=FVector::CrossProduct(Axis,A);
            const auto Brown=Dye(Pine ? 0x71503D : 0x785037);
            const double R=FMath::Clamp(Length*.013,.56,1.54);

            const double Lean=Roll*(Pine ? .72 : .92);
            const FVector Lateral=X*FMath::Cos(Lean)+Z*FMath::Sin(Lean);
            const FVector Top=FVector::CrossProduct(D,Lateral).GetSafeNormal();
            const auto Tint=C*(Pine ? FLinearColor(.75f,.94f,.74f) : FLinearColor(.86f,.84f,.74f));
            // Alpha selects the species. Each face carries a single value.
            const uint8 Species=Pine ? 255 : 0;
            const bool Ginkgo=SplitTips && !Pine && Qiuzhi;
            // A short spur tapers to a bud. Anchor two whorls of separate
            // blades on the wood rather than on the wind-displaced sprays.
            const FVector Bud=End+Length*(Axis*(.354+.088*Bias)+Lateral*(.14*Bias)+Top*.087+Up*(.066+.092*Bias));
            const bool Long=Ginkgo && GateFan && Variant().Xingzhi && FVector::DistSquared(End,Bud)>60.*60.;
            const FLeader Leader={P,Base,R,Brown};
            if (!Long)
            {
                const int32 Start=Wood.Vertex(P,Axis*-1.,B,Brown*.77f,.018,.31);
                const int32 Finish=Wood.Vertex(End,Axis,B,Brown,.018,0.);
                for (int32 I=0;I<3;++I)
                {
                    const double Angle=Turn*I/3.;
                    const FVector N=A*FMath::Cos(Angle)+B*FMath::Sin(Angle);
                    Wood.Vertex(Base+N*R,N,FVector::CrossProduct(Axis,N),Brown,.017*I,.15);
                }
                for (int32 I=0;I<3;++I)
                {
                    const int32 J=Start+2+I,K=Start+2+(I+1)%3;
                    Wood.Tri(Start,K,J);
                    Wood.Tri(Finish,J,K);
                }
            }
            if (Feather)
            {
                CypressTips(P,Base,End,D,Lateral,W,Tint,Roll,Bias);
                return;
            }
            if (Ginkgo)
            {
                if (!Long) Stem(End-Axis*.85,Bud,R*.65,.27,Brown,Bark,3);
                for (int32 LeafId=0;LeafId<6;++LeafId)
                {
                    const double Whorl=LeafId<3 ? .42 : 1.;
                    const double TurnLeaf=LeafId*Phyllotaxis+Roll+Bias;
                    const FVector Out=Lateral*FMath::Cos(TurnLeaf)+Top*FMath::Sin(TurnLeaf);
                    const double Fall=FMath::Sin(3.14*Whorl+TurnLeaf*.73+Bias);
                    const FVector Reach=Axis*(.53+.35*Whorl)+Out*(.94+.24*Bias)+Up*(.27*Fall-.21);
                    const auto Light=FLinearColor(1.07f,.94f+.16f*float(Fall),.66f)*float(.74+.31*Whorl+.12*Out.Z);
                    const double Size=FMath::Clamp(Length*(.186+.041*Fall),15.,26.);
                    const double Curl=GateFan ? FMath::Sin(TurnLeaf*1.7+Fall+Bias) : 0.;
                    const double Scale=GateFan ? .77+.13*Curl : 1.;
                    const auto Veil=GateFan ? FLinearColor(.88f,float(.82+.13*Curl),.93f) : FLinearColor::White;
                    // Stagger existing petioles along the upper span. Keep
                    // the same outer bud, leaf directions and random sequence.
                    constexpr double Nodes[]={.28,.44,.59,.755,.875,.954};
                    const FVector Anchor=Long ? FMath::Lerp(Base,Bud,Nodes[LeafId]) : FMath::Lerp(End,Bud,Whorl);
                    FanLeaf(Anchor,Reach.GetSafeNormal()*(Size*Scale),Tint*Light*Veil,Curl);
                }
            }
            for (int32 J=-1;J<=1;++J)
            {
                const bool Centre=J==0;
                const FVector Origin=Centre ? End : Base;
                FVector Step=Centre ? D*(.69+.055*Bias)+Top*(Length*.103)
                    : D*(.46+.089*J*Bias)+(Lateral*(.34*J)+Top*(.054-.14*J*Roll))*Length;
                if (Shuying && Pine)
                {
                    // Alternate drooping and rising fan tips without consuming
                    // random numbers belonging to the next tree or garden bed.
                    Step+=Up*(Length*(Centre ? .13*Bias : .16*J*Bias-.068))+
                        Lateral*(Length*.084*Bias);
                }
                const FVector Dir=Step.GetSafeNormal();
                const FVector Sweep=Centre ? Lateral : Lateral+Top*(.83*J+.24*Bias);
                const FVector Span=(Sweep-Dir*FVector::DotProduct(Dir,Sweep)).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(Dir,Span).GetSafeNormal();
                const double Width=FMath::Min(.88*Length,W)*(Centre ? .73 : .63+.052*J);
                const float Light=float((Centre ? 1.05 : .85+.1*Bias*J)*(1.+.13*Dir.Z));
                if (Qiuzhi && !Pine)
                {
                    const double Windward=FMath::Sin(.076*P.X-.052*P.Z+J*2.31+Roll);
                    const double Twist=.83*Windward+.42*Roll;
                    const FVector Drift=Length*(Up*(.132*Windward-.054)+Span*(.092*Bias));
                    const auto Season=FLinearColor(1.f,.89f+.18f*float(Windward),.72f);
                    if (Ginkgo)
                    {
                        // The split side clusters leave the old spur just above its
                        // shoulder. The terminal fan follows the new shoot outwards.
                        const FVector StartLeaf=Centre ? Bud : Base;
                        const FVector Blade=Centre ? Step*(.49+.057*Bias)+Drift*.62 :
                            Step*(.87+.078*Windward)+Drift+Top*(Length*.116*J);
                        const double Breadth=Centre ? .49+.058*Windward : .61+.081*Bias*J;
                        const FVector Wing=Span+Face*(.52*J+.31*Windward);
                        const auto Hue=FLinearColor(1.04f,1.09f,.87f)*float(.94+.14*Windward);
                        if (GateFan && Variant().Xingye)
                            FanShoot(StartLeaf,Blade,Wing,Tint*Season*Light*Hue,Bias,Twist,
                                     Long && Centre ? &Leader : nullptr);
                        else ScaleFan(StartLeaf,Blade,Wing,Width*Breadth,Tint*Season*Light*Hue,Bias,Twist,true);
                        continue;
                    }
                    ScaleFan(Origin,Step+Drift,Span,Width*(.91+.09*Windward),
                        Tint*Season*Light,Bias,Twist,true);
                    continue;
                }
                if (Cuiyu && Pine)
                {
                    const double Wave=FMath::Sin(.071*P.X-.18*P.Z+J*1.97+.13*P.Y);
                    const double Twist=.65*Wave+.35*Roll;
                    const double Reach=.96+.085*Wave;
                    if (SplitTips)
                    {
                        // Split each broad fan at the woody joints. The two side
                        // shoots leave the end ring at different elevations, not
                        // the wind-displaced middle row of a neighbouring fan.
                        const double Phase=FMath::Sin(.21*End.X+.37*End.Z+.16*End.Y);
                        const double Lift=Centre ? .07+.11*Wave : .14*Wave-.075;
                        const FVector AxisTip=Step*Reach+Length*(Up*Lift+Span*(.065*Phase));
                        const FVector Wing=Span+Face*(.34*Phase+.29*J);
                        const float Value=float(.89+.15*Wave+.12*AxisTip.GetSafeNormal().Z);
                        const auto Mature=Tint*FLinearColor(.82f,.94f,.91f)*Light;
                        ScaleFan(Origin,AxisTip,Wing,Width*(.56+.067*Bias),Mature*Value,Wave,Twist);
                        if (!Centre) continue;
                        const FVector TopTip=Length*(Dir*.34+Face*(.26+.081*Bias)-Span*(.14*Phase)+Up*.12);
                        ScaleFan(End,TopTip,Span*.62+Face,Width*.315,
                            Mature*FLinearColor(1.35f,1.19f,.72f),-Wave,-Twist);
                        for (const double Sign:{-1.,1.})
                        {
                            const double Slope=Sign*(.18+.13*Phase)-.07+.08*Wave;
                            const FVector Offshoot=Length*(Dir*(.372+.09*Sign*Bias)+
                                Span*(Sign*.282)+Face*Slope+Up*(.054*Bias-.043));
                            const FVector Across=Span*.49+Face*(Sign*.87+Roll*.26);
                            const auto NewGrowth=Sign*Phase>0. ?
                                FLinearColor(1.22f,1.14f,.78f) : FLinearColor(.72f,.83f,.89f);
                            ScaleFan(End,Offshoot,Across,Width*(.325+.055*Sign*Wave),
                                Mature*NewGrowth*Value,Sign*Phase,Sign*.82*Twist);
                        }
                        continue;
                    }
                    ScaleFan(Origin,Step*Reach,Span,Width*(.92+.07*Bias),Tint*Light,Bias,Twist);
                    if (Centre)
                    {
                        // An independent short shoot leaves the same woody end,
                        // crossing the main fan out of plane towards the sky.
                        const double Sign=Wave<0. ? -1. : 1.;
                        const FVector Spur=Length*(Dir*.31+Face*(.224+.055*Bias)+
                            Span*(.134*Sign)+Up*.062);
                        ScaleFan(End,Spur,Span*.58+Face*Sign,Width*.49,
                            Tint*FLinearColor(1.09f,1.05f,.86f)*Light,-Wave,-Twist);
                    }
                    continue;
                }
                const int32 StartLeaf=Leaves.Section.ProcVertexBuffer.Num();
                for (int32 Row=0;Row<2;++Row)
                {
                    const FVector Spine=Row ? Origin+Step : Origin;
                    const FVector Wing=(Span+Face*(Row ? .35*Bias+.11*J : -.19*Bias)).GetSafeNormal();
                    const FVector N=FVector::CrossProduct(Dir,Wing).GetSafeNormal();
                    for (int32 Col=-1;Col<=1;++Col)
                    {
                        const bool Fluted=Shuying && Pine;
                        const double Breadth=Fluted ? (Row ? .44+.055*Bias : .285) : (Row ? .53 : .34);
                        const double Curl=Fluted ? .15+.068*Col*Bias : .122;
                        const FVector Pos=Spine+(Wing*(Col*Breadth)+N*(FMath::Abs(Col)*Curl))*Width
                            -Step*(Fluted && Row && Col ? .22-.08*Col*Bias : 0.);
                        const FVector Normal=(N*.76-Wing*(Col*.38)+Up*.51+Dir*(Row ? .14 : -.09)).GetSafeNormal();
                        const FVector Tangent=(Wing-Normal*FVector::DotProduct(Wing,Normal)).GetSafeNormal();
                        const auto DyeLeaf=Tint*(Light*float((Row ? 1.27 : .51)+.064*Col));
                        Leaves.Vertex(Pos,Normal,Tangent,DyeLeaf,.5+.5*Col,1.-Row,Species);
                    }
                }
                for (int32 V=StartLeaf;V<StartLeaf+2;++V)
                    Leaves.Quad(V,V+3,V+4,V+1);
            }
        }

        // Masked needles sit on arched twigs; off-axis lateral shoots keep
        // the crowns full from the side and from below the boughs.
        void Twig(FVector P,FVector D,double W,FLinearColor C,double Roll,bool Pine)
        {
            FBatch& Out=Layer[Sprays];
            const FVector S=Side(D).GetSafeNormal();
            const FVector N=FVector::CrossProduct(D,S).GetSafeNormal();
            const FVector X=S*FMath::Cos(Roll)+N*FMath::Sin(Roll);
            const FVector Y=FVector::CrossProduct(D,X).GetSafeNormal();
            const double Length=D.Size();
            const FVector Bow=(Up*.132+S*(Roll*.056))*Length;
            const FVector Knee=P+D*.46+Bow;
            const auto Shade=C*(Pine ? FLinearColor(.78f,.97f,.76f) : FLinearColor(.78f,.83f,.79f));
            const int32 K=Out.Section.ProcVertexBuffer.Num();
            for (int32 I=0;I<3;++I)
            {
                const FVector Q=I==0 ? P : I==1 ? Knee : P+D;
                const FVector A=D+Bow*(4.*(1-I));
                for (int32 J=-1;J<=1;++J)
                {
                    const FVector V=Q+(X*(J*(I==1 ? .46 : .34))+Y*(J ? .074 : -.08))*W;
                    const FVector Normal=(FVector::CrossProduct(A,X).GetSafeNormal()-X*(J*.35)+Up*.44).GetSafeNormal();
                    Out.Vertex(V,Normal,TangentFor(Normal),Shade*float(.52+.3*I+.05*J),(1.+J)*.5,1.-.5*I);
                }
            }
            for (int32 I=0;I<2;++I)
                for (int32 J=K+3*I;J<K+3*I+2;++J) Out.Quad(J,J+3,J+4,J+1);
            // A second, shorter spray forks out of the same woody tip.
            const double Sign=Roll>0. ? -1. : 1.;
            const FVector V=Knee+(D*.37+Y*(Sign*Length*.44)+X*(.18*Length));
            const FVector L=V-Knee;
            const FVector Wing=(Y+X*(.35*Sign)).GetSafeNormal();
            const FVector Normal=(FVector::CrossProduct(L,Wing).GetSafeNormal()+Up*.32).GetSafeNormal();
            const FVector Tangent=TangentFor(Normal);
            const int32 B=Out.Vertex(Knee-Wing*(W*.23),Normal,Tangent,Shade*.62f,0,1);
            Out.Vertex(Knee+Wing*(W*.23),Normal,Tangent,Shade*.72f,1,1);
            Out.Vertex(V+Wing*(W*.21),Normal,Tangent,Shade*1.16f,1,0);
            Out.Vertex(V-Wing*(W*.21),Normal,Tangent,Shade*1.23f,0,0);
            Out.Quad(B,B+3,B+2,B+1);
            // Outer shoots have actual volume even where the mask becomes edge-on.
            const auto TipTint=Pine ? Dye(0x749554) : Dye(0xE2A039);
            const FVector Spur=(D*.124+Y*(Length*.099*Sign));
            Leaf(Knee+L*.67,Spur,Length*.032,Length*.015,TipTint,Grove);
        }

        // Broken hummocks merge with the root flare and break up the stone
        // perimeter. The lower fan of blades leans out into the open soil.
        void GrassPair(FVector Root,FVector Aim,double Width,double Arch,FLinearColor Tint)
        {
            const FVector S=Side(Aim).GetSafeNormal();
            const double Curl=FMath::Sin(Root.X*.81+Root.Y*.69+Aim.X*.33);
            for (double Hand:{-1.,1.})
            {
                const double Reach=.87+.13*Hand*Curl;
                const FVector Tip=Aim*Reach+S*(Hand*Width*(1.85+.68*Curl))
                    +Up*(Width*Hand*Curl);
                Arc(Root+S*(Hand*Width*.27),Tip,Width*(.406+.074*Hand*Curl),
                    Arch*Reach,Tint*float(.87+.21*Hand*Curl),Ground,8);
            }
        }

        void Understory(FVector P,double R,double Angle,bool Fine=false,bool Joints=false)
        {
            for (int32 I=0;I<8;++I)
            {
                const double A=Angle+Phyllotaxis*I+.38*FMath::Sin(I*1.78);
                const FVector D=Rad(A);
                const double Radius=R*(.62+.22*FMath::Cos(I*4.13));
                const FVector Q=Joints ? GateJoint(P+D*Radius) : P+D*Radius;
                const double H=R*(.19+.08*FMath::Sin(I*1.31));
                const auto Tint=Dye(I%3==0 ? 0x7C903F : I%3==1 ? 0x477344 : 0x608941);
                for (int32 J=0;J<5;++J)
                {
                    const double Spread=J*.25;
                    const FVector Along=Rad(A+Phyllotaxis*J);
                    const FVector End=(Along*(.47+.53*Spread)+Up*(1.19-.62*Spread))*H;
                    const FVector Root=Q+Along*(H*.08)-Up;
                    const auto Shade=Tint*float(.83+.17*Spread);
                    if (Fine) GrassPair(Root,End,H*.078,H*.27,Shade);
                    else Arc(Root,End,H*.078,H*.27,Shade,Ground,4);
                }
            }
        }

        // A narrow seed head with amber bracts tapering toward the top.
        void Catkin(FVector P,FVector D,double Height)
        {
            const FVector Axis=(Up+D*.32).GetSafeNormal();
            const double Length=Height*.203;
            const auto Warm=Dye(0x91613D);
            Stem(P,P+Axis*Length,1.1,.59,Warm,Ground,5);
            for (int32 I=0;I<8;++I)
            {
                const double T=I/8.;
                const FVector Along=Rad(Phyllotaxis*I);
                const FVector Q=P+Axis*(Length*T);
                Leaf(Q,Axis*(Length*.277)+Along*(1.93-.87*T),.78,.23,
                     Dye(I%2 ? 0xB7824F : 0xD9AE6E),Ground,false);
            }
        }

        // Open notch, radiating veins and a turned lip on the small pools.
        void Pad(FVector P,double R,int32 J,FLinearColor C)
        {
            auto& Out=Layer[Ground];
            const int32 Center=Out.Vertex(P,Up,C*.57f);
            constexpr int32 Steps=20;
            double Tint=1.;
            for (int32 I=0;I<=Steps;++I)
            {
                // Retain eleven draws per leaf for the next planting cluster.
                if (I%2==0) Tint=Pick(.82,1.13);
                const double A=(Turn-.49)*I/Steps+J;
                const FVector D=Rad(A);
                const double Wave=FMath::Sin(3.*A+J)+.42*FMath::Cos(5.*A);
                const double Radius=R*(1.+.026*Wave);
                const FVector N=(Up-D*(.29+.11*Wave)).GetSafeNormal();
                const auto Vein=C*float(Tint)*(I%2 ? .8f : 1.23f);
                const int32 K=Out.Vertex(P+D*(Radius*.63)+Up*(.93+.44*Wave),Up,Vein);
                Out.Vertex(P+D*Radius+Up*(2.14+1.26*Wave),N,C*float(Tint));
                if (I)
                {
                    Out.Tri(Center,K-2,K);
                    Out.Quad(K-2,K-1,K+1,K);
                }
            }
        }

        // A folded lance with a darker root and a highlight along its central vein.
        void Leaf(FVector P,FVector D,double HalfWidth,double Arch,FLinearColor C,ELayer LayerId=Ground,bool Flutter=true)
        {
            if (Qingbo)
            {
                Blade(P,D,HalfWidth,Arch,C,LayerId,Flutter);
                return;
            }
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
            const bool Still=Qingbo && LayerId!=Bark;
            for (int32 I=0;I<=N;++I)
            {
                const double U=double(I)/N;
                const FVector V=A*FMath::Cos(U*Turn)+B*FMath::Sin(U*Turn);
                const FVector Tangent=TangentFor(V);
                const int32 K=Out.Vertex(P+V*R0,V,Tangent,C*.7f,Still ? -1. : U*Width,Still ? -1. : Length);
                Out.Vertex(Q+V*R1,V,Tangent,C,Still ? -1. : U*Width,Still ? -1. : 0.);
                if (I) Out.Quad(K-2,K,K+1,K-1);
            }
        }

        // Folded, two-sided cypress sprays. The material's mask is rooted at UV v=1.
        void Spray(FVector P,FVector D,double W,FLinearColor C,bool Pine,bool SplitTips,bool GateFan=false,bool Feather=false)
        {
            FBatch& Out=Layer[Sprays];
            const FVector S=Side(D).GetSafeNormal();
            const FVector N=FVector::CrossProduct(D,S).GetSafeNormal();
            const double Roll=Pick(-1.18,1.18);
            if (Linting)
            {
                Fork(P,D,W,C,Roll,Pine,SplitTips,GateFan,Feather);
                return;
            }
            if (Qingbo)
            {
                Twig(P,D,W,C,Roll,Pine);
                return;
            }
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

        // Sample both triangles of each verge sector where they cross the
        // paving. Broken moss cushions thin out to isolated flecks of grit.
        void VergeSeam(FVector P,int32 Start,int32 N,bool Rim=false)
        {
            auto& Out=Layer[Ground];
            // The long stage beds have their own geometry budget.
            if (!Rim) ++Out.Seams;
            const auto& V=Layer[Grove].Section.ProcVertexBuffer;
            FRandomStream Local(127*int32(P.X)+int32(P.Y));
            auto Cross=[&](int32 A,int32 B)
            {
                const FVector L=V[A].Position,R=V[B].Position;
                return FMath::Lerp(L,R,L.Z/(L.Z-R.Z));
            };
            for (int32 I=0;I<N;++I)
            {
                const int32 A=Start+I,B=Start+(I+1)%N;
                const FVector Edge[]={Cross(A,A+N),Cross(A,B+N),Cross(B,B+N)};
                const double Growth=.5+.5*FMath::Sin(P.X*.13+P.Y*.15+I*1.84);
                const int32 Count=Rim ? 12 : 5;
                if (Rim) Out.StageGrains+=Count;
                for (int32 K=0;K<Count;++K)
                {
                    const double T=(K+.22+.56*Local.FRand())*(2./Count);
                    const FVector Q=FMath::Lerp(Edge[int32(T)],Edge[int32(T)+1],T-int32(T));
                    const FVector D=(Q-P).GetSafeNormal2D(),S=Side(D);
                    // Ground the stepped edge in an irregular band of moss
                    // and grains. Keep their phase independent from the shrubs.
                    const double R=(.62+3.8*Growth)*(.38+.9*Local.FRand())*
                        (Rim ? 1.55+.81*FMath::Sin(2.14*K+I) : 1.);
                    const double H=.25+R*(.16+.29*Local.FRand());
                    const FVector O=Q+D*(K==3 ? R+Local.FRand()*3. : (Local.FRand()-.37)*R);
                    const auto Shade=Dye(K==3 ? 0x655337 : Growth>.34 ? 0x647133 : 0x494331)*float(.62+.63*Local.FRand());
                    const int32 Hub=Out.Vertex(O+Up*H,Up,TangentFor(Up),Shade,-3.,-3.);
                    constexpr int32 Segments=6;
                    for (int32 J=0;J<Segments;++J)
                    {
                        const double A0=Turn*J/Segments;
                        const FVector X=S*FMath::Sin(A0)+D*(.71*FMath::Cos(A0));
                        const FVector Normal=(Up+X*.78).GetSafeNormal();
                        Out.Vertex(O+X*(R*(.78+.56*Local.FRand()))-Up*.29,Normal,TangentFor(Normal),Shade*.47f,-3.,-3.);
                    }
                    for (int32 J=0;J<Segments;++J) Out.Tri(Hub,Hub+1+J,Hub+1+(J+1)%Segments);
                }
            }
        }

        // Rough, bedded stone and mossy soil. The first ring is sunk to avoid floating rims.
        void Stone(FVector P,double R,double Ratio,double H,bool Moss=false,bool Seam=false,double Bank=0.)
        {
            FBatch& Out=Layer[Grove];
            TGuardValue<double> StoneUV(Out.StillUV,Quanting ? (Moss ? -3. : -2.) : Out.StillUV);
            const int32 N=Moss ? 11 : 7;
            if (Qingbo && Moss) H*=.59;
            const double A=Pick(0,Turn);
            const FLinearColor C=Dye(Moss ? 0x465133 : (Pick(0,1)<.48 ? 0x817B6B : 0x69716A))*float(Pick(.74,1.14));
            const FVector X=Rad(Bank==0. ? A : -.32*Bank),Y=Side(X);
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
                    auto Tint=C*float((.35+.31*Ring)*Pick(.91,1.1));
                    if (Qingbo)
                    {
                        const float Patch=float(.5+.5*FMath::Cos(3.*B+A)*FMath::Sin(2.*B+.6*Ring));
                        const auto DyeShift=Moss ? FLinearColor(.94f,1.32f,.78f) : FLinearColor(.59f,.78f,.56f);
                        Tint=Tint*(1.f-Patch)+(Tint*DyeShift)*Patch;
                    }
                    Out.Vertex(Point,Normal,Tint);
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
            if (Qiye && Seam) VergeSeam(P,Start,N);
            if (Bank!=0. && Variant().Shuyuan) VergeSeam(P,Start,N,true);
        }

        // A folded blade casts a thin shadow even when viewed along the edge.
        // Keep the same root, wind mask and seeded silhouette as the bank grass.
        template<bool Close=false>
        void RushBlade(FVector P,FVector D,double W,double Arch,FLinearColor C,double Fold,int32 Rows,bool Sheath=false,double Ageing=0.)
        {
            FBatch& Out=Layer[Ground];
            const FVector L=Side(D).GetSafeNormal();
            const FVector Bend=Up*Arch+L*(W*Fold*1.22);
            // Along the open north bank, older leaves curl down at the end.
            // Keep the first quarter of the blade and its wind anchor in place.
            const FVector Curl=(L*(2.6*Fold)-Up*3.5)*(Ageing*W);
            auto Tone=[&](double T)
            {
                if (Ageing==0.) return C;
                const double Dry=FMath::SmoothStep(.94-.56*Ageing,1.,T);
                const float Straw=float(Dry*Ageing);
                return C*(1.f-Straw)+Dye(0xD7A458)*Straw;
            };
            int32 Prev=0;
            for (int32 I=0;I<Rows;++I)
            {
                // Spend more rows at the turning point of the drooping outer leaves.
                const double Spline=double(I)/Rows;
                const double T=Spline+.46*Spline*(1.-Spline);
                const double ArcT=FMath::Max(0.,(T-.25)/.75);
                const FVector Mid=P+D*T+Bend*(4.*T*(1.-T)*(.7+.6*T))+Curl*(ArcT*ArcT*ArcT);
                const FVector A=D+Bend*(2.8-.8*T-7.2*T*T)+Curl*(4.*ArcT*ArcT);
                const FVector N=FVector::CrossProduct(A,L).GetSafeNormal();
                // Follow the local bend rather than shearing the cross-section.
                // Alternate which edge catches the sky along the blade.
                const double Twist=Close ? Fold*(1.57*T-.57+.34*FMath::Sin(6.*T+Fold)) : Fold*(1.32*T-.49);
                const FVector Across=Close ? FVector::CrossProduct(N,A).GetSafeNormal() : L;
                const FVector X=(Across+N*Twist).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(A,X).GetSafeNormal();
                const double Width=W*(1.-T)*(.67+1.39*T)*(Close ? .91+.08*FMath::Sin(7.*T+2.*Fold) : 1.);
                const double Roll=(Sheath ? .88 : .61)*(1.-T)+.21;
                const auto Shade=Tone(T)*float(.55+.63*T);
                const int32 Row=Out.Section.ProcVertexBuffer.Num();
                for (int32 J=-2;J<=2;++J)
                {
                    const bool Rim=FMath::Abs(J)==2;
                    const double S=J*.5;
                    const double RimHeight=Close ? Roll*(.86+.27*S*Fold) : Roll;
                    const double Ridge=J==0 ? (Close ? .25+.18*(1.-T) : .39) : Rim ? RimHeight : .04;
                    const double Slope=Rim ? 1.7*RimHeight : -.22;
                    const FVector Normal=(Face-X*(S*Slope)).GetSafeNormal();
                    const FVector Tangent=(X+Face*(S*Slope)).GetSafeNormal();
                    auto Tint=Shade;
                    if constexpr (Close)
                    {
                        if (Rim) Tint*=FLinearColor(1.18f,1.15f,.89f);
                        else if (J==0) Tint*=FLinearColor(1.11f,1.14f,.97f);
                        else Tint*=float(.86+.10*S*Fold);
                    }
                    else if (Rim) Tint*=FLinearColor(1.36f,1.13f,.84f);
                    Out.Vertex(Mid+(X*S+Face*Ridge)*Width,Normal,Tangent,Tint,2.5+.5*S,1.-T);
                }
                if (I) for (int32 J=0;J<4;++J) Out.Quad(Prev+J,Row+J,Row+J+1,Prev+J+1);
                Prev=Row;
            }
            const FVector TipNormal=FVector::CrossProduct(D-Bend*5.2+Curl*4.,L).GetSafeNormal();
            const int32 Tip=Out.Vertex(P+D+Curl,TipNormal,L,Tone(1.)*(Close ? 1.06f : 1.19f),2.5,0.);
            for (int32 J=0;J<4;++J) Out.Tri(Prev+J,Tip,Prev+J+1);
        }

        // Closed rings share a seam and identical wind weights at the collar.
        template<bool Close=false,bool Sheathed=false>
        void ReedHead(FVector P,FVector Tip,FVector D,double Size,bool Faded=false)
        {
            FBatch& Out=Layer[Ground];
            ++Out.Heads;
            const FVector Axis=(Tip-P).GetSafeNormal();
            const FVector X=Side(D),Y=FVector::CrossProduct(Axis,X);
            const double Length=Size*(Close ? .183+.023*D.Y : .19);
            const double Width=FMath::Clamp(Size*.022,1.12,1.83)*(Close ? .91+.064*D.X : 1.);
            constexpr int32 Sides=Close ? 12 : 8;
            int32 Prev=INDEX_NONE;
            auto Ring=[&](FVector Centre,double R,double Slope,double V,FLinearColor C,bool Head)
            {
                const int32 Row=Out.Section.ProcVertexBuffer.Num();
                for (int32 J=0;J<=Sides;++J)
                {
                    const double T=double(J)/Sides;
                    const FVector Radial=X*FMath::Cos(T*Turn)+Y*FMath::Sin(T*Turn);
                    const FVector Normal=(Radial+Axis*Slope).GetSafeNormal();
                    float Fleck=float(1.+.14*FMath::Sin(T*Turn*3.+V*57.));
                    double Radius=R;
                    if constexpr (Close)
                    {
                        if (Head && V<.15)
                        {
                            // Vary relief and tint together. Integer angular
                            // frequencies meet on both sides of the UV seam.
                            const double Tufts=FMath::Sin(T*Turn*5.+V*139.+D.X*7.)*
                                FMath::Cos(T*Turn*2.-V*206.+D.Y*4.);
                            Radius*=1.+.084*Tufts;
                            Fleck*=float(.89+.37*Tufts);
                        }
                    }
                    Out.Vertex(Centre+Radial*Radius,Normal,FVector::CrossProduct(Axis,Radial),
                        C*Fleck,(Head ? 6. : 4.)+T,V);
                }
                if (Prev!=INDEX_NONE)
                    for (int32 J=0;J<Sides;++J) Out.Quad(Prev+J,Prev+J+1,Row+J+1,Row+J);
                Prev=Row;
            };
            // The thin culm disappears against the flagstones at pond distance.
            // Carry the green sheath into the collar on both detail levels.
            const double Neck=Sheathed ? FMath::Min(.91,Width*.65) : .42;
            for (int32 I=0;I<=5;++I)
            {
                const double T=I*.2;
                FVector Centre=I==5 ? Tip : P+(Tip-P)*T;
                if constexpr (Close)
                    Centre+=X*(Size*.028*D.Y*(16.*T*T*(1.-T)*(1.-T)));
                if constexpr (Sheathed)
                {
                    Centre+=X*(Size*.019*D.Y*4.*T*(1.-T));
                    const auto Paint=Dye(Faded ? 0xB0934B : 0x9FA842);
                    Ring(Centre,Neck+.64*(1.-T),.006,1.-.85*T,Paint*float(.54+.64*T),false);
                }
                else Ring(Centre,.68-.26*T,0.,1.-.85*T,Dye(Close ? 0x899853 : 0x969559)*float(.47+.65*T),false);
            }
            const auto Husk=Dye(Close ? (D.X>.54 ? 0x89522E : 0x683923) : Faded ? 0xA86B36 : 0x794123);
            Prev=INDEX_NONE;
            Ring(Tip,Neck,-1.,.15,Husk,true);
            Ring(Tip+Axis*.52,Width*.81,-.76,.144,Husk,true);
            for (int32 I=1;I<=(Close ? 10 : 6);++I)
            {
                const double T=I*(Close ? .09 : .147);
                Ring(Tip+Axis*(T*Length),Width*(1.01+.059*FMath::Sin(9.*T)),0.,.15*(1.-T),
                    Husk*float(.86+.39*T),true);
            }
            Ring(Tip+Axis*Length,Width*.59,.91,.012,Dye(0x976039),true);
            Ring(Tip+Axis*(Length+.41),.19,1.3,.008,Dye(0xBA8749),true);
            const int32 End=Out.Vertex(Tip+Axis*(Length+2.6),Axis,X,Dye(0xD4AE65),6.5,0.);
            for (int32 J=0;J<Sides;++J) Out.Tri(Prev+J,Prev+J+1,End);
            // Small raised seed clusters share the head's wind field. Sink
            // all three feet below the husk and keep the exposed tips short.
            if constexpr (Close)
            {
                for (int32 I=0;I<36;++I)
                {
                    const double Az=Phyllotaxis*I+2.4*D.Y;
                    const double Height=.108+.78*(I+.5)/36.;
                    const double Lift=.5+.5*FMath::Sin(3.7*Az+2.8*D.X);
                    const FVector Ray=X*FMath::Cos(Az)+Y*FMath::Sin(Az);
                    const FVector Across=FVector::CrossProduct(Axis,Ray);
                    const FVector Hub=Tip+Axis*(Height*Length);
                    const FVector Base=Hub+Ray*(Width*.78);
                    const FVector Peak=Hub+Ray*(Width*(1.10+.102*Lift))+Axis*(.19+.26*Lift);
                    const FVector N=(Ray+Axis*.23).GetSafeNormal();
                    const double U=6.49+.28*FMath::Sin(Az), V=.15*(1.-Height);
                    const auto Down=Husk*float(.96+.61*Lift);
                    const int32 K=Out.Vertex(Base-Across*(.26*Width)-Axis*.41,N,Across,Husk,U-.05,V+.005);
                    Out.Vertex(Base+Across*(.26*Width)-Axis*.41,N,Across,Husk,U+.05,V+.005);
                    Out.Vertex(Base+Axis*.64,N,Across,Husk,U,V-.006);
                    Out.Vertex(Peak,N,Across,Down,U,V-.003);
                    Out.Tri(K,K+1,K+3);
                    Out.Tri(K+1,K+2,K+3);
                    Out.Tri(K+2,K,K+3);
                }
            }
        }

        // Fountain grass near paving, rushes along the wet side of a rim.
        template<bool Close=false>
        void Tuft(FVector P,double Size,bool Wet=false,bool Fine=false,bool Apron=false,double BankSide=0.,double PoolSide=0.,bool Joint=false)
        {
            const double Angle=Pick(0,Turn);
            if (Puying && Wet)
            {
                ++Layer[Ground].Rushes;
                for (int32 J=0;J<4;++J)
                {
                    const FVector D=Rad(Angle+J*Phyllotaxis);
                    RushBlade<Close>(P+D*(Size*.027)-Up*3.,(D*(.073+.043*J)+Up*(.39-.092*J))*Size,
                        Size*.029,Size*.067,Dye(J<2 ? 0x91924D : 0xB4874C),FMath::Sin(Angle+J),Close ? 6 : 5,true);
                }
            }
            const FLinearColor C=Dye(Wet ? 0x769352 : (Pick(0,1)<.55 ? 0x70874C : 0x4B713F));
            for (int32 I=0;I<11;++I)
            {
                const double Az=I*Phyllotaxis+Angle+Pick(-.27,.27);
                const FVector D=Rad(Az);
                const double T=I/10.;
                const FVector Foot=P+D*((.04+.17*T)*Size)-Up*3.5;
                const FVector Tip=Foot+(D*((.16+.68*T)*Pick(.7,1.03))+Up*((1.1-.88*T)*Pick(.66,1.06)))*Size;
                const double W=Size*Pick(.032,.068);
                const auto Tint=C*float(Pick(.6,1.38));
                if (Qingbo)
                {
                    const double Reach=Size*(.036+.19*T);
                    const FVector Lean=Side(D)*(Size*.043*FMath::Cos(Angle+I*1.35));
                    if (Linting)
                    {
                        // Basal shoots share a sheath and bend out of it in pairs.
                        // Use the tuft phase, without consuming the next plant's seed.
                        const double Fold=FMath::Sin(Angle*3.3+I*2.61);
                        const FVector Fan=Rad(Angle+.63*Fold);
                        const FVector Root=P+(Foot-P)*.61-Up*1.32;
                        const FVector Drift=Fan*(Size*(.082+.064*Fold))+
                            Up*(Size*(.115*Fold-.055*T)) + Side(D)*(W*Fold);
                        const bool Dry=I>6 && Fold<-.36;
                        const auto Colour=Tint*(Dry ? FLinearColor(1.43f,.88f,.64f) :
                            FLinearColor(.84f,.94f,.83f));
                        if (BankSide!=0.)
                        {
                            // Packed against the 3.5 cm lip. Keep the inner sheaths upright,
                            // roll the older blades away from it and let them fall to paving.
                            const FVector Base=P+D*(Size*(.024+.047*T))+Up*.21;
                            FVector Aim=Tip+Lean+Drift-Base+Up*(3.5+Size*.13);
                            if (Aim.X*BankSide<0.) Aim.X*=.28;
                            Aim.Z=FMath::Max(Aim.Z,1.1);
                            const auto BladeHue=Dry ? Dye(0xA08B53) : Colour*1.22f;
                            if (Variant().Qucao)
                            {
                                // Reuse the parent tuft's samples. No change to later plant positions.
                                const double Phase=Az+.43*I+Angle;
                                const double Wave=FMath::Sin(Phase);
                                const FVector Along(0,BankSide,0);
                                FVector End=Aim+Along*(Size*(.22*Fold+.09*Wave));
                                End.Z=FMath::Max(1.,Aim.Z*(.97-.49*T+.12*Wave));
                                if (End.SizeSquared2D()<.25) End+=Along;
                                double Rise=Size*(.12+.41*T+.065*Wave);
                                const bool Keeled=Variant().Yeshao;
                                auto Hue=BladeHue;
                                double Breadth=W*(.50+.08*Fold);
                                if (Variant().Yingqu && FMath::Abs(P.X+26400.)<190.)
                                {
                                    // Young upright blades and broader overhanging outer
                                    // leaves share a folded spine and the original wind mask.
                                    const double BankLean=FMath::Sin(P.Y*.041+BankSide*1.43);
                                    const double Outer=FMath::SmoothStep(.36,.92,T);
                                    End.X-=BankSide*Size*Outer*(.46+.25*Wave);
                                    End.Y+=Size*BankLean*(.12+.46*T);
                                    End.Z*=1.30+.24*BankLean-.76*Outer;
                                    Rise*=1.17+.26*Wave;
                                    Breadth*=1.29+.47*Outer;
                                    Hue*=Dry ? FLinearColor(1.12f,.94f,.77f) :
                                        FLinearColor(.82f+.25f*float(T),1.02f,.84f);
                                }
                                BankBlade(Base,End,Breadth,Rise,Phase,Hue,
                                    Keeled && I<5 ? BankInner : BankOuter);
                                if (I>=2 && I<=7)
                                {
                                    const double Sign=I%2 ? -1. : 1.;
                                    const FVector Heel=P+Along*(Sign*Size*(.13+.053*Fold));
                                    const FVector AimOut=Along*(Sign*(.27+.34*T+.15*Fold))+
                                        FVector(BankSide*(.22+.19*Wave),0,.16+.22*(1.-T)+.08*Fold);
                                    BankBlade(Heel,AimOut*Size,W*.34,Size*(.34+.16*Fold),Phase+1.62,
                                        Colour*FLinearColor(1.45f,1.33f,1.05f),Keeled ? BankLateral : 10);
                                }
                                continue;
                            }
                            Sedge(Base,Aim,W*(.68+.16*T),Reach*(1.14+.25*Fold),BladeHue,
                                I<3 ? 4 : (I<5 ? 6 : 8),true);
                        }
                        else if (Apron)
                        {
                            // Start in the shallow moss instead of burying the
                            // lower half. Bend away from the raised stone edge.
                            const FVector Base=P+D*(Size*(.036+.085*T))+Up*.31;
                            FVector Aim=Tip+Lean+Drift-Base+Up*(Size*.17);
                            if (Aim.Y*P.Y<0.) Aim.Y*=.28;
                            // Older tips can droop onto the slab but shouldn't pass through it.
                            Aim.Z=FMath::Max(Aim.Z,.43);
                            Sedge(Base,Aim,W*.96,Reach*(1.32+.26*Fold),Colour*1.14f,8,true);
                        }
                        else if (PoolSide!=0.)
                        {
                            // The two margins face the same coping. Young rushes stand
                            // inside the sheath, older ones spread and sag over water.
                            const double Outer=FMath::SmoothStep(.34,.92,T);
                            FVector Aim=Tip-Root+Lean+Drift;
                            Aim.X+=Size*(.12+.18*Outer)*Fold;
                            Aim.Y-=PoolSide*Size*(.09+.27*Outer);
                            if (Aim.Y*PoolSide>0.) Aim.Y*=.44;
                            Aim.Z=FMath::Max(3.,Aim.Z*(1.19-.63*Outer)+Size*.09);
                            const auto Hue=Colour*FLinearColor(.83f+.28f*float(Outer),1.02f,.91f);
                            RushBlade<true>(Root,Aim,W*(.78+.23*Outer),Reach*(1.24+.32*Fold),
                                Hue,Fold,I<4 ? 6 : I<7 ? 9 : 12,false,Outer*(Dry ? .87 : .26));
                        }
                        else if (Joint)
                        {
                            // Fan the fine inner blades upward. Older leaves arch
                            // across the paving only after clearing the stone lid.
                            const FVector Stem=P+FVector(.12*Fold,D.Y*Size*(.07+.14*T),0.);
                            FVector Aim=Tip-Root+Lean+Drift;
                            Aim.X*=.84;
                            Aim.Y+=Size*.11*Fold;
                            Aim.Z=FMath::Max(1.4,Aim.Z*(1.-.55*T));
                            Arc<true>(Stem,Aim,W*.74,Reach*(1.27+.34*Fold),Colour,Ground,5);
                        }
                        else if constexpr (Close)
                        {
                            const double Age=I<6 ? 0. : (Dry ? .83 : .26+.17*Fold);
                            const auto Green=Colour*FLinearColor(.79f,.94f,.96f);
                            RushBlade<true>(Root,Tip-Root+Lean+Drift,W*.51,Reach*(1.06+.29*Fold),
                                Green,Fold,I<4 ? 8 : I<7 ? 12 : 16,false,Age);
                        }
                        else if (Wet && Puying)
                            RushBlade(Root,Tip-Root+Lean+Drift,W*.51,Reach*(1.06+.29*Fold),Colour,Fold,
                                I<4 ? 6 : I<7 ? 9 : 12);
                        else if (Fine) GrassPair(Root,Tip-Root+Lean+Drift,W*.61,Reach*(1.06+.29*Fold),Colour);
                        else Arc(Root,Tip-Root+Lean+Drift,W*(Wet ? .51 : .61),
                            Reach*(1.06+.29*Fold),Colour,Ground,Wet ? 8 : 5);
                    }
                    else Arc(Foot,Tip-Foot+Lean,W*(Wet ? .58 : .72),Reach,Tint,Ground,Wet ? 8 : 5);
                }
                else Leaf(Foot,Tip-Foot,W,Size*(.05+.23*T),Tint);
            }
            if (Wet && Pick(0,1)<.75)
            {
                const FVector D=Rad(Angle);
                const FVector Tip=P+(Up*1.08+D*.22)*Size;
                if (Puying) { ReedHead<Close>(P,Tip,D,Size); return; }
                Stem(P,Tip,.64,.42,Dye(0x989054),Ground,3);
                if (Qingbo)
                {
                    Catkin(Tip,D,Size);
                    return;
                }
                const FVector End=Tip+(Up*.19+D*.08)*Size;
                Leaf(Tip,End-Tip,1.54,.38,Dye(0xBE965C));
                Leaf(Tip,End-Tip+Side(D)*1.5,1.19,.43,Dye(0xEEC887));
            }
        }

        // Airy, arching fronds on the shaded side of the stone.
        void Fern(FVector P,double Size,bool Fine=false)
        {
            for (int32 K=0;K<4;++K)
            {
                const FVector D=Rad(Phyllotaxis*K+Pick(-.4,.4));
                const double Length=Size*Pick(.74,1.13);
                auto Curve=[&](double T){return P+(D*T+Up*(1.39*T-.99*T*T))*Length;};
                const auto Green=Dye(K%2 ? 0x49713C : 0x63884B);
                // Each pair attaches to a continuous rachis along its full width.
                if (Qingbo)
                {
                    FBatch& Out=Layer[Ground];
                    const int32 Segments=Fine ? 12 : 6;
                    for (int32 I=0;I<=Segments;++I)
                    {
                        const double T=double(I)/Segments;
                        const FVector Edge=Side(D)*(.61-.44*T)*(Fine ? .67 : 1.);
                        const FVector Face=(Up-D*(1.39-1.98*T)).GetSafeNormal();
                        const int32 V=Out.Vertex(Curve(T)-Edge,Face,Green*.85f);
                        Out.Vertex(Curve(T)+Edge,Face,Green);
                        if (I) Out.Quad(V-2,V,V+1,V-1);
                    }
                }
                else for (int32 Segment=0;Segment<3;++Segment)
                {
                    const double T=Segment/3.;
                    const FVector From=Curve(T),To=Curve(T+1./3.);
                    Leaf(From,To-From,.91,.027*Length,Green,Ground,false);
                }
                if (Fine)
                {
                    // Each opposite pair begins on a real vertex of the rachis.
                    for (int32 I=1;I<12;++I)
                    {
                        const double T=I/12.;
                        const double W=Length*(1.-.78*T)*(.8+.22*FMath::Sin(T*3.14));
                        for (double Sign:{-1.,1.})
                        {
                            const double Curl=FMath::Sin(I*1.73+K*2.45+Sign*.91);
                            const FVector LeafAxis=D*(.112+.084*T)+Side(D)*(Sign*(.264+.046*Curl))
                                +Up*(.083-.13*T+.049*Curl);
                            Arc(Curve(T),LeafAxis*W,W*.035,W*(.044+.017*Curl),
                                Green*float(.73+.46*T+.118*Curl),Ground,4);
                        }
                    }
                    Arc(Curve(1.),(D*.14-Up*.065)*Length,Length*.017,Length*.013,Green,Ground,4);
                    continue;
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

        // Keep the planting stream intact. The woody axis supplies the root,
        // tilt and exposure, while all variation here is local to one leaf.
        void Ovate(FVector P,FVector D,double Length,FLinearColor C,double Exposure)
        {
            FBatch& Out=Layer[Grove];
            const FVector S=Side(D).GetSafeNormal();
            const double Phase=.18*P.X+.11*P.Z+.73*D.Y;
            const double Twist=FMath::Sin(Phase);
            const FVector Drift=(Up*(.14+.044*Twist)+S*(.08*FMath::Cos(Phase)))*Length;
            const double Width=Length*(.174+.036*FMath::Cos(Phase*1.71));
            const int32 Rows=Exposure>.8 ? 6 : Exposure>.47 ? 4 : 3;
            const float Light=float(.63+.53*Exposure+.106*Twist);
            const int32 Root=Out.Vertex(P,FVector::CrossProduct(D+Drift*4.,S).GetSafeNormal(),S,C*.35f,.5,1.);
            for (int32 I=1;I<=Rows;++I)
            {
                const double T=double(I)/(Rows+1);
                const FVector Mid=P+D*T+Drift*(4.*T*(1.-T));
                const FVector Axis=(D+Drift*(4.-8.*T)).GetSafeNormal();
                const FVector N=FVector::CrossProduct(Axis,S).GetSafeNormal();
                const FVector X=(S+N*(.97*Twist*(T-.4))).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(Axis,X).GetSafeNormal();
                const double W=Width*FMath::Sin(T*Turn*.5)*(.85+.36*T);
                for (int32 J=-1;J<=1;++J)
                {
                    const double Ripple=FMath::Sin(18.*T+Phase+J);
                    const double Spread=W*J*(1.+.084*Twist*J+.055*Ripple);
                    const double Fold=J ? -.28+.12*Ripple : 0.;
                    const FVector Q=Mid+X*Spread+Face*(Fold*W);
                    const FVector Normal=(Face-X*(J*Fold*1.32)+Up*.15).GetSafeNormal();
                    const FVector Tangent=FVector::CrossProduct(Normal,Axis).GetSafeNormal();
                    const FLinearColor Pigment=C*(Light*float(.63+.51*T)*(J ? .91f+.087f*J : 1.13f));
                    Out.Vertex(Q,Normal,Tangent,Pigment,.5+.5*J,1.-T);
                }
                const int32 K=Root+1+(I-1)*3;
                for (int32 J=K;J<K+2;++J)
                {
                    if (I==1) Out.Tri(Root,J,J+1);
                    else Out.Quad(J-3,J,J+1,J-2);
                }
            }
            const FVector TipN=FVector::CrossProduct(D-Drift*4.,S).GetSafeNormal();
            const int32 Tip=Out.Vertex(P+D,TipN,S,C*FLinearColor(1.26f,1.12f,.89f),.5,0.);
            Out.Tri(Tip-3,Tip,Tip-2);
            Out.Tri(Tip-2,Tip,Tip-1);
        }

        // Broad perennial leaves at the four gate beds. The existing
        // Quanting shader follows the centre UV for fine veins and wind.
        void CurvedBlade(FVector P,FVector D,double L,FLinearColor C,double Exposure,double Unroll)
        {
            auto& Out=Layer[Grove];
            const FVector S=Side(D).GetSafeNormal();
            const double Phase=.18*P.X+.11*P.Z+.73*D.Y;
            const double Twist=FMath::Sin(Phase),Bias=FMath::Cos(1.71*Phase);
            // Preserve the original section count and vein UVs. The upright
            // centre is a rolled shoot, the lower leaves have opened out.
            const double Width=L*(.167+.031*Bias)*(.46+.54*Unroll);
            const FVector Arc=(Up*(.14+.045*Twist)+S*(.042*Bias))*L;
            const double Sag=L*(.091+.045*Bias);
            const int Rows=L>38. ? 6 : 5;
            const FLinearColor DyeLeaf=C*FLinearColor(.72f,.82f,.87f)*float(.61+.39*Exposure+.081*Twist);
            const FVector RootN=FVector::CrossProduct(D+Arc*4.,S).GetSafeNormal();
            const int Root=Out.Vertex(P,RootN,S,DyeLeaf*.32f,.5,1.);
            for (int I=1;I<=Rows;++I)
            {
                const double T=double(I)/(Rows+1);
                const FVector Mid=P+D*T+Arc*(4.*T*(1.-T))-Up*(Sag*T*T*T);
                const FVector Axis=(D+Arc*(4.-8.*T)-Up*(3.*Sag*T*T)).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(Axis,S).GetSafeNormal();
                const FVector X=(S+Face*(Twist*(1.16*T-.38))).GetSafeNormal();
                const FVector N=FVector::CrossProduct(Axis,X).GetSafeNormal();
                const double W=Width*FMath::Pow(FMath::Sin(UE_DOUBLE_PI*T),.78)*(1.16-.38*T);
                for (int J=-2;J<=2;++J)
                {
                    const double U=J*.5,H=FMath::Abs(U);
                    const double Wave=FMath::Sin(15.*T+Phase+U*1.9);
                    const double Roll=.19+.09*Wave+.31*(1.-Unroll);
                    const double Drop=H*(.19+Roll*H)-.065*(1.-H);
                    const double Span=U*(1.+.08*Twist*U+.057*Wave*H);
                    const FVector Q=Mid+(X*Span-N*Drop+Axis*(.067*H*Wave))*W;
                    const FVector Normal=(N+X*(U*(.31+2.*Roll*H))+Up*.08).GetSafeNormal();
                    const FVector Tangent=FVector::CrossProduct(Normal,Axis).GetSafeNormal();
                    const double Gain=(.49+.55*T)*(.92+.066*U+.06*Wave+(J==0 ? .16 : .0));
                    Out.Vertex(Q,Normal,Tangent,DyeLeaf*float(Gain),.5+.5*U,1.-T);
                }
                const int First=Root+1+5*(I-1);
                for (int K=First;K<First+4;++K)
                {
                    if (I==1) Out.Tri(Root,K,K+1);
                    else Out.Quad(K-5,K,K+1,K-4);
                }
            }
            const FVector TipN=FVector::CrossProduct(D-Arc*4.-Up*(3.*Sag),S).GetSafeNormal();
            const int Tip=Out.Vertex(P+D-Up*Sag,TipN,S,DyeLeaf*FLinearColor(1.14f,1.04f,.88f),.5,0.);
            for (int K=Tip-5;K<Tip-1;++K) Out.Tri(K,Tip,K+1);
        }

        // Each flower sits on the existing pedicel. The lower lateral flowers
        // open less than the terminal ones. The five sepals cover the join.
        void Blossom(FVector P,double R,double A,bool Lateral)
        {
            FBatch& Out=Layer[Grove];
            TGuardValue<double> FloralUV(Out.StillUV,-4.);
            const double Phase=P.Z*.159+P.X*.12;
            const double Open=Lateral ? .57+.22*FMath::Sin(Phase) : .9+.09*FMath::Cos(Phase);
            const FVector N=(Up+Rad(A)*(.58+.27*FMath::Sin(Phase))).GetSafeNormal();
            const FVector X=Side(Rad(A)),Y=FVector::CrossProduct(N,X);
            auto Radial=[&](double T){return X*FMath::Cos(T)+Y*FMath::Sin(T);};
            const auto Ivory=Dye(0xFFF3E1),Blush=Dye(0xE5A291),Calyx=Dye(0x718040);
            const auto Honey=Dye(0xD07B28),Pollen=Dye(0xFFDC68);
            const int32 Base=Out.Vertex(P-N*(.11*R),-N,Calyx*.54f);
            const int32 Centre=Out.Vertex(P+N*(.19*R),N,Pollen);
            for (int32 I=0;I<10;++I)
            {
                const FVector D=Radial(A+Turn*I/10.);
                Out.Vertex(P+(D*.205+N*.045)*R,D,Calyx);
                Out.Vertex(P+(D*.146+N*.151)*R,(N+D).GetSafeNormal(),Honey);
            }
            for (int32 I=0;I<10;++I)
            {
                const int32 K=Centre+1+I*2,J=Centre+1+((I+1)%10)*2;
                Out.Tri(Base,J,K);
                Out.Quad(K,J,J+1,K+1);
                Out.Tri(Centre,K+1,J+1);
            }
            for (int32 I=0;I<5;++I)
            {
                const double T=A+Turn*I/5.;
                const FVector D=Radial(T),S=Radial(T+Turn*.25);
                const FVector Sepal=P+(Radial(T+Turn*.1)*(.34*Open+.13)+N*(.37-.35*Open))*R;
                const int32 Leaf=Out.Vertex(Sepal,-N,Calyx*1.32f);
                Out.Tri(Base,Leaf,Centre+1+I*4);
                Out.Tri(Base,Centre+1+((I+1)%5)*4,Leaf);
                const double L=R*(.93+.119*FMath::Sin(Phase+2.*T));
                const double Rise=.89-.61*Open+.123*FMath::Sin(3.*T+Phase);
                const double Roll=.12*FMath::Cos(2.*T+Phase);
                // Sweep a cup with a blush at the throat and an uneven lip.
                const int32 Throat=Out.Vertex(P+D*(.072*R),N,Blush*.62f);
                constexpr double Stops[]={.15,.34,.57,.74,.87,.955,1.002};
                constexpr double Spans[]={.161,.286,.394,.415,.362,.262,.143};
                constexpr int32 BudRows[]={0,2,3,4,6};
                for (int32 Row=0;Row<(Lateral ? 5 : 7);++Row)
                {
                    const int32 Stop=Lateral ? BudRows[Row] : Row;
                    const double U=Stops[Stop];
                    for (int32 J=-1;J<=1;++J)
                    {
                        const double V=J*Spans[Stop]*(.45+.55*Open)*(1.+.044*J*FMath::Cos(Phase+T+3.*U));
                        const double Height=Rise*U*(1.57-.57*U)+V*(.68*V+Roll)+.048*U*V*FMath::Sin(7.*U+Phase);
                        const FVector Q=P+(D*(.072+U*Open)+S*V+N*Height)*L;
                        const FVector Face=(N*Open-S*(1.36*V+Roll)-D*(Rise*(1.57-1.14*U))).GetSafeNormal();
                        const float Pink=float(.79*(1.-U)*(1.-U)+.067*J*J);
                        Out.Vertex(Q,Face,(Ivory*(1.-Pink)+Blush*Pink)*float(.72+.22*U+.034*J+.043*FMath::Sin(Phase+T)));
                    }
                    const int32 K=Throat+1+Row*3;
                    for (int32 J=K;J<K+2;++J)
                    {
                        if (!Row) Out.Tri(Throat,J,J+1);
                        else Out.Quad(J-3,J,J+1,J-2);
                    }
                }
                const int32 Tip=Out.Vertex(P+(D*(.072+1.03*Open)+S*Roll*.29+N*Rise)*L,
                    (N-D*(.36*Rise)).GetSafeNormal(),Ivory);
                Out.Tri(Tip-3,Tip,Tip-2);
                Out.Tri(Tip-2,Tip,Tip-1);
            }
            // Fine tapering filaments with faceted amber anthers.
            const int32 Count=Lateral ? 6 : 10;
            for (int32 I=0;I<Count;++I)
            {
                const double T=A+Turn*(I+.43)/Count;
                const FVector D=Radial(T),S=Radial(T+Turn*.25);
                const FVector Start=P+(N*.087+D*.119)*R;
                const FVector End=P+(N*(.324+.063*FMath::Sin(T*3.+Phase))+D*(.135+.117*Open))*R;
                const int32 K=Out.Vertex(Start-S*(R*.018),D,Honey);
                Out.Vertex(Start+S*(R*.018),D,Honey);
                Out.Vertex(End-N*(R*.046),-N,Honey);
                Out.Vertex(End+S*(R*.049),S,Pollen);
                Out.Vertex(End-S*(R*.049),-S,Pollen);
                Out.Vertex(End+D*(R*.041)+N*(R*.035),N,Pollen);
                Out.Vertex(End-D*(R*.044)+N*(R*.02),N,Honey);
                Out.Vertex(Start+D*(R*.022),D,Honey);
                Out.Tri(K,K+1,K+2);
                Out.Tri(K+1,K+7,K+2);
                Out.Tri(K+7,K,K+2);
                Out.Tri(K+2,K+3,K+5);
                Out.Tri(K+2,K+5,K+4);
                Out.Tri(K+2,K+4,K+6);
                Out.Tri(K+2,K+6,K+3);
                Out.Quad(K+6,K+4,K+5,K+3);
            }
        }

        void Shrub(FVector P,double H,bool Bloom,bool WestShade=false,bool GateShade=false)
        {
            const auto Wood=Dye(0x674A32);
            if (Qingbo) RootCollar(P,H);
            const double Phase=Qingbo ? FMath::Sin(P.X*.137+P.Y*.113) : 0.;
            for (int32 K=0;K<8;++K)
            {
                const FVector D=Rad(K*Phyllotaxis+Pick(-.4,.4));
                const double T=K/8.;
                const FVector Tip=P+(D*(.19+.69*T)+Up*(1.09-.54*T))*(H*Pick(.82,1.1));
                const FVector Base=Qingbo ? P+D*(H*.13)-Up*3. : P;
                const FVector Bend=(Side(D)*(.093*FMath::Sin(Phase+K*2.73))+Up*.083-D*.037)*H;
                auto Branch=[&](double U)
                {
                    return Base+(Tip-Base)*U+Bend*(4.*U*(1.-U));
                };
                const FVector Knee=Branch(.36),Elbow=Branch(.70);
                auto Site=[&](double U)
                {
                    if (!Qingbo) return P+(Tip-P)*U;
                    if (U<.36) return Base+(Knee-Base)*(U/.36);
                    if (U<.70) return Knee+(Elbow-Knee)*((U-.36)/.34);
                    return Elbow+(Tip-Elbow)*((U-.70)/.30);
                };
                if (Qingbo)
                {
                    Stem(Base,Knee,H*.014,H*.011,Wood*.66f,Grove,3);
                    Stem(Knee,Elbow,H*.011,H*.007,Wood*.83f,Grove,3);
                    Stem(Elbow,Tip,H*.007,H*.0034,Wood,Grove,3);
                }
                else Stem(P,Tip,H*.019,H*.006,Wood,Grove,3);
                if (WestShade)
                {
                    // Distribute the crown on lateral shoots. A petiole starts
                    // at the twig, even when the leaf turns away from the eye.
                    for (int J=0;J<4;++J)
                    {
                        const double U=.34+.22*J;
                        const double A=K*Phyllotaxis+Phase+J*2.47;
                        const auto Root=Site(U);
                        const auto Out=(Rad(A)*Pick(.135,.245)+Up*Pick(.04,.16))*H;
                        // The last shoot continues the main stem instead of
                        // bending it back on itself at the highest joint.
                        const auto Shoot=FMath::Lerp(Out,Root-Site(U-.185),J==3 ? .73 : .24);
                        Stem(Root,Root+Shoot,H*.0056,H*.0017,Wood*.82f,Grove,3);
                        for (int L=0;L<5;++L)
                        {
                            const double V=.24+.19*L;
                            const double Size=Pick(12.,22.)*(.79+.0021*H);
                            const auto Along=Rad(FMath::Atan2(Shoot.Y,Shoot.X)+
                                (L==4 ? 0. : (L%2 ? 1. : -1.)*Pick(.72,1.51)));
                            const auto Axis=(Along+Up*Pick(-.43,.61))*Size;
                            const auto Tint=Dye(L==4 && J>1 ? 0x94AC59 : J==0 ? 0x37604B :
                                K%2 ? 0x567A42 : 0x558552);
                            Ovate(Root+Shoot*V,Axis,Size*1.16,Tint,.26+.35*U+.26*V);
                        }
                    }
                    continue;
                }
                for (int32 J=0;J<11;++J)
                {
                    const double U=.28+J*.069;
                    // Spread the lower leaves into the gap between neighbours.
                    // Tilt the new growth upwards and let older tips hang.
                    const double Fan=GateShade ? .46*FMath::Sin(Phase+J*.83+K*2.3) : 0.;
                    const FVector D2=Rad(J*Phyllotaxis+K+Fan);
                    const double Reach=Pick(.14,.33);
                    const double Lift=Pick(.01,.16);
                    const FVector Axis=GateShade ?
                        (D2*(Reach*(1.56-.56*U))+D*.048+Up*(Lift+.27*(U-.62)))*H :
                        (D2*Reach+Up*Lift)*H;
                    const auto Tint=Dye(J>=8 ? 0x8F994B : K%2 ? 0x38633E : 0x3F7154);
                    if (Qingbo)
                    {
                        const double Length=Axis.Size();
                        const FVector Droop=Axis-Up*(Length*(.13+.19*FMath::Cos(Phase+J*2.3)));
                        const auto Green=Dye(J>=9 ? 0x869B54 : K%2 ? 0x487643 : 0x456A39);
                        if (Hanfang) Ovate(Site(U),Droop,GateShade ? Length*1.15 : Length,Green,U);
                        else Arc(Site(U),Droop,Length*.216,Length*.178,Green*float(.53+.62*U),Grove,6);
                    }
                    else Leaf(Site(U),Axis,H*.063,H*.042,Tint*float(.57+.6*U),Grove);
                }
                if (Bloom && K%2)
                {
                    if (Qingbo)
                    {
                        const double A=Phase+K*Phyllotaxis;
                        const FVector Pedicel=Tip+(D*.062+Up*(.114+.045*FMath::Cos(A)))*H;
                        Stem(Tip,Pedicel,.39,.21,Wood,Grove,3);
                        if (Hanfang) Blossom(Pedicel,H*(.078+.012*FMath::Cos(A)),A,false);
                        else Flower(Pedicel,H*(.078+.012*FMath::Cos(A)),A,Grove,true);
                        const FVector Fork=Site(.68+.09*FMath::Sin(A));
                        const FVector Bud=Fork+(D*.103+Side(D)*.15+Up*.086)*H;
                        Stem(Fork,Bud,.46,.24,Wood,Grove,3);
                        if (Hanfang) Blossom(Bud,H*.057,A+.84,true);
                        else Flower(Bud,H*.057,A+.84,Grove,true);
                        continue;
                    }
                    for (int32 J=0;J<5;++J)
                        Leaf(Tip,(Rad(Turn*J/5.+K)*.054+Up*.02)*H,H*.025,H*.009,Dye(0xF6DFB6),Grove);
                }
            }
        }

        // A composite flower in the low border. The outer rays fold along
        // their midline. The inner whorl is shorter and rises around the disk.
        void Aster(FVector P,double R,double Angle,double Open,bool Main)
        {
            auto& Out=Layer[Ground];
            TGuardValue<double> PetalUV(Out.StillUV,-4.);
            const FVector N=(Up+Rad(Angle)*(.34+.36*Open)).GetSafeNormal();
            const FVector X=Side(Rad(Angle)),Y=FVector::CrossProduct(N,X);
            auto Axis=[&](double T) { return X*FMath::Cos(T)+Y*FMath::Sin(T); };
            const auto Honey=Dye(0xD07619),Amber=Dye(0xF8AC22),Pollen=Dye(0xFFDF68);
            const auto Lemon=Dye(Main ? 0xFFEA83 : 0xFFD952);
            const auto Sepal=Dye(0x728333);
            constexpr int32 Sectors=12;
            const int32 Top=Out.Vertex(P+N*(R*.24),N,Amber);
            Out.Vertex(P-N*(R*.19),-N,Sepal*.56f);
            for (int32 I=0;I<Sectors;++I)
            {
                const auto D=Axis(I*Turn/Sectors);
                Out.Vertex(P+D*(R*.292),(D+N*.19).GetSafeNormal(),Honey);
                Out.Vertex(P+(D*.236+N*.16)*R,(N+D*.79).GetSafeNormal(),Amber);
                Out.Vertex(P+(D*(.29+.16*Open)-N*(.066+.102*Open))*R,(D-N).GetSafeNormal(),Sepal);
            }
            for (int32 I=0;I<Sectors;++I)
            {
                const int32 J=Top+2+I*3,K=Top+2+((I+1)%Sectors)*3;
                Out.Quad(J,K,K+1,J+1);
                Out.Tri(Top,J+1,K+1);
                Out.Tri(Top+1,K,J);
                Out.Tri(J,J+2,K);
            }
            // Tapered ray florets with a recessed centre at the split tip.
            for (int32 Row=0;Row<(Main ? 2 : 1);++Row)
            {
                const int32 Rays=Row ? 10 : Main ? 15 : 12;
                for (int32 I=0;I<Rays;++I)
                {
                    const double A=I*Turn/Rays+Angle*.31+Row*.24+.048*FMath::Sin(I*13.9+Angle);
                    const auto D=Axis(A),S=Axis(A+Turn*.25);
                    const double Offset=FMath::Sin(A*7.+Angle+P.X*.13);
                    const double L=(Row ? .56 : .89)*(1.+.078*FMath::Sin(3.*A+Angle)+.079*Offset);
                    const double Curl=.119+.102*FMath::Cos(A*4.+Angle)+Row*.18;
                    const double Roll=.35*FMath::Sin(A*5.+1.)+.088*Offset;
                    const double Tilt=(1.-Open)*1.47+Row*.32+.087*FMath::Sin(A*3.)+.127*Offset;
                    const FVector Along=D*FMath::Cos(Tilt)+N*FMath::Sin(Tilt);
                    const FVector Face=N*FMath::Cos(Tilt)-D*FMath::Sin(Tilt);
                    constexpr double Lengths[]={0.,.24,.51,.76,.926,1.};
                    constexpr double Widths[]={.035,.082,.126,.164,.149,.081};
                    for (int32 J=0;J<6;++J)
                    {
                        const double T=Lengths[J];
                        const double W=Widths[J]*(Row ? .89 : 1.)*(1.-.106*Offset);
                        const FVector Mid=P+R*(D*.169+N*(.056+.059*Row)+Along*(L*T)
                            +Face*(Curl*T*T+.10*FMath::Sin(T*Turn*.5))+S*(.098*T*T*Roll));
                        for (int32 C=-1;C<=1;++C)
                        {
                            const auto Point=Mid+R*(S*(W*C)+Face*(W*C*(Roll+.32*C))
                                -Along*((J==5 && C==0) ? .024+.008*Offset : 0.));
                            const auto Normal=(Face-S*(Roll+C*.48)-Along*(2.*T*Curl+.31*FMath::Cos(T*Turn*.5))).GetSafeNormal();
                            const auto Tone=J==0 ? Honey : J==1 ? Amber : J==2 ? Amber*.37f+Lemon*.63f : Lemon;
                            const auto Tint=Tone*float((C ? .91 : 1.06)*(1.+.11*Offset));
                            const int32 V=Out.Vertex(Point,Normal,TangentFor(Normal),Tint,-4.,-6.5+.5*C);
                            if (J && C>-1) Out.Quad(V-4,V-1,V,V-3);
                        }
                    }
                }
            }
            // Raised yellow disk florets, arranged in a spiral around the axis.
            const int32 Count=Main ? 19 : 9;
            for (int32 I=0;I<Count;++I)
            {
                const double A=I*Phyllotaxis+Angle;
                const double Radius=.219*FMath::Sqrt(double(I)/Count);
                const FVector Base=P+R*(N*(.215-Radius*.36)+Axis(A)*Radius);
                const int32 Tip=Out.Vertex(Base+N*(R*(.09+.022*FMath::Cos(A*3.))),N,I%3 ? Pollen : Amber);
                for (int32 J=0;J<5;++J)
                {
                    const auto D=Axis(A+Turn*J/5.);
                    Out.Vertex(Base+D*(R*.056),(D+N*.33).GetSafeNormal(),I%2 ? Honey : Amber);
                    Out.Tri(Tip,Tip+1+J,Tip+1+(J+1)%5);
                }
            }
        }

        // The toothed margin opens out from a short petiole. Alternate the
        // lobes on the two flanks so the silhouette survives a side view.
        void AsterLeaf(FVector Root,FVector D,double H,double Phase)
        {
            FBatch& Out=Layer[Ground];
            const FVector S=Side(D);
            const double Twist=.63*FMath::Sin(Phase);
            const FVector End=D*.255+Up*(.076+.05*FMath::Cos(Phase));
            const FVector Bend=Up*.077+S*(Twist*.074);
            const auto DyeLeaf=Dye(0x698540)*float(.91+.13*FMath::Cos(3.*Phase));
            const int32 Start=Out.Vertex(Root,Up,S,DyeLeaf*.42f,.5,1.);
            constexpr double Widths[]={.09,.16,.76,.62,1.,.71,.88,.63,.69,.39,.36};
            constexpr int32 Rows=UE_ARRAY_COUNT(Widths);
            for (int32 I=0;I<Rows;++I)
            {
                const double T=double(I+1)/(Rows+1.);
                const auto Tangent=End+Bend*(4.-8.*T);
                const auto Mid=Root+(End*T+Bend*(4.*T*(1.-T)))*H;
                const FVector N=FVector::CrossProduct(Tangent,S).GetSafeNormal();
                const FVector X=(S+N*(T*Twist)).GetSafeNormal();
                const auto Face=FVector::CrossProduct(Tangent,X).GetSafeNormal();
                const double Radius=H*.049*Widths[I];
                for (int32 C=-1;C<=1;++C)
                {
                    const FVector Normal=(Face+X*(C*.39)).GetSafeNormal();
                    const FVector Along=FVector::VectorPlaneProject(X,Normal).GetSafeNormal();
                    const double Lobe=FMath::Sin(3.83*I+Phase+1.74*C);
                    const auto Q=Mid+Radius*(X*(C*(1.+C*Twist*.16+.12*Lobe))+Face*(C ? .15*Lobe : .26)
                        +D*(C ? .29+.14*C+.12*Lobe : 0.));
                    const float Light=float((.46+.61*T)*(C ? .88 : 1.2));
                    Out.Vertex(Q,Normal,Along,DyeLeaf*Light,.5+.5*C*Widths[I],1.-T);
                }
            }
            const int32 Tip=Out.Vertex(Root+End*H,FVector::CrossProduct(End-Bend*4.,S).GetSafeNormal(),
                S,DyeLeaf*1.15f,.5,0.);
            for (int32 J=Start+1;J<Start+3;++J)
            {
                Out.Tri(Start,J,J+1);
                for (int32 K=J;K<J+3*(Rows-1);K+=3) Out.Quad(K,K+3,K+4,K+1);
                const int32 Last=J+3*(Rows-1);
                Out.Tri(Last,Tip,Last+1);
            }
        }

        // All vertices on a head share the same bend as its pedicel. Stem
        // segments meet exactly at the three leaf nodes and at the side fork.
        void WildAster(FVector P,FVector Tip,double H,double A)
        {
            auto& Out=Layer[Ground];
            auto& V=Out.Section.ProcVertexBuffer;
            const double Phase=10.+FMath::Fmod(.017*P.X-.014*P.Y+.008*(P.Z+3600.),Turn);
            const double Power=FMath::Clamp(H/58.,.46,1.18);
            auto Tag=[&](int32 Start,double Foot,double End,bool Segment)
            {
                for (int32 I=Start;I<V.Num();++I)
                    V[I].UV1=FVector2D(Phase,Power*(Segment && ((I-Start)%2==0) ? Foot : End));
            };
            auto Twig=[&](FVector Root,FVector End,double Width,double T0,double T1)
            {
                const int32 Start=V.Num();
                Stem(Root,End,Width,Width*.82,Dye(0x738344),Ground,5);
                Tag(Start,T0,T1,true);
            };
            constexpr double Joints[]={0.,.34,.52,.57,.70,1.};
            auto Joint=[&](double T)
            {
                return P+(Tip-P)*T+Rad(A+.84)*(.053*H*FMath::Sin(T*Turn*.5));
            };
            for (int32 J=0;J<5;++J)
            {
                const double T=Joints[J],U=Joints[J+1];
                Twig(J ? Joint(T) : P-Up,Joint(U),.51-.27*T,T*T,U*U);
            }
            for (int32 I=0;I<3;++I)
            {
                const double T=.34+I*.18;
                const int32 Start=V.Num();
                AsterLeaf(Joint(T),Rad(A+Phyllotaxis*I),H,Phase+I*Phyllotaxis);
                Tag(Start,T*T,T*T,false);
            }
            const auto Fork=Joint(.57);
            const auto Bud=Fork+(Rad(A+1.2)*.24+Up*(.17+.054*FMath::Sin(P.Y)))*H;
            Twig(Fork,Bud,.33,.57*.57,.62);
            const int32 SideStart=V.Num();
            Aster(Bud,3.48,A+.88,.34+.27*FMath::Sin(.17*P.X+.35*A),false);
            Tag(SideStart,.62,.62,false);
            const int32 MainStart=V.Num();
            Aster(Tip,5.22+.73*FMath::Cos(A),A,.92+.07*FMath::Cos(.12*P.Y),true);
            Tag(MainStart,1.,1.,false);
            ++Out.Asters;
        }

        // Short flowering stalks wind up between the sedges. The flowers
        // sit just above the leaves, well below the lanterns and inscriptions.
        void Fleurette(FVector P,double H,double A)
        {
            if (Qingbo) H*=1.21+.15*FMath::Cos(P.X*.07);
            const FVector Tip=P+(Up+Rad(A)*.26)*H;
            if (Yeju) { WildAster(P,Tip,H,A); return; }
            Stem(P-Up,Tip,.58,.22,Dye(0x657039),Ground,3);
            if (Qingbo)
            {
                for (int32 I=0;I<3;++I)
                {
                    const FVector Q=P+(Tip-P)*(.34+I*.18);
                    const FVector D=Rad(A+Phyllotaxis*I);
                    Leaf(Q,(D*.21+Up*.13)*H,H*.037,H*.08,Dye(0x6F8F41));
                }
                const FVector Fork=P+(Tip-P)*.57;
                const FVector Bud=Fork+(Rad(A+1.2)*.24+Up*(.17+.054*FMath::Sin(P.Y)))*H;
                Stem(Fork,Bud,.36,.2,Dye(0x6A7A3E),Ground,3);
                Flower(Bud,3.62,A+.88,Ground,false);
                Flower(Tip,5.22+.73*FMath::Cos(A),A,Ground,false);
                return;
            }
            for (int32 I=0;I<5;++I)
                Leaf(Tip,(Rad(A+Turn*I/5.)+Up*.28)*3.4,1.49,.68,Dye(I%2 ? 0xEAC77A : 0xF0DEA6));
        }

        // Low uneven moss at the seam. Sink the skirt, then lift one side
        // under the emerging root. UV -3 keeps soil still under the wind.
        void MossCushion(FVector P,FVector Along,double R,double H)
        {
            auto& Soil=Layer[Grove];
            const auto Tint=Dye(Pick(0,1)<.48 ? 0x68773D : 0x526436);
            const int32 Hub=Soil.Vertex(P+Up*H,Up,Along,Tint,-3,-3);
            constexpr int32 N=9;
            for (int32 I=0;I<N;++I)
            {
                const double A=Turn*I/N;
                const FVector D=Along*FMath::Cos(A)+Side(Along)*(.63*FMath::Sin(A));
                const FVector Q=D*R*Pick(.78,1.18);
                const FVector Normal=(Up+D*.49).GetSafeNormal();
                Soil.Vertex(P+Q*.61+Up*H*Pick(.36,.94),Normal,TangentFor(Normal),
                            Tint*float(Pick(.61,1.32)),-3,-3);
                Soil.Vertex(P+Q-Up*1.7,Normal,TangentFor(Normal),Dye(0x393324),-3,-3);
            }
            for (int32 I=0;I<N;++I)
            {
                const int32 J=Hub+1+2*I,K=Hub+1+2*((I+1)%N);
                Soil.Tri(Hub,J,K);
                Soil.Quad(J,J+1,K+1,K);
            }
        }

        // Dry leaves lie below the moving foliage. Build the stem and blade
        // from their original anchor, without advancing the planting stream.
        void Fallen(FVector P,FVector D,double Width,FLinearColor C,double SurfaceZ=0.,double Fold=1.)
        {
            auto& Out=Layer[Ground];
            ++Out.Litter;
            const double Phase=P.X*.113+P.Y*.191;
            const double Twist=FMath::Sin(Phase);
            const double Roll=FMath::Cos(Phase*1.37);
            D.Z=0.;
            const FVector S=Side(D).GetSafeNormal();
            const double W=FMath::Min(Width,D.Size()*.254)*(.88+.12*Roll);
            const FVector Base(P.X,P.Y,SurfaceZ+.135);
            const auto Dry=C*FLinearColor(.89f,.82f,.74f);
            const FVector End=Base-D*(.17+.052*Roll)-S*(W*.15*Twist);
            const int32 StemBase=Out.Vertex(End-S*.074,Up,Dry*.48f);
            Out.Vertex(End+S*.074,Up,Dry*.54f);
            Out.Vertex(Base+D*.095+S*.105+Up*.09,Up,Dry*.79f);
            Out.Vertex(Base+D*.095-S*.105+Up*.09,Up,Dry*.63f);
            Out.Quad(StemBase,StemBase+3,StemBase+2,StemBase+1);

            const int32 Start=Out.Vertex(Base,Up,S,Dry*.65f,-.5,0.);
            constexpr int32 Rows=5;
            for (int32 I=1;I<=Rows;++I)
            {
                const double T=I/6.;
                const double Sweep=4.*T*(1.-T);
                const double Arch=W*(.13+.049*Roll)*Fold;
                const FVector Mid=Base+D*T+S*(W*.27*Twist*Sweep)+Up*(Arch*Sweep);
                const FVector Axis=D+(S*(W*.27*Twist)+Up*Arch)*(4.-8.*T);
                const double Breadth=W*Sweep*(1.31-.82*T);
                for (int32 J=-1;J<=1;++J)
                {
                    const double Veer=J*.116*FMath::Sin(I*1.59+Phase);
                    const double Curl=J ? Fold*(.035+.18*FMath::Square(.63*J+Twist*(T-.22))+.066*Roll) : .04;
                    const FVector Q=Mid+S*(J*Breadth*(1.+Veer))+Up*(Breadth*Curl);
                    const FVector Normal=FVector::CrossProduct(Axis,S+Up*(J*Curl*1.54)).GetSafeNormal();
                    const auto Tint=J ? Dry*float(.77+Veer+J*.089) : Dry*FLinearColor(1.31f,1.39f,1.1f);
                    Out.Vertex(Q,Normal,S,Tint*float(.69+.37*Sweep+.094*Roll),-.5+.4*J,T);
                }
            }
            const int32 Tip=Out.Vertex(Base+D+Up*(W*.081*(1.+Roll)),Up,S,Dry*.59f,-.5,1.);
            for (int32 J=Start+1;J<Start+3;++J)
            {
                Out.Tri(Start,J,J+1);
                for (int32 K=J;K<J+3*(Rows-1);K+=3) Out.Quad(K,K+3,K+4,K+1);
                const int32 Last=J+3*(Rows-1);
                Out.Tri(Last,Tip,Last+1);
            }
        }

        // Share the same fan profile, veins, petiole and notch on stone and water.
        static void GinkgoFan(FBatch& Out,FRandomStream& Scatter,const FVector& P,bool Bank,int32 WetSlot=INDEX_NONE,double SurfaceZ=0.)
        {
            auto Sample=[&](double Lo,double Hi){ return Lo+(Hi-Lo)*Scatter.FRand(); };
            constexpr uint32 Colours[]={0xFFCE49,0xEEAA2E,0xE18A20,0xFFD958,0xCB8C30,0xA76922,0xC6B142};
            constexpr int32 Steps=DriftSteps;
            // WetSlot is also the shader's eddy identity. Keep the length
            // and angle in sync with the contact line in piaoxing_water.py.
            const bool Wet=WetSlot!=INDEX_NONE;
            const double Bearing=Wet ? WetSlot*2.39996 : Bank ? Sample(.74,2.36) : Sample(0.,Turn);
            const FVector D=Rad(Bearing),S=Side(D);
            const double L=Wet ? 5.9+.82*FMath::Cos(Bearing) : Sample(4.45,7.25);
            const double Half=Sample(.81,1.17),Tilt=Sample(-.6,.6);
            const double Lift=Sample(.033,.156)*(Wet ? .46 : 1.),Cleft=Sample(.50,.86);
            const auto Base=Dye(Colours[Scatter.RandHelper(UE_ARRAY_COUNT(Colours))])*
                float(Sample(.73,1.27)*(Bank ? .78 : 1.));
            const FVector Stem=P-D*Sample(2.8,5.6)+S*(Tilt*.66)+Up*(SurfaceZ+.032-P.Z);
            const int32 K=Out.Vertex(Stem-S*.063,Up,Base*.41f);
            Out.Vertex(Stem+S*.063,Up,Base*.47f);
            Out.Vertex(P+D*.18+S*.108,Up,Base*.77f);
            Out.Vertex(P+D*.18-S*.108,Up,Base*.68f);
            Out.Quad(K,K+3,K+2,K+1);
            const int32 Root=Out.Vertex(P,Up,S,Base*.62f,-.5,.5);
            // The inner arc stays intact below the notch. Both lobes curl up
            // at different rates. Angle drives the veins of the dry leaf finish.
            for (int32 J=0;J<=Steps;++J)
            {
                const double U=2.*J/Steps-1.,A=U*Half;
                const FVector Ray=D*FMath::Cos(A)+S*FMath::Sin(A);
                const double Radius=J==Steps/2 ? Cleft :
                    (1.-.23*U*U+.07*U*Tilt)*Sample(.943,1.039);
                // One rib rests on the stone. The opposite side rolls up.
                const double Bend=U+.75*Tilt;
                const double Curl=Lift*FMath::Square(Bend)*(J%2 ? 1.14 : .91)*
                        (SurfaceZ>0. ? 1.62 : 1.);
                for (int32 Ring=0;Ring<2;++Ring)
                {
                    const double T=Ring ? Radius : .38;
                    const FVector Q=P+Ray*(L*T)+Up*(L*T*T*Curl);
                    const FVector N=(Up-Ray*(2.*T*Curl)-Side(Ray)*(2.*Lift*T*Bend/Half)).GetSafeNormal();
                    const FVector Tangent=FVector::CrossProduct(N,Ray).GetSafeNormal();
                    const auto Tint=Ring ? Base*FLinearColor(.88f,.71f,.49f) : Base;
                    Out.Vertex(Q,N,Tangent,Tint*float((J%2 ? .88 : 1.04)-.11*U*U),
                               -.5+.4*U*(Ring ? 1. : .5),.5+.46*U);
                }
                if (J)
                {
                    const int32 B=Root+1+(J-1)*2;
                    Out.Tri(Root,B,B+2);
                    Out.Quad(B,B+1,B+3,B+2);
                }
            }
        }

        // The channel traps leaves beyond its raised lip. Work in paving space
        // with a private stream so the living canopy and planting never move.
        void GinkgoDrift(const FVector& Tree)
        {
            FRandomStream Scatter(1741490);
            auto Sample=[&](double Lo,double Hi){ return Lo+(Hi-Lo)*Scatter.FRand(); };
            auto& Out=Layer[Ground];
            const int32 First=Out.Section.ProcVertexBuffer.Num();
            const int32 StartIndex=Out.Section.ProcIndexBuffer.Num();
            for (int32 I=0;I<DriftCount;++I)
            {
                const bool Bank=I>=400;
                FVector P;
                if (Bank)
                {
                    const double Y=Sample(-215.,398.);
                    P=Tree+FVector(-490.+Sample(-12.,14.)+9.*FMath::Sin(Y*.031),Y,0.);
                }
                else if (I>=320)
                {
                    const double T=Sample(0.,1.);
                    P=Tree+FVector(-174.-289.*T,99.+165.*T+Sample(-52.,52.)+36.*FMath::Sin(7.*T),0.);
                }
                else
                {
                    const double A=I<220 ? (I%7)*Phyllotaxis+Sample(-.31,.31) : Sample(0.,Turn);
                    const double R=108.+245.*FMath::Square(Scatter.FRand())+26.*FMath::Sin(3.*A);
                    P=Tree+Rad(A)*R;
                }
                P.Z=Sample(.035,.082);
                GinkgoFan(Out,Scatter,P,Bank);
                ++Out.Drift;
                if (Bank) ++Out.Stranded;
            }
            Out.DriftFaces=(Out.Section.ProcIndexBuffer.Num()-StartIndex)/3;
            Out.DriftVertices=Out.Section.ProcVertexBuffer.Num()-First;
        }

        void PavingLeaf(FVector P,FVector D,double W,double Arch,FLinearColor C)
        {
            if (Qiye) Fallen(P,D,W,C);
            else Leaf(P,D,W,Arch,C,Ground,false);
        }

        // Small curled fragments lie on the apron beyond the root, pinned at
        // both ends. Their ridge, silhouette and shadows are geometry.
        void Duff(FVector P,FVector D,double W,FLinearColor C)
        {
            auto& Out=Layer[Ground];
            const FVector S=Side(D).GetSafeNormal();
            if (Qiye) { Fallen(P,D,W,C); return; }
            const FVector Mid=P+D*.46;
            const int32 K=Out.Vertex(P,Up,C*.56f);
            Out.Vertex(Mid-S*W+Up*(W*.25),(Up-S*.38).GetSafeNormal(),C*.83f);
            Out.Vertex(Mid+Up*(W*.71),Up,C*1.17f);
            Out.Vertex(Mid+S*W+Up*(W*.42),(Up+S*.32).GetSafeNormal(),C);
            Out.Vertex(P+D+Up*.16,Up,C*.69f);
            Out.Tri(K,K+1,K+2);
            Out.Tri(K,K+2,K+3);
            Out.Tri(K+1,K+4,K+2);
            Out.Tri(K+2,K+4,K+3);
        }

        void RootWeb(int32 Id,double R)
        {
            // Some beds are offset toward dry land. Anchor the woody axes
            // to the tree and bias their ends away from the water.
            const FVector P=CypressPlace(Id,true);
            const double Scale=CypressScale(Id);
            auto& Roots=Layer[Bark];
            Roots.RootMask|=1u<<Id;
            int32 First[LayerCount];
            for (int32 J=0;J<LayerCount;++J) First[J]=Layer[J].Section.ProcIndexBuffer.Num();
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(16100+Id));
            const bool Confined=Id==1 || Id==9;
            const double Phase=Confined ? -1.24 : Pick(0.,Turn);
            const double Step=Confined ? .49 : Turn/6.;
            for (int32 I=0;I<6;++I)
            {
                const double Angle=Phase+I*Step+Pick(-.13,.13);
                const FVector D=Rad(Angle), S=Side(D);
                const double Bend=(I%2 ? 1. : -1.)*Pick(12.,29.);
                const double Reach=FMath::Min(188.,R*Pick(.91,1.23));
                const FVector Tip=P+D*Reach+S*Bend;
                const FVector Elbow=P+D*(Reach*.68)-S*(.31*Bend)+Up*Pick(8.,14.);
                const FVector Path[]={P+D*(52.*Scale)+Up*(34.*Scale),
                    P+D*(Reach*.47)+S*(Bend*.38)+Up*(19.*Scale),Elbow,Tip-Up*3.};
                const auto Wood=Dye(I%2 ? 0x6C503D : 0x604934);
                Limb(Path,S,Scale*Pick(393.,564.),Wood,true);
                const FVector Fork=Rad(Angle-(Bend>0 ? .68 : -.68));
                const FVector Spur[]={Elbow-D*6.,Elbow+Fork*17.-Up*3.,
                    Elbow+Fork*37.-Up*8.+S*4.,Elbow+Fork*59.-Up*17.};
                Limb(Spur,Side(Fork),Scale*Pick(112.,184.),Wood*.83f,true);

                const FVector Pad=P+D*(Reach*.88)-S*(Bend*.53);
                MossCushion(Pad,D,Pick(28.,46.),Pick(6.,11.));
                Stone(Pad+S*Pick(13.,32.),Pick(6.,15.),Pick(.53,.87),Pick(4.,10.));
                for (int32 J=0;J<6;++J)
                {
                    const FVector LeafDir=Rad(Angle+J*Phyllotaxis);
                    const double H=Pick(12.,31.);
                    const FVector Foot=Pad+LeafDir*Pick(6.,19.)-Up*.85;
                    Arc(Foot,LeafDir*(H*Pick(.39,.91))+Up*(H*Pick(.32,.89)),H*.062,H*.29,
                        Dye(J%3 ? 0x738E3B : 0x97A848),Ground,3);
                }
                for (int32 J=0;J<3;++J)
                {
                    const FVector Q=Tip+S*Pick(-34.,34.)+D*Pick(-7.,20.)+Up*.21;
                    Duff(Q,Rad(Pick(0.,Turn))*Pick(7.,16.),Pick(1.7,3.8),
                         Dye(J==0 ? 0x9A6836 : J==1 ? 0xB1934F : 0x765538));
                }
            }
            for (int32 J=0;J<LayerCount;++J)
            {
                const auto& Mesh=Layer[J].Section;
                Roots.RootFaces+=(Mesh.ProcIndexBuffer.Num()-First[J])/3;
#if !UE_BUILD_SHIPPING
                if (FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")))
                {
                    for (int32 K=First[J];K<Mesh.ProcIndexBuffer.Num();K+=3)
                    {
                        const auto& V=Mesh.ProcVertexBuffer;
                        const auto* T=Mesh.ProcIndexBuffer.GetData()+K;
                        const FVector A=V[T[0]].Position;
                        if (FVector::CrossProduct(V[T[1]].Position-A,V[T[2]].Position-A).SizeSquared()<1.e-12)
                            ++Roots.BadRoots;
                        for (int32 L=0;L<3;++L)
                        {
                            const auto& Q=V[T[L]];
                            if (Q.Position.ContainsNaN() || Q.UV0.ContainsNaN() || !Q.Normal.IsNormalized() ||
                                !Q.Tangent.TangentX.IsNormalized() || (Confined && Q.Position.X<P.X-36.))
                                ++Roots.BadRoots;
                        }
                    }
                }
#endif
            }
        }

        // A V along the midrib keeps the blade visible as it rolls over.
        // Wind weights depend on curve progress, independent of tessellation.
        void BankBlade(FVector P,FVector Tip,double W,double Rise,double Phase,
                       FLinearColor Colour,int32 Rows)
        {
            auto& Out=Layer[Ground];
            const bool Keeled=Variant().Yeshao;
            const FVector Axis=Tip.GetSafeNormal2D();
            const FVector Width=Side(Axis);
            const double Curl=FMath::Sin(Phase),Roll=FMath::Cos(1.37*Phase);
            const FVector Heel=Tip*.085+Up*(Rise*.77+Tip.Z*.39)+Width*(W*Curl);
            const FVector Shoulder=Tip*.63+Up*(Rise*(1.05+.18*Curl)+Tip.Z*.09)-Width*(W*3.57*Roll);
            // Place more rings near the arch of a drooping leaf, or toward
            // the end of an upright one. Preserve both tips exactly.
            const double Arch=FMath::Clamp((Rise-.28*Tip.Z)/(Rise+.12*Tip.Z),0.,1.);
            int32 Start=INDEX_NONE;
            for (int32 I=0;I<=Rows+1;++I)
            {
                const double V=double(I)/(Rows+1);
                const double Bias=FMath::Lerp(.23,.52*(1.-2.*V),Arch);
                const double T=Keeled ? V+V*(1.-V)*Bias : V,U=1.-T;
                const FVector Mid=P+Heel*(3.*U*U*T)+Shoulder*(3.*U*T*T)+Tip*(T*T*T);
                const FVector Along=(Heel*(U*U)+(Shoulder-Heel)*(2.*U*T)+(Tip-Shoulder)*(T*T)).GetSafeNormal();
                const FVector N=FVector::CrossProduct(Along,Width).GetSafeNormal();
                const double Twist=Roll*(1.23*T-.43)+Curl*.44*T*T;
                const FVector X=(FVector::CrossProduct(N,Along)*FMath::Cos(Twist)+N*FMath::Sin(Twist)).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(Along,X);
                if (I==0)
                {
                    Start=Out.Vertex(P,Face,X,Colour*.31f,2.5,1.);
                    continue;
                }
                if (I==Rows+1)
                {
                    const FLinearColor End=Roll<-.71 ? Dye(0xAE864B) : Colour*FLinearColor(1.35f,1.15f,.83f);
                    const int32 Last=Out.Vertex(Mid,Face,X,End,2.5,0.);
                    Out.Tri(Last-3,Last,Last-2);
                    Out.Tri(Last-2,Last,Last-1);
                    break;
                }
                // The old fold flattened right where the outline became subpixel.
                // Delay the taper and retain a folded cross section until the
                // last ring. Still converge on the same single tip from all views.
                const double Span=W*(.58+1.71*T)*U*(Keeled ? 1.+.59*T*T : 1.);
                const double Ridge=Keeled ? .39+.25*T : .39-.27*T;
                const auto Hue=Colour*float(.48+.72*T);
                for (int32 J=-1;J<=1;++J)
                {
                    const double Edge=J*(1.+J*Curl*.14);
                    const FVector Q=Mid+Span*(X*Edge+Face*(J==0 ? Ridge : 0.));
                    const FVector Normal=(Face+X*(J*Ridge)+Up*.13).GetSafeNormal();
                    const FVector Tangent=FVector::VectorPlaneProject(X,Normal).GetSafeNormal();
                    Out.Vertex(Q,Normal,Tangent,Hue*(J ? .92f : 1.24f),2.5+.5*J,1.-T*T);
                }
                for (int32 J=Start+1;J<=Start+2;++J)
                {
                    const int32 K=J+3*(I-1);
                    if (I==1) Out.Tri(Start,K,K+1);
                    else Out.Quad(K-3,K,K+1,K-2);
                }
            }
        }

        // Tapered, keeled leaves for the large basal fans. Preserve the tip
        // and planting seed. Distribute the turn across six rolled sections.
        void Sedge(FVector P,FVector D,double W,double Arch,FLinearColor C,int32 Rows=6,bool Ribbed=false,double Neck=0.,double Roll=0.)
        {
            auto& Out=Layer[Ground];
            const FVector S=Side(D).GetSafeNormal();
            const double Twist=FMath::Sin(P.X*.17+P.Y*.21+D.X*.61+D.Y*.19);
            const FVector Bend=Up*(Arch*(1.07+.13*Twist))+S*(W*Twist*1.45);
            const FLinearColor Paint=C*FLinearColor(.82f,.91f,.89f);
            const FVector RootNormal=FVector::CrossProduct(D+Bend*2.8,S).GetSafeNormal();
            // Atlas band 2..3 has longitudinal ribs, wet roots and translucent edges.
            const double Band=Ribbed ? 2. : 0.;
            // Reuse the first rib for a narrow upright stem at stone joints.
            const int32 Start=Out.Vertex(P-Up*Neck,RootNormal,S,Paint*.37f,Band+.5,1.);
            for (int32 I=1;I<=Rows;++I)
            {
                // f(t)=4t(1-t)(.7+.6t). Slightly off-centre arch,
                // steeper drop at the tip and little lateral roll at the root.
                const double U=Neck>0. ? double(I-1)/Rows : double(I)/(Rows+1);
                const double T=Ribbed ? U+.21*U*(1.-U) : U;
                const double Sweep=4.*T*(1.-T);
                const FVector A=D+Bend*(2.8-.8*T-7.2*T*T);
                const FVector Mid=P+D*T+Bend*(Sweep*(.7+.6*T));
                const FVector N=FVector::CrossProduct(A,S).GetSafeNormal();
                // A folded sedge opens above the socket, then twists under its own weight.
                const double Curl=Roll*T*T;
                const FVector X=(S+N*(Twist*(1.23*T-.34)+Curl)).GetSafeNormal();
                const FVector Face=FVector::CrossProduct(A,X).GetSafeNormal();
                const double Half=Neck>0. && I==1 ? .18 : W*(.68+.08*Twist)*(1.-T)*(.71+2.63*T);
                const float Light=float(.57+.59*T);
                const double Fold=FMath::Abs(Roll)*Sweep*(1.-T);
                for (int32 J=-1;J<=1;++J)
                {
                    const FVector Normal=(Face+X*(J*(.29+.56*Fold))+Up*.18).GetSafeNormal();
                    const FVector Tangent=FVector::VectorPlaneProject(X,Normal).GetSafeNormal();
                    const FVector Q=Mid+Half*(X*J+Face*(J ? 0. : .25-.13*T+.43*Fold));
                    Out.Vertex(Q,Normal,Tangent,Paint*Light*(J ? .94f : 1.09f),Band+(J+1)*.5,Neck>0. ? .94*(1.-T) : 1.-T);
                }
            }
            const FVector TipN=FVector::CrossProduct(D-Bend*5.2,S).GetSafeNormal();
            const int32 Tip=Out.Vertex(P+D,TipN,S,Paint*FLinearColor(1.21f,1.09f,.84f),Band+.5,0.);
            for (int32 J=Start+1;J<Start+3;++J)
            {
                Out.Tri(Start,J,J+1);
                for (int32 K=J;K<J+3*(Rows-1);K+=3) Out.Quad(K,K+3,K+4,K+1);
                const int32 Last=J+3*(Rows-1);
                Out.Tri(Last,Tip,Last+1);
            }
            if (ReducedBank)
            {
                // Retain paired edge samples and both ends of the original curved leaf.
                const auto& V=Out.Section.ProcVertexBuffer;
                auto& Dest=ReducedBank->Section.ProcVertexBuffer;
                const int32 First=Dest.Add(V[Start]);
                const int32 Samples=Rows<=4 ? 2 : 3;
                for (int32 R=0;R<Samples;++R)
                {
                    const int32 Row=FMath::RoundToInt((R+.65)*Rows/Samples-.5);
                    const int32 Edge=Start+1+Row*3;
                    const int32 K=Dest.Add(V[Edge]);
                    Dest.Add(V[Edge+2]);
                    if (!R) ReducedBank->Tri(First,K,K+1);
                    else ReducedBank->Quad(K-2,K,K+1,K-1);
                }
                const int32 End=Dest.Add(V[Tip]);
                ReducedBank->Tri(End-2,End,End-1);
            }
        }

        // Use the crest of the existing moss skirt. Separate random draws keep
        // the bark, flowers, other islands and tree silhouettes identical.
        void MossPockets(FVector P,int32 Start,int32 Steps)
        {
            auto& Out=Layer[Ground];
            FRandomStream Local(21731);
            auto Range=[&](double A,double B){return A+(B-A)*Local.FRand();};
            for (int32 I=0;I<36;++I)
            {
                const int32 Index=int32((I+Range(.04,.96))*Steps/36.);
                const FVector Crest=Out.Section.ProcVertexBuffer[Start+3*Index+1].Position;
                const FVector D=(Crest-P).GetSafeNormal2D(),S=Side(D);
                const double Growth=FMath::Clamp(.22*Crest.Z,.12,1.);
                const FVector Foot=Crest-Up*Crest.Z;
                const auto Tone=Dye(Growth>.72 ? 0x708337 : Growth>.42 ? 0x52652F : 0x55472E);
                for (int32 K=0;K<4;++K)
                {
                    const double R=Range(3.,7.)*(.58+Growth);
                    const double Rise=Range(.65,1.48)+Growth*1.46;
                    const FVector Base=Foot+S*Range(-6.,6.)+D*(K*3.+Range(-3.,2.));
                    const double Z=Crest.Z*(1.-.21*K)+Rise;
                    const auto Shade=Tone*float(Range(.66,1.16));
                    const int32 Hub=Out.Vertex(Base+Up*Z,Up,S,Shade,-3.,-3.);
                    for (int32 J=0;J<7;++J)
                    {
                        const double Angle=Turn*J/7.+I;
                        const FVector Dir=S*FMath::Sin(Angle)+D*(.76*FMath::Cos(Angle));
                        const FVector N=(Up+Dir*.8).GetSafeNormal();
                        const FVector Spread=Dir*(R*Range(.73,1.2));
                        Out.Vertex(Base+Spread*.61+Up*(Z*Range(.48,.88)),N,TangentFor(N),
                            Shade*float(Range(.52,1.16)),-3.,-3.);
                        Out.Vertex(Base+Spread-Up*.79,N,TangentFor(N),Dye(0x302A22),-3.,-3.);
                    }
                    for (int32 J=0;J<7;++J)
                    {
                        const int32 A=Hub+1+2*J,B=Hub+1+2*((J+1)%7);
                        Out.Tri(Hub,A,B);
                        Out.Quad(A,A+1,B+1,B);
                    }
                }
                // Scattered grit continues onto the stone. Negative UVs pin
                // the mineral and humus vertices while nearby blades move.
                for (int32 K=0;K<3;++K)
                {
                    const FVector Q=Foot+D*Range(9.,23.)+S*Range(-11.,11.);
                    const double R=Range(.71,2.68);
                    const auto Hue=Dye(K==0 ? 0x80715E : 0x565243)*float(Range(.73,1.15));
                    const int32 Hub=Out.Vertex(Q+Up*(.55*R),Up,S,Hue,-2.,-2.);
                    for (int32 J=0;J<6;++J)
                    {
                        const FVector V=Rad(J*Turn/6.+I);
                        const FVector N=(Up+V).GetSafeNormal();
                        Out.Vertex(Q+V*(R*Range(.71,1.46))-Up*.33,N,TangentFor(N),Hue*.45f,-2.,-2.);
                    }
                    for (int32 J=0;J<6;++J) Out.Tri(Hub,Hub+1+J,Hub+1+(J+1)%6);
                }
                for (int32 J=0;J<7;++J)
                {
                    const FVector Dir=Rad(I*1.32+J*Phyllotaxis);
                    const double H=Range(6.,15.)*(.65+.58*Growth);
                    const auto Hue=Dye(J==6 ? 0xAE8749 : J%2 ? 0x7C913F : 0x4B6637);
                    Arc(Foot+Dir*Range(.8,3.)-Up*.34,
                        (Dir*Range(.32,.91)+D*.39+Up*Range(.34,1.1))*H,
                        Range(.22,.53),H*.25,Hue,Ground,4);
                }
            }
        }

        // Follow the actual z=0 intersection of the old loam triangles.
        // The tiny banks die into the stone at both edges, with gaps between
        // colonies. Keep all added detail in the existing ground draw.
        void MossEdge(FVector P,int32 Hub,int32 Sectors,bool Fine)
        {
            const auto& V=Layer[Grove].Section.ProcVertexBuffer;
            auto Rim=[&](int32 I)
            {
                const int32 K=Hub+2+3*(I%Sectors);
                const FVector A=V[K].Position,B=V[K+1].Position;
                return FMath::Lerp(A,B,A.Z/(A.Z-B.Z));
            };
            auto& Out=Layer[Ground];
            const int32 Start=Out.Section.ProcVertexBuffer.Num();
            const int32 Steps=Sectors*4;
            FRandomStream Details(int32(P.X)*67+int32(P.Y)*179);
            for (int32 I=0;I<Steps;++I)
            {
                const FVector Q=FMath::Lerp(Rim(I/4),Rim(I/4+1),.25*(I%4));
                const FVector D=(Q-P).GetSafeNormal2D();
                const double Phase=.057*Q.X+.034*Q.Y;
                const double Growth=.5+.5*FMath::Sin(Phase+1.42*FMath::Cos(Phase*.61+I*.28));
                const double R=4.+9.*Growth+Details.FRand()*6.;
                const FVector Peak=Q+D*(R*(Details.FRand()*.53-.11))+Up*(.43+Growth*(1.81+Details.FRand()*2.28));
                const FVector Normal=(Up+D*.38).GetSafeNormal();
                const auto Hue=Dye(Growth<.38 ? 0x504830 : 0x687738)*float(.68+.54*Details.FRand());
                Out.Vertex(Q-D*(R*.72)-Up*.4,Up,TangentFor(Up),Hue*.55f,-3,-3);
                Out.Vertex(Peak,Normal,TangentFor(Normal),Hue,-3,-3);
                Out.Vertex(Q+D*R-Up*.69,Normal,TangentFor(Normal),Dye(0x353320),-3,-3);
            }
            for (int32 I=0;I<Steps;++I)
            {
                const int32 A=Start+3*I,B=Start+3*((I+1)%Steps);
                Out.Quad(A,A+1,B+1,B);
                Out.Quad(A+1,A+2,B+2,B+1);
                if (I%8) continue;
                const FVector Base=Out.Section.ProcVertexBuffer[A+1].Position-Up*1.21;
                const FVector D=(Base-P).GetSafeNormal2D();
                for (int32 J=0;J<4;++J)
                {
                    const FVector Axis=Rad(I*.71+J*Phyllotaxis);
                    const double H=5.+Details.FRand()*10.;
                    Arc(Base+Axis*2.,(D*.47+Axis*.55+Up*(.61+.25*Details.FRand()))*H,
                        H*.065,H*.31,Dye(J%2 ? 0x718C43 : 0x869B4A),Ground,3);
                }
            }
            if (Fine) MossPockets(P,Start,Steps);
        }

        // A broken moss skirt replaces the abrupt transition from exposed
        // buttresses to paving. Its outer ring sinks below the stone plane.
        void RootBed(FVector P,double R,double A,bool Fine)
        {
            // Keep the original planting stream intact, including the form
            // and position of every later tree in the same bed.
            const FRandomStream SavedSeed=Seed;
            Seed.Initialize(int32(P.X)*151+int32(P.Y)*31);
            constexpr int32 Sectors=24;
            FBatch& Soil=Layer[Grove];
            const double LoamUV=Quanting ? -3. : Soil.StillUV;
            auto EarthPoint=[&](FVector Q,FVector N,FLinearColor C)
            {
                return Soil.Vertex(Q,N,TangentFor(N),C,LoamUV,LoamUV);
            };
            const auto Moss=Dye(0x647239), Earth=Dye(0x544734);
            const int32 Hub=EarthPoint(P+Up*8.,Up,Earth*.42f);
            for (int32 I=0;I<Sectors;++I)
            {
                const double T=I*Turn/Sectors;
                const FVector D=Rad(A+T);
                const double Radius=R*(.91+.09*FMath::Cos(3.*T)+.07*FMath::Sin(5.*T)+Pick(-.08,.08));
                const auto Tint=FMath::Sin(T*3.)>-.54 ? Moss : Earth;
                EarthPoint(P+D*(Radius*.44)+Up*Pick(6.,11.),Up,Tint*float(Pick(.39,.75)));
                EarthPoint(P+D*(Radius*.79)+Up*Pick(2.,6.),(Up+D*.25).GetSafeNormal(),
                            Tint*float(Pick(.72,1.34)));
                EarthPoint(P+D*Radius-Up*2.,(Up+D*.47).GetSafeNormal(),Earth*.64f);
            }
            for (int32 I=0;I<Sectors;++I)
            {
                const int32 J=Hub+1+3*I,K=Hub+1+3*((I+1)%Sectors);
                Soil.Tri(Hub,J,K);
                Soil.Quad(J,J+1,K+1,K);
                Soil.Quad(J+1,J+2,K+2,K+1);
            }
            if (Qinglu)
            {
                MossEdge(P,Hub,Sectors,Fine);
                ++Layer[Ground].Fringes;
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
                    const FVector Aim=(D*Reach+Up*(1.12-Reach*.91))*H;
                    const double Width=H*Pick(.045,.084);
                    const auto Colour=Tint*float(Pick(.64,1.18));
                    if (Fine)
                    {
                        for (int32 K=-1;K<=1;++K)
                        {
                            const double Curl=FMath::Sin(T*2.8+K*2.1+J*1.62);
                            const double Length=K==0 ? 1. : .78+.16*Curl;
                            const FVector Root=Base+D*5.+Side(D)*(K*1.38);
                            const FVector Shoot=Aim*Length+Side(D)*(H*(.15*K+.09*Curl))
                                +Up*(H*(.06*Curl-.055*FMath::Abs(K)));
                            const auto TintShift=K==-1 && Curl<-.43 ?
                                FLinearColor(1.4f,.82f,.55f) : FLinearColor(.82f,.95f,.89f);
                            Sedge(Root,Shoot,Width*(.34+.063*Curl),H*(.14+.28*Reach)*Length,
                                Colour*TintShift*float(.87+.19*Curl));
                            ++Layer[Ground].Fans;
                        }
                    }
                    else if (Qinglu)
                    {
                        Sedge(Base+D*5.,Aim,Width,H*(.12+.3*Reach),Colour);
                        ++Layer[Ground].Fans;
                    }
                    else Leaf(Base+D*5.,Aim,Width,H*(.12+.3*Reach),Colour);
                }
            }
            Fern(P+Rad(A+2.26)*(R*.79),R*Pick(.44,.61),Fine);
            for (int32 I=0;I<2;++I)
                Fleurette(P+Rad(A+3.35+I*.19)*(R*.85),R*Pick(.34,.48),A+I);
            // Loose curled litter lies on the paving beyond the moss.
            for (int32 I=0;I<8;++I)
            {
                const FVector Q=P+Rad(A+Pick(1.9,3.6))*(R*Pick(1.06,1.31))+Up*.37;
                PavingLeaf(Q,Rad(A+I*.83)*Pick(8,17)+Up*.63,Pick(2.7,4.6),1.23,
                     Dye(I%3==0 ? 0xC59C47 : 0x906337));
            }
            Seed=SavedSeed;
        }

        // Staggered, folded pinnae along an arching spine. The youngest fronds
        // stand upright, older ones open outwards and curl down over the stones.
        void LampFern(FVector P,double Reach,double Facing)
        {
            auto& Out=Layer[Ground];
            constexpr int32 Segments=15;
            for (int32 K=0;K<7;++K)
            {
                const double Age=K/6.;
                const FVector D=Rad(Facing+Phyllotaxis*K+Pick(-.19,.19)),S=Side(D);
                const double L=Reach*Pick(.77,1.06),Roll=Pick(-.19,.19);
                const double Span=.43+.56*Age,Lift=Pick(1.34,1.65)-.40*Age,Fall=Lift-(.86-.71*Age);
                const auto Green=Dye(K<2 ? 0x83A34C : K%2 ? 0x41693D : 0x648044);
                const int32 Start=Out.Section.ProcVertexBuffer.Num();
                for (int32 I=0;I<=Segments;++I)
                {
                    const double T=double(I)/Segments;
                    const FVector Joint=P+(D*(Span*T)+S*(Roll*T*T)+Up*(T*(Lift-Fall*T)))*L;
                    const FVector Axis=D*Span+S*(2.*Roll*T)+Up*(Lift-2.*Fall*T);
                    const FVector N=FVector::CrossProduct(Axis,S).GetSafeNormal();
                    const FVector Edge=S*(.58-.48*T);
                    const auto Tone=Green*float(.46+.61*T);
                    const int32 V=Out.Vertex(Joint-Edge,N,Tone*.87f);
                    Out.Vertex(Joint+Edge,N,Tone);
                    if (I) Out.Quad(V-2,V,V+1,V-1);
                }
                for (int32 I=1;I<Segments;++I)
                {
                    const double T=double(I)/Segments;
                    const double Taper=(1.-.78*T)*(.68+.44*FMath::Sin(3.14*T));
                    for (int32 J=0;J<2;++J)
                    {
                        const double Hand=J ? 1. : -1.;
                        const int32 Index=Start+2*I+J;
                        const FVector Root=FMath::Lerp(Out.Section.ProcVertexBuffer[Index].Position,
                            Out.Section.ProcVertexBuffer[Index+2].Position,J ? .36 : .04);
                        const double Curl=FMath::Sin(Facing+K*1.89+I*2.31+Hand*.63);
                        const double Width=L*(.033+.006*Curl)*Taper;
                        const FVector Aim=D*(.115+.086*T+.022*Curl)+
                            S*(Hand*(.31-.072*T+.023*Curl)+Roll*.26*T)+
                            Up*(.079-.16*T+.038*Curl-.052*Age);
                        Arc(Root,Aim*(L*Taper),Width,Width*1.04,Green*float(.58+.59*T+.12*Curl),Ground,5);
                    }
                }
                const FVector Tip=Out.Section.ProcVertexBuffer[Start+2*Segments].Position;
                Arc(Tip,(D*Span+S*(2.*Roll)+Up*(Lift-2.*Fall))*(L*.09),
                    L*.012,L*.008,Green,Ground,5);
            }
        }

        // CourtStone uses staggered 90 x 52 cm flags (QingjieCourt).
        // A short joint can run in only one direction at each half-tile.
        FVector GateJoint(FVector P)
        {
            const int32 Row=FMath::FloorToInt(P.Y/52.);
            const double Shift=(Row&1)*45.;
            const double X=90.*FMath::RoundToDouble((P.X+Shift)/90.)-Shift;
            const double Y=52.*FMath::RoundToDouble(P.Y/52.);
            const bool Short=FMath::Abs(P.X-X)<FMath::Abs(P.Y-Y);
            if (Short) P.X=X;
            else P.Y=Y;

            // A thin lip of trapped soil, with a dark throat under the stem.
            auto& Out=Layer[Ground];
            const FVector D=Short ? FVector(0.,1.,0.) : FVector(1.,0.,0.);
            const double Phase=P.X*.33+P.Y*.57;
            const double Length=14.+4.*FMath::Sin(Phase);
            const double Width=2.58+.82*FMath::Cos(Phase);
            const int32 Hub=Out.Vertex(P+Up*.46,Up,D,Dye(0x332D21),-3.,-3.);
            for (int32 I=0;I<8;++I)
            {
                const double A=Turn*I/8.;
                double Along=Length*FMath::Cos(A);
                if (Short) Along=FMath::Clamp(Along,Row*52.-P.Y-1.,(Row+1)*52.-P.Y+1.);
                const FVector Delta=D*Along+Side(D)*(Width*FMath::Sin(A));
                const double H=.54+.43*FMath::Sin(Phase+I*1.8);
                const FVector N=(Up+Delta*.052).GetSafeNormal();
                Out.Vertex(P+Delta*.51+Up*H,N,TangentFor(N),Dye(H>.82 ? 0x53562F : 0x53442E),-3.,-3.);
                Out.Vertex(P+Delta*(1.+.23*FMath::Cos(Phase+I*1.1))-Up*.36,N,TangentFor(N),Dye(0x5B4A36),-3.,-3.);
            }
            for (int32 I=0;I<8;++I)
            {
                const int32 J=Hub+1+I*2,K=Hub+1+((I+1)%8)*2;
                Out.Tri(Hub,J,K);
                Out.Quad(J,J+1,K+1,K);
            }
            ++Out.JointRoots;
            return P;
        }

        // A shallow ridge follows the mortar line. Both rims and both ends
        // sink into the paving so the shoulders break into separate patches.
        void JointSoil(FVector Foot,double R)
        {
            auto& Out=Layer[Ground];
            ++Out.Seams;
            ++Out.JointBeds;
            FRandomStream Local(137*int32(Foot.X)+int32(Foot.Y));
            auto Range=[&](double A,double B){return A+(B-A)*Local.FRand();};
            const int32 Half=FMath::RoundToInt(Foot.X/45.);
            const int32 Row=FMath::RoundToInt(Foot.Y/52.);
            const FVector P(45.*Half,52.*Row,0.);
            auto Ridge=[&](FVector D,double Begin,double End,double Width,int32 Steps)
            {
                const FVector S=Side(D);
                const double Phase=Range(0.,Turn);
                const int32 Start=Out.Section.ProcVertexBuffer.Num();
                for (int32 I=0;I<=Steps;++I)
                {
                    const double T=double(I)/Steps;
                    const FVector Q=P+D*FMath::Lerp(Begin,End,T);
                    const double Damp=FMath::Sin(T*3.14159265);
                    const double Lift=(2.23+.62*FMath::Cos(Phase+I*.76)+Range(-.32,.32))*Damp;
                    const double A=Width*(.15+Damp)*(.75+.24*FMath::Cos(Phase+I*.74)+Range(-.09,.09));
                    const double B=Width*(.14+Damp)*(.8+.27*FMath::Sin(Phase+I*.85)+Range(-.1,.1));
                    for (int32 K=-2;K<=2;++K)
                    {
                        const bool Edge=FMath::Abs(K)==2;
                        const double Across=K*(K<0 ? A : B)*(Edge ? .5 : .54);
                        const double H=Edge ? -.93 : Lift*(K==0 ? 1. : Range(.54,.91))-.19;
                        const FVector N=(Up+S*(K*.29)+D*Range(-.19,.19)).GetSafeNormal();
                        const auto Tint=Dye(Edge ? 0x554733 : K==0 ? 0x535731 :
                            Range(0.,1.)<.69 ? 0x68763A : 0x665137)*float(Range(.67,1.3));
                        const int32 J=Out.Vertex(Q+S*Across+Up*H,N,TangentFor(N),Tint,-3.,-3.);
                        if (I && K>-2) Out.Quad(J-6,J-1,J,J-5);
                    }
                }
                // Scatter chips of limestone and low moss cushions on the exposed edges.
                for (int32 I=1;I<Steps;++I)
                {
                    const int32 SideIndex=Local.FRand()<.5 ? 0 : 4;
                    const int32 K0=Start+I*5+SideIndex;
                    const FVector Edge=Out.Section.ProcVertexBuffer[K0].Position;
                    const FVector Inner=Out.Section.ProcVertexBuffer[K0+(SideIndex ? -1 : 1)].Position;
                    const FVector Rim=Inner.Z>0. ? FMath::Lerp(Edge,Inner,-Edge.Z/(Inner.Z-Edge.Z))-Up*.28 :
                        FVector(Inner.X,Inner.Y,-.28);
                    for (int32 J=0;J<3;++J)
                    {
                        const bool Rock=J==2;
                        const double UV=Rock ? -2. : -3.;
                        const double Size=Range(.79,Rock ? 3.5 : 6.1)*(J==0 ? 1. : .63);
                        const FVector Base=Rim+D*Range(-3.,3.)+S*((SideIndex ? 1. : -1.)*Range(-1.5,2.+3.*J));
                        const double Height=.36+Size*Range(.18,.4);
                        const auto Tint=Dye(Rock ? (I%3 ? 0x837867 : 0xAB9679) :
                            (I+J)%4 ? 0x657538 : 0x635134)*float(Range(.66,1.24));
                        const int32 Hub=Out.Vertex(Base+Up*Height,Up,D,Tint,UV,UV);
                        for (int32 K=0;K<6;++K)
                        {
                            const double Angle=Turn*K/6.+Phase+I;
                            const FVector Radial=D*FMath::Cos(Angle)+S*(.72*FMath::Sin(Angle));
                            const FVector N=(Up+Radial*.93).GetSafeNormal();
                            Out.Vertex(Base+Radial*(Size*Range(.76,1.31)),N,TangentFor(N),Tint*.48f,UV,UV);
                        }
                        for (int32 K=0;K<6;++K) Out.Tri(Hub,Hub+1+K,Hub+1+(K+1)%6);
                    }
                }
            };
            const double Direction=((Half^Row)&1) ? -1. : 1.;
            const double West=-R*Range(.76,1.28);
            const double East=R*Range(.87,1.36);
            Ridge({1.,0.,0.},West,East,R*.34,26);
            Ridge({0.,Direction,0.},-5.,Range(33.,52.),R*.23,11);
        }

        // Local centimetres measured from the front column line and the centre
        // of the road. The lamps sit at (-245, +/-695), the columns at 482 and 1060.
        void GateShade(double Sign)
        {
            struct FSite { double X,Y,Radius,Height,FernReach,Angle; };
            static constexpr FSite North[]={
                {56,635,65,42,69,2.6},{81,779,88,64,94,3.8},{22,896,71,37,0,.8},
                {-80,927,65,58,86,4.9},{-158,841,58,29,0,2.2},{-238,802,47,35,58,1.8}};
            static constexpr FSite South[]={
                {71,666,73,64,94,3.1},{39,810,84,43,0,1.3},{58,932,56,57,69,3.9},
                {-52,742,66,49,78,2.3},{-136,621,46,33,55,.4},{-213,583,48,28,0,1.9}};
#if !UE_BUILD_SHIPPING
            const int32 First=Layer[Ground].Section.ProcVertexBuffer.Num();
#endif
            const bool Joints=Variant().Taihen;
            auto Root=[&](FVector P){return Joints ? GateJoint(P) : P;};
            const auto& Sites=Sign>0 ? North : South;
            for (const auto& Site:Sites)
            {
                const FVector Foot(-29584.+Site.X,Sign*Site.Y,0.);
                const FVector Axis=Rad(Site.Angle);
                if (Joints) JointSoil(Foot,Site.Radius);
                else Stone(Foot,Site.Radius,.82,Pick(9.,15.),true,true);
                for (int32 I=0;I<3;++I)
                {
                    const FVector Q=Foot+Rad(Site.Angle+Phyllotaxis*I)*(Site.Radius*Pick(.28,.59));
                    Tuft(Root(Q),Site.Height*Pick(.65,1.14),false,true);
                }
                if (Site.FernReach>0.) LampFern(Root(Foot-Axis*11.),Site.FernReach,Site.Angle);
                Fleurette(Root(Foot+Axis*(Site.Radius*.41)),Site.Height*Pick(.74,1.12),Site.Angle);
                Understory(Foot,Site.Radius*1.09,Site.Angle,false,Joints);
                for (double Offset:{1.3,3.5})
                    Tuft(Root(Foot+Rad(Site.Angle+Offset)*(Site.Radius*.7)),Site.Height*.57);
            }
            // Shed leaves collect towards the edge of each bed, clear of the threshold.
            for (int32 I=0;I<22;++I)
            {
                const auto& Site=Sites[I%UE_ARRAY_COUNT(Sites)];
                const FVector Q=FVector(-29584.+Site.X,Sign*Site.Y,.42)+Rad(Pick(1.84,4.31))*Site.Radius;
                PavingLeaf(Q,Rad(I*1.04)*Pick(9.,17.)+Up*.48,Pick(2.4,4.2),1.06,Dye(I%4 ? 0x99672B : 0xC19D53));
            }
#if !UE_BUILD_SHIPPING
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")))
            {
                if (Joints)
                    UE_LOG(LogTemp,Display,TEXT("JC_TAIHEN_SIDE sign=%d roots=%d"),int32(Sign),Layer[Ground].JointRoots);
                const auto& Points=Layer[Ground].Section.ProcVertexBuffer;
                double Inner=1.e6,Top=0.;
                for (int32 I=First;I<Points.Num();++I)
                {
                    Inner=FMath::Min(Inner,Sign*Points[I].Position.Y);
                    Top=FMath::Max(Top,Points[I].Position.Z);
                }
                UE_LOG(LogTemp,Display,TEXT("JC_JIANSHI_SIDE sign=%d vertices=%d inner=%.2f top=%.2f"),
                    int32(Sign),Points.Num()-First,Inner,Top);
            }
#endif
        }

        // Run each inset parallel to a wall or pool lip. The lane-side
        // clusters are shallower so the stone thresholds stay readable.
        void Verge(FVector P,FVector Axis,double Span,double H)
        {
            const FVector Across=Side(Axis);
            for (int32 I=0;I<3;++I)
            {
                const FVector Foot=P+Axis*((I-1)*Span*.31)+Across*Pick(-8,8);
                Stone(Foot,Span*Pick(.14,.19),.83,Pick(5.,11.),true,true);
                for (int32 J=0;J<3;++J)
                {
                    const FVector Q=Foot+Axis*((J-1)*Span*.093)+Across*Pick(-19,19);
                    Tuft(Q,H*Pick(.51,1.22));
                }
                if (I!=1) Fern(Foot+Across*21.,H*Pick(.99,1.45));
                Fleurette(Foot-Across*24.,H*Pick(.8,1.07),I*2.3);
                if (Qingbo) Understory(Foot,Span*.164,I*2.17);
            }
            for (int32 I=0;I<11;++I)
            {
                const FVector Q=P+Axis*(Span*Pick(-.65,.57))+Across*Pick(38.,94.)+Up*.42;
                PavingLeaf(Q,Rad(I*1.04)*Pick(9.,17.)+Up*.48,Pick(2.4,4.2),1.06,Dye(I%4 ? 0x99672B : 0xC19D53));
            }
        }

        void Island(FVector P,double Scale,bool Flowers=false,bool Trunk=false,bool Fine=false,double Bank=0.)
        {
            if (Bank==0.) Stone(P,126*Scale,.77,13*Scale,true);
            else Stone(P,248*Scale,.55,13*Scale,true,false,Bank);
            const double A=Pick(0,Turn);
            for (int32 I=0;I<5;++I)
            {
                const double R=Scale*Pick(21,49);
                const FVector Ring=Rad(A+I*1.26)*(Pick(58,94)*Scale);
                // Fold the same five rocks along a curved edge. Retain the
                // seed sequence for all downstream roots and paving leaves.
                const double T=(I-2)*.5;
                const FVector Offset=Bank==0. ? Ring :
                    FVector(158*T*Scale+Ring.X*.24,Bank*Scale*(66*T*T-49*T-61)+Ring.Y*.27,0.);
                const FVector Q=P+Offset;
                Stone(Q,R,Pick(.65,.87),R*Pick(.39,.9)*(Trunk ? .51 : 1.));
                Tuft(Q+Rad(A+I*1.26+.6)*R,Scale*Pick(19,47),false,Fine);
            }
            // Move understory out of the trunk without perturbing the seed.
            const double Skirt=Trunk ? 1.54 : 1.;
            Shrub(Trunk ? P+Rad(A+.6)*(139*Scale) : P,Scale*Pick(72,109),Flowers,false,Bank!=0.);
            Fern(P+(Bank==0. ? Rad(A+1.)*(77*Scale*Skirt) : FVector(-94,-61*Bank,0)*Scale),Scale*52,Fine);
            Fern(P+(Bank==0. ? Rad(A-1.8)*(75*Scale*Skirt) : FVector(118,-52*Bank,0)*Scale),Scale*41,Fine);
            if (Trunk) RootBed(P,154*Scale,A,Fine);
            if (Qingbo) Understory(P,136.*Scale,A,Fine);
        }

        // Joints of course zero in tingying_shore._wall(side=3). The fixed
        // coping is 43-46 cm deep, with a bevel under the top at Z=150.
        // Five raised ribs follow the two actual arcs of the fan.
        static void DryVeins(FBatch& Batch,int32 First)
        {
            const auto& V=Batch.Section.ProcVertexBuffer;
            const auto Gold=Dye(0xE8BF69);
            for (int J:{2,5,7,11,14})
            {
                const int32 Inner=First+5+2*J;
                const FVector Root=V[First+4].Position;
                const FVector Mid=V[Inner].Position,Tip=V[Inner+1].Position;
                const FVector Across=Side(Tip-Root).GetSafeNormal();
                const int32 Start=V.Num();
                for (int I=0;I<3;++I)
                {
                    const FVector Centre=I==0 ? FMath::Lerp(Root,Mid,.34) :
                        I==1 ? Mid : FMath::Lerp(Mid,Tip,.85);
                    const FVector N=V[I ? Inner+I-1 : First+4].Normal;
                    const FVector Span=Across*(I==1 ? .075 : .038);
                    const auto Tint=Gold*(I==2 ? .64f : .91f);
                    Batch.Vertex(Centre-Span+N*.036,N,Tint);
                    Batch.Vertex(Centre+Span+N*.036,N,Tint);
                }
                Batch.Quad(Start,Start+2,Start+3,Start+1);
                Batch.Quad(Start+2,Start+4,Start+5,Start+3);
            }
        }

        // Loose leaves gather against the terrace foot and the lip of the
        // raised shore paving. Leave the bronze route and the dial exposed.
        void WindLitter()
        {
            auto& Batch=Layer[Ground];
            FRandomStream Stream(93516);
            auto Sample=[&](double Lo,double Hi){ return Lo+(Hi-Lo)*Stream.FRand(); };
            struct FDrift { double X,Y,Heading,Span; };
            constexpr FDrift Sites[]={
                {-3705.,-907.,-.24,1.18},{-3688.,-1071.,-.76,1.56},
                {-3532.,-625.,.49,.84},{-3460.,-697.,-1.24,1.12},
                {-3446.,-1056.,-.97,.91},{-3525.,-1264.,-1.42,1.77},
                {-3636.,-1373.,-.37,1.31},{-3638.,-1695.,-.62,1.72},
                {-3108.,-592.,-1.48,1.21},{-3108.,-1189.,-1.38,.95},
                {-3234.,-1318.,-1.58,1.15},{-3228.,-1555.,-1.46,1.82}};
            constexpr double Trail[][6]={{-32.,-6.,-11.,7.,25.,32.},{-31.,-21.,-13.,2.,9.,43.},{-32.,-9.,0.,6.,17.,28.}};
            constexpr double SideStep[][6]={{-7.,7.,-15.,13.,-8.,-3.},{2.,-14.,9.,-8.,4.,15.},{3.,-10.,-18.,0.,17.,-7.}};
            constexpr uint32 Dyes[]={0x92602D,0xAC793D,0x937747,0x805630,0x917C3A};
#if !UE_BUILD_SHIPPING
            int32 Bad=0,Fans=0,Tips=0;
            double MinGap=1.e6,Height=0.;
            const int32 Index=Batch.Section.ProcIndexBuffer.Num();
#endif
            for (int32 SiteId=0;SiteId<UE_ARRAY_COUNT(Sites);++SiteId)
            {
                const auto& Site=Sites[SiteId];
                const int Pattern=SiteId%3;
                const bool Raised=Site.X> -3300.;
                const double Surface=Raised ? 153. : 150.;
                const FVector Centre(Site.X,Site.Y,Surface+.12);
                const FVector D=Rad(Site.Heading);
                for (int32 I=0;I<6;++I)
                {
                    const double T=Trail[Pattern][I]*Site.Span+Sample(-3.,3.);
                    const double Lateral=SideStep[Pattern][I]+Sample(-5.,5.);
                    const FVector Root=Centre+D*T+Side(D)*Lateral;
                    const int32 Start=Batch.Section.ProcVertexBuffer.Num();
                    if (I==1 || I==4)
                    {
                        GinkgoFan(Batch,Stream,Root,false,INDEX_NONE,Surface);
                        DryVeins(Batch,Start);
                    }
                    else
                    {
                        const FVector Axis=Rad(Site.Heading+Sample(-1.42,1.42));
                        const double Length=Sample(7.,14.);
                        const double Width=Sample(1.1,3.2);
                        Fallen(Root,Axis*Length,Width,Dye(Dyes[Stream.RandHelper(UE_ARRAY_COUNT(Dyes))]),Surface,1.82);
                    }
#if !UE_BUILD_SHIPPING
                    const auto& Points=Batch.Section.ProcVertexBuffer;
                    const bool Fan=I==1 || I==4;
                    if (Fan) ++Fans;
                    if (Points.Num()-Start!=(Fan ? DriftVerticesPerLeaf+30 : 21)) ++Bad;
                    double Low=1.e6,High=0.;
                    for (int32 J=Start;J<Points.Num();++J)
                    {
                        const FVector& P=Points[J].Position;
                        const double Gap=FVector::Dist2D(P,FVector(-3210.,-910.,0.))-186.4;
                        MinGap=FMath::Min(MinGap,Gap);
                        Low=FMath::Min(Low,P.Z-Surface);
                        High=FMath::Max(High,P.Z-Surface);
                        if (P.ContainsNaN() || Points[J].Normal.ContainsNaN() || Gap<8. ||
                            (P.Y> -734. && FMath::Abs(P.X+3210.)<47.) ||
                            (Raised ? P.X< -3276.5 || P.X> -3003.5 || P.Y> -480. ||
                               FMath::Fmod(-480.-P.Y,307.)>304. : P.X> -3300. || P.Y> -420.))
                            ++Bad;
                    }
                    if (Low<.015 || Low>.15 || High<=Low || High>4.) ++Bad;
                    if (High>.2) ++Tips;
                    Height=FMath::Max(Height,High);
#endif
                }
                if (Pattern!=0)
                {
                    // A snapped shoot and three small curled fragments break
                    // the long axis of the drift. Keep them below the hero's sole.
#if !UE_BUILD_SHIPPING
                    const int32 TwigStart=Batch.Section.ProcVertexBuffer.Num();
#endif
                    const FVector Axis=Rad(Site.Heading+(Pattern==1 ? .95 : -.73));
                    const FVector A=Centre-Axis*11.+Up*.21;
                    const FVector B=Centre+Up*.39;
                    const FVector C=Centre+Axis*7.5+Side(Axis)*1.9+Up*.035;
                    const FVector E=Centre+Axis*3.5-Side(Axis)*3.7+Up*.02;
                    const auto Umber=Dye(0x714624);
                    Stem(A,B,.28,.19,Umber,Ground);
                    Stem(B,C,.19,.09,Umber,Ground);
                    Stem(B,E,.17,.085,Umber,Ground);
                    for (int J=0;J<3;++J)
                    {
                        const FVector Head=Rad(Site.Heading+J*Phyllotaxis);
                        const FVector Start=Centre+Head*(6.+3.*J);
                        Fallen(Start,Head*(4.6+J),1.18,Dye(Dyes[J]),Surface,1.65);
                    }
#if !UE_BUILD_SHIPPING
                    const auto& Pieces=Batch.Section.ProcVertexBuffer;
                    for (int32 J=TwigStart;J<Pieces.Num();++J)
                    {
                        const FVector& P=Pieces[J].Position;
                        const double Gap=FVector::Dist2D(P,FVector(-3210.,-910.,0.))-186.4;
                        MinGap=FMath::Min(MinGap,Gap);
                        if (P.ContainsNaN() || Pieces[J].Normal.ContainsNaN() ||
                            FVector::Dist2D(P,Centre)>22. || P.Z<Surface || P.Z>Surface+2.) ++Bad;
                    }
#endif
                }
            }
#if !UE_BUILD_SHIPPING
            UE_LOG(LogTemp,Display,TEXT("JC_JIYE sites=%d fans=%d tips=%d tris=%d gap=%.2f height=%.3f invalid=%d"),
                int(UE_ARRAY_COUNT(Sites)),Fans,Tips,(Batch.Section.ProcIndexBuffer.Num()-Index)/3,MinGap,Height,Bad);
#endif
        }

        void SouthCoping()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(65021));
            struct FJoint { double X,Y,Span,Drop; };
            constexpr FJoint Sites[]={
                {-2656,-2954,24,36},{-2452,-2954,12,16},{-2087,-2954,32,38},
                {-1665,-2953,21,26},{-1485,-2955,11,19},{-1283,-2956,18,29},
                {-1048,-2954,13,24},{1010,-2954,17,22},{1365,-2954,24,38},
                {1518,-2954,14,24},{1715,-2953,31,32},{1855,-2955,12,16},
                {2057,-2955,26,40},{2365,-2954,17,25},{2500,-2954,29,36},
                {2662,-2954,12,17}};
            auto& Bed=Layer[Grove];
            const FVector Along(1.,0.,0.),Face(0.,1.,0.);
#if !UE_BUILD_SHIPPING
            const int Start=Bed.Section.ProcVertexBuffer.Num(),Before=Bed.Section.ProcIndexBuffer.Num();
#endif
            // Rounded lobes bridge the open joint. Each skirt ends inside
            // the masonry. Use the static moss UV lane of the existing batch.
            auto Lobe=[&](FVector P,double W,double H,double Rise,FLinearColor Tint)
            {
                constexpr int N=9;
                const int Hub=Bed.Vertex(P+Face*Rise,Face,Along,Tint,-3.,-3.);
                for (int J=0;J<N;++J)
                {
                    const double A=Turn*(J+Pick(-.16,.16))/N;
                    const double U=FMath::Cos(A),V=FMath::Sin(A);
                    const FVector Q=(Along*(W*U)-Up*(H*V))*Pick(.84,1.15);
                    const FVector Normal=(Face+(Along*U-Up*V)*.78).GetSafeNormal();
                    Bed.Vertex(P+Q*.69+Face*Rise*Pick(.44,.86),Normal,TangentFor(Normal),
                        Tint*float(Pick(.64,1.18)),-3.,-3.);
                    Bed.Vertex(P+Q-Face*4.,Normal,TangentFor(Normal),Tint*.32f,-3.,-3.);
                }
                for (int J=0;J<N;++J)
                {
                    const int A=Hub+2*J+1,B=Hub+2*((J+1)%N)+1;
                    Bed.Tri(Hub,A,B);
                    Bed.Quad(A,A+1,B+1,B);
                }
            };
            for (const auto& S:Sites)
            {
                const FVector Root(S.X,S.Y,149.);
                const auto Tint=Dye(Pick(0.,1.)>.5 ? 0x64743B : 0x4D6032);
                for (int J=-1;J<=1;++J)
                {
                    const double W=S.Span*Pick(.39,.68);
                    const auto P=Root+Along*(S.Span*J*.55);
                    MossCushion(P-Face*Pick(7.,13.),Along,W,Pick(3.2,6.4));
                    Lobe(P-Up*Pick(3.,7.),W,Pick(4.,8.),Pick(2.8,5.7),Tint);
                }
                for (int J=1;J<=5;++J)
                {
                    const double T=J/5.;
                    const auto P=Root-Up*(3.+S.Drop*T)+Along*Pick(-3.,3.);
                    Lobe(P,(.21-.13*T)*S.Span+2.,S.Drop*Pick(.12,.21),
                        Pick(2.8,5.)-T,Tint*float(1.-.50*T));
                }
            }
#if !UE_BUILD_SHIPPING
            int Invalid=0;
            for (int I=Start;I<Bed.Section.ProcVertexBuffer.Num();++I)
            {
                const auto& V=Bed.Section.ProcVertexBuffer[I];
                const auto& P=V.Position;
                if (P.ContainsNaN() || V.Normal.ContainsNaN() || V.UV0.X!=-3. ||
                    FMath::Abs(P.X)<970. || FMath::Abs(P.X)>2710. ||
                    P.Y< -2990. || P.Y> -2942. || P.Z<96. || P.Z>162.) ++Invalid;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_TAIXI beds=%d tris=%d invalid=%d"),
                int(UE_ARRAY_COUNT(Sites)),(Bed.Section.ProcIndexBuffer.Num()-Before)/3,Invalid);
#endif
        }

        // Keep low plants against the two foundations. The step collision
        // and the flat line to the wind eye stay completely clear.
        // The six north steps are 620 cm wide. Root plants in the separate
        // 230 cm coping blocks on either side, never on the walkable treads.
        void NorthCoping()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(94365));
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int32 Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const FVector Along(1.,0.,0.),Out(0.,-1.,0.);
            struct FJoint { double X,Span,Height; int Trails; };
            // Alternate small dry seams with two deeper spilling pockets.
            const FJoint Sites[]={
                {-936.,42.,54.,3},{-705.,31.,25.,0},{-489.,22.,36.,1},
                {477.,18.,21.,0},{674.,46.,59.,4},{918.,27.,28.,1}
            };
            for (const auto& Site:Sites)
            {
                const FVector Root(Site.X,FMath::Abs(Site.X)>840. ? 2963. : 2979.,149.);
                const double H=Site.Height;
                for (int J=-1;J<=1;++J)
                {
                    const FVector P=Root+Along*(Site.Span*J*.78)-Out*Pick(0.,10.);
                    const double R=Site.Span*Pick(.38,.65);
                    MossCushion(P,Along,R,Pick(3.,7.));
                    Stone(P-Along*(R*.41),R*.55,.68,Pick(4.,9.),true);
                    if (!J && H>30.) Fern(P,H*.88,true);
                    for (int K=0;K<15;++K)
                    {
                        const auto D=Rad(K*Phyllotaxis+J);
                        const double Size=H*Pick(.54,1.11)*(J ? .71 : 1.);
                        const double Spread=Pick(.19,1.);
                        const auto Run=D*Spread*Size+Up*Size*(1.-Spread*1.21);
                        const auto Hue=Dye(K==6 ? 0xAC8740 : K%2 ? 0x688142 : 0x445F31);
                        Arc(P+D*Pick(.4,4.),Run,Pick(1.35,2.71),Size*.43,Hue,Ground,6);
                    }
                    // The slender blades alone project below one pixel from
                    // mid-bridge. A folded basal rosette holds the silhouette.
                    for (int K=0;K<8;++K)
                    {
                        const double A=K*Phyllotaxis+.77*J+.02*Site.X;
                        const FVector D=Rad(A);
                        const double L=H*(J ? .78 : 1.08)*(.75+.24*FMath::Cos(A*.63));
                        const auto Hue=Dye(K%3 ? 0x738C42 : 0x486A36);
                        const double Spread=.66+.25*FMath::Sin(A*.73);
                        Leaf(P+D*2.,L*(D*Spread+Up*(.92-Spread)),L*.128,L*.39,Hue);
                    }
                }
                // A curved stem crosses the lip before turning down. Folded
                // leaf pairs attach at the segment joints, with shorter tips.
                for (int J=0;J<Site.Trails;++J)
                {
                    const double Drift=Pick(-26.,26.),Drop=H*Pick(.81,1.89);
                    FVector P=Root+Along*Site.Span*((J+.5)/Site.Trails-.5)*1.65;
                    const FVector Origin=P;
                    for (int K=1;K<=12;++K)
                    {
                        const double T=K/12.;
                        const FVector Q=Origin+Out*(26.*(1.-FMath::Pow(1.-T,6.))+3.*FMath::Sin(8.*T+J))
                            +Along*(T*Drift+3.*FMath::Sin(9.*T))+Up*(30.*T*(1.-T)-Drop*T*T);
                        Stem(P,Q,.79-.49*T,.74-.49*T,Dye(0x514B27),Grove,4);
                        for (double Sign:{-1.,1.})
                        {
                            const double L=Pick(11.,19.)*(1.-.34*T*T);
                            const FVector D=Along*Sign*Pick(.53,1.)+Out*Pick(.22,.92)+Up*Pick(-.84,.24);
                            const auto Colour=Dye(K%3 ? 0x557437 : 0x729245)*float(.78+.4*T);
                            Leaf(Q,L*D,L*.35,L*.28,Colour);
                        }
                        P=Q;
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int32 Bad=0;
            double Margin=9999.,Low=9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    const double X=FMath::Abs(Q.Position.X);
                    Margin=FMath::Min(Margin,X-310.);
                    Low=FMath::Min(Low,Q.Position.Z);
                    if (Q.Position.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        X<370. || X>1100. || Q.Position.Y<2860. || Q.Position.Y>3100. ||
                        Q.Position.Z<15. || Q.Position.Z>240.) ++Bad;
                }
            }
            const int32 Count=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_BEIYIN beds=%d tris=%d margin=%.2f low=%.2f invalid=%d"),
                int(UE_ARRAY_COUNT(Sites)),Count,Margin,Low,Bad);
#endif
        }

        // Follow the lowest measured span of this tree. The thick end begins
        // inside the flare. Both the main root and its fork end below grade.
        void GinkgoFeet(FVector P)
        {
            auto& Wood=Layer[Bark];
            FVector Lean=Wood.GinkgoAxis.Last(3)-P;
            Lean.Z=0.;
            const double Start=FMath::Atan2(Lean.Y,Lean.X);
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(int32(P.X)*43+int32(P.Y)));
#if !UE_BUILD_SHIPPING
            const int32 BarkStart=Wood.Section.ProcVertexBuffer.Num();
            const int32 MossStart=Layer[Grove].Section.ProcVertexBuffer.Num();
            const int32 Before=Wood.Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const auto BarkTint=Dye(0x705442);
            for (int32 L=0;L<5;++L)
            {
                const FVector Out=Rad(Start+L*Turn/5.+Pick(-.11,.11));
                const FVector Across=Side(Out);
                const double Length=Pick(92.,128.);
                const double Sway=Pick(-19.,19.);
                const double Lift=Pick(43.,63.);
                auto Main=[&](double T)
                {
                    const double H=Lift*FMath::Square(1.-T)+8.*FMath::Sin(3.4*T)-5.*T;
                    return P+Out*(12.+Length*T)+Across*(Sway*FMath::Sin(T*4.1))+
                        Lean*(.32*FMath::Square(1.-T))+Up*H;
                };
                auto Grow=[&](auto Path,int32 Steps,int32 Sides,double Width)
                {
                    double V=0.;
                    FVector Last=Path(0.);
                    for (int32 I=0;I<=Steps;++I)
                    {
                        const double T=double(I)/Steps;
                        const FVector Q=Path(T);
                        const FVector D=(Path(T+.01)-Path(T-.01)).GetSafeNormal();
                        const FVector B=Side(D).GetSafeNormal();
                        const FVector N=FVector::CrossProduct(D,B);
                        const double R=Width*(.12+.88*FMath::Square(1.-T));
                        V-=(Q-Last).Size()/187.;
                        Last=Q;
                        for (int32 J=0;J<=Sides;++J)
                        {
                            const double U=double(J)/Sides,A=Turn*U;
                            const double Ridge=FMath::Cos(3.*A+T*3.2+L);
                            const FVector Face=B*FMath::Cos(A)+N*FMath::Sin(A);
                            const FVector Normal=(Face+D*(Width*.009*(1.-T))).GetSafeNormal();
                            const double Light=.49+.22*Face.Z+.08*Ridge+.08*(1.-T);
                            const int32 K=Wood.Vertex(Q+Face*(R*(1.+.115*Ridge)),Normal,
                                FVector::CrossProduct(D,Face),BarkTint*float(Light),U*Width*.032,V);
                            if (I && J) Wood.Quad(K-Sides-2,K-Sides-1,K,K-1);
                        }
                    }
                };
                Grow(Main,10,10,19.);
                const double Sign=L%2 ? 1. : -1.;
                const FVector Branch=Main(.39);
                const FVector Tip=P+Out*(Length*.88)+Across*(Sign*49.)-Up*5.;
                auto ForkPath=[&](double T)
                {
                    return FMath::Lerp(Branch,Tip,T)+Out*(12.*FMath::Sin(T*3.14159));
                };
                Grow(ForkPath,6,6,7.);
                for (int32 I=0;I<2;++I)
                {
                    FVector Foot=Main(.55+.18*I)+Across*((I ? -1. : 1.)*Sign*9.);
                    Foot.Z=P.Z+(I ? 4. : 8.);
                    MossCushion(Foot,Out,Pick(10.,17.),Pick(3.8,7.6));
                }
            }
#if !UE_BUILD_SHIPPING
            int32 Bad=0;
            double Reach=0.,Peak=0.;
            for (ELayer Id:{Bark,Grove})
            {
                const auto& Vertices=Layer[Id].Section.ProcVertexBuffer;
                for (int32 J=Id==Bark ? BarkStart : MossStart;J<Vertices.Num();++J)
                {
                    const auto& V=Vertices[J];
                    if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero()) ++Bad;
                    Reach=FMath::Max(Reach,FVector::Dist2D(P,V.Position));
                    Peak=FMath::Max(Peak,V.Position.Z-P.Z);
                }
            }
            const int32 Tris=(Wood.Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_XINGGEN x=%.0f y=%.0f tris=%d radius=%.1f peak=%.1f invalid=%d"),
                P.X,P.Y,Tris,Reach,Peak,Bad);
#endif
        }

        // Preserve the planting stream and the cypress collision axes.
        void SouthAutumn(FVector P,double H)
        {
#if !UE_BUILD_SHIPPING
            int32 First[LayerCount]={},Index[LayerCount]={};
            for (ELayer Id:{Bark,Grove,Sprays})
            {
                First[Id]=Layer[Id].Section.ProcVertexBuffer.Num();
                Index[Id]=Layer[Id].Section.ProcIndexBuffer.Num();
            }
            const int32 Axes=Layer[Bark].BoleAxis.Num();
#endif
            Tree<true>(P,H,false,true);
#if !UE_BUILD_SHIPPING
            int32 Bad=0;
            double Low=9999.,High=0.;
            for (ELayer Id:{Bark,Grove,Sprays})
            {
                const auto& Section=Layer[Id].Section;
                Index[Id]=(Section.ProcIndexBuffer.Num()-Index[Id])/3;
                for (int32 J=First[Id];J<Section.ProcVertexBuffer.Num();++J)
                {
                    const auto& V=Section.ProcVertexBuffer[J];
                    if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Normal.IsNearlyZero()) ++Bad;
                    if (Id==Sprays)
                    {
                        Low=FMath::Min(Low,V.Position.Z);
                        High=FMath::Max(High,V.Position.Z);
                    }
                }
            }
            UE_LOG(LogTemp,Display,TEXT("JC_XINGWAN x=%.0f y=%.0f bark=%d grove=%d sprays=%d low=%.1f high=%.1f axes=%d invalid=%d"),
                P.X,P.Y,Index[Bark],Index[Grove],Index[Sprays],Low,High,Layer[Bark].BoleAxis.Num()-Axes,Bad);
#endif
            if (Variant().Xinggen) GinkgoFeet(P);
        }

        void ShallowFan(FVector Root,FVector Along,FVector In,double H,bool Lane=false)
        {
            // Partly submerged gravel, with a sheltered moss shoulder
            // on the larger stone. The water plane is at local Z=3.2.
            const double Rise=8.+.16*H;
            // Root the lane rushes in the dark silt just beside the toe,
            // leaving the stone's upper surface clear of the tallest stems.
            const double Offset=FMath::Sin(Root.X*.73)>0. ? 1. : -1.;
            const FVector Foot=Lane ? Root+Along*(Offset*(15.+H*.17))-In*7. : Root;
            Stone(Foot,14.+H*.24,.87,Lane ? Rise*.55 : Rise);
            if (Lane) MossCushion(Root+Up*1.8,Along,14.+.18*H,5.);
            else MossCushion(Root+Up*(Rise*.78),Along,9.+.16*H,4.);
            for (double S:{-1.,1.})
            {
                const FVector Toe=Root+Along*(S*Pick(19.,33.))+In*Pick(6.,21.);
                Stone(Toe,Pick(12.,21.),.82,Pick(10.,24.),true);
            }
            // Short outward blades droop over the water. A taller tier
            // emerges between them, with a folded cross-section and rib UV.
            for (int J=0;J<18;++J)
            {
                const double F=J/17.,A=Phyllotaxis*J+Pick(-.27,.27);
                const FVector D=Along*FMath::Cos(A)+In*FMath::Sin(A);
                const FVector P=Root+D*(3.+8.*F)+In*4.+Up*4.;
                const double L=H*Pick(.79,1.12);
                const auto C=Dye(J==15 || J==17 ? 0xAA8D46 : J%3 ? 0x72863E : 0x45672E);
                Sedge(P,(D*(.17+.67*F)+Up*(1.06-.97*F))*L,
                      Pick(1.23,2.31),(.12+.27*F)*L,C,6,true);
            }
            if (H>=50.)
            {
                for (double S:{-1.,1.})
                {
                    const FVector P=Root+Along*(6.*S)+In*8.;
                    const FVector Q=P+Up*(H*Pick(.98,1.21))+Along*(S*Pick(5.,14.));
                    const FVector Axis=(Q-P).GetSafeNormal();
                    Stem(P,Q,.78,.43,Dye(0x7B8040),Ground);
                    Stem(Q,Q+Axis*10.,1.65,1.24,Dye(0x814926),Ground,7);
                    Stem(Q+Axis*10.,Q+Axis*12.,1.24,.22,Dye(0xA16D3D),Ground,7);
                }
            }
        }

        // Window recesses behind the front colonnade. Leave the line of
        // sight to the ring and the path between the two pillars open.
        void WindowFerns(double Sign)
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(Sign>0. ? 31724 : 31781));
#if !UE_BUILD_SHIPPING
            const int Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const FVector Along(0.,Sign,0.);
            // Gather two crowns at a wet joint and leave a long stretch
            // of bare paving before the third. Stagger the two sides.
            struct FSite { double South,North,Depth,Reach; };
            constexpr FSite Sites[]={{572.,962.,44.,39.},{634.,890.,25.,23.},{898.,655.,49.,46.}};
            for (const auto& Site:Sites)
            {
                const FVector Root(-6585.5-Site.Depth,Sign*(Sign>0. ? Site.North : Site.South),1.35);
                MossCushion(Root,Along,Site.Reach*.74,3.1);
                LampFern(Root+Up*1.3,Site.Reach,Pick(0.,Turn));
                const FVector Heel(-6598.5,Root.Y+Pick(-11.,11.),1.3);
                MossCushion((Root+Heel)*.5,FVector::ForwardVector,Site.Depth*.54,2.6);
                for (double S:{-1.,1.})
                {
                    const FVector Edge=Heel+Along*(S*Pick(19.,35.));
                    MossCushion(Edge,Along,Pick(14.,19.),2.3);
                    Stone(Edge-FVector(Pick(9.,14.),0.,0.),Pick(4.,9.),.67,Pick(2.4,5.));
                    if (S*Sign>0.) Tuft(Edge-FVector(7.,0.,0.),Pick(18.,29.),false,true);
                }
            }
#if !UE_BUILD_SHIPPING
            double Near=0.,High=0.,Wall=-7000.;
            int Bad=0;
            for (int Id:{Ground,Grove})
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int I=Start[Id];I<V.Num();++I)
                {
                    const FVector P=V[I].Position;
                    Near=FMath::Max(Near,-P.X);
                    Wall=FMath::Max(Wall,P.X);
                    High=FMath::Max(High,P.Z);
                    if (P.ContainsNaN() || !V[I].Normal.IsNormalized() || P.X< -6700. || P.X> -6578. ||
                        P.Y*Sign<495. || P.Y*Sign>1055.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_XIANCHU_FERN side=%d tufts=3 faces=%d extent=%.1f high=%.1f wall=%.2f invalid=%d"),
                Sign>0. ? 1 : -1,Tris,Near,High,-6578.-Wall,Bad);
#endif
        }

        // Plant just inside the inner coping. The water shader reads the
        // same paired sites in world centimetres (X, absolute Y, height).
        void LaneRushes(double Sign)
        {
            const bool North=Sign>0.;
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(North ? 30183 : 72031));
            constexpr int Sites[][6]={
                {-14346,743,32, -14452,746,39},
                {-14240,771,66, -14346,767,62},
                {-14134,750,41, -13710,745,27},
                {-13392,749,35, -13604,758,41},
                {-13286,760,47, -12332,764,59},
                {-12014,745,34, -12226,744,33},
                {-11908,776,62, -11271,746,43},
                {-11484,749,26, -11166,764,32}};
#if !UE_BUILD_SHIPPING
            const int Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const FVector Along(1,0,0),In(0,Sign,0);
            for (const auto& Pair:Sites)
            {
                const int* Site=Pair+(North ? 0 : 3);
                const FVector Root(double(Site[0]),Sign*Site[1],2.);
                ShallowFan(Root,Along,In,Site[2],true);
                const FVector Joint(Root.X,Sign*705.,18.1);
                MossCushion(Joint,Along,Pick(9.,18.),3.2);
                for (int J=0;J<7;++J)
                {
                    const FVector StemBase=Joint+Along*Pick(-6.,6.)+Up;
                    const FVector Tip=In*Pick(9.,27.)+Along*Pick(-20.,20.)-Up*Pick(3.,13.);
                    Sedge(StemBase,Tip,Pick(.83,1.42),Pick(5.,12.),Dye(J%3 ? 0x728C3B : 0x9B8941),5,true);
                }
            }
#if !UE_BUILD_SHIPPING
            double Inside=1.e6,Outside=0.,Top=0.;
            int Wet=0,Bad=0;
            for (int Id:{Ground,Grove})
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int I=Start[Id];I<V.Num();++I)
                {
                    const auto& Pt=V[I];
                    const FVector P=Pt.Position;
                    Inside=FMath::Min(Inside,Sign*P.Y);
                    Outside=FMath::Max(Outside,Sign*P.Y);
                    Top=FMath::Max(Top,P.Z);
                    if (P.Z<3.2) ++Wet;
                    if (P.ContainsNaN() || !Pt.Normal.IsNormalized() || P.X< -14550. || P.X> -11050. ||
                        Sign*P.Y<685. || Sign*P.Y>855.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_TINGJING bank=%d sites=%d tris=%d wet=%d inside=%.1f outside=%.1f high=%.1f invalid=%d"),
                North ? 1 : -1,int(UE_ARRAY_COUNT(Sites)),Tris,Wet,Inside,Outside,Top,Bad);
#endif
        }

        // The end course is eight blocks over 802 cm. Leave open intervals
        // between fans for lily reflections and the original coping profile.
        void PondEnd(double Sign)
        {
            const bool North=Sign>0.;
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(North ? 88343 : 39107));
#if !UE_BUILD_SHIPPING
            const int Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const FVector Along(0,Sign,0),In(-1,0,0);
            const bool Cluster=Variant().Tingli;
            const int Sites[][3]={{777,26,34},{821,50,64},{864,29,43},{1028,25,27},
                                  {1231,31,45},{1281,53,75},{1323,25,32},{1461,28,39}};
            for (const auto& Site:Sites)
            {
                const double Y=North ? Site[0] : 2220.-Site[0];
                const FVector P(-10466.5-Site[1],Sign*Y,2.);
                ShallowFan(P,Along,In,Site[2]*Pick(.87,1.09));
                // Scatter flat, mostly submerged toes on the inward side.
                for (int I=0;I<4;++I)
                {
                    const FVector Toe=P+In*Pick(18.,52.)+Along*Pick(-29.,33.)-Up*1.6;
                    if (!Cluster)
                    {
                        Stone(Toe,Pick(5.,15.),Pick(.55,.89),Pick(4.,9.));
                        continue;
                    }
                    // Keep the same draws per stone. Overlap the shoulders,
                    // then let the outer gravel fall just below the water.
                    const FVector Jitter=(Toe-P-In*35.+Up*1.6)*.14;
                    const double SideSign=Site[0]%2 ? 1. : -1.;
                    const double Offset[]={0.,-15.,12.,-3.};
                    const double Reach[]={23.,32.,36.,46.};
                    const double Radius[]={17.,11.,10.,8.};
                    const double Height[]={10.,7.,5.,3.};
                    const FVector Q=P+Jitter+In*Reach[I]+Along*(SideSign*Offset[I])-Up*1.6;
                    Stone(Q,Radius[I]*Pick(.91,1.12),Pick(.66,.94),Height[I]*Pick(.9,1.08));
                }
                if (Cluster)
                {
                    // A separate stream preserves the existing reed and seam silhouettes.
                    TGuardValue<FRandomStream> ClumpSeed(Seed,FRandomStream(Site[0]+(North ? 313 : 922)));
                    const FVector Crown=P+In*22.+Up*6.6;
                    MossCushion(Crown,Along,Pick(8.,11.),2.8);
                    const FVector BasePoint=P+In*18.+Along*Pick(-6.,6.)+Up*3.;
                    for (int J=0;J<7;++J)
                    {
                        const double A=Phyllotaxis*J+Pick(-.41,.41);
                        const FVector Axis=Along*FMath::Sin(A)+In*FMath::Cos(A);
                        const double Length=Pick(14.,27.)+.11*Site[2];
                        const FVector Tip=In*8.+Axis*Length+Up*(J<2 ? Pick(11.,22.) : Pick(-2.,6.));
                        Sedge(BasePoint+Axis*3.,Tip,Pick(.74,1.51),Pick(6.,14.),
                            Dye(J==6 ? 0x967440 : J%2 ? 0x7D8F45 : 0x516E3C),5,true);
                    }
                }
            }
            for (int J:{-3,-1,1,2})
            {
                const FVector Joint(-10460.,Sign*(1110.+(North ? J : -J)*100.25),18.1);
                MossCushion(Joint,Along,Pick(12.,21.),4.);
                MossCushion(Joint-In*13.,Along,10.,3.);
                for (int K=0;K<9;++K)
                {
                    const FVector Root=Joint+Along*Pick(-7.,7.)+Up;
                    const FVector D=In*Pick(12.,27.)+Along*Pick(-22.,22.)-Up*Pick(2.,12.);
                    Sedge(Root,D,Pick(.8,1.5),Pick(6.,15.),Dye(K%3 ? 0x68863B : 0x91863C),5,true);
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0,Submerged=0;
            double High=0.,Low=9999.,Front=-99999.;
            for (int Id:{Ground,Grove})
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int I=Start[Id];I<V.Num();++I)
                {
                    const auto& Pt=V[I];
                    const FVector Q=Pt.Position;
                    Low=FMath::Min(Low,Q.Z);
                    High=FMath::Max(High,Q.Z);
                    Front=FMath::Max(Front,Q.X);
                    if (Q.Z<3.2) ++Submerged;
                    if (Q.ContainsNaN() || Pt.Normal.ContainsNaN() || Pt.Normal.IsNearlyZero() ||
                        Q.X< -10625. || Q.X> -10423. || Q.Y*Sign<709. || Q.Y*Sign>1511.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_CHIJIAO bank=%d tris=%d submerged=%d low=%.1f high=%.1f front=%.1f invalid=%d"),
                North ? 1 : -1,Tris,Submerged,Low,High,Front,Bad);
            if (Cluster)
                UE_LOG(LogTemp,Display,TEXT("JC_TINGLI bank=%d groups=%d tris=%d"),North ? 1 : -1,
                    int(UE_ARRAY_COUNT(Sites)),Tris-7040);
#endif
        }

        // Third gauge pool. Set separate root clumps into the shallow shelf
        // behind the near coping, turning the last two around the east corner.
        void ArchShallows()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(128067));
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int32 Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            struct FSite { double X,Y,H; };
            constexpr FSite Sites[]={
                {-10919.,-6067.,35.}, {-10860.,-6077.,61.}, {-10821.,-6056.,43.},
                {-10654.,-6061.,30.}, {-10599.,-6076.,74.}, {-10552.,-6060.,49.},
                {-10396.,-6122.,55.}, {-10389.,-6176.,34.}
            };
            for (const auto& Site:Sites)
            {
                const FVector Root(Site.X,Site.Y,2.);
                const FVector Along=Site.X< -10450. ? FVector(1,0,0) : FVector(0,-1,0);
                const FVector In=-Side(Along);
                const double H=Site.H;
                ShallowFan(Root,Along,In,H);
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            double High=0.,Front=-9999.,Low=9999.;
            for (int Id:{Ground,Grove})
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    const auto& P=Q.Position;
                    High=FMath::Max(High,P.Z);
                    Low=FMath::Min(Low,P.Z);
                    Front=FMath::Max(Front,P.Y);
                    if (P.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        P.X< -11000. || P.X> -10320. || P.Y< -6250. || P.Y> -5988. ||
                        P.Z< -3. || P.Z>110.) ++Bad;
                }
            }
            const int32 Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_TINGYU sites=%d tris=%d low=%.2f high=%.2f front=%.2f invalid=%d"),
                int(UE_ARRAY_COUNT(Sites)),Tris,Low,High,Front,Bad);
#endif
        }

        // The gauge pools have fourteen capstones along the near side.
        // Grow from the joints. The inner lip is at Y=-6041.5, water at Z=3.2.
        void GaugeJoints()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(60326));
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int32 Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            constexpr double Pitch=1503./14.;
            const int Joints[][4]={{-6,-4,3,6},{-5,-3,4,5},{-6,-5,3,5}};
            const FVector Along(1,0,0);
            for (int Pool=0;Pool<3;++Pool)
            for (int Slot:Joints[Pool])
            {
                const double X=-14220.+1570.*Pool+Pitch*Slot;
                const FVector Root(X,-6033.,18.2);
                const double Span=Pick(13.,25.);
                MossCushion(Root,Along,Span,Pick(3.,6.));
                MossCushion(Root+FVector(3.,13.,0.),Along,Span*.58,3.5);
                MossCushion(Root+FVector(-4.,24.,0.),Along,Span*.42,2.7);
                for (int I=0;I<6;++I)
                {
                    const double H=Pick(6.,21.);
                    const FVector P=Root+FVector(Pick(-3.,3.),Pick(6.,21.),0.);
                    Leaf(P,Rad(I*Phyllotaxis)*Pick(5.,12.)+Up*H,Pick(.64,1.26),H*.21,
                         Dye(I==1 ? 0x928341 : I%2 ? 0x547237 : 0x68843E));
                }
                for (int K=0;K<4;++K)
                {
                    const double Sign=K%2 ? 1. : -1.;
                    const bool Hang=K<2;
                    const double Run=Hang ? Pick(12.,29.) : Pick(21.,35.);
                    const double Reach=Hang ? Pick(17.,26.) : Pick(11.,22.);
                    const double Rise=Hang ? Pick(-12.,-6.) : Pick(6.,14.);
                    FVector P=Root+Along*Sign*2.;
                    for (int I=1;I<=6;++I)
                    {
                        const double T=I/6.;
                        const double Fall=FMath::SmoothStep(.53,1.,T);
                        const FVector Q=Root+FVector(Sign*(2.+Run*T),Reach*(Hang ? -T : T),
                            5.5*FMath::Sin(T*UE_DOUBLE_PI*.5)+Rise*(Hang ? Fall : T));
                        Stem(P,Q,.59-.32*(I-1)/6.,.59-.32*T,Dye(0x556038),Ground,4);
                        for (double Hand:{-1.,1.})
                        {
                            const FVector Axis=Side(Q-P).GetSafeNormal()*Hand;
                            const double L=Pick(4.4,8.2)*(1.-.31*T);
                            const FVector D=(Axis*.8+(Q-P).GetSafeNormal()*.47+Up*Pick(.1,.49))*L;
                            const auto Tint=Dye((K+I)%3 ? 0x567B39 : 0x769744);
                            Leaf(Q,D,L*.31,L*.16,Tint*float(.65+.55*T));
                        }
                        P=Q;
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            double Low=9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    const auto& P=Q.Position;
                    Low=FMath::Min(Low,P.Z);
                    if (P.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        P.X< -14920. || P.X> -10380. || P.Y< -6075. || P.Y> -5985. ||
                        P.Z<3.5 || P.Z>50.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_CHIXI joints=12 stems=48 tris=%d low=%.2f invalid=%d"),Tris,Low,Bad);
#endif
        }

        // Grow out of the stone joints, leaving the walk past both corners clear.
        void StairFerns()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(78246));
            auto& Frond=Layer[Ground];
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Frond.Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int32 Before=Frond.Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            struct FJoint { double Y,Size; };
            const FJoint Joints[]={{-794.,48.},{-745.,30.},{-691.,19.},{-532.,37.},
                                   {507.,28.},{665.,53.},{738.,33.}};
            const FVector Along(0.,1.,0.);
            for (const auto& Joint:Joints)
            {
                const double R=Joint.Size;
                const FVector Root(-3744.,Joint.Y,151.);
                MossCushion(Root,Along,R*.76,6.);
                MossCushion(Root+Along*R*.65+FVector(3.,0.,0.),Along,R*.39,3.);
                for (int K=0;K<5;++K)
                {
                    const FVector D=Rad((K-2)*.64+Pick(-.12,.12));
                    const double Reach=R*Pick(.63,1.11);
                    const double Rise=R*Pick(1.85,2.43);
                    const double Drop=Rise*Pick(.54,.94);
                    const auto Green=Dye(K==1 ? 0x86A257 : K%2 ? 0x4F7437 : 0x618243);
                    const FVector Sideways=Side(D);
                    const FVector Base=Root+D*Pick(.5,4.)+Up*2.;
                    // Build all five-sided rings before adding leaflets to the same buffer.
                    constexpr int Steps=10,Edges=5;
                    auto Centre=[&](double T){return Base+D*(Reach*T)+Up*((Rise-Drop*T)*T);};
                    auto Axis=[&](double T){return (D*Reach+Up*(Rise-2.*Drop*T)).GetSafeNormal();};
                    const int First=Frond.Section.ProcVertexBuffer.Num();
                    for (int I=0;I<=Steps;++I)
                    {
                        const double T=double(I)/Steps;
                        const FVector N=FVector::CrossProduct(Axis(T),Sideways);
                        const FVector P=Centre(T);
                        const auto Tint=Green*float(.8+.43*T);
                        for (int J=0;J<Edges;++J)
                        {
                            const double A=Turn*J/Edges;
                            const FVector Normal=Sideways*FMath::Cos(A)+N*FMath::Sin(A);
                            Frond.Vertex(P+Normal*(.5-.37*T),Normal,Tint);
                        }
                        if (I>0)
                        {
                            const int Row=First+(I-1)*Edges;
                            for (int J=0;J<Edges;++J)
                            {
                                const int A=Row+J,B=Row+(J+1)%Edges;
                                Frond.Quad(A,B,B+Edges,A+Edges);
                            }
                        }
                    }
                    for (int I=2;I<=Steps;++I)
                    {
                        const double T=double(I)/Steps;
                        const FVector P=Centre(T),Tangent=Axis(T);
                        const FVector N=FVector::CrossProduct(Tangent,Sideways);
                        const auto Tint=Green*float(.65+.57*T);
                        if (I==Steps) Leaf(P,Tangent*(R*.21),R*.036,R*.024,Tint);
                        else
                        {
                            const double L=R*(.074+.2*FMath::Sin(3.6*(T-.09)));
                            for (double Sign:{-1.,1.})
                                Leaf(P,(Tangent*(.42+.41*T)+Sideways*Sign*.8+N*Pick(-.3,.18))*L,
                                     .17*L,.13*L,Tint*float(Pick(.84,1.13)));
                        }
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    const auto& P=Q.Position;
                    if (P.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        P.X< -3770. || P.X> -3660. || FMath::Abs(P.Y)<440. || FMath::Abs(P.Y)>865. ||
                        P.Z<147. || P.Z>224.) ++Bad;
                }
            }
            const int32 Tris=(Frond.Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_JIEJUE beds=7 fronds=35 tris=%d invalid=%d"),Tris,Bad);
#endif
        }

        void TerraceFeet()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(94328));
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int32 Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const FVector Along(1.,0.,0.);
            for (double SideY:{-1.,1.})
            {
                const double Stations[]={-3736.,-3712.,-3676.,-3608.,-3540.,-3517.};
                for (int I=0;I<6;++I)
                {
                    const FVector P(Stations[I]+Pick(-4.,4.),SideY*Pick(430.,446.),149.);
                    const double Span=I<2 ? 26. : I==3 ? 9. : 17.;
                    MossCushion(P,Along,Span,Pick(3.,7.));
                    Stone(P+Along*6.,Span*.53,.71,Pick(5.,11.));
                    if (I==0 || I==2 || I==4)
                        Fern(P+FVector(0.,SideY*7.,0.),Span*1.32,true);
                    for (int K=0;K<11;++K)
                    {
                        const auto D=Rad(I+K*Phyllotaxis);
                        const auto Run=D*Span*Pick(.27,.91)+Up*Span*Pick(.28,1.16);
                        const auto Tint=Dye(K==5 ? 0xA38E4B : K%2 ? 0x657937 : 0x506738);
                        Arc(P+D*4.,Run,Pick(.57,1.08),Span*Pick(.15,.4),Tint,Ground,4);
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            double East=-9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    East=FMath::Max(East,Q.Position.X);
                    if (Q.Position.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        Q.Position.X> -3460. || FMath::Abs(Q.Position.Y)>510.) ++Bad;
                }
            }
            const int Count=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_CHENGJIE_FOOT beds=12 tris=%d east=%.2f invalid=%d"),Count,East,Bad);
#endif
        }

        // Weathered lips around the west joints. Limit the relief to the
        // top course so the horizontal joint below reads at low tide.
#if !UE_BUILD_SHIPPING
        // Export the two new ranges before recentering the court mesh.
        void WriteShore(const TCHAR* Name,const int32 (&FirstIndex)[2],int32 Count,int32 Bad) const
        {
            TArray<float> Data;
            Data.Reserve(Count*18);
            for (int Id=0;Id<2;++Id)
            {
                const auto& Mesh=Layer[Id].Section;
                for (int J=FirstIndex[Id];J<Mesh.ProcIndexBuffer.Num();++J)
                {
                    const auto& Pt=Mesh.ProcVertexBuffer[Mesh.ProcIndexBuffer[J]];
                    Data.Append({float(Pt.Position.X),float(Pt.Position.Y),float(Pt.Position.Z),
                        float(Pt.Color.R),float(Pt.Color.G),float(Pt.Color.B)});
                }
            }
            const FString File=FPaths::ProjectSavedDir()/Name;
            const TArrayView<const uint8> Bytes(reinterpret_cast<const uint8*>(Data.GetData()),Data.Num()*sizeof(float));
            if (Bad || !FFileHelper::SaveArrayToFile(Bytes,*File,&IFileManager::Get(),FILEWRITE_NoReplaceExisting))
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL cannot write %s"),*File);
        }
#endif

        // Existing west cap seams from tingying_shore._wall(2,1). The
        // exposed lip is 43-46 cm east of the walkable edge. Leave the
        // wind marker and the stair clear, and vary the open gaps.
        void RushSeams()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(31217));
#if !UE_BUILD_SHIPPING
            const auto& Grass=Layer[Ground].Section;
            const auto& StoneBed=Layer[Grove].Section;
            const int32 Start[]={Grass.ProcVertexBuffer.Num(),StoneBed.ProcVertexBuffer.Num()};
            const int32 FirstIndex[]={Grass.ProcIndexBuffer.Num(),StoneBed.ProcIndexBuffer.Num()};
            const int32 Base=FirstIndex[0]+FirstIndex[1];
#endif
            struct FSite { double Y,Span,H; int Fans; };
            constexpr FSite Sites[]={
                {-1211.,17.,13.,2},{-1430.,27.,25.,3},
                {-1658.,41.,34.,4},{-1857.,69.,38.,6},
                {-2028.,34.,24.,3},{-2230.,21.,17.,2}
            };
            const FVector Along(0.,1.,0.);
            for (const auto& Site:Sites)
            {
                for (int J=0;J<Site.Fans;++J)
                {
                    const double T=(J+Pick(.21,.79))/Site.Fans;
                    const double Y=Site.Y+Site.Span*(2.*T-1.);
                    const double H=Site.H*Pick(.67,1.14);
                    const FVector Foot(-2969.+Pick(-8.,5.),Y,150.);
                    MossCushion(Foot,Along,Pick(8.,17.),Pick(3.,7.));
                    MossCushion(Foot+FVector(-19.,Pick(-6.,6.),-.4),Along,Pick(6.,13.),Pick(2.,5.));
                    const FVector BaseLeaf=Foot-Up*.8;
                    for (int K=0;K<15;++K)
                    {
                        const bool Fall=K<5;
                        const auto Dir=Rad(Fall ? Pick(-.79,.79) : K*Phyllotaxis+T*2.);
                        const double L=H*Pick(.57,1.28);
                        const auto Root=BaseLeaf+Dir*Pick(1.,3.)+(Fall ? FVector(7.,0.,0.) : FVector::ZeroVector);
                        const auto Reach=Dir*(Fall ? 16.+L*.61 : L*Pick(.21,.86))+
                            Up*(Fall ? -L*Pick(.41,1.04) : L*Pick(.17,.84));
                        const auto C=Dye(K==4 || K==11 ? 0xA69053 : K%3 ? 0x809443 : 0x57773D);
                        Sedge(Root,Reach,Pick(.58,1.49),L*(Fall ? .36 : .31),
                              C*float(Pick(.68,1.25)),6,true);
                    }
                    // Light shoots break up the broad dark pad underneath the old fans.
                    const FVector Roots(-3034.+Pick(-18.,19.),Y,149.);
                    MossCushion(Roots,Along,Pick(8.,17.),Pick(5.,10.));
                    for (int K=0;K<9;++K)
                    {
                        const auto Dir=Rad(K*Phyllotaxis+Y);
                        const double L=H*Pick(.31,.75);
                        Sedge(Roots+Dir*Pick(1.,5.),(Dir*.76+Up*Pick(.23,1.09))*L,
                              Pick(.59,1.36),L*.33,Dye(K==7 ? 0xC1A75A : 0x92A34D),4,true);
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int32 Bad=0,Submerged=0;
            double West=0.,East=-9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int J=Start[Id];J<V.Num();++J)
                {
                    const auto& Q=V[J];
                    West=FMath::Min(West,Q.Position.X);
                    East=FMath::Max(East,Q.Position.X);
                    if (Q.Position.Z<125. && Q.Position.X> -2953.) ++Submerged;
                    if (Q.Position.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        Q.Position.X< -3100. || Q.Position.X> -2860. ||
                        Q.Position.Y< -2350. || Q.Position.Y> -1120. || Q.Position.Z<96.) ++Bad;
                }
            }
            const int32 Tris=(Grass.ProcIndexBuffer.Num()+StoneBed.ProcIndexBuffer.Num()-Base)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_SHUIAN seams=%d tris=%d west=%.2f east=%.2f submerged=%d invalid=%d"),
                int(UE_ARRAY_COUNT(Sites)),Tris,West,East,Submerged,Bad);
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiPuzhaoBake")))
                WriteShore(TEXT("puzhao.bin"),FirstIndex,Tris,Bad);
#endif
        }

        void WestWaterline()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(94311));
            auto& Rock=Layer[Grove];
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Rock.Section.ProcVertexBuffer.Num()};
            const int32 FirstIndex[]={Layer[Ground].Section.ProcIndexBuffer.Num(),Rock.Section.ProcIndexBuffer.Num()};
            const int32 Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Rock.Section.ProcIndexBuffer.Num();
#endif
            struct FJoint { double Y,Span,Height; int Fans; };
            // Top-course joints from tingying_shore._wall(2,-1). Facing
            // projects 43–46 cm beyond the playable edge. Leave the
            // trailing ivy at Y=2309 and the tall reeds at 2755 clear.
            constexpr FJoint Joints[]={
                {986,57,31,3},{1175,21,13,1},{1392,65,50,4},
                {1769,32,17,2},{1920,38,32,3},{2109,83,56,6},
                {2496,45,27,2},{2665,19,11,1},{2847,61,32,4}
            };
            for (const auto& Site:Joints)
            {
                const double Tilt=Pick(-4.,4.);
                const auto Tint=Dye(Pick(0,1)<.5 ? 0xB1A987 : 0xA3AE8F);
                constexpr int Steps=13;
                for (int J=0;J<=Steps;++J)
                {
                    const double T=2.*J/Steps-1.,Y=Site.Y+T*Site.Span;
                    const double Deep=(1.-T*T)*Pick(16.,22.);
                    const double Z=151.+Tilt*T+Pick(-1.,2.);
                    const double Bed=110.+8.*T*T+Pick(-2.,2.)+Tilt*T;
                    struct FSection { double X,Z,NX,NZ; FLinearColor C; };
                    const FSection Profile[]={
                        {29.,Bed,.36,-.93,Dye(0x657268)},
                        {Deep*.61+33.,Bed+4.,.86,-.51,Dye(0x738074)},
                        {Deep*.88+33.,Bed+8.,1.,-.1,Dye(0x81917A)},
                        {Deep+34.,132.+Pick(-2.,2.),1.,.12,Dye(0x96A064)},
                        {Deep*.88+34.,Z-6.,.85,.52,Tint*.92f},
                        {Deep*.63+34.,Z,.28,.96,Tint},
                        {11.,145.,0.,1.,Dye(0x86895F)}
                    };
                    constexpr int Stride=UE_ARRAY_COUNT(Profile);
                    const float Value=float(Pick(.78,1.14));
                    for (int K=0;K<Stride;++K)
                    {
                        const auto& B=Profile[K];
                        const auto N=FVector(B.NX,T*.43,B.NZ).GetSafeNormal();
                        const auto P=FVector(-3000.+B.X,Y,B.Z);
                        const int32 Id=Rock.Vertex(P,N,TangentFor(N),B.C*Value,-2,-2);
                        if (J && K) Rock.Quad(Id-Stride-1,Id-1,Id,Id-Stride);
                    }
                }
                const FVector Along(0.,1.,0.);
                for (int J=0;J<Site.Fans;++J)
                {
                    const double T=(J+Pick(.22,.78))/Site.Fans;
                    const auto P=FVector(-3000.+Pick(21.,34.),Site.Y+Site.Span*(T-.5)*1.53,149.);
                    const double H=Site.Height*Pick(.6,1.21);
                    MossCushion(P,Along,Pick(14.,28.),Pick(3.,7.));
                    Stone(P-Along*10.,Pick(7.,16.),.67,Pick(4.,12.));
                    const auto Green=Dye(Pick(0,1)<.46 ? 0x74873F : 0x526935);
                    for (int K=0;K<23;++K)
                    {
                        const double A=K*Phyllotaxis+J,Spread=Pick(.3,.92);
                        const auto Axis=Rad(A);
                        const bool Trail=K>=16;
                        const auto Run=Trail ? Rad(Pick(-.85,.85)) : Axis;
                        const double Size=H*Pick(.67,1.28);
                        const double Rise=Trail ? -Size*Pick(.24,.87) : Size*(1.17-Spread);
                        const auto Reach=Run*(Size*Spread+(Trail ? 21. : 7.))+Up*Rise;
                        const auto C=K%11 ? Green*float(Pick(.81,1.32)) : Dye(0xB69A52);
                        Arc(P+Axis*Pick(1.,6.),Reach,Pick(.71,1.65),Size*Pick(.21,.52),C,Ground,7);
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int32 Bad=0;
            double West=0.,East=-9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int J=Start[Id];J<V.Num();++J)
                {
                    const auto& Q=V[J];
                    West=FMath::Min(West,Q.Position.X);
                    East=FMath::Max(East,Q.Position.X);
                    if (Q.Position.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        Q.Position.X< -3070. || Q.Position.X> -2870. ||
                        Q.Position.Y<850. || Q.Position.Y>3000.) ++Bad;
                }
            }
            const int32 Count=(Layer[Ground].Section.ProcIndexBuffer.Num()+Rock.Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_WANTING joints=%d tris=%d west=%.2f east=%.2f invalid=%d"),
                int(UE_ARRAY_COUNT(Joints)),Count,West,East,Bad);
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiTingzhaoBake")))
                WriteShore(TEXT("tingzhao.bin"),FirstIndex,Count,Bad);
#endif
        }

        // A continuous shaded strip joins the isolated plantings north
        // of the offering hall. Only the existing court buffers are used.
        void WestUnderstory()
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(82714));
            auto& Soil=Layer[Grove];
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Soil.Section.ProcVertexBuffer.Num()};
            const int32 Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Soil.Section.ProcIndexBuffer.Num();
#endif
            // Sink both shoulders and the ends into the pavement. Keep the
            // brighter moss on the broken east shoulder rather than the core.
            constexpr int Rings=34,Width=7;
            // Leave the capsule and wind-displaced tips room even
            // along the western edge of the 210 cm return corridor.
            constexpr double Setback=56.;
            FVector Shoulder[Rings+1];
            auto Centre=[](double T){
                return FVector(-4030.-Setback+135.*FMath::Sin(T*11.)-74.*FMath::Cos(T*5.),
                               991.+T*1870.,147.);
            };
            for (int I=0;I<=Rings;++I)
            {
                const double T=double(I)/Rings;
                const double W=(272.+72.*FMath::Sin(17.*T)+Pick(-35.,35.))*
                    (.28+.72*FMath::SmoothStep(0.,.16,FMath::Min(T,1.-T)));
                for (int J=0;J<Width;++J)
                {
                    const double U=(J-3.)/3.;
                    const double Rise=I && I<Rings ? (1.-U*U)*Pick(10.,25.) : 0.;
                    const auto Q=Centre(T)+FVector(W*U,Pick(-12.,12.),Rise);
                    if (J==Width-1) Shoulder[I]=Q;
                    const auto N=FVector(.19*U,Pick(-.09,.09),1.).GetSafeNormal();
                    const auto C=Dye(J==5 ? 0x586336 : J<=1 ? 0x353122 : 0x42492D);
                    const int32 K=Soil.Vertex(Q,N,TangentFor(N),C*float(Pick(.62,1.19)),-3.,-3.);
                    if (I && J) Soil.Quad(K-Width-1,K-Width,K,K-1);
                }
            }
            // Independent shrub heights, gaps beside the old cypress feet,
            // and a lower fringe facing the dry corridor to the west stair.
            struct FSite { double X,Y,H; };
            const FSite Clumps[]={{-3895.,1150.,74.},{-4248.,1390.,121.},{-4118.,1595.,92.},
                {-3805.,1761.,147.},{-4008.,1907.,116.},{-3654.,2042.,67.},
                {-4064.,2239.,153.},{-3770.,2431.,108.},{-3996.,2520.,75.},{-4142.,2677.,87.}};
            for (const auto& K:Clumps)
            {
                const FVector P(K.X-Setback,K.Y,150.);
                const auto Direction=Rad(Pick(0.,Turn));
                MossCushion(P,Direction,K.H*.97,Pick(12.,21.));
                Shrub(P+Up*5.,K.H*.9,false,true);
                for (int J=0;J<3;++J)
                {
                    const auto R=Rad(Pick(-1.29,1.29));
                    const auto Q=P+R*Pick(54.,102.);
                    MossCushion(Q,R,Pick(36.,74.),Pick(9.,22.));
                    if (J==0) Stone(Q,Pick(27.,48.),Pick(.52,.91),Pick(21.,47.),true);
                    if (J==1) Fern(Q+Up*8.,Pick(66.,94.));
                    if (J==2)
                        for (int L=0;L<14;++L)
                        {
                            const auto Axis=Rad(L*Phyllotaxis+Pick(-.3,.3));
                            const double H=Pick(36.,63.);
                            const auto Tip=Axis*Pick(19.,47.)+Up*Pick(3.,H*.6);
                            Arc(Q+Axis*3.,Tip,Pick(1.3,3.5),H*.62,
                                Dye(L%5 ? 0x779247 : 0xAB8A52),Ground,5);
                        }
                }
            }
            // Broken slate lips and small upright shoots soften the
            // intersection with the pavers, leaving a clear strip by the pond.
            for (int I=1;I<Rings;++I)
            {
                auto Root=Shoulder[I]+FVector(Pick(-27.,6.),0.,3.);
                Root.X=FMath::Min(-3556.-Setback,Root.X);
                const double R=Pick(16.,39.);
                Stone(Root,R,Pick(.53,.81),R*Pick(.39,.87),I%4==1);
                Stone(Root+FVector(10.,R*.79,0.),R*.47,.74,R*.29);
                for (int J=0;J<8;++J)
                {
                    const auto D=Rad(J*Phyllotaxis+I);
                    const auto Axis=D*Pick(7.,18.)+Up*Pick(9.,29.);
                    const auto Base=Root+FVector(-9.,-R*.71,0.)+D*4.;
                    Arc(Base,Axis,Pick(.59,1.37),Pick(4.,13.),Dye(J==7 ? 0xA49A57 : 0x728341),Ground,5);
                }
            }
            for (int I=0;I<24;++I)
            {
                const double T=Pick(.09,.9);
                const auto P=Centre(T)+FVector(Pick(-260.,193.),0.,5.);
                MossCushion(P,Rad(T*Turn),Pick(56.,137.),Pick(12.,29.));
                if (I%3==0) Stone(P,Pick(36.,71.),.68,Pick(52.,101.),true);
            }
#if !UE_BUILD_SHIPPING
            int32 Bad=0;
            double East=-9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int J=Start[Id];J<V.Num();++J)
                {
                    const auto& Q=V[J];
                    East=FMath::Max(East,Q.Position.X);
                    if (Q.Position.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        Q.Position.X> -3522. || Q.Position.Y<850. || Q.Position.Y>3000.) ++Bad;
                }
            }
            const int32 Count=(Layer[Ground].Section.ProcIndexBuffer.Num()+Soil.Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_XIYIN plants=%d tris=%d east=%.2f invalid=%d"),
                int(UE_ARRAY_COUNT(Clumps)),Count,East,Bad);
#endif
        }

        // The three original SM_Garden_Layers pockets slope from Z=161 down to
        // 148.2. Offset the growth by depth so the roots meet the existing slope.
        void CourtPocket(FVector P,double Radius,int32 Key)
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(Key));
            const double Phase=Pick(0.,Turn);
            for (int32 I=0;I<36;++I)
            {
                const double A=Phase+I*Phyllotaxis;
                const FVector D=Rad(A);
                const double T=FMath::Sqrt((I+.4)/36.);
                const FVector Root=P+FVector(D.X,D.Y*.79,0)*(Radius*T)+Up*(9.5-11.*T);
                const double R=Radius*Pick(.21,.35)*(1.-T*.31);
                MossCushion(Root,Side(D),R,Pick(5.,13.));
                if (I%5==0)
                {
                    Fern(Root,Pick(32.,68.));
                    Stone(Root+D*(R*.49)-Up*4.,R*.51,.72,R*Pick(.29,.63));
                }
                else if (I%3==1)
                {
                    // A low rosette arches out between the fern fronds.
                    const double H=Pick(22.,47.)*(1.22-.61*T);
                    for (int32 J=0;J<9;++J)
                    {
                        const double Spread=J/8.;
                        const FVector Fan=Rad(A+J*Phyllotaxis);
                        Arc(Root,(Fan*(.29+.6*Spread)+Up*(.92-.68*Spread))*H,H*.073,H*.34,
                            Dye(J%2 ? 0x638944 : 0x799A49)*float(Pick(.72,1.28)),Ground,5);
                    }
                }
            }
        }

        // Read the bearing of the first stone without advancing the planting stream.
        // All extra growth has its own seed, even on the opposite side of the court.
        void CourtIsland(FVector P,double Scale,bool Flowers,int32 Key)
        {
            FRandomStream Bearing=Seed;
            Island(P,Scale,Flowers);
            if (!Variant().Taijing) return;
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(Key));
            const FVector X=Rad(Turn*Bearing.FRand()),Y=Side(X);
            const double Phase=Pick(0.,Turn);
            for (int32 I=0;I<17;++I)
            {
                const double A=Turn*(I+Pick(-.23,.23))/17.;
                const FVector D=X*FMath::Cos(A)+Y*(.77*FMath::Sin(A));
                const FVector Along=(Y*(.77*FMath::Cos(A))-X*FMath::Sin(A)).GetSafeNormal();
                const double Mass=.68+.29*FMath::Sin(3.*A+Phase)+.16*FMath::Sin(5.*A-Phase);
                const FVector Root=P+D*(Scale*Pick(96.,119.))+Up;
                const double R=Scale*(16.+29.*Mass);
                MossCushion(Root,Along,R,Scale*(4.+6.*Mass));
                const FVector Lip=Root+D*(R*.54);
                MossCushion(Lip+Along*(R*Pick(-.51,.51)),Along,R*Pick(.36,.65),R*.12);

                // Several shoots share one crown. New growth stands upright;
                // older, paler blades curl out over the paving and cast narrow shadows.
                if (Mass>.55)
                {
                    const double H=Scale*(14.+Mass*Pick(16.,39.));
                    const auto Green=Dye(I%3 ? 0x829348 : 0x537747);
                    for (int32 J=0;J<11;++J)
                    {
                        const double T=J/10.;
                        const FVector Fan=Rad(Phase+J*Phyllotaxis+Pick(-.16,.16));
                        const FVector Reach=Fan*(.19+.69*T)+D*.19+Up*((1.-.88*T)*Pick(.69,1.11));
                        const auto Tint=J==10 ? Dye(0xBE944D) : Green*float(Pick(.67,1.32));
                        RushBlade(Root+Fan*(H*.12*T)-Up,Reach*H,H*Pick(.019,.038),
                                  H*(.15+.28*T),Tint,Pick(-.88,.88),8);
                    }
                }
                const FVector Drift=Lip+D*Pick(9.,32.)+Up*.52;
                for (int32 J=0;J<3;++J)
                {
                    const FVector Q=Drift+Along*Pick(-16.,16.)+D*Pick(0.,11.);
                    PavingLeaf(Q,Rad(Phase+Pick(-1.8,1.8))*Pick(6.,14.)+Up*.39,
                               Pick(1.3,3.2),Pick(.6,1.7),Dye(J ? 0x956236 : 0xC8A251));
                }
            }
        }

        // Only planted Baiyin cypresses have these ids. Procedural junipers
        // share the older Island(...,true) layout without a separate tree.
        void CypressIsland(int32 Id,FVector P,double Scale,bool Flowers)
        {
            Island(P,Scale,Flowers,true);
            if (Variant().Taigen) RootWeb(Id,154*Scale);
        }

        // Individual lobed leaves along the small deciduous branches. Keep the
        // root pinned. The split in the centre and both rolled edges move freely.
        void FanLeaf(FVector P,FVector D,FLinearColor C,double Curl=0.,bool OnShoot=false)
        {
            FBatch& Out=Layer[Grove];
            const FVector X=Side(D).GetSafeNormal();
            const FVector A=FVector::CrossProduct(D,X).GetSafeNormal();
            const double Fold=FMath::Sin(.19*P.X+.16*P.Z+.24*D.Y);
            const FVector B=(X+A*(.77*Fold)).GetSafeNormal();
            const FVector N=FVector::CrossProduct(D,B).GetSafeNormal();
            const double Size=D.Size()*.52;
            const FVector Mid=P+D*.19;
            const auto Ochre=C*FLinearColor(.98f,1.07f,.81f);
            const int32 K=Out.Vertex(P,N,B,Ochre*.47f,.5,1.);
            Out.Vertex(Mid,N,B,Ochre*.81f,.5,.73);
            if (Qiuzhi)
            {
                // Two scalloped lobes meet at a deep, off-centre cleft. Alternating
                // ribs keep the edge legible in silhouette without a second mask.
                const int32 Ribs=OnShoot ? 5 : 6;
                const double SweepAngle=OnShoot ? 1.22+.15*Fold+.08*Curl : 1.12+.09*Fold;
                for (int32 I=-Ribs;I<=Ribs;++I)
                {
                    const double T=double(I)/Ribs;
                    const double Angle=T*SweepAngle;
                    const double Cleft=I==0 ? .34+.075*Fold+(OnShoot ? .14*Curl : 0.) : 0.;
                    const double Rib=FMath::Cos(I*2.74+Fold);
                    const double Limb=OnShoot ? 1.-.2*T*T*T*T+.056*FMath::Sin(I*1.4+Curl*5.) : 1.;
                    const double Radius=Limb-Cleft+.048*Rib+.073*Fold*T;
                    const double Sweep=FMath::Sin(Angle)*Radius;
                    const double Rise=FMath::Cos(Angle)*Radius;
                    const FVector Q=Mid+D*(.465*Rise)+
                        Size*(B*(.79*Sweep)+N*((.21+.17*Curl)*T*T+.14*Fold*T+.036*Rib));
                    const FVector Face=(N-B*((.53+.38*Curl)*T+.09*Rib)+Up*.13).GetSafeNormal();
                    const FVector Tangent=(B-Face*FVector::DotProduct(B,Face)).GetSafeNormal();
                    const double Flute=OnShoot ? .155*Rib+.045*FMath::Cos(I+Fold) : .075*Rib;
                    const auto Tint=Ochre*float(1.11+.097*Fold+.14*T+Flute);
                    const int32 V=Out.Vertex(Q,Face,Tangent,Tint,.5+.5*T,.19*T*T+Cleft);
                    if (I>-Ribs) Out.Tri(K+1,V-1,V);
                }
                const int32 Left=Out.Vertex(Mid-B*(Size*.036),N,B,Ochre*.7f,.45,.73);
                const int32 Right=Out.Vertex(Mid+B*(Size*.036),N,B,Ochre*.7f,.55,.73);
                Out.Tri(K,Left,K+1);
                Out.Tri(K,K+1,Right);
                return;
            }
            for (int32 I=-3;I<=3;++I)
            {
                const double T=I/3.;
                const double Slot=I==0 ? .177 : 0.;
                const FVector Q=Mid+D*(.49-.24*T*T-Slot)+
                    (B*(.68*T)+N*(.135*T*T+.046*Fold*I))*Size;
                const FVector Face=(N-B*(T*.38)+Up*.15).GetSafeNormal();
                const FVector Tangent=(B-Face*FVector::DotProduct(B,Face)).GetSafeNormal();
                const int32 V=Out.Vertex(Q,Face,Tangent,Ochre*float(1.02+.11*Fold+.12*T),
                    .5+.5*T,.19*T*T+Slot);
                if (I>-3) Out.Tri(K+1,V-1,V);
            }
            // The narrow stalk widens into the base without filling the two
            // gaps between the petiole and the lower corners.
            Out.Vertex(Mid-B*(Size*.044),N,B,Ochre*.7f,.45,.73);
            Out.Vertex(Mid+B*(Size*.044),N,B,Ochre*.7f,.55,.73);
            Out.Tri(K,K+9,K+1);
            Out.Tri(K,K+1,K+10);
        }

        // Use shared elbow rings on both the limbs and the thicker root flares.
        void Limb(const FVector (&Points)[4],FVector Across,double Height,FLinearColor C,bool Root=false)
        {
            auto& Wood=Layer[Bark];
            double V=0.;
            constexpr double Radius[]={.025,.016,.011,.0045};
            constexpr double Flare[]={.031,.026,.014,.004};
            const int32 Sides=Root ? 7 : 5;
            for (int32 I=0;I<4;++I)
            {
                if (I) V+=(Points[I]-Points[I-1]).Size()/202.;
                const FVector Axis=(Points[FMath::Min(I+1,3)]-Points[FMath::Max(0,I-1)]).GetSafeNormal();
                const FVector X=FVector::CrossProduct(Axis,Across).GetSafeNormal();
                const FVector Y=FVector::CrossProduct(Axis,X);
                for (int32 J=0;J<=Sides;++J)
                {
                    const double T=Turn*J/Sides;
                    const FVector N=X*FMath::Cos(T)+Y*FMath::Sin(T);
                    const FVector Tangent=FVector::CrossProduct(Axis,N);
                    const double R=Root ? Flare[I]*(1.+.105*FMath::Cos(3.*T)) : Radius[I];
                    const int32 K=Wood.Vertex(Points[I]+N*(Height*R),N,Tangent,
                        C*float(.87+.13*N.Z),T*Height*(Root ? .000155 : .000096),-V);
                    if (I && J) Wood.Quad(K-Sides-2,K-Sides-1,K,K-1);
                }
            }
        }

        // Drooping boughs turn up again towards the light. Sample a shared
        // centreline for the bark rings and all five lateral attachment points.
        template <int32 Steps,int32 Sides,bool Detailed=false,typename FPath>
        void Bough(FPath Point,double H,FLinearColor Colour,double Phase,
                   FVector ParentAxis=FVector::UpVector,double ParentRadius=0.)
        {
            constexpr bool Fine=Steps==3 || Steps==6;
            const FVector Base=Point(0.);
            auto& Wood=Layer[Bark];
            FVector Previous=Base;
            FVector Rail=Side(Point(1.)-Previous).GetSafeNormal();
            double V=0.;
            for (int32 I=0;I<=Steps;++I)
            {
                // Concentrate samples just outside the trunk. The underside of
                // the branch collar carries more wood than the upper crease.
                constexpr bool Shoulder=Steps==9 || Steps==16;
                const double Fraction=double(I)/Steps;
                const double T=Shoulder ? Fraction*(.59+.41*Fraction) : Fraction;
                const FVector P=Point(T);
                V+=(P-Previous).Size()/202.;
                Previous=P;
                const FVector Axis=(Point(T+.005)-Point(T-.005)).GetSafeNormal();
                Rail=(Rail-Axis*FVector::DotProduct(Axis,Rail)).GetSafeNormal();
                const FVector Y=FVector::CrossProduct(Axis,Rail);
                const double Collar=FMath::Square(FMath::Max(0.,1.-4.*T));
                const double R=H*(Fine ? .0052-.0041*T+.0006*Collar :
                    .0205-.016*T+.007*Collar+.0013*FMath::Sin(7.*T+Phase)*T*(1.-T));
                const double Grain=Turn*H*(Fine ? .0064 : .0205)/142.;
                for (int32 J=0;J<=Sides;++J)
                {
                    const double U=double(J)/Sides;
                    // Keep the texture cut on the underside of the horizontal limbs.
                    const double A=Turn*U+(Detailed ? -.25*Turn : Phase)+.28*T;
                    const FVector Face=Rail*FMath::Cos(A)+Y*FMath::Sin(A);
                    const double Groove=3.*A+2.*T+(Detailed ? Phase : 0.);
                    const double Ridge=FMath::Sin(Groove);
                    if constexpr (Detailed && Shoulder)
                    {
                        // Measure the collar against the local trunk, so upper
                        // forks start inside increasingly narrow sections.
                        const FVector Offset=P-Base;
                        const FVector Out=Offset-ParentAxis*FVector::DotProduct(Offset,ParentAxis);
                        const double Neck=(Out.Size()/ParentRadius-1.06)/.52;
                        const double Lip=FMath::Exp(-Neck*Neck);
                        const double Scale=FMath::Min(1.,ParentRadius*.65/(H*.0275));
                        // Let a narrow crown branch regain some girth beyond
                        // the embedded ring, with a shallow roll below the fork.
                        const double Width=FMath::Lerp(Scale,1.,T+.49*Lip*(1.-T));
                        const double Fold=5.*A-2.6*T+Phase;
                        const double Flare=(.31-.21*Face.Z)*Lip;
                        const double Radius=R*Width*(1.+.083*Ridge+.041*FMath::Cos(Fold)+Flare);
                        const FVector Edge=FVector::CrossProduct(Axis,Face);
                        const double Slope=.21*FMath::Cos(Groove)-.14*FMath::Sin(Fold);
                        const FVector Surface=(Face-Edge*Slope+Axis*(.054+.82*Neck*Flare)).GetSafeNormal();
                        const FVector Radial=Out+Face*Radius;
                        const FVector TrunkNormal=(Radial-ParentAxis*FVector::DotProduct(ParentAxis,Radial)).GetSafeNormal();
                        const FVector N=FMath::Lerp(Surface,TrunkNormal,.44*Lip).GetSafeNormal();
                        const double Shade=(.79+.12*Face.Z+.14*T+.105*Ridge+.052*FMath::Cos(Fold))*
                            (1.-.17*Lip+.06*Neck*Lip);
                        const int32 K=Wood.Vertex(P+Face*Radius,N,FVector::CrossProduct(Axis,N).GetSafeNormal(),
                            Colour*float(Shade),U*Grain+.17*Phase,-V-.032*Face.Z*Lip);
                        if (I && J) Wood.Quad(K-Sides-2,K-Sides-1,K,K-1);
                    }
                    else if constexpr (Shoulder)
                    {
                        const double Neck=(T-.124)/.102;
                        const double Lip=FMath::Exp(-Neck*Neck);
                        const double Brace=.23-.16*Face.Z;
                        const double Slope=.16*FMath::Cos(3.*A+2.*T);
                        const double Flare=Brace*Lip;
                        const FVector Sideways=FVector::CrossProduct(Axis,Face);
                        const FVector N=(Face-Sideways*Slope+Axis*(.048+.94*Neck*Flare)).GetSafeNormal();
                        const double Radius=R*(1.+.077*Ridge+Flare);
                        const double Shade=(.83+.11*Face.Z+.14*T+.078*Ridge)*(1.-.19*Collar+.07*Lip);
                        const int32 K=Wood.Vertex(P+Face*Radius,N,FVector::CrossProduct(Axis,N).GetSafeNormal(),
                            Colour*float(Shade),U*Grain+.17*Phase,-V-.064*Face.Z*Lip);
                        if (I && J) Wood.Quad(K-Sides-2,K-Sides-1,K,K-1);
                    }
                    else
                    {
                        double Radius=R*(1.+.073*Ridge);
                        FVector Normal=(Face+Axis*.045).GetSafeNormal();
                        if constexpr (Detailed)
                        {
                            // On outer forks the old 2.35 cm open ring could
                            // project beyond the tapering parent. Bury it at
                            // the centreline and widen only after emergence.
                            const double Heel=FMath::Min(1.,ParentRadius*.52/(H*.0058));
                            Radius*=FMath::Lerp(Heel,1.,FMath::Min(1.,T*4.));
                            const double Slope=.13*FMath::Cos(Groove);
                            Normal=(Face+Axis*.045-FVector::CrossProduct(Axis,Face)*Slope).GetSafeNormal();
                        }
                        const int32 K=Wood.Vertex(P+Face*Radius,Normal,
                            Detailed ? FVector::CrossProduct(Axis,Normal).GetSafeNormal() : FVector::CrossProduct(Axis,Face),
                            Colour*float(.79+.12*Face.Z+.14*T+.053*Ridge),U*Grain,-V);
                        if (I && J) Wood.Quad(K-Sides-2,K-Sides-1,K,K-1);
                    }
                }
                // The last shoot leaves its parent at an angle. Close both
                // tips so the pond cannot show through an open elbow.
                if (I==Steps)
                {
                    const int32 Tip=Wood.Vertex(P+Axis*(R*1.25),Axis,Rail,Colour,.5*Grain,-V-R/202.);
                    for (int32 J=Tip-Sides-1;J<Tip-1;++J) Wood.Tri(J,J+1,Tip);
                }
            }
        }

        // Flutes turn with the tree, then open out above the five root shoulders.
        // The outer frame stays perpendicular to the bent centreline. No extra
        // scatter samples: later leaves and planting beds keep their seed sequence.
        template<bool Detailed,typename FPath>
        void FlutedTrunk(FPath Axis,double H,FLinearColor Wood,double Phase)
        {
            auto& Trunk=Layer[Bark];
            constexpr int32 Rings=Detailed ? 36 : 24,Sides=Detailed ? 36 : 26;
            FVector Rail=Rad(Phase);
            FVector Last=Axis(0.);
            double V=Phase*.41;
            for (int32 I=0;I<=Rings;++I)
            {
                const double T=double(I)/Rings;
                const FVector P=Axis(T)-(I ? FVector::ZeroVector : Up*2.);
                const FVector Rise=(Axis(T+.01)-Axis(T-.01)).GetSafeNormal();
                Rail=(Rail-Rise*FVector::DotProduct(Rail,Rise)).GetSafeNormal();
                const FVector Across=FVector::CrossProduct(Rise,Rail);
                V-=(P-Last).Size()/187.;
                Last=P;
                const double Flare=FMath::Square(FMath::Max(0.,1.-4.8*T));
                const double R=H*(.046-.041*T+.012*Flare);
                const double Twist=.47*T+.07*FMath::Sin(8.*T+Phase);
                const double Strength=.096-.053*T+.108*Flare;
                const double Drift=Phase+1.8*T;
                for (int32 J=0;J<=Sides;++J)
                {
                    const double U=double(J)/Sides;
                    const double A=Turn*U+Twist;
                    const double Lobe=FMath::Cos(5.*A-2.1*T);
                    const double Seam=FMath::Cos(9.*A-4.6*T+.39*FMath::Sin(Drift+3.*A));
                    const double Swell=FMath::Cos(3.*A+Drift);
                    // Broken narrow furrows weave between the larger root flutes.
                    const double GrainPhase=13.*A-5.3*T+.8*FMath::Sin(Drift+8.*T);
                    const double Furrow=Detailed ? .028*FMath::Cos(GrainPhase) : 0.;
                    const double Radius=R*(1.+Strength*Lobe+.039*Seam+.053*Swell+Furrow);
                    const FVector Face=Rail*FMath::Cos(A)+Across*FMath::Sin(A);
                    const FVector Sideways=FVector::CrossProduct(Rise,Face);
                    const double Slope=3.4*Strength*FMath::Sin(5.*A-2.1*T)+
                        .19*FMath::Sin(9.*A-4.6*T+.39*FMath::Sin(Drift+3.*A))+.13*FMath::Sin(3.*A+Drift)+
                        (Detailed ? .22*FMath::Sin(GrainPhase) : 0.);
                    const FVector N=(Face+Sideways*Slope+Rise*(.043+.09*Flare)).GetSafeNormal();
                    const double Shade=(.74+.34*FMath::Sqrt(T))*(1.+.13*Lobe+.096*Seam+.05*Swell+3.1*Furrow);
                    const int32 K=Trunk.Vertex(P+Face*Radius,N,FVector::CrossProduct(Rise,N).GetSafeNormal(),
                        Wood*float(Shade),Detailed ? U : U*H*.00232,V+.021*Swell);
                    if (I && J) Trunk.Quad(K-Sides-2,K-Sides-1,K,K-1);
                }
            }
        }

#if !UE_BUILD_SHIPPING
        // Capture one real, uncentred autumn crown before the next plant appends
        // to these buffers. The serial study is the only writer of this cache.
        void SaveAutumnTree(FVector P,double Height,const int32* From) const
        {
            TArray<float> Data={float(P.X),float(P.Y),float(Height)};
            for (const ELayer Id:{Bark,Grove,Sprays})
            {
                const auto& Mesh=Layer[Id].Section;
                const int32 Count=Mesh.ProcIndexBuffer.Num()-From[Id];
                Data.Add(float(Count));
                Data.Reserve(Data.Num()+Count*8);
                for (int32 K=From[Id];K<Mesh.ProcIndexBuffer.Num();++K)
                {
                    const auto& V=Mesh.ProcVertexBuffer[Mesh.ProcIndexBuffer[K]];
                    const FVector Local=(V.Position-P)/Height;
                    Data.Append({float(Local.X),float(Local.Y),float(Local.Z),float(V.UV0.X),float(V.UV0.Y),
                        float(V.Color.R),float(V.Color.G),float(V.Color.B)});
                }
            }
            const bool NorthBake=FParse::Param(FCommandLine::Get(),TEXT("JinCiXingyingBake"));
            const FString File=FPaths::ProjectSavedDir()/(NorthBake ? TEXT("Xingying/trees") : TEXT("Qiuying/trees"))/
                FString::Printf(TEXT("tree_%d.bin"),int32(P.X));
            const TArrayView<const uint8> Bytes(reinterpret_cast<const uint8*>(Data.GetData()),Data.Num()*sizeof(float));
            if (!FFileHelper::SaveArrayToFile(Bytes,*File))
            {
                UE_LOG(LogTemp,Error,TEXT("JC_QIUYING_EXPORT failed %s"),*File);
            }
            else
            {
                UE_LOG(LogTemp,Display,TEXT("JC_QIUYING_EXPORT x=%d floats=%d"),int32(P.X),Data.Num());
            }
        }
#endif

        // Four low limbs beside the listening path. Anchors are ring centres
        // 10, 11, 13 and 15 in the Baiyin mesh, converted from Blender to UE.
        void StairBoughs()
        {
            constexpr int32 Id=18;
            const FTransform Tree(FRotator(0,137.51*Id,0),CypressPlace(Id,true)-Up*2.,FVector(CypressScale(Id)));
            struct FLimb { FVector Joint; double Yaw,Reach,Rise,Bow; };
            const FLimb Limbs[]={
                {{74.,3.4,292.9},-1.03,351.,98.,-58.},
                {{72.9,-3.,344.5},-2.87,438.,126.,65.},
                {{64.5,-22.9,458.4},-1.92,493.,68.,-81.},
                {{59.2,-48.2,581.1},-.45,423.,108.,46.}
            };
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(82418));
            const auto Wood=Dye(0x705038);
            for (const auto& Limb:Limbs)
            {
                const FVector Origin=Tree.TransformPosition(Limb.Joint);
                const FVector Out=Rad(Limb.Yaw),Across=Side(Out);
                auto Path=[&](double T)
                {
                    const double Bend=FMath::Sin(T*Turn*.5);
                    const double Lift=Limb.Rise*T-51.*Bend+13.*FMath::Sin(T*Turn);
                    return Origin+Out*(Limb.Reach*T)+Across*(Limb.Bow*Bend)+Up*Lift;
                };
                Bough<9,9>(Path,1.49*Limb.Reach,Wood,Limb.Yaw);
                for (int32 J=0;J<7;++J)
                {
                    // Exact ring positions of the tapered parent, from ring 3 to 9.
                    const double F=(J+3)/9.;
                    const FVector Joint=Path(F*(.59+.41*F));
                    const double A=Limb.Yaw+(J%2 ? 1. : -1.)*Pick(.72,1.35);
                    const double Span=Pick(101.,178.)*(1.-.18*F);
                    const FVector Reach=Rad(A)*Span+Up*Pick(19.,85.);
                    const FVector Sag=Side(Out)*Pick(-24.,24.)-Up*Pick(14.,35.);
                    auto Spur=[&](double T){ return Joint+Reach*T+Sag*FMath::Sin(T*Turn*.5); };
                    Bough<3,4>(Spur,Span*3.7,Wood,A);
                    for (int32 K=0;K<5;++K)
                    {
                        const double U=(1+K/2)/3.;
                        const double Angle=A+(K==4 ? 0. : (K%2 ? 1. : -1.)*Pick(.62,1.39));
                        const FVector Tip=Rad(Angle)*Pick(62.,101.)+Up*Pick(-28.,46.);
                        const auto Tint=Dye(0x728B60)*float((.58+.39*U+.16*F)*Pick(.79,1.24));
                        Spray(Spur(U),Tip,Tip.Size()*.86,Tint,true,true);
                    }
                }
            }
        }

        // Junipers form low, off-centre shelves. A few golden trees frame the courtyard turns.
        // Specialize the gate and courtyard cypresses. Other beds keep the
        // original curve evaluation, ring spacing and seed sequence.
        template<bool Detailed=false>
        void Tree(FVector P,double H,bool Pine,bool SplitTips=false,bool OpenCrown=false,bool Feather=false,bool TrackBole=false)
        {
            const bool Autumn=Qiuzhi && !Pine;
            const bool GateFan=Autumn && OpenCrown;
            const bool SouthFan=Detailed && Autumn;
            SplitTips=SplitTips || GateFan;
#if !UE_BUILD_SHIPPING
            const bool NorthBake=FParse::Param(FCommandLine::Get(),TEXT("JinCiXingyingBake"));
            const bool ExportTree=Autumn && !Variant().Parallel && (NorthBake ?
                Variant().Xingshao && (P.X==-16834. || P.X==-15058.) :
                !Variant().Xingshao && FParse::Param(FCommandLine::Get(),TEXT("JinCiQiuyingBake")));
            int32 From[LayerCount]={};
            if (ExportTree)
                for (const ELayer Id:{Bark,Grove,Sprays}) From[Id]=Layer[Id].Section.ProcIndexBuffer.Num();
#endif
            const bool Curved=Autumn || (Pine && Shuying);
            const double Phase=Pick(0,Turn);
            const FVector Drift=Rad(Phase)*H*(Pine ? .21 : .1);
            auto Axis=[&](double T)
            {
                const FVector Core=P+T*(Up*H+Drift)+Side(Drift)*(.22*FMath::Sin(9.*T));
                return Autumn ? Core+Drift*(.355*FMath::Sin(6.7*T)*T) : Core;
            };
            // Five centreline samples on the actual generated trunk. Do not
            // derive collision from foliage bounds or consume a second seed.
            if (SouthFan && Variant().Xinggen)
                for (int32 K=0;K<=4;++K) Layer[Bark].GinkgoAxis.Add(Axis(K/6.));
            if ((Detailed && Pine && Variant().Quanbai) || TrackBole)
                for (int32 K=0;K<=4;++K) Layer[Bark].BoleAxis.Add(Axis(K/6.));
            const auto Wood=Dye(Pine ? 0x674939 : 0x705442);
            if (Autumn || (Pine && Baigu)) FlutedTrunk<Detailed>(Axis,H,Wood,Phase);
            else if (Linting)
            {
                // Adjacent trunk sections share rings so the bark grain and
                // silhouette follow the bend continuously from the root flare.
                auto& Trunk=Layer[Bark];
                constexpr int32 Sides=13;
                const int32 Rings=Curved ? 16 : 8;
                for (int32 I=0;I<=Rings;++I)
                {
                    const double T=double(I)/Rings;
                    const FVector Centre=Axis(T)-(I ? FVector::ZeroVector : Up*2.);
                    const FVector Rise=(Axis(T+.04)-Axis(T-.04)).GetSafeNormal();
                    const double Radius=H*(.046-.041*T+.011*FMath::Square(FMath::Max(0.,1.-5.*T)));
                    const auto Shade=Wood*float(.72+.39*FMath::Sqrt(T));
                    for (int32 J=0;J<=Sides;++J)
                    {
                        const double U=double(J)/Sides;
                        const double Angle=Turn*U+Phase+.47*T;
                        const double Ridge=FMath::Cos(5.*Angle-2.1*T);
                        const FVector D=Rad(Angle);
                        const FVector Face=(D-Rise*FVector::DotProduct(D,Rise)).GetSafeNormal();
                        const FVector Tangent=FVector::CrossProduct(Rise,Face);
                        const FVector N=(Face+Tangent*(.22*FMath::Sin(5.*Angle-2.1*T))).GetSafeNormal();
                        const double R=Radius*(1.+Ridge*(.135-.094*T)+.057*FMath::Cos(3.*Angle));
                        const int32 V=Trunk.Vertex(Centre+Face*R,N,FVector::CrossProduct(Rise,N),
                            Shade*float(1.+.126*Ridge),U*H*.00193,(1.-T)*H/202.);
                        if (I && J) Trunk.Quad(V-Sides-2,V-Sides-1,V,V-1);
                    }
                }
            }
            else for (int32 I=0;I<8;++I)
            {
                const double T=I/8.;
                Stem(Axis(T)-Up,Axis(T+.125)+Up,H*(.047-.041*T),H*(.041-.04*T),Wood,Bark,Qingbo ? 13 : 7);
            }
            for (int32 I=0;I<5;++I)
            {
                if (Qingbo)
                {
                    const FVector Along=Rad(Phase+1.25*I);
                    const FVector Start=Axis(.14);
                    const FVector Bulge=P+(Along*.062+Up*.044)*H;
                    const FVector Toe=P+(Along*.119+Side(Along)*.028+Up*.013)*H;
                    if (Linting)
                    {
                        const double Curl=FMath::Sin(2.7*I+Phase);
                        const FVector Shoulder=Bulge+(Side(Along)*(.016*Curl)+Up*.017)*H;
                        const FVector Knob=Toe+(Side(Along)*(.025*Curl)+Up*.007)*H;
                        const FVector Foot=P+(Along*(.172+.016*Curl)+Side(Along)*.048)*H-Up*4.;
                        const FVector Roots[]={Start,Shoulder,Knob,Foot};
                        Limb(Roots,Side(Along),H,Wood,true);
                        Stem(FMath::Lerp(Shoulder,Knob,.58),P+(Along*.151-Side(Along)*.034)*H-Up*4.,
                             H*.011,1.6,Wood*.78f,Bark,6);
                        continue;
                    }
                    Stem(Start,Bulge,H*.033,H*.024,Wood,Bark,8);
                    Stem(Bulge,Toe,H*.024,H*.014,Wood*.83f,Bark,7);
                    Stem(Toe,P+Along*H*.18-Up*3,H*.014,1.2,Wood*.7f,Bark,6);
                    Stem(Bulge,Toe+Side(Along)*H*.056-Up*H*.017,H*.015,1.4,Wood*.66f,Bark,6);
                }
                else Stem(P+Up*H*.13,P+Rad(Phase+1.25*I)*H*.116-Up*3,H*.031,2,Wood,Bark,5);
            }

            for (int32 I=0;I<14;++I)
            {
                const double T=I/14., A=Phase+Phyllotaxis*I+Pick(-.24,.24);
                const FVector D=Rad(A);
                const FVector Base=Axis((Pine ? .21 : .37)+T*(Pine ? .73 : .57));
                // The gate tree reaches over the open paving and draws back on
                // the wall side. Reuse the branch phase to keep the bed seed stable.
                const bool GatePine=TrackBole && Pine;
                // At the pavilion the pond lies west of the tree. Let those
                // shelves stretch out and sweep the east tips above the path.
                const bool Pavilion=Detailed && Pine && P.Y>0. && !TrackBole;
                const double Path=D.X*.82-D.Y*.57;
                const double Outward=D.Y*(P.Y<0. ? -1. : 1.);
                const double Reach=GateFan ? 1.+.146*D.Y+.105*FMath::Sin(A*3.+Phase) :
                    SouthFan ? 1.-.13*D.X+.12*FMath::Sin(3.*A+Phase) :
                    Pavilion ? 1.-.14*Path+.11*FMath::Sin(A*2.+Phase) :
                    GatePine ? 1.+.084*Outward+.115*FMath::Sin(2.*A+Phase) : 1.;
                const double Span=H*Pick(.32,.54)*(1.-.71*T)*Reach;
                const FVector Bend=Base+D*Span*.46+Up*(Span*.19);
                // Lift the lowest boughs towards the path. Preserve each
                // tree's phase and all random draws in the rest of the bed.
                const double LiftTip=Pavilion ? .19*(1.-T)*(1.+Path)+.06*FMath::Cos(A*3.+Phase) :
                    GatePine ? .12*(1.-T)*(1.-Outward)+.056*FMath::Cos(3.*A) : 0.;
                const FVector End=Bend+D*Span*.54+Up*(Span*(Pine ? .04+LiftTip : .42));
                const FVector Bow=Side(D)*(Span*.089*FMath::Sin(A+Phase));
                const FVector LimbPath[]={Base,Base+(Bend-Base)*.73+Bow*.75,
                    Bend+(End-Bend)*.31+Bow+Up*(Span*.063),End};
                auto Arch=[&](double U)
                {
                    const double Belly=4.*U*(1.-U);
                    if (Autumn)
                    {
                        // Reach out horizontally, then lift the last third of each bough.
                        const double Lift=U*U*(.34+.09*FMath::Cos(A))+.27*U+
                            Belly*(.071*FMath::Sin(A+4.*U)+.038);
                        if (SouthFan)
                        {
                            // Lift low wood on the approach side. Leave a gap
                            // between staggered outer tips rather than a flat rim.
                            const double LiftPath=(1.-T)*(.08+.09*D.X);
                            return Base+D*(Span*U)+Bow*(Belly*1.74)+
                                Up*(Span*(Lift+U*(LiftPath+.083*FMath::Sin(A*3.2+Phase))));
                        }
                        if (GateFan)
                        {
                            const double Droop=(1.-T)*(.091+.076*FMath::Cos(2.*A+Phase));
                            const double Curl=.075*FMath::Sin(A-Phase+U*3.1);
                            const double Rise=Lift-Droop*(.7*Belly+.66*U)+.135*T*U*U;
                            return Base+D*(Span*U)+Bow*(Belly*1.54)+
                                Side(D)*(Span*Curl*Belly)+Up*(Span*Rise);
                        }
                        return Base+D*(Span*U)+Bow*(Belly*1.54)+Up*(Span*Lift);
                    }
                    const double Sag=U*(.21+.087*FMath::Sin(Phase+A))-.065;
                    return Base+(End-Base)*U+Bow*Belly+Up*(Span*Belly*(.095-Sag));
                };
                if constexpr (Detailed)
                {
                    const double Height=Autumn ? .37+.57*T : .21+.73*T;
                    const FVector Rise=(Axis(Height+.01)-Axis(Height-.01)).GetSafeNormal();
                    Bough<16,12,true>(Arch,H,Wood,A,Rise,H*(.046-.041*Height));
                }
                else if (Autumn || (Pine && Baigu)) Bough<9,9>(Arch,H,Wood,A);
                else if (Curved) Bough<8,7>(Arch,H,Wood,A);
                else if (Linting) Limb(LimbPath,Side(D),H,Wood);
                else
                {
                    Stem(Base,Bend,H*.021,H*.013,Wood,Bark);
                    Stem(Bend,End,H*.014,H*.005,Wood,Bark);
                }
                for (int32 J=0;J<5;++J)
                {
                    const double B=(Linting && J==4 ? A+.18 : A+(J-2)*.84)+
                        (GateFan ? .28*FMath::Sin(A*2.4+J*1.64) : 0.);
                    const double TJoint=Pick(.23,.93);
                    FVector Joint=Bend+(End-Bend)*TJoint;
                    if (Autumn)
                        Joint=Arch(J==4 ? .945 : .27+.16*J+.135*TJoint);
                    else if (Curved)
                        Joint=Arch(J==4 ? .945 : .34+.61*TJoint);
                    else if (Linting)
                    {
                        const double Fraction=J==4 ? 3. : 1.+1.91*TJoint;
                        const int32 Index=FMath::Min(2,int32(Fraction));
                        Joint=FMath::Lerp(LimbPath[Index],LimbPath[Index+1],Fraction-Index);
                    }
                    const FVector Tip=Joint+(Rad(B)*Pick(.058,.144)+Up*Pick(.036,.108))*H;
                    auto ShootPath=[&](double U)
                    {
                        const FVector Crook=(Side(Tip-Joint)*(.155*FMath::Sin(Phase+B))-Up*((Tip-Joint).Size()*.12));
                        // Embed the first ring in the parent. The terminal
                        // shoot first follows the grain and then turns up.
                        const FVector Start=Detailed ? Joint : Joint-(Tip-Joint).GetSafeNormal()*(H*.004);
                        const FVector Control=J==4 ? Arch(1.)+(Tip-Joint)*.16 : (Start+Tip)*.5+Crook*2.;
                        return Start*((1.-U)*(1.-U))+Control*(2.*U*(1.-U))+Tip*(U*U);
                    };
                    if constexpr (Detailed)
                    {
                        const double Along=J==4 ? .945 : Autumn ? .27+.16*J+.135*TJoint : .34+.61*TJoint;
                        Bough<6,6,true>(ShootPath,H,Wood,B,Up,H*(.0205-.016*Along));
                    }
                    else if (Curved) Bough<3,4>(ShootPath,H,Wood,B);
                    else Stem(Joint,Tip,.008*H,.002*H,Wood,Bark,Linting ? 3 : 4);
                    for (int32 K=0;K<4;++K)
                    {
                        const double Scatter=(GateFan || SouthFan) ? FMath::Sin(B*2.2+K*1.43+I) : 0.;
                        const FVector D2=Rad(B+K*Phyllotaxis+.39*Scatter);
                        const double Lift=Pine ? Pick(-.03,.11) : Pick(-.065,.19);
                        const FVector Extent=(D2*Pick(.137,.212)+Up*(Lift+.047*Scatter))*H;
                        const FLinearColor Tint=Pine ? Dye(0x719674) :
                            Dye(I%4==0 ? 0xF68B23 : I%3==0 ? 0xE9C22E : 0xFFAC26);
                        const double Width=SouthFan ? .71+.105*Scatter : 1.;
                        Spray(Tip,Extent,Pick(.18,.29)*H*Width,Tint*float(Pick(.71,1.35)*(.79+.39*T)),Pine,SplitTips,GateFan,Feather);
                    }
                    if (Pine) continue;
                    // Slender warm outer leaves break up the larger masked sprays.
                    for (int32 K=0;K<9;++K)
                    {
                        const FVector D2=Rad(B+K*Phyllotaxis);
                        const FVector Q=Joint+(Tip-Joint)*Pick(.45,1.0);
                        const FVector Shoot=(D2*Pick(.031,.062)+Up*Pick(-.015,.04))*H;
                        const auto Amber=Dye(K%3 ? 0xC68228 : 0xE5B83F);
                        // Four new spurs carry eight of the original nine leaves.
                        // Keep the old random draws for all neighbouring plants.
                        if (SplitTips && K>0) continue;
                        if (Qiuzhi)
                        {
                            // Three whorls share the curved twig. Consume the old draws
                            // above so all later shrubs, paving edges and islands stay put.
                            const double Ring=.45+.235*(K/3);
                            const double U=Ring*3.;
                            const int32 Segment=int32(U);
                            const FVector Anchor=FMath::Lerp(ShootPath(Segment/3.),ShootPath((Segment+1)/3.),U-Segment);
                            const FVector FanAxis=Rad(B+(K%3-1)*1.33+(K/3)*Phyllotaxis);
                            const FVector Fan=FanAxis*(.9*Shoot.Size())+Up*(Shoot.Z+.011*H*(K%3-1));
                            if (GateFan || SouthFan)
                                FanLeaf(Anchor,Fan.GetClampedToMaxSize(18.),Amber*.83f,FMath::Cos(B+I));
                            else FanLeaf(Anchor,Fan,Amber);
                        }
                        else if (Linting) FanLeaf(Q,Shoot,Amber);
                        else Leaf(Q,Shoot,H*.012,H*.007,Amber,Grove);
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            if (ExportTree) SaveAutumnTree(P,H,From);
#endif
            if (!Pine)
            {
                for (int32 I=0;I<41;++I)
                {
                    const FVector D=Rad(Phase+I*Phyllotaxis);
                    const FVector Q=P+D*Pick(.12,.44)*H+Up*Pick(.65,1.21);
                    PavingLeaf(Q,Rad(I*1.51)*Pick(8,16)+Up*1.44,Pick(2.6,4.5),1.43,
                         Dye(I%3 ? 0xBC7129 : 0xD9A838));
                }
            }
            Island(P,.94,false,true,Pine && SplitTips && Variant().Rongtai);
        }

        // The south pads are large enough to examine from the waterline.
        // Radial samples follow irregular veins, then fork towards the rim.
        void GaugeBlade(FVector P,const FSouthPad& Leaf,double Spin)
        {
            auto& Mesh=Layer[Ground];
            const double Phase=Spin*3.71+Leaf.X*.183+Leaf.Y*.042;
            const double Gap=.12+.055*FMath::Sin(Spin);
            const double Width=Turn-2.*Gap;
            const auto Green=Dye(Leaf.Age==0 ? 0x538352 : Leaf.Age<0 ? 0x366E52 : 0x4A783C);
            const auto Straw=Dye(0xAE8F39),Rust=Dye(0x713922),Vein=Dye(0x95A453);
            const int32 Hub=Mesh.Vertex(P+Up*.03,Up,Green*.57f+Vein*.43f);
            constexpr double Rings[]={.075,.27,.46,.62,.765,.90,.977,1.};
            constexpr double Rays[]={0.,.064,.28,.53,.76,.937};
            constexpr int32 Count=UE_ARRAY_COUNT(Rings);
            constexpr int32 Steps=12*UE_ARRAY_COUNT(Rays);
            const double Size=Leaf.Radius;
            const bool Old=Leaf.Age>0;
            for (int32 I=0;I<=Steps;++I)
            {
                const int32 Sector=I/6;
                const double T=Rays[I%6];
                auto Knot=[Phase](int32 K)
                {
                    return K==0 || K==12 ? double(K) : K+.17*FMath::Sin(2.41*K+Phase);
                };
                const double S=FMath::Lerp(Knot(Sector),Knot(Sector+1),T)/12.;
                const double A=Spin+Gap+S*Width;
                const double Lobe=FMath::Sin(.5*Turn*S);
                const double Ripple=.55*FMath::Sin(3.*A+Phase)+.32*FMath::Cos(5.*A-Spin)+.13*FMath::Sin(13.*A);
                const double Curl=FMath::Pow(FMath::Max(0.,FMath::Cos(A*3.+Phase)),4.);
                const bool Nick=Old && (I==17+FMath::Abs(Leaf.X)%13 || I==43+FMath::Abs(Leaf.Y)%17);
                const double Reach=Size*(.82+.18*Lobe+.044*Ripple+.01*FMath::Cos(19.*A));
                const double Bend=.086*FMath::Sin(Phase+A*2.)*Lobe;
                const int32 Row=Mesh.Section.ProcVertexBuffer.Num();
                for (int32 J=0;J<Count;++J)
                {
                    const double R=Rings[J],R2=R*R;
                    const double Angle=A+Bend*R;
                    const FVector D=Rad(Angle);
                    const double Roll=R2*R2*(.12+.94*Curl+.48*(1.-Lobe));
                    const double Down=J==7 ? .33 : 0.;
                    const double Rib=I%6==0 ? 1.-.82*R : 0.;
                    const double Fork=FMath::Max(0.,1.-FMath::Abs(FMath::Min(T,1.-T)-1.4*(R-.46))*6.);
                    const double Height=.054+.24*R+.29*R2*Ripple+Roll-Down+.089*Rib+.037*Fork;
                    const double Tilt=J==7 ? -.68 : .04+.08*Ripple*R+Roll*.23;
                    const double Fold=(I%6==1 ? 1. : I%6==5 ? -1. : 0.)*.086*(1.-R);
                    const FVector N=(Up-D*Tilt+Side(D)*Fold).GetSafeNormal();
                    const double Radius=Reach*R*(Nick && J>=6 ? .939 : 1.);
                    const float Patch=float(.5+.29*FMath::Sin(5.*A+Phase+R*4.)+.21*FMath::Cos(17.*A-8.*R));
                    const float Stain=FMath::Clamp((Patch-.65f)*2.7f,0.f,1.f);
                    const float Edge=float(R2*R2*R2);
                    auto C=Green*float(.77+.22*Patch+.14*R+.06*FMath::Sin(29.*A+J*3.4));
                    C=FMath::Lerp(C,Vein,float(.34*Rib+.11*Fork));
                    C=FMath::Lerp(C,Straw,Edge*(Old ? .21f+.53f*Stain : .07f+.11f*Stain));
                    if (Old && J>=4 && (Nick || (I*31+J*13+Leaf.X)%59==0))
                        C=FMath::Lerp(C,Rust,J>=6 ? .78f : .37f);
                    Mesh.Vertex(P+D*Radius+Up*Height,N,J==7 ? C*.59f : C);
                    if (I && J) Mesh.Quad(Row-Count+J-1,Row-Count+J,Row+J,Row+J-1);
                }
                if (I) Mesh.Tri(Hub,Row-Count,Row);
            }
            if (Variant().Lianyao)
            {
                // UV1 holds the rest offset from this pad's petiole in cm.
                // Reserve a negative range distinct from positive stalk phases.
                auto& V=Mesh.Section.ProcVertexBuffer;
                for (int32 I=Hub;I<V.Num();++I)
                    V[I].UV1=FVector2D(V[I].Position.X-P.X-64.,V[I].Position.Y-P.Y);
                ++Mesh.GaugeLeaves;
            }
        }

        void GaugePads(double PoolX,double Hand,const FSouthRaft& Site)
        {
            const FVector Anchor(PoolX+Hand*Site.Offset,Site.WorldY,3.32);
            if (!Variant().Lianpan)
            {
                Pads(FVector(Anchor.X,Anchor.Y,4.));
                return;
            }
            const int32 Pool=FMath::RoundToInt((PoolX+14220.)/1570.);
            const double Angle=(Pool*SouthPoolTurn+Site.TurnDegrees)*Turn/360.;
            const FVector Along=Rad(Angle);
            for (const auto& Leaf:SouthPads)
            {
                // Preserve the planting stream: height, radius and eleven
                // colour draws in Pad. Later reeds must still match their atlas.
                for (int32 I=0;I<13;++I) Seed.FRand();
                const FVector Hub=Anchor+Along*Leaf.X+Side(Along)*Leaf.Y;
                GaugeBlade(Hub,Leaf,Angle+Leaf.Degrees*Turn/360.);
            }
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
                if (Qingbo)
                {
                    Pad(C,R,J,Green);
                    continue;
                }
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

        // A gently cupped blade with a slit between the two basal lobes.
        // Paired rays flank each raised vein. The final ring turns back
        // down to the water rather than ending in a flat polygon.
        void FloatingPad(FVector P,double Radius,double Spin,int32 Age)
        {
            auto& Mesh=Layer[Ground];
            const auto Green=Dye(Age==0 ? 0x839843 : Age<0 ? 0x4D8547 : 0x658F56);
            const int32 Hub=Mesh.Vertex(P+Up*.08,Up,Dye(0xBAD26C));
            constexpr double Bands[]={.12,.37,.68,.89,.989,1.};
            constexpr double Offsets[]={0.,.095,.50,.905};
            constexpr int32 Count=UE_ARRAY_COUNT(Bands);
            const double Gap=.12+.055*FMath::Sin(Spin);
            for (int32 I=0;I<=48;++I)
            {
                const double S=(I/4+Offsets[I%4])/12.;
                const double A=Spin+Gap+S*(Turn-2.*Gap);
                const FVector Axis=Rad(A);
                const double Wave=.65*FMath::Sin(3.*A+Spin)+.35*FMath::Cos(7.*A-Spin);
                const double Lobe=FMath::Sin(S*3.14159265);
                const double Length=Radius*(.82+.18*Lobe+.034*Wave);
                const bool Vein=I%4==0;
                const double Fold=(I%4==1 ? 1. : I%4==3 ? -1. : 0.);
                const int32 Row=Mesh.Section.ProcVertexBuffer.Num();
                for (int32 J=0;J<Count;++J)
                {
                    const double R=Bands[J];
                    const double Roll=J==4 ? .34 : J==5 ? -.06 : 0.;
                    const FVector Ray=Rad(A+.056*R*FMath::Sin(Spin+A*2.));
                    const double Height=.09+.26*R+.27*R*R*Wave+Roll+
                        (Vein ? .095*(1.-R) : 0.)+.12*(1.-Lobe)*R;
                    const FVector N=(Up-Ray*(.04+R*.12*Wave+(J==4 ? .24 : J==5 ? -.66 : 0.))+
                        Side(Axis)*(.098*Fold*(1.-R))).GetSafeNormal();
                    const float Bright=float(.89+.15*R+.10*Wave+.07*FMath::Sin(I*1.5+J*2.+Spin));
                    auto Tint=Green*Bright;
                    if (Vein) Tint*=FLinearColor(1.65f,1.36f,.92f);
                    if (J>=4) Tint*=J==4 ? FLinearColor(1.56f,1.18f,.67f) : FLinearColor(.70f,.68f,.52f);
                    Mesh.Vertex(P+Ray*(Length*R)+Up*Height,N,Tint);
                    if (I && J) Mesh.Quad(Row-Count+J-1,Row-Count+J,Row+J,Row+J-1);
                }
                if (I) Mesh.Tri(Hub,Row-Count,Row);
            }
        }

        // A submerged skirt, a dark waterline and a lopsided crown. Keep the
        // angular offsets coherent up each stone so the sides don't twist.
        void WaterPebble(FVector P,double Radius,double Height,double Spin,double Flat,FLinearColor Tint)
        {
            auto& Rock=Layer[Grove];
            TGuardValue<double> Finish(Rock.StillUV,-2.);
            const FVector X=Rad(Spin),Y=Side(X);
            constexpr double Width[]={.88,1.,.95,.78,.43};
            constexpr double Lift[]={-4.,-.42,.14,.60,.89};
            constexpr double Slope[]={-.35,.05,.35,.94,2.75};
            constexpr int32 N=12;
            const int32 Start=Rock.Section.ProcVertexBuffer.Num();
            for (int32 Ring=0;Ring<5;++Ring)
            {
                for (int32 I=0;I<N;++I)
                {
                    const double A=Turn*I/N,C=FMath::Cos(A),S=FMath::Sin(A);
                    const double Rib=.11*FMath::Cos(3.*A+Spin)+.057*FMath::Sin(5.*A-Spin);
                    const double Wave=.105*C+.065*S+Rib*.49;
                    const double Z=Ring<2 ? Lift[Ring] : Height*Lift[Ring]*(1.+Wave);
                    const FVector At=P+(X*C+Y*(Flat*S))*(Radius*Width[Ring]*(1.+Rib))+
                        X*(Radius*.03*Ring)+Up*Z;
                    const FVector Normal=(X*C+Y*(S/Flat)+Up*(Slope[Ring]*Radius/Height)).GetSafeNormal();
                    const float Bloom=float(FMath::Clamp(.42+.39*S+.32*FMath::Sin(2.*A+Spin)+Rib,0.,1.));
                    const FLinearColor Patina=Tint*(1.f-Bloom)+Dye(0x69723D)*Bloom;
                    constexpr float Exposure[]={.18f,.28f,.48f,.88f,1.04f};
                    Rock.Vertex(At,Normal,Patina*(Exposure[Ring]*float(1.+Wave)));
                    if (Ring)
                    {
                        const int32 K=Start+(Ring-1)*N;
                        const int32 J=(I+1)%N;
                        Rock.Quad(K+I,K+J,K+J+N,K+I+N);
                    }
                }
            }
            const int32 Cap=Rock.Vertex(P+Up*Height+X*(Radius*.14),Up,Tint);
            for (int32 I=0;I<N;++I)
                Rock.Tri(Start+4*N+I,Start+4*N+(I+1)%N,Cap);
        }

        // Sparse fans between stones. A separate stream preserves all existing
        // reed blades and the pad positions used by the water shader.
        void RushFoot(FVector Base,FVector Along,FVector In,const FReedSite& Site)
        {
            FRandomStream Local(1357+Site.X);
            auto PickLocal=[&](double A,double B){return A+(B-A)*Local.FRand();};
            const int32 Count=FMath::RoundToInt(Site.Spread/17.);
            for (int32 I=0;I<Count;++I)
            {
                const double T=2.*(I+PickLocal(.23,.77))/Count-1.;
                const FVector P=Base+Along*(Site.Spread*T)+In*(15.*T*T+PickLocal(-9.,4.));
                const double Spin=PickLocal(0.,Turn),R=PickLocal(7.2,15.7);
                const FVector Shore=P+Up*3.2;
                WaterPebble(Shore,R,R*PickLocal(.42,.75),Spin,.71,Dye(0x807867));
                WaterPebble(Shore+Along*(R*.91)+In*(R*.68),R*.58,R*.33,Spin+1.37,.84,Dye(0x656961));
                WaterPebble(Shore-Along*R+In*(R*.49),R*.42,R*.21,Spin-.85,.64,Dye(0x928875));
                const FVector Foot=P+In*(R*.76);
                for (int32 J=0;J<5;++J)
                {
                    const double A=Spin+J*Phyllotaxis;
                    const FVector D=Along*FMath::Cos(A)+In*FMath::Sin(A);
                    const double H=PickLocal(12.,26.)*(1.-.12*J);
                    const FVector Reach=D*(H*(.31+.21*J))+In*(H*.24)+Up*H;
                    RushBlade(Foot+D*1.4,Reach,H*.057,H*(.16+.068*J),
                        Dye(J==4 ? 0xB59855 : J%2 ? 0x7A933B : 0x93AB4A),FMath::Sin(A),5,true);
                }
            }
        }

#if !UE_BUILD_SHIPPING
        // Export the exact 12-tuft strip in water-relative coordinates before
        // patch centring. The three pools have distinct layouts and seed heads.
        void SaveGaugeStand(double PoolX,double SideSign,int32 First) const
        {
            const auto& M=Layer[Ground].Section;
            const FVector Origin(PoolX+SideSign*414.,-6110.,3.2);
            TArray<float> Data;
            Data.Reserve(8*(M.ProcIndexBuffer.Num()-First));
            for (int32 I=First;I<M.ProcIndexBuffer.Num();++I)
            {
                const auto& V=M.ProcVertexBuffer[M.ProcIndexBuffer[I]];
                const FVector P=V.Position-Origin;
                Data.Append({float(P.X),float(P.Y),float(P.Z),float(V.UV0.X),float(V.UV0.Y),
                    float(V.Color.R),float(V.Color.G),float(V.Color.B)});
            }
            const FString File=FPaths::ProjectSavedDir()/TEXT("Pujing/stands")/
                FString::Printf(TEXT("bank_%d.bin"),int32(PoolX));
            const TArrayView<const uint8> Bytes(reinterpret_cast<const uint8*>(Data.GetData()),Data.Num()*sizeof(float));
            if (FPaths::FileExists(File) || !FFileHelper::SaveArrayToFile(Bytes,*File))
            {
                UE_LOG(LogTemp,Error,TEXT("JC_PUJING_EXPORT refused %s"),*File);
                return;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_PUJING_EXPORT x=%d faces=%d"),int32(PoolX),Data.Num()/24);
        }

        // Export one stand before centring. Omit the cylindrical stems and
        // seed heads handled by Suibo, and stop before adding the floating pads.
        void SaveBankStand(FVector Base,const FReedSite& Site,int32 LeafStart,int32 RockStart) const
        {
            TArray<float> Data;
            const FVector Origin=Base+Up*3.2;
            for (const ELayer Id:{Ground,Grove})
            {
                const auto& M=Layer[Id].Section;
                const int32 First=Id==Ground ? LeafStart : RockStart;
                Data.Reserve(Data.Num()+8*(M.ProcIndexBuffer.Num()-First));
                for (int32 I=First;I<M.ProcIndexBuffer.Num();I+=3)
                {
                    if (M.ProcVertexBuffer[M.ProcIndexBuffer[I]].UV0.X>3.) continue;
                    for (int32 J=0;J<3;++J)
                    {
                        const auto& V=M.ProcVertexBuffer[M.ProcIndexBuffer[I+J]];
                        const FVector P=V.Position-Origin;
                        Data.Append({float(P.X),float(P.Y),float(P.Z),float(V.UV0.X),float(V.UV0.Y),
                            float(V.Color.R),float(V.Color.G),float(V.Color.B)});
                    }
                }
            }
            const FString File=FPaths::ProjectSavedDir()/TEXT("Yeying/stands")/
                FString::Printf(TEXT("bank_%d.bin"),Site.X);
            const TArrayView<const uint8> Bytes(reinterpret_cast<const uint8*>(Data.GetData()),Data.Num()*sizeof(float));
            if (!FFileHelper::SaveArrayToFile(Bytes,*File))
            {
                UE_LOG(LogTemp,Error,TEXT("JC_YEYING_EXPORT failed %s"),*File);
            }
            else
            {
                UE_LOG(LogTemp,Display,TEXT("JC_YEYING_EXPORT x=%d faces=%d"),Site.X,Data.Num()/24);
            }
        }
#endif

        // Last pass in this bed, with no draws from the trees' random stream.
        // Progressively lower, amber outer leaves bend towards the water.
        void WaterFringe(FVector Centre)
        {
            FRandomStream Riparian(72019);
            auto Vary=[&](double A,double B){ return A+(B-A)*Riparian.FRand(); };
            const bool Seeded=Variant().Pusui;
            for (const auto& Site:NorthBank)
            {
                const FVector Base=Centre+FVector(Site.X,Site.Y,0.);
                const FVector Along(Site.Drift,0.,0.),In(0.,Site.Y>0 ? -1. : 1.,0.);
#if !UE_BUILD_SHIPPING
                const int32 LeafStart=Layer[Ground].Section.ProcIndexBuffer.Num();
                const int32 RockStart=Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
                if (Variant().Puji) RushFoot(Base,Along,In,Site);
                const double Phase=Vary(-.5,.5);
                for (int32 J=-2;J<=2;++J)
                {
                    const double T=J*.47+Vary(-.113,.113);
                    const FVector Root=Base+Along*(Site.Spread*T)+
                        In*(Vary(-11.,12.)+15.*T*T)-Up*1.5;
                    const double Size=Site.Height*(1.-.49*T*T-.12*T)*Vary(.83,1.09);
                    // Six mature stands. A shorter second stem rises from a
                    // neighbouring root only in the three tallest stands.
                    if (Seeded && Site.Height>=52 && (J==0 || (Site.Height>=68 && J==Site.Drift)))
                    {
                        const double Tilt=Phase+J*1.91;
                        const FVector Axis=(Along*FMath::Sin(Tilt)+In*FMath::Cos(Tilt)).GetSafeNormal();
                        // Limit the height above the blade tips in the two tallest fans.
                        const double H=J==0 ? FMath::Min(Site.Height,62)*(1.12+.14*Phase) :
                            Site.Height*(.79-.11*Phase);
                        const FVector Collar=Root+H*(Up+Axis*(J==0 ? .11 : .22));
                        ReedHead(Root,Collar,Axis,H,J!=0);
#if !UE_BUILD_SHIPPING
                        // Export unbent world coordinates for the north pool's reflection check.
                        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")))
                        {
                            UE_LOG(LogTemp,Display,TEXT("JC_SEED_STALK root=%.4f,%.4f,%.4f collar=%.4f,%.4f,%.4f side=%d"),
                                Root.X,Root.Y,Root.Z+3600.,Collar.X,Collar.Y,Collar.Z+3600.,int(J!=0));
                        }
#endif
                    }
                    for (int32 K=0;K<7;++K)
                    {
                        const double Age=K/6.,Yaw=Phase+K*Phyllotaxis+J*1.41+Vary(-.32,.32);
                        const double Fold=FMath::Sin(Yaw);
                        const FVector D=Along*FMath::Cos(Yaw)+In*(.27+.73*Fold);
                        const FVector Reach=(D*(.18+.55*Age)+In*(.04+.12*Age)+
                            Up*((1.-Age*Age)*Vary(.76,1.07)+.075))*Size;
                        const auto C=Dye(K>=5 && Fold<-.14 ? 0xBE9753 : K<3 ? 0x709044 : 0x597635);
                        RushBlade(Root+D*2.,Reach,Size*Vary(.018,.032),Size*(.042+.24*Age),
                            C*float(Vary(.74,1.14)),Fold,K<3 ? 5 : K<5 ? 7 : 10,false,
                            Seeded ? Age*(.68+.31*FMath::Cos(Yaw*2.)) : 0.);
                    }
                    if (J==-2 || J==2) continue;
                    // Low offshoots fill only the middle of the clump. Separate
                    // their roots in depth instead of repeating the bank line.
                    const FVector Shoot=Root+Along*Vary(5.,14.)+In*(J ? 12. : -9.);
                    for (int32 K=0;K<4;++K)
                    {
                        const double Yaw=Phase-J+K*Phyllotaxis;
                        const FVector D=Along*FMath::Sin(Yaw)+In*FMath::Cos(Yaw);
                        const double H=Size*Vary(.24,.54);
                        RushBlade(Shoot,D*(H*.67)+Up*(H*(.84-.2*K)),H*.043,H*.24,
                            Dye(K==3 ? 0x9B813D : 0x637C33),FMath::Sin(Yaw),4,true);
                    }
                }
#if !UE_BUILD_SHIPPING
                if (Seeded && !Variant().Parallel && FParse::Param(FCommandLine::Get(),TEXT("JinCiYeyingBake")))
                    SaveBankStand(Base,Site,LeafStart,RockStart);
#endif
                // Three separated young pads in the lee of the tallest blades.
                for (int32 K=-1;K<=1;++K)
                {
                    const FVector P=Base+Along*(Site.Spread*.61+K*29.)+
                        In*((K ? 76. : 98.)+Vary(-7.,7.))+Up*Vary(3.5,4.);
                    // Consume the same variations before moving on to the next clump.
                    const double Radius=Vary(9.,14.);
                    if (Variant().Lianmai)
                    {
                        const auto& Leaf=BankPads[K+1];
                        const FVector Hub=Base+Along*(Site.Spread*.61+Leaf.Along)+In*Leaf.Inward+Up*3.36;
                        FloatingPad(Hub,Leaf.Radius*(.81+.002*Site.Spread),Phase+Site.Drift*3.+K*2.17,K);
                    }
                    else Pad(P,Radius,Site.Drift*3+K,Dye(K ? 0x597840 : 0x789148));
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
                        const double Height=Pick(42,87);
                        if (Variant().Puting && X==-22600. && SX<0.)
                        {
                            // Reuse every west-end tuft and random draw. Keep roots
                            // off the rim and leave the first lotus at x=-23534 free.
                            constexpr double Run[]={0.,39.,66.,188.,219.,582.,617.};
                            constexpr double Bank[]={13.,-12.,22.,-17.,12.,9.,-14.};
                            constexpr double Scale[]={1.16,1.58,.86,1.43,.97,1.23,.73};
                            const double Offset=13.*FMath::Sin(Y*.019+I*2.7+SY);
                            const FVector Root=Q+FVector(Run[I]+Offset,SY*Bank[I],0.);
#if !UE_BUILD_SHIPPING
                            UE_LOG(LogTemp,Display,TEXT("JC_PUZE_ROOT y=%.0f bank=%.0f i=%d x=%.3f v=%.3f size=%.3f"),
                                Y,SY,I,Root.X-X+Length*.5,SY*(Root.Y-Y)+Span*.5,Height*Scale[I]);
#endif
                            Tuft(Root,Height*Scale[I],true,false,false,0.,SY);
                        }
                        else Tuft(At,Height,true);
                    }
                    if (SX==SY) Pads(Q-FVector(149*SX,71*SY,-3.2));
                }
            }
        }

        // Three closed, flattened rings taper into a long bristle. The axis
        // comes from the spikelet, so even grains viewed edge-on have volume.
        void ApronGrain(FVector P,FVector Aim,double L,FLinearColor Hue,bool Channel)
        {
            auto& Out=Layer[Ground];
            if (Channel) ++Out.ChannelGrains;
            else ++Out.Grains;
            const FVector Axis=Aim.GetSafeNormal(),X=FVector::CrossProduct(Axis,TangentFor(Axis)).GetSafeNormal();
            const FVector Y=FVector::CrossProduct(Axis,X);
            const int32 Root=Out.Vertex(P,-Axis,X,Hue*.52f,6.5,1.);
            constexpr int32 N=5;
            constexpr double Height[]={.18,.48,.78},Width[]={.081,.129,.037},Slope[]={-.53,.04,.42};
            for (int32 J=0;J<3;++J)
            {
                const FVector Centre=P+Aim*Height[J]+Y*(L*.036*(J==1 ? 1. : .5));
                for (int32 K=0;K<N;++K)
                {
                    const double A=Turn*K/N,C=FMath::Cos(A),S=FMath::Sin(A);
                    const FVector Normal=(X*C+Y*(S/.68)+Axis*Slope[J]).GetSafeNormal();
                    Out.Vertex(Centre+(X*C+Y*(.68*S))*(Width[J]*L),Normal,TangentFor(Normal),
                        Hue*float(.65+.22*J+.12*C),6.5+.5*C,1.-Height[J]);
                }
            }
            const int32 Tip=Out.Vertex(P+Aim*1.18,Axis,X,Dye(0xE4CC84),6.5,0.);
            for (int32 K=0;K<N;++K)
            {
                const int32 A=Root+1+K,B=Root+1+(K+1)%N;
                Out.Tri(Root,B,A);
                Out.Quad(A,B,B+N,A+N);
                Out.Quad(A+N,B+N,B+2*N,A+2*N);
                Out.Tri(A+2*N,B+2*N,Tip);
            }
        }

        // Slim seed stalks share a phase in UV1 with all their attached
        // spikelets. Weight is quadratic from a stationary foot to a free tip.
        void ApronSpike(FVector Foot,double H,double A,bool Channel=false)
        {
            auto& V=Layer[Ground].Section.ProcVertexBuffer;
            const FVector D=Rad(A),S=Side(D);
            const double Phase=38.+FMath::Sin(A)*2.;
            const double Power=FMath::Clamp(H/49.,.45,1.1);
            constexpr double Joints[]={0.,.29,.53,.70,.79,.85,.91,.965,1.};
            auto At=[&](double T)
            {
                return Foot+H*(D*(T*(.09+.36*T))+Up*(T*(1.16-.16*T*T))+
                    S*(.051*FMath::Sin(T*4.)));
            };
            // Preserve the fine tip at the approach camera's pixel scale.
            const bool Detailed=Variant().Suifeng;
            auto Radius=[Detailed,Channel](double T)
            {
                if (Channel) return .175-.081*T;
                return Detailed ? .305-.104*T : .21-.124*T;
            };
            for (int32 J=1;J<UE_ARRAY_COUNT(Joints);++J)
            {
                const double T=Joints[J-1],U=Joints[J];
                const int32 Start=V.Num();
                Stem(At(T),At(U),Radius(T),Radius(U),Dye(0x9A9646),Ground,4);
                const int32 End=V.Num();
                for (int32 K=Start;K<End;++K)
                {
                    const double W=((K-Start)%2) ? U : T;
                    V[K].UV1=FVector2D(Phase,Power*W*W);
                }
                if (J==1 || J==2)
                {
                    const FVector Aim=(Rad(A+J*2.37)*.24+Up*.12)*H;
                    if (Detailed)
                        Sedge(At(U),Aim,.62,H*.083,Dye(0x9BB554),8,true);
                    else Blade(At(U),Aim,.52,H*.091,Dye(0x92A545),Ground,true);
                }
                if (J>=(Channel ? 6 : 4))
                {
                    const int32 Count=Channel ? 2 : 3;
                    for (int32 I=0;I<Count;++I)
                    {
                        const FVector Ray=Rad(A+J*Phyllotaxis+I*Turn/Count);
                        const double L=H*(.085-.006*(J-4));
                        const FVector Aim=(D*.52+Up*.62+Ray*(.64-.047*(J-4)))*L;
                        if (Detailed)
                            ApronGrain(At(U),Aim,L,Dye(I==0 ? 0xD1B565 : (I==1 ? 0xA3A449 : 0xADB95B)),Channel);
                        else Blade(At(U),Aim,L*.145,L*.12,Dye(I ? 0xB6AE58 : 0xD1B968),Ground,true);
                    }
                }
                for (int32 K=End;K<V.Num();++K)
                    V[K].UV1=FVector2D(Phase,Power*U*U);
            }
        }

        // A flattened mound with buried edges, a shaded centre and
        // irregular pads of moss along the exposed side of the stone.
        void ApronSoil(FRandomStream& Stream,FVector Centre,double Length,double Breadth,double Rise,FLinearColor Tint,bool Small=false,bool Rounded=false,bool Distant=false)
        {
            auto& Out=Layer[Ground];
            const FVector Along(1.,0.,0.);
            auto Range=[&](double A,double B){return A+(B-A)*Stream.FRand();};
            if (Rounded)
            {
                // Spend the same 12 x 4 draws as the sediment below. Root
                // positions and the far silhouette stay on the same seed.
                double Noise[8][6];
                for (auto& Row:Noise)
                    for (double& Sample:Row) Sample=Stream.FRand();
                const double Phase=Noise[0][5]*Turn;
                const auto Crown=Rad(Phase)*(.17*FMath::Min(Length,Breadth));
                const int32 Top=Out.Vertex(Centre+Crown+Up*Rise,Up,Along,Tint*.97f,-2.,-2.);
                // Keep the crown and wet stone sample when the far mesh
                // drops the inner ring. Six sides still cost 18 triangles.
                const int Sectors=Distant ? 6 : 8, Stride=Distant ? 2 : 3;
                for (int J=0;J<Sectors;++J)
                {
                    const auto& R=Noise[(J*8+Sectors/2)/Sectors];
                    const auto D=Rad(Phase+(J+.22*R[0])*Turn/Sectors);
                    const auto Radius=FVector(D.X*Length,D.Y*Breadth,0.)*(.91+.18*R[1]);
                    auto Ring=[&](double Width,double Height,double Slope,float Light)
                    {
                        const auto N=FVector(D.X*Slope/Length,D.Y*Slope/Breadth,1./Rise).GetSafeNormal();
                        const auto P=Centre+Crown*(1.-Width)+Radius*Width+Up*Height;
                        Out.Vertex(P,N,TangentFor(N),Tint*(Light*float(.85+.23*R[2])),-2.,-2.);
                    };
                    if (Distant) Ring(.79,Rise*(.56+.15*R[4]),1.23,.81f);
                    else
                    {
                        Ring(.44,Rise*(.88+.09*R[3]),.43,.96f);
                        Ring(.86,Rise*(.43+.19*R[4]),1.58,.73f);
                    }
                    Ring(1.02,-.63,6.,.36f);
                }
                for (int J=0;J<Sectors;++J)
                {
                    const int32 A=Top+1+Stride*J,B=Top+1+Stride*((J+1)%Sectors);
                    Out.Tri(Top,A,B);
                    Out.Quad(A,A+1,B+1,B);
                    if (!Distant) Out.Quad(A+1,A+2,B+2,B+1);
                }
                return;
            }
            const int32 C=Out.Vertex(Centre+Up*Rise,Up,Along,Tint*.56f,-3.,-3.);
            // Advance the full sequence for both shapes. Otherwise reducing
            // a small pebble also moves every later root in this quadrant.
            constexpr int32 Sides=12;
            const int32 N=Small ? Sides/2 : Sides;
            for (int32 J=0;J<Sides;++J)
            {
                const double A=Turn*J/Sides;
                const FVector Dir=Rad(A);
                const FVector Radius(Dir.X*Length,Dir.Y*Breadth,0.);
                const FVector Normal=(Up+Dir*.46).GetSafeNormal();
                const auto Hue=Tint*float(Range(.63,1.19));
                const FVector Shoulder=Centre+Radius*Range(.53,.73)+Up*(Rise*Range(.37,.94));
                const double Rim=Range(.92,1.2);
                if (Small && (J&1)) continue;
                Out.Vertex(Shoulder,Normal,TangentFor(Normal),Hue,-3.,-3.);
                Out.Vertex(Centre+Radius*Rim-Up*.63,
                    Normal,TangentFor(Normal),Hue*.51f,-3.,-3.);
            }
            for (int32 J=0;J<N;++J)
            {
                const int32 A=C+1+J*2,B=C+1+((J+1)%N)*2;
                Out.Tri(C,A,B);
                Out.Quad(A,A+1,B+1,B);
            }
        }

        // Two pockets flank the third channel. Keep roots off the apron,
        // and isolate the stream so the remaining trees never move.
        void CanalSkirt(FVector Centre,double Sign,bool East)
        {
            const double Toward=East ? 1. : -1.;
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream((East ? 9371 : 9413)+(Sign>0 ? 53 : 0)));
#if !UE_BUILD_SHIPPING
            const int32 Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int32 Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const FVector Along(0.,Sign,0.),Across(Toward,0.,0.);
            const double Lean=Sign*Toward;
            ApronSoil(Seed,Centre,East ? 118. : 148.,East ? 93. : 117.,8.,Dye(0x675C43));
            for (int J=-2;J<=2;++J)
            {
                const double T=J*.5,Size=1.-.39*T*T+.12*Lean*T;
                const FVector P=Centre+Along*(T*(East ? 207. : 184.)+Pick(-11.,11.))+
                    Across*(126.-74.*T*T+Lean*T*57.+Pick(-12.,12.));
                ApronSoil(Seed,P+Across*(14.*Size),69.*Size,102.*Size,8.*Size,Dye(J%2 ? 0x746647 : 0x67643F));
                // Break the exposed soil silhouette at paving level. Keep
                // the original seed sequence for the taller leaf tier.
                {
                    TGuardValue<FRandomStream> Fringe(Seed,FRandomStream(Seed.GetCurrentSeed()+17u));
                    for (int K=-1;K<=1;++K)
                    {
                        const FVector Q=P+Along*(K*49.*Size)-Across*(Size*Pick(26.,53.));
                        const double R=Pick(23.,38.)*Size;
                        Stone(Q,R,Pick(.63,.94),R*Pick(.42,.86));
                        const FVector Foot=Q-Along*(R*.71)-Across*(R*.44);
                        MossCushion(Foot,Along,R*.92,5.);
                        Stone(Foot-Across*(R*.74),R*.41,.81,R*.24);
                        for (int L=0;L<7;++L)
                        {
                            const FVector D=Rad(L*Phyllotaxis+J);
                            const double H=Pick(19.,48.)*Size;
                            const double Spread=.24+.106*L;
                            const auto Hue=Dye(L==6 ? 0xAD924C : L%2 ? 0x7E944B : 0x536832);
                            Leaf(Foot+Up*2.,(D*Spread+Up*(.98-Spread))*H,H*.088,H*.37,Hue);
                        }
                    }
                }
                for (int I=-1;I<=1;++I)
                {
                    const FVector Q=P+(Along*(I*54.+Pick(-12.,12.))+Across*Pick(14.,61.))*Size;
                    const double R=Size*Pick(24.,46.);
                    MossCushion(Q,Along,R,6.*Size);
                    const FVector Root=Q-Along*(R*.38);
                    ApronSoil(Seed,Root,R*.57,R*.64,R*Pick(.24,.47),Dye(I ? 0x756B59 : 0x66664C));
                    // A broad folded lower tier holds in silhouette at the
                    // path. Shorter, finer tips take over near the bank.
                    const double H=Size*Pick(33.,63.);
                    const double Phase=Pick(0.,Turn);
                    for (int K=0;K<10;++K)
                    {
                        const FVector D=Rad(Phase+K*Phyllotaxis);
                        const double Reach=.18+.078*K;
                        const double L=H*Pick(.68,1.09);
                        const auto Hue=Dye(K==8 ? 0x968548 : K%3 ? 0x678447 : 0x476034);
                        Leaf(Q+D*3.+Up*2.,(D*Reach+Up*(.99-1.02*Reach))*L,
                            L*(.047+.051*Reach),L*(.14+.28*Reach),Hue);
                    }
                    for (int K=0;K<4;++K)
                    {
                        const FVector D=Rad(Phase+K*Phyllotaxis);
                        Arc(Q+D*4.,(D*Pick(.22,.61)+Up*Pick(.44,1.09))*H,
                            Pick(.94,1.67),H*.23,Dye(K==2 ? 0xAB934F : 0x839452),Ground,5);
                    }
                    if (!I && (J==-1 || J==2)) Fern(Q+Up*3.,H*1.18);
                    if (I && J%2)
                    {
                        TGuardValue<FRandomStream> Lip(Seed,FRandomStream(Seed.GetCurrentSeed()+31u));
                        Stone(Q+Along*(R*.79)+Across*(R*.29),R*.72,.81,R*.55);
                    }
                    for (int K=0;K<3;++K)
                    {
                        const FVector Edge=Q+(Across*Pick(.68,1.34)+Along*Pick(-.67,.67))*R;
                        const double G=Pick(4.,12.)*Size;
                        ApronSoil(Seed,Edge,G,G*.78,G*.36,Dye(K ? 0x7B715B : 0x596337),true);
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int32 Bad=0;
            double Nearest=9999.,Gap=9999.,Peak=0.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    const auto& P=Q.Position;
                    Nearest=FMath::Min(Nearest,Sign*P.Y);
                    Gap=FMath::Min(Gap,Toward*(-24900.-P.X)-145.);
                    Peak=FMath::Max(Peak,P.Z);
                    if (P.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        P.Z< -5. || P.Y*Sign>1800. || FMath::Abs(P.X-Centre.X)>310.) ++Bad;
                }
            }
            const int32 Faces=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_QUPAN x=%.0f bank=%d tris=%d nearest=%.1f gap=%.1f height=%.1f invalid=%d"),
                Centre.X,Sign>0 ? 1 : -1,Faces,Nearest,Gap,Peak,Bad);
#endif
        }

        // Western pools. Extend both cypress skirts along the outer bank.
        // Leave the central cross path open and the coping free of foliage.
        void CypressBays(double Sign)
        {
            const bool North=Sign>0.;
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(North ? 62867 : 62869));
#if !UE_BUILD_SHIPPING
            const int Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            for (int End=0;End<2;++End)
            {
                const double X=(End ? -21495. : -23530.)+Sign*91.;
                const double Into=End ? -1. : 1.;
                const double Y=End ? 1812. : 1720.;
                const bool Large=North!=(End==0);
                const double Span=Large ? 694. : 519.;
                const double Phase=Pick(0.,Turn);
                for (int I=0;I<6;++I)
                {
                    const double T=I*.2;
                    const double Reach=1.-.48*T*T;
                    const double Bend=49.*FMath::Sin(Phase+T*6.)+Pick(-21.,21.);
                    const auto P=FVector(X+Into*(118.+Span*T),Sign*(Y+(1770.-Y)*T+Bend),0.);
                    ApronSoil(Seed,P,147.*Reach,111.*Reach,13.*Reach,Dye(I%2 ? 0x665941 : 0x485131));
                    if (I==1)
                        Shrub(P+Up*5.,Large ? Pick(104.,123.) : Pick(70.,85.),false,true);
                    if (I==2 || I==4)
                        Fern(P+FVector(Into*19.,-Sign*27.,6.),Pick(54.,82.)*Reach);
                    for (int J=0;J<3;++J)
                    {
                        const double Sideward=J==0 ? 1. : -1.;
                        const auto Foot=P+FVector((J-1)*52.+Pick(-17.,17.),Sideward*Sign*Pick(56.,109.),0.)*Reach;
                        const double Radius=Reach*Pick(17.,42.);
                        MossCushion(Foot,FVector(1.,0.,0.),Radius*1.73,Radius*.29);
                        if (J==1 || (J==0 && I%2))
                            Stone(Foot,Radius,.78,Radius*Pick(.49,1.15));
                        const auto Root=Foot+FVector(Into*Radius*.73,0.,3.);
                        const double Size=Pick(36.,76.)*Reach;
                        for (int L=0;L<9;++L)
                        {
                            const double A=L*Phyllotaxis+Phase+I+J*.73;
                            const double U=L/8.;
                            const auto Dir=Rad(A);
                            const auto D=(Dir*(.14+.78*U)+Up*(1.09-U))*Size*Pick(.72,1.15);
                            Sedge(Root+Dir*3.,D,Pick(2.1,3.8)*Reach,Size*(.15+.26*U),
                                  Dye(L<3 ? 0x91A658 : L%2 ? 0x537544 : 0x41633D),4,true);
                        }
                    }
                    // Rounded shade leaves in offset rosettes bridge the bare
                    // shoulder between larger stones. Preserve the bed stream.
                    TGuardValue<FRandomStream> Leaves(Seed,FRandomStream((North ? 72201 : 83121)+End*131+I));
                    const auto Edge=P+FVector(Into*57.,-Sign*85.,0.)*Reach;
                    MossCushion(Edge,FVector(1.,0.,0.),56.*Reach,8.*Reach);
                    for (int J=0;J<3;++J)
                    {
                        const auto Centre=P+FVector(Into*((J-1.)*72.+Pick(-16.,16.)),
                            Sign*((J==1 ? 17. : -63.)+Pick(-19.,19.)),0.)*Reach;
                        const double Size=Reach*Pick(38.,72.)*(J==1 ? 1.18 : .94);
                        if (J!=1)
                            ApronSoil(Seed,Centre+FVector(0.,-Sign*44.*Reach,0.),47.*Reach,39.*Reach,
                                      6.*Reach,Dye(0x526037),true);
                        for (int L=0;L<11;++L)
                        {
                            const double U=L/10.;
                            const auto D=Rad(L*Phyllotaxis+Phase+J*2.23+Pick(-.31,.31));
                            const auto Axis=(D*(.24+.72*U)+Up*(1.04-.90*U))*Size*Pick(.69,1.1);
                            const auto Hue=Dye(L<3 ? 0x95AD5E : J==1 ? 0x477954 : 0x63854A);
                            Ovate(Centre+D*3.+Up*3.,Axis,Axis.Size()*.88,Hue,.76-.22*U);
                        }
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            double Nearest=9999.,Peak=0.,Gap=9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    const auto& P=Q.Position;
                    Nearest=FMath::Min(Nearest,P.Y*Sign);
                    Peak=FMath::Max(Peak,P.Z);
                    Gap=FMath::Min(Gap,FMath::Abs(P.X+22512.-Sign*91.));
                    if (P.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        P.X< -23800. || P.X> -21190. || P.Y*Sign>2090. || P.Z< -10.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_BAIWAN bank=%d tris=%d nearest=%.1f gap=%.1f height=%.1f invalid=%d"),
                North ? 1 : -1,Tris,Nearest,Gap,Peak,Bad);
#endif
        }

        // Follow each exposed soil edge where it meets the paving. Keep
        // indices, never references, while growing the same vertex buffer.
        void BedMargins(double Sign,const int (&Beds)[2][5])
        {
            TGuardValue<FRandomStream> Restore(Seed,FRandomStream(Sign>0. ? 64121 : 90173));
            const auto& Soil=Layer[Ground].Section.ProcVertexBuffer;
#if !UE_BUILD_SHIPPING
            const int Start[]={Soil.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
            int Count=0;
#endif
            for (int Bed=0;Bed<2;++Bed)
            for (int J=0;J<5;++J)
            {
                const int Base=Beds[Bed][J];
                const FVector Centre=Soil[Base].Position;
                const auto Foot=[&](int I)
                {
                    const int K=Base+1+2*(I%12);
                    const FVector A=Soil[K].Position,B=Soil[K+1].Position;
                    return FMath::Lerp(A,B,A.Z/(A.Z-B.Z));
                };
                for (int I=0;I<12;++I)
                {
                    // Test overlap against the neighbouring mounds. The
                    // bend exposes diagonal edges even on interior mounds.
                    const FVector A=Foot(I),B=Foot(I+1);
                    const FVector Out=((A+B)*.5-Centre).GetSafeNormal2D();
                    const FVector Along=(B-A).GetSafeNormal2D();
                    const FVector Mid=(A+B)*.5+Out*6.;
                    bool Buried=false;
                    for (int K=0;K<5;++K)
                    {
                        if (J==K) continue;
                        const FVector D=Mid-Soil[Beds[Bed][K]].Position;
                        const double Scale=1.-.38*FMath::Square(K*.25);
                        if (FMath::Square(D.X/106.)+FMath::Square(D.Y/89.)<Scale*Scale)
                        {
                            Buried=true;
                            break;
                        }
                    }
                    if (Buried) continue;
                    const double R=FMath::Clamp((B-A).Size()*.44,12.,27.);
                    const FVector P=FMath::Lerp(A,B,Pick(.31,.67))+Out*(.18*R);
                    Stone(P,R,Pick(.68,.94),R*Pick(.48,.86));
                    for (double S:{-1.,1.})
                    {
                        const FVector Chip=P+Along*(S*R*Pick(.74,1.41))+Out*(R*Pick(.26,.83));
                        const double W=R*Pick(.28,.67);
                        ApronSoil(Seed,Chip,W,W*Pick(.5,.88),Pick(.33,.67)*W,
                                  Dye(S>0. ? 0x6A664F : 0x494B32),true);
                    }
                    if ((I+J+Bed)%3!=1)
                    {
                        const FVector Root=P+Along*(.84*R)+Out*3.+Up*1.7;
                        MossCushion(Root,Along,R*.93,Pick(3.,6.));
                        for (int K=0;K<5;++K)
                        {
                            const FVector D=Rad(K*Phyllotaxis+I)*Pick(6.,15.)+Out*4.;
                            Sedge(Root+Up,D+Up*Pick(2.,14.),Pick(.76,1.54),Pick(3.,9.),
                                  Dye(K==0 ? 0x9A9048 : K%2 ? 0x547337 : 0x788941),4,true);
                        }
                    }
#if !UE_BUILD_SHIPPING
                    ++Count;
#endif
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            double Gap=9999.,NearAxis=9999.,High=0.;
            for (int Id:{Ground,Grove})
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int I=Start[Id];I<V.Num();++I)
                {
                    const auto& Pt=V[I];
                    const FVector Q=Pt.Position;
                    Gap=FMath::Min(Gap,FMath::Abs(Q.X+9200.));
                    NearAxis=FMath::Min(NearAxis,Q.Y*Sign);
                    High=FMath::Max(High,Q.Z);
                    if (Q.ContainsNaN() || Pt.Normal.ContainsNaN() || Pt.Normal.IsNearlyZero() ||
                        Q.X< -10400. || Q.X> -7900. || Q.Y*Sign>2080. || Q.Z< -5.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_LIYUAN bank=%d arcs=%d tris=%d gap=%.1f axis=%.1f high=%.1f invalid=%d"),
                Sign>0. ? 1 : -1,Count,Tris,Gap,NearAxis,High,Bad);
#endif
        }

        // East avenue. Three uneven root beds per bank, with two open
        // crossings. All distances are relative to the existing tree bases.
        // The two stone groups just inside each lantern gate stand on the
        // paving. Extend their soil away from the walk, towards water and tree.
        void GateIslands(double Sign)
        {
            int Beds[2][5];
            const bool Curved=Variant().Yehu;
#if !UE_BUILD_SHIPPING
            int Added=0,Blades=0,Long=0,Veins=0,Faults=0;
            const int Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const bool North=Sign>0.;
            for (int SideId=0;SideId<2;++SideId)
            {
                const bool East=SideId==1;
                TGuardValue<FRandomStream> Restore(Seed,FRandomStream((North ? 41137 : 74099)+SideId*577));
                const FVector Centre=East ? FVector(-8610,Sign*1720.,0) : FVector(-9890,Sign*1020.,0);
                const FVector Along(East ? 1. : -1.,0,0),Across(0,Sign,0);
                const double Phase=Pick(0.,Turn);
                const double Span=East ? (North ? 433. : 368.) : (North ? 310. : 352.);
                for (int J=0;J<5;++J)
                {
                    const double U=J*.25;
                    const double Size=1.-.38*U*U;
                    const double Bend=(East ? -128. : 89.)*U+54.*FMath::Sin(Phase+4.3*U);
                    const FVector P=Centre+Along*(Span*U)+Across*Bend;
#if !UE_BUILD_SHIPPING
                    if (Variant().Jieyin)
                        UE_LOG(LogTemp,Display,TEXT("JC_JIEYIN bank=%d east=%d mound=%d x=%.2f y=%.2f"),
                            North ? 1 : -1,int(East),J,P.X,P.Y);
#endif
                    Beds[SideId][J]=Layer[Ground].Section.ProcVertexBuffer.Num();
                    const double Extent=Variant().Liyuan ? .88*Size : Size;
                    ApronSoil(Seed,P,124.*Extent,104.*Extent,11.*Size,Dye(J%2 ? 0x49452C : 0x535235));
                    if (J==2)
                        Shrub(P+Across*(North ? 27. : -25.)+Up*5.,East ? 114. : 87.,false,true);
                    if (J==1 || J==3)
                    {
                        const FVector Foot=P+Across*(J==1 ? -52. : 54.);
                        Stone(Foot,Pick(40.,58.)*Size,.74,Pick(19.,45.)*Size);
                        Fern(Foot+Along*(46.*Size)+Up*4.,Pick(62.,88.)*Size);
                    }
                    // Tuck the soil under a broken edge of low stones. Use a
                    // separate stream so the taller leaves and stems stay put.
                    {
                        TGuardValue<FRandomStream> Margin(Seed,FRandomStream(
                            (North ? 33287 : 39241)+J*37+SideId*509));
                        const auto Lip=[&](FVector Q,FVector Out,double Radius,int Kind)
                        {
                            const FVector Tangent=Side(Out);
                            const double R=Radius*Pick(.82,1.19);
                            Stone(Q,R,Pick(.66,.92),R*Pick(.36,.73));
                            const FVector Outer=Q+Out*(R*.84)+Tangent*Pick(-R*.64,R*.64);
                            Stone(Outer,R*Pick(.29,.53),.77,Pick(4.,9.));
                            if (Kind%3!=0) return;
                            const FVector Root=Q+Tangent*(R*.76)-Out*(R*.24)+Up*3.;
                            MossCushion(Root,Tangent,29.*Size,7.*Size);
                            for (int I=0;I<7;++I)
                            {
                                const double T=I/6.;
                                const FVector D=Rad(Phyllotaxis*I+J);
                                const FVector Shoot=(D*(.23+.56*T)+Up*(.91-.74*T)+Out*.36)*Pick(24.,42.)*Size;
                                Sedge(Root+D*4.,Shoot,Pick(1.2,2.3),11.*Size,
                                    Dye(I%3 ? 0x839A47 : 0x59733D),4,true);
                            }
                        };
                        for (int Edge=0;Edge<2;++Edge)
                        {
                            const FVector Out=Across*(Edge ? 1. : -1.);
                            for (int M=0;M<2;++M)
                            {
                                const int K=4*J+Edge*2+M;
                                const FVector Q=P+Along*((M ? 27. : -29.)+Pick(-7.,7.))+
                                    Out*(Pick(82.,104.)*Size);
                                Lip(Q,Out,(K%4 ? 29. : 42.)*Size,K);
                            }
                        }
                        if (J==0 || J==4)
                        {
                            const FVector Out=J==0 ? -Along : Along;
                            for (int M=-1;M<=1;++M)
                                Lip(P+(Out*(M ? 94. : 114.)+Across*(M*55.))*Size,Out,33.*Size,3+M);
                        }
                    }
                    // A loose fan of arched sedges on one shoulder, broader
                    // folded leaves in the shade, short shoots at the margins.
                    for (int K=0;K<4;++K)
                    {
                        const double Offset=(K-1.5)*52.+Pick(-11.,11.);
                        const FVector Root=P+Across*(Offset*Size)+Along*(Pick(-47.,47.)*Size);
                        const double H=Pick(46.,86.)*Size*(K==1 || K==2 ? 1. : .71);
                        MossCushion(Root,Along,(K%2 ? 63. : 54.)*Extent,Pick(6.,13.)*Size);
                        const bool Thin=(K+SideId+int(North))%3==0;
                        const double Spin=Pick(0.,Turn);
                        for (int L=0;L<10;++L)
                        {
                            const double T=L/9.;
                            const FVector Dir=Rad(Spin+L*Phyllotaxis+Pick(-.24,.24));
                            const FVector Axis=(Dir*(.25+.74*T)+Up*(1.11-1.03*T))*H*Pick(.75,1.17);
                            const FVector Foot=Root+Up*4.+Dir*(7.*T);
                            const auto Green=Dye(L<2 ? 0x97AA5A : Thin ? 0x778A40 :
                                (K%2 ? 0x40673A : 0x587E41))*float(Pick(.75,1.16));
                            if (Thin) Sedge(Foot,Axis,Size*Pick(2.1,3.6),H*(.15+.24*T),Green,5,true);
                            else if (!Curved) Ovate(Foot,Axis,Axis.Size()*.89,Green,.77-.27*T);
                            else
                            {
                                const double Length=Axis.Size()*.89;
#if !UE_BUILD_SHIPPING
                                const auto& Mesh=Layer[Grove].Section;
                                const int V=Mesh.ProcVertexBuffer.Num(),F=Mesh.ProcIndexBuffer.Num();
#endif
                                FVector Leaf=Axis;
                                double Open=1.;
                                FLinearColor Shade=Green;
                                if (Variant().Cenci)
                                {
                                    // Share a lean within a clump. Vary the opening and
                                    // pitch of each blade without consuming planting RNG.
                                    const double Fan=FMath::Sin(Spin+J*1.87+SideId);
                                    const double BladePhase=Spin*2.27+L*4.1+J;
                                    const double Tilt=FMath::Sin(BladePhase);
                                    const double Curl=FMath::Cos(BladePhase*1.63);
                                    Open=FMath::Clamp(.07+1.95*T+.22*Curl,.04,1.);
                                    const double Reach=.89+.14*Curl+.09*Fan;
                                    Leaf=Axis*Reach+Along*(H*Fan*(.23-.13*T))+
                                        Dir*(H*(.12*Open+.09*Tilt));
                                    Leaf.Z+=H*((.12*Fan+.16*Tilt)*(1.-T)-.09*T);
                                    Leaf.Z=FMath::Max(Leaf.Z,.08*H);
                                    if (L<2) Shade=FMath::Lerp(Dye(0x638243),Green,float(.24+.19*Fan));
                                    Shade*=float(.98+.09*Curl+.09*Open);
                                }
                                CurvedBlade(Foot,Leaf,Length,Shade,.77-.27*T,Open);
#if !UE_BUILD_SHIPPING
                                ++Blades;
                                Long+=Length>38.;
                                Added+=(Mesh.ProcIndexBuffer.Num()-F)/3-16;
                                for (int M=V+1;M<Mesh.ProcVertexBuffer.Num()-1;M+=5)
                                {
                                    const auto* Row=&Mesh.ProcVertexBuffer[M];
                                    const FVector Lift=Row[2].Position-(Row[0].Position+Row[4].Position)*.5;
                                    if (FVector::DotProduct(Lift,Row[2].Normal)<=0. ||
                                        Row[0].UV0.X!=0. || Row[2].UV0.X!=.5 || Row[4].UV0.X!=1.) ++Faults;
                                    ++Veins;
                                }
#endif
                            }
                        }
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            double Gap=9999.,Nearest=9999.,Peak=0.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int I=Start[Id];I<V.Num();++I)
                {
                    const auto& Pt=V[I];
                    const FVector Q=Pt.Position;
                    Gap=FMath::Min(Gap,FMath::Abs(Q.X+9200.));
                    Nearest=FMath::Min(Nearest,Q.Y*Sign);
                    Peak=FMath::Max(Peak,Q.Z);
                    if (Q.ContainsNaN() || Pt.Normal.ContainsNaN() || Pt.Normal.IsNearlyZero() ||
                        Q.X< -10400. || Q.X> -7900. || Q.Y*Sign>2080. || Q.Z< -15.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_SHICONG bank=%d tris=%d gap=%.1f axis=%.1f height=%.1f invalid=%d"),
                North ? 1 : -1,Tris-Added,Gap,Nearest,Peak,Bad);
            if (Curved)
                UE_LOG(LogTemp,Display,TEXT("JC_YEHU bank=%d leaves=%d long=%d rows=%d added=%d invalid=%d"),
                    North ? 1 : -1,Blades,Long,Veins,Added,Faults);
#endif
            if (Variant().Liyuan) BedMargins(Sign,Beds);
        }

        void EastUnderstory(double Sign)
        {
            const bool North=Sign>0.;
#if !UE_BUILD_SHIPPING
            const int Start[]={Layer[Ground].Section.ProcVertexBuffer.Num(),Layer[Grove].Section.ProcVertexBuffer.Num()};
            const int Before=Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num();
#endif
            const double Trees[]={-14660.+91.*Sign,-12790.,-11030.+91.*Sign};
            const double Depths[]={1920.,2010.,1835.};
            for (int Tree=0;Tree<3;++Tree)
            {
                TGuardValue<FRandomStream> Restore(Seed,FRandomStream((North ? 76111 : 85169)+Tree*191));
                const double Phase=Pick(0.,Turn);
                const double Into=Tree==0 ? 1. : Tree==2 ? -1. : Sign;
                const double Span=Tree==1 ? 537. : (North==(Tree==2)) ? 602. : 414.;
                for (int I=0;I<6;++I)
                {
                    const double U=I*.2;
                    const double Scale=1.-.47*U*U;
                    const double X=Trees[Tree]+Into*(66.+Span*U);
                    const double Depth=Depths[Tree]+(1767.-Depths[Tree])*U+
                        51.*FMath::Sin(Phase+5.*U)+Pick(-16.,16.);
                    const FVector P(X,Sign*Depth,0.);
                    ApronSoil(Seed,P,144.*Scale,95.*Scale,12.*Scale,Dye(I%2 ? 0x4E583B : 0x574E39));
                    if (I==(Tree==1 ? 1 : 2))
                        Shrub(P+Up*4.,Tree==1 ? 110. : Pick(74.,96.),false,true);
                    if (I==0 || I==3)
                        Fern(P+FVector(-Into*33.,-Sign*49.,5.),Pick(53.,84.)*Scale);
                    for (int J=0;J<3;++J)
                    {
                        const auto Root=P+FVector(Into*((J-1)*63.+Pick(-16.,16.)),
                            Sign*((J==1 ? 31. : -61.)+Pick(-22.,22.)),0.)*Scale;
                        const double Size=Scale*Pick(43.,80.);
                        MossCushion(Root,FVector(1.,0.,0.),Size*.95,Size*.14);
                        if (J==1 || (J==2 && I%2==0))
                            Stone(Root+FVector(-Into*Size*.67,0.,0.),Size*.62,.82,Size*Pick(.31,.86));
                        for (int L=0;L<10;++L)
                        {
                            const double V=L/9.;
                            const auto Dir=Rad(L*Phyllotaxis+Phase+J*2.14+I*.76+Pick(-.23,.23));
                            const auto Axis=(Dir*(.23+.75*V)+Up*(1.01-.94*V))*Size*Pick(.68,1.13);
                            const auto Hue=Dye(L<3 ? 0x91A858 : J==1 ? 0x426C46 : 0x698645);
                            const auto Base=Root+Dir*4.+Up*3.;
                            if ((J+I+Tree)%3==0)
                                Sedge(Base,Axis,3.1*Scale,Size*(.14+.19*V),Hue,4,true);
                            else
                                Ovate(Base,Axis,Axis.Size()*.91,Hue,.78-.23*V);
                        }
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            double Nearest=9999.,Peak=0.,Gap=9999.;
            for (int Id=0;Id<2;++Id)
            {
                const auto& V=Layer[Id].Section.ProcVertexBuffer;
                for (int K=Start[Id];K<V.Num();++K)
                {
                    const auto& Q=V[K];
                    const auto& P=Q.Position;
                    Nearest=FMath::Min(Nearest,P.Y*Sign);
                    Peak=FMath::Max(Peak,P.Z);
                    for (int Path=0;Path<2;++Path)
                        Gap=FMath::Min(Gap,FMath::Abs(P.X-.5*(Trees[Path]+Trees[Path+1])));
                    if (P.ContainsNaN() || Q.Normal.ContainsNaN() || Q.Normal.IsNearlyZero() ||
                        P.X< -15000. || P.X> -10600. || P.Y*Sign>2250. || P.Z< -10.) ++Bad;
                }
            }
            const int Tris=(Layer[Ground].Section.ProcIndexBuffer.Num()+Layer[Grove].Section.ProcIndexBuffer.Num()-Before)/3;
            UE_LOG(LogTemp,Display,TEXT("JC_TINGLU bank=%d tris=%d nearest=%.1f gap=%.1f height=%.1f invalid=%d"),
                North ? 1 : -1,Tris,Nearest,Gap,Peak,Bad);
#endif
        }

        // Low plants in the outside joint of the stage apron. Leave gaps
        // opposite the puppet and a clear approach to the rubbing stand.
        void ApronMargin(double Sign)
        {
            auto& Out=Layer[Ground];
            // The two sides have different drip lines. No samples are taken
            // from the garden stream shared with the trees and verge beds.
            FRandomStream Stream(Sign>0 ? 49517 : 21983);
            auto Range=[&](double A,double B){return A+(B-A)*Stream.FRand();};
            struct Pocket { double X,Height,Radius; };
            constexpr Pocket Right[]={{-20077,27,31},{-20021,18,19},{-19918,33,34},
                {-19857,14,18},{-19703,25,27},{-19637,16,23}};
            constexpr Pocket Left[]={{-20084,16,23},{-20031,31,34},{-19943,21,19},
                {-19796,14,21},{-19698,29,34},{-19597,18,18}};
            const FVector Along(1.,0.,0.),Outer(0.,Sign,0.);
#if !UE_BUILD_SHIPPING
            const int32 First=Out.Section.ProcVertexBuffer.Num(),FirstIndex=Out.Section.ProcIndexBuffer.Num();
#endif
            if (Variant().Suifeng) Seam({-20116,546*Sign,0},{-19684,546*Sign,0},5,17,true);
            for (const Pocket& Bed : (Sign>0 ? Right : Left))
            {
                const FVector P(Bed.X,Sign*542.,0.);
                ApronSoil(Stream,P,Bed.Radius,7.6,2.35,Dye(0x47412A));
                for (int32 M=0;M<7;++M)
                {
                    const double T=(M-3)/3.;
                    const FVector Foot=P+Along*(T*Bed.Radius*.93)+Outer*Range(2.,6.8);
                    const double Scale=Range(.63,1.25)*(1.-.28*FMath::Abs(T));
                    ApronSoil(Stream,Foot,Scale*7.,Scale*4.9,Scale*2.43,Dye(M%2 ? 0x55642F : 0x615D33));
                    for (int32 N=0;N<4;++N)
                    {
                        const FVector D=Rad(N*Phyllotaxis+M*.67);
                        const double L=Scale*Range(3.9,8.1);
                        const double Lift=Range(.18,.61);
                        if (N==0)
                            AsterLeaf(Foot+Up*.76,D,L*5.6,M*2.43+Bed.Height);
                        else
                            Arc(Foot+D*1.6+Up*.49,(D+Up*Lift)*L,L*.16,L*.34,
                                Dye(N%3 ? 0x768C39 : 0x85924B),Ground,4);
                    }
                }
                for (int32 K=-1;K<=1;++K)
                {
                    const FVector Foot=P+Along*(Bed.Radius*K*.54)+Outer*Range(-1.7,2.1)+Up*.56;
                    const double Height=Bed.Height*(K ? Range(.43,.81) : 1.);
                    const double Phase=Range(0.,Turn);
                    const int32 Count=K ? 10 : 17;
                    const int32 Rows=Variant().Suifeng ? (K ? 9 : 14) : (K ? 6 : 10);
                    for (int32 J=0;J<Count;++J)
                    {
                        const double Age=(J+Range(.13,.84))/Count;
                        const FVector D=Rad(Phase+J*Phyllotaxis+Range(-.29,.29));
                        const double H=Height*Range(.77,1.12);
                        const FVector Aim=D*((.11+.69*Age)*H)+Up*((1.02-.91*Age)*H);
                        const FLinearColor Tint=Dye(Age>.84 && J%2 ? 0xB79C52 :
                            Age<.28 ? 0x8DA848 : (K ? 0x607E36 : 0x476D37));
                        Sedge(Foot+D*(Age*2.05),Aim,Range(.39,.94),H*(.055+.29*Age),
                            Tint*float(.96+.21*FMath::Sin(Phase+J*1.21)),Rows,Variant().Suifeng);
                    }
                    if (Bed.Height>=25. && K==0)
                    {
                        ApronSpike(Foot,Bed.Height*1.32,Phase);
                        ApronSpike(Foot+Along*2.7,Bed.Height*1.14,Phase+2.09);
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")))
            {
                FBox Bounds(ForceInit);
                const auto& V=Out.Section.ProcVertexBuffer;
                for (int32 K=First;K<V.Num();++K) Bounds+=V[K].Position;
                const int32 Faces=(Out.Section.ProcIndexBuffer.Num()-FirstIndex)/3;
                UE_LOG(LogTemp,Display,TEXT("JC_YANJIE_SIDE sign=%d verts=%d faces=%d min=%s max=%s"),
                    int32(Sign),V.Num()-First,Faces,*Bounds.Min.ToString(),*Bounds.Max.ToString());
                // Export the actual triangulated margin before mesh recentering.
                // Coordinates are relative to the water plane and bank centre.
                if (Variant().Suifeng && !Variant().Parallel &&
                    FParse::Param(FCommandLine::Get(),TEXT("JinCiSuiyingBake")))
                {
                    TArray<float> Data;
                    Data.Reserve(Faces*18);
                    const auto& Indices=Out.Section.ProcIndexBuffer;
                    for (int32 K=FirstIndex;K<Indices.Num();++K)
                    {
                        const auto& Pt=V[Indices[K]];
                        Data.Append({float(Pt.Position.X+19695.),float(Sign*Pt.Position.Y-542.),
                            float(Pt.Position.Z-3.9),float(Pt.Color.R),float(Pt.Color.G),float(Pt.UV0.X)});
                    }
                    const FString File=FPaths::ProjectSavedDir()/
                        (Sign>0 ? TEXT("suiying_right.bin") : TEXT("suiying_left.bin"));
                    const TArrayView<const uint8> Bytes(reinterpret_cast<const uint8*>(Data.GetData()),
                        Data.Num()*sizeof(float));
                    if (!FFileHelper::SaveArrayToFile(Bytes,*File, &IFileManager::Get(),FILEWRITE_NoReplaceExisting))
                    {
                        UE_LOG(LogTemp,Error,TEXT("JC_FAIL cannot write %s"),*File);
                    }
                    else
                    {
                        UE_LOG(LogTemp,Display,TEXT("JC_SUIYING_EXPORT side=%d faces=%d"),int32(Sign),Faces);
                    }
                }
            }
#endif
        }

        // A low asymmetric bank of dark silt and moss. Across points away from the
        // trough, and Along follows the stone joint. Only the two Tuft calls
        // share the original plant stream, keeping the following trees identical.
        void ChannelPocket(FVector P,double Size,double BankSide,bool Paired,bool Flowering)
        {
            auto& Out=Layer[Ground];
            ++Out.ChannelBeds;
            const int32 First=Out.Section.ProcIndexBuffer.Num();
            const FVector Across(BankSide,0,0),Along(0,BankSide,0);
            FRandomStream Local(197+FMath::RoundToInt(-P.X)*103+FMath::RoundToInt(P.Y));
            auto Range=[&](double A,double B){return A+(B-A)*Local.FRand();};
            const double Span=(Paired ? 1.75 : 1.25)*Size+Range(3.,9.);
            const double Width=Range(.23,.39)*Size;
            const double Peak=Range(.045,.083)*Size;
            const FVector Joint=P-Across*3.;
            const int32 Start=Out.Section.ProcVertexBuffer.Num();
            for (int32 I=0;I<=12;++I)
            {
                const double T=(I-6)/6.;
                const double Profile=(1.-T*T)*Range(.68,1.18);
                const double Rise=Peak*Profile-.36*T*T;
                const FVector At=Joint+Along*(Span*T);
                const double Edge=Width*(.13+.87*Profile);
                const auto Moss=Dye(I%3 ? 0x526536 : 0x6B753D)*float(Range(.63,1.18));
                const auto Loam=Dye(0x51432C)*float(Range(.51,1.02));
                const auto N=(Up+Across*.42).GetSafeNormal();
                Out.Vertex(At-Across*.44+Up*(Rise*.74),Up,Along,Loam*.57f,-3.,-3.);
                Out.Vertex(At+Across*(Edge*.31)+Up*Rise,Up,Along,Moss,-3.,-3.);
                Out.Vertex(At+Across*(Edge*.82)+Up*(Rise*.42),N,Along,I%4 ? Moss*.70f : Loam,-3.,-3.);
                Out.Vertex(At+Across*(Edge*1.23)-Up*.44,N,Along,Loam*.42f,-3.,-3.);
                if (I)
                    for (int32 J=0;J<3;++J)
                    {
                        const int32 A=Start+(I-1)*4+J;
                        Out.Quad(A,A+1,A+5,A+4);
                    }
            }
            if (ReducedBank)
            {
                // Keep the crest and contact edges. Pebbles only resolve up close.
                auto& Dest=ReducedBank->Section.ProcVertexBuffer;
                for (int32 Row=0;Row<=12;Row+=2)
                {
                    const int32 FirstRow=Dest.Num();
                    for (int32 Col:{0,1,3})
                        Dest.Add(Out.Section.ProcVertexBuffer[Start+Row*4+Col]);
                    if (Row)
                        for (int32 K=FirstRow-3;K<FirstRow-1;++K)
                            ReducedBank->Quad(K,K+1,K+4,K+3);
                }
            }
            // Small fragments along the exposed side of the soil taper into the slab.
            for (int32 I=-1;I<=1;++I)
            {
                const double T=I*.65+Range(-.14,.14);
                const FVector At=Joint+Along*(Span*T)+Across*(Width*(1.-T*T)*Range(.78,1.18));
                const double R=Range(.045,.107)*Size;
                const auto Hue=Dye(I ? 0x82765C : 0x615D4B);
                const int32 Hub=Out.Vertex(At+Up*(.71*R),Up,Across,Hue,-2.,-2.);
                for (int32 J=0;J<6;++J)
                {
                    const FVector D=Rad(J*Turn/6.+T);
                    const FVector Offset=(D+Along*(.53*D.Y*BankSide))*(R*Range(.73,1.18));
                    const auto Normal=(Up+D*.84).GetSafeNormal();
                    Out.Vertex(At+Offset*.71+Up*(R*Range(.24,.56)),Normal,TangentFor(Normal),Hue*.74f,-2.,-2.);
                    Out.Vertex(At+Offset-Up*.32,D,Side(D),Hue*.32f,-2.,-2.);
                }
                for (int32 J=0;J<6;++J)
                {
                    const int32 A=Hub+1+2*J,B=Hub+1+2*((J+1)%6);
                    Out.Tri(Hub,A,B);
                    Out.Quad(A,A+1,B+1,B);
                }
            }
            // Lower fans have a shared root and a taller central shoot.
            for (int32 J=0;J<4;++J)
            {
                const double T=(J-1.5)*.47+Range(-.096,.096);
                const FVector Root=Joint+Along*(Span*T)+Across*(Width*Range(.18,.46)*(1.-T*T));
                const double Reach=Size*Range(.23,.47);
                const double Phase=Range(-.48,.48);
                for (int32 K=-1;K<=1;++K)
                {
                    const double TurnOut=Phase+K*Range(.82,1.24);
                    const FVector D=Across*FMath::Cos(TurnOut)+Along*FMath::Sin(TurnOut);
                    const double Lift=Range(.28,.53)*Reach;
                    const double W=Reach*Range(.079,.114);
                    if (Variant().Qucao)
                    {
                        const double Lean=FMath::Sin(P.Y*.11+J*2.7+K*1.43);
                        const double Spread=.74+.24*Lean;
                        const FVector Base=Root+Along*(K*.09*Reach);
                        const FVector Tip=(D*Spread+Along*(.41*Lean))*Reach+
                            Up*(Lift*(K ? .61 : 1.28)*(.86+.31*Lean));
                        BankBlade(Base,Tip,W*.52,Reach*(.42+.19*Lean),TurnOut+J*1.64,
                            Dye(K ? 0x748849 : 0x93A557)*float(.83+.23*Lean),Variant().Yeshao ? BankShort : 6);
                    }
                    else Sedge(Root,D*(K ? Reach : Reach*.54)+Up*(K ? Lift : Lift*2.17),
                        W,Reach*.28,Dye(K ? 0x748A4C : 0x96A951),4,true);
                }
            }
            const FVector Foot=Joint+Across*FMath::Min(Width*.44,3.2);
            Tuft(Foot,Size,false,false,false,BankSide);
            ++Out.ChannelTufts;
            if (Paired)
            {
                Tuft(Foot+Along*(Size*.64),Size*.71,false,false,false,BankSide);
                ++Out.ChannelTufts;
            }
            if (Flowering)
            {
                // Duplicate the complete spike, including the stem's shared wind phase.
                const int32 V0=Out.Section.ProcVertexBuffer.Num(),I0=Out.Section.ProcIndexBuffer.Num();
                auto* Far=ReducedBank;
                ReducedBank=nullptr;
                ApronSpike(Foot,FMath::Max(25.,Size*1.46),Range(-1.48,1.48)+(BankSide<0 ? Turn*.5 : 0.),true);
                ReducedBank=Far;
                if (Far)
                {
                    auto& Mesh=Far->Section;
                    const int32 Offset=Mesh.ProcVertexBuffer.Num()-V0;
                    Mesh.ProcVertexBuffer.Append(Out.Section.ProcVertexBuffer.GetData()+V0,
                        Out.Section.ProcVertexBuffer.Num()-V0);
                    for (int32 I=I0;I<Out.Section.ProcIndexBuffer.Num();++I)
                        Mesh.ProcIndexBuffer.Add(int32(Out.Section.ProcIndexBuffer[I])+Offset);
                }
            }
            Out.ChannelFaces+=(Out.Section.ProcIndexBuffer.Num()-First)/3;
        }

        // The two seams either side of the west apron change alignment at
        // Y=1093. Use the existing ten seed draws and all three offset tufts.
        void WestJoint(int32 I,double Size)
        {
            constexpr double Stations[]={623.,758.,795.,929.,1118.,1164.,1307.,1483.,1524.,1646.};
            const double X=Stations[I]<1093. ? -3061.25 : -3074.7;
            const FVector P(X,Stations[I],153.85);
            const double H=Size*((I==0 || I==3 || I==6 || I==9) ? .58 : .87);
#if !UE_BUILD_SHIPPING
            const auto& V=Layer[Ground].Section.ProcVertexBuffer;
            const int32 Start=V.Num();
#endif
            Tuft(P,H,false,false,false,0.,0.,true);
            if (I%3==1) Tuft(P+FVector(0.,8.5,0.),H*.64,false,false,false,0.,0.,true);
#if !UE_BUILD_SHIPPING
            if (FParse::Param(FCommandLine::Get(),TEXT("JinCiXiguangStudy")))
            {
                int32 Bad=0;
                double MaxDx=0.,Lowest=1.e6,Highest=0.;
                for (int32 K=Start;K<V.Num();++K)
                {
                    const auto& Q=V[K].Position;
                    const int Slot=(K-Start)%12;
                    if (Q.ContainsNaN() || !FMath::IsFinite(Q.Z)) ++Bad;
                    if (Slot<3) MaxDx=FMath::Max(MaxDx,FMath::Abs(Q.X-X));
                    if (!Slot && (Q.Z>148. || Q.Z<147.)) ++Bad;
                    if (Slot) Lowest=FMath::Min(Lowest,Q.Z);
                    Highest=FMath::Max(Highest,Q.Z);
                }
                UE_LOG(LogTemp,Display,TEXT("JC_XIWEI i=%d x=%.2f y=%.2f size=%.3f vertices=%d dx=%.3f low=%.3f high=%.3f invalid=%d"),
                    I,P.X,P.Y,Size,V.Num()-Start,MaxDx,Lowest,Highest,Bad);
            }
#endif
        }

        // Broken, low ribbons just outside masonry joints. Gaps preserve the dressed edge.
        void Seam(FVector A,FVector B,int32 Count,double Size,bool Apron=false,double BankSide=0.)
        {
            const FVector N=Side((B-A).GetSafeNormal());
            for (int32 I=0;I<Count;++I)
            {
                const FVector P=A+(B-A)*((I+Pick(.09,.91))/Count);
                const double S=Pick(.54,1.37)*Size;
                if (BankSide!=0.)
                {
                    FVector Root=P;
                    double Height=S;
                    if (Variant().Yingqu && Count==8 && FMath::Abs(A.X+26400.)<190.)
                    {
                        // Root the existing eight pockets in broken groups rather
                        // than equally spaced intervals. Keep the centre walk clear.
                        constexpr double Stations[]={765.,832.,971.,1254.,1321.,1596.,1802.,1898.};
                        const double Sign=A.Y>0. ? 1. : -1.;
                        const double Stagger=FMath::Sin(P.Y*.046+BankSide*1.84);
                        Root.Y=Sign*(Stations[I]+43.*(Sign*BankSide+1.)+19.*Stagger);
                        Height*=I==0 || I==4 || I==7 ? .76 : 1.38+.19*Stagger;
                    }
                    ChannelPocket(Root,Height,BankSide,I%3==1,I==(BankSide>0 ? 1 : 0) || I==(P.Y>0 ? 6 : 5));
                }
                else if (Apron)
                {
                    // Keep the original Tuft draws. Move the offset shoot along
                    // the joint and grow a low, broken lip at each exposed foot.
                    const double Sign=A.Y>0. ? 1. : -1.;
                    FRandomStream SoilSeed((Sign>0 ? 15453 : 9821)+I);
                    auto Plant=[&](FVector Root,double Scale)
                    {
                        ++Layer[Ground].TuftBeds;
                        ApronSoil(SoilSeed,Root,Scale*.82,Scale*.37,Scale*.077,Dye(0x49432E));
                        ApronSoil(SoilSeed,Root+FVector(.31*Scale,Sign*1.7,0.),
                            Scale*.42,Scale*.21,Scale*.093,Dye(0x646538));
                        Tuft(Root,Scale,false,false,true);
                        for (int32 J=-2;J<=2;++J)
                        {
                            const FVector D=Rad((1.57+J*.58+SoilSeed.FRand()*.39)*Sign);
                            const double L=Scale*(.19+.14*SoilSeed.FRand());
                            Sedge(Root+FVector(J*.18*Scale,Sign,Scale*.05),(D+Up*.32)*L,
                                L*.148,L*.48,Dye(J%2 ? 0x829747 : 0x658038),6,true);
                        }
                    };
                    const FVector Foot(P.X,Sign*(544.+.53*I),0.);
                    Plant(Foot,S);
                    if (I%3==1) Plant(Foot+FVector(-S*.55,Sign*1.1,0.),S*.71);
                }
                else
                {
                    if (Variant().Puting && A.X==-24030. && Count==14)
                    {
                        // Small plants follow stone joints on the dry side, in
                        // broken groups with a clear strip beside the walk.
                        constexpr double Joint[]={1.,1.48,2.,5.,6.,6.35,10.,11.,14.,14.64,18.,19.,23.,24.};
                        const double SideSign=A.Y>0. ? 1. : -1.;
                        const FVector Base(A.X+Joint[I]*104.+14.*FMath::Sin(P.X),SideSign*688.,0.);
                        const double Height=S*(I%3==1 ? 1.82 : 1.27);
                        Tuft(Base,Height);
                        if (I%3==1) Tuft(Base+FVector(15.,SideSign*1.7,0.),Height*.62);
                    }
                    else if (Variant().Xiguang && A.X==-3077. && A.Y==614. && Count==10)
                        WestJoint(I,S);
                    else
                    {
                        Tuft(P,S);
                        if (I%3==1) Tuft(P+N*(S*.27),S*.71);
                    }
                }
            }
        }
    };

    // Stone joints on the dry side of the west stair. The upper kerb at
    // |Y|=420 and the bank at X=-3000 share the same Z=150 walking plane.
    // The cap is 45 cm deep and rises to Z=150. Keep roots on the
    // lakeward half, leaving the central opening and both corners clear.
    int32 MakeLuochaoBank(FProcMeshSection& Mesh,bool Far)
    {
        FLayers Layers;
        FBed Bed(Layers,219187);
        // Both soil profiles use 48 samples. Vary the crown by position
        // without advancing the stream that places the next fan.
        const bool Cushions=Variant().Tingdian;
        auto Cushion=[&](FRandomStream& Seed,const FVector& P,double L,double W,double H)
        {
            const double Damp=.5+.5*FMath::Sin(.037*P.X+.18*P.Y);
            const auto Tone=FMath::Lerp(Dye(0x63623D),Dye(0x879248),float(Damp));
            Bed.ApronSoil(Seed,P,L*(.76+.28*Damp),W*(1.06-.29*Damp),H,Tone,true,true,Far);
        };
        auto& Out=Layers[Ground];
        Out.Reserve(22000,73000);
        FRandomStream R(974311);
        auto Pick=[&](double A,double B){ return A+(B-A)*R.FRand(); };
        struct FClump { double X,H,Radius; int Fans; };
        constexpr FClump Sites[]={{-2708,61,59,3},{-2564,96,83,5},{-2405,44,48,2},
            {-1840,56,44,3},{-1582,102,88,5},{-1412,74,65,3},{-1217,31,38,2},
            {-722,56,58,3},{718,73,70,4},{861,39,39,2},{1293,86,66,4},
            {1460,48,46,2},{1935,36,44,2},{2100,105,92,5},{2282,82,65,3},
            {2490,38,39,2},{2743,65,55,3}};
        for (const auto& B:Sites)
        for (int I=0;I<B.Fans;++I)
        {
            const double U=(I+Pick(.18,.82))*2./B.Fans-1.;
            const FVector Root(B.X+B.Radius*U,Pick(-3002.,-2980.),149.7);
            const double H=B.H*Pick(.77,1.15)*(1.-U*U*.46);
            const double Phase=Pick(.38,6.6);
            if (Cushions) Cushion(R,Root,24.,9.,4.65);
            else Bed.ApronSoil(R,Root,24.,9.,5.,Dye(0x565937));
            for (int J=0;J<12;++J)
            {
                const double T=J/11.;
                const auto D=Rad(Phase+J*Phyllotaxis);
                const auto P=Root+D*3.4;
                const double Drop=J>=9 ? -Pick(7.,29.) : H*Pick(.67,1.17)*(1.-T*T);
                const auto Aim=J>=9 ? FVector(D.X*H*.6,49.+H*.42,Drop) :
                    D*(H*(.14+.51*T))+FVector(H*.12,H*.19,Drop);
                auto& Vertices=Out.Section.ProcVertexBuffer;
                const int First=Vertices.Num();
                Bed.Sedge(P,Aim,Pick(1.47,2.78),H*(.065+.22*T),
                    Dye(J==10 ? 0xC4914D : J%3 ? 0x728C37 : 0xA3B350),Far ? 3 : 7,true);
                for (int K=First;K<Vertices.Num();++K)
                {
                    const double Flex=1.-Vertices[K].UV0.Y;
                    Vertices[K].UV1={10.+Phase+.14*J,Flex*Flex*H*.039};
                }
            }
            if (H>62.) Bed.ApronSpike(Root,H*1.21,Phase,true);
            for (int J=0;J<3;++J)
                Bed.AsterLeaf(Root,Rad(Phase+Phyllotaxis*J),Pick(49.,89.),Phase+J);
        }
        TArray<FVector,TInlineAllocator<32>> Seams;
        if (Variant().Nanpu)
        {
            // Alternate loose shelves above the coping with drooping leaves
            // on the water side. Keep the same gaps at the two stair axes.
            const bool Support=Variant().Suigan;
#if !UE_BUILD_SHIPPING
            int Stalks=0,Detached=0;
            double Narrowest=10.;
#endif
            FRandomStream Fringe(137483);
            auto Draw=[&](double A,double B){ return A+(B-A)*Fringe.FRand(); };
            auto& Vertices=Out.Section.ProcVertexBuffer;
            const FVector Front(0.,1.,0.);
            constexpr FClump Pockets[]={
                {-2690,68,89,2},{-2460,113,75,2},{-2324,41,45,1},
                {-1760,97,106,3},{-1514,124,80,2},{-1168,45,63,1},
                {-787,84,51,2},{775,73,60,2},{990,44,48,1},
                {1320,119,75,2},{1540,68,76,2},{2030,87,73,2},
                {2214,132,104,3},{2385,52,64,1},{2680,93,91,2}};
            for (const auto& B:Pockets)
            {
                const double Phase=Draw(0.,Turn);
                for (int J=0;J<B.Fans;++J)
                {
                    const bool Lip=J==0;
                    const double T=(J+Draw(.21,.79))/B.Fans;
                    // The rear edge of the cap meets the flags at Y=-3000.
                    // Cluster the upright fans there instead of in solid paving.
                    const bool Joint=Variant().Genxi;
                    const FVector Root(B.X+(2.*T-1.)*B.Radius,
                        Lip ? Draw(-2989.,-2975.) : Joint ? Draw(-3005.,-2998.) : Draw(-3054.,-3018.),149.6);
                    const double H=B.H*Draw(.74,1.07);
                    if (Joint) Seams.Add(Root);
                    const double LengthX=Draw(14.,24.),WidthY=Draw(9.,14.)*(Joint ? .66 : 1.);
                    if (Cushions) Cushion(Fringe,Root,LengthX,WidthY,2.65);
                    else Bed.ApronSoil(Fringe,Root,LengthX,WidthY,
                        Joint ? 2.65 : 4.,Dye(Joint ? 0x949453 : 0x686343),true);
                    const double Spin=Phase+Phyllotaxis*J;
                    const bool Seed=B.H>=80. && (!Lip || B.Fans==1);
                    const auto Axis=Rad(Spin+.32);
                    for (int K=0;K<10;++K)
                    {
                        const auto D=Rad(Spin+K*Phyllotaxis);
                        const bool Hanging=Lip && K>=6;
                        const auto Foot=Root+D*Draw(1.,6.);
                        const double Length=H*Draw(.76,1.08);
                        const bool Sleeve=Support && Seed && K<2;
                        const auto Aim=Sleeve ?
                            (Axis*.19+Side(Axis)*(K ? -.143 : .096)+Up*(K ? .88 : 1.035))*H :
                            Hanging ? FVector(D.X*Length*.43,Draw(36.,58.)+Length*.27,-Draw(9.,30.)) :
                            D*(Length*(.17+.044*K))+Front*(Length*.09)+Up*(Length*(.97-.084*K));
                        const auto Colour=Dye(Hanging && K==9 ? 0xBE8944 :
                            K<3 ? 0xB3BB60 : (K+J)%3 ? 0x728D41 : 0x889342);
                        const int First=Vertices.Num();
                        Bed.Sedge(Sleeve ? Root+Axis*(K ? -1. : 1.) : Foot,Aim,Draw(1.9,3.26),H*(Hanging ? .19 : .093+.012*K),
                            Colour,Far ? 3 : 6,true);
                        for (int I=First;I<Vertices.Num();++I)
                        {
                            const double U=1.-Vertices[I].UV0.Y;
                            if (Sleeve)
                            {
                                const double Lift=(Vertices[I].Position.Z-Root.Z)/(H*1.31);
                                Vertices[I].UV1={10.+Spin+.14,Lift*Lift*H*.028};
                            }
                            else Vertices[I].UV1={10.+Spin+.19*K,U*U*H*(Hanging ? .018 : .031)};
                        }
                    }
                    if (!Seed) continue;
                    const auto D=Axis;
                    const auto Tip=Root+(Up*1.10+D*.19)*H;
                    const int First=Vertices.Num();
                    if (Support) Bed.ReedHead<false,true>(Root,Tip,D,H,J==2);
                    else Bed.ReedHead<false>(Root,Tip,D,H,J==2);
                    for (int I=First;I<Vertices.Num();++I)
                    {
                        const double U=FMath::Clamp((Vertices[I].Position.Z-Root.Z)/(H*1.31),0.,1.);
                        Vertices[I].UV1={10.+Spin+.14,U*U*H*.028};
                    }
#if !UE_BUILD_SHIPPING
                    ++Stalks;
                    // Six octagonal stem rings, each with a UV seam.
                    for (int K=0;K<=8;++K)
                    {
                        const auto& A=Vertices[First+5*9+K];
                        const auto& C=Vertices[First+6*9+K];
                        Narrowest=FMath::Min(Narrowest,(A.Position-Tip).Size());
                        if (!A.Position.Equals(C.Position,.001) || !A.UV1.Equals(C.UV1,.001)) ++Detached;
                    }
#endif
                }
            }
#if !UE_BUILD_SHIPPING
            UE_LOG(LogTemp,Display,TEXT("JC_SUIGAN far=%d stalks=%d detached=%d neck=%.3f"),
                int(Far),Stalks,Detached,Narrowest);
            UE_LOG(LogTemp,Display,TEXT("JC_NANPU far=%d heads=%d tris=%d"),int(Far),
                int(Out.Heads),Out.Section.ProcIndexBuffer.Num()/3);
#endif
        }
        const int32 FirstFrond=Out.Section.ProcVertexBuffer.Num();
        if (Variant().Shijue)
        {
            // Stone joints on the fixed south coping. Leave the stair axes
            // and the thick trailing patches in yuzhao_shore.py uncovered.
            struct FJoint { double X,Length,Spread; int Branches; };
            constexpr FJoint Joints[]={
                {-2764,79,43,2},{-2290,49,34,2},{-1850,106,49,3},
                {-1526,66,42,2},{-811,71,26,2},{865,92,35,3},
                {1153,62,29,2},{1588,54,31,2},{1766,105,57,3},
                {2048,68,40,2},{2223,81,25,2},{2691,94,53,3}};
            FRandomStream Seed(481173);
            auto Draw=[&](double A,double B){ return A+(B-A)*Seed.FRand(); };
            auto& V=Out.Section.ProcVertexBuffer;
            for (const auto& Joint:Joints)
            {
                const double Phase=Draw(.1,Turn);
                for (int J=0;J<Joint.Branches;++J)
                {
                    const double H=Joint.Length*(J ? Draw(.54,.93) : 1.);
                    const double Sweep=Joint.Spread*(J ? (J==1 ? -.94 : .91) : Draw(-.43,.43));
                    const FVector Root(Joint.X+Draw(-8.,8.),-3006.,146.);
                    const double Reach=Draw(48.,70.);
                    auto Point=[&](double T){
                        return Root+FVector(Sweep*T+H*.055*FMath::Sin(Phase+T*6.)*T,
                            Reach*(1.-FMath::Pow(1.-T,4.)),H*T*(.73-1.61*T));
                    };
                    auto Wind=[&](double T){
                        return FVector2D(10.+Phase+.67*J,T*T*.012*H);
                    };
                    const auto Hue=Dye(J ? 0x789341 : 0x97AA52);
                    for (int I=1;I<=9;++I)
                    {
                        const double T=I/9.,U=(I-1)/9.;
                        const auto A=Point(U),B=Point(T);
                        const int32 Start=V.Num();
                        Bed.Stem(A,B,.68-.47*U,.68-.47*T,Hue*.69f,Ground,4);
                        for (int K=Start;K<V.Num();++K)
                            V[K].UV1=Wind((K-Start)%2 ? T : U);
                        if (I==1) continue;
                        const auto Axis=(B-A).GetSafeNormal();
                        const auto Lateral=FVector::CrossProduct(Axis,FVector(0.,1.,1.)).GetSafeNormal();
                        const double Width=(.10*H+5.)*(.32+.68*FMath::Sin(T*PI));
                        for (int SideIndex=0;SideIndex<(I==9 ? 1 : 2);++SideIndex)
                        {
                            const double W=Width*Draw(.76,1.2);
                            const auto Delta=I==9 ? Axis*W : Lateral*(SideIndex ? -W : W)+
                                Axis*(W*Draw(.32,.65))+FVector(0.,W*.27,W*.07);
                            const int32 First=V.Num();
                            Bed.Sedge(B,Delta,W*.22,W*.15,Hue*float(Draw(.74,1.14)),Far ? 1 : 2,true);
                            for (int K=First;K<V.Num();++K)
                            {
                                // Weld the wind phase at the rachis. Keep the
                                // submerged ends darker without moving roots.
                                V[K].UV1=Wind(T);
                                V[K].UV1.Y+=(1.-V[K].UV0.Y)*.13;
                                const float Light=FMath::Clamp(float(.68+.008*(V[K].Position.Z-94.)),.66f,1.f);
                                auto& C=V[K].Color;
                                C.R=uint8(C.R*Light);
                                C.G=uint8(C.G*Light);
                                C.B=uint8(C.B*Light);
                            }
                        }
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            for (int I=FirstFrond;I<V.Num();++I)
            {
                const auto& P=V[I].Position;
                if (P.ContainsNaN() || V[I].Normal.ContainsNaN() || FMath::Abs(P.X)<680. ||
                    P.Z<40. || P.Z>185. || P.Y< -3020. || P.Y> -2890.) ++Bad;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_SHIJUE far=%d verts=%d invalid=%d"),int(Far),V.Num()-FirstFrond,Bad);
#endif
        }
        if (!Seams.IsEmpty())
        {
            // Work in the existing, collision-free bank section. Share all
            // anchors and the larger curled leaf across both detail levels.
            FRandomStream Silt(382573);
            auto Range=[&](double A,double B){ return A+(B-A)*Silt.FRand(); };
#if !UE_BUILD_SHIPPING
            const int Start=Out.Section.ProcVertexBuffer.Num(),Before=Out.Section.ProcIndexBuffer.Num();
#endif
            for (const auto& P:Seams)
            {
                const double Sign=Range(-1.,1.)<0. ? -1. : 1.;
                const bool Cap=P.Y> -2990.;
                // The visible flags stand three centimetres above the collision
                // plane. Keep the leaves on the flags and bury the shared skirt
                // where the stone drops to the lower waterside cap.
                const double Z=Cap ? 150.4 : 153.;
                const int PadStart=Out.Section.ProcVertexBuffer.Num();
                // A broad damp lobe, a broken taper and a stone interrupt
                // the straight line at different distances from each foot.
                const double Scale=Range(.74,1.24);
                const FVector Foot(P.X,Cap ? P.Y : P.Y-4.5,Z-.34);
                Bed.ApronSoil(Silt,Foot+FVector(9.*Sign,-2.,0.),15.*Scale,6.5*Scale,2.6*Scale,
                    Dye(Cap ? 0x849448 : 0x898043),true);
                Bed.ApronSoil(Silt,Foot+FVector(-15.*Sign,1.,0.),10.*Scale,4.2*Scale,1.9*Scale,
                    Dye(0x93A650),true);
                Bed.ApronSoil(Silt,Foot+FVector(-9.*Sign,-4.,0.),6.3*Scale,4.3*Scale,3.2*Scale,
                    Dye(Cap ? 0x888D77 : 0x98917E),true,true,Far);
                if (!Cap)
                {
                    auto& V=Out.Section.ProcVertexBuffer;
                    for (int K=PadStart;K<V.Num();++K)
                    {
                        auto& Q=V[K].Position;
                        Q.Z-=2.6*FMath::SmoothStep(-3004.,-3000.,Q.Y);
                    }
                }
                const double Curl=Range(.18,.92);
                Bed.Fallen(Foot+FVector(12.*Sign,-7.,0.),FVector(Sign*12.,-Curl*9.,0.),
                    2.7*Scale,Dye(Cap ? 0xA09044 : 0xB88539),Z);
                if (!Far)
                    Bed.Fallen(Foot+FVector(-14.*Sign,-4.,0.),FVector(-Sign*6.,-Curl*10.,0.),
                        1.6*Scale,Dye(0xAF964B),Z);
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            for (int K=Start;K<Out.Section.ProcVertexBuffer.Num();++K)
            {
                const auto& V=Out.Section.ProcVertexBuffer[K];
                const auto& P=V.Position;
                if (P.ContainsNaN() || V.Normal.ContainsNaN() || FMath::Abs(P.X)<600. ||
                    FMath::Abs(P.X)>2900. || P.Y< -3030. || P.Y> -2955. ||
                    P.Z<148. || P.Z>157. || V.UV1.Y!=0.) ++Bad;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_GENXI far=%d roots=%d triangles=%d invalid=%d"),int(Far),
                Seams.Num(),(Out.Section.ProcIndexBuffer.Num()-Before)/3,Bad);
#endif
        }
        Mesh=MoveTemp(Out.Section);
        Mesh.bEnableCollision=false;
        return FirstFrond;
    }

    // Low shelves of silt caught at bends of the residual channels. Keep
    // the open bed between fans so the contact ripples still read in motion.
    void MakeTinggen(FProcMeshSection& Mesh,int Quadrant,bool Far)
    {
        FLayers Layers;
        FBed Bed(Layers,318337+Quadrant);
        auto& Out=Layers[Ground];
        Out.Reserve(11500,37000);
        FRandomStream R(477229+319*Quadrant);
        FRandomStream Margin(651861+259*Quadrant);
        auto Pick=[&](double A,double B){return A+(B-A)*R.FRand();};
        const double SX=Quadrant&1 ? -1. : 1., SY=Quadrant&2 ? 1. : -1.;
        const bool PierBanks=Variant().Zhuji;
        const bool Gravel=PierBanks && Variant().Lisheng;
        const bool Fine=Gravel && !Far;
        const bool Matched=Gravel && Variant().Liying;
        struct FShelf { double X,Y,Angle,H,Span; int Count; };
        constexpr FShelf Sites[]={
            {2040,1884,.29,62,82,4},{2176,1970,.68,39,59,3},{2294,2087,.92,24,32,2},
            {1006,1876,2.81,46,65,4},{913,1970,2.02,24,38,2},
            {2770,2358,.94,42,56,3},{2847,2499,1.39,75,66,4},{2878,2638,1.18,35,40,2},
            {944,2820,.26,63,79,4},{1085,2879,.23,29,42,2}};
        for (const auto& B:Sites)
        {
            const double A=B.Angle+Pick(-.18,.18);
            const FVector Along(SX*FMath::Cos(A),SY*FMath::Sin(A),0.);
            const FVector Across=Side(Along);
            const FVector Centre(SX*(B.X+Pick(-17.,17.)),SY*(B.Y+Pick(-19.,19.)),-700.24);
            const double Span=B.Span*Pick(.85,1.13);
            for (int J=0;J<17;++J)
            {
                const double U=Pick(-1.35,1.35);
                const double Radius=Pick(3.,14.)*(1.25-.48*FMath::Abs(U));
                const auto Pebble=Centre+Along*(Span*U)+Across*(Pick(-24.,24.)+8.*U*U);
                Bed.ApronSoil(R,Pebble,Radius,Radius*Pick(.51,1.03),Radius*Pick(.31,.76),
                    Dye(J%3 ? 0x646352 : 0x817660),PierBanks && Radius<14.);
            }
            for (int J=0;J<B.Count;++J)
            {
                const double U=(J+Pick(.08,.85))*2./B.Count-1.;
                const auto Root=Centre+Along*(Span*U)+Across*(Pick(-20.,16.)+13.*U*U);
                const double H=FMath::Min(85.,B.H*Pick(.83,1.32)*(1.-.44*U*U)*(J%2 ? 1.22 : .86));
                const double Phase=Pick(.1,6.3);
                Bed.ApronSoil(R,Root,25.,18.,4.4,Dye(0x53553B));
                if (H>42.) Bed.ApronSpike(Root,H*1.24,Phase,true);
                // Break the even line of the taller tufts with offset rosettes
                // and collapsed leaves caught in the gravel downstream.
                const auto Low=Root+Across*(J%2 ? 15. : -19.)+Along*(Margin.FRand()*30.-15.);
                Bed.ApronSoil(Margin,Low,13.,11.,2.8,Dye(0x6C7042));
                for (int N=0;N<4;++N)
                {
                    const auto D=Rad(Phase+N*Phyllotaxis);
                    if (N<2)
                        Bed.AsterLeaf(Low,D,43.+48.*Margin.FRand(),Phase+N);
                    else
                        Bed.Sedge(Low,D*(18.+18.*Margin.FRand())+Along*18.+Up*1.1,1.64,
                            3.+7.*Margin.FRand(),Dye(N==2 ? 0xAC8843 : 0x8E913D),Far ? 2 : 4,true);
                }
                for (int K=0;K<13;++K)
                {
                    const double T=K/12.;
                    const auto D=Rad(Phase+K*Phyllotaxis);
                    const FVector Foot=Root+D*Pick(.8,4.);
                    const auto Aim=D*(H*(.21+.73*T))+Along*(H*(.16+.41*T))+
                        Up*(H*(1.-.94*T*T)*Pick(.66,1.23));
                    const auto Tone=Dye(K>10 ? 0xC99F54 : K%3 ? 0x7E923F : 0xADBD62);
                    auto& V=Out.Section.ProcVertexBuffer;
                    const int First=V.Num();
                    Bed.Sedge(Foot,Aim,Pick(1.3,2.26),H*(.044+.21*T),Tone,Far ? 3 : Fine ? 5 : 6,true);
                    for (int I=First;I<V.Num();++I)
                    {
                        const double Flex=1.-V[I].UV0.Y;
                        V[I].UV1={10.+Phase+.18*K,Flex*Flex*H*.019};
                    }
                }
            }
        }
        if (PierBanks)
        {
            // Octagonal seats in yuzhao_piers.py, radius 84 cm. Drift collects
            // on the exposed faces. Turn the inner two fans away from the steps.
            FRandomStream Drift(487991+Quadrant*3727);
            auto Draw=[&](double A,double B){return A+(B-A)*Drift.FRand();};
#if !UE_BUILD_SHIPPING
            const int32 Start=Out.Section.ProcIndexBuffer.Num();
            const int32 RootStart=Out.Section.ProcVertexBuffer.Num();
#endif
            for (double X:{743.,1160.,1800.,2280.,2740.})
            {
                const FVector Axis(X*SX,218.*SY,-700.32);
                const double Bend=X==1160. ? .88 : X==1800. ? -.88 : Draw(-.38,.38);
                const double Phase=Draw(.2,6.);
                auto Face=[&](double Angle){
                    return FVector(SX*FMath::Sin(Angle),SY*FMath::Cos(Angle),0.);
                };
                const double Scale=Draw(.72,1.13);
                const double Spread=.84+.21*FMath::Cos(Phase*3.+X);
                for (int I=0;I<11;++I)
                {
                    const double T=(I-5.)*.176+Draw(-.047,.047);
                    const double A=T*Spread-Bend;
                    const double Edge=77.606/FMath::Cos(A-FMath::RoundToDouble(A*4./PI)*PI*.25);
                    const auto D=Face(A);
                    const double L=Draw(13.,23.)*(1.-.33*FMath::Abs(T));
                    const auto Foot=Axis+D*(Edge+Draw(2.,10.));
                    Bed.ApronSoil(Drift,Foot,L,L*Draw(.7,1.4),Draw(4.,13.)*Scale,
                        Dye(I%3 ? 0x817F6A : 0xA9A381),true,Fine || Matched,Far);
                    if (I%2)
                    {
                        const auto Chip=Foot+D*Draw(14.,36.);
                        Bed.ApronSoil(Drift,Chip,Draw(6.,11.),Draw(5.,10.),Draw(3.,6.),
                            Dye(I%3 ? 0xBBAE89 : 0x83846E),true);
                    }
                }
                for (int J=0;J<2;++J)
                {
                    const double Offset=.24*FMath::Sin(Phase*2.);
                    const auto D=Face(-Bend+Spread*(Offset+(J ? .37 : -.34))+Draw(-.12,.12));
                    const auto Root=Axis+D*Draw(92.,100.);
                    const bool Small=(X==2740. || X==743.) ? !J : J;
                    const double H=Scale*Draw(36.,57.)*(Small ? .49+.29*FMath::Sin(Phase) : 1.);
                    Bed.ApronSoil(Drift,Root,18.,17.,5.,Dye(0x636645),true);
                    // Low lobed leaves spread out of the joints between stones.
                    // Vary the lean by pier without disturbing the sediment seed.
                    const auto S=Side(D);
                    const double Lean=FMath::Sin(Phase+2.4*J);
                    Bed.AsterLeaf(Root+D*9.+Up*1.5,(D+S*(J ? 1.4 : -1.4)).GetSafeNormal(),
                        (J ? 99. : 130.)+Lean*23.,Phase+J);
                    for (int K=0;K<(Gravel ? 11 : 8);++K)
                    {
                        const auto V=Rad(Phase+K*Phyllotaxis+J);
                        const bool Low=K>=8, Dry=K>=6 && !Low;
                        const auto Aim=Low ? V*(16.+4.*Lean)+D*(K+7.)+Up*(K-2.) :
                            V*(H*(.14+.072*K))+D*(H*.42)+S*(Lean*H*.25)+Up*(Dry ? 2. : H*(1.-.14*K));
                        const auto Tone=Dye(Low ? (K==9 ? 0xA8AC53 : 0x70863E) :
                            Dry ? 0xCF9C59 : K%3 ? 0x829C42 : 0xB8C76A);
                        auto& Vertices=Out.Section.ProcVertexBuffer;
                        const int32 First=Vertices.Num();
                        // Both LODs keep identical blade roots and tips.
                        const int Rows=Far ? (Gravel && K>=6 ? 1 : 2) :
                            !Fine ? 4 : Low ? (Matched ? 4 : 3) : Dry ? (Matched ? 3 : 2) : K<3 ? 6 : 4;
                        Bed.Sedge(Root+V*(Low ? 5. : 2.)+D*(Low ? 4. : 0.),Aim,Low ? 1.24 : Draw(1.4,2.3),
                            Low ? 5.+Lean : Dry ? 4. : H*.19,Tone,Rows,true);
                        if (!Dry)
                            for (int N=First;N<Vertices.Num();++N)
                            {
                                const double U=1.-Vertices[N].UV0.Y;
                                Vertices[N].UV1={10.+Phase+.21*K,U*U*(Low ? .21 : H*.015)};
                            }
                    }
                }
            }
#if !UE_BUILD_SHIPPING
            int Bad=0;
            for (int I=RootStart;I<Out.Section.ProcVertexBuffer.Num();++I)
            {
                const auto& V=Out.Section.ProcVertexBuffer[I];
                if (V.Position.ContainsNaN() || V.Normal.ContainsNaN() || V.Position.Z< -702. ||
                    V.Position.Z> -620. || FMath::Abs(FMath::Abs(V.Position.X)-1450.)<235.) ++Bad;
            }
            if (Fine) UE_LOG(LogTemp,Display,TEXT("JC_LISHENG q=%d"),Quadrant);
            if (Matched) UE_LOG(LogTemp,Display,TEXT("JC_LIYING q=%d far=%d"),Quadrant,int(Far));
            UE_LOG(LogTemp,Display,TEXT("JC_ZHUJI q=%d far=%d piers=5 added=%d invalid=%d"),Quadrant,int(Far),
                (Out.Section.ProcIndexBuffer.Num()-Start)/3,Bad);
#endif
        }
        Mesh=MoveTemp(Out.Section);
        Mesh.bEnableCollision=false;
    }

    void MakeYinpu(FProcMeshSection& Mesh)
    {
        FLayers Layers;
        FBed Bed(Layers,217139);
        auto& Out=Layers[Ground];
        Out.Reserve(15000,54000);
        FRandomStream R(891227);
        auto Pick=[&](double Low,double High){ return Low+(High-Low)*R.FRand(); };
        struct FSite { double X,Y,H,Span; int Count; };
        constexpr FSite Sites[]={
            {-3011,-440,57,24,4},{-3060,-426,41,22,3},{-3116,-426,19,13,2},
            {-3008,-506,28,16,2},{-3010,-578,46,23,3},{-3007,-611,21,12,2},
            {-3009,-777,31,18,2},{-3009,-872,53,24,3},{-3011,-918,28,17,2},
            {-3010,-1064,41,17,3},{-3009,-1181,22,15,2},
            {-3010,440,31,17,3},{-3043,427,19,16,2},{-3009,526,23,16,2}};
        // The final three north pockets use the transverse joint between
        // caps (661..663) and the paving return (-3062..-3060.5).
        // Keep the original sites as seeds for the independent rosettes.
        const bool Lanxi=Variant().Lanxi;
        const bool Shupu=Variant().Shupu;
        // The south flags overlap the coping. Only the last 3.5 cm of
        // the lower shelf are exposed. Bed tall sedges there and leave
        // the shorter fans in the joints of the two different courses.
        enum class ESeat { Shelf, Cap, Paving, OuterJoint, RaisedCap };
        struct FSeat { double X,Y,Span; ESeat Type; };
        constexpr FSeat Seats[]={
            {-2977.75,-452,23,ESeat::Shelf},{-2991.5,-662,9,ESeat::Cap},
            {-3046,-478.6,10,ESeat::Paving},{-3017,-478.6,10,ESeat::Paving},
            {-2977.75,-578,20,ESeat::Shelf},{-3046,-785.5,9,ESeat::Paving},
            {-3017,-785.5,10,ESeat::Paving},{-2969.25,-1019.5,7,ESeat::OuterJoint},
            {-2991.5,-993,9,ESeat::RaisedCap},{-2969.25,-1211.26,7,ESeat::OuterJoint},
            {-3032,-1092.5,15,ESeat::Paving}};
        static_assert(UE_ARRAY_COUNT(Seats)+3==UE_ARRAY_COUNT(Sites));
        for (int32 Index=0;Index<UE_ARRAY_COUNT(Sites);++Index)
        {
            const FSite& B=Sites[Index];
            const auto* Seat=Variant().Nanxi && Index<UE_ARRAY_COUNT(Seats) ? &Seats[Index] : nullptr;
            const bool Shelf=Seat && Seat->Type==ESeat::Shelf;
            const bool Paving=Seat && Seat->Type==ESeat::Paving;
            // SM_Puxian4 covers the outer shelf south of Y=-843.
            // Two 2.88 cm cuts in that course clear the hanging blades.
            const bool Outer=Seat && Seat->Type==ESeat::OuterJoint;
            const bool Joint=Seat || (Lanxi && B.Y>0.);
            const bool Across=Seat ? !Shelf : Joint && B.Y<500.;
            const FVector P=Seat ? FVector(Seat->X,Seat->Y,Shelf ? 136.5 : Paving ? 153.85 : 152.35) :
                Across ? FVector(B.X< -3030. ? -3037. : -2998.,662.,152.25) :
                Joint ? FVector(-3061.25,B.Y,153.75) : FVector(B.X,B.Y,149.75);
            // The second cap joint sits above a stone crest at 150.95.
            const bool Raised=Seat && Seat->Type==ESeat::RaisedCap;
            const double BaseZ=Shelf ? 134.5 : Paving ? 151.5 : Outer ? 146. : Raised ? 151.15 : 149.75;
            const double Span=Seat ? Seat->Span : B.Span;
            const bool Return=Joint ? Across : B.X< -3030.;
            const FVector Along=Return ? FVector(Seat ? -1. : 1.,0,0) : FVector(0,1,0);
            const FVector Outward=Return ? FVector(0,B.Y<0. ? 1. : -1.,0) : FVector(1,0,0);
            auto FanDirection=[Shelf](FVector D)
            {
                // A lower-shelf blade leans away from the wall. Keep
                // variation in azimuth instead of clipping the leaf tips.
                return Shelf ? FVector(.65+.45*FMath::Abs(D.X),D.Y,0.).GetSafeNormal() : D;
            };
            const auto Soil=Dye(B.Y<0. ? 0x596339 : 0x454C32);
            auto SoilPatch=[&](FRandomStream& Stream,FVector Centre,double X,double Y,double Z,FLinearColor Tint)
            {
                if (Joint)
                {
                    // Fit even the widest jittered rim (1.2x) inside the slit.
                    if (Across) Y=Paving || Outer ? 1.04 : .74;
                    else X=Shelf ? 1.32 : .56;
                    if (Seat && Across)
                    {
                        const double Limit=Paving ? 13.5 : Outer ? 9.6 : 11.8;
                        X=FMath::Min(X,(Limit-FMath::Abs(Centre.X-P.X))/1.21);
                    }
                    Centre.Z=BaseZ;
                    Z=P.Z-Centre.Z+.26*Z;
                }
                Bed.ApronSoil(Stream,Centre,X,Y,Z,Tint);
            };
#if !UE_BUILD_SHIPPING
            const int32 Start=Out.Section.ProcVertexBuffer.Num();
#endif
            SoilPatch(R,P,Return ? Span : 6.,Return ? 5. : Span,3.1,Soil);
            for (int K=0;K<B.Count;++K)
            {
                const double Offset=Span*(1.45*(K+.5)/B.Count-.725);
                const FVector Foot=P+Along*Offset+(Joint ? Along*.52 : Outward)*Pick(-1.6,2.3);
                const double H=B.H*Pick(.73,1.08);
                SoilPatch(R,Foot,Pick(3.,6.),Pick(3.,6.),Pick(2.,4.6),Soil*1.18f);
                const double Phase=Pick(1.1,7.);
                // Keep each fan's anchor, soil, seed spike and random stream.
                // The sheltered and exposed fans differ in habit and age.
                const double Lean=FMath::Sin(Phase+Index*1.37);
                const double Stature=Shupu ? .91+.19*Lean : 1.;
                for (int J=0;J<10;++J)
                {
                    const double T=J/9.;
                    const FVector Dir=FanDirection((Rad(Phase+Phyllotaxis*J)+Outward*(.14+.55*T)).GetSafeNormal());
                    const double Height=H*(1.-T*T*.89)*Pick(.71,1.08);
                    auto Aim=Dir*(H*Pick(.38,.88)*(.34+T))+Up*Height;
                    const double BladeTurn=Shupu ? FMath::Sin(Phase*2.+3.7*J+Index*.83) : 0.;
                    if (Shupu)
                    {
                        const double Open=.88+.28*BladeTurn-.18*Lean;
                        Aim=(Aim-Up*Height)*Open+Along*(H*(.06+.20*T)*Lean)
                            +Up*(Height*Stature*(1.-.18*BladeTurn));
                    }
                    const FVector Axis=Joint ? Along*FVector::DotProduct(Dir,Along)+Outward*(.08*FVector::DotProduct(Dir,Outward)) : Dir;
                    const FVector Root=Foot+Axis*Pick(.1,2.35);
                    if (Shupu && !Seat && Across)
                    {
                        // Tuck the longest blades back along the north cap.
                        // Leave room for the curved spine and wind at the tip.
                        const double Reach=FVector::DotProduct(Root+Aim-P,Along);
                        Aim+=Along*(FMath::Clamp(Reach,-29.,29.)-Reach);
                    }
                    auto Tone=Dye(J>7 ? 0x88823E : J%3 ? 0x648638 : 0x94A74C);
                    if (Shupu)
                    {
                        const bool Old=J>=7 && BladeTurn<.18;
                        Tone=Dye(Old ? 0xAB874C : T<.26 ? 0xA7B961 : BladeTurn<0. ? 0x4C7139 : 0x73944B);
                        Tone*=float(.85+.14*Lean+.09*BladeTurn);
                    }
                    auto& V=Out.Section.ProcVertexBuffer;
                    const int First=V.Num();
                    const double Width=Pick(.95,1.75)*(Shupu ? .86+.22*BladeTurn+.12*T : 1.);
                    Bed.Sedge(Root,Aim,Width,H*(.059+.225*T)*(1.+.34*BladeTurn),Tone,8,true,
                        Joint ? P.Z-BaseZ : 0.,1.14*BladeTurn);
                    // Shared phase per fan, independent flex per blade. Weight
                    // is zero at the socket, squared towards the pointed tip.
                    for (int I=First;I<V.Num();++I)
                    {
                        const double Flex=1.-V[I].UV0.Y;
                        V[I].UV1=FVector2D(10.+Phase+.17*J,Flex*Flex*H*(.027+.012*T));
                    }
                }
                for (int J=0;J<4;++J)
                    Bed.AsterLeaf(Foot,FanDirection(Rad(Phase+Phyllotaxis*J)),Pick(20.,39.),Phase+J);
                if (!K && B.H>=40.)
                {
                    const auto Head=FanDirection(Rad(Phase));
                    Bed.ApronSpike(Foot,H*1.22,Shelf ? FMath::Atan2(Head.Y,Head.X) : Phase,true);
                }
                if (K!=0 || B.H<28.) continue;
                // Broken basal rosettes over a moss seam. Use an independent
                // stream so the first fan distribution stays reproducible.
                FRandomStream Under(89137+int(B.X*13.+B.Y*7.));
                for (int J=0;J<8;++J)
                {
                    const double T=(J-2.8)*.19;
                    const double Row=Seat && Across ? .6*T : T;
                    const FVector Base=Foot+Along*(Row*Span)+(Joint ? Along*.33 : Outward)*(1.6+2.8*FMath::Sin(2.1*J));
                    const float F=Under.FRand();
                    SoilPatch(Under,Base,3.8+3.6*F,3.3+3.2*F,2.2+F*3.7,
                        Dye(J%2 ? 0x53642F : 0x434C28));
                    const FVector D=Rad(Phase+J*Phyllotaxis);
                    Bed.AsterLeaf(Joint ? Base : Base+Up*2.3,FanDirection(D),28.+26.*F,Phase+J);
                }
                if (B.H<38.) continue;
                // Outer blades fold down past the lip, while the base
                // remains inside the existing stone joint above water.
                for (int J=0;J<5;++J)
                {
                    const auto Root=Foot+Along*((J-2.)*1.34);
                    FVector Aim=Seat ? FVector(40.+J*4.,9.*(J-2.),Shelf ? -1.5-.82*J : -4.5-3.2*J) :
                        Outward*(Return ? 26.+J*3. : 42.+J*4.)+Along*(9.*(J-2.))-Up*(4.5+J*3.2);
                    // The outer five leaves used to repeat the same stepped tips at every joint.
                    const double Roll=Shupu ? FMath::Sin(Phase+J*4.32) : 0.;
                    if (Shupu)
                    {
                        Aim.X=45.+10.*Roll+5.*Lean;
                        Aim.Y=12.*(J-2.)+15.*FMath::Sin(Phase+.91*J);
                        Aim.Z=Shelf ? .4+5.3*Roll : -7.+8.2*Roll;
                    }
                    Bed.Sedge(Root,Aim,1.23+.53*Under.FRand(),(14.+5.*Under.FRand())*(1.+.36*Roll),
                        Dye(J==3 ? 0x998447 : 0x57733A),10,true,0.,Roll);
                }
            }
#if !UE_BUILD_SHIPPING
            if (Seat && FParse::Param(FCommandLine::Get(),TEXT("JinCiNanxiStudy")))
            {
                const auto& Vertices=Out.Section.ProcVertexBuffer;
                int32 Fans=0,Tips=0,Bad=0;
                double Low=999.,High=0.,Gap=999.,Rim=0.;
                for (int32 I=Start;I<Vertices.Num();++I)
                {
                    const auto& V=Vertices[I];
                    const auto Q=V.Position;
                    Low=FMath::Min(Low,Q.Z);
                    High=FMath::Max(High,Q.Z);
                    Gap=FMath::Min(Gap,FVector::Dist2D(Q,FVector(-3210.,-910.,150.)));
                    if (V.UV0.X==-3.) Rim=FMath::Max(Rim,FMath::Abs(FVector::DotProduct(Q-P,Outward)));
                    if (V.UV0.X==2.5 && V.UV1.X>=10. && V.UV1.X<20.)
                    {
                        if (V.UV0.Y==1. && V.UV1.Y==0.) ++Fans;
                        if (V.UV0.Y==0. && V.UV1.Y>0.) ++Tips;
                    }
                    // Include the bank-facing lower leaves, the hanging
                    // blades that cross the lip and the soil skirt.
                    const bool InCap=Q.X>=-3060.5 && Q.X<=-2979.5 && FMath::Abs(Q.Y+662.)>=1. &&
                        FMath::Abs(Q.Y+993.)>=1.;
                    const bool InWalk=Q.X<=-3003.5 && Q.Y<=-480. && FMath::Abs(Q.Y+785.5)>=1.5 &&
                        FMath::Abs(Q.Y+1092.5)>=1.5;
                    const bool InOuter=Q.Y<=-843. && Q.X>=-3007. && Q.X<=-2954. &&
                        FMath::Abs(Q.Y+1019.5)>=1.44 && FMath::Abs(Q.Y+1211.26)>=1.44;
                    if ((InCap && Q.Z<151.5 && V.UV0.X!=-3.) || (InWalk && Q.Z<153.) ||
                        (InOuter && Q.Z<150.95 && V.UV0.X!=-3.))
                    {
                        ++Bad;
                        UE_LOG(LogTemp,Display,TEXT("JC_NANXI_BLOCK i=%d v=%d p=%.3f,%.3f,%.3f uv=%.2f,%.2f phase=%.2f"),
                            Index,I-Start,Q.X,Q.Y,Q.Z,V.UV0.X,V.UV0.Y,V.UV1.X);
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("JC_NANXI i=%d x=%.2f y=%.2f roots=%d tips=%d low=%.3f high=%.3f gap=%.2f rim=%.3f bad=%d"),
                    Index,P.X,P.Y,Fans,Tips,Low,High,Gap,Rim,Bad);
            }
            if (!Seat && Joint && FParse::Param(FCommandLine::Get(),TEXT("JinCiLanxiStudy")))
            {
                const auto& Vertices=Out.Section.ProcVertexBuffer;
                int32 Roots=0,Tips=0;
                double Rim=0.,Stem=0.,Spread=999.,Half=0.;
                for (int32 I=Start;I<Vertices.Num();++I)
                {
                    const auto& V=Vertices[I];
                    const auto Q=V.Position;
                    const double Radius=FMath::Abs(FVector::DotProduct(Q-P,Outward));
                    Half=FMath::Max(Half,FMath::Abs(FVector::DotProduct(Q-P,Along)));
                    if (V.UV0.X==-3.) Rim=FMath::Max(Rim,Radius);
                    else if (V.UV0.X==2.5 && V.UV0.Y==1. && V.UV1.Y==0.) ++Roots;
                    else if (V.UV0.X==2.5 && V.UV0.Y==0. && V.UV1.Y>0.) ++Tips;
                    if (V.UV0.X>=2. && V.UV0.Y>.9) Stem=FMath::Max(Stem,Radius);
                    else if (V.UV0.X!=-3.) Spread=FMath::Min(Spread,Q.Z);
                }
                UE_LOG(LogTemp,Display,TEXT("JC_LANXI x=%.2f y=%.2f roots=%d tips=%d rim=%.3f stem=%.3f spread=%.3f half=%.2f"),
                    P.X,P.Y,Roots,Tips,Rim,Stem,Spread,Half);
            }
#endif
        }
        Mesh=MoveTemp(Out.Section);
    }

    void MakeFloatingFans(FProcMeshSection& Mesh)
    {
        FBatch Fans;
        FRandomStream Stream(1751490);
        constexpr int32 Count=12;
        Fans.Reserve(Count*DriftVerticesPerLeaf,Count*DriftFacesPerLeaf*3);
        for (int32 I=0;I<Count;++I)
        {
            // Pair origins are 126 cm apart. The material turns each blade
            // around its own root before adding the sheltered drift.
            const FVector Root(0.,126.*(I/2),.028);
            const int32 First=Fans.Section.ProcVertexBuffer.Num();
            FBed::GinkgoFan(Fans,Stream,Root,false,I);
            for (int32 J=First;J<Fans.Section.ProcVertexBuffer.Num();++J)
            {
                auto& V=Fans.Section.ProcVertexBuffer[J];
                const FVector Offset=V.Position-Root;
                V.UV1=FVector2D(Offset.X,Offset.Y);
                V.UV2=FVector2D(I,0.);
            }
        }
        Mesh=MoveTemp(Fans.Section);
        // Include the largest excursion in the bounds without scaling up
        // the 6.3 metre long strip or changing the bank's culling distance.
        Mesh.SectionLocalBox=Mesh.SectionLocalBox.ExpandBy(FVector(32,48,1));
        Mesh.bEnableCollision=false;
    }

    using FFinish=TFunctionRef<void(FLayers&,double)>;
    void PlantWalk(FFinish Finish);
    void PlantCourt(FFinish Finish);
    constexpr int32 WalkBatches=10*LayerCount, CourtBatches=4*2;
    constexpr int32 WalkBeds=WalkBatches/LayerCount;

    struct FWalkResult
    {
        FLayers Layers;
        double Completed=0.;
    };

    struct FPreparedWalk
    {
        double Started=FPlatformTime::Seconds();
        UE::Tasks::TTask<TUniquePtr<FWalkResult>> Jobs[WalkBeds];
    };

    // Registration and the first camera update must use the same footprint.
    bool ShadowInRange(const FBoxSphereBounds& Bounds,FVector Eye,int32 Layer,bool Retain)
    {
        // Sun direction scaled by cot(20 degrees), in horizontal cm per cm of height.
        constexpr double Range[LayerCount]={2300.,3350.,6100.,6100.};
        const FVector Low=Bounds.Origin-Bounds.BoxExtent;
        FVector High=Bounds.Origin+Bounds.BoxExtent;
        const double Height=FMath::Max(High.Z-3600.,0.);
        High+=FVector(2.28,1.54,0.)*Height;
        const double Dx=FMath::Max(0.,FMath::Max(Low.X-Eye.X,Eye.X-High.X));
        const double Dy=FMath::Max(0.,FMath::Max(Low.Y-Eye.Y,Eye.Y-High.Y));
        const double Radius=Range[Layer]+(Retain ? 480. : 0.);
        return Dx*Dx+Dy*Dy<=Radius*Radius;
    }

    // Take the larger end of UE's FOV distance curve. The camera may
    // change lenses before the next update, or jump on a load or replay.
    double WalkDistanceScale()
    {
        const auto& C=GetCachedScalabilityCVars();
        return FMath::Max(1.f,C.ViewDistanceScale*FMath::Max(C.CalculateFieldOfViewDistanceScale(0.f),
            C.CalculateFieldOfViewDistanceScale(180.f)));
    }

    bool OutsideView(const FBoxSphereBounds& Bounds,FVector Eye,double Range,double Scale)
    {
        return Range>0. && FVector::DistSquared2D(Bounds.Origin,Eye)>FMath::Square(Range*Scale+1400.);
    }

    bool Registered(const TArray<TObjectPtr<UProceduralMeshComponent>>& Group,int32 Expected)
    {
        if (Group.Num()!=Expected) return false;
        int32 Alternate=0,Banks=0;
        for (int32 I=0;I<Group.Num();++I)
        {
            const auto& Patch=Group[I];
            if (!IsValid(Patch.Get()) || !Patch->IsRegistered() || !Patch->GetMaterial(0) ||
                Patch->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) return false;
            if (Expected==WalkBatches && Variant().Yuanxing && I==Grove)
            {
                if (Patch->GetNumSections()!=3 || Patch->GetMaterial(1)!=Patch->GetMaterial(0) ||
                    Patch->GetMaterial(2)!=Patch->GetMaterial(0) ||
                    Patch->IsMeshSectionVisible(1)==Patch->IsMeshSectionVisible(2)) return false;
                continue;
            }
            if (Patch->GetNumSections()==1) continue;
            if (Expected==WalkBatches && Variant().Yuantai && I%LayerCount==Ground && Patch->GetNumSections()==7)
            {
                for (int32 N=1;N<7;N+=2)
                    if (Patch->GetMaterial(N)!=Patch->GetMaterial(0) ||
                        Patch->GetMaterial(N+1)!=Patch->GetMaterial(0) ||
                        Patch->IsMeshSectionVisible(N)==Patch->IsMeshSectionVisible(N+1)) return false;
                ++Banks;
                continue;
            }
            if (Patch->GetNumSections()!=2 || Expected!=WalkBatches || I%LayerCount!=Sprays ||
                Patch->GetMaterial(1)!=Patch->GetMaterial(0) ||
                Patch->IsMeshSectionVisible(0)==Patch->IsMeshSectionVisible(1)) return false;
            ++Alternate;
        }
        if (Banks!=(Expected==WalkBatches && Variant().Yuantai ? 2 : 0)) return false;
        if (Alternate!=(Expected==WalkBatches && Variant().Yuancui ? (Variant().Qiuzhi ? WalkBeds : 9) : 0)) return false;
        return true;
    }
}

AGardenLife::AGardenLife()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("GardenAnchor")));
    SetActorEnableCollision(false);
    if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim"))) return;
    const auto& Style=JinCiGarden::Variant();
    const TCHAR* LeafMaterial=Style.Quanting ? TEXT("/Game/Quanting/M_QuantingLeaf") :
        Style.Qingbo ? TEXT("/Game/Qingbo/M_QingboLeaf") : TEXT("/Game/Detail/Materials/M_Leaf");
    const TCHAR* GroveMaterial=Style.Xingmu ? TEXT("/Game/Xingmu/M_XingmuGrove") :
        Style.Linting ? TEXT("/Game/Linting/M_LintingGrove") :
        Style.Baiyin ? TEXT("/Game/Baiyin/M_BaiyinGrove") : TEXT("/Game/Detail/Materials/M_Spray");
    const TCHAR* BarkMaterial=Style.Baigu ? TEXT("/Game/Baigu/M_BaiguBark") :
        Style.Linting ? TEXT("/Game/Linting/M_LintingBark") : TEXT("/Game/Detail/Materials/M_Bark");
    for (const TCHAR* Name:{LeafMaterial,GroveMaterial,BarkMaterial})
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

UMaterialInterface* AGardenLife::WalkGrass()
{
    const auto& Style=JinCiGarden::Variant();
    if (!Style.Qinglu) return nullptr;
    if (!GrassFinish)
        GrassFinish=LoadObject<UMaterialInterface>(nullptr,
            Style.Yeju ? TEXT("/Game/Yeju/M_YejuLeaf.M_YejuLeaf") :
            Style.Puying ? TEXT("/Game/Puying/M_PuyingLeaf.M_PuyingLeaf") :
            Style.Qiye ? TEXT("/Game/Qiye/M_QiyeLeaf.M_QiyeLeaf") : TEXT("/Game/Qinglu/M_QingluGrass.M_QingluGrass"));
    return GrassFinish.Get();
}

bool AGardenLife::EnsureZone(bool Approach,bool Fast,FVector Eye,bool Trim)
{
    using namespace JinCiGarden;
    auto& Patches=Approach ? WalkPatches : CourtPatches;
    bool& Requested=Approach ? WalkRequested : CourtRequested;
    const int32 Expected=Approach ? WalkBatches : CourtBatches;
    if (Requested) return Registered(Patches,Expected);

    const double Start=FPlatformTime::Seconds();
    Requested=true;
    Patches.Reserve(Expected);
    if (Approach) WalkCasters.Reserve(Expected);
    int32 JointBeds=0,Grains=0,TuftBeds=0;
    int32 ChannelBeds=0,ChannelTufts=0,ChannelFaces=0,ChannelGrains=0;
    int32 ChannelFull=0,ChannelFarFaces=0,FanFull=0,FanReduced=0;
    int32 Drift=0,Stranded=0,DriftVertices=0,DriftFaces=0;
    int32 Triangles=0,RootFaces=0,BadRoots=0,Fans=0,Fringes=0,Litter=0,Seams=0,Rushes=0,Heads=0,Asters=0,GrassBatches=0;
    uint32 RootMask=0;
    const FTransform Space=GetActorTransform();
    double Generate=0.,Copy=0.,Registration=0.;
    double BedStart=FPlatformTime::Seconds();
    const auto& Style=Variant();
    auto* Grass=Approach ? WalkGrass() : nullptr;
    if (Approach && Style.Quanbai)
    {
        if (auto* Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Linting/M_QuanbaiGrove.M_QuanbaiGrove")))
            SightLeaves=UMaterialInstanceDynamic::Create(Source,this);
        if (Style.Toulin && SightLeaves)
            if (auto* Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Baigu/M_ToulinBark.M_ToulinBark")))
                SightBark=UMaterialInstanceDynamic::Create(Source,this);
    }
    auto* PadFinish=Grass && Style.Lianyao ? LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Pujing/M_LianyaoLeaf.M_LianyaoLeaf")) : nullptr;
    const bool MoveBuffers=Style.Parallel && Approach;
    const bool Preselect=Approach && Style.Yuyin && Trim && !Fast;
    const double DistanceScale=Preselect ? WalkDistanceScale() : 1.;
    int32 InitialCasters=0,Deferred=0;
    // Populate all sections on the game thread as before. Let the engine
    // decide how to add the visible primitives to the scene as one batch.
    TOptional<FRegisterComponentContext> Batch;
    bool CanBatch=Approach && Style.Helin && MoveBuffers && FApp::ShouldUseThreadingForPerformance();
#if WITH_EDITOR
    // UE's registration context falls back to serial work under async
    // static mesh compilation. Keep the immediate path there (including PIE).
    if (CanBatch && FStaticMeshCompilingManager::Get().IsAsyncStaticMeshCompilationEnabled())
        CanBatch=false;
#endif
    if (CanBatch) Batch.Emplace(GetWorld());
#if !UE_BUILD_SHIPPING
    double Submit=0.,Flush=0.;
#endif
    auto Finish=[&](FLayers& Layers,double Height)
    {
        if (Approach)
        {
            for (const FVector& Point:Layers[Bark].BoleAxis)
                (Point.X<-24000. ? GateAxes : Point.Y>0. ? NorthAxes : WalkAxes).Add(Point+FVector(0,0,Height));
            for (const FVector& Point:Layers[Bark].GinkgoAxis)
                GinkgoAxes.Add(Point+FVector(0,0,Height));
            for (const FBox& Bounds:Layers[Bark].SightBounds)
                NorthCrowns.Add(Bounds.ShiftBy(FVector(0,0,Height)));
        }
        Rushes+=Layers[Ground].Rushes;
        Heads+=Layers[Ground].Heads;
        Asters+=Layers[Ground].Asters;
        Fans+=Layers[Ground].Fans;
        Fringes+=Layers[Ground].Fringes;
        Litter+=Layers[Ground].Litter;
        Drift+=Layers[Ground].Drift;
        Stranded+=Layers[Ground].Stranded;
        DriftVertices+=Layers[Ground].DriftVertices;
        DriftFaces+=Layers[Ground].DriftFaces;
        Seams+=Layers[Ground].Seams;
        JointBeds+=Layers[Ground].JointBeds;
        Grains+=Layers[Ground].Grains;
        TuftBeds+=Layers[Ground].TuftBeds;
        ChannelBeds+=Layers[Ground].ChannelBeds;
        ChannelTufts+=Layers[Ground].ChannelTufts;
        ChannelFaces+=Layers[Ground].ChannelFaces;
        ChannelGrains+=Layers[Ground].ChannelGrains;
        RootMask|=Layers[Bark].RootMask;
        RootFaces+=Layers[Bark].RootFaces;
        BadRoots+=Layers[Bark].BadRoots;
        Generate+=FPlatformTime::Seconds()-BedStart;
        for (int32 I=0;I<LayerCount;++I)
        {
            FProcMeshSection& Section=Layers[I].Section;
            if (Section.ProcIndexBuffer.IsEmpty()) continue;
            if (!MoveBuffers)
            {
                Layers[I].Centre();
                if (Approach && I==Sprays) Layers[I].PrepareCanopy();
            }
            const FVector Pivot=Layers[I].Pivot;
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
            const int32 Bed=Patches.Num()/LayerCount;
            const bool SightTree=Tree && (Bed==6 || Bed==9 || (Style.Menbai && (Bed==0 || Bed==3)) ||
                                          (Style.Tingbai && Bed==7));
            // The high quality profile grounds shrubs and stones in sunlight.
            // No extra components or shadow passes in the low cost profile.
            const bool Caster=Tree || Style.Qingbo;
            if (Style.Qingbo && (I==Ground || I==Grove))
                Patch->SetBoundsScale(1.01f);
            if (Grass && I==Ground)
            {
                const int32 Pads=Layers[I].GaugeLeaves;
                auto* FinishMaterial=Pads && PadFinish ? PadFinish : Grass;
                Patch->SetMaterial(0,FinishMaterial);
                if (Patch->GetMaterial(0)==FinishMaterial) ++GrassBatches;
                if (Pads)
                    UE_LOG(LogTemp,Display,TEXT("JC_LIANYAO pads=%d material=%s collision=%d"),
                        Pads,*GetNameSafe(Patch->GetMaterial(0)),int32(Patch->GetCollisionEnabled()));
            }
            else if (SightTree && I==Sprays && SightLeaves)
                Patch->SetMaterial(0,SightLeaves);
            else if (SightTree && I==Bark && SightBark)
                Patch->SetMaterial(0,SightBark);
            else Patch->SetMaterial(0,Pigments[I==Sprays ? 1 : I==Bark ? 2 : 0]);
            const double CopyStart=FPlatformTime::Seconds();
            if (MoveBuffers)
            {
                // UE 5.9 copies the arrays in SetProcMeshSection. Set only the
                // final bounds and flags first, then transfer ownership before
                // registration. No collision data or scene proxy exists yet.
                FProcMeshSection Bounds;
                Bounds.SectionLocalBox=Section.SectionLocalBox;
                Bounds.bEnableCollision=false;
                Bounds.bSectionVisible=Section.bSectionVisible;
                Patch->SetProcMeshSection(0,Bounds);
                FProcMeshSection* Dest=Patch->GetProcMeshSection(0);
                check(Dest && !Patch->IsRegistered() && !Section.bEnableCollision);
                Dest->ProcVertexBuffer=MoveTemp(Section.ProcVertexBuffer);
                Dest->ProcIndexBuffer=MoveTemp(Section.ProcIndexBuffer);
            }
            else Patch->SetProcMeshSection(0,Section);
            if (Approach && !Layers[I].DetailMeshes.IsEmpty())
            {
                if (I==Grove) FanPatch=Patches.Num();
                else ChannelPatches.Add(Patches.Num());
                int32 Id=0;
                for (auto& Sub:Layers[I].DetailMeshes)
                {
                    ++Id;
                    const int32 Faces=Sub.ProcIndexBuffer.Num()/3;
                    if (Id%2) Triangles+=Faces;
                    if (I==Grove) (Id%2 ? FanFull : FanReduced)+=Faces;
                    else (Id%2 ? ChannelFull : ChannelFarFaces)+=Faces;
                    Patch->SetMaterial(Id,Patch->GetMaterial(0));
                    FProcMeshSection Bounds;
                    Bounds.SectionLocalBox=Sub.SectionLocalBox;
                    Bounds.bEnableCollision=false;
                    Bounds.bSectionVisible=Id%2!=0;
                    Patch->SetProcMeshSection(Id,Bounds);
                    auto* Dest=Patch->GetProcMeshSection(Id);
                    Dest->ProcVertexBuffer=MoveTemp(Sub.ProcVertexBuffer);
                    Dest->ProcIndexBuffer=MoveTemp(Sub.ProcIndexBuffer);
                }
            }
            if (Approach && I==Sprays && !Layers[I].Distant.ProcIndexBuffer.IsEmpty())
            {
                auto& Distant=Layers[I].Distant;
                Patch->SetMaterial(1,Patch->GetMaterial(0));
                FProcMeshSection Bounds;
                Bounds.SectionLocalBox=Distant.SectionLocalBox;
                Bounds.bEnableCollision=false;
                Bounds.bSectionVisible=false;
                Patch->SetProcMeshSection(1,Bounds);
                auto* InstalledFar=Patch->GetProcMeshSection(1);
                check(InstalledFar && !Patch->IsRegistered());
                InstalledFar->ProcVertexBuffer=MoveTemp(Distant.ProcVertexBuffer);
                InstalledFar->ProcIndexBuffer=MoveTemp(Distant.ProcIndexBuffer);
                Canopies.Add(Patches.Num());
            }
            Copy+=FPlatformTime::Seconds()-CopyStart;
            // Cull is measured to the batch centre. Keep a margin for the longer avenue beds.
            const double Radius=Section.SectionLocalBox.GetExtent().Size2D();
            Patch->SetCullDistance(Ranges[I]+float(FMath::Max(0.,Radius-2000.)));
            const auto& Installed=*Patch->GetProcMeshSection(0);
            Triangles+=Installed.ProcIndexBuffer.Num()/3;
            const double RegisterStart=FPlatformTime::Seconds();
            // Keep the geometry installed and registered. A hidden primitive
            // outside both ranges needs no render proxy until the approach.
            const auto Bounds=Patch->CalcBounds(Patch->GetRelativeTransform()*Space);
            const bool CastNow=Caster && !Fast && (!Preselect || ShadowInRange(Bounds,Eye,I,false));
            Patch->SetCastShadow(CastNow);
            InitialCasters+=int32(CastNow);
            if (Preselect && !CastNow && OutsideView(Bounds,Eye,Patch->LDMaxDrawDistance,DistanceScale))
            {
                Patch->SetVisibility(false);
                ++Deferred;
            }
#if !UE_BUILD_SHIPPING
            const double SubmitStart=FPlatformTime::Seconds();
#endif
            if (Batch) Patch->RegisterComponentWithWorld(GetWorld(),&Batch.GetValue());
            else Patch->RegisterComponent();
            const double RegisteredAt=FPlatformTime::Seconds();
            Registration+=RegisteredAt-RegisterStart;
#if !UE_BUILD_SHIPPING
            Submit+=RegisteredAt-SubmitStart;
#endif
            if (Approach && Caster) WalkCasters.Add(Patches.Num());
            Patches.Add(Patch);
        }
        BedStart=FPlatformTime::Seconds();
    };

    TSharedPtr<FPreparedWalk> Prepared;
    if (Approach) Prepared=MoveTemp(PendingWalk);
    int32 ReadyAtEntry=0;
    double LastCompleted=0.;
    if (Prepared)
    {
        // GetResult waits for this bed only. Register in planting order and
        // transfer the arrays exactly as in the immediate parallel path.
        for (auto& Job:Prepared->Jobs)
        {
            auto& Bed=Job.GetResult();
            if (Bed->Completed<=Start) ++ReadyAtEntry;
            LastCompleted=FMath::Max(LastCompleted,Bed->Completed);
            Finish(Bed->Layers,3600);
        }
    }
    else if (Approach) PlantWalk(Finish);
    else PlantCourt(Finish);
    if (Batch)
    {
        // Flush before validating, changing LOD or exposing the walk to play.
        // Include the entire flush in register_ms on both timing paths.
        const double FlushStart=FPlatformTime::Seconds();
        Batch->Process();
        const double Elapsed=FPlatformTime::Seconds()-FlushStart;
        Registration+=Elapsed;
#if !UE_BUILD_SHIPPING
        Flush=Elapsed;
#endif
    }
    const bool Valid=Registered(Patches,Expected);
    const double Total=FPlatformTime::Seconds()-Start;
    const TCHAR* ZoneName=Approach ? TEXT("walk") : TEXT("court");
    UE_LOG(LogTemp,Display,TEXT("JC_GARDEN_ZONE zone=%s batches=%d triangles=%d ready=%d build_ms=%.3f"),
        ZoneName,Patches.Num(),Triangles,int32(Valid),Total*1000.);
    UE_LOG(LogTemp,Display,TEXT("JC_GARDEN_COST zone=%s generate_ms=%.3f copy_ms=%.3f register_ms=%.3f other_ms=%.3f"),
        ZoneName,Generate*1000.,Copy*1000.,Registration*1000.,(Total-Generate-Copy-Registration)*1000.);
    if (Approach)
        UE_LOG(LogTemp,Display,TEXT("JC_YUYIN staged=%d casts=%d deferred=%d"),
            int(Preselect),InitialCasters,Deferred);
#if !UE_BUILD_SHIPPING
    if (Approach)
        UE_LOG(LogTemp,Display,TEXT("JC_HELIN batch=%d patches=%d deferred=%d setup_ms=%.3f submit_ms=%.3f flush_ms=%.3f"),
            int(Batch.IsSet()),Patches.Num(),Deferred,(Registration-Submit-Flush)*1000.,Submit*1000.,Flush*1000.);
#endif
    if (Prepared)
    {
        // Wall clock includes concurrent approach setup and time until the
        // first pose. None of these intervals should be added to build_ms.
        const double Lead=Start-Prepared->Started;
        UE_LOG(LogTemp,Display,TEXT("JC_LINTING_WALK jobs=%d ready_at_entry=%d lead_ms=%.3f workers_ms=%.3f wall_ms=%.3f"),
            WalkBeds,ReadyAtEntry,Lead*1000.,(LastCompleted-Prepared->Started)*1000.,(Lead+Total)*1000.);
    }
    UE_LOG(LogTemp,Display,TEXT("JC_QUANTING_ZONE zone=%s workers=%d material=%s"),
        ZoneName,int(MoveBuffers),*Pigments[0]->GetName());
    if (Approach)
    {
        if (Style.Luoxing)
            UE_LOG(LogTemp,Display,TEXT("JC_LUOXING leaves=%d bank=%d vertices=%d triangles=%d"),
                Drift,Stranded,DriftVertices,DriftFaces);
        if (Style.Yuanxing)
            UE_LOG(LogTemp,Display,TEXT("JC_YUANXING patch=%d full=%d reduced=%d"),FanPatch,FanFull,FanReduced);
        if (Style.Yuantai)
            UE_LOG(LogTemp,Display,TEXT("JC_YUANTAI pairs=%d full=%d reduced=%d"),
                ChannelPatches.Num()*3,ChannelFull,ChannelFarFaces);
        if (Style.Qutai)
            UE_LOG(LogTemp,Display,TEXT("JC_QUTAI beds=%d tufts=%d grains=%d triangles=%d"),
                ChannelBeds,ChannelTufts,ChannelGrains,ChannelFaces);
        if (Style.Yanjie)
            UE_LOG(LogTemp,Display,TEXT("JC_YANJIE pockets=12"));
        if (Style.Suifeng)
            UE_LOG(LogTemp,Display,TEXT("JC_SUIFENG grains=%d tufts=%d"),Grains,TuftBeds);
        if (Style.Jianshi)
            UE_LOG(LogTemp,Display,TEXT("JC_JIANSHI_BEDS active=1"));
        if (Style.Taihen)
            UE_LOG(LogTemp,Display,TEXT("JC_TAIHEN joints=%d"),JointBeds);
        if (Style.Yeju)
            UE_LOG(LogTemp,Display,TEXT("JC_YEJU stems=%d flowers=%d buds=%d"),Asters,Asters,Asters);
        if (Style.Puying)
            UE_LOG(LogTemp,Display,TEXT("JC_PUYING tufts=%d blades=%d sheaths=%d heads=%d"),
                Rushes,Rushes*11,Rushes*4,Heads);
        if (Style.Qiye)
            UE_LOG(LogTemp,Display,TEXT("JC_QIYE leaves=%d seams=%d"),Litter,Seams);
        if (Style.Qinglu)
            UE_LOG(LogTemp,Display,TEXT("JC_QINGLU beds=%d blades=%d batches=%d material=%s"),
                Fringes,Fans,GrassBatches,*GetNameSafe(Grass));
        if (Style.Taigen)
            UE_LOG(LogTemp,Display,TEXT("JC_TAIGEN trees=%d faces=%d invalid=%d"),int(FMath::CountBits(RootMask)),RootFaces,BadRoots);
        UE_LOG(LogTemp,Display,TEXT("JC_BAIYIN_GROVE material=%s"),*Pigments[1]->GetName());
        if (Style.Jianye) UE_LOG(LogTemp,Display,TEXT("JC_JIANYE active=1 beds=%d"),Canopies.Num());
        UE_LOG(LogTemp,Display,TEXT("JC_LINTING_BARK material=%s"),*Pigments[2]->GetName());
        if (Style.Toulin)
        {
            int32 Bound=0;
            for (int32 Index=Bark;Index<Patches.Num();Index+=LayerCount)
                if (SightBark && Patches[Index]->GetMaterial(0)==SightBark) ++Bound;
            UE_LOG(LogTemp,Display,TEXT("JC_TOULIN beds=%d base=%s"),Bound,
                *GetNameSafe(SightBark ? SightBark->Parent.Get() : nullptr));
        }
    }
#if !UE_BUILD_SHIPPING
    if (Valid && FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")))
    {
        if (Approach && Style.Qinglu)
        {
            int32 Invalid=0,Moving=0,Moss=0,DryVertices=0,Pinned=0,Corollas=0,SpikePins=0,SpikeVerts=0;
            if (Style.Luoxing)
            {
                const auto* Patch=Patches[Ground].Get();
                const auto& Vertices=Patches[Ground]->GetProcMeshSection(0)->ProcVertexBuffer;
                const int32 First=Vertices.Num()-DriftCount*DriftVerticesPerLeaf;
                int32 Bad=0,Contacts=0;
                if (First<0 || Drift!=DriftCount || DriftVertices!=DriftCount*DriftVerticesPerLeaf ||
                    DriftFaces!=DriftCount*DriftFacesPerLeaf || Patch->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) ++Bad;
                else for (int32 I=First;I<Vertices.Num();I+=DriftVerticesPerLeaf)
                {
                    double Low=10.;
                    for (int32 J=0;J<DriftVerticesPerLeaf;++J)
                    {
                        const auto& V=Vertices[I+J];
                        const FVector Q=Patch->GetComponentTransform().TransformPosition(V.Position);
                        // The paving top is 3600 cm. Keep clear of the channel cap and the central road.
                        if (Q.X<-27755. || Q.X>-26840. || Q.Y<-1880. || Q.Y>-1050. ||
                            Q.Z<=3600. || Q.Z>3603. || V.Normal.Z<=0. || V.UV0.X>=0. || V.UV1.X>1.) ++Bad;
                        if (J<5 && Q.Z>3600.09) ++Bad;
                        if (J>=6 && J%2==0) Low=FMath::Min(Low,Q.Z-3600.);
                    }
                    if (Low<=.10) ++Contacts; else ++Bad;
                }
                Invalid+=Bad;
                UE_LOG(LogTemp,Display,TEXT("JC_LUOXING_CHECK contacts=%d invalid=%d"),Contacts,Bad);
            }
            int32 PadVertices=0,PadHubs=0;
            auto VerifyGround=[&](const FProcMeshSection& Mesh)
            {
                const auto& V=Mesh.ProcVertexBuffer;
                if (Mesh.bEnableCollision || Mesh.ProcIndexBuffer.IsEmpty() || Mesh.ProcIndexBuffer.Num()%3)
                {
                    ++Invalid;
                    return;
                }
                for (const auto& Pt:V)
                {
                    if (Pt.UV1.X< -32.)
                    {
                        const FVector2D Offset(Pt.UV1.X+64.,Pt.UV1.Y);
                        ++PadVertices;
                        if (Offset.IsNearlyZero()) ++PadHubs;
                        if (Offset.ContainsNaN() || Offset.Size()>21.1 || Pt.UV0.X!=-1.) ++Invalid;
                    }
                    if (Pt.UV1.X>1.)
                    {
                        if (Pt.UV1.ContainsNaN() || Pt.UV1.Y<0. || Pt.UV1.Y>1.19) ++Invalid;
                        if (Pt.UV1.X>=32.)
                        {
                            ++SpikeVerts;
                            if (Pt.UV1.Y==0.) ++SpikePins;
                        }
                        else if (Pt.UV1.Y==0.) ++Pinned;
                        if (Pt.UV0.X==-4. && Pt.UV1.Y>0.) ++Corollas;
                    }
                    if (Pt.UV0.X>=0.) ++Moving;
                    if (Pt.UV0.X==-3.) ++Moss;
                    if (Pt.UV0.X<0. && Pt.UV0.X>-.95)
                    {
                        ++DryVertices;
                        if (Pt.UV0.X<-.901 || Pt.UV0.X>-.099 || Pt.UV0.Y<0. || Pt.UV0.Y>1.) ++Invalid;
                    }
                    const double U=Pt.UV0.X;
                    const bool Rush=Style.Puying && ((U>=2. && U<=3.) || (U>=4. && U<=5.) || (U>=6. && U<=7.));
                    if (Pt.Position.ContainsNaN() || Pt.UV0.ContainsNaN() || !Pt.Normal.IsNormalized() ||
                        !Pt.Tangent.TangentX.IsNormalized() ||
                        (U>=0. && ((!Rush && U>1.) || Pt.UV0.Y<0. || Pt.UV0.Y>1.))) ++Invalid;
                }
                for (int32 K=0;K<Mesh.ProcIndexBuffer.Num();K+=3)
                {
                    const auto* Ids=Mesh.ProcIndexBuffer.GetData()+K;
                    if (!V.IsValidIndex(Ids[0]) || !V.IsValidIndex(Ids[1]) || !V.IsValidIndex(Ids[2]))
                    {
                        ++Invalid;
                        continue;
                    }
                    const FVector A=V[Ids[0]].Position;
                    if (FVector::CrossProduct(V[Ids[1]].Position-A,V[Ids[2]].Position-A).SizeSquared()<1.e-12)
                        ++Invalid;
                }
            };
            for (int32 I=Ground;I<Patches.Num();I+=LayerCount)
                for (int32 J=0;J<Patches[I]->GetNumSections();++J)
                {
                    const int32 Pins=SpikePins,Verts=SpikeVerts;
                    VerifyGround(*Patches[I]->GetProcMeshSection(J));
                    if (J && (SpikePins-Pins!=20 || SpikeVerts-Verts!=936)) ++Invalid;
                }
            if (DryVertices!=Litter*17+Drift*(DriftVerticesPerLeaf-4) || Pinned!=6*Asters || Corollas!=910*Asters) ++Invalid;
            const int32 Copies=Style.Yuantai ? 2 : Style.Qutai ? 1 : 0;
            if (SpikePins!=(Style.Yanjie ? 50 : 0)+Copies*120 ||
                SpikeVerts!=(Style.Suifeng ? 3870 : Style.Yanjie ? 2160 : 0)+Copies*5616) ++Invalid;
            if (Style.Lianyao)
            {
                if (!PadFinish || PadHubs!=42 || PadVertices!=42*(1+73*8)) ++Invalid;
                UE_LOG(LogTemp,Display,TEXT("JC_LIANYAO_CHECK hubs=%d vertices=%d"),PadHubs,PadVertices);
            }
            if (Style.Yanjie)
                UE_LOG(LogTemp,Display,TEXT("JC_YANJIE_WIND pinned=%d vertices=%d"),SpikePins,SpikeVerts);
            if (Style.Yeju)
                UE_LOG(LogTemp,Display,TEXT("JC_YEJU_CHECK roots=%d petals=%d"),Pinned,Corollas);
            UE_LOG(LogTemp,Display,TEXT("JC_QINGLU_CHECK moving=%d moss=%d invalid=%d"),Moving,Moss,Invalid);
        }
        if (Approach && Style.Linting)
        {
            int32 Evergreen=0,Golden=0,Invalid=0;
            for (int32 I=Sprays;I<Patches.Num();I+=LayerCount)
            {
                const auto& Mesh=*Patches[I]->GetProcMeshSection(0);
                const auto& Vertices=Mesh.ProcVertexBuffer;
                int32 Indices=0;
                for (int32 K=0;K<Vertices.Num();)
                {
                    const uint8 Alpha=Vertices[K].Color.A;
                    const bool Arched=Style.Qiuzhi || (Alpha==255 && Style.Cuiyu);
                    const int32 Rows=Arched ? 3 : 2;
                    const int32 Count=3*Rows;
                    if (K+Count>Vertices.Num()) { ++Invalid; break; }
                    if (Alpha==255) ++Evergreen;
                    else if (!Alpha) ++Golden;
                    else ++Invalid;
                    for (int32 J=0;J<Count;++J)
                    {
                        const auto& V=Vertices[K+J];
                        if (V.Color.A!=Alpha || V.Position.ContainsNaN() || !V.Normal.IsNormalized() ||
                            !V.Tangent.TangentX.IsNormalized() ||
                            V.UV0!=FVector2D(Style.Jianye ? FBatch::InsetU(J,Alpha==255) : .5*(J%3),
                                1.-double(J/3)/(Rows-1))) ++Invalid;
                    }
                    if (Arched)
                    {
                        const FVector Centre=Vertices[K+4].Position;
                        const FVector Mid=(Vertices[K+1].Position+Vertices[K+7].Position)*.5;
                        if ((Centre-Mid).SizeSquared()<.01) ++Invalid;
                    }
                    const int32 Until=Indices+12*(Rows-1);
                    if (Until>Mesh.ProcIndexBuffer.Num()) { ++Invalid; break; }
                    for (;Indices<Until;Indices+=3)
                    {
                        const auto* Id=Mesh.ProcIndexBuffer.GetData()+Indices;
                        if (Id[0]<K || Id[0]>=K+Count || Id[1]<K || Id[1]>=K+Count || Id[2]<K || Id[2]>=K+Count)
                        {
                            ++Invalid;
                            continue;
                        }
                        const FVector A=Vertices[Id[0]].Position;
                        if (FVector::CrossProduct(Vertices[Id[1]].Position-A,Vertices[Id[2]].Position-A).SizeSquared()<1.e-12)
                            ++Invalid;
                    }
                    K+=Count;
                }
                if (Indices!=Mesh.ProcIndexBuffer.Num()) ++Invalid;
            }
            if (Style.Helin)
            {
                // The two junipers start their respective beds. Inspect the
                // installed near meshes after vertex buffer transfer.
                auto CheckTips=[&](int32 Slot)
                {
                    const auto& V=Patches[Slot*LayerCount+Sprays]->GetProcMeshSection(0)->ProcVertexBuffer;
                    constexpr int32 Spurs=14*5*4, Group=6*9;
                    int32 Roots=0,Bad=0;
                    if (V.Num()<Spurs*Group) ++Bad;
                    else for (int32 K=0;K<Spurs*Group;K+=Group)
                    {
                        int32 Unique=0;
                        for (int32 I=K;I<K+Group;I+=9)
                        {
                            const auto& Root=V[I+1];
                            if (Root.Color.A!=255 || Root.UV0!=FVector2D(.5,1.)) ++Bad;
                            bool Found=false;
                            for (int32 J=K;J<I;J+=9)
                                Found|=FVector::DistSquared(Root.Position,V[J+1].Position)<.01;
                            if (!Found) ++Unique;
                        }
                        if (Unique!=(Style.Baiyu ? 6 : 2)) ++Bad;
                        Roots+=Unique;
                    }
                    UE_LOG(LogTemp,Display,TEXT("JC_%s split=%d spurs=%d roots=%d invalid=%d"),
                        Slot==6 ? TEXT("BAIYU") : TEXT("QUANBAI_TIPS"),int(Style.Baiyu),Spurs,Roots,Bad);
                };
                CheckTips(6);
                if (Style.Quanbai)
                {
                    CheckTips(9);
                    const bool Bound=SightLeaves && Patches[6*LayerCount+Sprays]->GetMaterial(0)==SightLeaves &&
                        Patches[9*LayerCount+Sprays]->GetMaterial(0)==SightLeaves;
                    UE_LOG(LogTemp,Display,TEXT("JC_QUANBAI_SIGHT bound=%d"),int(Bound));
                }
            }
            if (Style.Shuying)
            {
                int32 Bad=0,Faces=0;
                for (int32 I=Bark;I<Patches.Num();I+=LayerCount)
                {
                    const auto& Mesh=*Patches[I]->GetProcMeshSection(0);
                    const auto& V=Mesh.ProcVertexBuffer;
                    for (const auto& Pt:V)
                        if (!Pt.Normal.IsNormalized() || Pt.Position.ContainsNaN() ||
                            Pt.Tangent.TangentX.ContainsNaN() || Pt.UV0.ContainsNaN()) ++Bad;
                    for (int32 K=0;K<Mesh.ProcIndexBuffer.Num();K+=3)
                    {
                        const auto* Id=Mesh.ProcIndexBuffer.GetData()+K;
                        const FVector A=V[Id[0]].Position;
                        if (FVector::CrossProduct(V[Id[1]].Position-A,V[Id[2]].Position-A).SizeSquared()<1.e-12) ++Bad;
                        ++Faces;
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("JC_SHUYING bark=%d invalid=%d"),Faces,Bad);
            }
            UE_LOG(LogTemp,Display,TEXT("JC_LINTING_CROWN evergreen=%d gold=%d invalid=%d"),Evergreen,Golden,Invalid);
            if (Style.Jianye)
                UE_LOG(LogTemp,Display,TEXT("JC_JIANYE clipped=%d invalid=%d"),2*(Evergreen+Golden),Invalid);
        }
        if (Style.Hanfang)
        {
            // Inspect the installed meshes, including the serial fallback.
            // Grove alternates with ground in the court. Walk beds also own trees.
            int32 PetalFaces=0,LeafFaces=0,Invalid=0;
            for (int32 I=Grove; I<Patches.Num(); I+=Approach ? LayerCount : 2)
            {
                const auto& Section=*Patches[I]->GetProcMeshSection(0);
                const auto& V=Section.ProcVertexBuffer;
                const auto& Faces=Section.ProcIndexBuffer;
                for (int32 K=0;K<Faces.Num();K+=3)
                {
                    const auto& A=V[Faces[K]];
                    const bool Flower=A.UV0.X==-4.;
                    if (!Flower && A.UV0.X<0.) continue;
                    if (Flower) ++PetalFaces;
                    else ++LeafFaces;
                    const FVector B=V[Faces[K+1]].Position,C=V[Faces[K+2]].Position;
                    if (FVector::CrossProduct(B-A.Position,C-A.Position).SizeSquared()<1.e-12) ++Invalid;
                    for (int32 J=0;J<3;++J)
                    {
                        const auto& Pt=V[Faces[K+J]];
                        const auto UV=Pt.UV0;
                        if (Pt.Position.ContainsNaN() || !Pt.Normal.IsNormalized() ||
                            !Pt.Tangent.TangentX.IsNormalized() || UV.ContainsNaN() ||
                            (Flower ? UV!=FVector2D(-4.,-4.) : UV.X<0. || UV.X>1. || UV.Y<0. || UV.Y>1.))
                            ++Invalid;
                    }
                }
            }
            if (Approach && FanPatch!=INDEX_NONE)
            {
                auto* Patch=Patches[FanPatch].Get();
                const auto& Near=Patch->GetProcMeshSection(1)->ProcVertexBuffer;
                const auto& Far=Patch->GetProcMeshSection(2)->ProcVertexBuffer;
                int32 Bad=0;
                if (Near.Num()!=8400*15 || Far.Num()!=8400*6) ++Bad;
                else for (int32 I=0;I<8400;++I)
                {
                    int32 J=0;
                    for (int32 K:{0,2,4,7,10,12})
                    {
                        const auto& A=Near[I*15+K];
                        const auto& B=Far[I*6+J++];
                        if (A.Position!=B.Position || A.UV0!=B.UV0 || A.Color!=B.Color || A.Normal!=B.Normal ||
                            (K==0 && B.UV0.Y!=1.)) ++Bad;
                    }
                }
                for (int32 Level:{1,2})
                {
                    const auto& Part=*Patch->GetProcMeshSection(Level);
                    const auto& V=Part.ProcVertexBuffer;
                    const auto& Id=Part.ProcIndexBuffer;
                    if (Part.bEnableCollision || Id.Num()!=(Level==1 ? 36 : 12)*8400) ++Bad;
                    for (const auto& Pt:V)
                        if (Pt.Position.ContainsNaN() || !Pt.Normal.IsNormalized() ||
                            !Pt.Tangent.TangentX.IsNormalized() || Pt.UV0.ContainsNaN()) ++Bad;
                    for (int32 J=0;J+2<Id.Num();J+=3)
                    {
                        const auto* T=Id.GetData()+J;
                        if (!V.IsValidIndex(T[0]) || !V.IsValidIndex(T[1]) || !V.IsValidIndex(T[2]) ||
                            FVector::CrossProduct(V[T[1]].Position-V[T[0]].Position,
                                V[T[2]].Position-V[T[0]].Position).SizeSquared()<1.e-12) ++Bad;
                    }
                }
                LeafFaces+=FanFull;
                Invalid+=Bad;
                UE_LOG(LogTemp,Display,TEXT("JC_YUANXING_CHECK near=%d far=%d invalid=%d"),Near.Num(),Far.Num(),Bad);
            }
            UE_LOG(LogTemp,Display,TEXT("JC_HANFANG_CHECK zone=%s floral=%d foliage=%d invalid=%d"),
                ZoneName,PetalFaces,LeafFaces,Invalid);
        }
        if (Approach && Style.Yuancui)
        {
            int32 Invalid=0,Vertices=0,Faces=0,Full=0;
            uint32 Hash=0;
            int64 Bytes=0;
            for (const int32 I:Canopies)
            {
                const auto& Near=*Patches[I]->GetProcMeshSection(0);
                const auto& Far=*Patches[I]->GetProcMeshSection(1);
                const auto& V=Far.ProcVertexBuffer;
                const auto& Id=Far.ProcIndexBuffer;
                if (Far.bEnableCollision || Far.bSectionVisible || V.Num()%6 || Id.Num()!=2*V.Num()) ++Invalid;
                Bytes+=V.GetAllocatedSize()+Id.GetAllocatedSize();
                Vertices+=V.Num();
                Faces+=Id.Num()/3;
                Full+=Near.ProcIndexBuffer.Num()/3;
                Hash=FCrc::MemCrc32(Id.GetData(),Id.Num()*sizeof(int32),Hash);
                int32 K=0;
                for (int32 J=0;J+5<V.Num();J+=6)
                {
                    const int32 Count=(Style.Qiuzhi || V[J].Color.A==255) ? 9 : 6;
                    if (K+Count>Near.ProcVertexBuffer.Num() ||
                        V[J+1].Position!=Near.ProcVertexBuffer[K+1].Position ||
                        V[J+4].Position!=Near.ProcVertexBuffer[K+Count-2].Position) ++Invalid;
                    K+=Count;
                    for (int32 U=0;U<6;++U)
                    {
                        const auto& Pt=V[J+U];
                        if (Pt.Position.ContainsNaN() || Pt.UV0!=FVector2D(.5*(U%3),U<3 ? 1. : 0.) ||
                            !Pt.Normal.IsNormalized() || Pt.Color.A!=V[J].Color.A) ++Invalid;
                        Hash=FCrc::MemCrc32(&Pt.Position,sizeof(Pt.Position),Hash);
                    }
                    for (int32 U=J*2;U<J*2+12 && U+2<Id.Num();U+=3)
                    {
                        const auto* T=Id.GetData()+U;
                        if (T[0]<J || T[0]>=J+6 || T[1]<J || T[1]>=J+6 || T[2]<J || T[2]>=J+6 ||
                            FVector::CrossProduct(V[T[1]].Position-V[T[0]].Position,
                                                  V[T[2]].Position-V[T[0]].Position).SizeSquared()<1.e-12) ++Invalid;
                    }
                }
                if (K!=Near.ProcVertexBuffer.Num()) ++Invalid;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_YUANCUI_CHECK beds=%d verts=%d far=%d near=%d bytes=%lld hash=%08x invalid=%d"),
                Canopies.Num(),Vertices,Faces,Full,Bytes,Hash,Invalid);
        }
        // Outside the timed section. Compare component-local geometry and
        // placement without hashing platform-specific struct padding.
        for (int32 I=0;I<Patches.Num();++I)
        {
            const auto& Sect=*Patches[I]->GetProcMeshSection(0);
            uint32 Hash=FCrc::MemCrc32(Sect.ProcIndexBuffer.GetData(),Sect.ProcIndexBuffer.Num()*sizeof(int32));
            for (const auto& V:Sect.ProcVertexBuffer)
            {
                Hash=FCrc::MemCrc32(&V.Position,sizeof(V.Position),Hash);
                Hash=FCrc::MemCrc32(&V.Normal,sizeof(V.Normal),Hash);
                Hash=FCrc::MemCrc32(&V.Tangent.TangentX,sizeof(V.Tangent.TangentX),Hash);
                Hash=FCrc::MemCrc32(&V.Color,sizeof(V.Color),Hash);
                const auto UV=V.UV0.X<0 ? FVector2D(-1.,-1.) : V.UV0;
                Hash=FCrc::MemCrc32(&UV,sizeof(UV),Hash);
            }
            UE_LOG(LogTemp,Display,TEXT("JC_BED_CHECK %s %d verts=%d indices=%d hash=%08x centre=%s radius=%.4f collision=%d"),
                ZoneName,I,Sect.ProcVertexBuffer.Num(),Sect.ProcIndexBuffer.Num(),Hash,
                *Patches[I]->Bounds.Origin.ToString(),Patches[I]->Bounds.SphereRadius,int(Sect.bEnableCollision));
        }
    }
#endif
    return Valid;
}

namespace JinCiGarden
{
    // Preserve the original seed, side and submission order of all ten beds.
    // The first six are paired by bank. The last four are in the two courts.
    void PlantBed(int32 Slot,FLayers& Scratch)
    {
        const double S=(Slot<3 || Slot==6) ? -1. : 1.;
        const int32 BankId=S>0 ? 10 : 0;
        if (Slot==0 || Slot==3)
        {
            FBed Gate(Scratch,S>0 ? 1121 : 1122);
            const bool Guard=Variant().Menbai;
            if (Guard && S<0) Gate.Tree<true>({-30870,S*1530,0},394,true,false,false,true,true);
            else Gate.Tree({-30870,S*1530,0},S>0 ? 635 : 394,S<0,false,false,false,Guard);
            if (Guard && S>0) Gate.Tree<true>({-27234,S*1490,0},406,true,false,false,true,true);
            else Gate.Tree({-27234,S*1490,0},S>0 ? 406 : 660,S>0,false,S<0 && Variant().Shuxing,false,Guard);
            Scratch[Grove].FinishFans();
            Gate.Island({-29990,S*1420,0},1.19,true);
            // The paired root beds here and below follow ARiverNotes::Build.
            // Offset one skirt away from the second cut and its sloping lip.
            Gate.CypressIsland(BankId+0,{-28730+S*91,S*1710,0},1.22,false);
            Gate.Island({-28340,S*1030,0},.81);
            Gate.CypressIsland(BankId+1,{S>0 ? -26033. : -26067.,S*1855,0},S>0 ? 1.25 : .89,false);
            Gate.Island({-25330,S*1370,0},.97,true);
            if (Variant().Qupan) Gate.CanalSkirt({-25330,S*1370,0},S,true);
            Gate.Seam({-30970,511*S,0},{-29860,511*S,0},7,17);
            Gate.Seam({-29000,511*S,0},{-28450,511*S,0},5,16);
            for (double X:{-27900.,-26400.,-24900.})
            {
                FBatch Reduced;
                auto& Batch=Scratch[Ground];
                if (Variant().Yuantai)
                {
                    Swap(Batch.Section,Batch.DetailMeshes.AddDefaulted_GetRef());
                    Gate.ReducedBank=&Reduced;
                }
                for (double D:{-1.,1.})
                    Gate.Seam({X+148*D,S*922,0},{X+148*D,S*2020,0},8,21,false,Variant().Qutai ? D : 0.);
                if (Gate.ReducedBank)
                {
                    Swap(Batch.Section,Batch.DetailMeshes.Last());
                    Batch.DetailMeshes.Add(MoveTemp(Reduced.Section));
                    Gate.ReducedBank=nullptr;
                }
            }
            if (Variant().Jianshi) Gate.GateShade(S);
            else
            {
                Gate.Verge({-29515,S*797,0},{0,1,0},356,S>0 ? 46 : 59);
                Gate.Verge({-29644,S*960,0},{0,1,0},183,S>0 ? 39 : 33);
            }
            // Keep the new vertices together at the end for the registered mesh check.
            if (Slot==0 && Variant().Luoxing) Gate.GinkgoDrift({-27234,-1490,0});
        }
        else if (Slot==1 || Slot==4)
        {
            FBed Stage(Scratch,S>0 ? 3171 : 3172);
            Stage.Pond(-22600,S*1020,2780,610);
            Stage.CypressIsland(BankId+2,{-23530+S*91,S*1628,0},1.18,false);
            Stage.CypressIsland(BankId+3,{-21495+S*91,S*1792,0},1.18,true);
            Stage.Island({-24452,S*1220,0},1.26);
            if (Variant().Qupan) Stage.CanalSkirt({-24452,S*1220,0},S,false);
            Stage.Tree({-20410,S*1570,0},S>0 ? 666 : 476,S<0);
            Stage.Island({-19950,S*1287,0},.92,true);
            Stage.Island({-19490,S*1620,0},.88);
            if (Variant().Taiyin)
            {
#if !UE_BUILD_SHIPPING
                int32 Start[LayerCount];
                for (int32 I=0;I<LayerCount;++I) Start[I]=Scratch[I].Section.ProcVertexBuffer.Num();
#endif
                // A staggered high and low shoulder between the plinth and lantern.
                Stage.Island({-18020+42*S,S*(1100-42*S),0},1.15,false,false,false,S);
                Stage.Island({-17662-28*S,S*(885+23*S),0},.95,true,false,false,S);
#if !UE_BUILD_SHIPPING
                if (Variant().Shuyuan)
                    UE_LOG(LogTemp,Display,TEXT("JC_SHUYUAN side=%.0f grains=%d"),S,Scratch[Ground].StageGrains);
                FBox Bounds(ForceInit);
                double Light=1.e6;
                for (int32 I=0;I<LayerCount;++I)
                {
                    const auto& Points=Scratch[I].Section.ProcVertexBuffer;
                    for (int32 J=Start[I];J<Points.Num();++J)
                    {
                        const auto& P=Points[J].Position;
                        Bounds+=P;
                        Light=FMath::Min(Light,FVector::Dist2D(P,FVector(-17350,S*603,0)));
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("JC_TAIYIN_BED side=%.0f inside=%.1f lamp=%.1f span=%.1f height=%.1f"),
                    S,FMath::Min(FMath::Abs(Bounds.Min.Y),FMath::Abs(Bounds.Max.Y)),Light,Bounds.GetSize().X,Bounds.GetSize().Z);
#endif
            }
            else
            {
                Stage.Island({-18020,S*1635,0},1.15);
                Stage.Island({-17710,S*860,0},.95,true);
            }
            if (!Variant().Suifeng) Stage.Seam({-20116,546*S,0},{-19684,546*S,0},5,17);
            if (Variant().Yanjie) Stage.ApronMargin(S);
            Stage.Seam({-24030,S*676,0},{-21172,S*676,0},14,18);
            Stage.Seam({-24050,S*1367,0},{-21150,S*1367,0},18,24);
            // Behind the reversed characters and away from the lectern at Y=550.
            Stage.Verge({-19026,S*1065,0},{0,1,0},538,S>0 ? 62 : 51);
            Stage.Verge({-19325,S*1304,0},{0,1,0},220,S>0 ? 46 : 64);
            if (Variant().Baiwan) Stage.CypressBays(S);
        }
        else if (Slot==2 || Slot==5)
        {
            FBed Lane(Scratch,S>0 ? 8233 : 8234);
            Lane.Pond(-12650,S*1110,4410,845);
            Lane.CypressIsland(BankId+4,{-14660+91*S,1920*S,0},1.15,true);
            Lane.CypressIsland(BankId+5,{-11030+91*S,1835*S,0},1.12,false);
            Lane.Tree({-12790,2010*S,0},379,true);
            Lane.Island({-9890,S*1020,0},.96);
            Lane.Island({-15090,S*960,0},.92);
            Lane.Island({-8610,S*1720,0},1.26);
            Lane.Tree({-7730,S*1520,0},S>0 ? 436 : 610,S>0);
            Lane.Seam({-14788,S*649,0},{-10530,S*649,0},18,19);
            Lane.Seam({-14788,S*1580,0},{-10530,S*1580,0},18,21);
            Lane.Seam({-8750,S*511,0},{-7120,S*511,0},9,17);
            if (Variant().Tinglu) Lane.EastUnderstory(S);
            if (Variant().Shicong) Lane.GateIslands(S);
            if (Variant().Chijiao) Lane.PondEnd(S);
            if (Variant().Tingjing) Lane.LaneRushes(S);
            if (Variant().Xianchu) Lane.WindowFerns(S);
        }
        else if (Slot==6 || Slot==7)
        {
            FBed Yard(Scratch,S>0 ? 4793 : 4812);
            const bool North=S>0;
            Yard.Pond(-12650,S*(North ? 3970 : 4000),North ? 3610 : 3810,North ? 1570 : 1460);
            Yard.CypressIsland(BankId+6,{-15160+S*91,S*3700,0},1.36,true);
            Yard.CypressIsland(BankId+7,{-10210+S*91,S*3700,0},1.22,false);
            // The two crowns share one draw batch across the entire pond.
            // Capture separate bounds before centring or reducing the mesh.
            int32 FirstBranch=Scratch[Bark].Section.ProcVertexBuffer.Num();
            int32 FirstSpray=Scratch[Sprays].Section.ProcVertexBuffer.Num();
            auto MeasureCrown=[&]()
            {
                if (!North || !Variant().Rangbai) return;
                FBox Box(ForceInit);
                for (ELayer Id:{Bark,Sprays})
                {
                    const auto& Points=Scratch[Id].Section.ProcVertexBuffer;
                    int32& First=Id==Bark ? FirstBranch : FirstSpray;
                    for (;First<Points.Num();++First) Box+=Points[First].Position;
                }
                // Cover the sight mask at the shoulders, wind and the extra
                // reach just past the player. The shader handles exact edges.
                if (Box.IsValid) Scratch[Bark].SightBounds.Add(Box.ExpandBy(110.));
            };
            if (!North && Variant().Baimai)
                Yard.Tree<true>({-15058,S*4740,0},405,true,true,false,true);
            else
                Yard.Tree({-15058,S*4740,0},North ? 706 : 405,!North,North ? Variant().Xingshao : Variant().Baishao,
                          false,!North && Variant().Baiyu,North && Variant().Tingbai);
            MeasureCrown();
            if (North && Variant().Tingbai)
                Yard.Tree<true>({-9945,4650,0},402,true,false,false,true);
            else if (!North && Variant().Xingwan) Yard.SouthAutumn({-9945,-4650,0},640);
            else Yard.Tree({-9945,S*4650,0},North ? 402 : 640,North);
            MeasureCrown();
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
            if (North && Variant().Anpu) Yard.WaterFringe({-12650,3970,0});
        }
        else if (Slot==8)
        {
            FBed Lookout(Scratch,7126);
            Lookout.Tree({-16834,7250,0},642,false);
            Lookout.Tree({-8470,7200,0},510,true);
            Lookout.Tree({-11390,8050,0},358,true);
            Lookout.CypressIsland(18,{-15086,6865,0},1.04,true);
            Lookout.CypressIsland(19,{-10109,6832,0},1.21,false);
            Lookout.Island({-15649,6680,0},1.13);
            Lookout.Island({-9600,7260,0},1.35,true);
            Lookout.Island({-14360,7900,0},1.56);
            Lookout.Island({-12430,7890,0},1.45,true);
            Lookout.Island({-10360,7900,0},1.32);
            if (Variant().Jiebai) Lookout.StairBoughs();
            Lookout.Island({-16527,6515,0},.94,true);
            Lookout.Island({-15742,6370,0},.67);
            for (double X:{-14414.,-13791.,-13120.,-12278.,-11643.,-10911.})
                Lookout.Island({X,6022,0},.64,X< -12500);
            Lookout.Seam({-14800,6108,0},{-10550,6108,0},34,29);
            Lookout.Seam({-14800,7561,0},{-10550,7561,0},31,31);
            Lookout.Seam({-13728,6193,222},{-11572,6193,222},14,14);
            for (const double X:{-14520.,-14290.,-13720.,-12950.,-12760.,-11900.,-11600.,-10810.})
            {
                Lookout.Shrub({X,6046,0},56.+18.*FMath::Sin(X),Lookout.Qingbo && (X< -14000. || X> -11950.));
                Lookout.Fern({X+68.,6008,0},49.);
            }
            Lookout.Verge({-14540,6103,0},{-1,0,0},412,46);
            Lookout.Verge({-11430,6045,0},{-1,0,0},318,38);
        }
        else
        {
            FBed Springs(Scratch,1327);
            for (int32 J=-1;J<=1;++J)
            {
                const double X=-12650.+J*1570.;
                Springs.Pond(X,-6940,1460,1840);
                Springs.Seam({X-704,-5984,0},{X+697,-5984,0},9,16);
                for (double T:{-1.,1.})
                    Springs.Island({X+T*511,-8105,0},1.13,T>0);
            }
            // Reuse the entrance juniper's tapered limbs and six independent
            // sprays. Keep the pond's existing understory and planting sequence.
            if (Variant().Quanbai) Springs.Tree<true>({-16692,-7250,0},405,true,false,false,true);
            else Springs.Tree({-16692,-7250,0},405,true);
            if (Variant().Xingwan) Springs.SouthAutumn({-8520,-7120,0},650);
            else Springs.Tree({-8520,-7120,0},650,false);
            // Bias the planting away from the pool edges, especially the last
            // cypress whose roots are less than a metre from the water.
            Springs.CypressIsland(8,{-15219,-6865,0},1.14,false);
            Springs.CypressIsland(9,{-10144,-6832,0},.89,true);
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
#if !UE_BUILD_SHIPPING
                const int32 FirstReed=Scratch[Ground].Section.ProcIndexBuffer.Num();
#endif
                for (int32 K=0;K<12;++K)
                {
                    const double T=K/11.;
                    const FVector At(X+Side*(612.-T*396.),-6110.+37.*FMath::Sin(K*2.4),0);
                    const double Height=44.+63.*FMath::Sin(T*3.14);
                    if (Variant().Puwen) Springs.Tuft<true>(At,Height,true);
                    else Springs.Tuft(At,Height,true);
                }
#if !UE_BUILD_SHIPPING
                if (Variant().Puwen && !Variant().Parallel && FParse::Param(FCommandLine::Get(),TEXT("JinCiPujingBake")))
                    Springs.SaveGaugeStand(X,Side,FirstReed);
#endif
                for (const auto& Site:SouthRafts) Springs.GaugePads(X,Side,Site);
            }
            Springs.Shrub({-15362,-6990,0},137,true);
            Springs.Shrub({-15458,-6790,0},95,false);
            Springs.Fern({-15254,-6774,0},84);
            Springs.Verge({-15158,-6100,0},{1,0,0},264,55);
            Springs.Verge({-12942,-5963,0},{1,0,0},297,37);
            if (Variant().Chixi) Springs.GaugeJoints();
            if (Variant().Tingyu) Springs.ArchShallows();
        }

    }

    void PlantWalk(FFinish Finish)
    {
        if (!Variant().Parallel)
        {
            FLayers Scratch;
            Scratch[Ground].Reserve(56600,170400);
            Scratch[Grove].Reserve(40100,121600);
            Scratch[Sprays].Reserve(Variant().Cuiyu ? 30240 : 11000,Variant().Cuiyu ? 80640 : 25200);
            Scratch[Bark].Reserve(4900,12000);
            for (int32 Slot=0;Slot<WalkBeds;++Slot)
            {
                PlantBed(Slot,Scratch);
                Finish(Scratch,3600);
            }
            return;
        }

        // A task owns just one set of CPU arrays, never an actor or component.
        // Register ready beds while the remaining workers are still planting.
        FLayers Beds[WalkBeds];
        UE::Tasks::FTask Jobs[WalkBeds];
        for (int32 Slot=0;Slot<WalkBeds;++Slot)
        {
            Jobs[Slot]=UE::Tasks::Launch(UE_SOURCE_LOCATION,[&Beds,Slot]()
            {
                auto& Bed=Beds[Slot];
                PlantBed(Slot,Bed);
                for (auto& Batch:Bed) Batch.Centre();
                Bed[Sprays].PrepareCanopy();
            });
        }
        for (int32 Slot=0;Slot<WalkBeds;++Slot)
        {
            Jobs[Slot].Wait();
            Finish(Beds[Slot],3600);
        }
    }
}

#if WITH_EDITOR
void AGardenLife::PrepareGateMaterials(const UStaticMesh* Cypress,bool Menu)
{
    // Direct entry can display the same trees before a menu has ever opened.
    if (!Initialized || !Cypress || !FApp::CanEverRender() || GIsEditor ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiOldCuise"))) return;
    const bool Chuye=!FParse::Param(FCommandLine::Get(),TEXT("JinCiOldChuye"));
    if (!Menu && !Chuye) return;
    const double Start=FPlatformTime::Seconds();
    int32 Queued=0;
    auto Request=[&](UMaterialInterface* Mat)
    {
        if (Mat && !Mat->IsComplete() && !Mat->IsCompiling())
        {
            Mat->CacheShaders(EMaterialShaderPrecompileMode::Background);
            ++Queued;
        }
    };
    for (const auto& Slot:Cypress->GetStaticMaterials()) Request(Slot.MaterialInterface.Get());
    // Retain the previous three-slot probe for direct comparisons.
    Request(Pigments[1].Get());
    UE_LOG(LogTemp,Display,TEXT("JC_CUISE slots=%d canopy=%s queued=%d submit_ms=%.3f"),
        Cypress->GetStaticMaterials().Num(),*Pigments[1]->GetName(),Queued,(FPlatformTime::Seconds()-Start)*1000.);
    if (!Chuye) return;
    // Individual ginkgo fans are Grove sections (leaf finish), separate
    // from the Sprays canopy. Bark and grass share the first walking view.
    const double Extra=FPlatformTime::Seconds();
    Queued=0;
    Request(Pigments[0].Get());
    Request(Pigments[2].Get());
    auto* Grass=WalkGrass();
    Request(Grass);
    UE_LOG(LogTemp,Display,TEXT("JC_CHUYE menu=%d fans=%s bark=%s grass=%s queued=%d submit_ms=%.3f"),
        int(Menu),*Pigments[0]->GetName(),*Pigments[2]->GetName(),*GetNameSafe(Grass),Queued,
        (FPlatformTime::Seconds()-Extra)*1000.);
    // The south pond bed is initially hidden. Request its distinct pad
    // material alongside the gate grass, before a walk can wake its proxy.
    if (JinCiGarden::Variant().Shuyuan)
    {
        auto* Pads=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Pujing/M_LianyaoLeaf.M_LianyaoLeaf"));
        const int Before=Queued;
        Request(Pads);
        UE_LOG(LogTemp,Display,TEXT("JC_SHUYUAN_WARM pads=%s queued=%d"),*GetNameSafe(Pads),Queued-Before);
    }
}
#endif

void AGardenLife::PrepareWalk()
{
    using namespace JinCiGarden;
    const auto& Style=Variant();
    if (!Initialized || WalkRequested || PendingWalk || !Style.Linting || !Style.Parallel) return;
    PendingWalk=MakeShared<FPreparedWalk>();
    for (int32 Slot=0;Slot<WalkBeds;++Slot)
    {
        // Each task owns its result. Dropping the handles on a failed entry
        // leaves no actor, stack storage or component accessible to a worker.
        PendingWalk->Jobs[Slot]=UE::Tasks::Launch(UE_SOURCE_LOCATION,[Slot]()
        {
            // Capacity hints for the ten fixed planting bands, never limits.
            struct FCapacity { int32 Blades, Shrubs, Trees; };
            static constexpr FCapacity Capacities[]={
                {40000,21000,2}, {42000,16000,1}, {36000,20000,2},
                {40000,21000,2}, {41000,23000,1}, {35000,13000,2},
                {52000,32000,3}, {53000,32000,3}, {70000,59000,3}, {80000,41000,2}
            };
            static_assert(UE_ARRAY_COUNT(Capacities)==WalkBeds);
            const auto& Size=Capacities[Slot];
            auto Bed=MakeUnique<FWalkResult>();
            auto& Layers=Bed->Layers;
            const int32 ExtraGround=(Slot==0 || Slot==3) && Variant().Jianshi ? (Variant().Taihen ? 20000 : 16000) : 0;
            const int32 Budget=Size.Blades+ExtraGround+(Variant().Qinglu ? 1850*(2+Size.Trees) : 0);
            const int32 Groups=Slot==7 && Variant().Anpu ? UE_ARRAY_COUNT(NorthBank) : 0;
            const int32 Pads=Variant().Lianmai ? Groups*3 : 0;
            const int32 Feet=Variant().Puji ? Groups*4 : 0;
            const int32 Spikes=Groups && Variant().Pusui ? 9 : 0;
            const int32 Leaves=Slot==0 && Variant().Luoxing ? DriftCount : 0;
            // Each of the two banks has 66 tufts and 48 groups of 12 short leaves.
            const bool Reeds=(Slot==0 || Slot==3) && Variant().Qucao;
            const int32 TuftRows=Variant().Yeshao ? BankTuftRows : 11*12+6*10;
            const int32 ShortRows=Variant().Yeshao ? BankShort : 6;
            const int32 ExtraRows=Reeds ? 66*(TuftRows-72)+48*12*(ShortRows-4) : 0;
            const int32 ExtraTips=Reeds ? 66*6*2 : 0;
            const bool Bays=((Slot==1 || Slot==4) && Variant().Baiwan) ||
                ((Slot==2 || Slot==5) && Variant().Tinglu);
            const bool Islands=(Slot==2 || Slot==5) && Variant().Shicong;
            Layers[Ground].Reserve(Budget+(Islands ? 5800 : 0)+(Bays ? 8000 : 0)+ExtraRows*3+ExtraTips+1641*Groups+252*Pads+130*Feet+145*Spikes+Leaves*DriftVerticesPerLeaf,
                3*Budget+(Islands ? 20500 : 0)+(Bays ? 28000 : 0)+ExtraRows*12+7008*Groups+1404*Pads+540*Feet+696*Spikes+3*Leaves*DriftFacesPerLeaf);
            const int32 Shrubs=Variant().Hanfang ? Size.Shrubs*4/3 : Size.Shrubs;
            const bool SouthFan=(Slot==6 || Slot==9) && Variant().Xingwan;
            const int32 NewSpurs=(Slot==7 && Variant().Xingshao) || (Slot==0 && Variant().Shuxing) || SouthFan ? 280 : 0;
            const int32 Shoots=Slot==0 && Variant().Xingye ? 840 : 0;
            const int32 InlineShoots=Variant().Yuanxing ? 0 : Shoots;
            Layers[Grove].Reserve(Shrubs+(Islands ? 12600 : 0)+(Bays ? 14000 : 0)+NewSpurs*68+183*Feet+InlineShoots*150,
                3*Shrubs+(Islands ? 47700 : 0)+(Bays ? 46000 : 0)+NewSpurs*168+972*Feet+InlineShoots*360);
            const bool Curved=Variant().Cuiyu;
            const bool Steps=Slot==8 && Variant().Jiebai;
            const bool SpringPine=(Slot==9 && Variant().Quanbai) || (Slot==7 && Variant().Tingbai);
            const bool GatePine=(Slot==0 || Slot==3) && Variant().Menbai;
            const int32 ExtraFans=Steps ? 840 : (SpringPine || GatePine || (Slot==6 && Variant().Baishao)) ? 560 : 0;
            Layers[Sprays].Reserve((Curved ? 10080 : 5040)*Size.Trees+ExtraFans*9,
                (Curved ? 26880 : 10080)*Size.Trees+ExtraFans*24);
            // The stair bed also contains two sets of buttress roots and closed branch tips.
            if (GatePine) Layers[Bark].Reserve(Slot==0 ? 33500 : 18000,Slot==0 ? 110000 : 73000);
            else if (SouthFan) Layers[Bark].Reserve(33000,126000);
            else if (SpringPine || (Slot==6 && Variant().Baimai)) Layers[Bark].Reserve(21000,96000);
            else if (Steps) Layers[Bark].Reserve(18100,78000);
            else Layers[Bark].Reserve((Variant().Baigu ? 4300 : 3200)*Size.Trees+NewSpurs*8+Shoots*16,
                (Variant().Baigu ? 14500 : 9200)*Size.Trees+NewSpurs*18+Shoots*36);
            PlantBed(Slot,Layers);
            for (auto& Batch:Layers) Batch.Centre();
            Layers[Sprays].PrepareCanopy();
            Bed->Completed=FPlatformTime::Seconds();
            return Bed;
        });
    }
}

void JinCiGarden::PlantCourt(FFinish Finish)
{
    FLayers Scratch;
    Scratch[Ground].Reserve(9300,28000);
    Scratch[Grove].Reserve(9800,34000);

    // The lower court already has mature cypresses. Only edge the raised aprons and
    // galleries. The combat bridge, flooded floor and all movable mechanisms stay bare.
    for (double S:{-1.,1.})
    {
        FBed Apron(Scratch,S>0 ? 6211 : 6212,false);
        Apron.Seam({-5540,886*S,148},{-3980,886*S,148},11,26);
        Apron.Seam({-3077,614*S,149},{-3077,1680*S,149},10,19);
        Apron.CourtIsland({-3770,1250*S,149},.88,true,S>0 ? 8311 : 8312);
        Apron.CourtIsland({-4520,1810*S,149},1.24,false,S>0 ? 8321 : 8322);
        Apron.Island({-1880,3980*S,149},1.01);
        Apron.Island({-670,4200*S,149},1.14,true);
        if (Variant().Taijing)
        {
            if (S<0)
            {
                Apron.CourtPocket({-4160,-1650,150},186.,8331);
                if (Variant().Taixi) Apron.SouthCoping();
                if (Variant().Jiye) Apron.WindLitter();
            }
            else
            {
                Apron.CourtPocket({-3940,1420,150},150.,8332);
                Apron.CourtPocket({-3850,2130,150},191.,8333);
                if (Variant().Xiyin) Apron.WestUnderstory();
                if (Variant().Wanting) Apron.WestWaterline();
                if (Variant().Chengjie) Apron.TerraceFeet();
                if (Variant().Beiyin) Apron.NorthCoping();
                if (Variant().Jiejue) Apron.StairFerns();
                if (Variant().Shuian) Apron.RushSeams();
            }
        }
        Finish(Scratch,0);

        FBed HallEdge(Scratch,S>0 ? 6341 : 6342,false);
        HallEdge.Seam({3296,980*S,150},{3296,1718*S,150},6,16);
        HallEdge.Seam({3570,1909*S,149},{5020,1909*S,149},15,20);
        HallEdge.Island({3840,2134*S,149},1.02,true);
        HallEdge.Island({2210,4140*S,149},1.11);
        HallEdge.Island({3200,3950*S,149},1.29);
        Finish(Scratch,0);
    }
}

void AGardenLife::UpdateCypressView(FVector Target,FVector Eye,FVector ArmEnd)
{
    if (!SightLeaves || WalkAxes.Num()!=10) return;
    auto Nearby=[&](const TArray<FVector>& Axes)
    {
        for (int I=0;I<Axes.Num();I+=5)
            if (FVector::DistSquared2D(Target,Axes[I])<=800.*800.) return true;
        return false;
    };
    if (!Nearby(WalkAxes) && !Nearby(GateAxes) && !Nearby(GinkgoAxes))
    {
        bool North=Nearby(NorthAxes);
        if (North && NorthCrowns.Num()==2)
        {
            FBox Path(Target,Target);
            Path+=Eye;
            Path+=ArmEnd;
            North=Path.Intersect(NorthCrowns[0]) || Path.Intersect(NorthCrowns[1]);
        }
        if (!North) Target=FVector::ZeroVector;
    }
    if (Target.Equals(LastSight,.01)) return;
    LastSight=Target;
    const FLinearColor Focus(Target.X,Target.Y,Target.Z,0);
    SightLeaves->SetVectorParameterValue(TEXT("SightTarget"),Focus);
    if (SightBark) SightBark->SetVectorParameterValue(TEXT("SightTarget"),Focus);
}

void AGardenLife::Refresh(bool Approach,bool Enabled,bool Fast,FVector Eye,bool Trim)
{
    const int32 Zone=Enabled ? (Approach ? (Fast ? 3 : 1) : (Fast ? 4 : 2)) : 0;
    if (!Initialized || Zone==LastZone) return;

    const bool FirstWalk=Approach && !WalkRequested;
    const bool Active=Enabled && EnsureZone(Approach,Fast,Eye,Trim);
    // On re-entry UpdateWalkShadows selects the full set directly. Earlier
    // editions without all four shadow layers still use the original toggle.
    if ((LastZone==1)!=(Zone==1) && (Zone!=1 || !Active || WalkCasters.Num()!=JinCiGarden::WalkBatches))
        for (const int32 I:WalkCasters)
            if (IsValid(WalkPatches[I].Get())) WalkPatches[I]->SetCastShadow(Active && Zone==1);
    if ((LastZone==2)!=(Zone==2) && JinCiGarden::Variant().Qingbo)
        for (const auto& Patch:CourtPatches)
            if (IsValid(Patch.Get())) Patch->SetCastShadow(Active && Zone==2);
    ShadowReady=false;
    CanopyReady=false;
    LastZone=Zone;
    auto Show=[](const TArray<TObjectPtr<UProceduralMeshComponent>>& Group,bool Visible)
    {
        for (const auto& Patch:Group)
            if (IsValid(Patch.Get()) && Patch->IsVisible()!=Visible) Patch->SetVisibility(Visible);
    };
    if (!FirstWalk || !Active) Show(WalkPatches,Active && Approach);
    Show(CourtPatches,Active && !Approach);
}

// The long beds straddle multiple lanes. Keep a patch while any part of
// its projected shadow can reach the viewer's neighbourhood. The sun is
// at -20 pitch, +34 yaw, and the approach paving is at world Z=3600.
void AGardenLife::UpdateWalkShadows(FVector Eye,bool Trim)
{
    using namespace JinCiGarden;
    if (LastZone!=1 || WalkCasters.Num()!=WalkBatches) return;
    // Wake each deferred patch only once. Check jumps before the usual
    // movement threshold. A quality or zone switch restores the full set.
    if (Variant().Yuyin)
    {
        const double Scale=WalkDistanceScale();
        int32 Woken=0;
        for (const int32 I:WalkCasters)
        {
            auto* Patch=WalkPatches[I].Get();
            if (Patch->IsVisible()) continue;
            if (Trim && OutsideView(Patch->Bounds,Eye,Patch->LDMaxDrawDistance,Scale) &&
                !ShadowInRange(Patch->Bounds,Eye,I%LayerCount,false)) continue;
            Patch->SetVisibility(true);
            ++Woken;
        }
#if !UE_BUILD_SHIPPING
        if (Woken) UE_LOG(LogTemp,Display,TEXT("JC_YUYIN_WAKE count=%d x=%.0f y=%.0f"),Woken,Eye.X,Eye.Y);
#endif
    }
    const bool Reset=!ShadowReady || Trim!=LastTrim || FVector::DistSquared2D(Eye,ShadowEye)>FMath::Square(1200.);
    if (!Reset && (!Trim || (!ShadowPending && FVector::DistSquared2D(Eye,ShadowEye)<100.*100.))) return;
    ShadowEye=Eye;
    ShadowReady=true;
    LastTrim=Trim;
    ShadowPending=false;
    int32 Changed=0;
    int32 Active=0;
    for (const int32 I:WalkCasters)
    {
        auto* Patch=WalkPatches[I].Get();
        const bool Keep=!Trim || ShadowInRange(Patch->Bounds,Eye,I%LayerCount,!Reset && Patch->CastShadow);
        if (bool(Patch->CastShadow)!=Keep)
        {
            // A shadow flag change rebuilds a procedural render proxy. Spread
            // changes over separate frames during continuous movement.
            if (Reset || !Changed)
            {
                Patch->SetCastShadow(Keep);
                ++Changed;
            }
            else ShadowPending=true;
        }
        if (Patch->CastShadow) ++Active;
    }
#if !UE_BUILD_SHIPPING
    static const bool Audit=FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")) || FParse::Param(FCommandLine::Get(),TEXT("JinCiTest"));
    if (Audit && (Reset || Changed))
        UE_LOG(LogTemp,Display,TEXT("JC_LIANJING trim=%d casts=%d total=%d changed=%d reset=%d x=%.0f y=%.0f"),
            int(Trim),Active,WalkCasters.Num(),Changed,int(Reset),Eye.X,Eye.Y);
#endif
}

#if !UE_BUILD_SHIPPING
void AGardenLife::ProfileCrown(int32 Frame,bool Layered)
{
    // Refresh registers the approach during the first tick. Warm the old
    // material on tick two, well before the first measured block at 120.
    if (Frame!=1 && Frame!=60 && (Frame<120 || Frame>=920 || (Frame-120)%100!=0)) return;
    if (Canopies.Num()!=JinCiGarden::WalkBeds || !JinCiGarden::Variant().Xingmu)
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing crown layers"));
        return;
    }
    auto* Selected=Layered ? Pigments[1].Get() : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Linting/M_LintingGrove.M_LintingGrove"));
    if (!Selected)
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing crown material"));
        return;
    }
    int32 Bound=0,Far=0;
    for (int32 Index:Canopies)
    {
        auto* Patch=WalkPatches[Index].Get();
        Far+=int32(Patch->IsMeshSectionVisible(1));
        for (int32 Section=0;Section<2;++Section)
        {
            if (Patch->GetMaterial(Section)!=Selected) Patch->SetMaterial(Section,Selected);
            if (Patch->GetMaterial(Section)==Selected) ++Bound;
        }
    }
    if (Frame>=120)
        UE_LOG(LogTemp,Display,TEXT("JC_XINGMU_PAIR block=%d material=%s bound=%d far=%d"),
            (Frame-120)/100,*Selected->GetName(),Bound,Far);
}
#endif

// Switch only the visible section of an existing component. The renderer
// reads the same selection for base pass and shadows, without a second caster.
void AGardenLife::UpdateCanopies(FVector Eye,double Fov,bool Enabled)
{
    using namespace JinCiGarden;
    if ((LastZone!=1 && LastZone!=3) || Canopies.IsEmpty()) return;
    const double D2=FVector::DistSquared2D(Eye,CanopyEye);
    const bool Reset=!CanopyReady || Enabled!=CanopyEnabled || D2>1200.*1200. ||
        FMath::Abs(Fov-CanopyFov)>5.;
    if (!Reset && D2<75.*75. && FMath::Abs(Fov-CanopyFov)<.2) return;
    const double Scale=CanopyScale(Fov);
    CanopyReady=true;
    CanopyEnabled=Enabled;
    CanopyEye=Eye;
    CanopyFov=Fov;
    if (FanPatch!=INDEX_NONE)
    {
        auto* Patch=WalkPatches[FanPatch].Get();
        const FBox& Box=Patch->GetProcMeshSection(1)->SectionLocalBox;
        const FVector Delta=Patch->GetComponentTransform().InverseTransformPosition(Eye)-Box.GetCenter();
        const FVector Extent=Box.GetExtent();
        const bool WasFar=Patch->IsMeshSectionVisible(2);
        const bool Far=Enabled && FanFar(Delta.X,Delta.Y,Extent.X,Extent.Y,Scale,WasFar,Reset);
        if (Far!=WasFar)
        {
            Patch->SetMeshSectionVisible(1,!Far);
            Patch->SetMeshSectionVisible(2,Far);
        }
#if !UE_BUILD_SHIPPING
        if ((Far!=WasFar || Reset) && (FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")) ||
            FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")) || FParse::Param(FCommandLine::Get(),TEXT("JinCiTest"))))
            UE_LOG(LogTemp,Display,TEXT("JC_YUANXING_LOD far=%d reset=%d x=%.0f y=%.0f fov=%.1f"),
                int(Far),int(Reset),Eye.X,Eye.Y,Fov);
#endif
    }
    int32 FarBanks=0,BankSavings=0,BankChanges=0;
    for (const int32 Index:ChannelPatches)
    {
        auto* Patch=WalkPatches[Index].Get();
        const FVector Local=Patch->GetComponentTransform().InverseTransformPosition(Eye);
        for (int32 N=1;N<Patch->GetNumSections();N+=2)
        {
            const auto& Mesh=*Patch->GetProcMeshSection(N);
            const FBox& Box=Mesh.SectionLocalBox;
            const FVector Delta=Local-Box.GetCenter(),Extent=Box.GetExtent();
            const bool WasFar=Patch->IsMeshSectionVisible(N+1);
            const bool Far=Enabled && ChannelFar(Delta.X,Delta.Y,Extent.X,Extent.Y,Scale,WasFar,Reset);
            if (Far!=WasFar)
            {
                Patch->SetMeshSectionVisible(N,!Far);
                Patch->SetMeshSectionVisible(N+1,Far);
                ++BankChanges;
            }
            if (Far)
            {
                ++FarBanks;
                BankSavings+=(Mesh.ProcIndexBuffer.Num()-Patch->GetProcMeshSection(N+1)->ProcIndexBuffer.Num())/3;
            }
            check(Patch->IsMeshSectionVisible(N)!=Patch->IsMeshSectionVisible(N+1));
        }
    }
    int32 FarCount=0,SavedFaces=0,Changed=0;
    for (const int32 Index:Canopies)
    {
        auto* Patch=WalkPatches[Index].Get();
        const auto& Bounds=Patch->Bounds;
        const FVector Delta=Eye-Bounds.Origin;
        const bool WasFar=Patch->IsMeshSectionVisible(1);
        const bool Far=Enabled && CanopyFar(Delta.X,Delta.Y,Bounds.BoxExtent.X,
            Bounds.BoxExtent.Y,Scale,WasFar,Reset);
        if (Far!=WasFar)
        {
            Patch->SetMeshSectionVisible(0,!Far);
            Patch->SetMeshSectionVisible(1,Far);
            ++Changed;
        }
        if (Far)
        {
            ++FarCount;
            SavedFaces+=(Patch->GetProcMeshSection(0)->ProcIndexBuffer.Num()-
                         Patch->GetProcMeshSection(1)->ProcIndexBuffer.Num())/3;
        }
        check(Patch->IsMeshSectionVisible(0)!=Patch->IsMeshSectionVisible(1));
    }
#if !UE_BUILD_SHIPPING
    static const bool Audit=FParse::Param(FCommandLine::Get(),TEXT("JinCiVerifyBeds")) ||
        FParse::Param(FCommandLine::Get(),TEXT("JinCiBench")) || FParse::Param(FCommandLine::Get(),TEXT("JinCiTest"));
    if (Audit && !ChannelPatches.IsEmpty() && (Reset || BankChanges))
        UE_LOG(LogTemp,Display,TEXT("JC_YUANTAI_LOD far=%d saved=%d changed=%d reset=%d x=%.0f y=%.0f fov=%.1f"),
            FarBanks,BankSavings,BankChanges,int(Reset),Eye.X,Eye.Y,Fov);
    if (Audit && (Reset || Changed))
        UE_LOG(LogTemp,Display,TEXT("JC_YUANCUI enabled=%d far=%d beds=%d saved=%d changed=%d reset=%d x=%.0f y=%.0f fov=%.1f"),
            int(Enabled),FarCount,Canopies.Num(),SavedFaces,Changed,int(Reset),Eye.X,Eye.Y,Fov);
#endif
}
