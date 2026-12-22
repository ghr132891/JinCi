#pragma once

#include <algorithm>
#include <cmath>

namespace JinCi::Linying
{
    // Squared distance to the nearest point of the whole patch, in cm.
    // Use a dead band so the walking camera cannot flap between sections.
    inline bool Far(double D2,double Fov,bool Previous,bool Fast)
    {
        const double Scale=std::tan(std::clamp(Fov,15.,140.)*.008726646259971648);
        const double Limit=(Fast ? 1450. : 2050.)-(Previous ? 300. : 0.);
        return std::isfinite(D2) && D2*Scale*Scale>Limit*Limit;
    }
}
