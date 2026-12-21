#include "../../Source/JinCi/Feimo.h"
#include "../../Source/JinCi/Fenshui.h"
#include <cassert>
#include <cstdio>
using JinCi::FFenshui;

int main()
{
    for (int Fps : {30,60,120,144})
    {
        const double Dt=1./Fps;
        FFenshui B;
        for (int I=0; I<=Fps/2; ++I) B.Tick(Dt,-3020.+I*240.*Dt,0.,113.,125.,true);
        assert(B.Active && B.Next==0 && B.Speed>.99);
        for (int I=0; I<5; ++I)
        {
            const auto& H=B.History[I];
            assert(H.Gain>.8 && std::abs(H.X+3020.-22.*(I+1))<.001);
            assert(std::abs(H.Age-(120.-22.*(I+1))/240.)<.001);
        }
        B.Tick(0.,-2900.,0.,113.,125.,true);
        assert(B.Clock>.499 && B.Clock<.501);
        B.Tick(Dt,-2900.-240.*Dt,0.,113.,125.,true);
        assert(B.U<-.99 && B.Next==0 && std::abs(B.History[4].X+2910.)<.001);
        for (int I=0;I<Fps;++I) B.Tick(Dt,B.X,B.Y,113.,125.,true);
        assert(B.Speed<.0001 && B.Active);
        for (const auto& H:B.History) assert(!H.Gain);
        B.Tick(.2,-2900.,80.,113.,125.,true);
        assert(B.Next==4 && B.History[3].Gain>0);
        B.Tick(Dt,2800.,0.,113.,125.,true);
        assert(B.Active && !B.Speed && !B.Travel && !B.Next && !B.History[3].Gain);
        B.Tick(Dt,2800.,0.,113.,120.,true);
        assert(!B.Active);
        B.Tick(Dt,2800.,0.,113.,125.,true);
        B.Tick(0.,2800.,0.,113.,125.,false);
        assert(!B.Active && !B.Depth);
    }
    for (int X : {-2999,-2781,-2500,2500,2781,2999})
        for (int Angle=-360;Angle<=360;++Angle)
        {
            const int Id=JinCi::Feimo::Exit(X,0.,113.,Angle,.2);
            const int Dm=FFenshui::Decimetres(X,Angle,Id);
            assert(Dm>0);
            const double Out=std::abs(std::cos((Angle+45.*Id)*.017453292519943295));
            assert(10.*Dm*Out>=3000-std::abs(X)-.00001);
            assert(10.*(Dm-1)*Out<3000-std::abs(X));
        }
    assert(FFenshui::Decimetres(-3000.+1.e-9,0.,4)==1);
    assert(!FFenshui::Decimetres(3000.,0.,0));
    assert(!FFenshui::Decimetres(2900.,0.,4));
    assert(!FFenshui::Decimetres(2900.,0.,-1));
    puts("PASS world crests, resets, stops, keyboard bearings and stair distance");
}
