#include "../../Source/JinCi/Xianbian.h"
#include <cassert>
#include <initializer_list>
#include <cstdio>

int main()
{
    using namespace JinCi::Xianbian;
    int Keys=0,Turns=0;
    for (double X : {-10600.,-12650.,-14740.,-21040.,-22200.,-23520.})
    for (int S : {-1,1})
    {
        Visit V;
        V.Begin(true,-7300,-19350,550);
        V.Advance(X,0,-7000,true,false,true);
        V.Advance(X,S*365,-7000,true,false,true);
        assert(V.Guide(X,S*365,180).Key==(S>0 ? 2 : 6));
        for (int Y=355; Y<=640; Y+=5)
        {
            V.Advance(X,S*Y,-7000,true,false,true);
            for (int A=-180; A<180; ++A)
            {
                const auto Previous=V.Guide(X,S*Y,A);
                const auto H=V.Guide(X,S*Y,A,true);
                if (std::cos(A*.017453292519943295)>.8)
                    assert(Previous.Path==Leg::None);
                else
                    assert(Previous.Path==H.Path && Previous.Key==H.Key && Previous.Turn==H.Turn);
                assert(H.Path==Leg::Rim && H.Range==Y);
                if (H.Key<0)
                {
                    assert(std::abs(H.Turn)<=22.501 && std::abs(H.Turn)>0.);
                    ++Turns;
                    continue;
                }
                const double Angle=(A+45.*H.Key)*.017453292519943295;
                assert(S*std::sin(Angle)<-.98);
                assert(std::abs(Y*std::cos(Angle)/std::sin(Angle))<=55.001);
                ++Keys;
            }
        }
        V.Advance(X,S*153,-7000,true,false,true);
        assert(V.Guide(X,S*153,180).Path==Leg::Rim);
        V.Advance(X,S*95,-7000,true,false,true);
        V.Advance(X,0,-7000,true,false,true);
        auto Forward=V.Guide(X,0,180);
        assert(V.Guide(X,0,0,true).Path==Leg::None);
        assert(Forward.Key==0 && Forward.Path==(X< -20000. ? Leg::Channels : Leg::Theatre));
        V.Advance(X+160,0,-7000,true,false,true);
        assert(!V.Active);
        V.Begin(true,-7300,-19350,550);
        V.Advance(X,S*660,-7000,true,false,true);
        assert(!V.Active);
        V.Begin(true,-7300,-19350,550);
        V.Advance(X,S*425,-7000,true,false,false);
        assert(!V.Active);
        V.Begin(false,-7300,-19350,550);
        V.Advance(X,S*400,-7000,true,false,true);
        assert(!V.Active);
    }
    assert(Keys && Turns && Keys+Turns==6*2*58*360);
    std::printf("PASS %d lateral keys and %d turn cues\n",Keys,Turns);
}
