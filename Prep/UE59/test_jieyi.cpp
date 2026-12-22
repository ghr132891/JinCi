#include "../../Source/JinCi/Jieyi.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Jieyi;
    for (int a=78;a<=102;++a) assert(AtRest(1450,1665.1,0,a)==0);
    assert(AtRest(1450,1890,0,-90)==Keep);
    assert(AtRest(1450,1665,15,90)==Keep);
    assert(AtRest(1450,1350,0,110)==-1);
    assert(AtRest(1450,1190,0,90)==Keep);
    assert(AtRest(-1450,1665,0,90)==Keep);
    assert(AtRest(1450,-1665,0,90)==Keep);
    assert(AtRest(1450,1960,0,90)==Keep);
    assert(AtRest(1630,1665,0,90)==2);
    assert(AtRest(1270,1665,0,90)==6);
    int rays=0;
    for (int y=1350;y<1960;y+=9)
    for (int x=1302;x<=1598;x+=4)
    for (int a=0;a<360;a+=2)
    {
        const auto K=AtRest(x,y,0,a);
        if (K<0) continue;
        const double angle=(a+K*45.)*.017453292519943295;
        assert(std::sin(angle)>.65);
        const double End=x+(2130.-y)*std::cos(angle)/std::sin(angle);
        assert(std::abs(End-1450.)<148.001);
        ++rays;
    }
    std::printf("Jieyi %d safe approach headings\n",rays);
}
