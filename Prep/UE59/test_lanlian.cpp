#include "../../Source/JinCi/Lanlian.h"
#include <cassert>
#include <initializer_list>

int main()
{
    using namespace JinCi::BridgeGuide;
    using namespace JinCi::Lanlian;
    assert(Exit(Way::Hall,0.,0.,0.)==0);
    assert(Exit(Way::Palace,0.,0.,0.)==6);
    assert(Exit(Way::Gallery,0.,0.,0.)==2);
    assert(Exit(Way::Palace,0.,0.,-90.)==0);
    assert(Exit(Way::Gallery,0.,0.,90.)==0);
    assert(Exit(Way::Hall,0.,0.,45.)==7);
    assert(Exit(Way::Hall,0.,0.,22.)==Turn);
    assert(Exit(Way::Hall,580.,185.,0.)==7);
    assert(Exit(Way::Hall,0.,216.,0.)==Centre);
    assert(Exit(Way::Gallery,580.,0.,0.)==Centre);
    int Keys=0,Blocked=0;
    for (auto Path:{Way::Hall,Way::Palace,Way::Gallery})
    {
        const auto D=Axis(Path);
        for (int x=-600;x<=600;x+=30)
            for (int y=-600;y<=600;y+=30)
                if (std::hypot(x,y)<=620.)
                    for (int yaw=-180;yaw<180;yaw+=2)
                    {
                        const int k=Exit(Path,x,y,yaw);
                        if (k<0) { ++Blocked; continue; }
                        ++Keys;
                        const double a=(yaw+k*45.)*.017453292519943295;
                        const double u=std::cos(a),v=std::sin(a);
                        const double forward=u*D.X+v*D.Y;
                        assert(forward>=.5);
                        const double t=(710.-x*D.X-y*D.Y)/forward;
                        for (double q:{0.,.25,.5,.75,1.})
                        {
                            const double px=x+t*q*u,py=y+t*q*v;
                            assert(std::abs(px*D.Y-py*D.X)<=215.001);
                        }
                    }
    }
    assert(Keys>100000 && Blocked>100000);
}
