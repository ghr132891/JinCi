#pragma once
#include "Resonance.h"
#include <cmath>

namespace JinCi
{
// A short tap never adjusts the camera. After release or manual movement
// a new press at the table is required, even when the pour is still running.
struct SpringWatch
{
    bool Armed=false;
    double Held=0.,Blend=0.;
    void Press() { Armed=true; Held=0.; }
    double Amount() const { return Blend*Blend*(3.-2.*Blend); }
    void Advance(double dt,bool down,bool free)
    {
        if (!down || !free) Armed=false;
        if (!(dt>0.) || !std::isfinite(dt)) return;
        if (Armed)
        {
            constexpr double Delay=.18, Rise=.41;
            const double advance=std::max(0.,dt-std::max(0.,Delay-Held));
            Held=std::min(Delay,Held+dt);
            Blend=std::min(1.,Blend+advance/Rise);
        }
        else Blend=std::max(0.,Blend-dt/.29);
    }
};

// An optional exhibit. Never write its temporary amounts to the palace puzzle.
struct SpringLesson
{
    static constexpr double Lead=.72, Run=2.25, Settle=3.88;
    static constexpr double Outlet=99., Speed=196., HalfGravity=490.;
    bool Busy=false,Played=false;
    double Clock=0.,Large=5.,Small=0.,PriorLarge=5.,PriorSmall=0.;
    int Start=5,TargetLarge=2,TargetSmall=3;

    bool Begin()
    {
        if (Busy) return false;
        Start=Played && Start==5 ? 2 : 5;
        Shrine Sample;
        Sample.Faces={0,2,3,1};
        Sample.Large=Start;
        if (!Sample.Pour(5)) return false;
        TargetLarge=Sample.Large;
        TargetSmall=Sample.Small;
        PriorLarge=Large;
        PriorSmall=Small;
        Clock=0.;
        Played=Busy=true;
        return true;
    }

    static double Ease(double t)
    {
        t=std::clamp(t,0.,1.);
        return t*t*(3.-2.*t);
    }

    // Integrate r(z)^2 along the conical bands inside SM_Liangquan.
    // The common factor pi cancels when computing the fraction filled.
    static double Radius(double z)
    {
        if (z<53.) return 16.+(z-29.)*20./24.;
        return 36.+(z-53.)*.25;
    }
    static double Capacity(double z)
    {
        const double End=std::min(53.,z);
        const double R=Radius(End),T=Radius(z);
        return (End-29.)*(256.+16.*R+R*R)/3.+
            (z-End)*(1296.+36.*T+T*T)/3.;
    }
    static double Height(double fraction)
    {
        if (fraction<=0.) return 29.;
        if (fraction>=1.) return 72.;
        double a=29.,b=72.;
        for (int i=0;i<15;++i)
        {
            const double z=(a+b)*.5;
            if (Capacity(z)<fraction*Capacity(72.)) a=z;
            else b=z;
        }
        return (a+b)*.5;
    }
    double Flight() const { return std::sqrt((Outlet-1.22*Height(Small/3.))/HalfGravity); }
    double Emitted(double t) const { return TargetSmall*Ease((t-Lead)/Run); }

    // Solve the moving intersection of the falling jet and the rising surface.
    // Until the leading drop arrives the destination must remain empty.
    bool Step(double dt)
    {
        if (!Busy || dt<=0.) return false;
        Clock=std::min(Settle,Clock+dt);
        if (Clock<Lead)
        {
            Large=PriorLarge+(Start-PriorLarge)*Ease(Clock/Lead);
            Small=PriorSmall*(1.-Ease(Clock/Lead));
        }
        else
        {
            Large=Start-Emitted(Clock);
            Small=0.;
            for (int i=0;i<7;++i) Small=Emitted(Clock-Flight());
        }
        if (Clock<Settle) return false;
        Large=TargetLarge;
        Small=TargetSmall;
        Busy=false;
        return true;
    }
};
}
