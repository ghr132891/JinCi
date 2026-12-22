#include "../../Source/JinCi/Fengjin.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main()
{
    using namespace JinCi::Fengjin;
    Hold Next;
    for (int Site : {0,1})
    {
        assert(Advance({},Next,5,.03,Site,true,true,321.,0.,1.,500.,false)==Result::Cancel);
        assert(Advance({},Next,5,.03,Site,true,true,240.,120.,1.,500.,false)==Result::Cancel);
        assert(Advance({},Next,5,.03,Site,true,true,240.,-120.,1.,500.,false)==Result::Cancel);
        assert(Advance({},Next,5,.03,Site,true,true,320.,0.,1.,500.,false)==Result::Wait);
        const Hold Prior=Next;
        assert(Advance(Prior,Next,6,.03,Site,false,false,230.,0.,1.,500.,true)==Result::Cancel);
        assert(Advance(Prior,Next,6,.03,Site,false,true,230.,0.,1.,500.,false)==Result::Cancel);
        assert(Advance(Prior,Next,7,.03,Site,false,true,230.,0.,1.,500.,true)==Result::Cancel);
        assert(Advance(Prior,Next,6,.19,Site,false,true,230.,0.,1.,500.,true)==Result::Cancel);
        assert(Advance(Prior,Next,6,.03,Site,false,true,230.,0.,.3,500.,true)==Result::Cancel);
        assert(Advance(Prior,Next,6,.03,Site,false,true,230.,0.,1.,-300.,true)==Result::Cancel);
        assert(Advance(Prior,Next,6,.03,1-Site,false,true,230.,0.,1.,500.,true)==Result::Cancel);
        assert(Next.Site==-1);
        for (int Fps : {24,30,60,90,120,144})
        {
            Hold State;
            int Count=0;
            for (int I=0;I<Fps/3;++I)
            {
                const double D=320.-600.*I/Fps;
                if (Advance(State,State,I,1./Fps,Site,I==0,true,D,0.,1.,600.,D<240.)==Result::Launch)
                {
                    assert(D<240. && 320.-600.*(I-1)/Fps>=240.);
                    ++Count;
                }
            }
            assert(Count==1);
        }
    }
    std::puts("PASS 2 vents, 6 frame rates, interrupted holds and interaction priority");
}
