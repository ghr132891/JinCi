#pragma once
#include "BridgeGuide.h"
#include "Guosun.h"

namespace JinCi::Lanlian
{
    constexpr int Centre=-2,Turn=-1;

    // A key names a straight exit from the fork. Stay inside a 430 cm
    // strip through the 600 cm deck. Do not cut a corner between arms.
    inline int Exit(BridgeGuide::Way Way,double X,double Y,double Yaw)
    {
        const auto D=BridgeGuide::Axis(Way);
        const double Along=D.X*X+D.Y*Y,Across=D.X*Y-D.Y*X;
        if (std::abs(Across)>215.) return Centre;
        constexpr double Reach=710.;
        const int Key=Guosun::Direction(Reach*D.X-X,Reach*D.Y-Y,Yaw);
        const int Straight=Guosun::Direction(D.X,D.Y,Yaw);
        const int Options[]={Key,Straight};
        for (const int K:Options)
        {
            const double A=(Yaw+45.*K)*.017453292519943295;
            const double U=std::cos(A),V=std::sin(A);
            const double Forward=D.X*U+D.Y*V;
            if (Forward<.5) continue;
            const double End=Across+(Reach-Along)*(D.X*V-D.Y*U)/Forward;
            if (std::abs(End)<=215.) return K;
        }
        return Turn;
    }
}
