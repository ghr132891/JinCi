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
