#include "../../Source/JinCi/Xianbian.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main()
{
    using namespace JinCi::Xianbian;
    Visit V;
    assert(V.Guide(-7300,0,180).Path==Leg::None);
    V.Begin(true,-7300);
    assert(V.Guide(-7300,0,180).Key==0);
    assert(V.Guide(-7300,0,0).Path==Leg::None);
    assert(V.Guide(-9150,0,180).Path==Leg::Junction);
    assert(V.Guide(-9150,450,180).Path==Leg::North);
    assert(V.Guide(-9150,-450,180).Path==Leg::South);
    assert(V.Guide(-9150,0,180).Key==6);
    assert(V.Guide(-9150,0,158).Key<0);
    for (int X=-9750;X<=-9000;X+=25)
    for (int Y=-200;Y<=200;Y+=100)
    for (int A=-180;A<180;++A)
    {
        const auto H=V.Guide(X,Y,A);
        if (H.Key<0) continue;
        assert(H.Path==Leg::Junction);
        const double R=(A+45.*H.Key)*.017453292519943295;
        assert(std::sin(R)>.92);
        for (int Door:{-2700,2700})
            assert(std::abs(X+9200.+(Door-Y)*std::cos(R)/std::sin(R))<350.001);
    }
    for (double S:{-1.,1.})
    {
        V.Begin(true,-7300);
        V.Advance(-9200,0,-7000);
        V.Advance(-9200,S*1900,-7000);
        V.Advance(-9200,S*1725,-7000);
        assert(V.Active);
        V.Advance(-9200,S*1700,-7000);
        assert(!V.Active);
        V.Begin(true,-7300);
        V.Advance(-9200,S*4800,-7000);
        assert(!V.Active);
    }
    V.Begin(true,-7300);
    V.Advance(-7240,0,-7000);
    assert(!V.Active);
    V.Begin(true,-7300);
    V.Advance(-9200,0,-7000);
    V.Advance(-8990,0,-7000);
    assert(!V.Active);
    V.Begin(true,-7300);
    int N=0;
    for (int X=-8990;X<=-7300;X+=10)
    for (int Y=-200;Y<=200;Y+=20)
    for (int A=-180;A<180;++A)
    {
        auto H=V.Guide(X,Y,A);
        if (H.Path==Leg::None) continue;
        assert(H.Path==Leg::Avenue);
        double Yaw=A;
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)<=22.5001 && H.Turn!=0.);
            Yaw+=H.Turn;
            H=V.Guide(X,Y,Yaw);
        }
        assert(H.Key>=0 && H.Key<8);
        double R=(Yaw+H.Key*45.)*.017453292519943295;
        assert(std::cos(R)<-.92 && std::abs(Y+(-9200.-X)*std::tan(R))<200.001);
        ++N;
    }
    std::printf("PASS %d revisit directions and turnarounds\n",N);
}
