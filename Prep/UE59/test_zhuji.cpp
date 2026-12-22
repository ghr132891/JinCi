#include "../../Source/JinCi/Zhuji.h"
#include <initializer_list>
#include <cassert>

int main()
{
    using namespace JinCi::Zhuji;
    assert(Deck(1450.,-383.,75.,600.,90.).Step==Leg::None);
    assert(Deck(1450.,-383.,89.,600.,90.).Key==0);
    assert(Deck(1450.,-181.,92.,-21.,90.).Step==Leg::None);
    assert(Deck(1450.,191.,92.,600.,-90.).Step==Leg::None);
    assert(Deck(1570.,-100.,92.,0.,90.).Key==6);
    assert(Deck(-1450.,0.,92.,0.,-90.).Key==2);
    assert(Deck(1450.,0.,92.,0.,180.).Key==4);
    assert(Deck(1450.,0.,92.,0.,0.).Key==0);
    assert(Deck(1450.,0.,992.,0.,0.).Step==Leg::None);
    assert(Deck(1450.,0.,-608.,0.,0.).Step==Leg::None);
    assert(Deck(1000.,0.,92.,0.,0.).Step==Leg::None);
    assert(Deck(1450.,406.,92.,0.,0.).Step==Leg::None);
    assert(Skirt(2390.,-484.,-607.85,90.).Key==4);
    assert(Skirt(2390.,-484.,92.,90.).Step==Leg::None);
    assert(Skirt(2390.,-1840.,-608.,90.).Step==Leg::None);
    assert(Skirt(2390.,-250.,-608.,90.).Step==Leg::None);
    assert(Skirt(-1450.,-615.,-608.,90.).Step==Leg::None);
    assert(Skirt(2390.,-525.,-608.,-90.).Key==0);
    for (double x : {-2810.,-1810.,-920.,-547.,550.,1000.,1860.,2880.})
        for (double y : {-1815.,-1100.,-422.,480.,1555.,1835.})
            for (int yaw=-180;yaw<180;++yaw)
            {
                const auto q=Skirt(x,y,-608.,yaw);
                assert(q.Step==Leg::Foot);
                if (q.Key<0) continue;
                const double a=(yaw+q.Key*45.)*.017453292519943295;
                assert(y*std::sin(a)>0.);
                const double end=x+(std::copysign(1890.,y)-y)*std::cos(a)/std::sin(a);
                assert(end*x>0.);
                const double bound=std::abs(end);
                assert(std::abs(x)>1800. ? bound>=1799. && bound<=2931. : bound>=474. && bound<=1101.);
            }
    int skipped=0;
    for (double x : {-1630.,-1450.,-1270.,1270.,1450.,1630.})
        for (double y : {-395.,-240.,-120.,-100.,0.,95.,130.,230.,362.})
            for (int yaw=-180;yaw<180;++yaw)
            {
                const auto q=Deck(x,y,92.,0.,yaw);
                assert(q.Step==(std::abs(y)>110 ? Leg::Centre : Leg::Hall));
                if (q.Key==-1) { ++skipped; continue; }
                const double a=(yaw+45.*q.Key)*.017453292519943295;
                const double dx=std::cos(a),dy=std::sin(a);
                if (q.Step==Leg::Centre)
                {
                    assert(dy*y<0.);
                    assert(std::abs(std::abs(x-y*dx/dy)-1450.)<206.);
                }
                else
                {
                    assert(dx>.9);
                    assert(std::abs(y+((x>0. ? 1780. : -1120.)-x)*dy/dx)<211.);
                }
            }
    assert(skipped>0 && skipped<6000);
}
