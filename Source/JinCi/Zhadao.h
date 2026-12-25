#pragma once
#include <array>

namespace JinCi::Zhadao
{
    // Join the +X,+Y basin stair at its upper landing to the gate's
    // north water control. Heights are local to the court, in centimetres.
    constexpr double Mid=570., Width=180.;
    struct Board { double Start, End, Top; };
    constexpr std::array<Board,10> Boards={{
        {1685,1850,-100},{1850,1950,-70},{1950,2050,-40},{2050,2150,-10},
        {2150,2250,20},{2250,2350,50},{2350,2450,80},{2450,2550,110},
        {2550,2650,140},{2650,3000,150}
    }};
    constexpr bool Open(bool Exposed,bool Sluice) { return Exposed && Sluice; }

    constexpr bool OnPath(double X,double Y,double Feet)
    {
        if (Y<Mid-Width*.5 || Y>Mid+Width*.5) return false;
        for (const auto& B : Boards)
            if (X>=B.Start && X<=B.End && Feet>=B.Top-36. && Feet<=B.Top+36.) return true;
        return false;
    }
}
