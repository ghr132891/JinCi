#pragma once
#include <cmath>

namespace JinCi::Guosun
{
    // Surface edges from build_court.py. Leave ~60 cm of travel in reserve
    // when running at 600 cm/s with the courtyard's 500 cm/s jump.
    constexpr double Lip=-2210., Far=-1915., Mark=-2460., Centre=-3500.;
    enum class Cue { None, Align, Run, Slow, Jump, Back, Air, Crossed, Recover };
    struct Advice { Cue State; double X=0,Y=0; };

    inline Advice Guide(double X,double Y,double Z,double VX,double VY,bool Ground,bool Slow)
    {
        const double DY=Centre-Y;
        if (X< -3775 || X>925 || Y< -4080 || Y> -2850 || Z>1200) return {Cue::None};
        if (Z<984.)
            return !Ground && X>Lip-80. && X<Far+80. && Z>875. && std::abs(DY)<365. ? Advice{Cue::Recover} : Advice{Cue::None};
        if (!Ground)
            return X>=Mark-150 && X<Far+420 && VX>0 ? Advice{Cue::Air} : Advice{Cue::None};
        if (X>=Far-26.) return {Cue::Crossed,300.-X,DY};
        if (X>Lip+26.) return {Cue::None};
        // Aim along the plank before building speed. Do not ask for a jump
        // from standstill at the very lip, even when Ctrl has been released.
        if (std::abs(DY)>155.) return {Cue::Align,0.,DY};
        if (X>=Mark && VX>=565. && std::abs(DY-VY*1.02)<296. && !Slow) return {Cue::Jump};
        if (X>=Mark && (VX<485. || Slow || std::abs(DY-VY*1.02)>=296.)) return {Cue::Back,-1.,0.};
        if (Slow) return {Cue::Slow,1.,0.};
        return {Cue::Run,1.,0.};
    }

    inline int Direction(double DX,double DY,double Yaw)
    {
        const double Angle=std::atan2(DY,DX)*180./3.141592653589793-Yaw;
        return (int(std::lround(Angle/45.))%8+8)%8;
    }
}
