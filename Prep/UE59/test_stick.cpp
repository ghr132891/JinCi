#include "../../Source/JinCi/StickRules.h"
#include "../../Source/JinCi/InputRecovery.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <limits>

namespace
{
using JinCi::Flick;
using JinCi::Stick;

void Near(float Value,float Expected)
{
    assert(std::isfinite(Value) && std::abs(Value-Expected)<.000002f);
}

void Rest(float X,float Y)
{
    const auto P=Stick::Read(X,Y);
    assert(!P.Active() && P.X==0 && P.Y==0);
}

void DeadZone()
{
    Rest(0,0);
    Rest(.18f,0);
    Rest(0,-.18f);
    Rest(.125f,-.125f);
    Rest(std::nextafter(.18f,0.f),0);
    const auto First=Stick::Read(std::nextafter(.18f,1.f),0);
    assert(First.Active() && First.X>0 && First.X<.000001f);
    // Neither component alone leaves the dead zone. Their combined length does.
    const auto Diagonal=Stick::Read(.13f,-.13f);
    assert(Diagonal.Active() && Diagonal.X>0 && Diagonal.Y<0);
    Near(Diagonal.X,-Diagonal.Y);
}

void Travel()
{
    float Previous=0;
    for (int I=1;I<=820;++I)
    {
        const auto P=Stick::Read((180+I)/1000.f,0);
        assert(P.Active() && P.X>Previous && P.Y==0);
        Near(P.X,I/820.f);
        Previous=P.X;
    }
    Near(Previous,1);
    Near(Stick::Read(0,-.385f).Y,-.25f);
    Near(Stick::Read(-.59f,0).X,-.50f);
    Near(Stick::Read(0,.795f).Y,.75f);
    for (int I=0;I<4;++I)
    {
        const float X=I&1 ? 1.f : -1.f, Y=I&2 ? 1.f : -1.f;
        const auto Full=Stick::Read(X,Y);
        Near(Full.X,X/std::sqrt(2.f));
        Near(Full.Y,Y/std::sqrt(2.f));
        Near(std::hypot(Full.X,Full.Y),1);
        const auto Partial=Stick::Read(.6f*X*.59f,.8f*Y*.59f);
        Near(Partial.X,X*.30f);
        Near(Partial.Y,Y*.40f);
    }
    const auto Beyond=Stick::Read(3,-4);
    Near(Beyond.X,.6f);
    Near(Beyond.Y,-.8f);
}

void InvalidSamples()
{
    constexpr float Inf=std::numeric_limits<float>::infinity();
    constexpr float NaN=std::numeric_limits<float>::quiet_NaN();
    const float Bad[]={NaN,-NaN,Inf,-Inf};
    for (float V:Bad)
    {
        Rest(V,.95f);
        Rest(-.4f,V);
        Rest(V,V);
        Flick Axis;
        // A corrupt event must neither select an item nor unlock a held key.
        assert(Axis.Step(V)==0 && Axis.Armed);
        assert(Axis.Step(.9f)==1);
        assert(Axis.Step(V)==0 && !Axis.Armed);
        assert(Axis.Step(-.9f)==0);
        assert(Axis.Step(0)==0 && Axis.Step(-.9f)==-1);
    }
    Rest(std::numeric_limits<float>::denorm_min(),0);
}

void Interruption()
{
    JinCi::InputRecovery State;
    assert(State.AcceptPad(true) && State.AcceptKeys(true));
    // A pair of notifications between frames must not erase the pause.
    State.Activation(false);
    State.Activation(true);
    assert(!State.Inactive && State.RequestPause && !State.AcceptKeys(false));
    State.RequestPause=false;
    for (int I=0;I<120;++I)
        assert(!State.AcceptPad(true) && !State.AcceptKeys(true));
    assert(!State.AcceptKeys(false) && State.AcceptKeys(true));
    assert(!State.AcceptPad(false) && State.AcceptPad(true));
    State.Device(false);
    assert(State.RequestPause && !State.AcceptPad(true));
    State.RequestPause=false;
    assert(!State.AcceptKeys(false) && State.AcceptKeys(true));
    assert(!State.AcceptPad(false) && !State.AcceptPad(true));
    State.Activation(false);
    State.Device(true);
    State.RequestPause=false;
    assert(!State.AcceptKeys(false) && !State.AcceptPad(false));
    State.Activation(true);
    assert(!State.AcceptPad(true) && !State.AcceptKeys(false));
    assert(State.AcceptKeys(true) && !State.AcceptPad(true));
    assert(!State.AcceptPad(false) && State.AcceptPad(true));
    State.Activation(true);
    assert(!State.RequestPause && State.AcceptPad(true));
}

void TriggerEdges()
{
    Flick Left,Right;
    assert(Left.Step(.59f)==0 && Right.Step(-.59f)==0);
    assert(Left.Step(std::nextafter(.59f,1.f))==1);
    assert(Right.Step(std::nextafter(-.59f,-1.f))==-1);
    for (int I=0;I<240;++I)
        assert(Left.Step(1)==0 && Right.Step(-1)==0);
    // Reversing in a single sample cannot substitute for a return to centre.
    assert(Left.Step(-1)==0 && Right.Step(1)==0);
    assert(Left.Step(.26f)==0 && Right.Step(-.26f)==0);
    assert(Left.Step(-.95f)==0 && Right.Step(.95f)==0);
    assert(Left.Step(std::nextafter(.26f,0.f))==0);
    assert(Left.Step(-.95f)==-1 && Right.Step(.95f)==0);
    assert(Right.Step(0)==0 && Right.Step(.6f)==1);
    assert(Left.Step(0)==0 && Left.Step(1)==1);
    assert(Left.Step(1)==0 && Right.Step(1)==0);
}
}

int main()
{
    DeadZone();
    Travel();
    InvalidSamples();
    Interruption();
    TriggerEdges();
    std::puts("PASS stick: radial dead zone, 820 travel samples, diagonals, invalid axes, independent rearming and input interruptions");
}
