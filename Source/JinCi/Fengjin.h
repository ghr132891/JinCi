#pragma once

namespace JinCi::Fengjin
{
    // E must stay down on the same approach. Only the existing interaction
    // query may authorise launch, including its grounded and priority checks.
    struct Hold
    {
        int Site=-1;
        unsigned long long Frame=0;
        double Left=0.;
    };

    enum class Result { Cancel, Wait, Launch };

    inline Result Advance(Hold Previous,Hold& Next,unsigned long long Frame,double Dt,int Site,
                          bool Pressed,bool Held,double Distance,double Height,
                          double Alignment,double ClosingSpeed,bool Ready)
    {
        Next={};
        if (!Held || Height<=-120. || Height>=120. || Distance>320. ||
            Alignment<.5 || ClosingSpeed<25.) return Result::Cancel;
        if (Pressed)
        {
            if (Distance<240. || Ready) return Result::Cancel;
            Next={Site,Frame,.18};
            return Result::Wait;
        }
        if (Previous.Site!=Site || Previous.Frame+1!=Frame || Dt<=0. || Previous.Left<Dt)
            return Result::Cancel;
        if (Ready && Distance<240.) return Result::Launch;
        if (Distance<240.) return Result::Cancel;
        Next={Site,Frame,Previous.Left-Dt};
        return Result::Wait;
    }
}
