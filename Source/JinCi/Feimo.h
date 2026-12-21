#pragma once
#include <cmath>

namespace JinCi::Feimo
{
    // Octants relative to the same camera yaw as the keyboard movement basis.
    // Only advertise an exit if the projected crossing is on a usable tread.
    inline int Exit(double X,double Y,double Z,double Yaw,double Wet)
    {
        const double Distance=3000.-std::abs(X);
        if (Wet<=0. || Distance<=0. || Distance>570. || Z<48. || std::abs(Y)>355.) return -1;
        const double Side=X>0. ? 1. : -1.;
        int Best=-1;
        double Score=0.;
        for (int I=0; I<8; ++I)
        {
            const double Angle=(Yaw+45.*I)*.017453292519943295;
            const double Out=Side*std::cos(Angle);
            if (Out<.55) continue;
            const double Travel=Distance/Out;
            const double Landing=Y+std::sin(Angle)*(Travel+56.);
            if (std::abs(Landing)>365. || Travel>240.*(3.-Wet-.16)) continue;
            const double Value=Out-.00045*std::abs(Landing);
            if (Value>Score) { Score=Value; Best=I; }
        }
        return Best;
    }

    // Speed in cm/s. The warning ripple on a dry rim never throws water.
    inline double Strength(bool Immersed,bool Wading,double Speed,bool Impact)
    {
        if ((!Immersed && !Wading) || Speed<24.) return 0.;
        const double K=std::fmin(1.,Speed/560.);
        return (Impact ? .69 : Wading ? .26 : .34)+K*(Impact ? .39 : .28);
    }

    inline double Lift(double Speed,double T)
    {
        return T*(Speed-490.*T);
    }
    struct Burst
    {
        double Strength=0.,Yaw=0.,Level=0.;
        bool Live(double Age,double Surface) const
        {
            return Strength>0. && Age>=0. && Age<.064+2.*319.*Strength/980. && std::abs(Surface-Level)<5.;
        }
    };
}
