#include "../../Source/JinCi/Houquan.h"
#include <cassert>
using namespace JinCi::Houquan;
int main()
{
    for (int i=0;i<=6400;++i)
    {
        double x=Start+i;
        assert(OnWalk(x,Y,Level(x)) && !Missed(x,Y,Level(x)+90,true));
        assert(std::abs(Level(x+1)-Level(x))<.42);
        if (x>=5855 && x<=6025) assert(Level(x)>865.);
        if (x>Door+35.) assert(Missed(x,Y,Level(x)+90,false));
    }
    assert(!Missed(Door-50,Y,Top+90,false));
    assert(!Missed(5400,Y,0,true));
    assert(Missed(8000,Y+260,Level(8000)-100,true));
    assert(!Missed(8000,0,-1000,true));
    assert(!OnWalk(End,Y+Half+1,Foot));
}
