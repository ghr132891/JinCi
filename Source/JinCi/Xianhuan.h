#pragma once
#include "ProceduralMeshComponent.h"

namespace WalkGarden
{
    // Hardware and lattice for this entrance only. Coordinates are relative
    // to the hall centre. The shared door mesh stays unchanged.
    struct FOfferingTrim
    {
        FProcMeshSection Bronze,Wood;
        int32 Rosettes=0,Studs=0,Diamonds=0;
        FOfferingTrim() { Bronze.bEnableCollision=Wood.bEnableCollision=false; }

        static void Point(FProcMeshSection& Mesh,FVector P,FVector N,FColor Tint)
        {
            auto& V=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
            V.Position=P;
            V.Normal=N.GetSafeNormal();
            V.Tangent.TangentX=FVector::VectorPlaneProject(
                FMath::Abs(V.Normal.Y)<.95 ? FVector::RightVector : FVector::UpVector,V.Normal).GetSafeNormal();
            V.Color=Tint;
            V.UV0=FVector2D(P.Y,P.Z)*.01;
            Mesh.SectionLocalBox+=P;
        }

        // The door in jinci_art.py is centred at (3590,0,461). Its front
        // plank is 60 cm from that pivot, the bosses are 88 cm from it.
        struct FBand { double R,Depth,Flute; FColor Tint; };
        template<int Samples,int Count>
        void Boss(double Y,double Z,const FBand (&Shape)[Count])
        {
            const int Start=Bronze.ProcVertexBuffer.Num();
            for (int J=0;J<Count;++J)
            {
                const FBand& C=Shape[J];
                const FBand& A=Shape[J ? J-1 : J];
                const FBand& B=Shape[J+1<Count ? J+1 : J];
                for (int I=0;I<Samples;++I)
                {
                    const double T=2.*UE_DOUBLE_PI*I/Samples;
                    const double S=FMath::Sin(T),L=FMath::Cos(T);
                    const double Flower=FMath::Cos(8.*T);
                    const double R=C.R+C.Flute*Flower;
                    const double DR=-8.*C.Flute*FMath::Sin(8.*T);
                    const double Span=A.R-B.R+(A.Flute-B.Flute)*Flower;
                    const FVector Across(0.,1.44*(DR*L-R*S),1.02*(DR*S+R*L));
                    const FVector In(-1.46*(B.Depth-A.Depth),-1.44*Span*L,-1.02*Span*S);
                    const FVector P(62.-1.46*C.Depth,1.44*(Y+R*L),313.+1.02*(Z+R*S));
                    Point(Bronze,P,FVector::CrossProduct(In,Across),C.Tint);
                    if (!J) continue;
                    const int U=Start+(J-1)*Samples+I,V=Start+(J-1)*Samples+(I+1)%Samples;
                    Bronze.ProcIndexBuffer.Append({U,V,U+Samples,V,V+Samples,U+Samples});
                }
            }
        }

        // Fit a continuous sleeve around the 18-sided, open-ended tube
        // in the shared door. The thickest band joins the boss at the top.
        void Handle(double Y)
        {
            const int Start=Bronze.ProcVertexBuffer.Num();
            constexpr int Around=80,Section=16;
            for (int I=0;I<Around;++I)
            {
                const double T=2.*UE_DOUBLE_PI*I/Around;
                const double C=FMath::Cos(T),S=FMath::Sin(T);
                const int FromPin=FMath::Abs(I-Around/4);
                const bool Pin=FromPin<=4;
                const bool Lip=FromPin==3 || FromPin==5;
                const double Gauge=Lip ? 8.9 : Pin ? 8.15 : 6.65;
                const FColor Tint=Lip ? FColor(225,155,70) : Pin ? FColor(92,60,28) :
                    S<-.38 ? FColor(227,162,77) : FColor(194,123,51);
                for (int J=0;J<Section;++J)
                {
                    const double A=2.*UE_DOUBLE_PI*J/Section;
                    const double Depth=FMath::Cos(A),Side=FMath::Sin(A);
                    const double Radius=24.+Gauge*Side;
                    const FVector P(62.-1.46*(121.+Gauge*Depth),1.44*(Y+Radius*C),313.+1.02*(-60.+Radius*S));
                    const FVector N(-Depth/1.46,Side*C/1.44,Side*S/1.02);
                    Point(Bronze,P,N,Tint);
                    const int Here=Start+I*Section,Next=Start+((I+1)%Around)*Section;
                    const int K=(J+1)%Section;
                    Bronze.ProcIndexBuffer.Append({Here+J,Here+K,Next+J,Next+J,Here+K,Next+K});
                }
            }
        }

