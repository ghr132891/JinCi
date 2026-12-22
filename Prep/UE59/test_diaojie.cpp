#include "../../Source/JinCi/Diaojie.h"
#include "../../Source/JinCi/Zhejie.h"
#include "FishPondRules.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main()
{
    using namespace JinCi;
    using namespace Diaojie;
    constexpr auto Top=Zhejie::Runs[0];
    constexpr double Drop=Top.Steps*Zhejie::Rise;
    static_assert(Top.Z-Drop==Zhejie::TurnZ && Top.X+Top.DX==1125.);
    static_assert(Degrees(-1.,false)==Raised && Degrees(0.,true)==0.);
    static_assert(Degrees(1.,false)==0. && Degrees(2.,true)==0.);
    static_assert(!CanReturn(994.,2300.,1066.) && !CanReturn(995.,2300.,1150.));
    static_assert(!CanReturn(1000.,2330.,900.) && !CanReturn(1000.,2200.,1066.));
    for (int X=995;X<=1080;++X)
    for (int Y=2210;Y<=2400;++Y)
    {
        assert(CanReturn(X,Y,1066.));
        const double Time=(X-926.)*FlightTime/(X-300.);
        const double Rise=(900.+100.-1160.)*Time/FlightTime+490.*Time*(FlightTime-Time);
        assert(Rise>120.);
    }
    PondProgress P;
    assert(!Apply(P,PondAction::NorthWinch));
    assert(Apply(P,PondAction::SouthMechanism) && Apply(P,PondAction::NorthWinch));
    assert(!Apply(P,PondAction::ArmPillar));
    for (int Hz:{30,60,120,144})
    {
        double Last=Raised;
        for (int I=0;I<Hz*7/2;++I)
        {
            const double A=Degrees(I/(3.5*Hz),Routes(P).UpperVent);
            assert(A>0. && A<=Last && (Last-A)*Hz<46.);
            const double R=A*.017453292519943295;
            const double X=Top.DX*std::cos(R)-Drop*std::sin(R);
            const double Z=-Top.DX*std::sin(R)-Drop*std::cos(R);
            assert(std::abs(std::hypot(X,Z)-std::hypot(Top.DX,Drop))<1.e-6);
            assert(X<0. && Top.X+X>1015. && Top.Z+Z>Zhejie::TurnZ);
            if (!I) assert(Z>480. && X> -300.);
            Last=A;
        }
    }
    assert(Apply(P,PondAction::FinishDrain) && Routes(P).UpperVent);
    assert(Degrees(.1,Routes(P).UpperVent)==0.);
    std::puts("PASS diaojie locked, 30/60/120/144 Hz, landing and restored exposure");
}
