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
    Near(Offset(-38.,1.,1.),-28.);
    Near(Offset(-38.,.25,1.),-4.75);
    Near(Offset(-28.,0.,1.),0.);
    Near(Offset(30.,0.,1.),30.);
    Near(Offset(48.,.1,1.),32.);
    Near(Touchdown(0,0,980),0);
    for (double Fall : {0.,145.,625.,1830.})
        for (double Time : {.016,.080,.16,.40,.72})
            Near(Touchdown(Time*Fall+490.*Time*Time,Fall,980.),Time);
}

void BootEdges()
{
    assert(SoleProbes(0.,-60.)==0 && SoleProbes(0.,-67.)==1);
    assert(SoleProbes(.25,-80.)==1 && SoleProbes(.251,-80.)==2);
    assert(SoleProbes(1.,-80.)*2==4);
    const Tread Flat{0,0,0,true};
    assert(!FitSole({},{},0).Valid);
    assert(FitSole(Flat,{},0).Valid && FitSole({},Flat,0).Valid);
    // The upper stair in the sanctum rises 24 cm. A foot straddling the
    // edge should remain horizontal whether travelling up or down.
    for (double Rise : {14.,24.})
    {
        const Tread Top{Rise,0,0,true};
        for (auto P : {FitSole(Flat,Top,0),FitSole(Top,Flat,0),
                       FitSole(Top,{},0),FitSole({},Top,0)})
        {
            assert(P.Valid);
            Near(P.Lift,Rise);
            Near(P.Along,0);
            Near(P.Across,0);
        }
    }
    // Reject remote surfaces relative to the capsule base, including
    // when the clip is lifting the ankle 8 cm above its standing height.
    for (double Height : {-35.,39.})
    {
        const Tread Remote{Height,0,0,true};
        assert(!FitSole(Remote,{},0).Valid);
        Near(FitSole(Flat,Remote,0).Lift,0.);
        Near(FitSole(Remote,Flat,0).Lift,0.);
    }
    const auto Low=FitSole({-32.,0,0,true},{},8.);
    assert(Low.Valid);
    Near(Offset(Low.Lift,1.,1.),-28.);
    assert(!FitSole({-28.01,0.,0.,true},{},0.).Valid);
    // A slope can have the same raw height difference as two treads.
    // One remaining contact should recover the same plane as the pair.
    for (double A : {-.7,-.3,0.,.3,.7})
        for (double B : {-.25,0.,.25})
        {
            const Tread H{4.+A*HeelX,A,B,true}, T{4.+A*ToeX,A,B,true};
            for (auto P : {FitSole(H,T,0),FitSole(H,{},0),FitSole({},T,0)})
            {
                assert(P.Valid);
                Near(P.Along,A);
                Near(P.Across,B);
                Near((P.Lift+SoleDepth-4.)/std::sqrt(1.+A*A+B*B),SoleDepth);
            }
        }
}

void CrossTread(int Hz)
{
    const double Dt=1./Hz;
    Plant Shoe;
    double Lift=0.;
    // Approach, toe on the upper lip, whole sole on top, heel only, clear.
    // Keep each interval exactly 1/6 s across all six update rates.
    for (double X : {-20.,-10.,10.,20.,40.})
    {
        auto Floor=[&](double D){return Tread{X+D>=0. && X+D<=32. ? 24. : 0.,0.,0.,true};};
        const double Target=X==-20. || X==40. ? 0. : 24.;
        for (int Frame=0;Frame<Hz/6;++Frame)
        {
            const auto P=FitSole(Floor(HeelX),Floor(ToeX),0.);
            Near(P.Lift,Target);
            const double Next=Shoe.Step(10.,P.Lift,true,Dt);
            assert(Next>=std::min(Lift,Target) && Next<=std::max(Lift,Target));
            Lift=Next;
        }
        Near(Lift,Target,Target>0. ? .002 : .17);
    }
    Near(Lift,24.*(1.-std::exp(-57.*.5))*std::exp(-30./6.));

    // Capsule rises a frame after the leading foot loads the high tread.
    // The ankle must stay planted in world space, independent of frame rate.
    Plant Lead;
    Near(Lead.Step(10.,0.,true,Dt),0.);
    Near(Lead.Step(24.,-14.,true,Dt),-14.);
    Near(Lead.Step(10.,0.,true,Dt),0.);
    Near(Lead.Step(24.,0.,true,Dt),0.); // new support moved with the capsule
    Near(Lead.Step(10.,0.,false,Dt),0.);
    assert(!Lead.Loaded);
    assert(Lead.Step(24.,-14.,true,Dt)>-14.);

    // The clamp must not turn a new tread into a continuation of the old one.
    Plant Edge;
    Edge.Step(10.,0.,true,Dt);
    assert(Edge.Step(38.,-32.,true,Dt)>-28.);
}

void LoadedStep(int Hz)
{
    // Keep one boot on each tread while the capsule steps up and back down.
    // Include the floor gap beneath the capsule and a nonvertical leg.
    const double Dt=1./Hz;
    for (double Rise : {14.,24.})
    for (double Gap : {0.,2.15,2.4})
    {
        Plant Boots[2];
        const double Ground[2]={0.,Rise};
        for (int Frame=-Hz;Frame<Hz;++Frame)
        {
            const double Base=Gap+(Frame>=0 && Frame<Hz/2 ? Rise : 0.);
            const double Ankle=Base+SoleDepth, Hip=Ankle+79.4;
            double Target[2];
            Pelvis Hips;
            for (int I=0;I<2;++I)
            {
                const Tread Floor{Ground[I]-Base,0.,0.,true};
                const auto Plane=FitSole(Floor,Floor,0.);
                assert(Plane.Valid);
                const double Height=Boots[I].Step(Ankle,Plane.Lift,true,Dt);
                Target[I]=Ankle+Height;
                Hips.Include(Height,1.,Target[I]-Hip,1.4*1.4,81.);
            }
            if (Frame<0) continue; // settle both boots before the capsule moves
            const double Sink=Hips.Sink(0.);
            assert(-Sink<=Base+.01);
            if (Base==Gap) assert(-Sink<1.1);
            if (-Sink>17.) Near(Hips.Sink(1.),Sink);
            for (int I=0;I<2;++I)
            {
                Near(Target[I]-SoleDepth,Ground[I],.01);
                const double Vertical=Hip+Sink-Target[I], D=std::hypot(Vertical,1.4);
                const auto Arc=Knee(43.,38.,D);
                const double Sole=Hip+Sink-Vertical*Arc.Reach/D-SoleDepth;
                Near(Sole,Ground[I],.05);
                Near(std::hypot(Arc.Along,Arc.Bend),43.);
                Near(std::hypot(Arc.Reach-Arc.Along,Arc.Bend),38.);
            }
        }
    }
    Pelvis Bent;
    Bent.Include(-26.,1.,-78.,0.,81.); // knee already accommodates the step
    Bent.Include(-26.,0.,-106.,0.,81.); // swing cannot pull down the pelvis
    Near(Bent.Sink(0.),0.);
    Near(Bent.Sink(1.),-9.5);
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
        CrossTread(Hz);
        LoadedStep(Hz);
    }
    FootGeometry();
    BootEdges();
    std::puts("PASS Pilgrim motion: six rates, three gaits, landing, cloth, planted 14/24 cm steps, slopes, ledges and 1025 leg reaches");
}
