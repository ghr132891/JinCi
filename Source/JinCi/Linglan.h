#pragma once
#include "Guosun.h"

namespace JinCi::Linglan
{
    constexpr int Turn=-1,Centre=-2;
    inline bool Outbound(double VY,double Yaw)
    {
        return VY>25. || (std::abs(VY)<=25. && std::sin(Yaw*.017453292519943295)>.62);
    }

    // Project a straight key combination onto a section through the target.
    // Across is the signed distance to the route axis in local coordinates.
    inline int Toward(double Ahead,double Across,double Heading,double Yaw,double Limit)
    {
        if (std::abs(Across)>Limit) return Centre;
        const int Choices[]={Guosun::Direction(Ahead,-Across,Yaw-Heading),
                             Guosun::Direction(1.,0.,Yaw-Heading)};
        for (const auto K:Choices)
        {
            const double A=(Yaw+45.*K-Heading)*.017453292519943295;
            if (std::cos(A)>.65 && std::abs(Across+Ahead*std::tan(A))<=Limit) return K;
        }
        return Turn;
    }
    inline int North(double X,double Y,double Yaw)
    {
        return Toward(2180.-Y,-X,90.,Yaw,184.);
    }
    inline int Loft(double X,double Y,double Yaw)
    {
        return X>3510. ? Toward(X-3510.,2330.-Y,180.,Yaw,196.) : Toward(3510.-X,Y-2330.,0.,Yaw,196.);
    }
}
