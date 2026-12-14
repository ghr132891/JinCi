#pragma once
#include "Resonance.h"
#include "../../Prep/UE59/FishPondRules.h"
#include <algorithm>
#include <cmath>
#include <cstdint>

// The hall owns only the local tide and attempt state. Exploration flags are
// copied at confirmation, never consumed. Times in seconds, distances in cm.
namespace JinCi
{
enum class SanctumState { Outside, Confirm, Combat, Change, Defeat, Finale, Cleared };
enum class SanctumCue { None, Confirm, Ring, LotusOpen, LotusClosed, Rise, Crest,
                         Falling, Change, Retry, Ending, Return };
enum class SanctumShot { None, Lotus, EmptyLock, Beam, Bronze, Pier, Bridge };

struct SanctumInput
{
    // Distance to lotus in XY. Height is the supporting floor above the low
    // deck (0), not airborne capsule Z. Side -1 left, 0 center, +1 right.
    double Distance=10000, Height=0;
    int Side=0;
    bool Visible=true, Q=false, G=false, Seal=false, Paused=false, Skip=false;
    std::uint64_t Frame=0; // Optional strictly increasing ID, zero disables deduplication.
};

struct SanctumEvent
{
    bool Ring=false, Wave=false, Reflected=false, Evaded=false;
    bool SealHit=false, Blocked=false, WindowOpened=false, CycleEnd=false;
    bool QUsed=false, GUsed=false, MissingQ=false, MissingG=false, Wait=false;
    bool PhaseChanged=false, Resumed=false, Victory=false, Failure=false;
    bool Commit=false, Returned=false; // Persist only on Commit, before the film.
    int Healed=0, Damage=0, WetDamage=0, MistDamage=0;
};

struct Sanctum
{
    static constexpr int Wedge=1, Pillar=2;
    static constexpr double Reach=460;
    SanctumState State=SanctumState::Outside;
    int Available=0, Outcome=-1; // -1 unresolved, 0 is a valid direct victory.
    int Mist=1000, Limit=1000, Phase=1, Cycle=0, Missed=0;
    unsigned Attempt=0;
    bool Clean=false, Broken=false, ReplayOnly=false;
    double Time=0, Transition=0, Window=0, Wet=0, EndingTime=0;

    bool Fighting() const { return State==SanctumState::Combat; }
    bool Won() const { return Outcome>=0; }
    bool Open() const { return Fighting() && (Broken || Window>0); }
    int UsedMask() const { return (Clean ? Wedge : 0) | (Broken ? Pillar : 0); }
    double Period() const { return Phase==1 ? 14 : 12; }
    // 0 means both side platforms stay dry. In phase 2 the surviving side is
    // telegraphed throughout the retreat and swaps once per completed cycle.
    int SafeSide() const { return Phase==1 ? 0 : Cycle%2==0 ? -1 : 1; }
    double WaterHeight(int Side) const
    {
        if (!Fighting() || Time<=6) return -10;
        const double Peak=High(Side);
        if (Time<8) return -10+(Peak+10)*(Time-6)/2;
        if (Time<=10) return Peak;
        return Peak-(Peak+10)*(Time-10)/(Period()-10);
    }
    double SpeedScale() const { return Fighting() && !Clean && Submerged ? .5 : 1; }

    SanctumCue Cue() const
    {
        switch (State)
        {
        case SanctumState::Outside: return SanctumCue::None;
        case SanctumState::Confirm: return SanctumCue::Confirm;
        case SanctumState::Change: return SanctumCue::Change;
        case SanctumState::Defeat: return SanctumCue::Retry;
        case SanctumState::Finale: return SanctumCue::Ending;
        case SanctumState::Cleared: return SanctumCue::Return;
        case SanctumState::Combat: break;
        }
        if (Time<2) return SanctumCue::Ring;
        if (Time<6) return Open() ? SanctumCue::LotusOpen : SanctumCue::LotusClosed;
        if (Time<8) return SanctumCue::Rise;
        return Time<10 ? SanctumCue::Crest : SanctumCue::Falling;
    }
    SanctumShot Shot() const
    {
        if (State!=SanctumState::Finale) return SanctumShot::None;
        if (EndingTime<3) return SanctumShot::Lotus;
        if (EndingTime<5) return Outcome&Pillar ? SanctumShot::EmptyLock : SanctumShot::Beam;
        if (EndingTime<7) return Outcome&Wedge ? SanctumShot::Bronze : SanctumShot::Pier;
        return SanctumShot::Bridge;
    }

