#pragma once
#include "Linglan.h"
#include <algorithm>

namespace JinCi::Xiyin
{
    constexpr double Path=-3380.,Half=105.,Edge=705.;
    enum class Leg { None, Centre, Follow, Align, Clear };
    struct Hint { Leg State; int Key=-1; };

    struct CornerWarning { int Side=-1; bool Retreat=false; };

    // Nearest point of the square pool. Use one normal along each straight
    // edge and the radial direction through the corner when both axes clear it.
    inline CornerWarning PoolCorner(double X,double Y,double Z,double VX,double VY,double Yaw,
                                    bool AllCorners=false,bool NorthEast=false,bool NorthBank=false)
    {
        if (!AllCorners && (X<0. || Y>0.)) return {};
        // Continue the same bearing along both straight approaches, stopping
        // short of the stair openings and the bridge abutments.
        const bool NorthWest=NorthBank && X<0. && Y>=3000.;
        const double Start=(NorthWest || (NorthEast && X>0. && Y>0.)) ? 900. : 2900.;
        const double SX=X<0. ? -1. : 1.,SY=Y>0. ? -1. : 1.;
        X*=SX;
        Y*=SY;
        if (X<Start || X>3400. || Y> -Start || Y< -3400. || Z<210. || Z>310. ||
            (X<3000. && Y> -3000.)) return {};
        double DX=std::min(3000.-X,0.),DY=std::max(-3000.-Y,0.);
        const double Dist=std::hypot(DX,DY);
        // At the waterline only the touching edges contribute a normal.
        if (Dist==0.) { DX=X==3000. ? -1. : 0.; DY=Y==-3000. ? 1. : 0.; }
        DX*=SX;
        DY*=SY;
        const double Approach=(DX*VX+DY*VY)/(Dist>0. ? Dist : std::hypot(DX,DY));
        return {Guosun::Direction(DX,DY,Yaw),Approach>=60. || (Dist<=120. && Approach>=-.01)};
    }

    // The pawn capsule can still be supported when its centre has moved
    // just inside the rim. Point back to the closest dry edge until liftoff.
    inline CornerWarning InnerRim(double X,double Y,double Z,double VX,double VY,double Yaw,bool NorthBank=false)
    {
        // Mirror the north coping only. Preserve the west stair and wind spur.
        if (NorthBank && X<=-900. && -X<=Y && Y>=2950. && Y<3000.)
            return PoolCorner(-X==Y ? -3000. : X,3000.,Z,VX,VY,Yaw,true,true,true);
        if (X<900. || Y<900. || X>=3000. || Y>=3000. || std::max(X,Y)<2950. ||
            Z<210. || Z>310.) return {};
        return PoolCorner(X>=Y ? 3000. : X,Y>=X ? 3000. : Y,Z,VX,VY,Yaw,true,true);
    }

    // Bridge the gap between the corner warning and the path to the west
    // steps. Keep the wind landing and stair cues outside this strip.
    inline CornerWarning WestLip(double X,double Y,double Z,double VX,double Yaw)
    {
        const double Along=std::abs(Y);
        if (Along<910. || Along>=3000. || X<=-3250. || X> -2950. ||
            -X<=Along || Z<210. || Z>310.) return {};
        return {Guosun::Direction(1.,0.,Yaw),VX>=60. || (X>=-3120. && VX>=-.01)};
    }

    // The high-water edge beside either west stair return. Exclude the
    // tread opening and the approach to the lower wind dial.
    inline CornerWarning StairLip(double X,double Y,double Z,double VX,double Yaw)
    {
        if (std::abs(Y)<480. || std::abs(Y)>660. || X<=-3250. || X> -2950. ||
            Z<210. || Z>310.) return {};
        // Once retreat starts, keep the bearing until the warning clears.
        const bool Key=X>=-3210. && (VX>=60. || (X>=-3120. && VX>=-.01));
        return {Guosun::Direction(1.,0.,Yaw),Key};
    }

    // A fast strafe crosses the 80 cm north approach in four input ticks.
    // Ask for release before selecting the next leg, including an overshoot.
    inline bool BrakeAtNorthStair(double X,double Y,double Z,double VX,double VY)
    {
        return X<=-3250. && X>=-3530. && Y>=480. && Y<=660. &&
            Z>=210. && Z<=310. && VX< -60. && std::abs(VY)<60.;
    }

