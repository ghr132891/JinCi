#pragma once
#include "Linglan.h"

namespace JinCi::Zhejie
{
    // Centre lines in centimetres. The 21st stone step (from the pond)
    // occupies Y=550..610 and has its walking surface at -112.
    constexpr double West=1000.,North=2330.,Foot=570.,Half=125.,Rise=21.;
    constexpr double TurnZ=1064.,RestZ=476.,FootZ=-112.;
    struct Flight { double X,Y,Z,DX,DY; int Steps; };
    constexpr Flight Runs[]={
        {1585.,North,1400.,-460.,0.,16},
        {West,2205.,TurnZ,0.,-700.,28},
        {West,1395.,RestZ,0.,-700.,28}
    };
    inline double Surface(double X,double Y)
    {
        if (X>=1585.) return 1400.;
        if (X>West+Half && Y>=North-Half) return TurnZ+(X-West-Half)*336./460.;
        if (Y>=2205.) return TurnZ;
        if (Y>1505.) return RestZ+(Y-1505.)*.84;
        if (Y>=1395.) return RestZ;
        if (Y>695.) return FootZ+(Y-695.)*.84;
        return FootZ;
    }

    enum class Goal { None, Westward, South, East, Centre, Turn };
    struct Advice { Goal State; int Key=-1; };
    inline Advice Guide(double X,double Y,double Z,double Yaw)
    {
        if (X>=1585. && X<=2250. && std::abs(Z-1492.)<38. && Y>1930. && Y<2770. &&
            std::abs(Y-North)>70.)
            return {Goal::Centre,Guosun::Direction(0.,North-Y,Yaw)};
        if (X<West-Half || X>2250. || Y<Foot-Half || Y>North+Half ||
            (X>West+Half && Y<North-Half && (Y>Foot+Half || X>=1340.)) ||
            std::abs(Z-92.-Surface(X,Y))>43.) return {Goal::None};
        const bool Top=Y>North-Half && X>West+48.;
        const bool Bottom=Y<=Foot+50.;
        const double Heading=Top ? 180. : Bottom ? 0. : -90.;
        const double Across=Top ? North-Y : Bottom ? Y-Foot : X-West;
        const double Ahead=Top ? X-West : Bottom ? 1450.-X : Y-Foot;
        const int K=Linglan::Toward(Ahead,Across,Heading,Yaw,70.);
        if (K==Linglan::Centre)
            return {Goal::Centre,Guosun::Direction(Top || Bottom ? 0. : -Across,
                Top ? Across : Bottom ? -Across : 0.,Yaw)};
        if (K<0) return {Goal::Turn};
        return {Top ? Goal::Westward : Bottom ? Goal::East : Goal::South,K};
    }
}
