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
    std::puts("Canopy range, lens, hysteresis and teleport cases passed");
}
