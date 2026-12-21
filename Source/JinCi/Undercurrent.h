#pragma once
#include <algorithm>
#include <array>
#include <cmath>

// Floor-local centimetres, seconds, +Z up. The game owns player health,
// line-of-sight traces, walkable surfaces and the launch/landing checks.
// An inactive floor never contributes noise, moves or resolves old warnings.
namespace JinCi
{
struct UnderInput
{
    int Floor=0;
    float X=0, Y=0, Z=0; // feet
    bool Moving=false, Quiet=false, Grounded=true, Water=false;
    bool Holding=false, Interrupted=false, Strong=false, Visible=true;
};

// Match the top of the 12 cm flood mesh. The capsule rests slightly above
// the floor and may still overlap the flood in XY while standing on the bank.
inline float GalleryHeight(float Flow) { return 12.f-35.f*Flow; }
inline bool InGalleryWater(const UnderInput& I,float Flow)
{
    const float Height=GalleryHeight(Flow);
    return Height>0 && I.Z<Height && std::abs(I.X)<800 && std::abs(I.Y)<800 &&
           !(std::abs(I.X)<172 && I.Y>260 && I.Y<750);
}

struct UnderHit
{
    int Source=-1, Damage=0;
    bool Echo=false, Chime=false, GalleryStep=false;
    int Pump=0; // One-shot start of a three-second drain.
};

enum class UnderMode { Patrol, Investigate, Alerted, Warning, Recover, Search, Return, Cleared };

struct UnderFoe
{
    float X=0, Y=0, Yaw=0;
    int Mist=0;
    float Warning=0, Duration=0, AimX=0, AimY=0, Radius=0, Alert=0, Recover=0;
    bool Fan=false;
    UnderMode Mode=UnderMode::Patrol;
    float LastX=0, LastY=0, Since=10, Dwell=0, Cooldown=0;
    bool Away=false;
};

struct Undercurrent
{
    static constexpr float AimLock=.3f, HallRecovery=2.f;
    // B1 shades, B2 shades, B2 chime, B3 newt.
    std::array<UnderFoe,6> Foes{};
    int Level=0;
    float Drain=0, Hold=0;

    Undercurrent()
    {
        for (int Id=0; Id<6; ++Id)
            Spawn(Id, Id<4 ? 75 : Id==4 ? 1 : 300);
    }

    bool Won() const { return Foes[5].Mist==0; }
    bool Open() const
    {
        return Level==2 && !Won() && Foes[5].Recover>0 && Foes[5].Warning<=0;
    }
    float Height() const
    {
        constexpr float Surface[]={240,110,-30};
        if (Drain<=0 || Level>=2) return Surface[Level];
        const float T=1-Drain/3;
        return Surface[Level]+(Surface[Level+1]-Surface[Level])*T*T*(3-2*T);
    }
    int NearPump(const UnderInput& I) const
    {
        if (I.Floor!=3 || !I.Grounded || Won() || Level>=2 || Drain>0) return 0;
        const float X=Level==0 ? 1240 : -1240, Z=Level==0 ? 270 : 150;
        return D2(I.X-X,I.Y-680)<=205*205 && std::abs(I.Z-Z)<=85 ? Level+1 : 0;
    }
    // Only the two B2 shades strike a point in this flood. Their target
    // can move while they listen. Report the earliest threat at the player.
    int GalleryThreat(const UnderInput& I) const
    {
        if (Floor!=2 || I.Floor!=2 || std::abs(I.Z)>145) return -1;
        int First=-1;
        for (int Id=2;Id<=3;++Id)
        {
            const auto& F=Foes[Id];
            if (F.Mist && F.Warning>0 && Contains(F,I) &&
                (First<0 || F.Warning<Foes[First].Warning)) First=Id;
        }
        return First;
    }
    struct Surge { float X=0,Y=0,Time=0,Radius=0; };
    Surge GallerySurge(int Id,float Flow) const
    {
        if (Floor!=2 || Id<2 || Id>3 || !Here(Id)) return {};
        const auto& F=Foes[Id];
        if (F.Warning<=0 && (F.Mode!=UnderMode::Recover || F.Recover<=HallRecovery-.88f)) return {};
        UnderInput At;
        At.X=F.AimX;
        At.Y=F.AimY;
        if (!InGalleryWater(At,Flow)) return {};
        return {At.X,At.Y,F.Warning>0 ? -F.Warning : HallRecovery-F.Recover,F.Radius};
    }
    // Id 4 only admits a plunge. Id 5 must be prone, including the frame
    // on which the low-water wave is reflected.
    bool Clean(int Id,int Amount)
    {
        if (!Here(Id) || Amount<=0 || Id==4 || (Id==5 && !Open())) return false;
        auto& F=Foes[Id];
        F.Mist=std::max(0,F.Mist-Amount);
        if (!F.Mist) Clear(F);
        else if (Id<4) Notice(F,PlayerX,PlayerY,100,100);
        return true;
    }
    bool Air(int Id)
    {
        if (!Here(Id) || (Id!=4 && !(Id==5 && Open()))) return false;
        Clear(Foes[Id]);
        return true;
    }
    void ResetBoss()
    {
        if (Won()) return;
        Footstep=0;
        Spawn(5,300);
        Level=0;
        Hold=Drain=HearClock=0;
        Sound={};
        Pending={};
    }

