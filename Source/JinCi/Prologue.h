#pragma once
#include "Resonance.h"
#include <cmath>

namespace JinCi
{
// The two optional courtyards feed back into the central walk. Progress in
// the underground cup puzzle and the player's flask are separate systems.
enum class YardCue { Outside, Listen, SeekCups, TryCups, Pouring, SmallFull, LargeEmpty, AlongWall, Return };

inline YardCue YardAt(double X,double Y,bool Available,bool Near,bool Busy,bool Played,bool Full)
{
    if (X<=-18400. || X>=-7800. || std::abs(Y)<=2930.) return YardCue::Outside;
    if (X>=-9900.) return YardCue::Return;
    if (X>=-14700.) return YardCue::AlongWall;
    if (Y>0.) return YardCue::Listen;
    if (!Available) return YardCue::AlongWall;
    if (!Near) return Played ? YardCue::AlongWall : YardCue::SeekCups;
    if (Busy) return YardCue::Pouring;
    if (!Played) return YardCue::TryCups;
    return Full ? YardCue::SmallFull : YardCue::LargeEmpty;
}

struct PrologueEvent
{
    bool Changed=false, Reflected=false, Missed=false;
};

struct Prologue
{
    // Journey bits, in Design/02 order: gate ruler, mirrored characters,
    // bronze plate, bridge pier, B1 mural, upper chime. Clues: north, south.
    int Rubbings=0, Clues=0;
    // Tutorial bits: lock, seal impact, reflection, dodge. The caller can
    // store this separately with the user's seen tutorials.
    int Lessons=0;

    static constexpr float Duration=2.f;
    float Warning=0; // Transient. Never restore a live wave or target lock.

    void Restore(int Pages,int Yards,int Taught)
    {
        Rubbings=Pages<0 ? 0 : Pages&63;
        Clues=Yards<0 ? 0 : Yards&3;
        Lessons=Taught<0 ? 0 : Taught&15;
        Warning=0;
    }

    // A false result for a known page means reread, without a second reward.
    bool Has(int Id) const { return Id>=0 && Id<6 && (Rubbings&(1<<Id)); }
    bool Note(int Id) { return Add(Rubbings,Id,6); }
    bool Knows(int Id) const { return Id>=0 && Id<2 && (Clues&(1<<Id)); }
    bool Learn(int Id) { return Add(Clues,Id,2); }
    int Count() const
    {
        int N=0;
        for (int Id=0; Id<6; ++Id) N+=Has(Id);
        return N;
    }
    bool Branches() const { return Count()>=2; }
    bool Returns() const { return Count()>=4; }
    // Derived from the actual clear result so collecting the sixth page on
    // a return visit immediately reveals the postscript without replay.
    bool Epilogue(bool Won) const { return Won && Count()==6; }

    // The first real encounter can teach omitted actions individually.
    bool Teach(int Id) { return Add(Lessons,Id,4); }
    int Hint() const
    {
        for (int Id=0; Id<4; ++Id)
            if (!(Lessons&(1<<Id))) return Id;
        return 4;
    }

    // An explicit release can stop the optional drill without losing
    // learned actions. A new lock resumes with a complete warning.
    bool StopPracticeWave()
    {
        if (Warning<=0) return false;
        Warning=0;
        return true;
    }

    // Call once AFTER Spirit.Step(Dt). Near is the safe practice area.
    // Locked and Impact are specifically for the paper reflection, with
    // impact range and visibility checked again on the 0.14 s contact frame.
    PrologueEvent Step(float Dt,Resonance& Spirit,bool Near,bool Locked,bool Impact)
    {
        PrologueEvent Event;
        if (!Near || Spirit.Life<=0)
        {
            Warning=0;
            return Event;
        }
        if (!(Dt>0) || !std::isfinite(Dt)) return Event;
        const int Before=Lessons;
        if (Locked) Teach(0);
        if (Locked && Impact) Teach(1);
        if (Hint()==3 && Spirit.Motion==MoveKind::Dodge) Teach(3);

        if (Warning>0)
        {
            // A second seal cannot postpone a pulse already in flight.
            Warning-=Dt;
            if (Warning<=.00001f)
            {
                // Wave applies recoil even at zero damage. Resolve a copy
                // and commit only an actual reflection with its normal cost,
                // spent window, stamina refund and protection intact.
                Resonance Trial=Spirit;
                Bell Paper;
                if (Trial.Wave(Paper,true,0)==WaveResult::Reflected)
                {
                    Spirit=Trial;
                    Teach(2);
                    Event.Reflected=true;
                    Warning=0;
                }
                else
                {
                    Event.Missed=true;
                    Warning=Duration;
                }
            }
        }
        else if (Locked && (Impact || Hint()==2))
        {
            // Reacquire after leaving or loading to retry a pending echo.
            // A fresh seal also starts another optional round after mastery.
            Warning=Duration;
        }
        Event.Changed=Lessons!=Before;
        return Event;
    }

private:
    static bool Add(int& Bits,int Id,int Size)
    {
        if (Id<0 || Id>=Size || (Bits&(1<<Id))) return false;
        Bits|=1<<Id;
        return true;
    }
};
}
