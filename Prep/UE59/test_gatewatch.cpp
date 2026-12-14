#include "../../Source/JinCi/GateWatch.h"
#include <cassert>
#include <cstdio>

using namespace JinCi;

namespace
{
constexpr float Tick=1.f/60;
GateInput At(float X,float Y,float Z=0)
{
    GateInput I;
    I.X=X;
    I.Y=Y;
    I.Z=Z;
    I.Exposed=true;
    return I;
}
void Wait(GateWatch& W,const GateInput& I,int Frames)
{
    for (int N=0; N<Frames; ++N) assert(!W.Step(Tick,I).Damage);
}
GateWatch Solo(int Id)
{
    GateWatch W;
    W.Restore(511^(1<<Id));
    return W;
}

void TestLayersAndUnbind()
{
    GateWatch W;
    auto I=At(775,120);
    assert(W.Mask()==0 && W.Foes[0].Mist==100 && W.Foes[2].Mist==250);
    assert(W.NearGuard(I)<0 && !W.Clean(-1,1) && !W.Clean(9,10));
    I.Quiet=true;
    assert(W.NearGuard(I)==0);
    auto Invalid=I;
    Invalid.Exposed=false;
    Wait(W,Invalid,180);
    assert(W.NearGuard(Invalid)<0 && W.Wake==2);
    Invalid=I;
    Invalid.VisibleMask=510;
    assert(W.NearGuard(Invalid)<0 && !W.CanSee(0,Invalid,850));
    Invalid=I;
    Invalid.Z=900;
    assert(W.NearGuard(Invalid)<0 && !W.CanSee(0,Invalid,850));
    Invalid.Z=-700;
    assert(!W.CanSee(0,Invalid,850));
    Invalid.Z=120;
    assert(W.CanSee(0,Invalid,175) && W.NearGuard(Invalid)<0);
    Invalid.Z=121;
    assert(!W.CanSee(0,Invalid,850));
    Invalid=I;
    Invalid.Grounded=false;
    assert(W.NearGuard(Invalid)<0);
    Invalid=I;
    Invalid.X=1100;
    assert(W.NearGuard(Invalid)<0);
    assert(!W.Unbind(1,I) && W.Unbind(0,I) && !W.Unbind(0,I));
    assert(W.Mask()==1 && !W.CanSee(0,I,850));
    I=At(2025,-120);
    I.Quiet=true;
    assert(W.Unbind(1,I) && W.Mask()==3);
    assert(W.Clean(2,25) && W.Foes[2].Mist==225);
    W.Reset();
    assert(W.Mask()==3 && W.Foes[2].Mist==250 && !W.Combat());
    W.Restore(0x1a5);
    assert(W.Mask()==0x1a5 && !W.Clean(2,25));
}

void TestVisionAndHearing()
{
    auto I=At(1650,120);
    auto W=Solo(0);
    Wait(W,I,5);
    assert(W.Foes[0].Alert==0);
    Wait(W,I,1);
    assert(W.Foes[0].Alert==8);
    I.Quiet=true;
    Wait(W,I,6);
    assert(W.Foes[0].Alert==12);
    I.Cloak=true; // 700 cm lies inside 850, outside 595.
    Wait(W,I,6);
    assert(W.CanSee(0,I,850) && W.Foes[0].Alert==12);
    I.X=1545;
    Wait(W,I,6);
    assert(W.Foes[0].Alert==16);
    I.VisibleMask=0;
    Wait(W,I,6);
    assert(W.Foes[0].Alert==16);
    I.X=750;
    I.VisibleMask=511;
    Wait(W,I,6);
    assert(W.Foes[0].Alert==16); // Behind the guard.

    W=Solo(0);
    I=At(710,120);
    I.VisibleMask=0;
    I.Moving=true;
    I.Cloak=true;
    Wait(W,I,24);
    assert(W.Foes[0].Alert==0);
    I.Cloak=false;
    Wait(W,I,1);
    assert(W.Foes[0].Alert==35 && W.Foes[0].LastX==710);
    Wait(W,I,23);
    assert(W.Foes[0].Alert==35);
    Wait(W,I,24);
    assert(W.Foes[0].Alert==70);
    Wait(W,I,1);
    assert(W.Foes[0].Alert==90 && !W.Combat());
    I.Moving=false;
    I.X=1800;
    Wait(W,I,155);
    assert(W.Foes[0].Mode==GateMode::Search && W.Foes[0].LastX==710);
    Wait(W,I,255);
    assert(W.Foes[0].Mode==GateMode::Patrol && W.Foes[0].Alert==0);

    W=Solo(0);
    I=At(550,120);
    I.Strong=true;
    I.Cloak=true;
    W.Step(Tick,I);
    assert(W.Foes[0].Alert==0);
    I.Cloak=false;
    W.Step(Tick,I);
    assert(W.Foes[0].Alert==70);
    W=Solo(0);
    I.Strong=false;
    I.Moving=true;
    I.Roof=true;
    W.Step(Tick,I);
    assert(W.Foes[0].Alert==35);
}

void TestGuard()
{
    auto W=Solo(0);
    auto I=At(1150,120);
    Wait(W,I,1);
    assert(W.Clean(0,25) && W.Combat());
    W.Step(Tick,I);
    assert(W.Foes[0].Warning==1.2f && W.Foes[0].Radius==320);
    I.Cloak=true;
    Wait(W,I,71);
    const auto Hit=W.Step(Tick,I);
    assert(Hit.Source==0 && Hit.Damage==20 && Hit.Echo && W.Foes[0].Recover==1.5f);
    assert(W.Clean(Hit.Source,50) && W.Foes[0].Mist==25);
    Wait(W,I,90);
    assert(W.Foes[0].Warning && W.Clean(0,25) && !W.Foes[0].Warning && !W.Combat());
    Wait(W,I,180);
    assert(W.Mask()==511);
    for (int Escape=0; Escape<5; ++Escape)
    {
        W=Solo(0);
        I=At(1150,120);
        Wait(W,I,78);
        assert(W.Foes[0].Warning);
        if (Escape==0) I.VisibleMask=0;
        if (Escape==1) I.X=1550;
        if (Escape==2) I.Z=900;
        if (Escape==3) I.Active=false;
        if (Escape==4) I.X=3600;
        Wait(W,I,72);
        if (Escape<2) assert(W.Foes[0].Recover==1.5f);
        else assert(!W.Combat());
    }
}

void TestCommander()
{
    auto W=Solo(2);
    auto I=At(3370,0,155);
    W.Step(Tick,I);
    assert(W.Clean(2,25));
    W.Step(Tick,I);
    assert(W.Foes[2].Warning==1.6f && W.Foes[2].Radius==360 && !W.Foes[2].Fan);
    Wait(W,I,95);
    const auto Ring=W.Step(Tick,I);
    assert(Ring.Damage==25 && Ring.Echo && Ring.Source==2);
    Wait(W,I,120);
    assert(W.Foes[2].Fan && W.Foes[2].Radius==450 && W.Foes[2].Warning==2);
    Wait(W,I,103);
    const auto Locked=W.Foes[2].AimYaw;
    auto Evade=W;
    Wait(Evade,At(3100,0,60),17);
    assert(Evade.Foes[2].Recover==2 && Locked==Evade.Foes[2].AimYaw);
    Wait(W,I,16);
    const auto Arc=W.Step(Tick,I);
    assert(Arc.Damage==30 && !Arc.Echo);
    Wait(W,I,120);
    assert(W.Foes[2].Warning==1.6f && W.OnTile());
    I.Tile=true;
    const auto Success=W.Step(Tick,I);
    assert(Success.Flushed && !Success.Missed && !W.Combat() && !W.OnTile());
    assert(!W.Step(Tick,I).Flushed && W.Mask()==511);
    W=Solo(2);
    I=At(0,0);
    Wait(W,I,240);
    assert(!W.OnTile());
    I.Tile=true;
    assert(W.Step(Tick,I).Missed && W.Cooldown==6);
    I.Tile=false;
    Wait(W,I,359);
    I.Tile=true;
    assert(W.Cooldown>0 && W.Step(Tick,I).Flushed);
}

void TestBasin()
{
    auto W=Solo(3);
    auto I=At(-2100,1000,-700);
    I.Moving=true;
    I.Water=true;
    auto LongFrame=W;
    assert(!LongFrame.Step(2.f,I).Damage && LongFrame.Foes[3].Alert==0);
    Wait(W,I,119);
    assert(W.Wake>0 && !W.CanSee(3,I,460) && W.Foes[3].Alert==0);
    I.Water=false;
    Wait(W,I,120);
    assert(W.Wake==0 && W.CanSee(3,I,460) && W.Foes[3].Alert==0);
    I.Water=true;
    I.Strong=true;
    W.Step(Tick,I);
    I.Strong=false;
    assert(W.Foes[3].Alert==70);
    Wait(W,I,24);
    assert(W.Foes[3].Warning==1.1f && W.Foes[3].Radius==170);
    I.Moving=false;
    I.X=-1850;
    Wait(W,I,66);
    assert(W.Foes[3].Recover==2 && W.Foes[3].AimX==-2100);
    I.Strong=true;
    W.Step(Tick,I);
    I.Strong=false;
    Wait(W,I,119);
    assert(W.Foes[3].Warning);
    Wait(W,I,65);
    const auto Hit=W.Step(Tick,I);
    assert(Hit.Source==3 && Hit.Damage==15 && Hit.Echo);
    I.Exposed=false;
    Wait(W,I,1);
    assert(W.Wake==2 && !W.Combat());
}

void TestRouteAndSpacing(int Hz)
{
    GateWatch W;
    const float Dt=1.f/Hz;
    auto I=At(-4200,0);
    I.Moving=true;
    for (int N=0; N<=15*Hz; ++N)
    {
        I.X=-4200+600.f*N/Hz;
        I.Z=std::clamp(std::floor((I.X-3000)/50)*30,0.f,150.f);
        assert(!W.Step(Dt,I).Damage);
    }
    assert(W.Mask()==0 && !W.Combat());
    W.Reset();
    I=At(1425,0);
    int Hits=0, Last=-Hz;
    for (int N=0; N<30*Hz; ++N)
    {
        const auto Hit=W.Step(Dt,I);
        if (!Hit.Damage) continue;
        assert(Hit.Source==0 || Hit.Source==1);
        assert((N-Last)*Dt>=.7999f);
        Last=N;
        ++Hits;
    }
    assert(Hits>=12);
}
}

int main()
{
    TestLayersAndUnbind();
    TestVisionAndHearing();
    TestGuard();
    TestCommander();
    TestBasin();
    for (int Hz:{30,60,120,144}) TestRouteAndSpacing(Hz);
    std::puts("GateWatch: surface perception, cloak, patrols, warnings, sluice, basin and route passed");
}
