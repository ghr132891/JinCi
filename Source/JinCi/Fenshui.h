#pragma once
#include <algorithm>
#include <cmath>

namespace JinCi
{
    struct FFenshui
    {
        struct Trace { double X=0.,Y=0.,Age=0.,Gain=0.; };
        Trace History[5]{};
        bool Active=false;
        double X=0.,Y=0.,Clock=0.,Depth=0.,U=1.,V=0.,Speed=0.,Travel=0.;
        int Next=0;

        // The projected distance follows the actual keyboard octant selected
        // by Feimo::Exit. Round up, so an immersed player never sees zero.
        static int Decimetres(double AtX,double Yaw,int Key)
        {
            const double D=3000.-std::abs(AtX);
            if (Key<0 || Key>7 || !(D>0. && D<=570.)) return 0;
            const double Out=(AtX>0 ? 1. : -1.)*std::cos((Yaw+45.*Key)*.017453292519943295);
            return Out>=.55 ? std::max(1,int(std::ceil(D/(10.*Out)-1.e-8))) : 0;
        }
        void Tick(double Dt,double AtX,double AtY,double AtZ,double Level,bool Contact)
        {
            const double DepthCm=Level-AtZ+90.;
            if (!Contact || !(Level>120. && DepthCm>5. && DepthCm<177.))
            {
                *this={};
                return;
            }
            if (!(Dt>0.)) return;
            Depth=std::clamp(DepthCm/120.,.0,1.);
            const double DX=AtX-X,DY=AtY-Y;
            const double Span=std::hypot(DX,DY);
            if (!Active || Span>96.)
            {
                *this={};
                Depth=std::clamp(DepthCm/120.,.0,1.);
                Active=true;
                X=AtX;
                Y=AtY;
                return;
            }
            Clock+=Dt;
            for (auto& H:History)
                if (H.Gain>0. && (H.Age+=Dt)>=.57) H={};
            const double K=std::min(1.,Span/(240.*Dt));
            Speed+=(K-Speed)*(1.-std::exp(-Dt*19.));
            if (Span>.01)
            {
                U=DX/Span;
                V=DY/Span;
                // Resample by distance rather than frame count. Preserve
                // the crest's age even when two intervals fit into a frame.
                for (double S=22.-Travel; S<=Span; S+=22.)
                {
                    const double Age=Dt*(1.-S/Span);
                    History[Next]={X+U*S,Y+V*S,Age,K*(.33+.67*Depth)};
                    Next=(Next+1)%5;
                }
                Travel=std::fmod(Travel+Span,22.);
            }
            X=AtX;
            Y=AtY;
        }
    };
}
