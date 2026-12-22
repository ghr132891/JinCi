#pragma once
#include "Luochao.h"
#include "Mingliang.h"

namespace JinCi::Chengbo
{
    struct Guidance { int Key=-1; bool Inward=false; };

    // A retained bridge can be left at either end. Use the same lateral
    // safety margin on the return as on the original crossing.
    inline Guidance Escape(double X,double Y,double Z,double VX,double Yaw,bool Ground)
    {
        if (!Ground || Z<970. || Z>1030.) return {};
        const auto Tip=Mingliang::Read(X,std::abs(Y),Z,VX,Yaw,true);
        if (Tip.What==Mingliang::Signal::Edge) return {Tip.Key,true};
        return {Luochao::TowardDeck(X,Y,Yaw),false};
    }
}
