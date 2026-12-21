#include "../../Source/JinCi/Yinpu.h"
#include <cassert>
#include <cstdio>

static int Arrow(double X,double Y,double Yaw,double Z=242.)
{
    return JinCi::Yinpu::Bearing(X,Y,Z,Yaw,-3210.,-910.);
}
int main()
{
    assert(Arrow(-3340.,0.,0.)==6);
    assert(Arrow(-3340.,0.,180.)==2);
    assert(Arrow(-3340.,0.,-90.)==0);
    assert(Arrow(-3340.,0.,90.)==4);
    assert(Arrow(-3210.,-910.,0.)<0);
    assert(Arrow(-3210.,0.,0.)<0);
    assert(Arrow(-4500.,0.,0.)<0);
    assert(Arrow(-3290.,0.,0.,890.)<0);
    assert(Arrow(-3290.,0.,0.,120.)<0);
    assert(Arrow(-3200.,-1500.,0.)<0);
    using JinCi::Yinpu::FollowingBank;
    assert(FollowingBank(-3340.,-200.,0.,0.,180.));
    assert(FollowingBank(-3340.,-200.,0.,-600.,0.));
    assert(!FollowingBank(-3340.,-200.,260.,0.,180.));
    assert(!FollowingBank(-3310.,0.,0.,0.,0.));
    assert(!FollowingBank(-3140.,-200.,0.,-240.,180.));
    assert(!FollowingBank(3340.,-200.,0.,-240.,180.));
    int Runs=0;
    for (int A=-180;A<180;++A)
        for (int I=-3640;I<=-3250;I+=65)
            for (int J=-400;J<=630;J+=100)
            {
                double X=I,Y=J;
                int Moves=0;
                while (std::hypot(X+3210.,Y+910.)>=240.)
                {
                    const int Key=Arrow(X,Y,A);
                    assert(Key>=0 && Key<8);
                    const double Angle=(A+Key*45.)*3.141592653589793/180.;
                    X+=20.*std::cos(Angle);
                    Y+=20.*std::sin(Angle);
                    assert(X<=-3250.+.0001 || Y<=-460.);
                    assert(++Moves<120);
                }
                ++Runs;
            }
    std::printf("PASS %d sampled paths to first wind eye at 20 cm intervals\n",Runs);
}
