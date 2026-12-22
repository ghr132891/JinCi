#include "../../Source/JinCi/Chixi.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Chixi;
    assert(Exit(-16100.,-5530.,-45.).Section==Leg::None);
    assert(Exit(-15838.,-5530.,-45.).Key==1);
    assert(Exit(-15838.,-4900.,-45.).Section==Leg::None);
    assert(Exit(-15400.,-5530.,-45.).Key==1);
    assert(Exit(-15400.,-5530.,180.).Key==4);
    assert(Exit(-15000.,-5530.,17.).Turn==-17.);
    assert(Exit(-9200.,-5530.,-45.).Key==3);
    assert(Exit(-9200.,-3000.,90.).Key==0);
    assert(Exit(-9200.,-1900.,0.).Section==Leg::None);
    assert(Exit(-10600.,-4850.,0.).Section==Leg::None);
    assert(Exit(-14100.,-6100.,0.).Section==Leg::None);
    int N=0;
    for (int X=-15900;X<=-9000;X+=100)
    for (int Y=-5780;Y< -1900;Y+=90)
    for (int A=-180;A<180;++A)
    {
        auto H=Exit(X,Y,A);
        if (H.Section==Leg::None) continue;
        double Yaw=A;
        if (H.Key<0)
        {
            assert(H.Turn!=0. && std::abs(H.Turn)<=22.5);
            Yaw+=H.Turn;
            H=Exit(X,Y,Yaw);
        }
        assert(H.Key>=0 && H.Key<8);
        const double R=(Yaw+H.Key*45.)*.017453292519943295;
        if (H.Section==Leg::Pools)
        {
            const double End=Y+(-9200.-X)*std::tan(R);
            assert(std::cos(R)>.92 && End>=-5780.001 && End<=-4869.999);
        }
        else
        {
            const double End=X+(-1900.-Y)*std::cos(R)/std::sin(R);
            assert(std::sin(R)>.92 && std::abs(End+9200.)<=200.001);
        }
        ++N;
    }
    std::printf("PASS %d south pool and exit headings\n",N);
}
