#include "../../Source/JinCi/Xiyin.h"
#include <cassert>
#include <cstdio>
int main()
{
    using namespace JinCi::Xiyin;
    assert(Guide(-3370,2700,242,-90).Key==0);
    assert(Guide(-3370,2700,242,90).Key==4);
    assert(Guide(-3100,1400,242,90).Key==2);
    assert(Guide(-3370,2700,242,75).State==Leg::Align);
    assert(Guide(-3370,Edge,242,-90).State==Leg::None);
    assert(Guide(-3370,2200,900,-90).State==Leg::None);
    assert(Guide(-2990,2300,242,0).State==Leg::None);
    assert(Guide(-3890,2400,242,0).State==Leg::None);
    assert(BesideWater(-3363.,1850.,0.,-600.,90.));
    assert(BesideWater(-3363.,530.,0.,-600.,90.));
    assert(!BesideWater(-3363.,530.,0.,0.,0.));
    assert(!BesideWater(-3363.,1850.,21.,-500.,180.));
    assert(!BesideWater(-3200.,1850.,-600.,0.,180.));
    assert(!BesideWater(-3310.,300.,0.,500.,90.));
    assert(WaterSide(-3110,1850,242,90)==6);
    assert(WaterSide(-3110,1850,242,-90)==2);
    assert(WaterSide(-3110,1850,242,180)==4);
    assert(WaterSide(-3110,1850,242,0)==0);
    assert(WaterSide(-2999,1850,242,0)==-1);
    assert(WaterSide(-3500,1850,242,0)==-1);
    assert(WaterSide(-3110,Edge,242,0)==-1);
    assert(WaterSide(-3110,2951,242,0)==-1);
    assert(WaterSide(-3110,1850,940,0)==-1);
    for (int A=-360;A<=360;++A)
    {
        const int Side=WaterSide(-3110,1850,242,A);
        assert(Side>=0 && Side<8 && std::cos((A+Side*45)*.017453292519943295)>.92);
    }
    assert(Guide(-3483,1200,242,-90).Key==0);
    assert(Guide(-3483,1200,242,-90,true).Key==2);
    assert(Guide(-3473,1200,242,-90).Key==0);
    assert(Guide(-3473,1200,242,-90,true).State==Leg::Clear);
    assert(Guide(-3473,1200,242,-90,true).Key==2);
    assert(Guide(-3473,620,242,90,true).Key==6);
    assert(Guide(-3380,620,242,-90,true).Key==0);
    assert(Guide(-3483,460.23,242,-90,true).State==Leg::Clear);
    assert(Guide(-3483,460.23,242,-90,true).Key==2);
    assert(Guide(-3380,425,242,-90,true).State==Leg::None);
    assert(Guide(-3380,500,420,-90,true).State==Leg::None);
    for (int X=-3670;X<=-3020;X+=5)
    for (int Y=426;Y<=1550;Y+=19)
    for (int A=-180;A<180;++A)
    {
        const auto Hint=Guide(X,Y,242,A,true);
        const double R=(A+45.*Hint.Key)*.017453292519943295;
        if (Hint.State==Leg::Follow)
        {
            const double End=X+(-470.-Y)*std::cos(R)/std::sin(R);
            assert(std::sin(R)<-.65 && End>=-3385.001 && End<=-3304.999);
        }
        else if (Hint.State==Leg::Clear || Hint.State==Leg::Centre)
            assert((-3345.-X)*std::cos(R)>0.);
        else assert(Hint.State==Leg::Align && Hint.Key<0);
    }
    int Safe=0;
    for (int X=-3670;X<=-3020;X+=5)
    for (int Y=706;Y<=2950;Y+=37)
    for (int A=0;A<360;A+=2)
    {
        const auto Hint=Guide(X,Y,242,A);
        if (Hint.Key<0) { assert(Hint.State==Leg::Align); continue; }
        const double R=(A+45.*Hint.Key)*.017453292519943295;
        if (Hint.State==Leg::Centre)
        {
            assert((Path-X)*std::cos(R)>0.);
            assert(std::abs((Path-X)*std::tan(R))<160.);
        }
        else
        {
            assert(std::sin(R)<-.65);
            const double End=X+(520.-Y)*std::cos(R)/std::sin(R);
            assert(std::abs(End-Path)<Half+.001);
        }
        ++Safe;
    }
    std::printf("Xiyin %d safe heading and position combinations\n",Safe);
}
