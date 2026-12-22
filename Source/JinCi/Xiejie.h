#pragma once
#include "Guosun.h"

namespace JinCi::Xiejie
{
    enum class Leg { None, In, Back, Centre };
    struct Cue { Leg Step=Leg::None; int Key=-1; };

    // The central stair drops 28 cm every 80 cm. Exclude the mud
    // under the deck and the upper crossing at the same plan position.
    inline Cue Guide(double X,double Y,double Z,double VY,double Yaw)
    {
        if (Y>=-620. || Y< -2950. || std::abs(X)>272.) return {};
        const double Drop=28.*std::floor(std::fmax(0.,-Y-1000.)/80.);
        if (std::abs(Z-92.+Drop)>49.) return {};
        const bool Back=VY>25. || (std::abs(VY)<=25. && std::sin(Yaw*.017453292519943295)>.71);
        const double Sign=Back ? 1. : -1.;
        // Allow room for the two lamps at +/-238 cm and the corner stones.
        if (std::abs(X)>164.)
            return {Leg::Centre,Guosun::Direction(-X,0.,Yaw)};
        const double Ahead=std::fmin(660.,Back ? -Y-400. : 3190.+Y);
        const auto Step=Back ? Leg::Back : Leg::In;
        const int Options[]={Guosun::Direction(-X,Sign*Ahead,Yaw),Guosun::Direction(0.,Sign,Yaw)};
        for (int K:Options)
        {
            const double A=(Yaw+45.*K)*.017453292519943295;
            const double Along=Sign*std::sin(A);
            if (Along>.65 && std::abs(X+Ahead*std::cos(A)/Along)<=164.) return {Step,K};
        }
        return {Step,-1};
    }
}
