#pragma once
#include <array>
#include <cmath>

namespace JinCi::Beilang
{
    // Low-water north bank -> two flights -> wing hall above the return
    // walk -> west opening of the upper deck. All dimensions in cm.
    constexpr double Start=300., RunY=4600., BendX=2460., BendY=4180.;
    constexpr double HallX=1410., DoorY=2590., Half=120., Base=150., Top=1400.;
    constexpr int Count=50;
    constexpr double Rise=(Top-Base)/Count, Depth=36., Rest=240.;
    constexpr double Edge(int I) { return Start+I*Depth+(I>=Count/2 ? Rest : 0); }
    constexpr double Height(int I) { return Base+Rise*(I+1); }
    static_assert(Edge(Count)==BendX-Half && Rise<45.);
    struct Slab { double X0,X1,Y0,Y1,Z; };
    constexpr std::array<Slab,5> Landings={{
        {Edge(Count/2)-Rest,Edge(Count/2),RunY-Half,RunY+Half,Height(Count/2-1)},
        {BendX-Half,BendX+Half,BendY-Half,RunY+Half,Top},
        {HallX+Half,BendX-Half,BendY-Half,BendY+Half,Top},
        {HallX-Half,HallX+Half,2480.,BendY+Half,Top},
        {HallX+Half,1585.,2480.,2700.,Top}
    }};
    constexpr Slab Tread(int I) { return {Edge(I),Edge(I)+Depth,RunY-Half,RunY+Half,Height(I)}; }
    struct Point { double X,Y,Z; };
    constexpr std::array<Point,8> Route={{
        {0.,2180.,0.},{0.,RunY,Base},{1320.,RunY,775.},{BendX,RunY,Top},
        {BendX,BendY,Top},{HallX,BendY,Top},{HallX,DoorY,Top},{1850.,DoorY,Top}
    }};
    inline bool On(const Slab& B,double X,double Y,double Feet)
    {
        return X>=B.X0 && X<=B.X1 && Y>=B.Y0 && Y<=B.Y1 && std::abs(Feet-B.Z)<45.;
    }
    // The pair of overlapping walks at Y=3500 must never share guidance.
    inline bool OnRoute(double X,double Y,double Feet)
    {
        if (Y<2480. || Y>RunY+Half || X< -Half || X>BendX+Half) return false;
        if (X<=Half && Y>=3000. && std::abs(Feet-Base)<45.) return true;
        if (Y>=RunY-Half && X<=Start && std::abs(Feet-Base)<45.) return true;
        for (const auto& L:Landings) if (On(L,X,Y,Feet)) return true;
        if (Y>=RunY-Half && X>=Start && X<BendX-Half)
            for (int I=0;I<Count;++I) if (On(Tread(I),X,Y,Feet)) return true;
        return false;
    }
    // Turn before the far lip of a landing. Select the exit on the current
    // level only, so the covered low walk never points up through a ceiling.
    inline int Next(double X,double Y,bool Down)
    {
        if (Y>RunY-100. && X<BendX-70.)
            return Down ? (X<70. ? 0 : 1) : 3;
        if (X<Start) return Down ? 0 : 1;
        if (X>BendX-70. && Y>BendY+70.) return Down ? (Y>RunY-70. ? 1 : 3) : 4;
        if (Y>BendY-70.) return Down ? (X>BendX-70. ? 3 : 4) : (X<HallX+70. ? 6 : 5);
        return Down ? (X>HallX+70. ? 6 : 5) : (Y<DoorY+70. ? 7 : 6);
    }
}
