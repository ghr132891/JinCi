#pragma once

#include <cmath>

namespace JinCiGarden
{
    // Horizontal distance from eye to the closest point of the entire bed.
    // The same crown should keep more detail when photographed with a long lens.
    inline double CanopyScale(double Fov)
    {
        const double Degrees=Fov>5. && Fov<175. ? Fov : 90.;
        return std::tan(Degrees*.008726646259971648);
    }

    inline bool ChannelFar(double X,double Y,double ExtentX,double ExtentY,
                           double Scale,bool WasFar,bool Reset)
    {
        const double Dx=std::fmax(0.,std::abs(X)-ExtentX);
        const double Dy=std::fmax(0.,std::abs(Y)-ExtentY);
        const double Limit=Reset ? 1200. : (WasFar ? 1000. : 1400.);
        return (Dx*Dx+Dy*Dy)*Scale*Scale>Limit*Limit;
    }

    // Test the gate ginkgo itself, independent of the rest of its planting bed.
    inline bool FanFar(double X,double Y,double ExtentX,double ExtentY,
                       double Scale,bool WasFar,bool Reset)
    {
        const double Dx=std::fmax(0.,std::abs(X)-ExtentX);
        const double Dy=std::fmax(0.,std::abs(Y)-ExtentY);
        const double Limit=Reset ? 1300. : (WasFar ? 1100. : 1500.);
        return (Dx*Dx+Dy*Dy)*Scale*Scale>Limit*Limit;
    }

    inline bool CanopyFar(double X,double Y,double ExtentX,double ExtentY,
                          double Scale,bool WasFar,bool Reset)
    {
        const double Dx=std::fmax(0.,std::abs(X)-ExtentX);
        const double Dy=std::fmax(0.,std::abs(Y)-ExtentY);
        const double Limit=Reset ? 3200. : (WasFar ? 2800. : 3600.);
        return (Dx*Dx+Dy*Dy)*Scale*Scale>Limit*Limit;
    }
}
