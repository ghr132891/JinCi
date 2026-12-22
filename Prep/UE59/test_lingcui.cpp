#include <initializer_list>
#include "../../Source/JinCi/Lingcui.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Lingcui;
    assert(Guide(-917,70,0,0).Key==4 && Guide(-917,70,0,180).Key==0);
    assert(Guide(-275,70,-600,180).State==Step::Slow);
    assert(Guide(-275,70,-240,180).State==Step::Approach);
    assert(Guide(275,70,-600,180).State==Step::Approach);
    assert(Guide(275,70,600,180).State==Step::Slow);
    assert(Guide(220,-60,0,0).State==Step::Centre);
    assert(Guide(110,-250,0,0).Key==4 && Guide(-110,-260,0,0).Key==0);
    int clear=0;
    for (int side : {-1,1})
    for (int distance=180;distance<=1300;distance+=20)
    for (int dy=0;dy<=140;dy+=5)
    for (int yaw=-180;yaw<180;++yaw)
    {
        const auto A=Guide(side*distance,dy,0,yaw);
        if (A.State==Step::Turn) continue;
        assert(A.State==Step::Approach && A.Key>=0 && A.Key<8);
        const double angle=(yaw+A.Key*45.)*.017453292519943295;
        assert(side*std::cos(angle)>.65);
        const double end=dy-side*distance*std::tan(angle);
        assert(end>=-.001 && end<=140.001);
        ++clear;
    }
    assert(clear>200000);
    std::printf("PASS %d safe chime approaches, slowdown and return\n",clear);
}
