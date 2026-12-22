#pragma once
#include "Canopy.h"
#include "Linglan.h"

namespace JinCi::Chuishou
{
    // Hints run along a solid arm only. In particular never point across the
    // open shaft, or assume that a diagonal input will clear a corner.
    enum class Step { None, Fork, Corner, Along, Face, Hold, Rain, Done, West };
    struct Cue
    {
        Step Kind=Step::None;
        int Id=-1, Key=-1, Other=-1;
    };

    inline Cue Guide(const Canopy& C,double X,double Y,double Yaw)
    {
        if (C.Won() || X<1500. || X>4300. || Y<2800. || Y>5100.) return {};
        for (int I=0;I<3;++I)
        {
            const double R=std::hypot(X-C.KnotX(I),Y-C.KnotY(I));
            if (R>220.) continue;
            if (C.Mask&(1<<I)) return {Step::Done,I};
            if (I==C.Active && C.Rain>0 && R<=145.) return {Step::Rain,I};
            return {Step::Hold,I};
        }
        if (X>3110.) return {};
        const int Side=Y>=3950. ? 0 : 2;
        if (X<=2030. && (std::abs(Y-C.KnotY(Side))>159. || (C.Mask&(1<<Side))))
        {
            const int North=Linglan::Toward(4810.-Y,1800.-X,90.,Yaw,180.);
            const int South=Linglan::Toward(Y-3080.,X-1800.,-90.,Yaw,180.);
            if ((C.Mask&5)==5) return {Step::West};
            if (!(C.Mask&5) && std::abs(Y-3950.)<=200.)
                return {Step::Fork,-1,North,South};
            const int Id=C.Mask&1 ? 2 : C.Mask&4 ? 0 : Side;
            return {Step::Corner,Id,Id==0 ? North : South};
        }
        if (std::abs(Y-C.KnotY(Side))>260.) return {};
        if (C.Mask&(1<<Side)) return C.Mask&2 ? Cue{} : Cue{Step::West};
        const double Across=Y-C.KnotY(Side);
        if (std::abs(Across)>159.) return {};
        const int K=Linglan::Toward(2900.-X,Across,0.,Yaw,159.);
        return {K<0 ? Step::Face : Step::Along,Side,K};
    }

    inline double Unfurl(double Age)
    {
        const double U=std::clamp((Age-.14)/.63,0.,1.);
        return U*U*(3.-2.*U);
    }
}
