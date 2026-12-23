#pragma once
#include "Guosun.h"
#include "SpringLesson.h"

namespace JinCi::Quanan
{
    constexpr double Reach=475.;
    struct Advice { int Key=-1; double Travel=0.,Turn=0.; };

    // From the clear paving in front of the table, seek a chord that leaves
    // room to stop inside interaction range. Never route through the lamps.
    inline Advice Approach(double DX,double DY,double Yaw)
    {
        if (std::abs(DX)>350. || DY> -280. || DY< -1950. || DX*DX+DY*DY<Reach*Reach)
            return {};
        constexpr double Radians=.017453292519943295;
        const int Key=Guosun::Direction(DX,DY,Yaw);
        const double A=(Yaw+45.*Key)*Radians;
        const double Across=DX*std::sin(A)-DY*std::cos(A);
        const double Ahead=DX*std::cos(A)+DY*std::sin(A);
        // Leave the entire suggested chord inside the approach lane.
        if (std::abs(Across)>340.)
            return {-1,0.,std::remainder(std::atan2(DY,DX)/Radians-Yaw,45.)};
        return {Key,Ahead-std::sqrt(430.*430.-Across*Across),0.};
    }

    // A sideways approach can leave a cup out of view even within reach.
    // Look towards the midpoint, never steer or gate the interaction.
    inline int CupSide(double DX,double DY,double Yaw)
    {
        if (DX*DX+DY*DY<1. || DX*DX+DY*DY>=Reach*Reach) return 0;
        const double Turn=std::remainder(std::atan2(DY,DX)*57.29577951308232-Yaw,360.);
        if (std::abs(Turn)<35.) return 0;
        return Turn>0. || Turn<=-179.99 ? 1 : -1;
    }

    struct Profile { double Height,Radial,Edge,Foam; };
    // A localized depression and a raised ring at the foot of the falling
    // water. The derivative in each radial coordinate also tilts the normal.
    inline Profile Impact(double Age,double D,double U,double Radius)
    {
        if (Age<=0. || Age>=SpringLesson::Run || U>=1.) return {};
        const double T=Age/SpringLesson::Run;
        const double Flow=4.*T*(1.-T);
        const double Size=5.+3.*Flow;
        const double Q=D*D/(Size*Size);
        if (Q>16.) return {};
        const double F=std::exp(-Q)*Flow;
        const double Rim=1.-U*U;
        const double Height=F*(2.45*Q-1.52);
        return {Height*Rim*Rim,F*(3.97-2.45*Q)*2.*D/(Size*Size)*Rim*Rim,
                -4.*U*Rim*Height/Radius,.92*F*Q*Rim};
    }
}
