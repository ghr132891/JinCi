#include "../../Source/JinCi/Rangzhu.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Rangzhu;
    const double Reach=OfferingReach(-3610.,-980.,242.,1.,-26.,-3969.,-896.,408.);
    assert(Reach>270. && Reach<292.);
    for (int Y=-1480;Y<=-380;++Y)
    {
        for (int Length:{110,205,280,408})
        {
            const double L=OfferingReach(-3610.,Y,242.,1.,-26.,-3610.-.88*Length,Y+.2*Length,Length);
            assert(L<=Length && L>=std::min(205,Length));
            if (Y<=-1390 || Y>=-440 || Length<=205) assert(L==Length);
        }
    }
    for (double Along:{-1.,-.3,0.,.48})
        assert(OfferingReach(-3610.,-980.,242.,Along,-26.,-3969.,-896.,408.)==408.);
    for (int X=2800; X<=3800; ++X)
    {
        assert(Offset(X)>=0. && Offset(X)<=118.);
        assert(std::abs(Offset(X+1)-Offset(X))<1.);
        for (int Angle=-180;Angle<=180;++Angle)
        {
            const double Along=std::sin(Angle*.017453292519943295);
            const double W=Weight(X,0.,242.,Along,-17.);
            assert(W>=0. && W<=1.);
            assert(W==Weight(X,0.,242.,-Along,-17.));
            if (std::abs(Along)<=.42 || X<=2860 || X>=3730) assert(W==0.);
            if (std::abs(Along)>=.94 && X>=3100 && X<=3490) assert(W==1.);
            assert(std::abs(W-Weight(X+1,0.,242.,Along,-17.))<.007);
        }
    }
    for (int Sign:{-1,1})
    {
        assert(Weight(3390.,1930.*Sign,240.,1.,-17.)==0.);
        assert(Weight(3390.,945.*Sign,240.,1.,-17.)==1.);
        for (double Z:{-700.,0.,520.,990.,1400.})
            assert(Weight(3390.,0.,Z,Sign,-17.)==0.);
        for (double Pitch:{-89.,-72.,36.,89.})
            assert(Weight(3390.,0.,240.,Sign,Pitch)==0.);
    }
    std::puts("Rangzhu: bilateral yaw, floor, pitch and edge continuity passed");
}
