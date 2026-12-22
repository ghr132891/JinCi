#pragma once
#include <algorithm>
#include <array>
#include <cmath>

namespace JinCi
{
// World centimetres at the player's feet. Visibility is supplied by UE traces.
// The caller owns life, dodge windows, trigger input and recovery after falls.
struct CanopyInput
{
    float X=0, Y=0, Z=4600;
    bool Grounded=true, Quiet=false, Holding=false, Interrupted=false;
    bool Visible0=true, Visible1=true;
};

struct CanopyHit
{
    int Damage=0, Source=-1, Knot=-1; // Sources 0/1 feather, 2 rain.
    bool Victory=false;
};

struct FeatherSpirit
{
    float X=0, Y=0, Yaw=0;
    int Mist=75;
    float Dwell=1.5f, Warning=0, Alert=0, Recover=0;
    float AimX=0, AimY=0, AimYaw=0;
    float Lost=0;
    bool Forward=true;
};

struct Canopy
{
    // N, W, S correspond to bits 1, 2, 4. Active is -1 during the lull.
    int Mask=0, Active=-1;
    float Warning=0, Duration=1.5f, Rain=0, Rest=0, Hold=0;
    std::array<FeatherSpirit,2> Birds{};

    Canopy()
    {
        Birds[0].X=2170;
        Birds[0].Y=4810;
        Birds[1].X=3540;
        Birds[1].Y=3080;
        Birds[1].Forward=false;
        Birds[1].Yaw=180;
    }

    static float KnotX(int Id) { return Id==1 ? 4010 : 2900; }
    static float KnotY(int Id) { return Id==0 ? 4810 : Id==1 ? 3950 : 3080; }
    int Count() const { return (Mask&1)+((Mask>>1)&1)+((Mask>>2)&1); }
    bool Won() const { return Mask==7; }
    int BirdMask() const { return (Birds[0].Mist ? 0 : 1)+(Birds[1].Mist ? 0 : 2); }

    void Restore(int ClearedBirdMask,bool Completed)
    {
        *this=Canopy{};
        for (int Id=0; Id<2; ++Id)
            if (ClearedBirdMask&(1<<Id)) Clean(Id,75);
        if (Completed) Mask=7;
    }
    void Reset() { Restore(BirdMask(),Won()); }

    bool CanDelay() const { return Active>=0 && Warning>0 && !Delayed && !Won(); }
    bool Delay()
    {
        if (!CanDelay()) return false;
        Delayed=true; // Applies once to the next telegraph, never to this one.
        return true;
    }

    // Use exactly the hit test and line of sight used by Patrol. A bird
    // across the well should not interrupt an unrelated knot prompt.
    float WindThreat(const CanopyInput& I) const
    {
        float First=0;
        for (int Id=0;Id<2;++Id)
        {
            const auto& B=Birds[Id];
            if (B.Mist && B.Warning>0 && Visible(I,Id) && InStripe(B,I) &&
                (!First || B.Warning<First)) First=B.Warning;
        }
        return First;
    }

    int NearKnot(const CanopyInput& I) const
    {
        if (!OnDeck(I)) return -1;
        for (int Id=0; Id<3; ++Id)
            if (!(Mask&(1<<Id)) && Range2(I,Id)<=220*220) return Id;
        return -1;
    }

    int NearBird(const CanopyInput& I) const
    {
        if (!OnDeck(I) || !I.Quiet || I.Interrupted) return -1;
        for (int Id=0; Id<2; ++Id)
        {
            const auto& B=Birds[Id];
            if (!B.Mist || B.Warning || B.Recover || !B.Dwell || B.Alert>=30 || !Visible(I,Id)) continue;
            if (Ahead(B,I)<0 && Square(I.X-B.X,I.Y-B.Y)<=175*175) return Id;
        }
        return -1;
    }
    bool Unbind(int Id,const CanopyInput& I)
    {
        return Id>=0 && Id==NearBird(I) && Clean(Id,75);
    }
    bool Clean(int Id,int Amount)
    {
        if (Id<0 || Id>=2 || Amount<=0 || !Birds[Id].Mist) return false;
        auto& B=Birds[Id];
        B.Mist=std::max(0,B.Mist-Amount);
        if (!B.Mist) B.Warning=B.Dwell=B.Recover=B.Alert=0;
        else { B.Alert=100; B.Lost=0; }
        return true;
    }

