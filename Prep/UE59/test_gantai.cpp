#include "../../Source/JinCi/Gantai.h"
#include <cassert>
using JinCi::Gantai::Checkpoint;

int main()
{
    const auto Entry=Checkpoint(570,1250,272,true,0,240);
    assert(Entry.Valid && Entry.X==570 && Entry.Y==1130 && Entry.Z==270);
    const auto West=Checkpoint(1220,690,272,true,0,240);
    assert(West.Valid && West.X==1240 && West.Y==680 && West.Z==270);
    assert(!Checkpoint(-1240,660,152,true,0,240).Valid);
    assert(!Checkpoint(-1240,660,152,true,0,110).Valid);
    assert(!Checkpoint(-1240,720,182,true,1,110).Valid);
    assert(!Checkpoint(-1240,660,152,false,1,110).Valid);
    assert(!Checkpoint(-1240,660,152,true,2,-30).Valid);
    assert(!Checkpoint(-1240,660,152,true,1,140).Valid);
    assert(!Checkpoint(1450,440,270,true,0,240).Valid);
    assert(!Checkpoint(0,1600,270,true,0,240).Valid);
    const auto East=Checkpoint(-1260,700,152,true,1,110);
    assert(East.Valid && East.X==-1240 && East.Y==660 && East.Z==150);
    for (int Level=0;Level<=1;++Level)
        for (int X=-1600;X<=1600;X+=10)
            for (int Y=300;Y<=1600;Y+=10)
                for (int Z=150;Z<=270;Z+=30)
                {
                    const double Water=Level ? 110. : 240.;
                    const auto L=Checkpoint(X,Y,Z,true,Level,Water);
                    if (!L.Valid) continue;
                    const auto A=Checkpoint(L.X,L.Y,L.Z+2,true,Level,Water);
                    assert(A.Valid && A.X==L.X && A.Y==L.Y && A.Z==L.Z && L.Z>Water+15);
                }
}
