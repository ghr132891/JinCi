#include "../../Source/JinCi/Quanan.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Quanan;
    assert(Approach(0.,-1034.,-46.).Key==7);
    assert(Approach(0.,-1034.,-134.).Key==1);
    assert(Approach(0.,-1034.,-90.).Key==0);
    assert(std::abs(Approach(0.,-1034.,-70.).Turn+20.)<.01);
    assert(Approach(0.,-474.,0.).Key<0 && Approach(0.,-474.,0.).Turn==0.);
    assert(Approach(351.,-1034.,0.).Key<0 && Approach(0.,-1951.,0.).Key<0);
    assert(CupSide(0.,-420.,-46.)==-1 && CupSide(0.,-420.,-134.)==1);
    assert(CupSide(0.,-420.,-90.)==0 && CupSide(0.,-420.,-56.)==0);
    assert(CupSide(-390.,1.,-179.)==0 && CupSide(0.,-400.,90.)==1);
    assert(CupSide(0.,0.,90.)==0 && CupSide(0.,-475.,0.)==0);
    int Count=0;
    for (int X=-350;X<=350;X+=25)
    for (int Y=-1950;Y<=-280;Y+=25)
    for (int Angle=-180;Angle<180;++Angle)
    {
        if (std::hypot(X,Y)<Reach) continue;
        double Yaw=Angle;
        auto Cue=Approach(X,Y,Yaw);
        if (Cue.Key<0)
        {
            assert(Cue.Turn!=0. && std::abs(Cue.Turn)<=22.5);
            Yaw+=std::round(Cue.Turn);
            Cue=Approach(X,Y,Yaw);
        }
        assert(Cue.Key>=0 && Cue.Key<8 && Cue.Travel>0.);
        const double A=(Yaw+45.*Cue.Key)*.017453292519943295;
        const double DX=X-Cue.Travel*std::cos(A),DY=Y-Cue.Travel*std::sin(A);
        assert(std::abs(std::hypot(DX,DY)-430.)<.001 && DY< -120.);
        // Just before reaching the E prompt, guidance must still be available.
        const double Remaining=std::hypot(X,Y)-Reach;
        if (Remaining>1.)
        {
            const double Along=X*std::cos(A)+Y*std::sin(A);
            const double Across=X*std::sin(A)-Y*std::cos(A);
            const double Last=Along-std::sqrt(Reach*Reach-Across*Across)-.1;
            const auto ApproachEnd=Approach(X-Last*std::cos(A),Y-Last*std::sin(A),Yaw);
            assert(ApproachEnd.Key>=0);
        }
        ++Count;
    }
    assert(Impact(0.,0.,0.,40.).Height==0. && Impact(2.25,0.,0.,40.).Height==0.);
    assert(Impact(1.,0.,0.,40.).Height< -1. && Impact(1.,10.,0.,40.).Height>0.);
    assert(Impact(1.,5.,1.,40.).Height==0.);
    for (int I=1;I<20;++I)
    for (int J=1;J<150;++J)
    {
        const double U=I*.05,D=J*.15,H=.0001;
        const auto P=Impact(.7,D,U,40.);
        const double R=(Impact(.7,D+H,U,40.).Height-Impact(.7,D-H,U,40.).Height)/(2.*H);
        const double B=(Impact(.7,D,U+H,40.).Height-Impact(.7,D,U-H,40.).Height)/(80.*H);
        assert(std::abs(R-P.Radial)<.0001 && std::abs(B-P.Edge)<.0001);
        assert(P.Foam>=0. && P.Foam<.35);
    }
    std::printf("PASS %d table approaches and 2831 water normals\n",Count);
}