    // The drained pond has a drop here. Turn away from the wall until
    // the capsule is clear of the coping. Exclude corners and the west steps.
    inline int DryWestEdge(double X,double Y,double Z,double Yaw)
    {
        if (X< -3080. || std::abs(Y)>2900.) return -1;
        const auto EdgeCue=WestLip(X,Y,Z,0.,Yaw);
        return EdgeCue.Side<0 ? -1 : (EdgeCue.Side+4)%8;
    }

    // Interpolate the two safe directions across the outside bend.
    // Both components point away from the exposed bed. At the ends
    // the bearing meets the straight banks without a 90 degree turn.
    inline int DryNorthWestTurn(double X,double Y,double Z,double Yaw)
    {
        if (X>=-2900. || X< -3080. || Y<=2900. || Y>3080. ||
            std::max(-X,Y)<2950. || Z<210. || Z>310.) return -1;
        return Guosun::Direction(X+2900.,Y-2900.,Yaw);
    }

    // The other side of the NW turn has a different outward normal.
    // Stop before the north staircase, the corner and the lower basin.
    inline int DryNorthEdge(double X,double Y,double Z,double Yaw)
    {
        if (X< -2900. || X> -900. || Y<2950. || Y>3080. || Z<210. || Z>310.) return -1;
        return Guosun::Direction(0.,1.,Yaw);
    }

    // Match the west lip prompt while the capsule is still supported
    // inside the pool outline. The marked stair has its own guide.
    inline int WestReturn(double X,double Y,double Z,double VX,double Yaw)
    {
        if (X< -3000. || VX<-.01) return -1;
        const auto Cue=WestLip(X,Y,Z,VX,Yaw);
        return Cue.Side<0 ? -1 : (Cue.Side+4)%8;
    }

    // Alert a fast runner before entering the short lift interaction span.
    // The actual E prompt still comes exclusively from Nearby().
    inline bool ApproachingLift(double DX,double DY,double Z,double VX,double VY)
    {
        return Z>=210. && Z<=310. && DX>=-165. && DX<=-40. && std::abs(DY)<580. &&
            std::abs(DY)>160. && VY*DY<0. && std::abs(VY)>=360. && std::abs(VX)<60.;
    }

    // West of the lower lift, the last approach is across the paving.
    // Pick the nearest camera-relative key and leave readiness to Nearby().
    inline int SideLift(double DX,double DY,double Z,double Yaw,bool ReturnLane=false)
    {
        if (DX< -460. || DX>(ReturnLane ? -170. : -200.) ||
            std::abs(DY)>(ReturnLane ? 160. : 135.) ||
            Z<210. || Z>310. || std::hypot(DX,DY)<240.) return -1;
        // At the edge of the lane, keep the across-paving key until E
        // takes over if this ray passes well inside the interaction disk.
        if (ReturnLane && std::abs(DY)>135.)
        {
            const int Key=Guosun::Direction(1.,0.,Yaw);
            const double Angle=(Yaw+45.*Key)*.017453292519943295;
            if (std::abs(DX*std::sin(Angle)-DY*std::cos(Angle))<180.) return Key;
        }
        return Guosun::Direction(-DX,-DY,Yaw);
    }

    // Mirror only the bank eligibility, never the actual position or heading.
    inline double BankStation(double Y,bool South)
    {
        return South && Y< -Edge && Y>=-2950. ? -Y : Y;
    }

    // The water-warning band is wider than the dry path. Keep the
    // warning near the lip or when a key is taking the player eastward.
    inline bool BesideWater(double X,double Y,double VX,double VY,double Yaw)
    {
        if (Y<=420. || Y>2950. || X< -3400. || X> -3250. || VX>=20.) return false;
        return VX< -60. || std::abs(VY)>60. || std::cos(Yaw*.017453292519943295)<.35;
    }

    // When a strafe is carrying us into the warning band, give the
    // retreat key immediately. Preserve the normal heading along the path.
    inline int BankBrake(double X,double Y,double Z,double VX,double VY,double Yaw)
    {
        if (X< -3360. || X> -3000. || std::abs(Y)<=910. || std::abs(Y)>2950. ||
            Z<210. || Z>310. || VX<60. || VX<std::abs(VY)) return -1;
        return Guosun::Direction(-1.,0.,Yaw);
    }

