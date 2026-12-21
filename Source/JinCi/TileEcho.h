#pragma once
#include <cmath>
#include "ListeningTiles.h"

namespace JinCi
{
    // Listen with the sound muted too. Three different, consecutive tiles
    // are enough for practice. No lesson state enters a journey record.
    struct FTileEcho
    {
        struct FRustle
        {
            double X=0.,Y=0.,Age=-1.,Power=0.;
            double Lift() const
            {
                if (Age<0. || Age>=.48) return 0.;
                const double T=Age/.48;
                return Power*6.75*T*(1.-T)*(1.-T);
            }
        };
        FRustle Wave[6]{};
        int Cursor=0,Mask=0,Count=0;
        bool Learned=false;
        double SoundFor=0.;
        bool LastQuiet=false;

        // Return only changed material slots, including the last zero.
        int Advance(double Dt,int Cell,bool Slow,bool OnTiles,double X,double Y)
        {
            if (Dt<=0.) return 0;
            int Changed=0;
            SoundFor=std::fmax(0.,SoundFor-Dt);
            for (int I=0; I<6; ++I)
            {
                auto& W=Wave[I];
                if (W.Age<0.) continue;
                W.Age+=Dt;
                if (W.Age>=.48) W={};
                Changed|=1<<I;
            }
            if (!OnTiles || (Cell>=0 && !Slow))
            {
                Mask=Count=0;
                if (!OnTiles) SoundFor=0.;
            }
            if (!OnTiles || Cell<0 || Cell>=20) return Changed;
            SoundFor=.56;
            LastQuiet=Slow;
            if (Slow && !(Mask&(1<<Cell)))
            {
                Mask|=1<<Cell;
                if (Count<3) ++Count;
                if (Count==3) Learned=true;
            }
            // Only the real ceramic contact triggers the fans. Use the
            // original audio ratio, independent of player volume settings.
            Wave[Cursor]={X-ListeningTiles::X(0),Y-ListeningTiles::Y(0),0.,
                          ListeningTiles::Gain(Slow)/ListeningTiles::Gain(false)};
            Changed|=1<<Cursor;
            Cursor=(Cursor+1)%6;
            return Changed;
        }
    };
}
