#pragma once
#include "Guosun.h"

namespace JinCi::Linglan
{
    constexpr double VentY=2180.;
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
        return Toward(VentY-Y,-X,90.,Yaw,184.);
    }
    // Only call out the north exit after the runner commits to it. A
    // stationary player on the rim can still ask how to reach the lotus.
    inline bool LeavingFork(double X,double Y,double VX,double VY)
    {
        return Y>240. && Y<=620. && std::abs(X)<=184. && VY>50. && VY>std::abs(VX);
    }
    // Past the vent the landing narrows into the foot of the stairs. Accept
    // a key only if a straight walk reaches the 240 cm use disc.
    inline int BackToVent(double X,double Y,double Yaw)
    {
        const double DY=VentY-Y;
        const int K=Guosun::Direction(-X,DY,Yaw);
        const double A=(Yaw+45.*K)*.017453292519943295;
        if (std::abs(-X*std::sin(A)-DY*std::cos(A))>=240.) return Turn;
        return K;
    }
    inline int Loft(double X,double Y,double Yaw)
    {
        return X>3510. ? Toward(X-3510.,2330.-Y,180.,Yaw,196.) : Toward(3510.-X,Y-2330.,0.,Yaw,196.);
    }
}
