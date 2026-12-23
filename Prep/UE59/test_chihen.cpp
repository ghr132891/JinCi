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
    assert(CentreKey(1870.,55.,-607.85,90.)==6);
    assert(CentreKey(2210.,-55.,-607.85,90.)==2);
    assert(CentreKey(-1870.,55.,-607.85,90.)==2);
    assert(CentreKey(1870.,85.,-607.85,90.)==-1);
    assert(CentreKey(1870.,55.,92.15,90.)==-1);
    assert(CentreKey(2040.,55.,-607.85,90.)==-1);
    assert(MouseTurn(2040.,55.,-608.,110.)==-1);
    assert(MouseTurn(2040.,-55.,-608.,70.)==1);
    assert(MouseTurn(1870.,55.,-608.,105.)==-1);
    assert(MouseTurn(1870.,55.,-608.,90.)==0);
    assert(MouseTurn(1870.,55.,92.,105.)==0);
    assert(MouseTurn(1870.,81.,-608.,105.)==0);
    int turns=0;
    int shifts=0;
    for (int sign:{-1,1})
    for (int x=1795;x<=2285;x+=5)
    for (int y=-90;y<=90;y+=10)
    for (int yaw=-180;yaw<180;yaw+=2)
    {
        const int k=CentreKey(sign*x,y,-607.85,yaw);
        const int turn=MouseTurn(sign*x,y,-607.85,yaw);
        if (turn)
        {
            assert(k<0 && Passage(sign*x,y,-607.85,yaw)==-1);
            assert(x>=1800 && x<=2280 && std::abs(y)<=80);
            int a=yaw;
            for (int i=0;i<23 && MouseTurn(sign*x,y,-607.85,a);++i)
            {
                assert(MouseTurn(sign*x,y,-607.85,a)==turn);
                a+=turn;
            }
            assert(Passage(sign*x,y,-607.85,a)>=0 || CentreKey(sign*x,y,-607.85,a)>=0);
            ++turns;
        }
        if (k<0) continue;
        const double a=(yaw+45.*k)*.017453292519943295;
        const double dx=sign*(2040.-x);
        assert(dx*std::cos(a)>0. && (x<1940 || x>2140) && x>=1800 && x<=2280);
        assert(std::abs(y)<=80 && std::abs(y+dx*std::tan(a))<=80.0001);
        ++shifts;
    }
    assert(shifts>100000 && turns>10000);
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
