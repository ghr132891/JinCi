#pragma once

#include <cmath>

namespace JinCi::Houquan
{
    // South aisle, crest across the existing 865 cm boundary, spring terrace.
    constexpr double Y=-2420., Half=210., Start=3800., Crest=5700., Door=6160., Bend=6420.;
    constexpr double End=9560., Lip=10200., Back=10800., Bank=150., Top=930., Foot=180.;
    constexpr double Level(double X)
    {
        return X<=Start ? Bank : X<Crest ? Bank+(Top-Bank)*(X-Start)/(Crest-Start) :
            X<=Bend ? Top : X<End ? Top+(Foot-Top)*(X-Bend)/(End-Bend) : Foot;
    }
    constexpr bool Beyond(double X,double Lateral)
    {
        return X>6020. && X<Back+1000. && Lateral>Y-1200. && Lateral<Y+1200.;
    }
    inline bool Missed(double X,double Lateral,double Z,bool Open)
    {
        return Beyond(X,Lateral) && (Z<Level(X)-70. || (!Open && X>Door+35.));
    }
    inline bool OnWalk(double X,double Lateral,double Feet)
    {
        return X>=Start-32. && X<=Lip && std::abs(Lateral-Y)<Half &&
            std::abs(Feet-Level(X))<55.;
    }
    static_assert(Level(5855.)>865. && Level(6025.)>865.);
}
