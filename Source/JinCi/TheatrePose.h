#pragma once
#include "MulingPose.h"

namespace JinCi::Muling
{
// One rail per side, parallel to world X. Withdraw below the beam before
// sliding. The other palm holds through the entire half-stride.
constexpr double RailY=214., RailZ=459., RailRadius=12.;
struct Contact { double X,Inward,Down,Hold; };
inline Contact Traverse(int I,double T)
{
    const double Phase=std::fmod(std::max(0.,T)/6.+I*.25,1.);
    const double P=std::fmod(Phase,.5)*4.;
    const double Slide=Ease((P-.26)/.48);
    const double Lift=Ease((P-.11)/.23)-Ease((P-.66)/.23);
    const double Open=Ease(P/.21)-Ease((P-.79)/.21);
    return {57.+(Phase<.5 ? 1. : -1.)*(Slide*112.-56.),19.*Open,59.*Lift,1.-Open};
}

// Nuo offerings. Keep these tables in local centimetres (+Y side).
// The artist assembly and offline motion probe read these same values.
constexpr Point NuoHang[]={{-38,90,-98},{-50,0,0},{-24,12,-9}};
constexpr double NuoSocket[]={0.5,0,0};
constexpr double NuoScale[]={0.98,1.06,0.81};
constexpr double NuoFan[]={0,7,1,-7,8,-9};
constexpr Point NuoFinial[]={{-13,-33,-123},{17,-32,-180}};

// Narrow side flags leave the long throat offering visible from the walkways.
// Positive and negative Y share a template with different hanging lengths.
constexpr Point QiansiHang[]={{-61,134,-143},{-50,0,0},{-24,12,-9}};
constexpr double QiansiFan[]={0,7,1,-10,10,-6};
constexpr double QiansiWidth[]={1.05,0.91,1.0,0.89,0.80,0.84};
constexpr Point QiansiScale[]={{0.68,0.71,0.65},{0.79,0.84,0.95},{0.58,0.63,0.54},
                               {0.76,0.81,0.92},{0.70,0.78,0.62},{0.66,0.71,0.75}};
constexpr Point QiansiThroat{43,0,152};

// Preserve the original rocking motion and the two rigid climbing links.
// Ease the largest loaded banks towards 12 degrees so the planted palm
// stays within reach even when the shoulder dips away from the rail.
inline double QiansiRoll(double Wave,double Charge,double Fall)
{
    const double Bank=Wave+7.4+2.6*Charge;
    const double Excess=std::max(0.,Bank-11.5);
    const double Loaded=Bank-Excess*Excess/(.5+Excess);
    return Loaded+(Wave+14.-Loaded)*Fall;
}

struct Digit { Point Root,Lengths; double Splay,Radius; };
constexpr Digit Digits[]={
    {{1,-11.25,34.3},{23,17,14},-14,3.75},
    {{0,-3.7,36},{25,19,15},-4,3.92},
    {{0.3,3.84,34.7},{23,17,14},8,3.55},
    {{2.5,11.2,31.1},{22,17,13},18,3.29},
    {{3,-9.45,16},{16,14,12},-32,4.83}
};

inline double Clasp(int ArmIndex,int Finger,int Side,double T,double Charge,double Hold,double Fall)
{
    const double Wave=std::sin(T*2.65+.54*Finger+ArmIndex+Side);
    const double Rest=ArmIndex ? (.32+.16*Wave)*(1.-Charge) : Hold;
    return Rest+(1.-Rest)*Fall;
}

// One 10 cm pin in the library is scaled to each phalanx. Bends are
// absolute in palm space. Thumb folds UP under the rail from the heel.
inline Point Bone(int Finger,int Link,int Side,double Curl,bool Gripping=false)
{
    constexpr double Rad=.017453292519943295;
    constexpr double Loose[]={5.,17.,35.},Closed[]={18.,93.,157.};
    constexpr double Thumb[]={44.,32.,24.},Oppose[]={83.,83.,46.};
    const Digit& D=Digits[Finger];
    const bool Big=Finger==4;
    const double Spread=Rad*D.Splay*(1.-.8*Curl)*(Link==2 ? .45 : 1.);
    const double Under=Gripping ? 124.+12.*Link : Thumb[Link];
    const double Angle=Rad*(Big ? Under+Curl*(Oppose[Link]-Under)
                                : Loose[Link]+Curl*(Closed[Link]+(Finger==3 ? -8. : 0.)-Loose[Link]));
    const double L=Link==0 ? D.Lengths.X : Link==1 ? D.Lengths.Y : D.Lengths.Z;
    return {L*std::sin(Angle)*std::cos(Spread),Side*L*std::sin(Spread),L*std::cos(Angle)*std::cos(Spread)};
}
}
