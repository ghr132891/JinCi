#include "../../Source/JinCi/Luodi.h"
#include <cassert>
#include <cstdio>
using JinCi::FLuodi;

int main()
{
    for (int Fps : {30,60,120,144})
    {
        const double Dt=1./Fps;
        FLuodi Normal,Quiet;
        assert(!Normal.Launch(17,0,0,-58,0,1,0,false));
        assert(Normal.Launch(17,0,0,-8,0,1,0,false));
        assert(Quiet.Launch(17,0,0,-8,0,1,0,true));
        assert(!Normal.Tick(0.) && !Normal.Tick(-1.) && Normal.Time==0.);
        assert(Normal.Tick(Dt) && Normal.Now.Z>0 && Normal.Now.X>0);
        assert(!Normal.Returning(-1.,0.));
        for (int I=0;I<Fps;++I)
        {
            Normal.Tick(Dt);
            Quiet.Tick(Dt);
            assert(Normal.Now.Z>=0 && Quiet.Now.Z>=0);
        }
        assert(!Normal.Flying() && !Normal.Tick(Dt) && Normal.Now.Z==0);
        assert(Normal.Returning(-1.,0.) && !Normal.Returning(0.,1.) && !Normal.Returning(1.,0.));
        assert(std::abs(Quiet.Now.X/Normal.Now.X-.21)<1.e-6);
        const double X=Normal.Now.X;
        assert(!Normal.Launch(17,0,0,-55,0,1,0,false));
        assert(Normal.Launch(17,0,0,X+8,0,-1,0,false));
        Normal.Tick(1.);
        assert(std::abs(Normal.Now.X)<.001);
        for (double Y : {-540.,-435.,435.})
        {
            FLuodi Edge;
            for (int I=0;I<70;++I)
            {
                const double V=Y== -435. ? -1. : 1.;
                assert(Edge.Launch(I,0,Y,Edge.Now.X,Y+Edge.Now.Y-V*10.,0,V,false));
                Edge.Tick(.12);
                assert(Edge.Now.Z>=0 && Edge.Now.Z<13.);
                Edge.Tick(1.);
                assert(std::hypot(Edge.Now.X,Edge.Now.Y)<=28.001);
                assert(Y< -500. ? Y+Edge.Now.Y<=-538. : std::abs(Y+Edge.Now.Y)<=436.);
            }
        }
        FLuodi Lamp;
        assert(Lamp.Launch(2,-271,-603,-250,-603,-1,0,false));
        Lamp.Tick(1.);
        assert(Lamp.Now.X==0 && Lamp.Now.Z==0);
    }
    puts("PASS Luodi settle, pause, light step, displaced roots, reversal, lamp and curb");
}
