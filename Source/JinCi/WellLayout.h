#pragma once

#include <cmath>

namespace JinCi::Well
{
// Local centimetres in the well. The same rows assemble the Blender source
// and the game. Four sides turn clockwise in UE, +Y is away from the pool.
struct Site { double X,Y; int Quarter; };
constexpr Site Frames[]={
    {-600,685,0},{-200,685,0},{200,685,0},{600,685,0},
    {-935,-370,1},{-935,0,1},{-935,370,1},
    {600,-685,2},{200,-685,2},{-200,-685,2},{-600,-685,2},
    {935,370,3},{935,0,3},{935,-370,3}
};
constexpr Site Lanterns[]={
    {-800,852,0},{-400,852,0},{0,852,0},{400,852,0},{800,852,0},
    {-1102,-185,1},{-1102,185,1},
    {800,-852,2},{400,-852,2},{0,-852,2},{-400,-852,2},{-800,-852,2},
    {1102,185,3},{1102,-185,3}
};
constexpr double Shelf=-535;
constexpr double Water=-860;
constexpr double First=1.245;
constexpr double End=1.86;
constexpr double RippleEnd=3.2;

// Respect the original 1.2 s completion. After that, geometry continues
// under gravity for the few frames needed to clear the new reflecting pool.
inline double ExtraDepth(double Seconds)
{
    return Seconds>1.2 ? (Seconds-1.2)*(65.+490.*(Seconds+1.2)) : 0.;
}
inline double Contact(double WeightStart)
{
    const double D=WeightStart-Water;
    return 2.*D/(65.+std::sqrt(65.*65.+1960.*D));
}
}
