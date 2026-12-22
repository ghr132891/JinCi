#include "../../Source/JinCi/Chengbo.h"
#include <cassert>

int main()
{
    using JinCi::Chengbo::Escape;
    for (int End:{-1,1})
    for (int K=0;K<8;++K)
    {
        const double Yaw=End*90.-K*45.;
        const auto Cue=Escape(300.,End*2646.,992.,0.,Yaw,true);
        assert(!Cue.Inward && Cue.Key==K);
        assert(Escape(300.,End*2646.,992.,0.,Yaw,false).Key==-1);
        assert(Escape(300.,End*2646.,940.,0.,Yaw,true).Key==-1);
        assert(Escape(300.,End*100.,992.,0.,Yaw+20.,true).Key==-1);
        for (int Side:{-1,1})
        {
            const auto Edge=Escape(300.+Side*195.,End*1640.,992.,0.,Yaw,true);
            assert(Edge.Inward && Side*std::cos((Yaw+45.*Edge.Key)*.017453292519943295)<-.92);
            const double X=300.+Side*129.;
            assert(Escape(X,End*900.,992.,Side*410.,Yaw,true).Inward);
            assert(!Escape(X,End*900.,992.,-Side*410.,Yaw,true).Inward);
            assert(!Escape(X,End*3010.,992.,Side*410.,Yaw,true).Inward);
        }
    }
    // Only recommend a straight retreat if the line stays on the deck.
    for (int X=111;X<490;X+=7)
    for (int Y=-2915;Y<=2915;Y+=53)
    for (int A=0;A<360;A+=3)
    {
        const auto Cue=Escape(X,Y,992.,0.,A,true);
        if (Cue.Key<0 || Cue.Inward) continue;
        const double Theta=(A+45.*Cue.Key)*.017453292519943295;
        const double Distance=((Y<0 ? -3050. : 3050.)-Y)/std::sin(Theta);
        assert(Distance>0. && std::abs(X+Distance*std::cos(Theta)-300.)<190.001);
    }
}