        // A chamfered rail runs in the vertical plane of the lattice.
        void Rail(FVector A,FVector B,double W)
        {
            const FVector Dir=(B-A).GetSafeNormal();
            const FVector Front(-1.,0.,0.),Side=FVector::CrossProduct(Dir,Front);
            const int First=Wood.ProcVertexBuffer.Num();
            const FColor Edge(91,37,19),Face(125,49,22),Shade(54,22,14);
            for (FVector End:{A,B})
            {
                Point(Wood,End-Side*W-Front*5.,-Side,Shade);
                Point(Wood,End-Side*W,-Side,Edge);
                Point(Wood,End-Side*(W-.85)+Front*.92,Front-Side*.16,Face);
                Point(Wood,End+Side*(W-.85)+Front*.92,Front+Side*.16,Face);
                Point(Wood,End+Side*W,Side,Edge);
                Point(Wood,End+Side*W-Front*5.,Side,Shade);
            }
            for (int I=First;I<First+5;++I)
                Wood.ProcIndexBuffer.Append({I,I+6,I+1,I+1,I+6,I+7});
        }

        void Make()
        {
            const FColor Dark(69,39,19),Oxide(48,68,48),Cast(140,84,34),Lip(204,141,65),Light(225,170,84);
            const FBand Plate[]={{45.,59.,3.,Dark},{45.,63.,3.,Cast},{43.,65.,3.,Lip},
                {41.,65.,3.,Cast},{40.,63.,3.,Dark},{37.,64.,2.,Oxide},{36.,69.,2.,Cast},
                {34.,72.,1.,Light},{33.,78.,.6,Cast},{33.,87.,.5,Dark},{34.,89.,0.,Lip},
                {34.,92.,0.,Cast},{32.,94.,0.,Light},{30.,95.,0.,Dark},{28.,93.,0.,Dark}};
            const FBand Stud[]={{10.,59.,0.,Dark},{10.,61.,0.,Dark},{9.,63.,0.,Lip},
                                {8.,64.,0.,Cast},{6.5,65.,0.,Dark}};
            for (double Sign:{-1.,1.})
            {
                Boss<96>(68.*Sign,-33.,Plate);
                Handle(68.*Sign);
                ++Rosettes;
                for (int J=0;J<6;++J)
                    for (int K=0;K<6;++K)
                    {
                        const double Y=35.+J*55.,Z=-156.+K*55.;
                        if (FMath::Square(Y-68.)+FMath::Square(Z+33.)<FMath::Square(55.)) continue;
                        Boss<16>(Y*Sign,Z,Stud);
                        ++Studs;
                    }
                const double Mid=771.*Sign;
                constexpr double Pitch=(578.-96.)/15.;
                for (double Z:{326.,426.})
                    Rail({-88.,Mid-7.*Pitch,Z},{-88.,Mid+7.*Pitch,Z},5.);
                for (int I=-6;I<=6;I+=2)
                {
                    const double Y=Mid+Pitch*I;
                    const FVector Low(-87.,Y,329.),High(-87.,Y,423.);
                    for (double Hand:{-1.,1.})
                    {
                        const FVector Corner(-87.,Y+Pitch*Hand,376.);
                        Rail(Low,Corner,2.9);
                        Rail(Corner,High,2.9);
                    }
                    ++Diamonds;
                }
            }
        }
    };
}
