#pragma once
#include "Guosun.h"
#include <algorithm>

namespace JinCi::Tinggen
{
    enum class Cue { None, Rubbing, Read, Foot, Climb, Descend, Canal };
    struct Advice { Cue State; double Metres=0.; int Key=-1; };

    // All eight input headings are 45 degrees apart. Face straight up
    // the stair only while the current line already clears both sides.
    inline int TurnOnStairs(const Advice& A,double X,double Yaw)
    {
        if (A.Key>=0 || (A.State!=Cue::Climb && A.State!=Cue::Descend && A.State!=Cue::Canal) ||
            std::abs(std::abs(X)-1450.)>=(A.State==Cue::Canal ? 155. : 205.)) return 0;
        const double Correction=std::remainder(-Yaw,45.);
        return (Correction>0.)-(Correction<0.);
    }

    // Only the clear fan in front of a flight has a direct line to its foot.
    // Mirror the four 470 cm stairs, but keep the rubbing in its own corner.
    inline Advice Guide(double X,double Y,double Z,double Yaw,bool Known,bool CanRead,
                        double PageX,double PageY,double VY)
    {
        const double AX=std::abs(X), AY=std::abs(Y);
        const double DX=(X<0 ? -1450. : 1450.)-X;
        const double In=Y<0 ? 1. : -1.;
        if (Z< -620. || Z>75. || AY<332. || AY>3000. || AX>3000.) return {Cue::None};
        if (!Known && CanRead) return {Cue::Read};
        const bool Seek=!Known && X>1100. && Y<=-1850.;
        const bool AtFoot=AY>=1830. && AY<1960. && std::abs(DX)<170.;
        if (Z> -600. || (AtFoot && !Seek))
        {
            // Compare capsule height with the pitch of the treads, including
            // the rounded transition from mud to the first riser.
            const double Pitch=-580.+(1810.-std::min(AY,1870.))*28./60.;
            if (std::abs(DX)>220. || AY>1960. || std::abs(Z-Pitch)>28.)
                return {Cue::None};
            // A player descending from the deck may be seeking the side door.
            // Do not steer back uphill while walking towards the pond floor.
            const bool Down=In*VY< -20.;
            const bool Canal=Down && X>0. && Y>0.;
            if (Down && !Canal && AY>=1840.) return {Cue::None};
            const double Heading=Down ? -In : In;
            const int K=Guosun::Direction(0.,Heading,Yaw);
            const double Travel=Down ? (Canal ? 2130. : 1840.)-AY : AY-300.;
            const double Drift=Travel*std::tan((Yaw+K*45.-Heading*90.)*.017453292519943295);
            const auto State=Canal ? Cue::Canal : Down ? Cue::Descend : Cue::Climb;
            const bool Safe=std::abs(DX+Heading*Drift)<(Canal ? 155. : 205.);
            return {State,Travel*.01,Safe ? K : -1};
        }
        auto Toward=[Yaw](Cue State,double U,double V)->Advice {
            return {State,std::hypot(U,V)*.01,Guosun::Direction(U,V,Yaw)};
        };
        if (Seek)
            return Toward(Cue::Rubbing,PageX-X,PageY-Y);
        if (AX<440. || AY<1840.) return {Cue::None};
        return Toward(Cue::Foot,DX,In*(AY-1840.));
    }
}
