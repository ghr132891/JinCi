#pragma once
#include "Guosun.h"

namespace JinCi::Xianbian
{
    enum class Leg { None, Avenue, Junction, South, North };
    struct Hint { Leg Path=Leg::None; int Key=-1; double Turn=0.; };

    // Local to this visit. Reaching a side yard, walking past the junction,
    // or retracing a few steps hands control back to ordinary objectives.
    struct Visit
    {
        bool Active=false;
        double West=0.,Side=0.;

        void Begin(bool FromHall,double X)
        {
            Active=FromHall;
            West=X;
            Side=0.;
        }

        void Advance(double X,double Y,double RingX)
        {
            if (!Active) return;
            if (X<West) West=X;
            if (std::abs(Y)>Side) Side=std::abs(Y);
            if (X>RingX-265. || X< -9750. || X>West+150. || Side>4750. ||
                (Side>400. && std::abs(Y)<Side-180.)) Active=false;
        }

        Hint Guide(double X,double Y,double Yaw) const
        {
            constexpr double Rad=.017453292519943295;
            if (!Active) return {};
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
