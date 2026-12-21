#pragma once
#include <cmath>

namespace JinCi::Yinpu
{
    inline bool FollowingBank(double X,double Y,double VX,double VY,double Yaw)
    {
        if (X> -3250. || X< -3400. || Y>420. || Y< -1090. || VX>=20.) return false;
        return std::cos(Yaw*.017453292519943295)<.35 || (std::abs(VY)>60. && std::abs(VX)<20.);
    }

    // A first leg across the dry landing avoids sending the player
    // diagonally over the submerged corner. Directions match Controls().
    inline int Bearing(double X,double Y,double Z,double Yaw,double TargetX,double TargetY)
    {
        if (X< -3830. || X>(Y> -460. ? -3250. : -3020.) || Y< -1350. || Y>705. || Z<210. || Z>535.) return -1;
        const double DX=TargetX-X,DY=TargetY-Y;
        if (std::hypot(DX,DY)<240.) return -1;
        const double Pi=3.141592653589793;
        // Stay on the level part of the landing until clear of the stair.
        const double AimX=Y> -460. ? -3380.-X : DX;
        const double AimY=Y> -460. ? -600.-Y : DY;
        double Best=-2.e5;
        int Key=-1;
        for (int I=0;I<8;++I)
        {
            const double A=(Yaw+45.*I)*Pi/180.;
            const double U=std::cos(A),V=std::sin(A);
            if (Y> -460. && X+U*140.> -3250.+1.e-5) continue;
            const double Score=AimX*U+AimY*V;
            if (Score>Best) { Key=I; Best=Score; }
        }
        return Key;
    }
}
