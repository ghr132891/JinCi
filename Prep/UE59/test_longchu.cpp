#include "../../Source/JinCi/Longchu.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Longchu;
    assert(Guide(3387,2330,0,false,false,false).State==Goal::None);
    assert(Guide(3090,2350,0,false,false,true).State==Goal::Latch);
    assert(Guide(3090,2350,0,false,true,false).State==Goal::None);
    assert(Guide(3387,2330,0,true,false,false).Key==4);
    assert(Guide(3387,2330,180,true,false,false).Key==0);
    assert(Guide(3090,2350,0,true,true,false).State==Goal::Return);
    assert(Guide(2850,2350,0,true,false,false).State==Goal::Return);
    assert(Guide(2250,2350,0,true,true,false).State==Goal::None);
    assert(NearWheel(3090.,2130.,1400.) && NearWheel(3090.,2350.,1400.));
    assert(!NearWheel(3090.,2350.,1247.) && !NearWheel(3243.,2160.,1400.));
    int paths=0;
    for(int x=2260;x<3870;x+=25)
    for(int y=1990;y<2740;y+=20)
    for(int yaw=-180;yaw<180;yaw+=2)
    for(int open=0;open<2;++open)
    {
        const bool latch=!open && NearWheel(x,y,1400.);
        if (!open && std::hypot(x-3090.,y-2350.)<153.) assert(latch);
        auto A=Guide(x,y,yaw,true,open,latch);
        if(latch) {assert(A.State==Goal::Latch); continue;}
        if(A.State==Goal::Turn) continue;
        assert(A.Key>=0 && A.Key<8);
        const double angle=(yaw+45.*A.Key)*.017453292519943295;
        if(A.State==Goal::Edge)
        {
            assert(std::sin(angle)*(2330-y)>0.);
            continue;
        }
        const double target=A.State==Goal::Wheel ? 3090. : 2150.;
        assert(std::cos(angle)*(target-x)>0.);
        const double end=y+std::tan(angle)*(target-x);
        assert(std::abs(end-2330.)<=110.001);
        if(A.State==Goal::Wheel) assert(!open && std::abs(end-2350.)<153.);
        ++paths;
    }
    assert(paths>60000);
    std::printf("PASS %d routes to valve and landing\n",paths);
}
