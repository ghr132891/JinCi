#include "../../Source/JinCi/Zhuji.h"
#include <initializer_list>
#include <cassert>

int main()
{
    using namespace JinCi::Zhuji;
    assert(FinishingApproach(-3207.,111.,212.,0.,-600.));
    assert(!FinishingApproach(-3207.,111.,212.,0.,0.));
    assert(!FinishingApproach(-3207.,111.,212.,0.,600.));
    assert(!FinishingApproach(-3207.,111.,212.,60.,-600.));
    assert(!FinishingApproach(-3207.,100.,212.,0.,-600.));
    assert(!FinishingApproach(-3207.,111.,92.,0.,-600.));
    assert(!FinishingApproach(-3080.,111.,212.,0.,-600.));
    // Replay the handoff at the measured north landing height. A slow
    // approach, a reversal or a diagonal turn must release the fast cue.
    for (double y : {370.,331.17,131.17,111.17,100.01})
    {
        for (double vx : {-59.,0.,59.})
            assert(FinishingApproach(-3206.91,y,212.15,vx,-360.));
        for (double vy : {-359.,-180.,0.,180.,600.})
            assert(!FinishingApproach(-3206.91,y,212.15,0.,vy));
        for (double vx : {-425.,-60.,60.,425.})
            assert(!FinishingApproach(-3206.91,y,212.15,vx,-425.));
    }
    for (int yaw=-180;yaw<180;++yaw)
    {
        const auto moving=West(-3206.91,131.17,212.15,yaw);
        const auto centre=West(-3206.91,-.36,212.15,yaw);
        const auto deck=West(-2884.99,-.36,92.15,yaw);
        assert(moving.Step==Leg::Centre);
        assert(centre.Step==Leg::Hall && deck.Step==Leg::Hall && centre.Key==deck.Key);
        assert(std::sin((yaw+45.*moving.Key)*.017453292519943295)<-.92);
        assert(std::cos((yaw+45.*deck.Key)*.017453292519943295)>.92);
    }
    assert(WestApproach(-3207.,1050.,242.,-90.)==0);
    assert(WestApproach(-3207.,370.,242.,-90.)==-1);
    assert(WestApproach(-3207.,1300.1,242.,-90.)==-1);
    assert(WestApproach(-3080.,1050.,242.,0.)==-1);
    assert(WestApproach(-3480.1,1050.,242.,0.)==-1);
    assert(WestApproach(-3207.,1050.,209.,0.)==-1);
    assert(WestApproach(-3207.,1050.,311.,0.)==-1);
    for (int yaw=-180;yaw<180;++yaw)
        for (int start=-3480;start< -3080;start+=7)
        {
            double x=start,y=1300.;
            for (int step=0;y>370.;++step)
            {
                const int key=WestApproach(x,y,242.,yaw);
                assert(key>=0 && key<8 && step<120);
                const double angle=(yaw+key*45.)*.017453292519943295;
                const double dy=std::sin(angle)*20.;
                assert(dy<0.);
                x+=std::cos(angle)*20.;
                y+=dy;
                assert(x>=-3480. && x< -3080.);
            }
            assert(West(x,y,242.,yaw).Step==Leg::Centre);
        }
    assert(Deck(1450.,-383.,75.,600.,90.).Step==Leg::None);
    assert(Deck(1450.,-383.,89.,600.,90.).Key==0);
    assert(Deck(1450.,-181.,92.,-21.,90.).Step==Leg::None);
    assert(West(-3370.,330.,242.,180.).Key==2);
    assert(West(-3370.,0.,242.,180.).Key==4);
    assert(West(-3370.,0.,242.,0.).Key==0);
    assert(West(-2870.,0.,990.,0.).Step==Leg::None);
    assert(West(-2400.,0.,-608.,0.).Step==Leg::None);
    assert(West(-2400.,270.,92.,0.).Step==Leg::None);
    assert(West(-1670.,0.,92.,0.).Step==Leg::None);
    for (int A=-180;A<180;++A)
        for (int Start=-350;Start<=350;Start+=25)
        {
            double X=-3350.,Y=Start;
            for (int I=0;X< -1670.;++I)
            {
                const auto Tip=West(X,Y,X< -3000.?242.:92.,A);
                assert(Tip.Step!=Leg::None && I<160);
                const double Angle=(A+Tip.Key*45.)*.017453292519943295;
                X+=20.*std::cos(Angle);
                Y+=20.*std::sin(Angle);
                if (X> -3050.) assert(std::abs(Y)<160.);
            }
        }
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
