#pragma once
#include <cmath>

namespace JinCi::Yuling
{
    constexpr double Delay=.36, Repeat=1.4, End=4.2;
    // Degrees about the suspension pin. Use the same function with
    // a delayed argument for the image below the lip of the bowl.
    inline double Angle(double Age)
    {
        if (Age<0. || Age>=End) return 0.;
        return 16.*std::sin(5.42*Age)*std::exp(-1.51*Age);
    }
    struct Strike
    {
        double Start=-10.;
        bool Pending=false;
        bool Ring(double Now)
        {
            if (Now-Start<Repeat) return false;
            Start=Now;
            Pending=true;
            return true;
        }
        bool Echo(double Now)
        {
            if (!Pending || Now-Start<Delay) return false;
            Pending=false;
            return Now-Start<Repeat;
        }
        void Cancel() { Start=-10.; Pending=false; }
    };
}
