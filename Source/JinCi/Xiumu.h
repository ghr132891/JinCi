#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi
{
// Each bronze base owns one seal. Only the projection moves. Its step is
// sampled once at warning onset so moving away cannot redirect a stomp.
struct WoodSeal
{
    static constexpr double Reach=150, HalfWidth=79, HalfLength=70;
    static constexpr float Ring=1.20f, Window=.90f, FallTime=.55f;
    double X=0,Y=0;
    bool Armed=false, Broken=false;
    float Falling=0;

    void Warn(double DX,double DY)
    {
        if (Broken) return;
        Armed=false;
        const double Scale=Reach/std::max(Reach,std::hypot(DX,DY));
        X=DX*Scale;
        Y=DY*Scale;
    }
    bool OnPlank() const
    {
        return std::abs(X)<=HalfWidth && std::abs(Y+Reach)<=HalfLength;
    }
    bool Available(float Left,double DX,double DY) const
    {
        return !Broken && !Armed && Left>0 && Left<=Window && OnPlank() &&
            std::hypot(DX,DY+Reach)<=175;
    }
    double Step(float Left) const
    {
        if (Broken) return 1;
        return Left>0 ? std::clamp((Ring-Left)/(Ring-Window),0.f,1.f) : 0;
    }
    double Drop() const { return Broken ? 1-Falling/FallTime : 0; }
    bool Stomp()
    {
        const bool Fall=Armed && !Broken && OnPlank();
        Armed=false;
        if (!Fall) return false;
        Broken=true;
        Falling=FallTime;
        return true;
    }
};
}
