#include "../../Source/JinCi/Linglan.h"
#include <cassert>
#include <initializer_list>

int main()
{
    using namespace JinCi::Linglan;
    assert(Outbound(600.,-90.) && !Outbound(-600.,90.));
    assert(Outbound(0.,90.) && !Outbound(0.,-90.));
    assert(North(0.,712.,90.)==0 && North(0.,712.,0.)==2);
    assert(North(0.,712.,67.)==Turn && North(193.,1520.,90.)==Centre);
    assert(Loft(2210.,2351.,0.)==0 && Loft(2670.,2350.,90.)==6);
    assert(Loft(2310.,2590.,0.)==Centre);
    assert(Loft(3830.,2330.,0.)==4);
    int Clear=0,Align=0;
    for (int Along=250;Along<=1550;Along+=25)
    for (int Across=-180;Across<=180;Across+=10)
    for (int yaw=-180;yaw<180;yaw+=2)
    for (int axis:{0,90})
    {
        const int K=axis ? North(-Across,2180.-Along,yaw) : Loft(3510.-Along,2330.+Across,yaw);
        if (K<0) { ++Align; continue; }
        const double a=(yaw+45.*K-axis)*.017453292519943295;
        assert(std::cos(a)>.65);
        assert(std::abs(Across+Along*std::tan(a))<=(axis ? 184.001 : 196.001));
        ++Clear;
    }
    assert(Clear>250000 && Align>120000);
}
