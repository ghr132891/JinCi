#pragma once
#include "Guosun.h"

namespace JinCi::Chihen
{
    // The displayed octagonal seats and the old collision boxes are offset.
    // These openings clear both, including a 35 cm capsule and stopping room.
    struct Lane { double Min,Max; };
    constexpr Lane Lanes[]={{480.,605.},{975.,1025.},{1940.,2140.},{2420.,2520.}};

    // The underside of the main span is clear close to its axis. Offer
    // a sidestep only if the entire path stays inside that strip.
    inline int CentreKey(double X,double Y,double Z,double Yaw)
    {
        const double AX=std::abs(X);
        if (Z< -620. || Z> -600. || std::abs(Y)>80. || AX<1800. || AX>2280. ||
            (AX>=1940. && AX<=2140.)) return -1;
        const double DX=std::copysign(2040.,X)-X;
        const int Key=Guosun::Direction(DX,0.,Yaw);
        const double End=Y+DX*std::tan(std::remainder(Yaw+Key*45.,180.)*.017453292519943295);
        return std::abs(End)<=80. ? Key : -1;
    }

    inline int Passage(double X,double Y,double Z,double Yaw)
    {
        const double AX=std::abs(X),AY=std::abs(Y);
        if (Z< -620. || Z> -600. || AY>=410. || AX<440. || AX>2930. ||
            (AX>1100. && AX<1800.)) return -2;
        const double Sign=Y<0. ? -1. : 1.;
        const int K=Guosun::Direction(0.,Sign,Yaw);
        const double Slope=std::tan(std::remainder(Yaw+K*45.-90.*Sign,180.)*.017453292519943295);
        const double End=std::copysign(1.,X)*(X-Sign*(410.-AY)*Slope);
        for (const auto L:Lanes)
            if (AX>=L.Min && AX<=L.Max && End>=L.Min && End<=L.Max)
                return K;
        return -1;
    }
    // All eight keyboard headings share the same correction to a cardinal
    // axis. Only steer when neither a through key nor a sidestep is safe.
    inline int MouseTurn(double X,double Y,double Z,double Yaw)
    {
        if (std::abs(X)<1800. || std::abs(X)>2280. || std::abs(Y)>80. ||
            Passage(X,Y,Z,Yaw)!=-1 || CentreKey(X,Y,Z,Yaw)>=0) return 0;
        const double Error=std::remainder(-Yaw,45.);
        return (Error>0.)-(Error<0.);
    }
}
