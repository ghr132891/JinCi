#include "../../Source/JinCi/Liangcai.h"
#include <cassert>

int main()
{
    using namespace JinCi::Liangcai;
    assert(Guide(0.,118.,-90.,210.,3,0).Key==6);
    assert(Guide(-168.,118.,-90.,210.,2,0).Key==2);
    assert(Guide(168.,118.,-90.,210.,1,0).Key==6);
    assert(Guide(0.,118.,-90.,210.,3,3).What==Step::Wait);
    assert(Guide(0.,118.,-90.,210.,0,0).What==Step::None);
    assert(Guide(0.,-500.,90.,210.,3,0).What==Step::None);
    assert(Guide(0.,-270.,90.,210.,3,0).Key==0);
    for (int Y=-470;Y<=415;Y+=29)
    for (int X=-342;X<=342;X+=31)
    for (int A=-180;A<180;A+=5)
    for (int Mask=1;Mask<=3;++Mask)
    for (int Wave=0;Wave<=3;++Wave)
    {
        const auto C=Guide(X,Y,A,210.,Mask,Wave);
        if (C.What==Step::Approach)
        {
            assert(C.Target>=0 && C.Target<2 && (Mask&~Wave&(1<<C.Target)));
            assert(Y>=64.);
        }
        if (C.Key<0) continue;
        assert(C.Key<8);
        const double T=(A+45.*C.Key)*.017453292519943295;
        const double U=std::cos(T),V=std::sin(T);
        if (C.What==Step::Centre) assert(X*U<0.);
        else if (C.What==Step::Behind)
        {
            assert(V>0. && std::abs(X+(109.-Y)*U/V)<118.);
        }
        else
        {
            assert(C.What==Step::Approach);
            const double DX=(C.Target ? 210. : -210.)-X;
            const double D=DX*U+(104.-Y)*V;
            assert(D>0. && Y+V*D>=63.999);
            assert(std::hypot(DX-U*D,Y+V*D)<164.);
        }
    }
}
