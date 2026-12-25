#pragma once

namespace JinCi::Xisuo
{
    // World centimetres. The west arm runs south to north (+Y).
    constexpr double South=4180., North=4500., Top=4600., Bottom=4390.;
    constexpr double Inside=3700., Walk=3820., Foot=4000., Rail=4230.;
    constexpr int Treads=6;
    constexpr double Rise=(Top-Bottom)/(Treads+1), Going=(Foot-Walk)/Treads;
    constexpr double ShelfStart=2720., ShelfEnd=3050., Landing=ShelfEnd+Going*Treads;
    constexpr double Depth=224., NorthLip=4500., SouthLip=3400.;
    constexpr int ExtraBoxes=Treads+3+2*(Treads+2);
    constexpr int Shelf(double X,double Y)
    {
        if (X<ShelfStart || X>Landing+160.) return 0;
        if (Y>NorthLip-Depth && Y<NorthLip) return 1;
        if (Y>SouthLip && Y<SouthLip+Depth) return -1;
        return 0;
    }
    constexpr bool InCut(double X,double Y)
    {
        return X>=Walk && X<Rail && Y>South && Y<North;
    }
    // A checkpoint recorded on the thin inside return or the last plank
    // must never project the respawn capsule into the stairwell.
    constexpr double SafeRow(double Y)
    {
        return Y<=South-80. || Y>=North+80. ? Y :
            Y<(North+South)*.5 ? South-110. : North+110.;
    }
}
