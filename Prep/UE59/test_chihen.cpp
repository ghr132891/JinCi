#include "../../Source/JinCi/Chihen.h"
#include <cassert>
#include <initializer_list>

int main()
{
    using namespace JinCi::Chihen;
    assert(Passage(2060.,55.,-608.,90.)==0);
    assert(Passage(2060.,-55.,-608.,90.)==4);
    assert(Passage(2060.,55.,-608.,-90.)==4);
    assert(Passage(2060.,410.,-608.,90.)==-2);
    assert(Passage(2060.,55.,92.,90.)==-2);
    assert(Passage(1450.,55.,-608.,90.)==-2);
    for (double x : {743.,850.,1160.,1750.,1800.,2280.,2650.,2740.})
        assert(Passage(x,55.,-608.,90.)<0);
    int walks=0;
    for (auto lane:Lanes)
        for (double sign : {-1.,1.})
            for (double x=lane.Min;x<=lane.Max;x+=10.)
                for (double y : {-409.,-210.,-35.,0.,140.,405.})
                    for (int yaw=-180;yaw<180;yaw+=3)
                    {
                        const int key=Passage(sign*x,y,-608.,yaw);
                        if (key<0) continue;
                        ++walks;
                        const double a=(yaw+key*45.)*.017453292519943295;
                        assert((y<0. ? -1. : 1.)*std::sin(a)>.91);
                        const double end=x+sign*((y<0. ? -410. : 410.)-y)*std::cos(a)/std::sin(a);
                        assert(end>=lane.Min-.001 && end<=lane.Max+.001);
                        for (double at : {x,end})
                        {
                            for (double mesh : {255.,743.,1160.,1800.,2280.,2740.})
                                assert(std::abs(at-mesh)>84.+35.);
                            for (double box : {850.,1750.,2650.})
                                assert(std::abs(at-box)>57.5+35.);
                        }
                    }
    assert(walks>10000);
}
