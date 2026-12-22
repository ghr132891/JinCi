#include "../../Source/JinCi/Linying.h"
#include <cassert>

int main()
{
    using JinCi::Linying::Far;
    for (bool Fast:{false,true})
    {
        const double Limit=Fast ? 1450. : 2050.;
        auto at=[Fast](double D,bool WasFar=false,double Fov=90.){return Far(D*D,Fov,WasFar,Fast);};
        assert(!at(0.) && !at(Limit-1.) && at(Limit+1.));
        assert(at(Limit-299.,true) && !at(Limit-301.,true));
        assert(!at(Limit+200.,true,36.) && at(Limit-100.,false,110.));
        for (bool Previous:{false,true})
        {
            bool State=Previous;
            for (int I=0;I<240;++I)
            {
                State=at(Limit-150.+std::sin(I)*110.,State);
                assert(State==Previous);
            }
        }
    }
}
