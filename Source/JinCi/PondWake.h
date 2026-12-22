#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi
{
    // Centimetres in the fish pond, capsule centre Z. Keep the original
    // 5 cm contact tolerance on the 90 cm half-height capsule.
    struct FPondWake
    {
        struct FRing
        {
            float X=0, Y=0, Age=-1, Power=0;
        };
        FRing Rings[4]{};
        bool Immersed=false, Warning=false, Wading=false, AtLip=false;
        int Next=1;
        double LastX=0, LastY=0;

        static double Surface(double T)
        {
            return 125.-955.*T*T*(3.-2.*T);
        }

        bool Active() const
        {
            for (const auto& R:Rings) if (R.Age>=0) return true;
            return false;
        }

        // Return the emitted slot for diagnostics. A landing has its own
        // lifetime so rapid strides cannot erase its outward crest.
        int Update(double X,double Y,double Z,double Level,bool Grounded,bool Open,float Dt,bool Steps=false,bool West=false)
        {
            if (!Open) { *this=FPondWake{}; return -1; }
            if (Dt<=0) return -1;
            for (auto& R:Rings)
                if (R.Age>=0 && (R.Age+=Dt)>=1.2f) R=FRing{};
            const double Edge=std::max(std::abs(X),std::abs(Y));
            const bool In=Edge<3000. && Z-85.<Level;
            // The west stair descends below the pool top while still on
            // the shallow treads. Count only immersion beyond the pool rim.
            const bool Near=!In && Grounded && Edge>=3000. && Edge<=(Warning ? 3400. : 3360.)
                && Z>=Level-50. && Z<=Level+172.;
            const bool Impact=In && !Immersed;
            // On the west return path the warning starts well before the
            // coping. Signal the actual lip once, even during a slow strafe.
            const bool Close=Near && West && Edge<=(AtLip ? 3220. : 3150.);
            const bool Approach=West ? Close && !AtLip : Near && !Warning;
            AtLip=Close;
            const bool OnSteps=Steps && Near && std::abs(Y)<420. && std::abs(X)<3250. && Z-85.<Level;
            const bool Dip=OnSteps && !Wading;
            Wading=OnSteps;
            Immersed=In;
            Warning=Near;
            if (!Near && !In) return -1;
            const double DX=X-LastX, DY=Y-LastY;
            if (!Impact && !Approach && !Dip && ((!In && !OnSteps) || DX*DX+DY*DY<82.*82.)) return -1;
            const int Slot=Impact ? 0 : Next;
            if (!Impact) Next=Next%3+1;
            const double Scale=Approach && !OnSteps ? 2888./Edge : 1.;
            // Preserve the along-bank coordinate. Radial projection would
            // slide the warning away from the player's feet near the corner.
            const double Along=West && Approach && !OnSteps ? Y : Y*Scale;
            Rings[Slot]={float(X*Scale),float(Along),0.f,Impact ? 1.35f : OnSteps ? .59f : Approach ? .48f : .83f};
            LastX=X;
            LastY=Y;
            return Slot;
        }
    };
}
