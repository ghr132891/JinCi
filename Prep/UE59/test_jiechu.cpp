#include "../../Source/JinCi/Jiechu.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Jiechu;
    assert(Guide(1000,410,-608,90).Key==0);
    assert(Guide(1000,410,-608,-90).Key==4);
    assert(Guide(1000,410,-608,102).State==Leg::Turn);
    assert(Guide(902,504.77,-607.85,90).Key==6);
    assert(Guide(902,504.77,-607.85,98).State==Leg::Turn);
    assert(Guide(902,480,-608,90).Key==6);
    assert(Guide(1098,480,-608,90).Key==2);
    assert(Guide(1170,570,-608,90).State==Leg::Retreat);
    assert(Guide(780,440,-608,90).State==Leg::Outside);
    assert(Guide(1000,409,-608,90).State==Leg::None);
    assert(Guide(1000,600,-20,90).State==Leg::None);
    assert(Guide(1000,1840,-608,90).State==Leg::None);
    assert(Guide(-1000,1300,-608,90).State==Leg::None);
    assert(Guide(1000,-1300,-608,90).State==Leg::None);
    int paths=0;
    for (int y=410;y<1840;y+=23)
    for (int x=475;x<=1180;x+=5)
    for (int yaw=-180;yaw<180;yaw+=4)
    {
        const auto A=Guide(x,y,-607.85,yaw);
        if (A.State!=Leg::Through && A.State!=Leg::Outside) continue;
        const double Angle=(yaw+45.*A.Key)*.017453292519943295;
        assert(std::sin(Angle)>.91);
        for (const auto Y:{double(y),First,Middle,1840.})
        {
            if (Y<y) continue;
            const double X=x+(Y-y)*std::cos(Angle)/std::sin(Angle);
            assert(X>474.99 && X<1025.01);
            assert(std::abs(X-902.)>72.99 && std::abs(X-1098.)>72.99);
        }
        ++paths;
    }
    std::printf("Jiechu %d safe crossings\n",paths);
}
