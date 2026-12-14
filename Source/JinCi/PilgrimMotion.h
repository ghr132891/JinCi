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
constexpr double MaxSupportDown=28., MaxSupportUp=32.;
inline double Offset(double Lift,double Contact,double Weight)
{
    const double Down=19.+(MaxSupportDown-19.)*Ease(.52,.95,Contact);
    return std::clamp(Lift,-Down,MaxSupportUp)*(Lift>0 ? Weight : Contact);
}

// The boot in pilgrim.py spans X=[-6.07,16.67]. Stay slightly inside the
// rounded ends. Only a supporting foot needs both ends in the same frame.
constexpr double HeelX=-4.7, ToeX=15.3, SoleDepth=10.;
inline int SoleProbes(double Contact,double AnkleZ)
{
    if (Contact>.25) return 2;
    return Contact>.025 || AnkleZ<-66. ? 1 : 0;
}

// Z is measured relative to the unrotated sole. Along and Across are the
// plane gradients in the heading of the shoe, not those of the capsule.
struct Tread
{
    double Z=0, Along=0, Across=0;
    bool Hit=false;
};
struct SupportPlane
{
    double Lift=0, Along=0, Across=0;
    bool Valid=false;
};
inline SupportPlane AtAnkle(const Tread& Surface,double X,double Clearance)
{
    if (!Surface.Hit) return {};
    const double A=Surface.Along, B=Surface.Across;
    // The perpendicular distance from the ankle to the plane stays 10 cm.
    const double Lift=Surface.Z-X*A+SoleDepth*(std::sqrt(1.+A*A+B*B)-1.);
    // Accept the 24 cm upper stair. A distant floor under a ledge or a
    // tall obstacle shouldn't displace a boot resting on the other end.
    if (Lift+Clearance < -MaxSupportDown || Lift+Clearance > 34.) return {};
    return {Lift,A,B,true};
}
inline SupportPlane FitSole(const Tread& Heel,const Tread& Toe,double Clearance)
{
    const auto H=AtAnkle(Heel,HeelX,Clearance), T=AtAnkle(Toe,ToeX,Clearance);
    if (!H.Valid) return T;
    if (!T.Valid) return H;
    // Compare planes at the ankle, not the raw heights. A continuous
    // incline has one intercept. Different treads must never create a ramp.
    if (std::abs(H.Lift-T.Lift)>1. || std::abs(H.Along-T.Along)>.1 ||
        std::abs(H.Across-T.Across)>.1)
        return H.Lift>T.Lift ? H : T;
    return {std::max(H.Lift,T.Lift),.5*(H.Along+T.Along),.5*(H.Across+T.Across),true};
}

// Compensate a capsule step immediately when a loaded boot stays on the
// same tread. Damping the local offset alone would lift it a second time.
struct Plant
{
    double Value=0, LastAnkle=0, LastGoal=0;
    bool Loaded=false;
    double Step(double Ankle,double Lift,bool Supported,double Dt,double Contact=1.,double Weight=1.)
    {
        // Compare the tread itself before weighting or limiting the offset.
        const double Goal=Ankle+Lift;
        const double Desired=Offset(Lift,Contact,Weight);
        if (Loaded && Supported && std::abs(LastGoal-Goal)<2.)
            Value=std::clamp(Value+(LastAnkle-Ankle),-MaxSupportDown,MaxSupportUp);
        LastAnkle=Ankle;
        LastGoal=Goal;
        Loaded=Supported;
        Value=Follow(Value,Desired,Desired>Value ? 57. : 30.,Dt);
        return Value;
    }
};

// Both legs share one pelvis. First use spare knee flexion, then lower the
// hips only by the remaining shortfall of the more extended supporting leg.
struct Pelvis
{
    double Drop=0.;
    void Include(double Height,double Contact,double TargetZ,double HorizontalSq,double LegLength)
    {
        const double Length=LegLength-.15;
        const double Reach=std::sqrt(std::max(0.,Length*Length-HorizontalSq));
        const double Limit=std::clamp(-Height,17.,MaxSupportDown);
        Drop=std::max(Drop,std::min(Limit,Contact*(-TargetZ-Reach)));
    }
    double Sink(double Compression) const
    {
        // A deep stair can require more than 17 cm. Landing bounce cannot
        // take us beyond that budget or add to an already deep step.
        return -std::max(Drop,std::min(17.,Drop+9.5*Compression));
    }
};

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
