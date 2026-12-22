#include "../../Source/JinCi/Xiejie.h"
#include <cassert>
#include <initializer_list>

int main()
{
    using namespace JinCi::Xiejie;
    assert(Guide(0,-620,92,0,-90).Step==Leg::None);
    assert(Guide(0,-821,92,0,0).Key==6);
    assert(Guide(0,-1040,92,0,-90).Key==0);
    assert(Guide(0,-1040,92,0,90).Step==Leg::Back);
    assert(Guide(0,-1040,92,0,-69).Key<0);
    assert(Guide(0,-1040,92,550,-90).Key==4);
    assert(Guide(0,-1040,-608,0,-90).Step==Leg::None);
    assert(Guide(0,-1040,1092,0,-90).Step==Leg::None);
    assert(Guide(0,-2951,-608,0,-90).Step==Leg::None);
    assert(Guide(280,-1040,92,0,-90).Step==Leg::None);
    int Clear=0,Align=0;
    for (int i=0;i<25;++i)
    for (int x=-260;x<=260;x+=20)
    for (int yaw=-180;yaw<180;yaw+=3)
    for (int sign:{-1,1})
    {
        const double y=-1020.-80.*i;
        const auto C=Guide(x,y,92.-28.*i,sign*350.,yaw);
        if (std::abs(x)>164)
        {
            assert(C.Step==Leg::Centre);
            assert(x*std::cos((yaw+C.Key*45.)*.017453292519943295)<0.);
            continue;
        }
        assert(C.Step==(sign>0 ? Leg::Back : Leg::In));
        if (C.Key<0) { ++Align; continue; }
        const double a=(yaw+45.*C.Key)*.017453292519943295;
        const double d=std::fmin(660.,sign>0 ? -400.-y : 3190.+y);
        assert(sign*std::sin(a)>.65);
        assert(std::abs(x+sign*d/std::tan(a))<=164.001);
        ++Clear;
    }
    assert(Clear>60000 && Align>1000);
}
