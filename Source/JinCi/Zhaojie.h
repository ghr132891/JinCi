#pragma once
#include <cmath>
#include "Guosun.h"

namespace JinCi::Zhaojie
{
    // The pool lies east of the west stairs and west of the east stairs.
    // The distance is perpendicular to the lip even when walking sideways.
    inline int Bearing(double X,double Yaw)
    {
        return Guosun::Direction(X<0. ? 1. : -1.,0.,Yaw);
    }

    // Aim for the dry sixth tread. At a side wall the closest key can
    // carry the capsule into masonry, so also test the two adjacent axes.
    inline int ShoreKey(double X,double Y,double Z,double Yaw)
    {
        const double Run=3300.-std::abs(X);
        if (Run<50. || Run>300. || std::abs(Y)>375. || Z<85. || Z>310.) return -1;
        const double Side=X>0. ? 1. : -1.;
        const int Centre=Guosun::Direction(Side,0.,Yaw);
        for (int I=0;I<3;++I)
        {
            const int K=(Centre+(I==0 ? 0 : I==1 ? 1 : 7))%8;
            const double A=(Yaw+K*45.)*.017453292519943295;
            const double Out=Side*std::cos(A);
            if (Out>.65 && std::abs(Y+Run*std::sin(A)/Out)<=375.+1.e-6) return K;
        }
        return -1;
    }

    // Normal distance to the pool mouth. Only extend the warning onto
    // the dry landing if the current path actually crosses that opening.
    inline int Approach(double X,double Y,double Z,double VX,double VY,bool Warning)
    {
        const double Gap=std::abs(X)-3000.;
        if (Gap<0. || Gap>700. || std::abs(Y)>375. || Z<85. || Z>370.) return -1;
        if (!Warning)
        {
            const double Inward=X<0. ? VX : -VX;
            if (Inward<60. || std::abs(Y+VY*Gap/Inward)>375.) return -1;
        }
        // Never overstate the safe space in front of the player.
        return int(std::floor(Gap*.1));
    }
}
