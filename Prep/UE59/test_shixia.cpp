#include "../../Source/JinCi/Shixia.h"
#include "../../Source/JinCi/Shequ.h"
#include <cassert>
#include <cstdio>
#include <cmath>

int main()
{
    using namespace JinCi::Shixia;
    int count=0;
    for (int i=0;i<=100;++i)
    for (int j=0;j<=100;++j)
    {
        const double chip=1.4+.042*i, seed=j*.01;
        auto prev=Profile(0,chip,seed);
        assert(prev.Inset==0. && prev.Height==-4.5);
        for (int r=1;r<4;++r)
        {
            const auto p=Profile(r,chip,seed);
            assert(std::isfinite(p.Lean) && p.Height>prev.Height);
            // Leave the backing below the shoulder and keep the foot
            // on the plane sampled by the reflection material.
            if (r==1) assert(p.Height>15.5 && p.Inset==0.);
            else assert(p.Inset>prev.Inset);
            assert(p.Inset+chip<21.5 && p.Height<18.32+.19*seed);
            prev=p;
        }
        ++count;
    }
    constexpr auto third=JinCi::FShequ::Centre(2);
    for (int x=-25050;x<=-23500;++x)
        assert(Approach(x,third)==(x<=-23600 && x>-24780));
    std::printf("PASS %d coping profiles and 1551 canal positions\n",count);
}
