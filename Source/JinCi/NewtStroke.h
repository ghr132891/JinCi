#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi
{
// Rotations in degrees around the unposed body axes. Compose each delta
// under its parent, rotating about the child's own rest pivot.
struct NewtStroke
{
    struct Joint { double Pitch, Yaw, Roll; };
    Joint Upper, Elbow, Palm, Toes;

    static NewtStroke Sample(double Time,double Surface,double Remaining,double Duration,
                             double Recover,int Side,bool Front)
    {
        // The body settles on the floor at 58 cm. Leave the resting feet
        // entirely unmodified during the low-water warning and recovery.
        if (Surface<=58.) return {};
        auto Smooth=[](double T)
        {
            const double X=std::clamp(T,0.,1.);
            return X*X*(3.-2.*X);
        };
        const double Float=Smooth((Surface-58.)/47.);
        const double Chase=Smooth((224.-Surface)/114.);
        const bool Warning=Duration>0. && Remaining>0.;
        const double Release=Warning ? Smooth(Remaining/.35) : 1.;
        const double Brace=Warning ? Smooth((1.-Remaining/Duration)*2.35)*Release : 0.;
        // A pump can start another warning during recovery. Fade the old
        // clock out before it resets at impact or at the end of a drain.
        const double Coast=Smooth(Recover/.75)*Smooth((1.8-Recover)/.36)*Release;

        // Use the tail's clock. Vary reach with depth rather than changing
        // frequency mid-stroke as the water descends. Diagonal limbs pair up,
        // with the hind limb following the forelimb by 0.35 radians.
        const double End=Front ? 1. : -1.;
        const double Phase=Time*3.25+.45-(Front ? 0. : .35);
        const double Strength=Side*End*(1.+.18*Chase)*(1.-.55*Brace-.15*Coast);
        auto Reach=[&](double Lag){return Strength*std::cos(Phase-Lag);};
        auto Dip=[&](double Lag){return Strength*std::sin(Phase-Lag);};
        auto Turn=[&](double Pitch,double Yaw,double Roll)
        {
            return Joint{Float*Pitch,Float*Side*Yaw,Float*Side*Roll};
        };
        // The palm cups on the backward push and lifts on the return.
        // Opposite shoulder and elbow yaw pull the limb inward at windup.
        return {
            Turn(-.75*End,3.+End*(3.+13.*Brace)-17.*Reach(0.),-7.25+5.3*Dip(0.)-4.*Brace),
            Turn(1.5*End,2.-End*(5.+19.*Brace)-4.*Reach(.32),1.+3.4*Dip(.32)+2.*Brace),
            Turn(7.+7.*Dip(.65),2.-7.*Reach(.65),-1.+5.*Dip(.65)+3.*Brace),
            Turn(3.+5.*Dip(1.),3.-7.*Reach(1.),1.+5.*Dip(1.)+6.*Brace)
        };
    }
};
}
