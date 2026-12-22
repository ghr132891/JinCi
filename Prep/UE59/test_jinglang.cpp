#include "../../Source/JinCi/Xianbian.h"
#include <cassert>
#include <initializer_list>

int main()
{
    using namespace JinCi::Xianbian;
    Visit V;
    V.Begin(true,-7300);
    V.Advance(-9800,0,-7000);
    assert(!V.Active);
    for (bool Returning : {false,true})
    {
        V.Begin(Returning,-7300,-19350,550);
        V.Advance(-9850,0,-7000);
        assert(V.Active==Returning);
        assert(V.Guide(-9850,0,180).Key==(Returning ? 0 : -1));
    }
    assert(V.Guide(-10000,0,0).Path==Leg::None);
    assert(V.Guide(-19250,0,180).Key==6);
    assert(V.Guide(-19350,0,90).Key==0);
    for (int X : {-9800,-11500,-15150,-18900,-19249,-19250,-19350,-19475})
    for (int Y=-360; Y<=360; Y+=30)
    for (int A=-180; A<180; ++A)
    {
        const auto H=V.Guide(X,Y,A);
        if (H.Path==Leg::None) continue;
        assert(H.Path==(X<=-19250 ? Leg::Print : Leg::Theatre));
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)<=22.501 && H.Turn!=0.);
            continue;
        }
        const double R=(A+45.*H.Key)*.017453292519943295;
        if (H.Path==Leg::Theatre)
        {
            assert(std::cos(R)<-.92);
            assert(std::abs(Y+(-19350.-X)*std::tan(R))<=380.001);
        }
        else
        {
            const double dx=X+19350+H.Range*std::cos(R);
            const double dy=Y-550+H.Range*std::sin(R);
            assert(std::hypot(dx,dy)<175);
        }
    }
    V.Advance(-12500,0,-7000);
    V.Advance(-12345,0,-7000);
    assert(!V.Active);
    V.Begin(true,-7300,-19350,550);
    V.Advance(-12650,-440,-7000);
    assert(!V.Active);
    V.Begin(true,-7300,-19350,550);
    V.Advance(-19350,550,-7000);
    assert(V.Active);
    V.Advance(-19501,550,-7000);
    assert(!V.Active);

    // 1.266. Completing the page and walking past it both lead to the
    // channels. Turning around, or starting from the gate, must opt out.
    for (bool Taken : {true,false})
    {
        V.Begin(true,-7300,-19350,550);
        V.Advance(-19353,Taken ? 493 : 0,-7000,true,false);
        assert(V.Guide(-19353,0,180).Path==Leg::Print);
        if (Taken)
        {
            V.Advance(-19353,493,-7000,true,true);
            assert(V.Guide(-19353,493,180).Path==Leg::Centre);
            assert(V.Guide(-19353,493,180).Key==2);
            assert(V.Guide(-19353,-493,180).Key==6);
            V.Advance(-19353,239,-7000,true,true);
        }
        V.Advance(-19550,0,-7000,true,Taken);
        assert(V.Active && V.Guide(-19550,0,180).Path==Leg::Channels);
        for (int X=-19550; X>=-23600; X-=50)
        {
            V.Advance(X,0,-7000,true,Taken);
            assert(V.Guide(X,0,180).Key==0 && V.Guide(X,0,180).Range==X+23600.);
            assert(V.Guide(X,0,0).Path==Leg::None);
            for (int Y=-120; Y<=120; Y+=30)
            for (int A=-180; A<180; ++A)
            {
                const auto H=V.Guide(X,Y,A);
                if (H.Key<0) continue;
                const double R=(A+45.*H.Key)*.017453292519943295;
                assert(std::cos(R)<-.92 && std::abs(Y-H.Range*std::tan(R))<=310.001);
            }
        }
        V.Advance(-23601,0,-7000,true,Taken);
        assert(!V.Active);
    }
    V.Begin(true,-7300,-19350,550);
    V.Advance(-21500,0,-7000,true,true);
    V.Advance(-21300,0,-7000,true,true);
    assert(!V.Active);
    V.Begin(false,-7300,-19350,550);
    V.Advance(-21400,0,-7000,true,true);
    assert(!V.Active);
}
