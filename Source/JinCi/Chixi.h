#pragma once
#include "Guosun.h"

namespace JinCi::Chixi
{
    enum class Leg { None, Pools, Gate, ClearPier, Centre, Arch, Bend, Rejoin };
    struct Hint { Leg Section=Leg::None; int Key=-1; double Turn=0.; };

    // Two straight paved legs with a shared turn in front of the east exit.
    // The closer gate pier is 530 cm from the centreline. Aim within 200 cm.
    inline Hint Exit(double X,double Y,double Yaw)
    {
        const bool Gate=X>=-9400. && X<=-9000. && Y>=-5780. && Y< -1900.;
        // As soon as a player passes the cups on the east, don't point back
        // to the optional lesson. Keep the approach from the entrance intact.
        const bool Pools=X>=(Y<=-5459. ? -15900. : -15750.) && X< -9400. && Y>=-5780. && Y<=-4870.;
        if (!Pools && !Gate) return {};
        const Leg Route=Gate ? Leg::Gate : Leg::Pools;
        const int Key=Guosun::Direction(Gate ? 0. : 1.,Gate ? 1. : 0.,Yaw);
        const double Offset=std::remainder(Yaw+45.*Key-(Gate ? 90. : 0.),360.);
        const double End=Gate ? X-(-1900.-Y)*std::tan(Offset*.017453292519943295) :
            Y+(-9200.-X)*std::tan(Offset*.017453292519943295);
        if (Gate ? std::abs(End+9200.)<=200.+1.e-6 : End>=-5780.-1.e-6 && End<=-4870.+1.e-6)
            return {Route,Key};
        return {Route,-1,-Offset};
    }

    // A heading valid at the exit may still run through the intermediate
    // arch. Its posts span X=-10520 +/-59.5 and Y=-5600 +/-328 +/-59.
    // Expand by the runner's 35 cm radius, then allow room to coast.
    inline Hint ArchExit(double X,double Y,double Yaw)
    {
        const Hint Route=Exit(X,Y,Yaw);
        if (Route.Section!=Leg::Pools || X< -12300.) return Route;
        if (X>=-10425.) return {Leg::Bend,Route.Key,Route.Turn};
        const auto Align=[Yaw](Leg Path,double Angle)
        {
            const double R=Angle*.017453292519943295;
            const int Key=Guosun::Direction(std::cos(R),std::sin(R),Yaw);
            const double Delta=std::remainder(Angle-Yaw-45.*Key,360.);
            if (std::abs(Delta)>(Path==Leg::ClearPier ? .5 : 3.)) return Hint{Path,-1,Delta};
            return Hint{Path,Key};
        };
        // Walk clear of the outside face before crossing its width.
        // In the rounded corner beyond the post, leave by its east side.
        if (X> -10520. && Y>=-5272. && Y< -5178.)
            return Align(Leg::ClearPier,2.);
        if (X>=-10710. && Y> -5375. && (X<=-10520. || Y>=-5178.))
        {
            // Keep a small inward bias along the outer edge so an integer
            // mouse correction cannot drift off the route or into the post.
            const double Heading=Y> -4910. ? 182. : Y>=-5178. && Y< -5140. ? 178. : 180.;
            return Align(Leg::ClearPier,Heading);
        }
        // Stay far enough inside the route for a whole-degree mouse cue.
        if (Y> -5450.) return Align(Leg::Centre,-90.);
        if (Y< -5710.) return Align(Leg::Centre,90.);
        if (Route.Key<0) return {Leg::Arch,-1,Route.Turn};
        const double Offset=std::remainder(Yaw+45.*Route.Key,360.);
        const double AtExit=Y+(-10425.-X)*std::tan(Offset*.017453292519943295);
        if (AtExit< -5760. || AtExit> -5410.) return {Leg::Arch,-1,-Offset};
        return {Leg::Arch,Route.Key};
    }

    // At the turn the gate is initially behind the right shoulder. Point to
    // it directly instead of snapping to a different movement key every 45°.
    inline Hint LanternExit(double X,double Y,double Yaw)
    {
        const Hint Route=ArchExit(X,Y,Yaw);
        if (Route.Section!=Leg::Gate || Y> -4870.) return Route;
        const double Aim=std::atan2(-1900.-Y,-9200.-X)*57.29577951308232;
        const double Turn=std::remainder(Aim-Yaw,360.);
        if (Route.Key==0 && std::abs(Turn)<=4.) return Route;
        return {Leg::Gate,-1,Turn};
    }

    inline Hint RejoinLane(double Across,double Yaw)
    {
        const int K=Guosun::Direction(-Across,0.,Yaw);
        const double Angle=Across>0. ? 180. : 0.;
        const double Delta=std::remainder(Angle-Yaw-K*45.,360.);
        if (std::abs(Delta)>4.) return {Leg::Rejoin,-1,Delta};
        return {Leg::Rejoin,K};
    }

    // The paved strip is 613 cm wide, with lamps at +/-446 and posts
    // at +/-595. Guide the player from either rim into the 400 cm lane.
    inline Hint GatePath(double X,double Y,double Yaw)
    {
        const double Across=X+9200.;
        if (Y<=-4870. || Y>=-1900. || std::abs(Across)<=200. || std::abs(Across)>350.)
            return LanternExit(X,Y,Yaw);
        return RejoinLane(Across,Yaw);
    }

    // Mirror only the eastern gate. The pool and arch are unique to the south.
    inline Hint BothGates(double X,double Y,double Yaw,bool NorthRim=false)
    {
        if (Y<=0.) return GatePath(X,Y,Yaw);
        if (Y<=1900. || Y>5780. || std::abs(X+9200.)>350.) return {};
        // North has no pool turn competing for the outside 9.1 metres.
        if (Y>=4870. && std::abs(X+9200.)>200.)
            return NorthRim ? RejoinLane(X+9200.,Yaw) : Hint{};
        Hint Route=GatePath(X,-Y,-Yaw);
        if (Route.Section!=Leg::Gate && Route.Section!=Leg::Rejoin) return {};
        if (Route.Key>=0) Route.Key=(8-Route.Key)%8;
        Route.Turn=-Route.Turn;
        return Route;
    }
}
