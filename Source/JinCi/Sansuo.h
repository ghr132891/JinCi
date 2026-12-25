#pragma once
#include <array>

namespace JinCi::Sansuo
{
    // The numbers are the same north, west, south IDs used by Canopy.
    using Order=std::array<int,3>;
    constexpr std::array<Order,6> Orders={{
        {0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}
    }};
    struct Point { double X,Y; };
    // Walk around the well. The west link uses the inner strip, then
    // steps out towards the knot only at the centre of the west span.
    constexpr std::array<Point,8> Ring={{
        {1800,3950},{1800,4700},{2900,4650},{3760,4700},
        {3760,3950},{3760,3200},{2900,3240},{1800,3200}
    }};
    constexpr int Goal(const Order& O,int Count) { return Count<3 ? (1+O[Count])*2 : 0; }
    constexpr int Toward(int From,int To)
    {
        return From==To ? From : (From+((To-From+8)%8<=4 ? 1 : 7))%8;
    }
    constexpr int Mask(const Order& O,int Count)
    {
        int M=0;
        for (int I=0;I<Count;++I) M|=1<<O[I];
        return M;
    }
}
