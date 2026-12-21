#pragma once
#include <cmath>
#include "SpringLesson.h"

namespace JinCi
{
    // The original rubbing is awarded by the press, independent of the lens.
    // The two ink lines converge only after the journal's epilogue is true.
    struct FInkReading
    {
        SpringWatch Lens;
        double Time=-1.;
        bool Clean=false,Reviewed=false;
        static constexpr double Duration=2.1;

        void Arrive(bool Clear)
        {
            Lens={};
            Time=-1.;
            Clean=Clear;
            Reviewed=false;
        }
        void Read(bool Clear,bool Hold)
        {
            Clean=Clear;
            Reviewed=Clear;
            Time=Clear ? -1. : 0.;
            if (Hold) Lens.Press();
        }
        bool Advance(double Dt,bool Held,bool Still)
        {
            Lens.Advance(Dt,Held,Still);
            if (Time<0. || Dt<=0. || !std::isfinite(Dt)) return false;
            Time+=Dt;
            if (Time>=Duration) Time=-1.;
            return true;
        }
        double Rise() const { return Time<0. ? 0. : Time/Duration; }
        static int Bearing(double DX,double DY,double Yaw)
        {
            const double Delta=std::atan2(DY,DX)*57.29577951308232-Yaw;
            const int Octant=int(std::floor(std::remainder(Delta,360.)/45.+.5));
            return (Octant+8)%8;
        }
    };
}
