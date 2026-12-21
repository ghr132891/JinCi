#include <initializer_list>
#include "../../Source/JinCi/TileEcho.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi;
    for (int Fps : {30,60,120,144})
    {
        const double Dt=1./Fps;
        FTileEcho Practice;
        auto Take=[&](int Cell,bool Quiet=true,bool In=true)
        {
            Practice.Advance(Dt,Cell,Quiet,In,-16100.,5869.);
        };
        Take(-1);
        assert(!Practice.Count && !Practice.Learned && !Practice.SoundFor);
        Take(5);
        Take(6);
        Take(5);
        assert(Practice.Count==2 && !Practice.Learned);
        Take(7,false);
        assert(!Practice.Count && !Practice.Learned && !Practice.LastQuiet);
        Take(7);
        Take(-1,true,false);
        assert(!Practice.Count && !Practice.SoundFor);
        Take(7);
        Take(-1);
        Take(8);
        assert(Practice.Count==2 && !Practice.Learned);
        Take(9);
        assert(Practice.Learned && Practice.Count==3);
        Take(-1,true,false);
        assert(!Practice.Count && Practice.Learned);
        for (int I=0; I<Fps; ++I) Take(-1);
        assert(!Practice.Advance(Dt,-1,false,false,0.,0.));
        for (const auto& W:Practice.Wave) assert(W.Age<0. && W.Lift()==0.);
        FTileEcho Slow,Loud;
        double Peak=0.;
        for (int I=0; I<Fps; ++I)
        {
            const int Cell=I==0 ? 7 : -1;
            Slow.Advance(Dt,Cell,true,true,-16100.,5869.);
            Loud.Advance(Dt,Cell,false,true,-16100.,5869.);
            const double A=Slow.Wave[0].Lift(), B=Loud.Wave[0].Lift();
            assert(std::abs(A-B*.16/.78)<1e-6);
            Peak=std::fmax(Peak,B);
        }
        assert(Peak>.99 && Peak<=1.000001 && !Loud.SoundFor);
        assert(Slow.Count==1 && !Slow.Learned);
        const int Cursor=Slow.Cursor;
        assert(!Slow.Advance(0.,2,true,true,-16100.,5869.) && Slow.Cursor==Cursor);
        std::printf("PASS %d Hz, distinct tiles, reset, freeze and motion ratio\n",Fps);
    }
}
