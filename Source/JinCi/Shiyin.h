#pragma once
#include "SiltTrail.h"
#include "Shequ.h"
#include <algorithm>

namespace JinCi
{
    // Ephemeral only. The return hint belongs to the tread just climbed,
    // independently of the remaining water carried on the shoes.
    struct FShiyin
    {
        static constexpr float Lifetime=3.6f;
        struct FStone { float Low=0,High=0,Z=0,Moisture=0; int Foot=0; };
        FSiltTrail Trail;
        FStone Stones[FSiltTrail::Count]{};
        float Water=0,Tide=125;
        bool Returning=false,FromDeep=false;
        int Side=0;
        // The shallow canals share the mesh, but one ankle may stay dry.
        bool Avenue=false;
        float Damp[2]{};
        double PreviousX=0,PreviousY=0;
        void Road(float Dt,double X,double Y,const float (&Soak)[2])
        {
            if (Dt<=0) return;
            if (Avenue && std::hypot(X-PreviousX,Y-PreviousY)>150.) *this={};
            if (!Avenue && Soak[0]<=0 && Soak[1]<=0) return;
            if (!Avenue) { *this={}; Avenue=true; }
            PreviousX=X;
            PreviousY=Y;
            Trail.Tick(Dt,Lifetime);
            for (int I=0;I<2;++I)
            {
                Damp[I]=std::max(0.f,Damp[I]-Dt*.45f);
                if (Soak[I]>0) Damp[I]=std::max(Damp[I],.5f+.5f*Soak[I]);
            }
            Water=std::max(Damp[0],Damp[1]);
            if (!Active()) *this={};
        }
        int Pave(int Foot,double X,double Y,float Yaw)
        {
            // The seven raised lanes end at |Y|=462. Keep the entire sole
            // inside the path and crop the quad at the 145 cm cap edge.
            if (!Avenue || Damp[Foot]<.12f || std::abs(Y)>440. || X< -29400. || X> -23400.) return -1;
            double Low=-21.,High=21.;
            for (int I=0;I<3;++I)
            {
                const double D=X-FShequ::Centre(I);
                if (std::abs(D)<149.) return -1;
                if (D>0.) Low=std::max(Low,146.-D);
                else High=std::min(High,-146.-D);
            }
            const int Slot=Trail.Plant(Foot,true,X,Y,Yaw);
            if (Slot>=0)
            {
                Stones[Slot]={float(Low),float(High),3601.65f,Damp[Foot],Foot};
                Damp[Foot]*=.70f;
            }
            return Slot;
        }
        void Advance(float Dt,double X,double Y,double VX,bool WasWet,bool Wet,bool Shallow,bool Warning)
        {
            if (Dt<=0) return;
            Trail.Tick(Dt,Lifetime);
            const double Edge=std::abs(X);
            const int Bank=X>0 ? 1 : -1;
            if (Side && Side!=Bank) { *this=FShiyin{}; }
            if (std::abs(Y)>420 || Edge<2400 || Edge>4800)
            {
                Returning=FromDeep=false;
                Water=0;
                return;
            }
            const double Out=Bank*VX;
            if (Wet || Shallow)
            {
                Side=Bank;
                Water=1;
            }
            else Water=std::max(0.f,Water-Dt*.47f);
            if (!Warning || Out< -25. || Wet) Returning=FromDeep=false;
            else if ((WasWet || (Shallow && Out>25.)) && Edge>=3000. && Edge<3250.)
            {
                if (!Returning) FromDeep=WasWet;
                Returning=true;
            }
        }
        bool Active() const { return Water>0 || Trail.Active(); }
    };
}
