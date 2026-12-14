#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi::Muling
{
struct Point { double X,Y,Z; };
struct Arm
{
    Point Base,Elbow,Wrist,Reach;
};
// One half in local centimetres, +X toward the audience. Reach sets the
// orientation of the palm. The Blender assembly reads these same rows.
constexpr Arm Arms[]={
    {{-57,42,368},{-109,141,492},{-122,254,490},{22,66,-36}},
    {{-28,56,321},{3,183,436},{44,312,387},{46,34,-54}},
    {{9,63,277},{49,210,318},{110,330,264},{64,5,-49}},
    {{43,54,239},{88,196,237},{105,273,115},{42,-24,-59}},
    {{8,53,277},{-81,145,199},{-124,209,38},{25,-39,-64}},
    {{42,49,247},{125,114,180},{187,142,64},{43,-44,-47}}
};

inline double Ease(double X)
{
    X=std::clamp(X,0.,1.);
    return X*X*(3.-2.*X);
}

// Drive the ring of fingers from the current telegraph, without advancing
// the encounter clock. Unlinking a rope can cancel a warning at any frame.
inline double Signal(double Warning,double Duration,double Rain)
{
    if (Warning>0 && Duration>0) return Ease(1.-Warning/Duration);
    return Ease(Rain/.57);
}

struct Bend { double Shoulder,Elbow,Palm,Twist; };
inline Bend Flex(int I,int Side,double T,double Charge,double Collapse)
{
    const double Phase=T*1.87+.73*I+Side*.49;
    const double Sway=std::sin(Phase);
    const double Ripple=std::sin(Phase*1.5+.8);
    const double Lift=I<2 ? 3. : I==5 ? 12. : 8.;
    const double Rest=1.-Collapse;
    return {(Sway*3.7+Lift*Charge)*Rest-(14.+I*2.)*Collapse,
            (Ripple*5.4+Charge*(13.-I))*Rest-(29.-I)*Collapse,
            (Ripple*8.7-13.*Charge)*Rest-24.*Collapse,
            (Sway*12.+9.*Charge)*Rest+26.*Collapse};
}

struct Drop
{
    double Descent,BodyFall,Collapse;
    static Drop Sample(double Elapsed)
    {
        const double Sec=std::clamp(Elapsed,0.,1.2);
        const double Depth=65.*Sec+490.*Sec*Sec;
        // Bottom of weight is 130 cm above the upper iron ring.
        return {Depth,std::max(0.,Depth-130.),Ease((Depth-130.)/305.)};
    }
};
}
