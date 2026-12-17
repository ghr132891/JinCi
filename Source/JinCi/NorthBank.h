#pragma once

namespace JinCiGarden
{
    // Local centimetres in the north pool, ordered west to east on each bank.
    // Tools/anpu_import.py reads these same sites for the water contact masks.
    // Centimetres along and inward from the lee of each clump. Shared with
    // Tools/lianmai_import.py so each leaf has its own water contact.
    struct FPadSite { int Along, Inward, Radius; };
    inline constexpr FPadSite BankPads[]={
        {-29, 71, 11},
        {0, 99, 14},
        {29, 80, 10},
    };
    struct FReedSite { int X, Y, Spread, Height, Drift; };
    inline constexpr FReedSite NorthBank[]={
        {-1205, 727, 82, 74, 1},
        {-914, 735, 43, 39, -1},
        {498, 719, 68, 58, -1},
        {1291, 730, 90, 71, 1},
        {-1344, -719, 57, 52, -1},
        {-414, -730, 91, 68, 1},
        {-132, -736, 39, 33, 1},
        {1044, -725, 78, 56, -1},
    };
}
