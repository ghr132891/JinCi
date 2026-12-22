#pragma once

namespace JinCi::Diaojie
{
    // Degrees around +Y, with the top riser as pivot. The winch takes
    // up slack before the flight descends and eases into its socket.
    constexpr double Raised=97.;
    constexpr double FlightTime=1.85;
    // Work back from the outside rail at X=884. Leave room for the
    // capsule to clear the handrail before the horizontal sweep reaches it.
    constexpr bool CanReturn(double X,double Y,double FeetZ)
    {
        return X>=995. && X<=1080. && Y>=2210. && Y<=2400. && FeetZ>=1061. && FeetZ<=1070.;
    }

    constexpr double Degrees(double Fraction,bool Exposed)
    {
        if (Exposed) return 0.;
        if (Fraction<=.08) return Raised;
        if (Fraction>=1.) return 0.;
        const double T=(Fraction-.08)/.92;
        return Raised*(1.-T)*(1.-T)*(1.+2.*T);
    }
}
