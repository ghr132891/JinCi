#include "../../Source/JinCi/Zhaojie.h"
#include "../../Source/JinCi/Shiyin.h"
#include <cassert>
#include <cstdio>

int main()
{
    using JinCi::Zhaojie::Approach;
    for (int Side:{-1,1})
    {
        for (int I=-720;I<=720;++I)
        {
            const int Key=JinCi::Zhaojie::Bearing(Side*3170.,I);
            assert(Key>=0 && Key<8);
            assert(-Side*std::cos((I+45.*Key)*.017453292519943295)>.923);
        }
        for (int I=0;I<=7000;++I)
        {
            const double Cm=I*.1;
            const int D=Approach(Side*(3000.+Cm),0.,205.,-600.*Side,0.,false);
            assert(D>=0 && 10.*D<=Cm+.00001 && Cm-10.*D<10.);
        }
        assert(Approach(Side*3600.,0.,310.,600.*Side,0.,false)<0);
        assert(Approach(Side*3600.,150.,310.,-600.*Side,300.,false)<0);
        assert(Approach(Side*3600.,0.,510.,-600.*Side,0.,false)<0);
        assert(Approach(Side*3750.,0.,250.,-600.*Side,0.,false)<0);
        assert(Approach(Side*3103.,0.,160.,0.,0.,true)==10);
        assert(Approach(Side*3103.,415.,160.,0.,0.,true)<0);
        for (bool Deep:{false,true})
        {
            JinCi::FShiyin S;
            S.Advance(.03,Side*3110.,0.,-240.*Side,false,false,true,true);
            if (Deep) S.Advance(.03,Side*2990.,0.,0.,false,true,false,false);
            S.Advance(.03,Side*3010.,0.,240.*Side,Deep,false,true,true);
            S.Advance(.03,Side*3110.,0.,240.*Side,false,false,true,true);
            S.Advance(.03,Side*3250.,0.,240.*Side,false,false,false,true);
            assert(S.Returning && S.FromDeep==Deep);
            S.Advance(0.,Side*3210.,0.,-240.*Side,false,false,false,true);
            assert(S.Returning && S.FromDeep==Deep);
            S.Advance(.03,Side*3210.,0.,-240.*Side,false,false,false,true);
            assert(!S.Returning && !S.FromDeep);
        }
    }
    puts("PASS bilateral distance bounds, path prediction, shallow/deep exits and pause");
}
