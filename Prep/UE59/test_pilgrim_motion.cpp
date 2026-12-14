#include "../../Source/JinCi/PilgrimMotion.h"
#include <cassert>
#include <cstdio>

namespace
{
using namespace JinCi::Pilgrim;

void Near(double A,double B,double Eps=1.e-7)
{
    assert(std::isfinite(A) && std::abs(A-B)<Eps);
}

void DistanceAndSupport(int Hz,double Velocity,double Stride)
{
    Gait Pose;
    const double Dt=1./Hz;
    for (int Frame=0;Frame<2*Hz;++Frame)
        Pose.Step(Dt,Velocity*Dt,Velocity,false,0,0);
    Pose.Phase=0;
    Near(Pose.Support(false),1.);
    Near(Pose.Support(true),Velocity==240 ? 1.-Ease(.425,.565,.50) : 0.);
    for (int Frame=0;Frame<3*Hz;++Frame)
    {
        Pose.Step(Dt,Velocity*Dt,Velocity,false,0,0);
        for (bool Left : {false,true})
            assert(Pose.Support(Left)>=0 && Pose.Support(Left)<=1.000001);
    }
    Near(Pose.Phase,std::fmod(3.*Velocity/Stride,1.));
    const double End=Pose.Phase;
    for (int Frame=0;Frame<Hz;++Frame) Pose.Step(Dt,0,0,false,0,0);
    Near(Pose.Phase,End);
    Near(Pose.Support(false),1.);
    Near(Pose.Support(true),1.);
    Pose.Phase=.5;
    Pose.Move=Pose.Run=1;
    Near(Pose.Support(true),1.);
    Near(Pose.Support(false),0.);
}

void WindAndLanding(int Hz)
{
    const double Dt=1./Hz;
    Gait Pose;
    Pose.Step(Dt,600.*Dt,600,false,0,470);
    assert(Pose.Turn.Angle>Pose.Twist.Angle && Pose.Twist.Angle>0);
    assert(Pose.Trail.Angle>Pose.Tail.Angle && Pose.Tail.Angle>0);
    const double Phase=Pose.Phase;
    for (int I=0;I<Hz;++I)
        Pose.Step(Dt,600.*Dt,600,true,490.-980.*I/Hz,-90.);
    Near(Pose.Phase,Phase);
    assert(Pose.Fall>445 && Pose.Support(false)<.001 && Pose.Support(true)<.001);
    double Peak=0;
    for (int I=0;I<2*Hz;++I)
    {
        Pose.Step(Dt,0,0,false,0,0);
        Peak=std::max(Peak,Pose.Compression);
    }
    assert(Peak>.70 && Peak<=1.);
    Near(Pose.Compression,0.);
    Near(Pose.Twist.Angle,0.,1.e-5);
    Near(Pose.Tail.Angle,0.,1.e-5);
    Pose.Step(Dt,0,0,true,-160,0);
    Pose.Step(Dt,0,0,false,0,0);
    Near(Pose.Impact,0.);
}

void FootGeometry()
{
    // Thigh-to-knee and knee-to-ankle distances in Saved/Rig/bind.json.
    for (int I=0;I<=1024;++I)
    {
        auto Arc=Knee(43,38,I*.1);
        assert(Arc.Reach>5 && Arc.Reach<81 && Arc.Bend>0);
        Near(std::hypot(Arc.Along,Arc.Bend),43);
        Near(std::hypot(Arc.Reach-Arc.Along,Arc.Bend),38);
    }
    Near(Offset(-38.,1.,1.),-19.);
    Near(Offset(-28.,0.,1.),0.);
    Near(Offset(30.,0.,1.),30.);
    Near(Offset(48.,.1,1.),32.);
    Near(Touchdown(0,0,980),0);
    for (double Fall : {0.,145.,625.,1830.})
        for (double Time : {.016,.080,.16,.40,.72})
            Near(Touchdown(Time*Fall+490.*Time*Time,Fall,980.),Time);
}
}

int main()
{
    for (int Hz : {24,30,60,90,120,144})
    {
        DistanceAndSupport(Hz,240.,168.);
        DistanceAndSupport(Hz,420.,213.);
        DistanceAndSupport(Hz,600.,258.);
        WindAndLanding(Hz);
    }
    FootGeometry();
    std::puts("PASS Pilgrim motion: six rates, three gaits, landing, cloth and 1025 leg reaches");
}
