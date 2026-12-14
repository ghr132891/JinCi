#pragma once
#include <cmath>

namespace JinCi
{
struct Stick
{
    float X=0,Y=0;
    static Stick Read(float X,float Y)
    {
        const float Length=std::sqrt(X*X+Y*Y);
        if (!(Length>.18f) || !std::isfinite(Length)) return {};
        const float Magnitude=Length>=1.f ? 1.f : (Length-.18f)/.82f;
        return {X*Magnitude/Length,Y*Magnitude/Length};
    }
    bool Active() const { return X!=0 || Y!=0; }
};

// Re-arm only after the stick or trigger returns to rest. Holding a direction
// never walks through a second menu or repeatedly changes the locked target.
struct Flick
{
    bool Armed=true;
    int Step(float V)
    {
        if (!std::isfinite(V)) return 0;
        if (std::abs(V)<.26f) Armed=true;
        if (!Armed || !(std::abs(V)>.59f)) return 0;
        Armed=false;
        return V>0 ? 1 : -1;
    }
};
}
