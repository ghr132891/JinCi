#pragma once
#include "TileEcho.h"
#include <algorithm>

namespace JinCi
{
    // Local centimetres between canals 1 and 2. Keep this rehearsal separate
    // from the listening tiles and their journal / tutorial state.
    struct FXinglu
    {
        static constexpr double Origin=-27150.;
        FTileEcho::FRustle Wave[6]{};
        bool Held[2]{};
        double X=0.,Y=0.,Cooldown=0.,Show=0.;
        int Next=0,Soft=0;
        bool Slow=false;
        int Tick(double Dt)
        {
            if (!(Dt>0.)) return 0;
            Cooldown=std::max(0.,Cooldown-Dt);
            Show=std::max(0.,Show-Dt);
            if (Show<=0.) Soft=0;
            int Changed=0;
            for (int I=0;I<6;++I)
            {
                auto& W=Wave[I];
                if (W.Age<0.) continue;
                if ((W.Age+=Dt)>=.48) W={};
                Changed|=1<<I;
            }
            return Changed;
        }
        bool Strike(int Foot,bool Planted,double U,double V)
        {
            const bool Fresh=Planted && !Held[Foot];
            Held[Foot]=Planted;
            return Fresh && !(Cooldown>0. && std::hypot(U-X,V-Y)<33.);
        }
        int Kick(double U,double V,bool Quiet)
        {
            X=U;
            Y=V;
            Cooldown=.18;
            Slow=Quiet;
            Soft=Quiet ? std::min(2,Soft+1) : 0;
            Show=1.35;
            const int Slot=Next;
            Next=(Next+1)%6;
            Wave[Slot]={U,V,0.,Quiet ? .21 : 1.};
            return Slot;
        }
        int Hint() const { return Show<=0. ? 0 : !Slow ? 1 : Soft>=2 ? 3 : 2; }
    };
}
