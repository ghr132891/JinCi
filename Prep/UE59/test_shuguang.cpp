#include "../../Source/JinCi/Xianbian.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main()
{
    using namespace JinCi::Xianbian;
    int Cases=0;
    for (double X : {-10600.,-11293.,-14740.,-21040.,-22203.,-23520.})
    for (int S : {-1,1})
    for (bool Enable : {false,true})
    {
        Visit V;
        V.Begin(true,-7300,-19350,550);
        auto Step=[&](double At,double Y)
        {
            V.Advance(At,Y*S,-7000,true,false,true,Enable);
        };
        Step(X,0);
        Step(X,320);
        assert(V.Guide(X,320*S,0,true).Path==Leg::None);
        Step(X,533);
        auto Bank=V.Guide(X,533*S,0,true);
        assert(Bank.Path==Leg::Rim && Bank.Key==(S>0 ? 6 : 2));
        Step(X,136);
        assert(V.AtRim && !V.Rejoined);
        Step(X,135);
        assert(!V.AtRim && V.Rejoined==Enable);
        Step(X,0);
        for (int A=-36;A<=36;++A)
        {
            auto H=V.Guide(X,0,A,true);
            if (!Enable) assert(H.Path==Leg::None);
            else
            {
                assert(H.Path==(X< -20000. ? Leg::Channels : Leg::Theatre));
                if (H.Key>=0)
                    assert(std::cos((A+45*H.Key)*.017453292519943295)<-.92);
                else
                    assert(std::abs(H.Turn)>.001 && std::abs(H.Turn)<=22.5);
            }
            ++Cases;
        }
        auto Back=V.Guide(X,0,360,true);
        if (Enable) assert(Back.Key==4);
        Step(X+151,0);
        assert(!V.Active && V.Guide(X+151,0,0,true).Path==Leg::None);
        V.Begin(true,-7300,-19350,550);
        Step(X,533);
        Step(X,0);
        if (X> -20000.)
        {
            Step(-15110.,0);
            assert(V.Guide(-15110.,0,0,true).Path==(Enable ? Leg::Theatre : Leg::None));
            Step(-19350.,0);
            assert(V.Guide(-19350.,0,0,true).Path==(Enable ? Leg::Print : Leg::None));
            Step(-19530.,0);
            assert(V.Guide(-19530.,0,0,true).Path==(Enable ? Leg::Channels : Leg::None));
        }
        Step(-23610.,0);
        assert(!V.Active && V.Guide(-23610.,0,0,true).Path==Leg::None);
        V.Begin(true,-7300,-19350,550);
        assert(!V.Rejoined && !V.AtRim);
    }
    std::printf("PASS %d returned views and both handoffs\n",Cases);
}
