#pragma once
#include <array>
#include <algorithm>

// The court and the headless boundary tests share this deterministic clock.
// Distances in cm. Windows use [start,end) and cost is paid on entry.
namespace JinCi
{
enum class MoveKind { Idle, Dodge, Echo, Seal, Drink };
enum class WaveResult { Miss, Evaded, Reflected, Hurt, Protected };
struct Bell
{
    int Mist = 100;
    float Warning = 0;
    float Recover = 0;
    bool Cleared() const { return Mist == 0; }
    void Clean(int Amount)
    {
        Mist = std::max(0, Mist - Amount);
        if (Cleared()) Warning = Recover = 0;
    }
    void ResetEncounter() { if (!Cleared()) *this = {}; }
};

// Ignore any ringing circle that cannot affect this player, even if it
// will sound first. Stable order if both timers are exactly equal.
inline int FirstThreat(const Bell (&Bells)[2],int InReach)
{
    int First=-1;
    for (int I=0;I<2;++I)
        if ((InReach&(1<<I)) && !Bells[I].Cleared() && Bells[I].Warning>0 &&
            (First<0 || Bells[I].Warning<Bells[First].Warning)) First=I;
    return First;
}

struct Resonance
{
    int Life = 100;
    float Breath = 100;
    int Drinks = 2;
    MoveKind Motion = MoveKind::Idle;
    int Aim = -1;
    float Age = 0;
    float Delay = 0;
    float Invulnerable = 0;
    float Recoil = 0;
    // Capture accessibility settings at action start. Pausing to change
    // them cannot extend an echo which is already in flight.
    static constexpr float EchoWindow(bool Extended) { return Extended ? .35f : .20f; }
    float ActiveWindow = EchoWindow(false);
    bool SpentEcho = false;
    bool Ready() const { return Motion == MoveKind::Idle && Recoil <= 0 && Life > 0; }
    static float Duration(MoveKind K)
    {
        switch(K)
        {
        case MoveKind::Dodge: return .36f;
        case MoveKind::Echo: return .50f;
        case MoveKind::Seal: return .42f;
        case MoveKind::Drink: return .8f;
        default: return 0;
        }
    }
    float Phase(MoveKind K) const { return K == Motion && K != MoveKind::Idle ? Age / Duration(K) : -1.f; }
    bool Start(MoveKind K, int Target = -1, bool ExtendedEcho = false)
    {
        if (!Ready() || K == MoveKind::Idle) return false;
        if (K == MoveKind::Drink && (Drinks == 0 || Life == 100)) return false;
        const float Cost = K == MoveKind::Dodge ? 25 : K == MoveKind::Echo ? 15 : K == MoveKind::Seal ? 12 : 0;
        if (Breath < Cost) return false;
        Breath -= Cost;
        if (Cost > 0) Delay = .75f;
        Motion = K;
        Age = 0;
        Aim = Target;
        ActiveWindow = EchoWindow(ExtendedEcho);
        SpentEcho = false;
        return true;
    }
    // The caller rechecks line of sight and range if the seal reaches its impact frame.
    bool Step(float Dt)
    {
        Invulnerable = std::max(0.f, Invulnerable-Dt);
        Recoil = std::max(0.f, Recoil-Dt);
        Breath = std::min(100.f, Breath + 25*std::max(0.f, Dt-Delay));
        Delay = std::max(0.f, Delay-Dt);
        if (Motion == MoveKind::Idle) return false;
        const bool Impact = Motion == MoveKind::Seal && Age < .14f && Age + Dt >= .14f;
        Age += Dt;
        if (Age >= Duration(Motion))
        {
            if (Motion == MoveKind::Drink) { --Drinks; Life = std::min(100, Life+35); }
            Motion = MoveKind::Idle;
        }
        return Impact;
    }
    WaveResult Wave(Bell& Source, bool Inside, int Damage=20, bool Echoable=true)
    {
        if (!Inside || Source.Cleared()) return WaveResult::Miss;
        if (Motion == MoveKind::Dodge && Age < .22f) return WaveResult::Evaded;
        if (Echoable && Motion == MoveKind::Echo && Age < ActiveWindow && !SpentEcho)
        {
            SpentEcho = true;
            Source.Clean(50);
            Breath = std::min(100.f, Breath + 20);
            Invulnerable = std::max(Invulnerable, .20f);
            return WaveResult::Reflected;
        }
        if (Invulnerable > 0) return WaveResult::Protected;
        Life = std::max(0, Life - Damage);
        Invulnerable = .60f;
        Recoil = .24f;
        Motion = MoveKind::Idle;
        return WaveResult::Hurt;
    }
};

struct Shrine
{
    // Indices E,S,W,N. Faces from north clockwise.
    std::array<int,4> Faces{3,0,1,2};
    int Large = 0, Small = 0;
    bool Aligned() const { return Faces[0]==0 && Faces[1]==2 && Faces[2]==3 && Faces[3]==1; }
    bool Solved() const { return Aligned() && Large==4 && Small==3; }
    bool CanResetHeads() const
    {
        return !Aligned() && !Large && !Small && Faces!=Shrine{}.Faces;
    }
    bool ResetHeads()
    {
        if (!CanResetHeads()) return false;
        Faces=Shrine{}.Faces;
        return true;
    }
    bool Turn(int Index)
    {
        if (Aligned() || Index<0 || Index>=4) return false;
        Faces[Index]=(Faces[Index]+1)%4;
        return true;
    }
    bool Pour(int Key)
    {
        if (!Aligned() || Solved()) return false;
        const int Diff = Key == 5 ? std::min(Large,3-Small) : -std::min(Small,5-Large);
        const int OldL=Large, OldS=Small;
        switch(Key)
        {
        case 1: Large=5; break;
        case 2: Small=3; break;
        case 3: Large=0; break;
        case 4: Small=0; break;
        case 5: case 6: Large-=Diff; Small+=Diff; break;
        case 0: Large=Small=0; break;
        default: return false;
        }
        return OldL!=Large || OldS!=Small;
    }

