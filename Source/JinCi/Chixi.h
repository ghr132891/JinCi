#pragma once
#include "Guosun.h"

namespace JinCi::Chixi
{
    enum class Leg { None, Pools, Gate };
    struct Hint { Leg Section=Leg::None; int Key=-1; double Turn=0.; };

    // Two straight paved legs with a shared turn in front of the east exit.
    // The closer gate pier is 530 cm from the centreline. Aim within 200 cm.
    inline Hint Exit(double X,double Y,double Yaw)
    {
        const bool Gate=X>=-9400. && X<=-9000. && Y>=-5780. && Y< -1900.;
        // As soon as a player passes the cups on the east, don't point back
        // to the optional lesson. Keep the approach from the entrance intact.
        const bool Pools=X>=(Y<=-5459. ? -15900. : -15750.) && X< -9400. && Y>=-5780. && Y<=-4870.;
        if (!Pools && !Gate) return {};
        const Leg Route=Gate ? Leg::Gate : Leg::Pools;
        const int Key=Guosun::Direction(Gate ? 0. : 1.,Gate ? 1. : 0.,Yaw);
        const double Offset=std::remainder(Yaw+45.*Key-(Gate ? 90. : 0.),360.);
        const double End=Gate ? X-(-1900.-Y)*std::tan(Offset*.017453292519943295) :
            Y+(-9200.-X)*std::tan(Offset*.017453292519943295);
        if (Gate ? std::abs(End+9200.)<=200.+1.e-6 : End>=-5780.-1.e-6 && End<=-4870.+1.e-6)
            return {Route,Key};
        return {Route,-1,-Offset};
    }
}
