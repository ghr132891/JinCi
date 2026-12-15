#include "../../Source/JinCi/PondRange.h"
#include <cassert>
#include <cstdio>

int main()
{
    JinCiGarden::FPondRange Range;
    auto check = [&](double X,double Y,double Z,double Fov,double Tide,bool Bank,bool Pads)
    {
        Range.Update(X,Y,Z,Fov,Tide);
        assert(Range.BankFar==Bank && Range.PadsFar==Pads);
    };
    check(-4594,84,674,90,125,true,true);
    check(-2480,-2400,205,51,125,false,false);
    check(-2414,-2492,145,90,-352.5,false,false);
    check(-2414,-2492,145,90,-830,false,true);
    check(-2414,-2492,145,90,125,false,false);
    check(0,0,442,78,125,true,true);
    check(0,0,442,18,125,false,false);
    // Start near the eastern bank, move away, oscillate inside the band,
    // then approach. At 90 degrees the projection scale is one.
    check(3000,0,150,90,125,false,true);
    check(2100,0,150,90,125,false,true);
    check(2000,0,150,90,125,true,true);
    check(2100,0,150,90,125,true,true);
    check(2200,0,150,90,125,false,true);
    check(-1700,-2600,140,90,125,false,false);
    check(-1100,-2600,140,90,125,false,false);
    check(-950,-2600,140,90,125,false,true);
    check(-1100,-2600,140,90,125,false,true);
    check(-1250,-2600,140,90,125,false,false);
    std::puts("PASS pond ranges: camera, tide, zoom, independent hysteresis");
}
