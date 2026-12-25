#include "../../Source/JinCi/Xiumu.h"
#include "../../Source/JinCi/Resonance.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi;
    WoodSeal East,West;
    Bell Pair[2];
    assert(!East.Available(.6f,0,-150) && !East.Stomp());
    East.Warn(300,0);
    assert(!East.OnPlank() && !East.Available(.5f,0,-150));
    assert(!East.Stomp());
    East.Warn(0,-320);
    assert(East.Step(1.2f)==0 && East.Step(.9f)==1 && East.Step(0)==0);
    assert(East.OnPlank() && !East.Available(.91f,0,-150));
    assert(East.Available(.90f,0,-150) && East.Available(.01f,175,-150));
    assert(!East.Available(.5f,176,-150) && !East.Available(0,0,-150));
    assert(!East.Stomp() && !East.Broken);
    East.Warn(-40,-305);
    assert(East.Available(.45f,0,-150));
    East.Armed=true;
    assert(!East.Available(.45f,0,-150) && !East.Broken && !Pair[0].Cleared());
    East.Warn(100,200);
    assert(!East.Armed && !East.Stomp());
    West.Warn(0,-300);
    West.Armed=true;
    assert(!East.Stomp() && West.Armed);
    assert(West.Stomp() && West.Broken && !West.Stomp());
    assert(West.Drop()==0);
    West.Falling=0;
    assert(West.Drop()==1 && !West.Available(.3f,0,-200));
    Pair[1].Clean(100);
    Pair[0].Clean(25);
    for (auto& Guard:Pair) Guard.ResetEncounter();
    assert(Pair[0].Mist==100 && Pair[1].Cleared());
    std::puts("Xiumu: step, window, retry, independent fall, reset passed");
}
