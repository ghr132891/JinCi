#pragma once
#include "Guosun.h"

namespace JinCi::Guihuan
{
    enum class Leg { None, Axis, Ring };
    struct Hint { Leg Path=Leg::None; int Key=-1; double Turn=0.,Travel=0.; };

    // Join the central avenue between the two pairs of stone lamps before
    // turning towards the ring. A diagonal shortcut clips the lamp at -7870.
    inline Hint Guide(double X,double Y,double Yaw,double RingX,bool AtDoor=false,double Rise=0.)
    {
        // The last lamp pair is at Y=+/-603, the pillars at +/-482.
        // Keep the diagonal return inside them, including a short overshoot.
        const bool Apron=AtDoor && X> -8650. && X<=RingX+390. && std::abs(Y)<=350.;
        if (X< -9750. || (!Apron && X>RingX+265.) || std::abs(Y)>1900.) return {};
        const bool Axis=!Apron && std::abs(Y)>200.;
        if (Axis && X> -8650.) return {};
        const double DX=Axis ? 0. : RingX-X;
        const double DY=-Y;
        const int K=Guosun::Direction(DX,DY,Yaw);
        constexpr double Rad=.017453292519943295;
        const double A=(Yaw+45.*K)*Rad;
        const double C=std::cos(A),S=std::sin(A);
        const double Turn=std::remainder(std::atan2(DY,DX)/Rad-Yaw,45.);
        if (Axis)
        {
            const double End=X+DY*C/S;
            if (End< -9750.-1.e-6 || End> -8650.+1.e-6) return {Leg::Axis,-1,Turn};
            return {Leg::Axis,K,0.,DY/S};
        }
        // Match the strict, three-dimensional interaction test at the doors.
        const double Dist2=DX*DX+DY*DY;
        if (Apron ? Dist2+Rise*Rise<265.*265. : Dist2<=265.*265.) return {};
        const double Across=DX*S-DY*C;
        if (std::abs(Across)>205.) return {Leg::Ring,-1,Turn};
        // Target 35 cm inside the actual 265 cm E interaction radius.
        return {Leg::Ring,K,0.,DX*C+DY*S-std::sqrt(230.*230.-Across*Across)};
    }
}
