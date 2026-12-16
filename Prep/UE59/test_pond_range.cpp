#include "../../Source/JinCi/PondRange.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main()
{
    using JinCiGarden::HideEastBoughs;
    assert(HideEastBoughs(-4594,84,674,false));
    assert(!HideEastBoughs(5550,-3550,2200,true));
    for (double sign : {-1.,1.})
    {
        assert(HideEastBoughs(-2200,sign*1049,650,false));
        assert(!HideEastBoughs(-2200,sign*1110,650,false));
        assert(HideEastBoughs(-2200,sign*1110,650,true));
        assert(!HideEastBoughs(-2200,sign*1151,650,true));
    }
    for (double x : {-5550.,-1350.})
    {
        assert(HideEastBoughs(x,0,650,true));
        assert(!HideEastBoughs(x,0,650,false));
    }
    assert(!HideEastBoughs(-5601,0,650,true));
    assert(!HideEastBoughs(-1299,0,650,true));
    for (double z : {275.,735.})
    {
        assert(HideEastBoughs(-2200,0,z,true));
        assert(!HideEastBoughs(-2200,0,z,false));
    }
    assert(!HideEastBoughs(-2200,0,761,true));
    assert(!HideEastBoughs(-2200,0,244,true));
    JinCiGarden::FPondRange Range;
    auto check = [&](double X,double Y,double Z,double Fov,double Tide,bool Bank,bool Pads)
    {
        Range.Update(X,Y,Z,Fov,Tide);
        assert(Range.BankFar==Bank && Range.PadsFar==Pads);
    };
    check(-4594,84,674,90,125,true,true);
    assert(Range.HighBank);
    for (double Level:{124.,121.,117.})
    {
        Range.Update(-4594,84,674,90,Level);
        assert(Range.HighBank);
    }
    for (double Level:{116.9,0.,-830.,120.,123.9})
    {
        Range.Update(-4594,84,674,90,Level);
        assert(!Range.HighBank);
    }
    Range.Update(-4594,84,674,90,125,true);
    assert(!Range.HighBank);
    Range.Update(-4594,84,674,90,125);
    assert(Range.HighBank);
    Range.Update(-4594,84,155,90,125);
    assert(!Range.HighBank);
    check(-2480,-2400,205,51,125,false,false);
    assert(!Range.HighBank);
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
    for (double Sign : {-1.,1.})
    {
        const auto steps = [&](double X,double Y,double Z,double Fov,bool Wake,bool Far)
        {
            const bool WasFar=Range.StairsFar;
            Range.Update(Sign*X,Y,Z,Fov,125,Wake);
            assert(Range.StairsFar==Far);
            assert(Range.RestoringSteps==(WasFar && !Far));
        };
        steps(4594,84,674,90,false,true);
        steps(4400,0,125,90,false,true);
        steps(4250,0,125,90,false,false);
        steps(4400,0,125,90,false,false);
        steps(4500,0,125,90,false,true);
        steps(4500,0,125,45,false,false);
        steps(3125,1680,125,90,false,true);
        steps(3125,1450,125,90,false,false);
        steps(3125,0,1380,90,false,true);
        steps(2600,307,418,64,false,false);
        steps(0,0,125,90,false,true);
        steps(0,0,125,90,true,false);
        steps(0,0,125,90,true,false);
        assert(!Range.RestoringSteps);
        steps(0,0,125,90,false,true);
        steps(0,0,125,18,false,false);
    }
    std::puts("PASS pond ranges: camera, tide, zoom, stairs, wakes, independent hysteresis");
}
