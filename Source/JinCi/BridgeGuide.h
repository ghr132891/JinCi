#pragma once

#include "../../Prep/UE59/FishPondRules.h"
#include "Guosun.h"
#include <cmath>

namespace JinCi::BridgeGuide
{
    enum class Way { Hall, Palace, Gallery };
    struct Direction { double X,Y; };
    constexpr Direction Axis(Way Route)
    {
        return Route==Way::Palace ? Direction{0,-1} : Route==Way::Gallery ? Direction{0,1} : Direction{1,0};
    }
    constexpr bool Prepared(const PondProgress& State,Way Route)
    {
        return Routes(State).MainGate &&
               (Route==Way::Hall || (Route==Way::Palace ? State.HasWedge : State.PillarReady));
    }
    constexpr double LotusRadius=240.;
    // Same 240 cm safe disc as the journal. Excludes the mud below and
    // the temporary upper crossing, even if their plan positions match.
    constexpr bool OnLotus(const PondProgress& State,double X,double Y,double CapsuleZ)
    {
        return State.Phase==PondPhase::Exposed && CapsuleZ>=52. && CapsuleZ<=142. &&
               X*X+Y*Y<=LotusRadius*LotusRadius;
    }
    constexpr bool AtFork(const PondProgress& State,double X,double Y,double Z)
    {
        return Routes(State).MainGate && Z>45 && Z<176 && X*X+Y*Y<=620.*620.;
    }
    // Up to 620 cm, even the worst 22.5 degree keyboard heading intersects
    // the disc. Measure along that heading, rounding up to the next 10 cm.
    struct Approach { int Key,Decimetres; };
    inline Approach ToLotus(double X,double Y,double Yaw)
    {
        const int K=Guosun::Direction(-X,-Y,Yaw);
        const double A=(Yaw+45.*K)*.017453292519943295;
        const double Along=-X*std::cos(A)-Y*std::sin(A);
        const double Side=X*std::sin(A)-Y*std::cos(A);
        const double Chord=LotusRadius*LotusRadius-Side*Side;
        if (Chord<0. || Along<=0.) return {K,0};
        return {K,int(std::ceil((Along-std::sqrt(Chord))*.1))};
    }
    // Recover from the rail before aiming down the long arm. Only
    // indicate a sidestep if its projection stays on the same arm.
    inline int RailKey(double X,double Y,double Yaw)
    {
        if (std::abs(X)<=205. || std::abs(X)>=270. || Y<=620. || Y>=1800.) return -1;
        const int K=Guosun::Direction(-X,0.,Yaw);
        const double A=std::remainder(Yaw+K*45.,180.)*.017453292519943295;
        const double End=Y-X*std::tan(A);
        return End>620. && End<1800. ? K : -1;
    }
    // Signed mouse correction from the selected key heading to the
    // centre of the lotus. Normalise across the -180 / +180 seam.
    inline int LotusTurn(double X,double Y,double Yaw,int Key)
    {
        const double Goal=std::atan2(-Y,-X)*180./3.141592653589793;
        const double Delta=std::remainder(Goal-Yaw-45.*Key,360.);
        return (Delta>0.)-(Delta<0.);
    }
    // Target the exits, not the distant rooms. Each leg starts on the bridge.
    // Positive screen Y points down. Use the camera yaw even while standing still.
    inline Direction Needle(Way Route,double X,double Y,double YawDegrees)
    {
        const auto D=Axis(Route);
        const double A=YawDegrees*.017453292519943295;
        const double U=1000.*D.X-X,V=1000.*D.Y-Y;
        const double Length=std::hypot(U,V);
        if (Length<.001) return {0.,-1.};
        return {(V*std::cos(A)-U*std::sin(A))/Length,-(U*std::cos(A)+V*std::sin(A))/Length};
    }
}
