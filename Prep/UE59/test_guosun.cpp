#include "../../Source/JinCi/Guosun.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Guosun;
    auto At=[](double X,double Y=-3500.,double V=600.,bool Slow=false) {
        return Guide(X,Y,992.,V,0,true,Slow).State;
    };
    assert(At(-3300,-3162)==Cue::Align);
    assert(At(-3300,-3658)==Cue::Align);
    assert(At(-3000)==Cue::Run && At(-2500,-3500,240,true)==Cue::Slow);
    assert(At(-2260,-3500,0)==Cue::Back && At(-2210,-3500,240,true)==Cue::Back);
    assert(At(-2250,-3500,-600)==Cue::Back);
    assert(At(-2100)==Cue::None && At(-1915)==Cue::Crossed);
    assert(Guide(-2060,-3500,1001,600,0,false,false).State==Cue::Air);
    assert(Guide(-2050,-3500,975,290,0,false,false).State==Cue::Recover);
    assert(Guide(-2050,-3500,240,0,0,true,false).State==Cue::None);
    assert(Guide(-2050,-3500,-100,0,0,true,false).State==Cue::None);
    assert(At(-3300,3500)==Cue::None && At(-2400,-2760)==Cue::None);
    assert(Direction(0,-1,0)==6 && Direction(0,-1,180)==2);
    assert(Direction(1,0,-90)==2 && Direction(1,0,180)==4);
    for (int speed=485; speed<565; ++speed)
        assert(Guide(-2260,Centre,992.,speed,0,true,false,true).State==Cue::Back);
    assert(Guide(-2182,Centre,978.,240.,0,true,true,true).State==Cue::Back);
    assert(Guide(-2174,Centre,978.,240.,0,false,true,true).State==Cue::Recover);
    assert(Guide(-2520,Centre,992.,-600.,0,true,false,true).State==Cue::Back);
    assert(Guide(-2520,Centre,992.,0.,0,true,false,true).State==Cue::Back);
    assert(Guide(-2600,Centre,992.,0.,0,true,false,true).State==Cue::Run);
    assert(Guide(-2520,Centre,992.,600.,0,true,false,true).State==Cue::Run);
    assert(Guide(-2400,Centre,992.,565.,0,true,false,true).State==Cue::Jump);
    for (int angle=-720;angle<=720;++angle)
    {
        const int key=Direction(1,0,angle);
        const double delta=RunCorrection(angle,key);
        assert(std::abs(delta)<=22.5);
        assert(Direction(1,0,angle+delta)==key);
        assert(RunCorrection(angle+delta,key)==0.);
    }
    assert(RunCorrection(18,0)==-18 && RunCorrection(-18,0)==18);
    assert(RunCorrection(90,6)==0 && RunCorrection(109,6)==-19);
    assert(RunCorrection(-162,4)==-18 && RunCorrection(162,4)==18);
    for (int speed=-600;speed<=0;++speed)
    {
        assert(Guide(-2595,Centre,992.,speed,0,true,false,true,true).State==Cue::Back);
        assert(Guide(-2614,Centre,992.,speed,0,true,false,true,true).State==(speed< -40 ? Cue::Stop : Cue::Run));
        assert(Guide(-2614,Centre,992.,speed,0,true,false,true,false).State==Cue::Run);
        assert(Guide(-2614,Centre+160,992.,speed,0,true,false,true,true).State==Cue::Align);
        assert(Guide(-2614,Centre,992.,speed,0,false,false,true,true).State!=Cue::Stop);
    }
    assert(Guide(-2705,Centre,992.,600,0,true,false,true,true).State==Cue::Run);
    assert(Guide(-2370,Centre,992.,600,0,true,false,true,true).State==Cue::Jump);
    int N=0;
    for (int X=-2700;X<=-2210;X+=5)
        for (int V=0;V<=600;V+=5)
            for (int T=-300;T<=300;T+=10)
            {
                auto A=Guide(X,-3350,992.,V,T,true,false);
                if (A.State!=Cue::Jump) continue;
                assert(X>=Mark && X+V*(1000./980.)>Far+25.);
                assert(std::abs(150.+T*(1000./980.))<300.);
                ++N;
            }
    std::printf("PASS %d safe jump samples\n",N);
    assert(N>1000);
}
