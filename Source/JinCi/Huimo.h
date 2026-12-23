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
        int AlignSide=0, ApproachKey=-1;

        // A narrow dead band makes an oblique camera alternate keys every
        // few steps. Finish a correction before asking for forward motion.
        bool CentreGate(double Y)
        {
            ApproachKey=-1;
            if (AlignSide*Y<35.) AlignSide=0;
            if (std::abs(Y)>215.) AlignSide=Y>0. ? 1 : -1;
            return AlignSide!=0;
        }
        int TowardsRuler(double DX,double DY,double Yaw)
        {
            AlignSide=0;
            if (ApproachKey>=0)
            {
                const double Angle=(Yaw+45.*ApproachKey)*.017453292519943295;
                const double X=std::cos(Angle),Y=std::sin(Angle);
                const double Forward=DX*X+DY*Y,Miss=std::abs(DX*Y-DY*X);
                // Stay on an inward heading if it will enter the 175 cm
                // interaction radius, leaving room for movement smoothing.
                if (Forward>0. && (Miss<135. || Miss<Forward*.62)) return ApproachKey;
            }
            return ApproachKey=Bearing(DX,DY,Yaw);
        }

        void Arrive(bool Clear)
        {
            AlignSide=0;
            ApproachKey=-1;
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
