#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi::Rangzhu
{
    inline double Ease(double V,double A,double B)
    {
        const double T=std::clamp((V-A)/(B-A),0.,1.);
        return T*T*(3.-2.*T);
    }

    // Gate coordinates in cm. Do not steer a view that looks along the bridge.
    inline double Weight(double X,double Y,double Z,double Along,double Pitch)
    {
        if (X<=2860. || X>=3730. || std::abs(Y)>=1930. || Z<0. || Z>520.) return 0.;
        return Ease(X,2860.,3100.)*Ease(X,3730.,3490.)*Ease(std::abs(Y),1930.,1590.)
            *Ease(Z,0.,85.)*Ease(Z,520.,315.)*Ease(std::abs(Along),.42,.94)
            *Ease(Pitch,-72.,-40.)*Ease(Pitch,36.,12.);
    }

    // Stay on the pool side of the warden when looking across the submerged
    // flight. At the top keep the camera inside the aisle behind the dragons.
    inline double Offset(double X)
    {
        return 118.*Ease(X,3350.,3150.)+54.*Ease(X,3380.,3470.);
    }
}
