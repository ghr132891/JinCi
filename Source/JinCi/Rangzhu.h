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

    // The offering hall south corner post is at (-3890,-815), with a
    // 49 cm plinth. A clear central probe can leave the shoulder view
    // looking through its edge. Retract along the collision-tested segment.
    inline double OfferingReach(double X,double Y,double Z,double Along,double Pitch,
                                double EyeX,double EyeY,double Length)
    {
        if (X<=-3960. || X>=-3370. || Y<=-1390. || Y>=-440. ||
            Z<=165. || Z>=395. || Along<=.48 || Length<=205. || EyeX>=X || EyeX>=-3824.) return Length;
        const double Gap=std::abs(EyeY+815.);
        const double Blend=Ease(X,-3960.,-3680.)*Ease(Y,-1390.,-1110.)*Ease(Y,-440.,-670.)*
            Ease(Z,165.,225.)*Ease(Z,395.,290.)*Ease(Along,.48,.88)*
            Ease(Pitch,-67.,-38.)*Ease(Pitch,21.,1.)*Ease(Gap,284.,144.);
        const double Limit=3824.+.76*std::max(0.,Gap-38.);
        const double Safe=std::clamp(Length*(X+Limit)/(X-EyeX),205.,Length);
        return Length+(Safe-Length)*Blend;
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
