#pragma once
#include <cmath>

namespace JinCi
{
struct ListeningTiles
{
    static constexpr double X(int Column) { return -16100.+Column*72.; }
    static constexpr double Y(int Row) { return 5770.+Row*99.; }
    static constexpr float Gain(bool Slow) { return Slow ? .16f : .78f; }
    static constexpr float Pitch(int Cell) { return .89f+.052f*(Cell%5)+.018f*(Cell/5); }

    // Keep the hint stable across joints, but only play a sound on stone.
    static bool Within(double Px,double Py)
    {
        return Px>=X(-2)-34.4 && Px<=X(2)+34.4 && Py>=Y(0)-47.8 && Py<=Y(3)+47.8;
    }

    static int Contact(double Px,double Py)
    {
        if (!Within(Px,Py)) return -1;
        const int I=int(std::round((Px-X(0))/72.)), J=int(std::round((Py-Y(0))/99.));
        return std::abs(Px-X(I))<=34.4 && std::abs(Py-Y(J))<=47.8 ? J*5+I+2 : -1;
    }

    int Step(double Px,double Py,bool Grounded,bool Moving,double Dt)
    {
        if (Delay>0.) Delay-=Dt;
        const int Cell=Grounded ? Contact(Px,Py) : -1;
        if (Cell==Last || (Cell<0 && Grounded && Within(Px,Py))) return -1;
        Last=Cell;
        if (Cell<0 || !Moving || Delay>0.) return -1;
        Delay=.09;
        return Cell;
    }

private:
    int Last=-1;
    double Delay=0.;
};
}
