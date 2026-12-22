#include "../../Source/JinCi/Zhejie.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Zhejie;
    int steps=0;
    for (const auto& R:Runs)
    {
        assert(std::hypot(R.DX,R.DY)>R.Steps*Rise*1.05);
        assert(Surface(R.X,R.Y)==R.Z);
        assert(Surface(R.X+R.DX,R.Y+R.DY)==R.Z-R.Steps*Rise);
        steps+=R.Steps;
    }
    assert(steps==72 && FootZ==1400.-steps*Rise);
    assert(Guide(2100,2330,1492,180).Key==0);
    assert(Guide(1000,2330,1156,180).Key==2);
    assert(Guide(1000,1450,568,-90).Key==0);
    assert(Guide(1000,570,-20,-90).Key==2);
    assert(Guide(1000,570,-20,0).Key==0);
    assert(Guide(1000,1450,-608,0).State==Goal::None);
    assert(Guide(1222,557,8,0).State==Goal::East);
    assert(Guide(1340,570,-20,0).State==Goal::None);
    assert(Guide(1700,2650,1492,180).Key==2);
    assert(Guide(2000,2000,1492,180).Key==6);
    assert(Guide(1000,1450,568,-72).State==Goal::Turn);
    int checked=0;
    for (const auto& R:Runs)
    for (int i=0;i<R.Steps;++i)
    for (int side=-80;side<=80;side+=20)
    for (int yaw=-180;yaw<180;yaw+=5)
    {
        const double x=R.X+R.DX*i/R.Steps+(R.DY ? side : 0);
        const double y=R.Y+R.DY*i/R.Steps+(R.DX ? side : 0);
        const auto A=Guide(x,y,92.+Surface(x,y),yaw);
        assert(A.State!=Goal::None);
        if (A.State==Goal::Turn) continue;
        assert(A.Key>=0 && A.Key<8);
        const double angle=(yaw+A.Key*45.)*.017453292519943295;
        const double along=R.DY ? -std::sin(angle) : -std::cos(angle);
        const double across=R.DY ? std::cos(angle) : std::sin(angle);
        if (A.State==Goal::Centre) assert(across*side<0.);
        else
        {
            assert(along>.65);
            assert(std::abs(side+across*(R.DY ? y-Foot : x-West)/along)<70.01);
        }
        ++checked;
    }
    std::printf("Zhejie %d steps, %d safe headings\n",steps,checked);
}
