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
    static YiJiangPose Sample(const Sanctum& B,double Impact,double Purify)
    {
        const double Tide=std::clamp((B.WaterHeight(0)+10.)/70.,0.,1.);
        // Raise both palms as the double circles converge, release on the echo.
        const double Ring=B.Fighting() ? Ease(B.Time/1.85)*(1.-Ease((B.Time-2.)/.65)) : 0.;
        const double Strike=Impact<0 ? 0. : Ease((Impact-.26)/.21)*(1.-Ease((Impact-.56)/.88));
        const double Clean=Purify<0 ? 0. : Ease(Purify/1.04);
        return {1.5+3.8*Strike+1.8*Ring-1.3*Clean,
                3.7*Ring+2.7*Tide-2.9*Strike,Tide*(B.Phase==2 ? 1. : .56),1.-Clean};
    }
};
}
