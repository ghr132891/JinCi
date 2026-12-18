#pragma once

namespace JinCiGarden
{
    // Local centimetres and notch directions. Tools/lianpan_water.py reads
    // these centres, radii and rotations for the individual water contacts.
    struct FSouthPad { int X,Y,Radius,Degrees,Age; };
    inline constexpr FSouthPad SouthPads[]={
        {-7, -4, 20, 43, -1},
        {34, -8, 17, 149, 1},
        {48, 22, 11, 221, 0},
        {-27, 33, 18, 324, -1},
        {-47, 1, 14, 63, 1},
        {-27, -34, 10, 25, 0},
        {10, -40, 14, 138, 1},
    };
    struct FSouthRaft { int Offset,WorldY,TurnDegrees; };
    inline constexpr FSouthRaft SouthRafts[]={
        {347, -6280, 0},
        {114, -6368, 117},
    };
    inline constexpr int SouthPoolTurn=73;
}