    UnderHit Step(float Dt,const UnderInput& I)
    {
        UnderHit Result;
        if (Floor!=I.Floor)
        {
            for (int Id=0; Id<5; ++Id)
                if (Here(Id)) Spawn(Id,Foes[Id].Mist);
            if (Floor==3) ResetBoss();
            Floor=I.Floor;
            Perception=Footstep=0;
        }
        PlayerX=I.X;
        PlayerY=I.Y;
        if (Floor<1 || Floor>3 || !(Dt>0) || !std::isfinite(Dt)) return Result;
        // Short slices keep contacts and the 10 Hz perception clock independent
        // of render rate. The caller has a single damage slot per game frame.
        bool Pulse=I.Strong;
        while (Dt>0)
        {
            const float Slice=std::min(Dt,1.f/30);
            Dt-=Slice;
            Down(Footstep,Slice);
            const bool StepNoise=I.Moving && I.Grounded && !Footstep;
            if (StepNoise) Footstep=.4f;
            if (StepNoise && Floor==2 && I.Water) Result.GalleryStep=true;
            if (Floor==3) Pool(Slice,I,StepNoise,Pulse,Result);
            else Hall(Slice,I,StepNoise,Pulse,Result);
            Pulse=false;
        }
        return Result;
    }

private:
    struct Cue { int Priority=0; float X=0, Y=0, Age=0; };
    Cue Sound{};
    std::array<Cue,2> Pending{};
    float PlayerX=0, PlayerY=0, Perception=0, Footstep=0, HearClock=0;
    int Floor=0;
    static float D2(float X,float Y) { return X*X+Y*Y; }
    static void Down(float& Value,float Dt)
    {
        Value-=Dt;
        if (Value<.00005f) Value=0;
    }
    static void Turn(UnderFoe& F,float X,float Y)
    {
        if (D2(X-F.X,Y-F.Y)>.01f)
            F.Yaw=std::atan2(Y-F.Y,X-F.X)*57.29577951f;
    }
    static bool Move(UnderFoe& F,float X,float Y,float Delta)
    {
        Turn(F,X,Y);
        const float Dist=std::sqrt(D2(X-F.X,Y-F.Y));
        if (Dist<=Delta) { F.X=X; F.Y=Y; return true; }
        F.X+=(X-F.X)*(Delta/Dist);
        F.Y+=(Y-F.Y)*(Delta/Dist);
        return false;
    }
    static float HomeX(int Id)
    {
        constexpr float X[]={-510,510,-650,550,0,0};
        return X[Id];
    }
    static float HomeY(int Id)
    {
        constexpr float Y[]={-510,510,-250,350,0,-650};
        return Y[Id];
    }
    void Spawn(int Id,int Mist)
    {
        auto& F=Foes[Id];
        F={};
        F.X=HomeX(Id);
        F.Y=HomeY(Id);
        F.Yaw=Id==4 ? 90 : (Id%2 ? -90 : 90);
        F.Mist=Mist;
        F.Dwell=1.5f;
        if (Id==5) F.Recover=4.4f;
    }
    bool Here(int Id) const
    {
        return Id>=0 && Id<6 && Floor==(Id<2 ? 1 : Id<5 ? 2 : 3) && Foes[Id].Mist>0;
    }
    static void Clear(UnderFoe& F)
    {
        F.Mist=0;
        F.Mode=UnderMode::Cleared;
        F.Recover=F.Warning=F.Alert=0;
    }
    static void Notice(UnderFoe& F,float X,float Y,float Amount,float Cap)
    {
        F.Alert=std::max(F.Alert,std::min(Cap,F.Alert+Amount));
        F.LastX=X;
        F.LastY=Y;
        F.Since=F.Dwell=0;
    }
    static void Mark(UnderFoe& F,float Duration,float Radius,float X,float Y,bool Fan=false)
    {
        F.Mode=UnderMode::Warning;
        F.Warning=F.Duration=Duration;
        F.Radius=Radius;
        F.AimX=X;
        F.AimY=Y;
        F.Fan=Fan;
        Turn(F,X,Y);
    }
    static bool Contains(const UnderFoe& F,const UnderInput& I)
    {
        if (!F.Fan) return D2(I.X-F.AimX,I.Y-F.AimY)<=F.Radius*F.Radius;
        // Fan reaches the heard location, with a rounded 240 cm wide crest.
        const float X=F.AimX-F.X, Y=F.AimY-F.Y;
        const float N=std::max(1.f,D2(X,Y));
        const float T=std::clamp(((I.X-F.X)*X+(I.Y-F.Y)*Y)/N,0.f,1.f);
        return D2(I.X-F.X-T*X,I.Y-F.Y-T*Y)<=D2(F.Radius*T,0);
    }
    static bool LooksAt(const UnderFoe& F,const UnderInput& I)
    {
        const float X=I.X-F.X,Y=I.Y-F.Y,Length2=D2(X,Y);
        const float Angle=F.Yaw*.01745329252f;
        const float Dot=X*std::cos(Angle)+Y*std::sin(Angle);
        return I.Visible && Length2<=650*650 && Dot>=0 && Dot*Dot>=.5f*Length2;
    }
    bool Slot(int Id,float Duration) const
    {
        int Count=0;
        for (int J=0; J<5; ++J)
        {
            if (J==Id || !Here(J) || Foes[J].Warning<=0) continue;
            if (std::abs(Foes[J].Warning-Duration)<.79999f) return false;
            ++Count;
        }
        return Count<2;
    }
    static void Drift(UnderFoe& F,int Id,float Dt)
    {
        const bool BellGhost=Id==4;
        const float HX=HomeX(Id), HY=HomeY(Id);
        if (F.Since<2.5f)
        {
            F.Mode=F.Alert>=100 ? UnderMode::Alerted : UnderMode::Investigate;
            // Each shade is confined to its own stretch of water. Dry pillars,
            // the arch and the side path never become pursuit destinations.
            if (!BellGhost)
            {
                const float XReach=Id<2 ? 110.f : 145.f;
                const float YReach=Id<2 ? 110.f : 435.f;
                Move(F,HX+std::clamp(F.LastX-HX,-XReach,XReach),
                    HY+std::clamp(F.LastY-HY,-YReach,YReach),125*Dt);
            }
            Turn(F,F.LastX,F.LastY);
            return;
        }
        if (F.Since<5.5f) { F.Mode=UnderMode::Search; return; }
        if (F.Mode!=UnderMode::Patrol)
        {
            F.Mode=UnderMode::Return;
            if (Move(F,HX,HY,105*Dt))
            {
                F.Mode=UnderMode::Patrol;
                F.Dwell=1.5f;
                F.Away=false;
                if (BellGhost) F.Yaw=90;
            }
            return;
        }
        Down(F.Dwell,Dt);
        if (F.Dwell>0) return;
        const float X=BellGhost ? (F.Away ? 70.f : -70.f) : HX;
        const float Y=HY+(F.Away ? 0.f : (Id%2 ? -1.f : 1.f)*(Id<2 ? 110.f : 500.f));
        if (Move(F,X,BellGhost ? HY : Y,70*Dt))
        {
            F.Dwell=1.5f;
            F.Away=!F.Away;
        }
        if (BellGhost) F.Yaw=90;
    }
    void Hall(float Dt,const UnderInput& I,bool StepNoise,bool Pulse,UnderHit& Hit)
    {
        Perception+=Dt;
        const bool Sample=Perception>=.099999f;
        if (Sample) Perception=std::max(0.f,Perception-.1f);
        for (int Id=0; Id<5; ++Id)
        {
            if (!Here(Id)) continue;
            auto& F=Foes[Id];
            const bool Chime=Id==4;
            F.Since+=Dt;
            Down(F.Recover,Dt);
            Down(F.Cooldown,Dt);
            if (F.Since>1) Down(F.Alert,25*Dt);

            // Pulse is a one-shot event. On landing it replaces the weaker
            // footstep, rather than adding a second acoustic sample.
            const float Range=Pulse ? (I.Water ? 850 : 500) :
                I.Water ? (I.Quiet ? 280 : 850) : (I.Quiet ? 80 : 280);
            const float Distance2=D2(I.X-F.X,I.Y-F.Y);
            if ((Pulse || (StepNoise && (I.Water || Chime))) && Distance2<=Range*Range)
                Notice(F,I.X,I.Y,Pulse ? 70 : 35,(!Chime && I.Water) ? 100 : 90);
            if (Chime && Sample && LooksAt(F,I))
                Notice(F,I.X,I.Y,I.Quiet ? 4 : 8,100);

            if (F.Warning>0)
            {
                if (F.Warning>AimLock && F.Since<.11f)
                {
                    F.AimX=F.LastX;
                    F.AimY=F.LastY;
                }
                Down(F.Warning,Dt);
                if (F.Warning>0) continue;
                F.Mode=UnderMode::Recover;
                F.Recover=HallRecovery;
                if (Chime)
                {
                    F.Cooldown=12;
                    Hit.Chime=true;
                    if (Hit.Source<0) Hit.Source=4;
                    for (int J=2; J<=3; ++J)
                    {
                        auto& Other=Foes[J];
                        if (Here(J) && D2(F.X-Other.X,F.Y-Other.Y)<=1200*1200)
                            Notice(Other,F.AimX,F.AimY,100,100);
                    }
                }
                else if (Contains(F,I) && std::abs(I.Z)<=145 && !Hit.Damage)
                {
                    Hit.Source=Id;
                    Hit.Damage=15;
                    Hit.Echo=true;
                }
                continue;
            }
            if (F.Recover>0) continue;
            const float Duration=Chime ? 2.f : 1.1f;
            const bool InRange=Chime ? LooksAt(F,I) :
                D2(F.LastX-F.X,F.LastY-F.Y)<=700*700;
            if (F.Alert>=100 && F.Since<2.5f && !F.Cooldown && InRange && Slot(Id,Duration))
                Mark(F,Duration,Chime ? 1200.f : 170.f,F.LastX,F.LastY);
            else Drift(F,Id,Dt);
        }
    }
    void Hear(float Dt,const UnderInput& I,bool StepNoise,bool Pulse)
    {
        // Only the loudest fresh cue survives each half-second listening
        // interval. The machine outlet is separate from the interaction point.
        Sound.Age+=Dt;
        for (auto& C : Pending) C.Age+=Dt;
        if (Sound.Age>2) Sound={};
        if (I.Water && (Pulse || StepNoise))
        {
            const int Priority=Pulse ? 2 : 1;
            Pending[Priority-1]={Priority,I.X,I.Y,0};
        }
        HearClock+=Dt;
        if (HearClock>=.499999f)
        {
            HearClock=std::max(0.f,HearClock-.5f);
            Sound={};
            for (const auto& C : Pending)
                if (C.Priority && C.Age<=2) Sound=C;
        }
        if (Drain>0) Sound={3,Level==0 ? 880.f : -880.f,290,0};
    }
    static void Swim(UnderFoe& F,float Dt,const Cue& Noise)
    {
        if (Noise.Priority)
        {
            F.Mode=UnderMode::Investigate;
            F.Alert=100;
            F.LastX=Noise.X;
            F.LastY=Noise.Y;
            Move(F,std::clamp(Noise.X,-880.f,880.f),std::clamp(Noise.Y,-850.f,330.f),235*Dt);
            Turn(F,Noise.X,Noise.Y);
        }
        else
        {
            F.Alert=0;
            F.Mode=UnderMode::Patrol;
            if (Move(F,F.Away ? 840.f : -840.f,-650,175*Dt)) F.Away=!F.Away;
        }
    }
    void Pool(float Dt,const UnderInput& I,bool StepNoise,bool Pulse,UnderHit& Hit)
    {
        auto& F=Foes[5];
        if (Won()) return;
        if (Level<2) Hear(Dt,I,StepNoise,Pulse);
        if (F.Warning>0)
        {
            Down(F.Warning,Dt);
            if (F.Warning==0)
            {
                if (Contains(F,I) && I.Z<=Height()+155 && !Hit.Damage)
                {
                    Hit.Source=5;
                    Hit.Damage=20;
                    Hit.Echo=Level!=0;
                }
                F.Mode=UnderMode::Recover;
                F.Recover=Level==0 ? 4.4f : Level==1 ? 3.6f : 4.5f;
            }
        }
        else
        {
            Down(F.Recover,Dt);
            if (Level==2)
            {
                if (!F.Recover) Mark(F,1.5f,350,0,0);
            }
            else if (!Drain && !F.Recover && Sound.Priority)
                Mark(F,Level==0 ? 1.6f : 1.4f,Level==0 ? 120.f : 220.f,
                    Sound.X,Sound.Y,Level==0);
            else Swim(F,Dt,Sound);
        }

        if (Drain>0)
        {
            Down(Drain,Dt);
            if (Drain>0) return;
            ++Level;
            Sound={};
            Pending={};
            HearClock=0;
            if (Level==1) F.Recover=3.6f;
            else
            {
                F.X=F.Y=F.Recover=0;
                F.Yaw=90;
                F.Alert=100;
                Mark(F,1.5f,350,0,0);
            }
            return;
        }
        const int Pump=NearPump(I);
        if (!Pump || !I.Holding || I.Interrupted || Hit.Damage)
        {
            Hold=0;
            return;
        }
        Hold+=Dt;
        if (Hold>=.99999f)
        {
            Hold=0;
            Hit.Pump=Pump;
            Drain=3;
            // Machinery calls the creature to the outlet, outside the safe dais.
            if (F.Warning<=0)
                Mark(F,Level==0 ? 1.6f : 1.4f,Level==0 ? 120.f : 220.f,
                    Level==0 ? 880.f : -880.f,290,Level==0);
        }
    }
};
}
