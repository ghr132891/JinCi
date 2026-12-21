#pragma once

#include <algorithm>
#include <cmath>

namespace JinCi
{
    // Leaf poses are transient offsets from their fixed, seeded road anchors.
    // Horizontal drag and a ballistic arc are evaluated from elapsed time.
    struct FLuodi
    {
        static constexpr int Width=512;
        struct Pose { double X=0.,Y=0.,Z=0.,Turn=0.; };
        Pose Now,From,To;
        double Time=0.,Duration=0.,Apex=0.,Along=0.,Across=0.;
        bool Flying() const { return Duration>0.; }
        bool Returning(double U,double V) const
        {
            return !Flying() && Now.X*Now.X+Now.Y*Now.Y>9. && Along*U+Across*V<-.65;
        }
        bool Launch(int Id,double RootX,double RootY,double X,double Y,double U,double V,bool Slow)
        {
            const double DX=RootX+Now.X-X,DY=RootY+Now.Y-Y,R=std::hypot(DX,DY);
            if (!(R<58.)) return false;
            const double Weight=1.-R/58.;
            const double Seed=((Id*73+31)%101)*.01;
            const double Impulse=Weight*(.76+.32*Seed)*(Slow ? .21 : 1.);
            const double Out=1./std::max(1.,R);
            From=Now;
            To={};
            To.X=From.X+Impulse*(19.*DX*Out+9.*U);
            To.Y=From.Y+Impulse*(19.*DY*Out+9.*V);
            const double Scale=28./std::max(28.,std::hypot(To.X,To.Y));
            To.X*=Scale;
            To.Y*=Scale;
            // Keep each leaf on its own height band. Avoid the
            // clearance around the stone lantern and the bronze road edge.
            const double Bound=RootY<= -538. ? std::min(28.,-538.-RootY) : 436.-RootY;
            To.Y=std::clamp(To.Y,RootY<= -538. ? -28. : -436.-RootY,Bound);
            if (RootY<= -538. && std::hypot(RootX+To.X+380.,RootY+To.Y+603.)<108.)
                To={From.X,From.Y,0.,0.};
            To.Turn=std::clamp(From.Turn+Impulse*(Seed-.5)*2.28,-1.3,1.3);
            Time=0.;
            Apex=Impulse*(9.+3.*Seed);
            Duration=.11+.36*std::sqrt(Impulse);
            Along=U;
            Across=V;
            return true;
        }
        bool Tick(double Dt)
        {
            if (!(Dt>0.) || !Flying()) return false;
            Time+=Dt;
            if (Time>=Duration)
            {
                Now=To;
                Duration=0.;
                return true;
            }
            const double T=Time/Duration,M=T*(2.-T);
            Now={From.X+(To.X-From.X)*M,From.Y+(To.Y-From.Y)*M,
                 From.Z*(1.-T)+4.*Apex*T*(1.-T),From.Turn+(To.Turn-From.Turn)*M};
            return true;
        }
    };
}
