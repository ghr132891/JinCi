#include "../../Source/JinCi/Feimo.h"
#include "../../Source/JinCi/PondWake.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Feimo;
    assert(Exit(-2830,0,92,0,.7)==4);
    assert(Exit(-2830,0,92,90,.7)==2);
    assert(Exit(2830,0,92,0,.7)==0);
    assert(Exit(2830,0,92,-90,.7)==2);
    assert(Exit(2830,0,92,180,.7)==4);
    assert(Exit(-2830,0,92,45,.7)==3);
    assert(Exit(-2830,0,92,0,2.9)<0);
    assert(Exit(-2830,380,92,0,.1)<0);
    assert(Exit(3100,0,92,0,.1)<0);
    assert(Exit(-2830,0,-602,0,.1)<0);
    assert(Exit(-2830,0,92,0,0)<0);
    assert(Exit(0,2890,92,0,.2)<0);
    int cases=0;
    for (int Side:{-1,1}) for (int Y=-350;Y<=350;Y+=50)
        for (int Facing=-180;Facing<180;Facing+=5)
        {
            const int I=Exit(2750*Side,Y,92,Facing,1.);
            assert(I>=0 && I<8);
            const double A=(Facing+45*I)*.017453292519943295;
            const double V=std::cos(A)*Side;
            assert(V>.55 && 250./V<240.*(2.-.16));
            assert(std::abs(Y+std::sin(A)*(250./V+56.))<=365.);
            ++cases;
        }
    assert(Strength(false,false,600,false)==0.);
    assert(Strength(true,false,0,true)==0.);
    assert(Strength(false,true,230,false)>0.);
    assert(Strength(true,false,600,true)>Strength(false,true,600,false));
    assert(std::abs(Lift(245.,.25)-30.625)<.001);
    assert(Lift(245.,.5)==0. && Lift(245.,.51)<0.);
    const Burst B{1.,0.,125.};
    assert(!B.Live(-1.,125.) && B.Live(.1,125.) && !B.Live(.75,125.) && !B.Live(.1,115.));
    JinCi::FPondWake Wake;
    assert(Wake.Update(-3360,0,240,125,true,true,.033f,true)==1);
    assert(!Wake.Wading && Wake.Warning && !Wake.Immersed);
    assert(Wake.Update(-3160,0,192,125,true,true,.033f,true)==2 && Wake.Wading);
    assert(Wake.Update(-2980,0,92,125,true,true,.033f,true)==0 && Wake.Immersed);
    assert(Wake.Update(-3060,0,143,125,true,true,.033f,true)==3 && !Wake.Immersed && Wake.Wading);
    Wake.Update(-3060,0,143,125,true,false,0,true);
    assert(!Wake.Active() && !Wake.Wading && !Wake.Immersed);
    std::printf("PASS %d approach angles, shallow contact and flight checks\n",cases);
}
