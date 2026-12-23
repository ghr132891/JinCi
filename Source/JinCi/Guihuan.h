#pragma once
#include "Guosun.h"

namespace JinCi::Guihuan
{
    enum class Leg { None, Axis, Ring, Lane, Lamp, Shore, Window };
    struct Hint { Leg Path=Leg::None; int Key=-1; double Turn=0.,Travel=0.; };

    // Direction keys change at each 45-degree sector. While the camera
    // sweeps across several sectors, keep the destination visible on its own.
    struct LookMotion
    {
        double Previous=0., Hold=0.;
        bool Started=false;

        void Observe(double Yaw,double Seconds)
        {
            const double Angle=std::abs(std::remainder(Yaw-Previous,360.));
            if (!Started || Seconds<=0. || Seconds>.25) Hold=0.;
            else if (Angle>80.*Seconds) Hold=.062;
            else Hold=Hold>Seconds ? Hold-Seconds : 0.;
            Previous=Yaw;
            Started=true;
        }

        static bool FromLamp(double X,double Y)
        {
            return X>=-10800. && X< -9750. && std::abs(Y)<=200.;
        }

        bool Changing(Leg Path,bool Returning=false) const
        {
            return Hold>0. && (Path==Leg::Shore || Path==Leg::Lamp || (Returning && Path==Leg::Ring));
        }
    };

    // Back out of the window recess before cutting across the line of
    // columns. Outside that gap keep the existing approach from the lamps.
    inline Hint FromWindow(double X,double Y,double Yaw,bool Rear=false)
    {
        const double Side=std::abs(Y);
        if (X< -7350. || X> -6600. || Side<=350. || Side>950.) return {};
        bool Out=X> -6950.;
        bool Widen=false;
        if (Out && X> -6915. && Side<590.)
        {
            if (!Rear) return {};
            // At the back of a 98.28 cm square post keep the 35 cm capsule
            // on the door side until its straight path to the ring is clear.
            Out=X<=-6814.;
            Widen=!Out && X< -6722. && Side>482.;
        }
        const double Aim=Widen ? Y : -Y;
        const double Target=Out ? 180. : Aim<0. ? -90. : 90.;
        const int Key=Guosun::Direction(Out ? -1. : 0.,Out ? 0. : Aim,Yaw);
        const double Turn=std::remainder(Target-Yaw-45.*Key,360.);
        const double Margin=Rear && X> -6915. && Side<590. ? 1. : 4.;
        return {Out ? Leg::Lane : Widen ? Leg::Window : Leg::Axis,std::abs(Turn)<=Margin ? Key : -1,Turn};
    }

