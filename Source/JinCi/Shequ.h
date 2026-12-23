#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi
{
    // Transient movement through one of the three shallow channels, in cm.
    struct FShequ
    {
        // The two stretches of stone road have lamp plinths at different
        // distances from the exit ramps. Their centres sit 603 cm off axis.
        static bool Between(double X,bool Last)
        {
            return Last ? X>-26280. && X<-25020. : X>-27780. && X<-26520.;
        }
        enum class Line { Free, In, Back, Ahead };
        static Line Causeway(double X,double Y,bool Last=false)
        {
            if (!Between(X,Last) || std::abs(Y)<=440.) return Line::Free;
            const double Gap=X+(Last ? 25920. : 27530.);
            if (std::abs(Y)>650. && std::abs(Gap)<120.)
                return Gap<0. ? Line::Back : Line::Ahead;
            return Line::In;
        }
        // An oblique view carries lateral velocity even while holding W.
        // Finish the return before releasing the cue at the inner threshold.
        static Line Align(double X,double Y,int& AlignSign,bool Last=false)
        {
            const auto Path=Causeway(X,Y,Last);
            if (Path==Line::In) AlignSign=Y>0. ? 1 : -1;
            else if (Path==Line::Free && Between(X,Last) && AlignSign*Y>115.)
                return Line::In;
            else AlignSign=0;
            return Path;
        }
        // Beyond the last ford, reach the dry end of the pool before
        // turning across a plinth. The far end opens toward the stage.
        static bool PoolRoad(double X) { return X>-24780. && X<-20600.; }
        static Line PoolEntry(double X,double Y,int& AlignSign)
        {
            if (PoolRoad(X))
            {
                if (X>-24220. && X<-23990. && std::abs(Y)>650.)
                {
                    AlignSign=0;
                    return Line::Back;
                }
                if (X>-21160. && X<-20920. && std::abs(Y)>650.)
                {
                    AlignSign=0;
                    return Line::Ahead;
                }
                if (std::abs(Y)>440.) AlignSign=Y>0. ? 1 : -1;
                if (AlignSign*Y>115.) return Line::In;
            }
            AlignSign=0;
            return Line::Free;
        }
        struct Ring { double X=0.,Y=0.,Age=0.,Gain=0.; };
        struct Boot
        {
            double X=0.,Y=0.,Depth=0.;
            bool InWater(double PX,double PY) const
            {
                return Depth>=.16 && Depth<=1. && std::abs(X)<107. && std::abs(Y)<2458. &&
                    std::hypot(X-PX,Y-PY)<72.;
            }
        };
        enum class Landing { Walk, Jump, Return };
        Landing Result=Landing::Walk;
        Ring Steps[3];
        int Next=0,Side=0,Exit=0;
        double LastX=0.,LastY=0.,Cooldown=0.,Show=0.;
        bool Wet=false,Left=false,Entered=false,WasNear=false;
        bool Pending=false,Air=false,Splashed=false;
        int LastFoot=-1;

        static constexpr double Centre(int I) { return -27900.+1500.*I; }
        bool Active() const { return Steps[0].Gain+Steps[1].Gain+Steps[2].Gain>0.; }

        // Return the index of a fresh impact, or -1. Track the bank where the
        // player started, so backing out never counts as a complete crossing.
        int Advance(double Dt,double X,double Y,double FootZ,bool Ground,bool Slow,bool FollowBoots=false)
        {
            if (!(Dt>0.) || !std::isfinite(Dt)) return -1;
            Pending=false;
            for (auto& S:Steps)
                if (S.Gain>0. && (S.Age+=Dt)>=1.14) S={};
            Cooldown=std::max(0.,Cooldown-Dt);
            Show=std::max(0.,Show-Dt);
            if (std::abs(X)>820. || std::abs(Y)>2458.)
            {
                Wet=Entered=false;
                Side=Exit=0;
                Show=0.;
                LastFoot=-1;
                Air=Splashed=false;
                Result=Landing::Walk;
                return -1;
            }
            if (Ground && std::abs(X)>122.)
            {
                const int Bank=X>0. ? 1 : -1;
                if (Entered && Side==-Bank)
                {
                    Exit=Bank;
                    Show=1.2;
                    Result=Air && !Splashed ? Landing::Jump : Landing::Walk;
                }
                else if (FollowBoots && Entered && Side==Bank && Splashed)
                {
                    Exit=0;
                    Show=1.2;
                    Result=Landing::Return;
                }
                Side=Bank;
                Entered=false;
                Air=Splashed=false;
            }
            if (std::abs(X)<=109.)
            {
                Entered=true;
                Show=0.;
                Exit=0;
                if (!Ground && FootZ>3600.) Air=true;
            }
            // The capsule may briefly fall down the walkable ramp. Test the
            // sole against the actual surface, never the projected shadow.
            const bool Contact=std::abs(X)<107. && FootZ<3594. && FootZ>3550.;
            const bool First=Contact && !Wet;
            Wet=Contact;
            if (!Wet) LastFoot=-1;
            if (!Wet || Cooldown>0.) return -1;
            const double DX=X-LastX,DY=Y-LastY;
            const double Stride=Slow ? 53. : 68.;
            const bool Awaiting=FollowBoots && LastFoot<0;
            if (!First && !Awaiting && (!Ground || DX*DX+DY*DY<Stride*Stride)) return -1;
            // Only consume a stride after the current animation pose has
            // supplied a wet ankle. An early capsule contact can wait.
            if (FollowBoots) { Pending=true; return -1; }
            LastX=X;
            LastY=Y;
            const int Slot=Next;
            Next=(Next+1)%3;
            Left=!Left;
            Steps[Slot]={X,Y+(Left ? 9. : -9.),0.,Slow ? .49 : 1.};
            Cooldown=Slow ? .17 : .085;
            return Slot;
        }

        int Resolve(const Boot (&Feet)[2],double X,double Y,bool Slow)
        {
            if (!Pending) return -1;
            Pending=false;
            int Foot=-1;
            double Best=0.;
            for (int I=0;I<2;++I)
            {
                const Boot& B=Feet[I];
                if (!B.InWater(X,Y)) continue;
                const double Score=B.Depth*(I==LastFoot ? .6 : 1.);
                if (Score>Best) { Foot=I; Best=Score; }
            }
            if (Foot<0) return -1;
            const auto& B=Feet[Foot];
            const double Strength=(Slow ? .49 : 1.)*(.66+.34*B.Depth)*(Foot==LastFoot ? .74 : 1.);
            LastX=X;
            LastY=Y;
            LastFoot=Foot;
            Splashed=true;
            const int Slot=Next;
            Next=(Next+1)%3;
            Steps[Slot]={B.X,B.Y,0.,Strength};
            Cooldown=Slow ? .17 : .085;
            return Slot;
        }
    };
}
