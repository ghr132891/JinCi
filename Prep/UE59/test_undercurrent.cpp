#include "../../Source/JinCi/Undercurrent.h"
#include "../../Source/JinCi/Resonance.h"
#include "../../Source/JinCi/NewtMotion.h"
#include <cassert>
#include <cmath>
#include <cstdio>
using namespace JinCi;

namespace
{
constexpr float Frame=1.f/60;
void Frames(Undercurrent& U, const UnderInput& I, int Count)
{
    while (Count-->0) U.Step(Frame,I);
}

void TestShades()
{
    Undercurrent U;
    UnderInput I{1,-500,-460};
    I.Moving=true;
    Frames(U,I,300);
    assert(U.Foes[0].Alert==0 && U.Foes[1].Alert==0); // Dry steps are inaudible.
    I.Water=I.Quiet=true;
    I.X=-80;
    Frames(U,I,120);
    assert(U.Foes[0].Alert==0); // quiet, outside 280
    I.Quiet=false;
    Frames(U,I,72);
    assert(U.Foes[0].Warning>0 && U.Foes[1].Warning==0);
    const auto Target=U.Foes[0].AimX;
    I.Water=I.Moving=false;
    I.X=-700;
    Frames(U,I,15);
    assert(U.Foes[0].AimX==Target && U.Foes[0].LastX==Target); // No live tracking.
    Frames(U,I,55);
    assert(U.Foes[0].Recover>0);
    Frames(U,I,150);
    assert(U.Foes[0].Mode==UnderMode::Search);
    Frames(U,I,350);
    assert(U.Foes[0].Mode==UnderMode::Patrol && U.Foes[0].Alert==0);

    I.X=-510;
    I.Y=-510;
    I.Strong=true;
    U.Step(Frame,I);
    assert(U.Foes[0].Alert==70);
    assert(U.Clean(0,25));
    I.Strong=false;
    U.Step(Frame,I);
    assert(U.Foes[0].Warning>0);
    assert(!U.Clean(2,25) && !U.Air(4) && !U.Clean(-1,25) && !U.Air(8));
    U.Step(0,UnderInput{}); // cancel the warning, keep partial essence.
    assert(!U.Foes[0].Warning && U.Foes[0].Mist==50);
    U.Step(Frame,I);
    assert(U.Clean(0,50) && !U.Clean(0,25));
    U.Step(Frame,UnderInput{2});
    U.Step(Frame,I);
    assert(!U.Foes[0].Mist && U.Foes[0].Mode==UnderMode::Cleared);
}

void TestGallery(int Hz)
{
    UnderInput I{2,440,-120,2};
    I.Moving=true;
    I.Visible=false;
    assert(InGalleryWater(I,0) && InGalleryWater(I,.25f));
    assert(!InGalleryWater(I,.3f) && !InGalleryWater(I,1));
    assert(!InGalleryWater({2,0,470,1},0)); // steps
    assert(!InGalleryWater({2,797,0,22},0)); // edge of raised walkway
    assert(!InGalleryWater({2,440,801,1},0));
    assert(!InGalleryWater({2,440,100,-1},.35f));
    I.Water=InGalleryWater(I,0);
    const float Dt=1.f/Hz;
    for (bool Quiet : {false,true})
    {
        Undercurrent U;
        I.Quiet=Quiet;
        I.Grounded=false;
        assert(!U.Step(Dt,I).GalleryStep && !U.Foes[3].Alert);
        I.Grounded=true;
        assert(U.Step(Dt,I).GalleryStep);
        assert(U.Foes[3].Alert==(Quiet ? 0 : 35)); // 483 cm from the shade
        int Next=0;
        do { ++Next; } while (!U.Step(Dt,I).GalleryStep && Next<Hz);
        assert(Next*Dt>=.399f && Next*Dt<=.401f+Dt);
        I.Moving=false;
        for (int N=0;N<Hz;++N) assert(!U.Step(Dt,I).GalleryStep);
        I.Moving=true;
    }
    Undercurrent Dry;
    I.Water=InGalleryWater(I,.4f);
    I.Quiet=false;
    assert(!Dry.Step(Dt,I).GalleryStep && !Dry.Foes[3].Alert);
    I.Water=true;
    I.Floor=1;
    assert(!Dry.Step(Dt,I).GalleryStep);
    I.Floor=3;
    assert(!Dry.Step(Dt,I).GalleryStep);
}

void TestGallerySurge(int Hz)
{
    Undercurrent U;
    UnderInput I{2,420,180};
    U.Step(0,I);
    auto& F=U.Foes[3];
    F.Mode=UnderMode::Warning;
    F.AimX=I.X; F.AimY=I.Y;
    F.Warning=F.Duration=1.1f;
    F.Radius=170;
    assert(U.GalleryThreat(I)==3 && U.GallerySurge(3,0).Time==-1.1f);
    assert(!U.GallerySurge(4,0).Radius && !U.GallerySurge(3,1).Radius);
    I.X=590;
    assert(U.GalleryThreat(I)==3);
    I.X+=.01f;
    assert(U.GalleryThreat(I)<0);
    I.X=420; I.Z=146;
    assert(U.GalleryThreat(I)<0);
    I.Z=0;
    auto& West=U.Foes[2];
    West=F; West.Warning=.22f;
    assert(U.GalleryThreat(I)==2 && U.GallerySurge(2,0).Radius==170);
    assert(U.Clean(2,75) && !U.GallerySurge(2,0).Radius && U.GalleryThreat(I)==3);
    F.AimY=810;
    assert(!U.GallerySurge(3,0).Radius);
    F.AimX=0; F.AimY=450;
    assert(!U.GallerySurge(3,0).Radius);
    F.AimX=420; F.AimY=180;
    F.Warning=Undercurrent::AimLock;
    I.X=530; I.Strong=I.Water=true;
    const float Dt=1.f/Hz;
    U.Step(Dt,I);
    I.Strong=false;
    assert(F.AimX==420);
    for (int N=0;N<Hz && F.Warning>0;++N) U.Step(Dt,I);
    assert(U.GalleryThreat(I)<0 && U.GallerySurge(3,0).Radius==170);
    assert(U.GallerySurge(3,0).Time>=0 && U.GallerySurge(3,0).Time<Dt);
    for (int N=0;N<Hz;++N) U.Step(Dt,I);
    assert(!U.GallerySurge(3,0).Radius);
    U.Step(0,{});
    assert(U.GalleryThreat(I)<0 && !U.GallerySurge(3,0).Radius);
}

void TestBell()
{
    Undercurrent U;
    UnderInput I{2,950,500};
    I.Moving=true;
    for (int N=0;N<240;++N)
    {
        U.Step(Frame,I);
        assert(!U.Foes[4].Alert && !U.Foes[2].Alert && !U.Foes[3].Alert);
    }
    I.Moving=false;
    I.X=0;
    I.Visible=false;
    Frames(U,I,120);
    assert(!U.Foes[4].Alert);  // closed sight line
    I.Visible=true;
    I.Y=-500;
    Frames(U,I,120);
    assert(!U.Foes[4].Alert);  // outside cone
    I.Y=300;
    I.Quiet=true;
    Frames(U,I,90);
    assert(U.Foes[4].Alert==60 && !U.Foes[4].Warning);
    I.Quiet=false;
    Frames(U,I,30);
    assert(U.Foes[4].Alert==100 && U.Foes[4].Warning>0);
    assert(!U.Clean(4,100));
    auto Silent=U;
    assert(Silent.Air(4) && !Silent.Air(4));
    Frames(Silent,I,180);
    assert(!Silent.Foes[2].Alert && !Silent.Foes[3].Alert);

    // The final warning position locks 0.3 s before the pulse.
    Frames(U,I,106);
    I.X=950;
    int Chimes=0;
    for (int N=0;N<20;++N)
    {
        const auto H=U.Step(Frame,I);
        if (H.Chime) { ++Chimes; assert(H.Source==4 && !H.Damage); }
    }
    assert(Chimes==1 && U.Foes[4].Cooldown>11);
    assert(U.Foes[2].LastX==0 && U.Foes[3].LastX==0);
    Frames(U,I,100);
    assert(U.Foes[2].Alert<100 && U.Foes[3].Alert<100);
    assert(U.Air(4) && U.Foes[3].LastY==300); // Old broadcasts stay valid.
}

void TestWarningSpacing()
{
    Undercurrent U;
    UnderInput I{2,0,0};
    I.Visible=false;
    I.Water=I.Moving=true;
    int Previous=-1000, Contacts=0;
    for (int N=0; N<600; ++N)
    {
        const auto H=U.Step(Frame,I);
        if (H.Damage)
        {
            assert(H.Damage==15 && H.Echo && (H.Source==2 || H.Source==3));
            assert(N-Previous>=48);
            Previous=N;
            ++Contacts;
        }
    }
    assert(Contacts>=3);
    // A cleansing impact always cancels the target's unsettled pulse.
    assert(U.Clean(2,75) && U.Clean(3,75));
    for (int N=0; N<180; ++N) assert(!U.Step(Frame,I).Damage);
}

void TestNewtMotion(int Hz)
{
    const double Dt=1./Hz;
    for (double Surface : {-30.,110.,240.})
    {
        const bool Grounded=Surface<0;
        const double Duration=Grounded ? 1.5 : Surface==110 ? 1.4 : 1.6;
        const double Limit=Grounded ? 1.65 : 8.9;
        auto Prev=NewtPose::Sample(0,Surface,0,0,0);
        double Low=Prev.Height,High=Low,Left=0,Right=0;
        for (int N=0; N<=6*Hz; ++N)
        {
            const double T=N*Dt;
            const auto Idle=NewtPose::Sample(T,Surface,0,0,0);
            const auto Invalid=NewtPose::Sample(T,Surface,.5,0,0);
            assert(Invalid.Height==Idle.Height && Invalid.JawPitch==Idle.JawPitch &&
                   Invalid.TailYaw==Idle.TailYaw);
            assert(Idle.JawPitch>=-1.111 && Idle.JawPitch<=-.24);
            assert(std::abs(Idle.Height-Prev.Height)<=21*Dt);
            assert(std::abs(Idle.TailYaw-Prev.TailYaw)<=34*Dt);
            assert(std::abs(Idle.TailYaw)<=Limit);
            if (Grounded) assert(Idle.Height==0);
            else assert(Idle.Height>=Surface-57 && Idle.Height<=Surface-43);
            assert(Idle.DiveHeight(Surface)==Idle.Height-(Surface==240 ? 38. : 0.));
            Low=std::min(Low,Idle.Height);
            High=std::max(High,Idle.Height);
            Left=std::min(Left,Idle.TailYaw);
            Right=std::max(Right,Idle.TailYaw);
            Prev=Idle;
        }
        if (!Grounded) assert(High-Low>13.9);
        assert(Left<-.6*Limit && Right>.95*Limit);

        // Hold the breathing phase constant to isolate the warning envelope.
        const auto Rest=NewtPose::Sample(1.,Surface,0,Duration,0);
        const auto Calling=NewtPose::Sample(1.,Surface,Duration*.45,Duration,0);
        assert(std::abs(Calling.DiveHeight(Surface)-Rest.DiveHeight(Surface)-(Surface==240 ? 17. : 0.))<1e-6);
        Prev=NewtPose::Sample(1.,Surface,Duration,Duration,0);
        assert(Prev.JawPitch==Rest.JawPitch);
        for (int N=1; N<=std::ceil(Duration*Hz); ++N)
        {
            const double Remaining=std::max(0.,Duration-N*Dt);
            const auto P=NewtPose::Sample(1.,Surface,Remaining,Duration,0);
            assert(P.Height==Rest.Height && P.JawPitch>=-5.000001 && P.JawPitch<=Rest.JawPitch);
            assert(P.DiveHeight(Surface)>=Rest.DiveHeight(Surface)-1.e-6);
            assert(P.DiveHeight(Surface)<=Calling.DiveHeight(Surface)+1.e-6);
            assert(std::abs(P.DiveHeight(Surface)-Prev.DiveHeight(Surface))<260.*Dt);
            assert(std::abs(P.JawPitch-Prev.JawPitch)<=32*Dt);
            assert(std::abs(P.TailYaw)<=std::abs(Rest.TailYaw));
            if (Remaining>=.23) assert(P.JawPitch<=Prev.JawPitch);
            else assert(P.JawPitch>=Prev.JawPitch);
            if (Remaining>=.23 && Remaining<=Duration*.5)
            {
                assert(std::abs(P.JawPitch+5.)<1.e-8);
                assert(std::abs(P.TailYaw)<.6*std::abs(Rest.TailYaw));
            }
            Prev=P;
        }
        assert(std::abs(Prev.JawPitch-Rest.JawPitch)<1.e-8);
        assert(std::abs(Prev.TailYaw-Rest.TailYaw)<1.e-8);

        // An impact starts the recovery clock at different values at each
        // level. The extra breath must fade in and out without a jaw snap.
        const double Recover=Grounded ? 4.5 : Surface==110 ? 3.6 : 4.4;
        if (!Grounded)
        {
            // A delayed pump can start a new warning with the previous
            // recovery still at 1.2 s. That stale clock resets on impact.
            const auto Old=NewtPose::Sample(1.,Surface,0,Duration,1.2);
            const auto Start=NewtPose::Sample(1.,Surface,Duration,Duration,1.2);
            const auto Before=NewtPose::Sample(1.,Surface,1.e-6,Duration,1.2);
            const auto Hit=NewtPose::Sample(1.,Surface,0,Duration,Recover);
            assert(Old.JawPitch<Rest.JawPitch-.2 && Old.JawPitch==Start.JawPitch);
            assert(std::abs(Before.JawPitch-Hit.JawPitch)<1.e-8);
        }
        double Deepest=Rest.JawPitch;
        for (int N=0; N<=std::ceil(Recover*Hz); ++N)
        {
            const double Remaining=std::max(0.,Recover-N*Dt);
            const auto P=NewtPose::Sample(1.,Surface,0,Duration,Remaining);
            if (!N) assert(std::abs(P.JawPitch-Rest.JawPitch)<1.e-8);
            assert(P.JawPitch>=-1.661 && P.JawPitch<=Rest.JawPitch);
            assert(std::abs(P.JawPitch-Prev.JawPitch)<=3.1*Dt);
            Deepest=std::min(Deepest,P.JawPitch);
            Prev=P;
        }
        assert(Deepest<Rest.JawPitch-.2);
        assert(std::abs(Prev.JawPitch-Rest.JawPitch)<1.e-8);
    }
}

const UnderInput West{3,1240,680,270}, East{3,-1240,680,150};
void Pump(Undercurrent& U, UnderInput I, int Index, int Hz)
{
    I.Holding=true;
    const float Dt=1.f/Hz;
    for (int N=0; N<Hz-1; ++N) assert(!U.Step(Dt,I).Pump);
    assert(U.Hold>.95f && !U.Drain && U.Level==Index-1);
    assert(U.Step(Dt,I).Pump==Index && U.Drain>2.99f);
    assert(!U.NearPump(I) && !U.Open());
    assert(U.Foes[5].Warning>0 && U.Foes[5].Fan==(Index==1));
    assert(U.Foes[5].AimX==(Index==1 ? 880 : -880));
    float Last=U.Height();
    const auto& Boss=U.Foes[5];
    auto Pose=NewtPose::Sample(0,Last,Boss.Warning,Boss.Duration,Boss.Recover);
    double DisplayZ=Pose.DiveHeight(Last);
    for (int N=0; N<3*Hz; ++N)
    {
        assert(!U.Air(5) && !U.Clean(5,300));
        assert(!U.Step(Dt,I).Pump);
        assert(U.Height()<=Last && !U.Hold);
        Last=U.Height();
        const auto Next=NewtPose::Sample((N+1.)/Hz,Last,Boss.Warning,Boss.Duration,Boss.Recover);
        // The actual three-second drain must settle the body without clipping
        // the floor or snapping a joint when the encounter resets its clocks.
        assert(Next.Height>=0 && std::abs(Next.Height-Pose.Height)<=140*Dt);
        const double Z=Next.DiveHeight(Last);
        assert(Z>=0 && Z<=Next.Height && std::abs(Z-DisplayZ)<=310*Dt);
        if (Last<=110) assert(Z==Next.Height);
        DisplayZ=Z;
        if (Last<=58) assert(Next.Height==0);
        assert(std::abs(Next.TailYaw-Pose.TailYaw)<=85*Dt);
        assert(std::abs(Next.JawPitch-Pose.JawPitch)<=35*Dt);
        Pose=Next;
    }
    assert(U.Level==Index && !U.Drain && !U.Open());
}

void TestPumps()
{
    Undercurrent U;
    assert(U.Height()==240 && !U.Level);
    assert(U.NearPump(West)==1 && !U.NearPump(East));
    auto I=West;
    I.Holding=true;
    Frames(U,I,55);
    assert(U.Hold>.9f);
    I.Interrupted=true;
    U.Step(Frame,I);
    assert(!U.Hold && !U.Level);
    I.Interrupted=false;
    Frames(U,I,55);
    I.Grounded=false;
    U.Step(Frame,I);
    assert(!U.Hold && !U.Level);
    I.Grounded=true;
    Frames(U,I,55);
    I.X+=206;
    U.Step(Frame,I);
    assert(!U.Hold && !U.Level);
    I.X-=206;
    I.Z+=86;
    assert(!U.NearPump(I));

    Pump(U,West,1,60);
    assert(U.Height()==110 && U.NearPump(East)==2 && !U.NearPump(West));
    I=East;
    I.Holding=true;
    Frames(U,I,130);
    assert(U.Drain>0);
    U.ResetBoss();
    assert(!U.Level && U.Height()==240 && !U.Drain && U.Foes[5].Mist==300);
    Pump(U,West,1,60);
    U.Step(Frame,UnderInput{2});
    assert(!U.Level && U.Height()==240);
}

void TestPoolSound()
{
    Undercurrent U;
    UnderInput I{3,600,-200,240};
    I.Moving=true;
    Frames(U,I,300);
    assert(!U.Foes[5].Alert && !U.Foes[5].Warning);
    I.Water=I.Strong=true;
    U.Step(Frame,I);
    I.X=350;
    I.Strong=false;
    Frames(U,I,29);
    assert(U.Foes[5].Fan && U.Foes[5].AimX==600);
    I.X=600;
    I.Moving=false;
    Frames(U,I,95);
    const auto H=U.Step(Frame,I);
    assert(H.Damage==20 && H.Source==5 && !H.Echo && !U.Open());
    assert(!U.Air(5) && !U.Clean(5,25));
    I.Water=false;
    Pump(U,West,1,60);
    I.X=-450;
    I.Z=110;
    I.Water=I.Moving=true;
    int Contacts=0;
    for (int N=0; N<340; ++N)
    {
        const auto Wave=U.Step(Frame,I);
        if (Wave.Damage)
        {
            assert(!U.Foes[5].Fan && Wave.Echo && Wave.Source==5);
            assert(!U.Clean(5,50));
            ++Contacts;
        }
    }
    assert(Contacts==1 && !U.Open() && U.Foes[5].Mist==300);
}

void TestFloodDive(int Hz)
{
    Undercurrent U;
    UnderInput I{3,600,-200,240};
    const float Dt=1.f/Hz;
    const auto& Boss=U.Foes[5];
    // The initial 4.4 second recovery window outlasts a single sound cue.
    for (int N=0;N<Hz*5;++N) U.Step(Dt,I);
    assert(!Boss.Warning && !Boss.Recover);
    I.Moving=I.Water=I.Strong=true;
    bool raised=false, hit=false;
    for (int N=0;N<Hz*4;++N)
    {
        const auto Wave=U.Step(Dt,I);
        I.Strong=false;
        const auto Pose=NewtPose::Sample(N*Dt,U.Height(),Boss.Warning,Boss.Duration,Boss.Recover);
        const double Sink=Pose.Height-Pose.DiveHeight(U.Height());
        assert(U.Height()==240 && !U.Open() && !U.Air(5));
        if (Boss.Warning>0)
        {
            assert(Boss.Fan && Sink>=21.-1.e-5 && Sink<=38.+1.e-5);
            if (Sink<21.001) raised=true;
        }
        else assert(std::abs(Sink-38.)<1.e-5);
        if (Wave.Damage)
        {
            assert(raised && !hit && Wave.Source==5 && Boss.Warning==0);
            hit=true;
        }
    }
    assert(raised && hit);
}

void TestVictory(int Hz)
{
    Undercurrent U;
    Pump(U,West,1,Hz);
    Pump(U,East,2,Hz);
    const float Dt=1.f/Hz;
    assert(U.Height()==-30 && U.Foes[5].Mist==300 && U.Foes[5].Warning>1.49f);
    const UnderInput I{3,0,0,0};
    for (int N=0;N<Hz*3/2-1;++N)
    {
        assert(!U.Step(Dt,I).Damage);
        assert(!U.Open() && !U.Clean(5,25) && !U.Air(5));
    }
    auto Above=U;
    assert(!Above.Step(Dt,UnderInput{3,0,0,270}).Damage && Above.Open());
    auto Outside=U;
    assert(!Outside.Step(Dt,UnderInput{3,351,0,0}).Damage && Outside.Open());
    auto Edge=U;
    assert(Edge.Step(Dt,UnderInput{3,350,0,0}).Damage==20);
    const auto Hit=U.Step(Dt,I);
    assert(Hit.Damage==20 && Hit.Echo && Hit.Source==5 && U.Open());
    // Use the same wave clock as the UE player and reflect on the exact
    // frame the boss first becomes vulnerable. Damage resolution is external.
    Resonance Spirit;
    Bell Proxy;
    assert(Spirit.Start(MoveKind::Echo));
    Spirit.Step(.19f);
    assert(Spirit.Wave(Proxy,true,Hit.Damage,Hit.Echo)==WaveResult::Reflected);
    assert(Spirit.Life==100);
    auto Plunge=U;
    assert(Plunge.Air(5) && !Plunge.Air(5) && Plunge.Won());
    Plunge.Step(Dt,UnderInput{});
    Plunge.ResetBoss();
    assert(Plunge.Won() && Plunge.Level==2 && !Plunge.Open());
    assert(U.Clean(5,50) && U.Foes[5].Mist==250);
    auto Retreat=U;
    Retreat.Step(Dt,UnderInput{2});
    assert(Retreat.Level==0 && Retreat.Height()==240 && !Retreat.Open());
    assert(!Retreat.Air(5) && Retreat.Foes[5].Mist==300 && !Retreat.Foes[5].Warning);
    for (int N=0;N<Hz*9/2-1;++N)
    {
        U.Step(Dt,I);
        assert(U.Open());
    }
    U.Step(Dt,I);
    assert(!U.Open() && !U.Air(5));
    for (int N=0;N<Hz*3/2;++N) U.Step(Dt,I);
    assert(U.Open() && U.Foes[5].Mist==250);
    for (int N=0;N<10;++N) assert(U.Clean(5,25));
    assert(U.Won() && !U.Air(5) && !U.Clean(5,25));
    for (int N=0;N<Hz*9;++N) assert(!U.Step(Dt,I).Damage);
    assert(U.Won() && U.Level==2 && !U.Open() && !U.NearPump(West));
}
}

int main()
{
    TestShades();
    TestBell();
    TestWarningSpacing();
    TestPumps();
    TestPoolSound();
    for (int Hz : {30,60,120,144})
    {
        TestGallery(Hz);
        TestGallerySurge(Hz);
        TestNewtMotion(Hz);
        TestFloodDive(Hz);
        TestVictory(Hz);
    }
    std::puts("PASS newt motion: buoyancy, landing, jaw warnings, tail limits, continuity and zero duration at 30/60/120/144 Hz");
    std::puts("PASS undercurrent: floor isolation, hearing, patrol, sight, chimes, wave spacing, pumps, retry and two low-water finishes at 30/60/120/144 Hz");
}