    // Find only the first move. Each (large, small) pair enters the queue once.
    int NextPour() const
    {
        if (!Aligned() || Solved() || Large<0 || Large>5 || Small<0 || Small>3) return 0;
        struct Step { int L,S,First; };
        std::array<Step,24> Queue{};
        bool Seen[6][4]{};
        Seen[Large][Small]=true;
        Queue[0]={Large,Small,0};
        int Count=1;
        for (int I=0;I<Count;++I)
        {
            const Step From=Queue[I];
            for (int Key=1;Key<=6;++Key)
            {
                Shrine To=*this;
                To.Large=From.L;
                To.Small=From.S;
                if (!To.Pour(Key) || Seen[To.Large][To.Small]) continue;
                const int First=From.First ? From.First : Key;
                if (To.Solved()) return First;
                Seen[To.Large][To.Small]=true;
                Queue[Count++]={To.Large,To.Small,First};
            }
        }
        return 0;
    }
};

// One clock drives the HUD and the physical bowls while the encounter is paused.
// Store only settled integer amounts in Shrine, including on the winning move.
struct CupStream
{
    int Key=-1, EndLarge=0, EndSmall=0;
    float Time=0, Duration=0;
    bool Leave=false;
    bool Active() const { return Key>=0; }
    bool Start(const Shrine& State,int Action)
    {
        Shrine End=State;
        if (Active() || !End.Pour(Action)) return false;
        Key=Action;
        EndLarge=End.Large;
        EndSmall=End.Small;
        Time=0;
        Leave=false;
        const int A=State.Large-EndLarge,B=State.Small-EndSmall;
        Duration=.24f+.06f*std::max(std::max(A,-A),std::max(B,-B));
        return true;
    }
    float Fraction() const
    {
        if (!Active()) return 0;
        const float T=Time/Duration;
        return T*T*(3.f-2.f*T);
    }
    float Large(const Shrine& State) const { return State.Large+(EndLarge-State.Large)*Fraction(); }
    float Small(const Shrine& State) const { return State.Small+(EndSmall-State.Small)*Fraction(); }
    int Step(float Dt)
    {
        if (!Active() || Dt<=0) return -1;
        Time+=Dt;
        if (Time<Duration) return -1;
        const int Action=Key;
        Key=-1;
        return Action;
    }
};

// Transient UI only. Save games contain the two settled amounts, never a preview.
struct CupGuide
{
    CupStream Stream;
    int Selection=1;
    bool Suggested=false, ResetPending=false;
    void Select(int Key)
    {
        Selection=Key;
        Suggested=ResetPending=false;
    }
    void Hint(const Shrine& State)
    {
        const int Key=State.NextPour();
        if (Key) { Select(Key); Suggested=true; }
    }
    void RequestReset(const Shrine& State)
    {
        Suggested=false;
        ResetPending=(State.Large || State.Small) && !State.Solved();
    }
    int Accept()
    {
        const int Key=ResetPending ? 0 : Selection;
        Select(Key ? Key : 1);
        return Key;
    }
};
}
