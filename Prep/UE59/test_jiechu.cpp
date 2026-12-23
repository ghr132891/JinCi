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
    assert(Release(902.,504.77,-607.85,112.).Key==5);
    assert(Release(1098.,504.77,-607.85,68.).Key==3);
    assert(Release(1000.,504.77,-607.85,112.).Key==-1);
    assert(Release(902.,504.77,92.,112.).Key==-1);
    assert(Release(902.,580.,-607.85,112.).Key==-1);
    int recoveries=0;
    for (double Row:{First,Middle})
    for (int S:{-1,1})
    for (int T:{-1,1})
    for (int D=25;D<=128;D+=4)
    for (int yaw=-180;yaw<180;++yaw)
    {
        const double X=Axis+S*D,Y=Row+T*Contact;
        const int Key=Release(X,Y,-607.85,yaw).Key;
        if (Key<0) continue;
        assert(Key<8);
        const double A=(yaw+45.*Key)*.017453292519943295;
        const double End=Y+(Axis-X)*std::tan(A);
        assert(S*std::cos(A)<-.699 && T*(End-Y)> -1.e-5);
        assert(End>=409.999 && End<1840.001 && T*(End-Row)>=Contact-.001);
        ++recoveries;
    }
    assert(recoveries>65000);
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
