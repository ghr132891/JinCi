#pragma once
#include "PondWake.h"
#include "Guosun.h"

namespace JinCi::Luochao
{
    struct State
    {
        double Level,Drop,Scale;
        bool Foam;
        int Percent;
    };

    inline State At(double Fraction)
    {
        const double Level=FPondWake::Surface(std::clamp(Fraction,0.,1.));
        const double Drop=std::clamp((125.-Level)/955.,0.,1.);
        // Start behind the stone, then travel into the pool. The opaque
        // bed hides each crest as the last sheet of water runs out.
        const double In=std::min(1.,Drop*17.);
        return {Level,Drop,1.+.07*(1.-In)*(1.-In)-.046*Drop,Level<124. && Level>=-706.,
                std::min(99,int(100.*Drop))};
    }

    // Wait until the final third of the drop. The bridge has its own
    // escape cue and the lift is still inactive while the water falls.
    inline bool PreviewWind(int Percent,double X,double Y,double Z,bool Ground)
    {
        return Ground && Percent>=67 && Y>=3035. && Y<=4080. &&
            std::abs(X-300.)<=625. && std::abs(Z-990.)<45.;
    }

    inline int TowardDeck(double X,double Y,double Yaw)
    {
        const double Sign=Y<0 ? -1. : 1.;
        const int K=Guosun::Direction(0.,Sign,Yaw);
        const double Angle=(Yaw+45.*K-Sign*90.)*.017453292519943295;
        const double End=X-Sign*(3050.-std::abs(Y))*std::tan(Angle);
        return std::abs(End-300.)<=190. ? K : -1;
    }
}
