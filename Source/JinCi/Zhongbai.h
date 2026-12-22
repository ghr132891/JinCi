#pragma once
#include <cmath>

namespace JinCi::Zhongbai
{
    constexpr float Reach=460.f;
    constexpr float LockRange=850.f;

    // Horizontal gap to the seal radius in tenths of a metre. Round up
    // so the hint can never read zero just outside the hit boundary.
    inline int Gap(double Distance)
    {
        if (!(Distance>=0. && Distance<=LockRange)) return -1;
        return Distance<=Reach ? 0 : int(std::ceil((Distance-Reach)/10.));
    }
}
