#include "../../Source/JinCi/CanopyRange.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCiGarden;
    const double Wide=CanopyScale(90.);
    assert(std::abs(Wide-1.)<1.e-9 && CanopyScale(0.)==Wide);
    // The centre may be 65 m away with branches right beside the camera.
    assert(!CanopyFar(6500,0,6100,800,Wide,true,false));
    assert(!CanopyFar(-4150,0,600,600,Wide,false,false));
    assert(CanopyFar(-4300,0,600,600,Wide,false,false));
    assert(CanopyFar(-3550,0,600,600,Wide,true,false));
    assert(!CanopyFar(-3350,0,600,600,Wide,true,false));
    assert(!CanopyFar(4050,0,600,600,Wide,false,false));
    assert(CanopyFar(4050,0,600,600,Wide,false,true));
    assert(!CanopyFar(3500,0,600,600,Wide,true,true));
    assert(CanopyFar(3100,3300,600,600,Wide,false,false));
    assert(!CanopyFar(5500,0,600,600,CanopyScale(43.),true,true));
    assert(CanopyFar(5500,0,600,600,Wide,false,true));
    // One 11 m channel section. The same eye keeps its previous state in the band.
    assert(!ChannelFar(0,1750,180,550,Wide,false,false));
    assert(ChannelFar(0,1750,180,550,Wide,true,false));
    assert(!ChannelFar(0,-1500,180,550,Wide,true,false));
    assert(ChannelFar(0,-2000,180,550,Wide,false,false));
    assert(!ChannelFar(0,-2000,180,550,CanopyScale(29.),true,true));
    assert(ChannelFar(1100,-1450,180,550,Wide,false,true));
    assert(!ChannelFar(0,1650,180,550,Wide,true,true));
    // At the same point between 11 m and 15 m, direction determines the mesh.
    assert(!FanFar(1700,0,400,300,Wide,false,false));
    assert(FanFar(1700,0,400,300,Wide,true,false));
    assert(!FanFar(1450,0,400,300,Wide,true,false));
    assert(FanFar(-1970,0,400,300,Wide,false,false));
    assert(!FanFar(2600,0,400,300,CanopyScale(34.),true,true));
    assert(FanFar(2600,0,400,300,CanopyScale(83.),false,true));
    assert(!FanFar(0,0,400,300,Wide,true,true));
    assert(FanFar(1400,-1300,400,300,Wide,false,true));
    std::puts("Canopy range, lens, hysteresis and teleport cases passed");
}
