#pragma once
#include "Linglan.h"

namespace JinCi::Longchu
{
    constexpr double WheelX=3090.,WheelY=2130.,PathY=2350.,DeckZ=1400.;
    // Keep the initial sphere at the old approach point. Extend it along
    // the short path up to the new mounting so E works beside the rotor.
    inline bool NearWheel(double X,double Y,double Z)
    {
        const double DX=X-WheelX,DY=Y<WheelY ? Y-WheelY : Y>PathY ? Y-PathY : 0.,DZ=Z-DeckZ;
        return DX*DX+DY*DY+DZ*DZ<153.*153.;
    }

    enum class Goal { None, Wheel, Latch, Return, Edge, Turn };
    struct Advice { Goal State; int Key=-1; };

    // The valve and the pillar are independent interactions on the same plank.
    // A player who has walked past the optional valve can keep going west.
    inline Advice Guide(double X,double Y,double Yaw,bool Armed,bool Open,bool CanLatch)
    {
        if (CanLatch) return {Goal::Latch};
        if (!Armed) return {Goal::None};
        if (X<=2250.) return {Goal::None};
        const bool Wheel=!Open && X>=2890.;
        const double Target=Wheel ? WheelX : 2150.;
        const double Offset=Y-2330.;
        const double Side=Target>X ? 1. : -1.;
        const int Key=Linglan::Toward(std::abs(Target-X),Side*Offset,Side>0. ? 0. : 180.,Yaw,110.);
        if (Key==Linglan::Centre)
            return {Goal::Edge,Guosun::Direction(0.,-Offset,Yaw)};
        if (Key<0) return {Goal::Turn};
        return {Wheel ? Goal::Wheel : Goal::Return,Key};
    }
}
