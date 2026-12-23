#include "../../Source/JinCi/Liangyin.h"
#include "../../Source/JinCi/Resonance.h"
#include <cassert>
#include <cstdio>

using namespace JinCi;
using namespace JinCi::Liangyin;

int main()
{
    // The first visible rain warning must survive delayed material readiness.
    float Budget=1.5f;
    Canopy Arrival;
    CanopyInput AtDoor{1800,3950};
    for (int Frame=0;Frame<10;++Frame)
    {
        Arrival.Step(EntryDelta(Budget,.10f,true,true),AtDoor);
        assert(Arrival.Active==-1 && Arrival.Warning==0 && Arrival.Birds[0].Dwell==1.5f);
    }
    Arrival.Step(EntryDelta(Budget,.40f,false,true),AtDoor);
    assert(Budget==0 && Arrival.Active==0 && Arrival.Warning>1.46f);
    assert(EntryDelta(Budget,.2f,true,true)==.2f);
    Budget=1.5f;
    assert(EntryDelta(Budget,1.6f,true,true)>0 && Budget==0);
    Budget=1.5f;
    assert(EntryDelta(Budget,.2f,true,false)==.2f && Budget==0);
    Budget=1.5f;
    assert(EntryDelta(Budget,.12f,false,true)==.12f && Budget==0);
    for (bool Fast : {false,true})
    {
        const auto R=Loft(Fast);
        const double diagonal=std::hypot(2800.,2300.);
        assert(R.Range*.88>diagonal+std::hypot(400.,84.));
        assert(R.Cascades==(Fast ? 1 : 2) && R.Exponent>=1.);
    }
    Canopy C;
    auto& B=C.Birds[0];
    B.AimX=2900.f; B.AimY=4810.f;
    B.Warning=.8f;
    CanopyInput P{2900.f,4810.f};
    for (int Angle=0;Angle<360;++Angle)
    {
        B.AimYaw=float(Angle);
        const float A=B.AimYaw*.01745329252f;
        for (float X : {-211.f,-209.f,0.f,209.f,211.f})
        for (float Y : {-71.f,-69.f,0.f,69.f,71.f})
        {
            P.X=B.AimX+X*std::cos(A)-Y*std::sin(A);
            P.Y=B.AimY+X*std::sin(A)+Y*std::cos(A);
            assert((C.WindThreat(P)>0)==(std::abs(X)<=210 && std::abs(Y)<=70));
        }
    }
    P={2900,4810};
    B.AimYaw=0.f;
    P.X+=210; P.Y+=70; P.Z+=120;
    assert(C.WindThreat(P)==.8f);
    P.Z+=.01f;
    assert(C.WindThreat(P)==0);
    P={2900,4810};
    P.Visible0=false;
    assert(C.WindThreat(P)==0);
    auto& Second=C.Birds[1];
    Second.AimX=P.X; Second.AimY=P.Y; Second.Warning=.14f;
    assert(C.WindThreat(P)==.14f);
    P.Visible0=true;
    assert(C.WindThreat(P)==.14f);
    Second.Mist=0;
    assert(C.WindThreat(P)==.8f);
    B.Warning=0;
    assert(C.WindThreat(P)==0);
    assert(Read(0,true,100)==Alert::Clear);
    assert(Read(.31f,true,25)==Alert::Track);
    assert(Read(.3f,true,25)==Alert::Locked);
    assert(Read(.19f,true,25)==Alert::Locked);
    assert(Read(.18f,true,25)==Alert::Dodge);
    assert(Read(.18f,false,100)==Alert::Move);
    assert(Read(.18f,true,24)==Alert::Move);
    for (int Hz:{30,60,120,144})
    {
        const float Dt=1.f/Hz;
        Canopy Scene;
        CanopyInput Here{2900,3080};
        auto& Bird=Scene.Birds[1];
        Bird.AimX=Here.X; Bird.AimY=Here.Y; Bird.Warning=1.5f;
        Bird.AimYaw=180;
        bool Locked=false,Flashed=false;
        Resonance Walker,Still;
        Bell Proxy;
        int Impact=0;
        for (int Tick=0;Tick<2*Hz;++Tick)
        {
            const auto Tip=Read(Scene.WindThreat(Here),true,100);
            Locked|=Tip==Alert::Locked;
            if (!Flashed && Tip==Alert::Dodge)
            {
                assert(Walker.Start(MoveKind::Dodge));
                Flashed=true;
            }
            Walker.Step(Dt);
            const auto H=Scene.Step(Dt,Here);
            if (H.Source==1)
            {
                assert(Tip==Alert::Dodge && H.Damage==15);
                assert(Walker.Wave(Proxy,true,H.Damage,false)==WaveResult::Evaded);
                assert(Still.Wave(Proxy,true,H.Damage,false)==WaveResult::Hurt);
                assert(Walker.Life==100 && Still.Life==85);
                ++Impact;
            }
        }
        assert(Locked && Flashed && Impact==1);
    }
    puts("PASS 9000 angle tests, boundary, visibility, overlapping cues and 30/60/120/144 Hz impacts");
}