    bool Prepare(const PondProgress& P)
    {
        if (!Routes(P).MainGate || Won() || ReplayOnly ||
            (State!=SanctumState::Outside && State!=SanctumState::Confirm)) return false;
        Available=(P.HasWedge ? Wedge : 0) | (P.PillarReady ? Pillar : 0);
        State=SanctumState::Confirm;
        return true;
    }
    bool Begin(Resonance& Spirit)
    {
        if (State!=SanctumState::Confirm) return false;
        ClearAttempt();
        ++Attempt;
        State=SanctumState::Combat;
        Spirit={};
        return true;
    }
    bool Retry(Resonance& Spirit)
    {
        if (State!=SanctumState::Defeat) return false;
        State=SanctumState::Confirm;
        return Begin(Spirit);
    }
    // Confirmation UI is external. Calling this cancels the local attempt.
    bool Retreat(Resonance& Spirit)
    {
        if (Won() || State==SanctumState::Outside || State==SanctumState::Change) return false;
        if (State!=SanctumState::Confirm) Spirit={};
        ClearAttempt();
        State=SanctumState::Outside;
        return true;
    }
    // Restoring a stable ending bypasses the film; do not infer actual tool use
    // from the player's inventory. Older records can omit the original loadout.
    bool RestoreEnding(int Used,int Prepared=-1)
    {
        if (State!=SanctumState::Outside || ReplayOnly || Used<0 || Used>3) return false;
        if (Prepared==-1) Prepared=Used;
        if (Prepared<0 || Prepared>3 || (Used&Prepared)!=Used) return false;
        *this=Sanctum{};
        Available=Prepared;
        Clean=(Used&Wedge)!=0;
        Broken=(Used&Pillar)!=0;
        Outcome=Used;
        Mist=Limit=0;
        EndingTime=12;
        State=SanctumState::Cleared;
        return true;
    }
    // Start the copy with a separate Resonance. Its victory cannot overwrite
    // the first ending, even if additional side quests have since been cleared.
    bool Replay(Sanctum& Copy) const
    {
        if (&Copy==this || State!=SanctumState::Cleared || ReplayOnly ||
            Copy.State!=SanctumState::Outside) return false;
        Copy=Sanctum{};
        Copy.State=SanctumState::Confirm;
        Copy.Available=Available;
        Copy.ReplayOnly=true;
        return true;
    }

    // The owner advances Spirit.Step once per active frame. Seal is its single
    // impact edge, not a held button. Q/G are edges sampled in the same frame.
    SanctumEvent Step(double Dt,const SanctumInput& I,Resonance& Spirit)
    {
        SanctumEvent E;
        if (I.Paused || Dt<0 || !std::isfinite(Dt) || (I.Frame && I.Frame<=LastFrame)) return E;
        if (I.Frame) LastFrame=I.Frame;
        if (State==SanctumState::Finale)
        {
            EndingTime=I.Skip ? 12 : std::min(12.,EndingTime+Dt);
            if (EndingTime>=12-Epsilon)
            {
                State=SanctumState::Cleared;
                EndingTime=12;
                E.Returned=true;
            }
            return E;
        }
        if (State==SanctumState::Change)
        {
            E.Wait=I.Q || I.G;
            Transition=I.Skip ? 0 : std::max(0.,Transition-Dt);
            if (Transition<=Epsilon)
            {
                Transition=0;
                State=SanctumState::Combat;
                E.Resumed=true;
            }
            return E;
        }
        if (!Fighting()) return E;
        if (Spirit.Life<=0) { Fail(E); return E; }

        if (I.Q && !(Available&Wedge)) E.MissingQ=true;
        if (I.G && !(Available&Pillar)) E.MissingG=true;
        if (I.Q && (Available&Wedge) && !Clean)
        {
            E.QUsed=Clean=true;
            Wet=0;
            Submerged=false;
        }
        if (I.G && (Available&Pillar) && !Broken)
        {
            E.GUsed=Broken=true;
            DrainMist(500,E);
            Limit=Mist;
            if (CheckThreshold(E,Spirit)) return E;
        }

        // Split hitches at exact cycle events and full wet seconds. Inputs
        // describe one sampled pose; the seal contact belongs to the last slice.
        do
        {
            const double Start=Time;
            const double Stop=NextBoundary(I);
            const double Slice=std::min(Dt,Stop-Start);
            Time=Start+Slice;
            if (Stop-Time<=Epsilon) Time=Stop;
            Dt=std::max(0.,Dt-Slice);
            if (Dt<=Epsilon) Dt=0;
            const bool Ring=Start<2 && Time>=2;
            const bool Wave=Start<8 && Time>=8;
            const bool End=Time>=Period();
            Window=std::max(0.,Window-(Time-Start));
            if (Window<Epsilon) Window=0;
            const bool Contact=Ring && InReach(I);
            const bool Crest=Wave && I.Height<High(I.Side);
            const bool WetTick=WaterClock(I,Start);

            // Resolve the pulse on a copy so lethal incoming damage remains
            // provisional until the player's seal and any phase change settle.
            Resonance After=Spirit;
            WaveResult Result=WaveResult::Miss;
            if (Contact || Crest)
            {
                Bell Proxy;
                Result=After.Wave(Proxy,true,Crest ? 30 : 20,Contact);
            }
            if (Ring)
            {
                E.Ring=true;
                if (Result==WaveResult::Reflected)
                {
                    Spirit=After;
                    E.Reflected=true;
                    DrainMist(50,E);
                    if (!Broken) Expose(E);
                }
                else if (!Broken && ++Missed==2) Expose(E);
            }
            if (!Dt && I.Seal && I.Visible && InReach(I))
            {
                if (Open()) { DrainMist(25,E); E.SealHit=true; }
                else E.Blocked=true;
            }
            if (CheckThreshold(E,Spirit)) return E;

            if (Wave) E.Wave=true;
            if (Result==WaveResult::Evaded) E.Evaded=true;
            if (Result==WaveResult::Hurt)
            {
                E.Damage+=Spirit.Life-After.Life;
                Spirit=After;
            }
            if (WetTick)
            {
                const int Loss=std::min(3,Spirit.Life);
                Spirit.Life-=Loss;
                E.WetDamage+=Loss;
                E.Damage+=Loss;
            }
            if (!Spirit.Life) { Fail(E); return E; }
            if (End)
            {
                E.CycleEnd=true;
                const int Gain=Clean ? 0 : std::max(0,std::min(15,Limit-Mist));
                E.Healed+=Gain;
                Mist+=Gain;
                Time=Wet=0;
                Submerged=false;
                ++Cycle;
            }
        } while (Dt>0);
        return E;
    }

private:
    static constexpr double Epsilon=.000002;
    bool Submerged=false;
    std::uint64_t LastFrame=0;

