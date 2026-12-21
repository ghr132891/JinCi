#pragma once

namespace JinCi
{
// Interior of SM_Cup from grotto.py, in unscaled centimetres. A horizontal
// disk follows the frustum wall. Equal units represent equal volume per cup.
struct BowlProfile
{
    static double Radius(double Z)
    {
        return Z<=53. ? 16.+(Z-29.)*20./24. : 36.+(Z-53.)*.25;
    }
    static double Volume(double Z)
    {
        // Common pi/3 cancels out in the volume ratio.
        const double R=Radius(Z);
        if (Z<=53.) return (Z-29.)*(256.+16.*R+R*R);
        return 24.*(256.+16.*36.+36.*36.)+(Z-53.)*(36.*36.+36.*R+R*R);
    }
    static double Height(double Fill)
    {
        if (Fill<=0.) return 29.25;
        if (Fill>=1.) return 66.75;
        const double Wanted=Volume(29.25)+Fill*(Volume(66.75)-Volume(29.25));
        double Lo=29.25, Hi=66.75;
        for (int I=0;I<15;++I)
        {
            const double Mid=(Lo+Hi)*.5;
            if (Volume(Mid)<Wanted) Lo=Mid;
            else Hi=Mid;
        }
        return (Lo+Hi)*.5;
    }
};
}
