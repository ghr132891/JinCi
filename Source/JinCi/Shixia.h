#pragma once

namespace JinCi::Shixia
{
    // One corner of the east-pool limestone coping. Retain the foot and
    // joint pitch used by the water ray. Only the upper shoulder recedes.
    struct Lip
    {
        double Inset, Height, Lean;
    };

    inline Lip Profile(int Ring,double Chip,double Seed)
    {
        const double Age=(Chip-1.4)/4.2;
        const double Wear=.72*Age*Age+.28*Seed;
        const double Top=18.22+.19*Seed;
        switch (Ring)
        {
        case 0: return {0.,-4.5,16.};
        case 1: return {0.,16.86-1.19*Wear,4.65+1.36*Age};
        case 2: return {.55+1.87*Wear,Top-.26-.58*Wear,.25+.29*Wear};
        default: return {2.49+3.12*Wear,Top-.14*Age,.04*Age};
        }
    }

    // At the lamp handoff, keep naming the third channel until the ramp
    // takes over. Both the goal and the lower hint use this same interval.
    inline bool Approach(double X,double Third)
    {
        return X<=-23600. && X>Third+120.;
    }
}
