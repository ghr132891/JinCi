#include "../../Source/JinCi/Xisuo.h"
#include <cassert>
#include <cmath>
#include <cstdio>

int main()
{
    using namespace JinCi::Xisuo;
    static_assert(North-South==320. && Top-Bottom==210.);
    static_assert(Bottom>4340. && Rise==30. && Going==30.);
    static_assert(Walk-Inside>=120. && Rail-Foot>=220.);
    static_assert(Treads*Going==Foot-Walk && (Treads+1)*Rise==Top-Bottom);
    static_assert(!InCut(Walk-1.,4340.) && !InCut(Foot,South) && !InCut(Foot,North));
    static_assert(InCut(4100.,4340.) && !InCut(Rail,4340.));
    static_assert(ExtraBoxes==25 && Shelf(2900.,4344.)==1 && Shelf(2900.,3556.)==-1);
    static_assert(Shelf(2900.,3950.)==0 && Shelf(2700.,4450.)==0 && Shelf(3300.,4501.)==0);
    static_assert(Shelf(3300.,4390.)==1 && Shelf(3300.,3510.)==-1 && NorthLip-SouthLip>Depth*2.);
    for (int y=3100;y<=4800;++y)
    {
        const double r=SafeRow(y);
        assert((r<=South-80. || r>=North+80.) && !InCut(4000.,r));
        assert(std::abs(r-y)<=270. && SafeRow(r)==r);
    }
    // Reserve room on both boards for a capsule landing at running speed.
    for (int v=565;v<=600;++v)
        for (int lead=80;lead<=175;++lead)
        {
            const double travel=v*1000./980.-lead;
            assert(travel>North-South+75.);
            assert(North-travel>3400.+80. && South+travel<5100.-80.);
        }
    std::puts("PASS 1701 checkpoint projections and 3456 running jumps in each direction");
}