    // Join the central avenue between the two pairs of stone lamps before
    // turning towards the ring. A diagonal shortcut clips the lamp at -7870.
    inline Hint Guide(double X,double Y,double Yaw,double RingX,bool AtDoor=false,double Rise=0.,bool StoneBeds=false,
                      bool PoolEnd=false,bool LampEdge=false,bool AtFlank=false,bool AlongPool=false)
    {
        // The last lamp pair is at Y=+/-603, the pillars at +/-482.
        // Keep the diagonal return inside them, including a short overshoot.
        const bool Apron=AtDoor && X> -8650. && X<=RingX+390. && std::abs(Y)<=350.;
        // Follow the clear strip between the end stones and the root bed.
        // Stop just behind the lamp, where the eastward prompt takes over.
        if (AlongPool && X>=-10390. && X<=-10315. && std::abs(Y)>755. && std::abs(Y)<=1510.)
        {
            const double Target=Y>0. ? -90. : 90.;
            const int Key=Guosun::Direction(0.,-Y,Yaw);
            const double Delta=std::remainder(Target-Yaw-45.*Key,360.);
            const double Angle=Delta*.017453292519943295;
            const double Travel=std::abs(Y)-740.;
            const double End=X+(Y>0. ? -1. : 1.)*Travel*std::tan(Angle);
            if (std::abs(Delta)>5. || End< -10390.-1.e-6 || End> -10315.+1.e-6)
                return {Leg::Shore,-1,Delta};
            return {Leg::Shore,Key,0.,Travel/std::cos(Angle)};
        }
        // Clear the lamp at (-10300, +/-603) before crossing its line.
        // Beyond the lamp the inner avenue is already safe to walk across.
        // Standing behind a lamp, clear its entire plinth before turning
        // inwards. Keep the full strafe in the gap below the planted bed.
        if (LampEdge && X>=-10390. && X< -10205. && std::abs(Y)>=700. && std::abs(Y)<=755.)
        {
            const int Key=Guosun::Direction(1.,0.,Yaw);
            const double Delta=std::remainder(-Yaw-45.*Key,360.);
            const double Travel=-10185.-X;
            const double End=std::abs(Y-Travel*std::tan(Delta*.017453292519943295));
            if (std::abs(Delta)>5. || End<700.-1.e-6 || End>755.+1.e-6)
                return {Leg::Lamp,-1,Delta};
            return {Leg::Lamp,Key,0.,Travel/std::cos(Delta*.017453292519943295)};
        }
        // Beside the lamp, keep the capsule on its current side until
        // it has passed the inner edge. 23.5 cm plinth + 35 cm capsule.
        const bool Flank=AtFlank && X>=-10800. && X< -10205. && std::abs(Y)<700. &&
            (std::abs(Y)<=510. || (X>=-10390. && std::abs(X+10300.)>=75.));
        const bool Corner=Flank || (PoolEnd && X< -9750. && X>=-10800. &&
            std::abs(Y)<=(X>=-10205. ? 755. : 400.));
        if ((!Corner && X< -9750.) || (!Apron && X>RingX+265.) || std::abs(Y)>1900.) return {};
        const bool Axis=!Apron && std::abs(Y)>200.;
        if (Axis && X> -8650.) return {};
        // Leave room for the capsule and a step of coasting at both rock groups.
        const bool Between=StoneBeds && !Corner && Axis && std::abs(Y)>650.;
        const double Offset=X+9200.;
        if (Between && std::abs(Offset)>335.)
        {
            const int Key=Guosun::Direction(-Offset,0.,Yaw);
            const double Delta=std::remainder((Offset>0. ? 180. : 0.)-Yaw-45.*Key,360.);
            // Do not send the player back across the 19 m handoff while
            // still outside the gate guide's 3.5 m half-width.
            const double Travel=std::abs(Offset)-300.;
            const double Drift=Travel*std::sin((Yaw+45.*Key)*.017453292519943295);
            if (std::abs(Delta)>4. || std::abs(Y+Drift)>1900.+1.e-6)
                return {Leg::Lane,-1,Delta};
            return {Leg::Lane,Key,0.,Travel};
        }
        const double DX=Axis ? 0. : RingX-X;
        const double DY=-Y;
        const int K=Guosun::Direction(DX,DY,Yaw);
        constexpr double Rad=.017453292519943295;
        const double A=(Yaw+45.*K)*Rad;
        const double C=std::cos(A),S=std::sin(A);
        const double Turn=std::remainder(std::atan2(DY,DX)/Rad-Yaw,45.);
        if (Axis)
        {
            const double End=X+DY*C/S;
            const double Limit=Between ? 335. : 550.;
            if (Flank && std::abs(Y)>510.)
            {
                const double Clear=X+(End-X)*(1.-510./std::abs(Y));
                if (Clear< -10390.-1.e-6 || (X< -10300. ? Clear> -10375.+1.e-6 : Clear< -10225.-1.e-6))
                    return {Leg::Axis,-1,Turn};
            }
            const double West=Corner ? (std::abs(Y)>400. && !Flank ? -10205. : -10800.) : -9200.-Limit;
            if (End<West-1.e-6 || End> -9200.+Limit+1.e-6) return {Leg::Axis,-1,Turn};
            return {Leg::Axis,K,0.,DY/S};
        }
        // Match the strict, three-dimensional interaction test at the doors.
        const double Dist2=DX*DX+DY*DY;
        if (Apron ? Dist2+Rise*Rise<265.*265. : Dist2<=265.*265.) return {};
        const double Across=DX*S-DY*C;
        if (std::abs(Across)>205.) return {Leg::Ring,-1,Turn};
        // Target 35 cm inside the actual 265 cm E interaction radius.
        return {Leg::Ring,K,0.,DX*C+DY*S-std::sqrt(230.*230.-Across*Across)};
    }
}
