#pragma once
#include "Sanctum.h"

namespace JinCi
{
// All timing comes from the playable encounter. These curves cannot move
// the damage window, affect the seal test or change the stored outcome.
struct YiJiangPose
{
    double Bow,Gesture,Current,Veil;
    static double Ease(double X)
    {
        X=std::clamp(X,0.,1.);
        return X*X*(3.-2.*X);
    }
    static double DrumBase(double Impact)
    {
        // Accelerate towards contact, dwell briefly, ease back under the rafters.
        const double Fall=std::clamp(Impact/.45,0.,1.);
        return 548.+517.*(1.-Fall*Fall)+540.*Ease((Impact-.54)/.74);
    }
    static double Recoil(double Impact,int Side)
    {
        const double Start=.45+.16*Side;
        return (.145-.035*Side)*Ease((Impact-Start)/.21)*(1.-Ease((Impact-Start-.21)/.71));
    }
    static YiJiangPose Sample(const Sanctum& B,double Impact,double Purify)
    {
        const double Tide=std::clamp((B.WaterHeight(0)+10.)/70.,0.,1.);
        // Raise both palms as the double circles converge, release on the echo.
        const double Ring=B.Fighting() ? Ease(B.Time/1.85)*(1.-Ease((B.Time-2.)/.65)) : 0.;
        const double Strike=Impact<0 ? 0. : Ease((Impact-.26)/.21)*(1.-Ease((Impact-.56)/.88));
        const double Clean=Purify<0 ? 0. : Ease(Purify/1.04);
        // A heavy nod followed by a small recovery. Both hands yield as
        // the core opens. Gate the curves with the battle clock, not FPS.
        const double Recover=Impact<0 ? 0. : Ease((Impact-.68)/.5)*(1.-Ease((Impact-1.18)/.64));
        return {2.3+6.1*Strike+1.93*Ring-1.78*Clean-1.26*Recover,
                4.9*Ring+2.75*Tide-4.35*Strike+1.7*Recover,Tide*(B.Phase==2 ? 1. : .56),1.-Clean};
    }
};
}
