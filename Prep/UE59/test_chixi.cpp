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
    // The general exit cue used to recommend W straight into the pier.
    assert(Exit(-11400.,-5272.,0.).Key==0);
    assert(ArchExit(-11400.,-5272.,0.).Key==6);
    assert(ArchExit(-10615.,-5272.,0.).Key==4);
    assert(ArchExit(-10520.,-5600.,-45.).Key==1);
    assert(ArchExit(-10390.,-5530.,-45.).Section==Leg::Bend);
    assert(ArchExit(-9200.,-5530.,-45.).Section==Leg::Gate);
    assert(ArchExit(-16100.,-5530.,-45.).Section==Leg::None);
    assert(ArchExit(-11400.,-5530.,12.).Turn==-12.);
    // Sweep every starting lane on the approach, including both sides of the
    // near post. Apply the rounded mouse turn or one running frame per cue.
    int Traversals=0;
    const double Starts[] = {-12290.,-11400.,-10740.,-10615.,-10520.};
    for (double Start:Starts)
    for (double Lane=-5780.;Lane<=-4870.;Lane+=7.)
    for (double View=-180.;View<180.;View+=7.3)
    {
        auto Clear=[](double X,double Y)
        {
            return std::abs(X+10520.)>=94.5 ||
                (std::abs(Y+5272.)>=94. && std::abs(Y+5928.)>=94.);
        };
        if (!Clear(Start,Lane)) continue;
        double X=Start,Y=Lane,Yaw=View;
        for (int Step=0;Step<165 && X< -10399.;++Step)
        {
            auto H=ArchExit(X,Y,Yaw);
            assert(H.Section!=Leg::None);
            if (H.Key<0)
            {
                assert(std::abs(H.Turn)>0. && std::abs(H.Turn)<=22.501);
                Yaw+=std::round(H.Turn);
                continue;
            }
            const double R=(Yaw+45.*H.Key)*.017453292519943295;
            for (int J=0;J<4;++J)
            {
                X+=5.*std::cos(R);
                Y+=5.*std::sin(R);
                assert(Clear(X,Y));
            }
        }
        assert(X>=-10399. && std::abs(Y+5600.)<242.);
        ++Traversals;
    }
    std::printf("PASS %d arch crossings\n",Traversals);
    // At the south bend, each mouse step should continue towards one
    // opening, without switching to a reverse key as the view rotates.
    for (int X=-9400;X<=-9000;X+=25)
    for (int Y=-5775;Y<=-4870;Y+=65)
    {
        double Previous=180.;
        for (int Angle=-45;Angle<=90;Angle+=5)
        {
            auto H=LanternExit(X,Y,Angle);
            assert(H.Section==Leg::Gate && (H.Key==0 || H.Key==-1));
            if (H.Key==0) continue;
            assert(H.Turn>0. && H.Turn<Previous);
            Previous=H.Turn;
            auto Facing=LanternExit(X,Y,Angle+std::round(H.Turn));
            assert(Facing.Key==0);
        }
        assert(LanternExit(X,Y,160.).Turn<0.);
    }
    assert(LanternExit(-9200.,-4900.,90.).Key==0);
    assert(LanternExit(-9200.,-3100.,-45.).Key==3);
    assert(LanternExit(-11400.,-5272.,0.).Key==6);
    // At both edges a sideways correction must move away from the lamps.
    // Use the same integral degree shown to the player, then walk 20 cm.
    int Rejoins=0;
    for (int Side=-1;Side<=1;Side+=2)
    for (int L=201;L<=350;L+=3)
    for (int Y=-4850;Y<=-1950;Y+=145)
    for (int A=-180;A<180;A+=3)
    {
        double X=-9200.+Side*L,North=Y,Yaw=A;
        for (int Step=0;Step<10 && std::abs(X+9200.)>200.;++Step)
        {
            auto H=GatePath(X,North,Yaw);
            assert(H.Section==Leg::Rejoin);
            if (H.Key<0)
            {
                Yaw+=std::round(H.Turn);
                H=GatePath(X,North,Yaw);
            }
            assert(H.Section==Leg::Rejoin && H.Key>=0 && H.Key<8);
            const double R=(Yaw+45.*H.Key)*.017453292519943295;
            assert(std::cos(R)*Side<-.99);
            X+=20.*std::cos(R);
            North+=20.*std::sin(R);
            assert(std::abs(X+9200.)<351.);
        }
        assert(GatePath(X,North,Yaw).Section==Leg::Gate);
        ++Rejoins;
    }
    assert(GatePath(-9521.,-4450.,90.).Key==6);
    assert(GatePath(-8879.,-4450.,90.).Key==2);
    assert(GatePath(-9551.,-4450.,90.).Section==Leg::None);
    assert(GatePath(-8849.,-4450.,90.).Section==Leg::None);
    assert(GatePath(-9521.,-1900.,90.).Section==Leg::None);
    assert(GatePath(-9521.,-4870.,90.).Section==Leg::Bend);
    assert(GatePath(-9400.,-4600.,90.).Section==Leg::Gate);
    assert(GatePath(-9000.,-4600.,90.).Section==Leg::Gate);
    std::printf("PASS %d gate rejoins\n",Rejoins);
    assert(BothGates(-9521.,4450.,-90.).Key==2);
    assert(BothGates(-8879.,4450.,-90.).Key==6);
    assert(BothGates(-9166.,2608.,-90.).Key==0);
    assert(BothGates(-9551.,4450.,-90.).Section==Leg::None);
    assert(BothGates(-8849.,4450.,-90.).Section==Leg::None);
    assert(BothGates(-9521.,4870.,-90.).Section==Leg::None);
    assert(BothGates(-9521.,4870.,-90.,true).Key==2);
    assert(BothGates(-8879.,5780.,-90.,true).Key==6);
    assert(BothGates(-9551.,5530.,-90.,true).Section==Leg::None);
    assert(BothGates(-8849.,5530.,-90.,true).Section==Leg::None);
    assert(BothGates(-9521.,5781.,-90.,true).Section==Leg::None);
    assert(BothGates(-9521.,-5530.,90.,true).Section==Leg::Bend);
    assert(BothGates(-9200.,1900.,-90.).Section==Leg::None);
    assert(BothGates(-9200.,5781.,-90.).Section==Leg::None);
    assert(BothGates(-10520.,5600.,-90.).Section==Leg::None);
    assert(BothGates(-16100.,2500.,-90.).Section==Leg::None);
    for (int X=-9550;X<=-8850;X+=25)
        for (int Y=1901;Y<=5780;Y+=97)
            for (int Yaw=-180;Yaw<180;++Yaw)
            {
                const auto North=BothGates(X,Y,Yaw);
                const auto Extended=BothGates(X,Y,Yaw,true);
                if (Y>=4870 && std::abs(X+9200)>200)
                {
                    assert(North.Section==Leg::None);
                    const auto Inner=GatePath(X,-4450.,Yaw);
                    assert(Extended.Section==Leg::Rejoin && Extended.Key==Inner.Key && Extended.Turn==Inner.Turn);
                    continue;
                }
                assert(Extended.Section==North.Section && Extended.Key==North.Key && Extended.Turn==North.Turn);
                const auto South=GatePath(X,-Y,-Yaw);
                assert(North.Section==South.Section && North.Section!=Leg::None);
                assert(North.Key==(South.Key<0 ? -1 : (8-South.Key)%8));
                assert(North.Turn==-South.Turn);
            }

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
