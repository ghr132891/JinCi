#include "../../Source/JinCi/Guihuan.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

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
    // Both banks have an offset rock group. Rejoin before walking past
    // the shrubs, then check that drift does not lead into the opposite bed.
    int Rejoins=0;
    for (int Bank : {-1,1})
    for (int X=-9750;X<=-8650;X+=25)
    for (int Y=680;Y<=1900;Y+=61)
    for (int A=-180;A<180;++A)
    {
        double Yaw=A;
        auto H=Guide(X,Bank*Y,Yaw,Ring,true,2.15,true);
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>.001 && std::abs(H.Turn)<=22.50001);
            Yaw+=H.Turn;
            H=Guide(X,Bank*Y,Yaw,Ring,true,2.15,true);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Bank*Y+H.Travel*std::sin(R);
        assert(std::abs(EndX+9200.)<=335.001);
        if (std::abs(X+9200)>335)
        {
            assert(H.Path==Leg::Lane && std::abs(EndY-Bank*Y)<18.);
            const auto Next=Guide(EndX,EndY,Yaw,Ring,true,2.15,true);
            assert(Next.Path==Leg::Axis);
        }
        else assert(H.Path==Leg::Axis && std::abs(EndY)<.001);
        ++Rejoins;
    }
    // An outward four-degree strafe used to leave the hint region before
    // the runner could recover from a 5.5 m offset.
    const auto Boundary=Guide(-9750.,-1900.,-139.,Ring,true,2.15,true);
    assert(Boundary.Path==Leg::Lane && Boundary.Key==-1 && Boundary.Turn==4.);
    assert(Guide(-8720.,650.,-90.,Ring,true,2.15,true).Path==Leg::Axis);
    assert(Guide(-8720.,1901.,-90.,Ring,true,2.15,true).Path==Leg::None);
    assert(Guide(-8720.,1880.,-90.,Ring,true,2.15,true).Key==6);
    assert(Guide(-9680.,1880.,-90.,Ring,true,2.15,true).Key==2);
    std::printf("PASS %d rock bed approaches\n",Rejoins);
    // At the pond end, face away from the hall and strafe between the lamps.
    assert(Guide(-10185.,740.,180.,Ring,true,2.,true,true).Key==2);
    assert(Guide(-10185.,-740.,-180.,Ring,true,2.,true,true).Key==6);
    assert(Guide(-10185.,740.,180.,Ring,true,2.,true).Path==Leg::None);
    assert(Guide(-10206.,401.,90.,Ring,true,2.,true,true).Path==Leg::None);
    assert(Guide(-10205.,756.,90.,Ring,true,2.,true,true).Path==Leg::None);
    assert(Guide(-10801.,0.,0.,Ring,true,2.,true,true).Path==Leg::None);
    int Corners=0;
    for (int X : {-10800,-10300,-10205,-10185,-9850,-9751})
    for (int Y : {-755,-740,-401,-400,-201,-200,0,200,201,400,401,740,755})
    for (int A=-180;A<180;++A)
    {
        if (X< -10205 && std::abs(Y)>400) continue;
        double Yaw=A;
        auto H=Guide(X,Y,Yaw,Ring,true,2.,true,true);
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>1.e-6 && std::abs(H.Turn)<=22.50001);
            Yaw+=H.Turn;
            H=Guide(X,Y,Yaw,Ring,true,2.,true,true);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Y+H.Travel*std::sin(R);
        if (std::abs(Y)>200)
        {
            assert(H.Path==Leg::Axis && std::abs(EndY)<.001);
            assert(EndX>=(std::abs(Y)>400 ? -10205.001 : -10800.001));
            assert(EndX<= -8649.999);
        }
        else
        {
            assert(H.Path==Leg::Ring && std::abs(EndY)<231.);
            assert(std::abs(std::hypot(EndX-Ring,EndY)-230.)<.001);
        }
        ++Corners;
    }
    std::printf("PASS %d pond-end headings\n",Corners);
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
