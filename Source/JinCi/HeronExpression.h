#pragma once

#include "PilgrimMotion.h"

namespace JinCi::Pilgrim
{
// Only advance on simulation time. A short repeating sequence gives the
// involuntary blink an uneven rhythm without consuming gameplay randomness.
struct HeronExpression
{
    double Blink=0., Resolve=.08;

    void Step(double Dt,double Seal=-1.,double Echo=-1.,double Hurt=-1.,double Drink=-1.)
    {
        if (Dt<=0.) return;
        constexpr double Intervals[]={3.76,2.62,4.35,3.13,5.07,2.89,3.48};
        // Defer an upcoming blink during a gesture. Never interrupt the
        // reopening if an action starts with the lids already touching.
        if (Clock<0 && (Seal>=0 || Echo>=0 || Hurt>=0 || Drink>=0))
            Clock=std::min(Clock,-.43);
        Clock+=Dt;
        while (Clock>=.25)
        {
            Clock-=Intervals[Beat];
            Beat=(Beat+1)%7;
        }

        auto Pulse=[](double T,double Close,double Hold,double End)
        {
            return Ease(0.,Close,T)*(1.-Ease(Hold,End,T));
        };
        // The idle clock is in seconds. Gestures use the same normalized
        // phases as their skeletal clips, including the 0.24 s recoil.
        const double Reflex=Pulse(Hurt,.20,.39,.95);
        const double Sip=Pulse(Drink-.16,.21,.49,.77);
        Blink=std::max({Pulse(Clock,.064,.105,.25),Reflex,.53*Sip});

        // Lead with the brow before the hand reaches full extension.
        // Release smoothly even when a recoil cancels a cast mid-gesture.
        const double Tension=std::max({.85*Pulse(Seal,.20,.48,.94),
                                        .74*Pulse(Echo,.13,.41,.93),
                                        .92*Pulse(Hurt,.18,.48,1.)});
        const double Goal=.08*(1.-Sip)+Tension;
        Resolve=std::max(Goal,Follow(Resolve,Goal,31.,Dt));
        if (Resolve-Goal<.0005) Resolve=Goal;
    }

private:
    double Clock=-2.17;
    int Beat=0;
};
}
