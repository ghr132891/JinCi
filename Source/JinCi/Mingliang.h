#pragma once
#include "Guosun.h"
#include "../../Prep/UE59/FishPondRules.h"

namespace JinCi::Mingliang
{
    // Match the 510 x 6000 cm bridge collider and both 1160 cm pavilion floors.
    constexpr double Centre=300., HalfWidth=255., Platform=2920.;
    constexpr bool Deployed(const PondProgress& State,bool Held)
    {
        const auto R=Routes(State);
        return R.CrossCourt && (!R.MainGate || Held);
    }

    enum class Signal { None, North, CentreLine, Edge, Fall };
    struct Cue { Signal What; int Key=-1; double Metres=0.; };
    inline Cue Read(double X,double Y,double Z,double VX,double Yaw,bool Ground)
    {
        const double D=X-Centre,A=std::abs(D);
        if (Y< -3850. || Y>=Platform || Z>1190.) return {Signal::None};
        // Continue through the entire fall, including residual air velocity.
        if (!Ground && Z>30. && Z<993. && std::abs(Y)<Platform && A>=HalfWidth+28. && A<1750.)
            return {Signal::Fall};
        if (A>620.) return {Signal::None};
        if (!Ground || Z<970. || Z>1030.) return {Signal::None};
        const int Inward=Guosun::Direction(-D,0.,Yaw);
        // 35 cm capsule radius; anticipate sideways motion, not travel along
        // the bridge. Suppress the alert once the player is moving back in.
        const double Outward=D>0 ? VX : -VX;
        if (Y> -Platform && A>62. && Outward>=-35. &&
            (A>=HalfWidth-65. || A+Outward*.25>=HalfWidth-35.))
            return {Signal::Edge,Inward};
        if (Y<=-Platform && A>139.) return {Signal::CentreLine,Inward};
        const int North=Guosun::Direction(0.,1.,Yaw);
        // An octant off the centreline is unsafe for a long uninterrupted run.
        // Give a distance without a key if the current heading would leave it.
        const double Angle=(Yaw+North*45.-90.)*.017453292519943295;
        const double Projected=D-std::tan(Angle)*(Platform-Y);
        return {Signal::North,std::abs(Projected)<HalfWidth-55. ? North : -1,(Platform-Y)*.01};
    }
}
