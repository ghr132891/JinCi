#include "../../Source/JinCi/Mingliang.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi;
    using namespace JinCi::Mingliang;
    PondProgress S;
    assert(!Deployed(S,false) && !Deployed(S,true));
    assert(Apply(S,PondAction::SouthMechanism) && Deployed(S,false));
    assert(Apply(S,PondAction::NorthWinch) && Deployed(S,false));
    assert(Apply(S,PondAction::FinishDrain) && !Deployed(S,false) && Deployed(S,true));
    assert(!Deployed(OnLoad(S),false));
    assert(Read(300,-3500,992,0,90,true).Key==0);
    assert(Read(300,-3500,992,0,93,true).Key==-1);
    assert(Read(300,0,992,0,-90,true).Key==4);
    assert(Read(300,0,992,0,0,true).Key==2);
    assert(Read(100,-3350,992,0,90,true).What==Signal::CentreLine);
    assert(Read(100,-3350,992,0,90,true).Key==6);
    assert(Read(517,0,992,0,90,true).Key==2);
    assert(Read(517,0,992,0,-90,true).Key==6);
    assert(Read(415,0,992,600,90,true).What==Signal::Edge);
    assert(Read(502,0,992,-100,90,true).What==Signal::North);
    assert(Read(510,0,1110,500,90,false).What==Signal::None);
    assert(Read(300,2990,992,0,90,true).What==Signal::None);
    assert(Read(612,-660,691,300,90,false).What==Signal::Fall);
    assert(Read(1320,-1090,315,600,90,false).What==Signal::Fall);
    assert(Read(1320,-1090,315,600,90,true).What==Signal::None);
    assert(Read(630,-900,1110,300,90,false).What==Signal::None);
    assert(Read(612,-660,-600,0,90,true).What==Signal::None);
    assert(EastWalk(-2350,3270,992,0,true)==Linglan::Centre);
    assert(EastWalk(-2350,3710,992,0,true)==Linglan::Centre);
    assert(EastWalk(-2350,3500,992,20,true)==Linglan::Turn);
    assert(EastWalk(-2350,3500,992,180,true)==4);
    assert(EastWalk(-325,3500,992,0,true)==OffWalk);
    for (int X=-475;X< -325;++X)
        for (int Sign=-1;Sign<=1;Sign+=2)
            assert(EastWalk(X,3500.+16.55*Sign,992,0,true)==0);
    assert(EastWalk(-327,3500,992,0,false)==OffWalk);
    assert(EastWalk(-700,3500,250,0,true)==OffWalk);
    assert(EastWalk(-700,-3500,992,0,true)==OffWalk);
    for (int X=-2965;X<-325;X+=85)
        for (int Y=3160;Y<=3840;Y+=20)
            for (int Yaw=-180;Yaw<180;Yaw+=3)
            {
                const int Key=EastWalk(X,Y,992,Yaw,true);
                if (Key<0) continue;
                const double A=(Yaw+45.*Key)*.017453292519943295;
                assert(std::cos(A)>.65 && std::abs(Y-3500.+(-325.-X)*std::tan(A))<=174.001);
            }
    int N=0;
    for (int X=85;X<520;X+=15)
        for (int Y=-3500;Y<2920;Y+=100)
            for (int Yaw=-180;Yaw<180;++Yaw)
            {
                const auto C=Read(X,Y,992,0,Yaw,true);
                if (C.What!=Signal::North || C.Key<0) continue;
                const double A=(Yaw+C.Key*45)*.017453292519943295;
                assert(std::sin(A)>.7 && C.Metres>0.);
                assert(std::abs(X-300.+std::cos(A)/std::sin(A)*(2920-Y))<200.001);
                ++N;
            }
    std::printf("PASS %d straight approach headings and edge/hold cases\n",N);
}
