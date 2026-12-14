#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi
{
// Joint limits and pivots match the three common-origin Blender exports.
// All samples depend only on simulation time and the existing encounter state.
struct NewtPose
{
    double Height, JawPitch, TailYaw;
    // High water hides the muzzle until the telegraph. Sink only the
    // display mesh, never the impact plane or the gameplay marker.
    double DiveHeight(double Surface) const
    {
        auto Ease=[](double T) {
            const double U=std::clamp(T,0.,1.);
            return U*U*(3.-2.*U);
        };
        const double Flood=Ease((Surface-110.)/130.);
        const double Rise=Ease((-JawPitch-1.7)/3.3);
        return Height-Flood*(38.-17.*Rise);
    }
    static NewtPose Sample(double Time,double Surface,double Remaining,double Duration,double Recover)
    {
        auto Smooth=[](double T)
        {
            const double X=std::clamp(T,0.,1.);
            return X*X*(3.-2.*X);
        };
        const double Depth=std::max(0.,Surface-58.);
        const double Swim=Smooth(Depth/36.);
        const double Lift=Depth+Swim*(8.+7.*std::sin(Time*2.9+5.));
        // Open as the warning circle contracts. Ease shut just before impact.
        const double Windup=Duration>0. && Remaining>0. ?
            Smooth((1.-Remaining/Duration)*2.2)*Smooth(Remaining/.23) : 0.;
        const double Gill=.5+.5*std::sin(3.45*Time-.8);
        // Increase breathing late, after both pump resets have settled.
        // A pump warning can start before the old recovery has expired.
        const double Fade=Remaining>0. ? Smooth(Remaining/.23) : 1.;
        const double Breath=Smooth(Recover)*Smooth((1.8-Recover)/.28)*Fade;
        const double Rest=.24+(.87+.55*Breath)*Gill;
        const double Open=Rest+(5.-Rest)*Windup;
        const double Sweep=(1.65+7.25*Swim)*(1.-.48*Windup);
        const double Bend=.84*std::sin(3.25*Time+.45)+.16*std::sin(6.5*Time-.62);
        return {Lift,-Open,Sweep*Bend};
    }
};
}
