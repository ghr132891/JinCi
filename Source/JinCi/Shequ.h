#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi
{
    // Transient movement through one of the three shallow channels, in cm.
    struct FShequ
    {
        struct Ring { double X=0.,Y=0.,Age=0.,Gain=0.; };
        Ring Steps[3];
        int Next=0,Side=0,Exit=0;
        double LastX=0.,LastY=0.,Cooldown=0.,Show=0.;
        bool Wet=false,Left=false,Entered=false,WasNear=false;

        static constexpr double Centre(int I) { return -27900.+1500.*I; }
        bool Active() const { return Steps[0].Gain+Steps[1].Gain+Steps[2].Gain>0.; }

        // Return the index of a fresh impact, or -1. Track the bank where the
        // player started, so backing out never counts as a complete crossing.
        int Advance(double Dt,double X,double Y,double FootZ,bool Ground,bool Slow)
        {
            if (!(Dt>0.) || !std::isfinite(Dt)) return -1;
            for (auto& S:Steps)
                if (S.Gain>0. && (S.Age+=Dt)>=1.14) S={};
            Cooldown=std::max(0.,Cooldown-Dt);
            Show=std::max(0.,Show-Dt);
            if (std::abs(X)>820. || std::abs(Y)>2458.)
            {
                Wet=Entered=false;
                Side=Exit=0;
                Show=0.;
                return -1;
            }
            if (Ground && std::abs(X)>122.)
            {
                const int Bank=X>0. ? 1 : -1;
                if (Entered && Side==-Bank) { Exit=Bank; Show=1.2; }
                Side=Bank;
                Entered=false;
            }
            if (std::abs(X)<=109.) { Entered=true; Show=0.; Exit=0; }
            // The capsule may briefly fall down the walkable ramp. Test the
            // sole against the actual surface, never the projected shadow.
            const bool Contact=std::abs(X)<107. && FootZ<3594. && FootZ>3550.;
            const bool First=Contact && !Wet;
            Wet=Contact;
            if (!Wet || Cooldown>0.) return -1;
            const double DX=X-LastX,DY=Y-LastY;
            const double Stride=Slow ? 53. : 68.;
            if (!First && (!Ground || DX*DX+DY*DY<Stride*Stride)) return -1;
            LastX=X;
            LastY=Y;
            const int Slot=Next;
            Next=(Next+1)%3;
            Left=!Left;
            Steps[Slot]={X,Y+(Left ? 9. : -9.),0.,Slow ? .49 : 1.};
            Cooldown=Slow ? .17 : .085;
            return Slot;
        }
    };
}
