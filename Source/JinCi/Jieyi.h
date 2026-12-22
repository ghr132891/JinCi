#pragma once
#include "Linglan.h"

namespace JinCi::Jieyi
{
    // Apply only to a stationary climber on the last part of the NE flight.
    // A downhill/uphill walk and an actual E action both take precedence.
    constexpr int Keep=-3;
    inline int AtRest(double X,double Y,double Speed,double Yaw)
    {
        if (Speed>=15. || Y<1350. || Y>=1960. || std::abs(X-1450.)>205.) return Keep;
        const double Forward=std::sin(Yaw*.017453292519943295);
        if (Forward<.79) return Keep;
        const int K=Linglan::Toward(2130.-Y,1450.-X,90.,Yaw,148.);
        if (K==Linglan::Centre) return Guosun::Direction(1450.-X,0.,Yaw);
        return K;
    }
}
