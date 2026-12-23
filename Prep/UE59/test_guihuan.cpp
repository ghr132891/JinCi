#include "../../Source/JinCi/Guihuan.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Guihuan;
    constexpr double Ring=-7000.;
    assert(Guide(-9166.,-1890.,90.,Ring).Key==0);
    assert(Guide(-9166.,1890.,-90.,Ring).Key==0);
    assert(Guide(-9166.,-201.,90.,Ring).Path==Leg::Axis);
    assert(Guide(-9166.,-200.,90.,Ring).Key==6);
    assert(Guide(-9166.,0.,-90.,Ring).Key==2);
    assert(Guide(-9166.,0.,0.,Ring).Key==0);
    assert(Guide(-9166.,0.,-16.,Ring).Turn==16.);
    assert(Guide(-9166.,-1901.,90.,Ring).Path==Leg::None);
    assert(Guide(-7870.,-603.,90.,Ring).Path==Leg::None);
    assert(Guide(-7264.,0.,0.,Ring).Path==Leg::None);
    // The last lamp and both pillars lie outside the door corridor.
    assert(Guide(-7840.,321.,-21.,Ring).Path==Leg::None);
    assert(Guide(-7840.,321.,-21.,Ring,true).Key==0);
    assert(Guide(-7840.,-321.,21.,Ring,true).Key==0);
    assert(Guide(-6670.,0.,0.,Ring,true).Key==4);
    assert(Guide(-6610.,0.,0.,Ring,true).Key==4);
    assert(Guide(-6609.,0.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-6814.,482.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-7870.,-603.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-7265.,0.,0.,Ring,true).Key==0);
    assert(Guide(-7264.,0.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-7264.,0.,0.,Ring,true,30.).Key==0);
    int Checked=0;
    for (int X=-8640;X<=-6610;X+=35)
    for (int Y=-350;Y<=350;Y+=25)
    for (int A=-180;A<180;++A)
    {
        double Yaw=A;
        auto H=Guide(X,Y,Yaw,Ring,true,2.15);
        if (std::hypot(X-Ring,Y)<265.)
        {
            assert(H.Path==Leg::None);
            continue;
        }
        assert(H.Path==Leg::Ring);
        if (H.Key<0)
        {
            Yaw+=H.Turn;
            H=Guide(X,Y,Yaw,Ring,true,2.15);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+H.Key*45.)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Y+H.Travel*std::sin(R);
        assert(std::abs(std::hypot(EndX-Ring,EndY)-230.)<.001);
        assert(std::abs(EndY)<231. && EndX< -6610.);
        ++Checked;
    }
    std::printf("PASS %d final doorway headings\n",Checked);
    int N=0;
    for (int X=-9750;X<=-6750;X+=50)
    for (int Y=-1900;Y<=1900;Y+=50)
    for (int A=-180;A<180;++A)
    {
        auto H=Guide(X,Y,A,Ring);
        if (H.Path==Leg::None) continue;
        double Yaw=A;
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>.01 && std::abs(H.Turn)<=22.500001);
            Yaw+=H.Turn;
            H=Guide(X,Y,Yaw,Ring);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+H.Key*45.)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Y+H.Travel*std::sin(R);
        if (H.Path==Leg::Axis)
            assert(EndX>=-9750.001 && EndX<=-8649.999 && std::abs(EndY)<.001);
        else
            assert(std::abs(std::hypot(EndX-Ring,EndY)-230.)<.001 && std::abs(EndY)<=230.);
        ++N;
    }
    std::printf("PASS %d headings from side gates and central walk\n",N);
}
