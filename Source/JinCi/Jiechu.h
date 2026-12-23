#pragma once
#include "Guosun.h"
#include <initializer_list>

namespace JinCi::Jiechu
{
    constexpr double Axis=1000., Offset=98., Footprint=30.;
    constexpr double First=570., Middle=1450., Last=2330.;
    constexpr double Contact=Footprint+35., Clearance=Contact+8.;
    enum class Leg { None, Through, Outside, Shift, Retreat, Turn };
    struct Advice { Leg State; int Key=-1; };

    // A near-normal sidestep can slide back into the square collider
    // when the camera is angled. Try the next diagonal away from the row
    // on a head-on stop, staying inside the dry approach until centred.
    inline Advice Release(double X,double Y,double Z,double Yaw)
    {
        if (Z< -620. || Z> -600. || Y<410. || Y>=1840. ||
            std::abs(X-Axis)<Offset-Clearance || std::abs(X-Axis)>Offset+Footprint)
            return {Leg::None};
        for (double Row:{First,Middle})
        {
            const double Gap=std::abs(Y-Row);
            if (Gap<Contact-1. || Gap>Clearance+25.) continue;
            const int K=Guosun::Direction(Axis-X,0.,Yaw);
            for (int Key:{K,(K+1)%8,(K+7)%8})
            {
                const double A=(Yaw+Key*45.)*.017453292519943295;
                const double DX=std::cos(A),DY=std::sin(A);
                if ((X-Axis)*DX>=0. || std::abs(DX)<.70 || (Y-Row)*DY< -1.e-6) continue;
                const double End=Y+(Axis-X)*DY/DX;
                if (End>=410. && End<1840.) return {Leg::Shift,Key};
            }
        }
        return {Leg::None};
    }

    // In the NE quadrant the folded stair adds a pair of seats to the
    // former open strip. Test the whole walk to the white stair approach.
    inline Advice Guide(double X,double Y,double Z,double Yaw)
    {
        if (X<475. || X>1180. || Y<410. || Y>=1840. || Z< -620. || Z> -600.)
            return {Leg::None};
        const bool West=X<Axis-Offset;
        const double L=West ? 475. : Axis-Offset+Clearance;
        const double R=West ? Axis-Offset-Clearance : Axis+Offset-Clearance;
        if (X<L || X>R)
        {
            // Clear the post before attempting to cross its centre line.
            for (double Row:{First,Middle})
                if (std::abs(Y-Row)<Contact && X>Axis+Offset)
                {
                    const double Sign=Y>=Row ? 1. : -1.;
                    const int K=Guosun::Direction(0.,Sign,Yaw);
                    const double Drift=(Sign*Clearance+Row-Y)*std::tan((Yaw+K*45.-Sign*90.)*.017453292519943295);
                    if (X-Drift>1180. || X-Drift<Axis+Offset+Contact) return {Leg::Turn};
                    return {Leg::Retreat,K};
                }
            const double Goal=West ? 720. : Axis;
            const int K=Guosun::Direction(Goal-X,0.,Yaw);
            const double A=(Yaw+K*45.)*.017453292519943295;
            const double End=Y+(Goal-X)*std::tan(A);
            if (End<410. || End>=1840.) return {Leg::Turn};
            // At a head-on stop the capsule is already touching the base.
            // Allow a tangent sidestep without consuming the forward margin.
            for (double Row:{First,Middle})
            {
                if (std::abs(Y-Row)<Contact && std::abs(End-Y)<.01) continue;
                if (std::abs(End-Row)<Contact || (End-Row)*(Y-Row)<=0.)
                    return {Leg::Turn};
            }
            return {Leg::Shift,K};
        }
        const int K=Guosun::Direction(0.,1.,Yaw);
        const double End=X-(1840.-Y)*std::tan((Yaw+K*45.-90.)*.017453292519943295);
        if (End<L || End>R) return {Leg::Turn};
        return {West ? Leg::Outside : Leg::Through,K};
    }
}
