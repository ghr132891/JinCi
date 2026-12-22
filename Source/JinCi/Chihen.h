#pragma once
#include "Guosun.h"

namespace JinCi::Chihen
{
    // The displayed octagonal seats and the old collision boxes are offset.
    // These openings clear both, including a 35 cm capsule and stopping room.
    struct Lane { double Min,Max; };
    constexpr Lane Lanes[]={{480.,605.},{975.,1025.},{1940.,2140.},{2420.,2520.}};

    inline int Passage(double X,double Y,double Z,double Yaw)
    {
        const double AX=std::abs(X),AY=std::abs(Y);
        if (Z< -620. || Z> -600. || AY>=410. || AX<440. || AX>2930. ||
            (AX>1100. && AX<1800.)) return -2;
        const double Sign=Y<0. ? -1. : 1.;
        const int K=Guosun::Direction(0.,Sign,Yaw);
        const double Slope=std::tan((Yaw+K*45.-90.*Sign)*.017453292519943295);
        const double End=std::copysign(1.,X)*(X-Sign*(410.-AY)*Slope);
        for (const auto L:Lanes)
            if (AX>=L.Min && AX<=L.Max && End>=L.Min && End<=L.Max)
                return K;
        return -1;
    }
}