    CanopyHit Step(float Dt,const CanopyInput& I)
    {
        CanopyHit H;
        if (!(Dt>0) || !std::isfinite(Dt)) return H;
        if (!Started && !Won() && OnDeck(I))
        {
            int First=-1;
            for (int Id=0; Id<3; ++Id)
                if (!(Mask&(1<<Id)) && (First<0 || Range2(I,Id)<Range2(I,First))) First=Id;
            Start(First);
            Started=true;
        }
        // Keep state transitions bounded at low frame rates. A contact cancels
        // the whole input sample before that frame can release a knot.
        while (Dt>0)
        {
            const float Slice=std::min(Dt,1.f/30);
            Dt-=Slice;
            for (int Id=0; Id<2; ++Id) Patrol(Id,I,Slice,H);
            if (!Started || Won()) continue;
            Cycle(I,Slice,H);
            const int Id=NearKnot(I);
            if (!I.Holding || I.Interrupted || H.Damage || Id<0)
            {
                Hold=0;
                HoldingId=-1;
                continue;
            }
            if (HoldingId!=Id) { HoldingId=Id; Hold=0; }
            Hold+=Slice;
            if (Hold>=.79999f) Release(Id,H);
        }
        return H;
    }

private:
    int Last=-1, HoldingId=-1;
    bool Delayed=false, Started=false;
    float Exposure=0;
    static float Square(float X,float Y) { return X*X+Y*Y; }
    static float Range2(const CanopyInput& I,int Id)
    {
        return Square(I.X-KnotX(Id),I.Y-KnotY(Id));
    }
    static bool OnDeck(const CanopyInput& I)
    {
        return I.Grounded && std::abs(I.Z-4600)<=80 && I.X>=1500 && I.X<=4300 &&
               I.Y>=2800 && I.Y<=5100 && (I.X<=2100 || I.X>=3700 || I.Y<=3400 || I.Y>=4500);
    }
    static void Down(float& Timer,float Dt)
    {
        Timer-=Dt;
        if (Timer<.00005f) Timer=0;
    }
    void Start(int Id)
    {
        Active=Last=Id;
        Warning=Duration=Delayed ? 2.5f : 1.5f;
        Delayed=false;
        Rain=Rest=Exposure=0;
    }
    void Lull()
    {
        Active=-1;
        Warning=Rain=Exposure=0;
        Rest=Count()==2 ? 4.f : 3.f;
    }
    void Release(int Id,CanopyHit& H)
    {
        H.Knot=Id;
        Mask|=1<<Id;
        HoldingId=-1;
        Hold=0;
        if (Won())
        {
            H.Victory=true;
            Active=-1;
            Warning=Rain=Rest=Exposure=0;
            Delayed=false;
        }
        else if (Active==Id) Lull();
        else if (Rest>0 && Count()==2) Rest+=1;
    }
    void Cycle(const CanopyInput& I,float Dt,CanopyHit& H)
    {
        if (Warning>0)
        {
            Down(Warning,Dt);
            if (!Warning) Rain=2.5f;
        }
        else if (Rain>0)
        {
            if (std::abs(I.Z-4600)<=180 && Range2(I,Active)<=145*145)
            {
                Exposure+=std::min(Dt,Rain);
                if (Exposure>=.49995f)
                {
                    Exposure=std::max(0.f,Exposure-.5f);
                    if (!H.Damage) { H.Damage=5; H.Source=2; }
                }
            }
            else Exposure=0;
            Down(Rain,Dt);
            if (!Rain) Lull();
        }
        else
        {
            Down(Rest,Dt);
            if (Rest>0) return;
            for (int J=1; J<=3; ++J)
            {
                const int Id=(Last+J)%3;
                if (!(Mask&(1<<Id))) { Start(Id); break; }
            }
        }
    }

    static bool Visible(const CanopyInput& I,int Id) { return Id==0 ? I.Visible0 : I.Visible1; }
    static float Ahead(const FeatherSpirit& B,const CanopyInput& I)
    {
        return B.Forward ? I.X-B.X : B.X-I.X;
    }
    static void Track(FeatherSpirit& B,const CanopyInput& I)
    {
        B.AimX=I.X;
        B.AimY=I.Y;
        B.AimYaw=std::atan2(I.Y-B.Y,I.X-B.X)*57.29577951f;
    }
    static bool InStripe(const FeatherSpirit& B,const CanopyInput& I)
    {
        const float A=B.AimYaw*.01745329252f, C=std::cos(A), S=std::sin(A);
        const float X=I.X-B.AimX, Y=I.Y-B.AimY;
        return std::abs(C*X+S*Y)<=210 && std::abs(C*Y-S*X)<=70 && std::abs(I.Z-4600)<=120;
    }
    void Patrol(int Id,const CanopyInput& I,float Dt,CanopyHit& H)
    {
        auto& B=Birds[Id];
        if (!B.Mist) return;
        const float D2=Square(I.X-B.X,I.Y-B.Y), Front=Ahead(B,I);
        const bool Sight=Visible(I,Id) && std::abs(I.Z-4600)<=180 && D2<=900*900 &&
                         Front>=0 && Front*Front>=.25f*D2;
        if (Sight)
        {
            B.Lost=0;
            B.Alert=std::min(100.f,B.Alert+Dt*(I.Quiet ? 40 : 80));
        }
        else
        {
            B.Lost+=Dt;
            if (B.Lost>1) Down(B.Alert,25*Dt);
        }
        if (B.Warning>0)
        {
            if (B.Warning>.3f && Sight) Track(B,I);
            Down(B.Warning,Dt);
            if (!B.Warning)
            {
                B.Recover=2.5f;
                if (Visible(I,Id) && InStripe(B,I) && H.Damage<15)
                {
                    H.Source=Id;
                    H.Damage=15;
                }
            }
            return;
        }
        Down(B.Recover,Dt);
        if (!B.Recover && Sight && B.Alert>=99.999f && Birds[1-Id].Warning<=.7f)
        {
            Track(B,I);
            B.Warning=1.5f;
            return;
        }
        if (B.Dwell>0) { Down(B.Dwell,Dt); return; }
        B.X+=(B.Forward ? 180 : -180)*Dt;
        if (B.X>=3540 || B.X<=2170)
        {
            B.X=std::clamp(B.X,2170.f,3540.f);
            B.Forward=B.X<3000;
            B.Yaw=B.Forward ? 0 : 180;
            B.Dwell=1.5f;
        }
    }
};
}
