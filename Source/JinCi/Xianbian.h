#pragma once
#include "Guosun.h"

namespace JinCi::Xianbian
{
    enum class Leg { None, Avenue, Junction, South, North, Theatre, Print, Centre, Channels, Rim };
    struct Hint { Leg Path=Leg::None; int Key=-1; double Turn=0., Range=0.; };

    // Local to this visit. Reaching a side yard, passing the chosen exit,
    // or retracing a few steps hands control back to ordinary objectives.
    struct Visit
    {
        bool Active=false;
        bool Gateward=false, AtRim=false, Rejoined=false;
        double West=0.,Side=0.,PrintX=0.,PrintY=0.;

        void Begin(bool FromHall,double X,double PageX=0.,double PageY=0.)
        {
            Active=FromHall;
            Gateward=AtRim=Rejoined=false;
            West=X;
            Side=0.;
            PrintX=PageX;
            PrintY=PageY;
        }

        void Advance(double X,double Y,double RingX,bool FollowGate=false,bool Collected=false,bool PoolGuide=false,
                     bool KeepReturn=false,bool Practising=false)
        {
            if (!Active) return;
            if (X<West) West=X;
            if (std::abs(Y)>Side) Side=std::abs(Y);
            // A short look over the pool rim is not a turn into a courtyard.
            // Hold the return cue until the runner has cleared the lamp line.
            const bool AlongPool=PoolGuide && PrintX!=0. && ((X>=-15100. && X<=-10200.) ||
                (X>=-23600. && X<=-20900.));
            // Finish a sideways return even when facing back towards the
            // hall. The route continues beyond the last coping stone until
            // the channel handoff or an actual reversal ends this visit.
            Rejoined=KeepReturn && PoolGuide && (Rejoined || (AtRim && std::abs(Y)<=135.));
            AtRim=AlongPool && std::abs(Y)>(AtRim ? 135. : 350.);
            if (AlongPool && Side<=645. && X<=West+150.)
            {
                Side=0.;
                Gateward=X<PrintX;
                return;
            }
            // Once the rubbing has been taken or passed, allow the return
            // from the north rim. Hand off before the first channel hint.
            if (FollowGate && PrintX!=0. && (Gateward || X<PrintX-150. || (Collected && X<=PrintX+100.)))
            {
                // Closing the seal gap while targeting the puppet is part
                // of the visit. On release measure a reversal from here.
                if (Practising && Gateward && X<=PrintX-150.)
                {
                    West=X;
                    Rejoined=true;
                }
                Gateward=true;
                if (X< -23600. || X>West+150. || std::abs(Y)>810. || (X<PrintX-800. && std::abs(Y)>380.))
                    Active=false;
                return;
            }
            const bool PastFork=X< -9750.;
            if ((PastFork && (X<PrintX-150. || Side>(X>PrintX+100. ? 380. : 810.))) ||
                X>RingX-265. || X>West+150. || Side>4750. ||
                (Side>400. && std::abs(Y)<Side-180.)) Active=false;
        }

        Hint Guide(double X,double Y,double Yaw,bool PanRim=false) const
        {
            constexpr double Rad=.017453292519943295;
            if (!Active) return {};
            if (X< -9750.)
            {
                // Looking back across a pool is not a reversal on foot.
                if (PrintX==0. || (!Rejoined && !(PanRim && AtRim) && std::cos(Yaw*Rad)>.80)) return {};
                if (AtRim)
                {
                    const int K=Guosun::Direction(0.,-Y,Yaw);
                    const double Offset=std::remainder(Yaw+K*45.-(Y>0. ? -90. : 90.),360.);
                    const bool Clear=std::abs(Y*std::tan(Offset*Rad))<=55.;
                    return {Leg::Rim,Clear ? K : -1,-Offset,std::abs(Y)};
                }
                if (Gateward)
                {
                    const bool Centre=std::abs(Y)>135.;
                    const double Aim=Centre ? (Y>0. ? -90. : 90.) : 180.;
                    const int K=Guosun::Direction(Centre ? 0. : -1.,Centre ? -Y : 0.,Yaw);
                    const double Offset=std::remainder(Yaw+K*45.-Aim,360.);
                    const double Distance=Centre ? std::abs(Y) : X+23600.;
                    const double Drift=Distance*std::tan(Offset*Rad);
                    const bool Safe=Centre ? std::abs(Drift)<=105. : std::abs(Y-Drift)<=310.;
                    return {Centre ? Leg::Centre : Leg::Channels,Safe ? K : -1,-Offset,Distance};
                }
                // Stay on the paving until clear of the last lamp, then
                // approach the paper inside the northern pair of posts.
                const bool Across=X<=PrintX+100.;
                const double DX=PrintX-X, DY=PrintY-Y;
                const double Aim=Across ? std::atan2(DY,DX)/Rad : 180.;
                const int K=Guosun::Direction(Across ? DX : -1.,Across ? DY : 0.,Yaw);
                const double Offset=std::remainder(Yaw+K*45.-Aim,360.);
                const double Range=Across ? std::hypot(DX,DY) : -DX;
                const bool Clear=Across ? std::abs(Range*std::sin(Offset*Rad))<=125. :
                    std::abs(Y+DX*std::tan(Offset*Rad))<=380.;
                return {Across ? Leg::Print : Leg::Theatre,Clear ? K : -1,-Offset,Range};
            }
            if (std::abs(Y)>200.)
            {
                if (X< -9530. || X> -8870.) return {};
                return {Y>0. ? Leg::North : Leg::South};
            }
            // Facing the red doors again is also a valid choice.
            if (std::cos(Yaw*Rad)>.80) return {};
            if (X<=-9000.)
            {
                const int K=Guosun::Direction(0.,1.,Yaw);
                const double A=(Yaw+K*45.)*Rad;
                // Offer both keys only when both paths clear the gate posts.
                const double Drift=std::abs(std::cos(A)/std::sin(A))*(2700.+std::abs(Y));
                return {Leg::Junction,std::abs(X+9200.)+Drift<=350. ? K : -1};
            }
            const int K=Guosun::Direction(-1.,0.,Yaw);
            const double Offset=std::remainder(Yaw+45.*K-180.,360.);
            const double End=Y+(-9200.-X)*std::tan(Offset*Rad);
            if (std::abs(End)>200.+1.e-6) return {Leg::Avenue,-1,-Offset};
            return {Leg::Avenue,K};
        }
    };
}
