#pragma once
#include <algorithm>
#include <array>
#include <cmath>

namespace JinCi
{
// Surface only. Positions are world centimetres at the feet. Bit N of
// VisibleMask means UE has an unobstructed trace to actor N on this frame.
struct GateInput
{
    float X=0, Y=0, Z=0;
    bool Exposed=false, Active=true, Grounded=true, Moving=false, Quiet=false;
    bool Cloak=false, Strong=false, Water=false, Roof=false;
    bool Tile=false; // One authorized E press at the open sluice.
    int VisibleMask=511;
};

struct GateHit
{
    int Source=-1, Damage=0;
    bool Echo=false, Flushed=false, Missed=false;
};

enum class GateMode { Patrol, Investigate, Alerted, Warning, Recover, Search, Return, Cleared };

struct GateFoe
{
    float X=0, Y=0, Z=0, Yaw=0;
    int Mist=0;
    float Alert=0, Warning=0, Duration=0, Recover=0;
    float AimX=0, AimY=0, AimYaw=0, Radius=0;
    bool Fan=false;
    GateMode Mode=GateMode::Patrol;
    float LastX=0, LastY=0, Lost=10, Dwell=1.5f;
    bool Forward=true, Engaged=false;
    int Action=0;
};

struct GateWatch
{
    // Guards (0,1), commander (2), stranded shades (3..8). The mask is
    // independent of the belfry locks, the sluice and all boss encounter flags.
    std::array<GateFoe,9> Foes{};
    float Wake=2, Cooldown=0;

    GateWatch()
    {
        for (int Id=0; Id<9; ++Id) Spawn(Id,Id<2 ? 100 : Id==2 ? 250 : 75);
    }

    int Mask() const
    {
        int Bits=0;
        for (int Id=0; Id<9; ++Id)
            if (!Foes[Id].Mist) Bits|=1<<Id;
        return Bits;
    }
    void Restore(int Bits)
    {
        *this=GateWatch{};
        for (int Id=0; Id<9; ++Id)
            if (Bits&(1<<Id)) Clear(Foes[Id]);
    }
    void Reset() { Restore(Mask()); }

    bool Combat() const
    {
        for (const auto& F:Foes)
            if (F.Engaged || F.Warning || F.Recover) return true;
        return false;
    }

    // Player-to-foe lock / seal test. A cloak changes the enemy's senses
    // only. It never changes the player's range or an outgoing wave.
    bool CanSee(int Id,const GateInput& I,float Range) const
    {
        if (Id<0 || Id>=9 || Range<0 || !Here(Id,I)) return false;
        const auto& F=Foes[Id];
        return (I.VisibleMask&(1<<Id)) && std::abs(I.Z-F.Z)<=120 &&
               Sq(I.X-F.X,I.Y-F.Y)<=Range*Range;
    }
    int NearGuard(const GateInput& I) const
    {
        if (!I.Quiet || !I.Grounded) return -1;
        for (int Id=0; Id<2; ++Id)
        {
            const auto& F=Foes[Id];
            if (!F.Warning && CanSee(Id,I,175) && std::abs(I.Z-F.Z)<=110 &&
                Ahead(F.Yaw,I.X-F.X,I.Y-F.Y)<0) return Id;
        }
        return -1;
    }
    bool Unbind(int Id,const GateInput& I)
    {
        return Id>=0 && Id==NearGuard(I) && Clean(Id,100);
    }

    // Caller validates the seal trace / successful reflection. A partial
    // seal immediately engages the victim even when a footstep was inaudible.
    bool Clean(int Id,int Amount)
    {
        if (Id<0 || Id>=9 || Amount<=0 || !Foes[Id].Mist) return false;
        auto& F=Foes[Id];
        F.Mist=std::max(0,F.Mist-Amount);
        if (!F.Mist) Clear(F);
        else Notice(F,PlayerX,PlayerY,100,100);
        return true;
    }
    bool OnTile() const
    {
        return Foes[2].Mist && Sq(Foes[2].X-3250,Foes[2].Y)<=175*175;
    }

