#include "../../Source/JinCi/HeronExpression.h"
#include <cassert>
#include <cstdio>

namespace
{
using JinCi::Pilgrim::HeronExpression;

void Idle(int Hz)
{
    const double Dt=1./Hz;
    HeronExpression Face;
    int Blinks=0;
    double Start=0.,Contact=0.,Short=10.,Long=0.,LastStart=0.;
    for (int Frame=1;Frame<=30*Hz;++Frame)
    {
        const double Before=Face.Blink;
        Face.Step(Dt);
        assert(Face.Blink>=0. && Face.Blink<=1. && Face.Resolve==.08);
        if (Before==0. && Face.Blink>0.)
        {
            Start=Frame*Dt;
            if (Blinks>0)
            {
                Short=std::min(Short,Start-LastStart);
                Long=std::max(Long,Start-LastStart);
            }
            LastStart=Start;
        }
        if (Before<1. && Face.Blink==1.)
        {
            Contact=Frame*Dt;
            assert(Contact-Start<=.064+Dt);
            ++Blinks;
        }
        if (Before>0. && Face.Blink==0.)
        {
            assert(Contact>=Start);
            assert(Frame*Dt-Contact>.14-Dt);
            assert(std::abs(Frame*Dt-Start-.25)<=Dt+.000001);
        }
        const auto Saved=Face;
        Face.Step(0.,.3,.4,.2,.3);
        assert(Saved.Blink==Face.Blink && Saved.Resolve==Face.Resolve);
    }
    assert(Blinks==8 && Short<2.8 && Long>4.9);
}

void Action(int Hz,int Id,double Duration)
{
    HeronExpression Face;
    const double Dt=1./Hz;
    // Arm an idle blink so it would otherwise land in the middle of the gesture.
    Face.Step(2.);
    double Peak=0.,Lids=0.;
    for (int I=0;I*Dt<Duration;++I)
    {
        const double T=I*Dt/Duration;
        Face.Step(Dt,Id==0 ? T : -1.,Id==1 ? T : -1.,Id==2 ? T : -1.,Id==3 ? T : -1.);
        assert(Face.Resolve>=0 && Face.Resolve<=1 && Face.Blink>=0 && Face.Blink<=1);
        Peak=std::max(Peak,Face.Resolve);
        Lids=std::max(Lids,Face.Blink);
    }
    if (Id<2) assert(Peak>.81 && Lids==0.);
    if (Id==2) assert(Peak>.99 && Lids==1.);
    if (Id==3) assert(Peak==.08 && Lids==.53);
    for (int I=0;I<Hz/3;++I) Face.Step(Dt);
    assert(Face.Resolve==.08 && Face.Blink==0.);
    // The deferred blink is allowed to finish after the gesture.
    for (int I=0;I<Hz;++I)
    {
        Face.Step(Dt);
        if (Face.Blink==1.) return;
    }
    assert(false);
}
}

int main()
{
    for (int Hz:{30,60,120,144})
    {
        Idle(Hz);
        Action(Hz,0,.42);
        Action(Hz,1,.50);
        Action(Hz,2,.24);
        Action(Hz,3,.80);
    }
    HeronExpression Interrupted;
    Interrupted.Step(.02,.33);
    Interrupted.Step(.01);
    assert(Interrupted.Resolve>.5 && Interrupted.Resolve<.93);
    for (int I=0;I<30;++I) Interrupted.Step(.01);
    assert(Interrupted.Resolve==.08);
    std::puts("Heron expression: blink, pause, cast, echo, recoil and sip at 30/60/120/144 Hz");
}
