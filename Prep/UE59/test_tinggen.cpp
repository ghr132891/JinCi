#include "../../Source/JinCi/Tinggen.h"
#include <initializer_list>
#include <cassert>
using namespace JinCi::Tinggen;

int main()
{
    auto guide=[](double X,double Y,double Z,double Yaw=90.,bool Known=false,bool Read=false,double VY=0.){
        return Guide(X,Y,Z,Yaw,Known,Read,1720.,-1900.,VY);
    };
    const auto Search=guide(2600,-2540,-608);
    assert(Search.State==Cue::Rubbing && Search.Key==1 && Search.Metres>10.8 && Search.Metres<10.9);
    assert(guide(1570,-1940,-608,90,false,true).State==Cue::Read);
    assert(guide(1570,-1940,-608,90,true,true).State==Cue::Climb);
    assert(guide(1720,-1900,-608,90,true,true).State==Cue::Foot);
    assert(guide(1720,-1900,-608,90,true,true).Key==2);
    assert(guide(2600,-2540,-608,90,true).State==Cue::Foot);
    assert(guide(2600,-1500,-608).State==Cue::None);
    assert(guide(1450,-1400,-608).State==Cue::None);
    assert(guide(1450,-1810,92).State==Cue::None);
    assert(guide(1450,-300,-12).State==Cue::None);
    assert(guide(1570,-1838.21,-594.14,90,true).State==Cue::Climb);
    assert(guide(1570,-1880,-608,72,true).Key==-1);
    assert(guide(1450,-1730,-547,72.).Key==-1);
    assert(TurnOnStairs(guide(1570.,-1880.,-608.,72.,true),1570.,72.)==1);
    assert(TurnOnStairs(guide(1570.,-1880.,-608.,110.,true),1570.,110.)==-1);
    assert(TurnOnStairs(guide(1570.,-1880.,-608.,90.,true),1570.,90.)==0);
    assert(TurnOnStairs(guide(1570.,-1880.,-608.,72.,false,true),1570.,72.)==0);
    assert(TurnOnStairs({Cue::Canal},1605.,110.)==0);
    assert(TurnOnStairs({Cue::Climb},1655.,110.)==0);
    int steers=0;
    for (int x : {-1654,-1650,-1570,-1450,-1330,-1250,-1246,1246,1250,1330,1450,1570,1650,1654})
    for (int side : {-1,1})
    for (int step=0;step<=23;++step)
    for (int yaw=-180;yaw<=180;++yaw)
    for (bool down : {false,true})
    {
        auto at=[&](int a) {
            return guide(x,side*(1810.-60.*step),-580.+28.*step,a,true,false,down ? side*420. : 0.);
        };
        const auto advice=at(yaw);
        const int turn=TurnOnStairs(advice,x,yaw);
        if (!turn) continue;
        assert(advice.Key==-1 && advice.State!=Cue::None);
        int a=yaw;
        for (int i=0;i<23 && at(a).Key<0;++i)
        {
            assert(TurnOnStairs(at(a),x,a)==turn);
            a+=turn;
        }
        assert(at(a).Key>=0 && at(a).State==advice.State);
        ++steers;
    }
    assert(steers>100000);
    for (int X : {-1450,1450})
        for (int Sign : {-1,1})
        {
            const double Yaw=-Sign*90.;
            assert(guide(X,Sign*2600,-608,Yaw,true).State==Cue::Foot);
            if (X!=1450 || Sign!=-1) assert(guide(X,Sign*2600,-608,Yaw).State==Cue::Foot);
            for (int K=0;K<8;++K)
                for (int Step=0;Step<24;++Step)
                {
                    auto A=guide(X,Sign*(1810.-60.*Step),-580.+28.*Step,Yaw-45.*K,true);
                    assert(A.State==Cue::Climb && A.Key==K);
                    assert(std::abs(A.Metres-(15.1-.60*Step))<.001);
                    auto B=guide(X,Sign*(1810.-60.*Step),-580.+28.*Step,Yaw+180.-45.*K,true,false,Sign*420.);
                    const bool Canal=X>0 && Sign>0;
                    assert(B.State==(Canal ? Cue::Canal : Cue::Descend) && B.Key==K);
                    assert(std::abs(B.Metres-((Canal ? 3.2 : .3)+.60*Step))<.001);
                }
        }
}
