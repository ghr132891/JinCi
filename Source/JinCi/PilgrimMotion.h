#pragma once
#include <algorithm>
#include <cmath>

// Centimetres, seconds, degrees. Kept independent of the renderer so the
// gait, support intervals and knee geometry can be checked without a world.
namespace JinCi::Pilgrim
{
inline double Ease(double A,double B,double X)
{
    const double T=std::clamp((X-A)/(B-A),0.,1.);
    return T*T*(3.-2.*T);
}
inline double Follow(double Now,double Target,double Rate,double Dt)
{
    return Target+(Now-Target)*std::exp(-Rate*Dt);
}

// Height correction is one-sided in swing. A higher step can intercept a
// toe, but an edge falling away under that toe cannot drag the swing down.
inline double Offset(double Lift,double Contact,double Weight)
{
    return std::clamp(Lift,-19.,32.)*(Lift>0 ? Weight : Contact);
}

inline double Touchdown(double Height,double FallSpeed,double Gravity)
{
    if (Height<=0.) return 0.;
    return 2.*Height/(std::sqrt(FallSpeed*FallSpeed+2.*Gravity*Height)+FallSpeed);
}

// Exact critical damping for a piecewise constant target. No substeps even
// on slow frames, and the second cloth segment trails the first.
struct Spring
{
    double Angle=0, Velocity=0;
    double Step(double Goal,double Omega,double Dt)
    {
        const double D=Angle-Goal, C=(Velocity+Omega*D)*Dt, E=std::exp(-Omega*Dt);
        Velocity=(Velocity-Omega*C)*E;
        Angle=Goal+(D+C)*E;
        return Angle;
    }
};

struct Gait
{
    double Speed=0, Phase=0, Move=0, Run=0;
    double Flight=0, Air=0, Fall=0, Compression=0, LandAge=1, Impact=0;
    bool WasFlying=false;
    Spring Trail, Tail, Turn, Twist;

    void Step(double Dt,double Distance,double Velocity,bool Flying,double Vertical,double YawRate)
    {
        Speed=Follow(Speed,std::clamp(Velocity,0.,600.),18,Dt);
        Move=Ease(0,155,Speed);
        Run=Ease(240,600,Speed);
        // Full right-to-right distance of the exported 42 and 26 frame clips.
        // Shorten both the pose and its stride during the idle crossfade.
        if (!Flying && Distance>0)
            Phase=std::fmod(Phase+Distance/((168.+90.*Run)*std::max(.42,Move)),1.);
        if (Flying)
        {
            if (!WasFlying) { Flight=0; Fall=0; }
            Flight+=Dt;
            Fall=std::max(Fall,-Vertical);
            Impact=0;
            LandAge=1;
        }
        else if (WasFlying)
        {
            Impact=Ease(.065,.21,Flight)*Ease(75,635,Fall);
            LandAge=0;
        }
        LandAge+=Dt;
        Compression=Impact*Ease(0,.066,LandAge)*(1.-Ease(.066,.295,LandAge));
        Air=Follow(Air,Flying ? 1. : 0.,Flying ? 19. : 34.,Dt);
        WasFlying=Flying;
        const double Wind=Speed/600.+.45*Air+.28*Compression;
        Trail.Step(Wind,21,Dt);
        Tail.Step(Trail.Angle,14,Dt);
        Turn.Step(std::clamp(YawRate/470.,-1.,1.),15,Dt);
        Twist.Step(Turn.Angle,11,Dt);
    }

    double Support(bool Left) const
    {
        // Authored in pilgrim_rig.py. R touches down at phase 0. L at .5.
        const double U=std::fmod(Phase+(Left ? .5 : 0.),1.);
        const double End=.49-.195*Run;
        const double Weight=1.-Ease(End-.065,End+.075,U)+Ease(.91,1.,U);
        return (1.-Air)*(1.-Move+Move*Weight);
    }
};

struct Triangle
{
    double Reach, Along, Bend;
};
inline Triangle Knee(double Upper,double Lower,double Distance)
{
    const double D=std::clamp(Distance,std::abs(Upper-Lower)+.02,Upper+Lower-.02);
    const double X=(Upper*Upper-Lower*Lower+D*D)/(2.*D);
    return {D,X,std::sqrt(std::max(0.,Upper*Upper-X*X))};
}
}
