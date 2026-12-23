#pragma once
#include "Luochao.h"
#include "Mingliang.h"

namespace JinCi::Chengbo
{
    struct Guidance { int Key=-1; bool Inward=false; int Turn=0; };

    // A retained bridge can be left at either end. Use the same lateral
    // safety margin on the return as on the original crossing.
    inline Guidance Escape(double X,double Y,double Z,double VX,double Yaw,bool Ground)
    {
        if (!Ground || Z<970. || Z>1030.) return {};
        const auto Tip=Mingliang::Read(X,std::abs(Y),Z,VX,Yaw,true);
        if (Tip.What==Mingliang::Signal::Edge) return {Tip.Key,true};
        const int Key=Luochao::TowardDeck(X,Y,Yaw);
        if (Key>=0 || std::abs(X-Mingliang::Centre)>=190. || std::abs(Y)>=3035.)
            return {Key,false};
        // With both ends of the projected walk inside the safe strip,
        // aligning the nearest octant along the deck guarantees a way back.
        const int K=Guosun::Direction(0.,Y<0. ? -1. : 1.,Yaw);
        const double Error=std::remainder((Y<0. ? -90. : 90.)-Yaw-45.*K,360.);
        return {-1,false,(Error>0.)-(Error<0.)};
    }
}
