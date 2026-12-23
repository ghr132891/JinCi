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
    using JinCi::Yinpu::Doorway;
    assert(Doorway(-4280,530,502,0)==6 && Doorway(-4280,-530,502,180)==6);
    assert(Doorway(-4280,530,502,180)==2 && Doorway(-4280,-530,502,0)==2);
    assert(Doorway(-4280,175,502,0)<0 && Doorway(-4280,771,502,0)<0);
    assert(Doorway(-3890,530,502,0)<0 && Doorway(-4280,530,400,0)<0);
    for (int Angle=-180;Angle<180;++Angle)
        for (int Side : {-1,1})
            for (int Start=-5450;Start<=-3950;Start+=50)
            {
                double X=Start,Y=Side*735.;
                for (int I=0;std::abs(Y)>175.;++I)
                {
                    const int Key=Doorway(X,Y,502.,Angle);
                    assert(I<45 && Key>=0 && Key<8);
                    const double A=(Angle+Key*45.)*3.141592653589793/180.;
                    X+=20.*std::cos(A);
                    Y+=20.*std::sin(A);
                    assert(X>=-5450 && X<=-3950);
                }
            }
    std::printf("PASS 22320 doorway approaches\n");
    using JinCi::Yinpu::Descent;
    assert(Descent(-4210.,0.,502.,0.)==0 && Descent(-4210.,0.,502.,180.)==4);
    assert(Descent(-3848.,0.,502.,90.)==6 && Descent(-3848.,0.,502.,-90.)==2);
    assert(Descent(-3400.,0.,242.,0.)<0 && Descent(-4290.,351.,502.,0.)<0);
    assert(Descent(-5550.,0.,502.,0.)<0 && Descent(-4210.,0.,580.,0.)<0);
    for (int A=-180;A<180;++A)
        for (int Start=-350;Start<=350;Start+=25)
        {
            double X=-5200.,Y=Start;
            for (int I=0;X< -3400.;++I)
            {
                const int Key=Descent(X,Y,502.,A);
                assert(Key>=0 && Key<8 && I<150);
                const double Angle=(A+Key*45.)*3.141592653589793/180.;
                X+=20.*std::cos(Angle);
                Y+=20.*std::sin(Angle);
                assert(std::abs(Y)<=350.01);
            }
            assert(std::abs(Y)<90. && Arrow(X,Y,A)>=0);
        }
    std::printf("PASS 10440 sampled descents to the landing\n");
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
