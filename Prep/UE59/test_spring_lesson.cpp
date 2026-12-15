#include "../../Source/JinCi/SpringLesson.h"
#include <cassert>
#include <cstdio>

int main()
{
    using Cup=JinCi::SpringLesson;
    double last=0.;
    for (int i=0;i<=1000;++i)
    {
        const double fraction=i/1000.;
        const double h=Cup::Height(fraction);
        assert(h>=29. && h<=72. && h>last);
        assert(std::abs(Cup::Capacity(h)/Cup::Capacity(72.)-fraction)<.00004);
        last=h;
    }
    for (double dt : {.004,.016,.033,.072,.42,7.})
    {
        Cup demo;
        for (int round=0;round<4;++round)
        {
            const int start=round%2 ? 2 : 5;
            assert(demo.Begin() && demo.Start==start);
            assert(!demo.Step(0.) && !demo.Step(-.2) && demo.Clock==0.);
            double large=start,small=0.;
            for (int frame=0;frame<1100;++frame)
            {
                assert(!demo.Begin());
                const bool finished=demo.Step(dt);
                assert(demo.Small>=0. && demo.Small<=3. && demo.Large>=0. && demo.Large<=5.);
                if (demo.Clock<Cup::Lead) continue;
                assert(demo.Large<=large && demo.Small>=small);
                large=demo.Large;
                small=demo.Small;
                assert(large+small<=start+1.e-8);
                if (demo.Clock<Cup::Lead+demo.Flight()) assert(small==0.);
                assert(std::abs(small-demo.Emitted(demo.Clock-demo.Flight()))<1.e-4);
                if (finished) break;
            }
            assert(!demo.Busy && demo.Played && !demo.Step(dt));
            JinCi::Shrine shrine;
            shrine.Faces={0,2,3,1};
            shrine.Large=start;
            assert(shrine.Pour(5));
            assert(demo.Small==shrine.Small && demo.Large==shrine.Large);
            assert(demo.Small+demo.Large==start);
        }
    }
    std::puts("Spring lesson: volume, flight, replay and both stop conditions passed.");
}
