#include "../../Source/JinCi/Yuling.h"
#include <cassert>

int main()
{
    using namespace JinCi::Yuling;
    Strike Bell;
    assert(!Bell.Echo(0.) && Bell.Ring(1.));
    assert(!Bell.Ring(1.) && !Bell.Echo(1.35));
    assert(Bell.Echo(1.37) && !Bell.Echo(1.38) && !Bell.Ring(2.));
    assert(Bell.Ring(2.5));
    Bell.Cancel();
    assert(!Bell.Echo(3.) && Bell.Ring(3.1));
    assert(!Bell.Echo(5.) && !Bell.Pending);
    for (int fps=24;fps<=180;++fps)
    {
        Strike Test;
        assert(Test.Ring(0.));
        int Echos=0;
        for (int i=0;i<fps*6;++i)
        {
            const double T=double(i)/fps;
            if (Test.Echo(T))
            {
                ++Echos;
                assert(T>=Delay && T<=Delay+1./fps);
            }
            assert(std::abs(Angle(T))<16.);
            if (T<Delay || T>=End+Delay) assert(Angle(T-Delay)==0.);
        }
        assert(Echos==1);
    }
    assert(Angle(.2)>9. && Angle(.8)<-3. && Angle(4.3)==0.);
}
