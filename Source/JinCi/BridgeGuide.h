#pragma once

#include "../../Prep/UE59/FishPondRules.h"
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
    // Same 240 cm safe disc as the journal. Excludes the mud below and
    // the temporary upper crossing, even if their plan positions match.
    constexpr bool OnLotus(const PondProgress& State,double X,double Y,double CapsuleZ)
    {
        return State.Phase==PondPhase::Exposed && CapsuleZ>=52. && CapsuleZ<=142. &&
               X*X+Y*Y<=240.*240.;
    }
    constexpr bool AtFork(const PondProgress& State,double X,double Y,double Z)
    {
        return Routes(State).MainGate && Z>45 && Z<176 && X*X+Y*Y<=620.*620.;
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
