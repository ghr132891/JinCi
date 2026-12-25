#pragma once
#include "Guosun.h"

namespace JinCi::Zhuji
{
    enum class Leg { None, Foot, Centre, Hall };
    struct Cue { Leg Step; int Key=-1; };

    // Below the deck there is no direct route through the stair side.
    // Follow the open strip to the bottom riser before turning across.
    inline Cue Skirt(double X,double Y,double Z,double Yaw)
    {
        const double AX=std::abs(X),AY=std::abs(Y);
        const bool Outer=AX>=1800. && AX<=2930.;
        const bool Inner=AX>=475. && AX<=1100.;
        if ((!Outer && !Inner) || AY<410. || AY>=1840. || Z< -620. || Z> -600.) return {Leg::None};
        const double Heading=Y>0. ? 90. : -90.;
        const int K=Guosun::Direction(0.,Y,Yaw);
        const double Slope=std::tan((Yaw+K*45.-Heading)*.017453292519943295);
        const double EndX=std::copysign(1.,X)*(X-std::copysign(1890.-AY,Y)*Slope);
        const bool Safe=Outer ? EndX>=1800. && EndX<=2930. : EndX>=475. && EndX<=1100.;
        return {Leg::Foot,Safe ? K : -1};
    }

    // Lead south through the dry approach to the west stair. Bias the
    // bearing toward the centre of the walk before reaching the open risers.
    inline int WestApproach(double X,double Y,double Z,double Yaw)
    {
        if (X< -3480. || X>= -3080. || Y<=370. || Y>1300. || Z<210. || Z>310.) return -1;
        return Guosun::Direction(-3280.-X,-220.,Yaw);
    }

    // Keep a fast north-side approach on its current line until the
    // bridge is directly to the left or right of the travel direction.
    inline bool FinishingApproach(double X,double Y,double Z,double VX,double VY)
    {
        return X>=-3480. && X< -3080. && Y>100. && Y<=370. && Z>=150. && Z<=310. &&
               std::abs(VX)<60. && VY<=-360.;
    }

    // The 840 cm western stair narrows to a six-metre deck. Centre on
    // the apron first, then steer between the rail bases toward the lotus.
    inline Cue West(double X,double Y,double Z,double Yaw)
    {
        if (X< -3480. || X>= -1670. || Z<75. || Z>310. ||
            std::abs(Y)>(X< -3000. ? 370. : 250.) || (X> -2950. && Z>115.))
            return {Leg::None};
        if (std::abs(Y)>125.)
            return {Leg::Centre,Guosun::Direction(0.,-Y,Yaw)};
        return {Leg::Hall,Guosun::Direction(255.,-Y,Yaw)};
    }

    // In the 5 m breaks between the rails, first clear the end of the
    // flight, then face east. Keep diagonal keyboard travel inside the lane.
    inline Cue Deck(double X,double Y,double Z,double VY,double Yaw)
    {
        const double AX=std::abs(X),AY=std::abs(Y);
        if (AX<1230. || AX>1670. || AY>405. || Z<=75. || Z>107. ||
            (AY>110. && std::copysign(1.,Y)*VY>20.)) return {Leg::None};
        const bool Centre=AY>110.;
        const double Heading=Centre ? (Y>0. ? -90. : 90.) : 0.;
        const int K=Centre ? Guosun::Direction(0.,-Y,Yaw) : Guosun::Direction(1.,0.,Yaw);
        const double Slope=std::tan((Yaw+K*45.-Heading)*.017453292519943295);
        if (Centre)
        {
            const double EndX=X+Y*Slope;
            return {Leg::Centre,std::abs(std::abs(EndX)-1450.)<=205. ? K : -1};
        }
        const double EndY=Y+((X>0. ? 1780. : -1120.)-X)*Slope;
        return {Leg::Hall,std::abs(EndY)<210. ? K : -1};
    }
}
