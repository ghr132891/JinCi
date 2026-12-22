#pragma once
#include "Linglan.h"

namespace JinCi::Lingcui
{
    enum class Step { Approach, Turn, Centre, Around, Slow };
    struct Advice { Step State; int Key; };

    // DX/DY point from the runner to the rubbing, not to the bell's solid stand.
    // Approach along a strip 70 cm south of the page. The far edge stays
    // within the 175 cm interaction radius, clear of the stand and capsule.
    inline Advice Guide(double DX,double DY,double VX,double Yaw)
    {
        const double Across=70.-DY;
        if (DY< -35. && std::abs(DX)<190.)
        {
            const double Side=DX>0. ? -1. : 1.;
            const int K=Guosun::Direction(Side,0.,Yaw);
            const double Angle=(Yaw+45.*K)*.017453292519943295;
            if (std::sin(Angle)>.18) return {Step::Turn,-1};
            return {Step::Around,K};
        }
        if (std::abs(Across)>70.)
            return {Step::Centre,Guosun::Direction(0.,-Across,Yaw)};
        const double Side=DX>=0. ? 1. : -1.;
        const int K=Linglan::Toward(std::abs(DX),Side*Across,Side>0. ? 0. : 180.,Yaw,70.);
        if (K<0) return {Step::Turn,-1};
        if (std::abs(DX)<360. && VX*Side>360.) return {Step::Slow,K};
        return {Step::Approach,K};
    }
}
