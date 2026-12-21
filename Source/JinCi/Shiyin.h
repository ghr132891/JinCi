#pragma once
#include "SiltTrail.h"
#include <algorithm>

namespace JinCi
{
    // Ephemeral only. The return hint belongs to the tread just climbed,
    // independently of the remaining water carried on the shoes.
    struct FShiyin
    {
        static constexpr float Lifetime=3.6f;
        struct FStone { float Low=0,High=0,Z=0,Moisture=0; int Foot=0; };
        FSiltTrail Trail;
        FStone Stones[FSiltTrail::Count]{};
        float Water=0,Tide=125;
        bool Returning=false;
        int Side=0;
        void Advance(float Dt,double X,double Y,double VX,bool WasWet,bool Wet,bool Shallow,bool Warning)
        {
            if (Dt<=0) return;
            Trail.Tick(Dt,Lifetime);
            const double Edge=std::abs(X);
            const int Bank=X>0 ? 1 : -1;
            if (Side && Side!=Bank) { *this=FShiyin{}; }
            if (std::abs(Y)>420 || Edge<2400 || Edge>4800)
            {
                Returning=false;
                Water=0;
                return;
            }
            const double Out=Bank*VX;
            if (Wet || Shallow)
            {
                Side=Bank;
                Water=1;
            }
            else Water=std::max(0.f,Water-Dt*.47f);
            if (!Warning || Out< -25. || Wet) Returning=false;
            else if ((WasWet || (Shallow && Out>25.)) && Edge>=3000. && Edge<3250.)
                Returning=true;
        }
        bool Active() const { return Water>0 || Trail.Active(); }
    };
}
