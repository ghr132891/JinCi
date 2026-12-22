#include "../../Source/JinCi/Xianbian.h"
#include "../../Source/JinCi/Zhongbai.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main()
{
    using namespace JinCi::Xianbian;
    int cases=0;
    for (int side : {-1,1})
    for (int range=461;range<780;++range)
    for (bool lock : {false,true})
    {
        Visit v;
        v.Begin(true,-7300.,-19350.,550.);
        auto step=[&](double x,double y,bool target)
        {
            v.Advance(x,y*side,-7000.,true,true,true,true,target);
        };
        step(-11293.,533.,false);
        step(-11293.,0.,false);
        step(-19350.,0.,false);
        step(-19800.-range,0.,false);
        assert(v.Gateward && v.Active);
        const int gap=JinCi::Zhongbai::Gap(range);
        assert(gap>0 && range-gap*10<=460 && range-gap*10>450);
        step(-20100.,0.,lock);
        assert(v.Active==lock);
        ++cases;
        if (!lock) continue;
        step(-20100.,306.,false);
        assert(v.Guide(-20100.,306.*side,0.,true).Path==Leg::Centre);
        step(-20100.,0.,false);
        assert(v.Guide(-20100.,0.,0.,true).Key==4);
        Visit back=v;
        back.Advance(-19949.,0.,-7000.,true,true,true,true,false);
        assert(!back.Active);
        step(-23610.,0.,false);
        assert(!v.Active);
    }
    std::printf("PASS %d practice approaches and reversals\n",cases);
}