    // The west coping runs along +Y. Its water is east of the path,
    // regardless of the player's strafe or backward movement.
    inline int WaterSide(double X,double Y,double Z,double Yaw)
    {
        if (X< -3400. || X> -3000. || Y<=Edge || Y>2950. || Z<210. || Z>310.) return -1;
        return Guosun::Direction(1.,0.,Yaw);
    }

    // Smallest camera correction to put a WASD axis parallel to the bank.
    // Only offered if neither the direct nor the parallel key is safe yet.
    inline double SouthTurn(double Yaw)
    {
        return std::remainder(90.-Yaw,45.);
    }

    // Project the sideways leg past the terrace corner. Never advise a
    // diagonal back into the wall or beyond the near end of the stone path.
    inline Hint TerraceCorner(double X,double Y,double Z,double Yaw)
    {
        const double Side=std::abs(Y);
        if (X< -4500. || X>=-3670. || Side<900. || Side>1550. || Z<210. || Z>310.)
            return {Leg::None};
        const int Key=Guosun::Direction(1.,0.,Yaw);
        const double A=(Yaw+45.*Key)*.017453292519943295;
        const double End=Side+(Y>0. ? 1. : -1.)*(-3650.-X)*std::tan(A);
        if (End<std::min(Side,910.)-1.e-6 || End>1550.+1.e-6) return {Leg::Align};
        return {Leg::Clear,Key};
    }

    // Coming back from the south, keep the route west of the warning lip.
    // Every possible endpoint of this lane is within 210 cm of the wind eye.
    inline Hint SouthGuide(double X,double Y,double Z,double Yaw)
    {
        if (Y< -2950. || Y>=-910. || X< -3670. || X> -3000. || Z<210. || Z>310.)
            return {Leg::None};
        constexpr double Axis=-3345.,Limit=75.;
        if (std::abs(X-Axis)>Limit)
            return {Leg::Centre,Guosun::Direction(Axis-X,0.,Yaw)};
        // A wrap to 360 degrees leaves a tiny nonzero tangent at the lane boundary.
        const int Key=Linglan::Toward(-910.-Y,Axis-X,90.,Yaw,Limit+1.e-6);
        return Key<0 ? Hint{Leg::Align} : Hint{Leg::Follow,Key};
    }

    // At the north end of the west apron, first leave the flood lip or
    // planting edge. Project the next key to the dry landing at the stair.
    inline Hint Guide(double X,double Y,double Z,double Yaw,bool Stair=false,bool Lip=false)
    {
        // The final 20 cm of dry coping still admits a standing capsule.
        // Return across the path before suggesting any progression along it.
        if (Lip && X> -3020. && X<=-3000. && Y>Edge && Y<=2950. && Z>=210. && Z<=310.)
            return {Leg::Centre,Guosun::Direction(-1.,0.,Yaw)};
        if (X< -3670. || X> -3020. || Y>2950. || Z<210. || Z>310.) return {Leg::None};
        // The third riser ends at X=-3480 and rises 60 cm, above the
        // runner's step height. Line up before reaching the north cheek.
        if (Stair && Y>425. && Y<=1550.)
        {
            constexpr double Axis=-3345.,Limit=40.;
            if (std::abs(X-Axis)>Limit)
                return {X<Axis ? Leg::Clear : Leg::Centre,Guosun::Direction(Axis-X,0.,Yaw)};
            const int Key=Linglan::Toward(Y+470.,X-Axis,-90.,Yaw,Limit+1.e-6);
            return Key<0 ? Hint{Leg::Align} : Hint{Leg::Follow,Key};
        }
        if (Y<=Edge) return {Leg::None};
        if (std::abs(X-Path)>Half) return {Leg::Centre,Guosun::Direction(Path-X,0.,Yaw)};
        const int Key=Linglan::Toward(Y-520.,X-Path,-90.,Yaw,Half+1.e-6);
        return Key<0 ? Hint{Leg::Align} : Hint{Leg::Follow,Key};
    }
}
