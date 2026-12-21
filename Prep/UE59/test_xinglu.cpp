#include "../../Source/JinCi/Xinglu.h"
#include <cassert>
#include <cstdio>
using JinCi::FXinglu;

int main()
{
    for (int Fps : {30,60,120,144})
    {
        const double Dt=1./Fps;
        FXinglu Road;
        assert(!Road.Hint() && !Road.Tick(Dt));
        assert(!Road.Strike(0,false,0,0) && Road.Strike(0,true,0,0));
        assert(Road.Kick(0,0,false)==0 && Road.Hint()==1);
        assert(!Road.Strike(0,true,1,0) && !Road.Strike(1,true,2,3));
        assert(Road.Tick(0)==0 && Road.Wave[0].Age==0 && Road.Show==1.35);
        for (int I=0;I<Fps/4;++I) assert(Road.Tick(Dt)==1);
        assert(Road.Wave[0].Lift()>.3 && Road.Wave[0].Lift()<=1.);
        assert(!Road.Strike(0,false,0,0) && Road.Strike(0,true,40,0));
        assert(Road.Kick(40,0,true)==1 && Road.Hint()==2);
        assert(Road.Tick(Dt)==3 && Road.Wave[1].Lift()<=.21);
        assert(!Road.Strike(1,false,0,0) && Road.Strike(1,true,82,0));
        assert(Road.Kick(82,0,true)==2 && Road.Hint()==3);
        assert(Road.Kick(120,0,false)==3 && Road.Hint()==1 && Road.Soft==0);
        for (int I=4;I<12;++I) assert(Road.Kick(I*64,0,true)==I%6);
        assert(Road.Tick(Dt)==63);
        for (int I=0;I<Fps/2;++I) Road.Tick(Dt);
        for (const auto& W:Road.Wave) assert(W.Lift()==0. && W.Age<0.);
        assert(Road.Tick(Dt)==0 && Road.Hint()==3);
        for (int I=0;I<Fps;++I) Road.Tick(Dt);
        assert(!Road.Hint() && !Road.Soft);
    }
    puts("PASS Xinglu foot contacts, timing, quiet steps, pause and clearing");
}
