#pragma once

#include <cmath>

namespace JinCi::Gantai
{
    // Local feet, in centimetres. Do not record a stair nose, the submerged
    // east dais or a jump across the machinery. Keep spawn points well inland.
    struct Landing
    {
        double X=0,Y=0,Z=0;
        bool Valid=false;
    };

    inline Landing Checkpoint(double X,double Y,double Z,bool Grounded,int Level,double Water)
    {
        if (!Grounded || Level<0 || Level>=2 || Z<=Water+15.) return {};
        if (Y>975. && Y<1500. && std::abs(X)<1350. && std::abs(Z-270.)<12.)
            return {X,1130.,270.,true};
        // The last east step ends at Y=690. The west platform is level.
        if (Y<410. || std::abs(std::abs(X)-1240.)>190.) return {};
        if (X>0 && Y<=845. && std::abs(Z-270.)<12.)
            return {1240.,680.,270.,true};
        if (X<0 && Level==1 && Y<=705. && std::abs(Z-150.)<12.)
            return {-1240.,660.,150.,true};
        return {};
    }
}