    void ClearAttempt()
    {
        const unsigned Number=Attempt;
        const int Snapshot=Available;
        const bool Practice=ReplayOnly;
        *this=Sanctum{};
        Attempt=Number;
        Available=Snapshot;
        ReplayOnly=Practice;
    }
    static bool InReach(const SanctumInput& I) { return I.Distance>=0 && I.Distance<=Reach; }
    double High(int Side) const
    {
        return Phase==2 && Side!=0 && Side!=SafeSide() ? 110. : 60.;
    }
    // Invert the linear tide segments to count only the time a step is covered.
    double Fraction(const SanctumInput& I) const
    {
        return std::clamp((I.Height+10)/(High(I.Side)+10),0.,1.);
    }
    double NextBoundary(const SanctumInput& I) const
    {
        double Stop=Time<2 ? 2 : Time<6 ? 6 : Time<8 ? 8 : Time<10 ? 10 : Period();
        if (Clean || I.Height>=High(I.Side)) return Stop;
        const double F=Fraction(I);
        const double Enter=6+2*F;
        const double Exit=Period()-(Period()-10)*F;
        if (Time<Enter) Stop=std::min(Stop,Enter);
        else if (Time<Exit) Stop=std::min({Stop,Exit,Time+1-Wet});
        return Stop;
    }
    bool WaterClock(const SanctumInput& I,double Start)
    {
        const double F=Fraction(I);
        const double Enter=6+2*F, Exit=Period()-(Period()-10)*F;
        if (Clean || I.Height>=High(I.Side) || Start<Enter || Start>=Exit)
            Wet=0;
        else
            Wet+=Time-Start;
        const bool Tick=Wet>=1-Epsilon;
        Submerged=!Clean && Time>Enter && Time<Exit && I.Height<High(I.Side);
        if (Tick || !Submerged) Wet=0;
        return Tick;
    }
    void DrainMist(int Amount,SanctumEvent& E)
    {
        const int Loss=std::min(Amount,Mist);
        E.MistDamage+=Loss;
        Mist-=Loss;
    }
    void Expose(SanctumEvent& E)
    {
        Window=4;
        Missed=0;
        E.WindowOpened=true;
    }
    void Fail(SanctumEvent& E)
    {
        State=SanctumState::Defeat;
        Wet=Window=0;
        Submerged=false;
        E.Failure=true;
    }
    bool CheckThreshold(SanctumEvent& E,Resonance& Spirit)
    {
        if (Mist && (Phase!=1 || Mist>500)) return false;
        Window=Time=Wet=0;
        Missed=0;
        Submerged=false;
        E.WindowOpened=false;
        Spirit.Motion=MoveKind::Idle;
        Spirit.Aim=-1;
        Spirit.Recoil=0;
        if (!Mist)
        {
            State=SanctumState::Finale;
            Outcome=UsedMask();
            E.Victory=true;
            E.Commit=!ReplayOnly;
        }
        else
        {
            State=SanctumState::Change;
            Phase=2;
            Cycle=0;
            Transition=2;
            Limit=std::min(500,Limit);
            E.PhaseChanged=true;
        }
        return true;
    }
};
}
