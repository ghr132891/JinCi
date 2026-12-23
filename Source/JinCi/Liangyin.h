#pragma once
#include "Canopy.h"

namespace JinCi::Liangyin
{
    // 28 m by 23 m chamber, 4.1 m camera boom and room for the shadow fade.
    struct Room
    {
        int Cascades;
        float Range,Exponent;
    };
    constexpr Room Loft(bool Fast)
    {
        return Fast ? Room{1,4850.f,1.f} : Room{2,5300.f,1.65f};
    }

    // Hold only the first patrol/telegraph while the entry view is incomplete.
    // Do not charge the first visible warning for a hitch on the release frame.
    inline float EntryDelta(float& Budget,float Dt,bool Pending,bool AtEntry)
    {
        if (!(Budget>0.f)) return Dt;
        if (!AtEntry) { Budget=0.f; return Dt; }
        if (Pending && Dt<Budget) { Budget-=Dt; return 0.f; }
        const bool Waited=Budget<1.5f || Pending;
        Budget=0.f;
        return Waited ? std::min(Dt,1.f/30) : Dt;
    }

    enum class Alert { Clear, Track, Locked, Dodge, Move };
    inline Alert Read(float Seconds,bool Ready,float Breath)
    {
        if (!(Seconds>0.f)) return Alert::Clear;
        if (!Ready || Breath<25.f) return Alert::Move;
        if (Seconds>.30001f) return Alert::Track;
        return Seconds>.185f ? Alert::Locked : Alert::Dodge;
    }
}