    GateHit Step(float Dt,const GateInput& I)
    {
        GateHit Hit;
        if (!(Dt>0) || !std::isfinite(Dt)) return Hit;
        PlayerX=I.X;
        PlayerY=I.Y;
        if (!I.Exposed) Wake=2;
        else if (!I.Active) Down(Wake,Dt);
        Down(Cooldown,Dt);
        if (!I.Active || !I.Exposed)
        {
            if (Running)
            {
                for (int Id=0; Id<9; ++Id)
                    if (Foes[Id].Mist) Spawn(Id,Foes[Id].Mist);
                Footstep=Perception=0;
                Running=false;
            }
            return Hit;
        }
        Running=true;
        if (I.Tile && !Cooldown && Foes[2].Mist)
        {
            if (OnTile())
            {
                Clear(Foes[2]);
                Hit.Flushed=true;
            }
            else
            {
                Hit.Missed=true;
                Cooldown=6;
            }
        }
        bool Strong=I.Strong;
        while (Dt>0)
        {
            const float Slice=std::min(Dt,1.f/30);
            Dt-=Slice;
            Down(Wake,Slice);
            Down(Footstep,Slice);
            const bool Foot=I.Moving && I.Grounded && !Footstep;
            if (Foot || Strong) Footstep=.4f;
            Perception+=Slice;
            const bool Sample=Perception>=.09999f;
            if (Sample) Perception-=.1f;
            for (int Id=0; Id<9; ++Id)
            {
                auto& F=Foes[Id];
                if (!F.Mist || (Id>=3 && Wake)) continue;
                if (!Here(Id,I))
                {
                    if (F.Mode!=GateMode::Patrol) Withdraw(F);
                }
                else
                {
                    F.Lost+=Slice;
                    if (Strong || Foot) Listen(F,Id,I,Strong);
                    if (Sample) Observe(F,Id,I);
                }
                Advance(F,Id,I,Slice,Hit);
            }
            // Resolve all previous timers before reserving the next slots.
            for (int Id=0; Id<9; ++Id)
            {
                auto& F=Foes[Id];
                if (!F.Engaged || F.Warning || F.Recover || F.Lost>=2.5f) continue;
                const bool Fan=Id==2 && (F.Action&1);
                const float Radius=Id<2 ? 320 : Id==2 ? (Fan ? 450 : 360) : 170;
                const float Duration=Id<2 ? 1.2f : Id==2 ? (Fan ? 2.f : 1.6f) : 1.1f;
                if (!Slot(Duration)) continue;
                if (Id<3 && (!CanSee(Id,I,Radius) || F.Lost>.11f)) continue;
                if (Id>=3 && Sq(F.LastX-F.X,F.LastY-F.Y)>850*850) continue;
                F.Mode=GateMode::Warning;
                F.Fan=Fan;
                F.Warning=F.Duration=Duration;
                F.Radius=Radius;
                ++F.Action;
                Aim(F,Id);
            }
            Strong=false;
        }
        return Hit;
    }

private:
    float PlayerX=0, PlayerY=0, Footstep=0, Perception=0;
    bool Running=false;
    static float Sq(float X,float Y) { return X*X+Y*Y; }
    static float Ahead(float Yaw,float X,float Y)
    {
        const float R=Yaw*.01745329252f;
        return X*std::cos(R)+Y*std::sin(R);
    }
    static void Down(float& Value,float Dt)
    {
        Value-=Dt;
        if (Value<.00005f) Value=0;
    }
    static void Face(GateFoe& F,float X,float Y)
    {
        if (Sq(X-F.X,Y-F.Y)>.01f)
            F.Yaw=std::atan2(Y-F.Y,X-F.X)*57.29577951f;
    }
    static float FloorZ(float X)
    {
        // Six 50 cm landing treads leading from bridge level to the apron.
        return std::clamp(std::floor((X-3000)/50)*30,0.f,150.f);
    }
    void Spawn(int Id,int Mist)
    {
        constexpr float X[]={950,1900,3250,-2200,-850,2100,-2100,850,2200};
        constexpr float Y[]={120,-120,0,1000,2080,970,-970,-2090,-2030};
        auto& F=Foes[Id];
        F={};
        F.Mist=Mist;
        F.X=F.LastX=X[Id];
        F.Y=F.LastY=Y[Id];
        F.Z=Id<3 ? FloorZ(F.X) : -700;
        F.Forward=Id!=1;
        F.Yaw=(Id==1 || Id==2) ? 180 : 0;
    }
    bool Here(int Id,const GateInput& I) const
    {
        if (!I.Active || !I.Exposed || !Foes[Id].Mist) return false;
        if (Id<3)
            return I.X>=-310 && I.X<=3580 && I.Z>=-120 && I.Z<=350 &&
                   std::abs(I.Y)<=(I.X<3000 ? 360 : 560);
        // The spine and arms separate four shallow basins. No sounds or
        // ground rings propagate through an arm, up to the bridge or into B1.
        const auto& F=Foes[Id];
        return !Wake && I.Z>=-790 && I.Z<=-520 && std::abs(I.X)<3000 &&
               std::abs(I.Y)<3000 && I.X*F.X>0 && I.Y*F.Y>0;
    }
    static void Withdraw(GateFoe& F)
    {
        F.Mode=GateMode::Return;
        F.Alert=F.Warning=F.Recover=0;
        F.Engaged=false;
        F.Lost=10;
    }
    static void Clear(GateFoe& F)
    {
        Withdraw(F);
        F.Mist=0;
        F.Mode=GateMode::Cleared;
    }
    static void Notice(GateFoe& F,float X,float Y,float Gain,float Cap)
    {
        F.Alert=std::max(F.Alert,std::min(Cap,F.Alert+Gain));
        F.LastX=X;
        F.LastY=Y;
        F.Lost=0;
        if (F.Alert>=100) F.Engaged=true;
        if (F.Warning || F.Recover) return;
        if (F.Engaged || F.Alert>=30)
        {
            F.Mode=F.Engaged ? GateMode::Alerted : GateMode::Investigate;
            Face(F,X,Y);
        }
    }
    static void Listen(GateFoe& F,int Id,const GateInput& I,bool Strong)
    {
        if (Id>=3 && !Strong && !I.Water) return;
        float Range=Strong ? (I.Water ? 850 : 500) :
                    I.Water ? (I.Quiet ? 280 : 850) :
                    I.Roof ? (I.Quiet ? 180 : 700) : (I.Quiet ? 80 : 280);
        if (I.Cloak) Range*=.6f;
        if (Sq(F.X-I.X,F.Y-I.Y)<=Range*Range)
            Notice(F,I.X,I.Y,Strong ? 70 : 35,Id>=3 && I.Water ? 100 : 90);
    }
    static void Observe(GateFoe& F,int Id,const GateInput& I)
    {
        if (Id<3 && (I.VisibleMask&(1<<Id)))
        {
            const float X=I.X-F.X, Y=I.Y-F.Y;
            const float Range=(Id<2 ? 850 : 1100)*(I.Cloak ? .7f : 1.f);
            const float CosHalf=Id<2 ? .57357644f : .5f;
            if (Sq(X,Y)<=Range*Range && Ahead(F.Yaw,X,Y)>=CosHalf*std::sqrt(Sq(X,Y)))
                Notice(F,I.X,I.Y,I.Quiet ? 4 : 8,100);
        }
        if (F.Lost>=1) F.Alert=std::max(0.f,F.Alert-2.5f);
    }
    bool Slot(float Duration) const
    {
        int Busy=0;
        for (const auto& F:Foes)
            if (F.Warning && (++Busy>=2 || std::abs(F.Warning-Duration)<.79995f)) return false;
        return true;
    }
    static void Aim(GateFoe& F,int Id)
    {
        F.AimX=Id<3 ? F.X : F.LastX;
        F.AimY=Id<3 ? F.Y : F.LastY;
        Face(F,F.LastX,F.LastY);
        F.AimYaw=F.Yaw;
    }
    static bool Move(GateFoe& F,float X,float Y,float Speed,float Dt)
    {
        Face(F,X,Y);
        const float Distance=std::sqrt(Sq(X-F.X,Y-F.Y));
        const float Step=Speed*Dt;
        if (Distance<=Step)
        {
            F.X=X;
            F.Y=Y;
        }
        else
        {
            F.X+=(X-F.X)*Step/Distance;
            F.Y+=(Y-F.Y)*Step/Distance;
        }
        F.Z=FloorZ(F.X);
        return Distance<=Step;
    }
    static void Patrol(GateFoe& F,int Id,float Dt)
    {
        if (Id>=3) return;
        if (F.Dwell>0)
        {
            Down(F.Dwell,Dt);
            return;
        }
        const float X=Id==2 ? 3250 : F.Forward ? 1900 : 950;
        const float Y=Id==2 ? (F.Forward ? 245 : -245) : Id==0 ? 120 : -120;
        if (Move(F,X,Y,Id==2 ? 85 : 120,Dt))
        {
            F.Forward=!F.Forward;
            F.Dwell=1.5f;
            F.Yaw=Id==2 ? 180 : F.Forward ? 0 : 180;
        }
    }
    static void Advance(GateFoe& F,int Id,const GateInput& I,float Dt,GateHit& Hit)
    {
        if (F.Warning)
        {
            if (F.Warning>.30001f) Aim(F,Id);
            Down(F.Warning,Dt);
            if (F.Warning) return;
            F.Mode=GateMode::Recover;
            F.Recover=Id<2 ? 1.5f : 2.f;
            const float X=I.X-F.AimX, Y=I.Y-F.AimY;
            if (Hit.Damage || !(I.VisibleMask&(1<<Id)) || std::abs(I.Z-F.Z)>120 ||
                Sq(X,Y)>F.Radius*F.Radius ||
                (F.Fan && Ahead(F.AimYaw,X,Y)<.70710678f*std::sqrt(Sq(X,Y)))) return;
            Hit.Source=Id;
            Hit.Damage=Id<2 ? 20 : Id==2 ? (F.Fan ? 30 : 25) : 15;
            Hit.Echo=!F.Fan;
            return;
        }
        if (F.Recover)
        {
            Down(F.Recover,Dt);
            if (F.Recover) return;
            F.Mode=GateMode::Alerted;
        }
        if (F.Mode==GateMode::Patrol)
        {
            Patrol(F,Id,Dt);
            return;
        }
        if (F.Lost>=5.5f) Withdraw(F);
        if (F.Mode==GateMode::Return)
        {
            const float X=Id==2 ? 3250 : std::clamp(F.X,950.f,1900.f);
            const float Y=Id==2 ? 0 : Id==0 ? 120 : -120;
            if (Id>=3 || Move(F,X,Y,195,Dt))
            {
                F.Mode=GateMode::Patrol;
                F.Dwell=1.5f;
                F.Yaw=Id==2 ? 180 : F.Forward ? 0 : 180;
            }
            return;
        }
        if (F.Lost>=2.5f)
        {
            F.Mode=GateMode::Search;
            F.Engaged=false;
            return;
        }
        if (Id>=3) return; // Shades cast at the last ripple from their basin.
        const float Anchor=Id==2 ? 3250 : 1425;
        const float X=std::clamp(F.LastX,Anchor-1150,Id==2 ? 3450.f : Anchor+1150);
        const float Y=std::clamp(F.LastY,-220.f,220.f);
        if (Sq(F.X-X,F.Y-Y)>120*120) Move(F,X,Y,F.Engaged ? 215 : 145,Dt);
    }
};
}
