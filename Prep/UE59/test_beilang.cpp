#include "../../Source/JinCi/Beilang.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Beilang;
    static_assert(Edge(0)==Start && Height(Count-1)==Top);
    static_assert(HallX+Half<1605 && HallX-Half>1125);
    static_assert(Top-54-900>2*90);
    double LastX=Start, LastZ=Base;
    for (int I=0;I<Count;++I)
    {
        if (I==Count/2)
        {
            const auto& Resting=Landings[0];
            assert(LastX==Resting.X0 && LastZ==Resting.Z);
            LastX=Resting.X1;
        }
        auto S=Tread(I);
        assert(S.X0==LastX && S.Z-LastZ==Rise && S.X1-S.X0==Depth);
        for (double X=S.X0;X<S.X1;++X)
            for (double Offset:{-70.,0.,70.})
            {
                assert(OnRoute(X,RunY+Offset,S.Z+2.15));
                assert(!OnRoute(X,RunY+Offset,S.Z+180.));
            }
        LastX=S.X1;
        LastZ=S.Z;
    }
    assert(LastX==Landings[1].X0 && LastZ==Top);
    assert(!OnRoute(HallX,3500,902.15) && OnRoute(HallX,3500,1402.15));
    assert(!OnRoute(0,3500,902.15) && OnRoute(0,3500,152.15));
    for (int i=1;i<=6;++i)
    {
        const auto P=Route[i];
        assert(OnRoute(P.X,P.Y,P.Z+2.15));
        assert(Next(P.X,P.Y,false)==(i==1 ? 3 : i+1));
        assert(Next(P.X,P.Y,true)==(i==3 ? 1 : i-1));
    }
    for (int i=3;i<7;++i)
    {
        const auto A=Route[i], B=Route[i+1];
        for (int j=0;j<=1000;++j)
        {
            const double X=A.X+(B.X-A.X)*j*.001,Y=A.Y+(B.Y-A.Y)*j*.001;
            if (X>=1585. && Y<2700.) continue; // existing upper deck
            assert(OnRoute(X,Y,Top+2.15));
        }
    }
    std::puts("Beilang: 50 risers, rest, wing, deck, vertical separation, both directions passed");
}
