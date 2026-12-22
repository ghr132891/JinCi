#pragma once
#include "Guosun.h"

namespace JinCi::Liangcai
{
    enum class Step { None, Centre, Behind, Approach, Wait };
    struct Cue { Step What; int Key=-1; int Target=-1; };

    // Local X about the midpoint of the two guardians, Y relative to
    // their backs. Never send a player across the front of a ringing bell.
    inline Cue Guide(double X,double Y,double Yaw,double Half,int Live,int Sounding)
    {
        if (!Live || Half<180. || std::abs(X)>Half+148. || Y< -480. || Y>418.)
            return {Step::None};
        if (Y<64. && std::abs(X)>85.)
            return {Step::Centre,Guosun::Direction(-X,0,Yaw)};
        if (Y<64.)
        {
            const int K=Guosun::Direction(-X,109.-Y,Yaw);
            const double A=(Yaw+K*45.)*.017453292519943295;
            if (std::sin(A)<=.01) return {Step::Behind};
            const double End=X+(109.-Y)*std::cos(A)/std::sin(A);
            return {Step::Behind,std::abs(End)<Half-92. ? K : -1};
        }
        const int Free=Live&~Sounding;
        if (!Free) return {Step::Wait};
        const int Id=Free==3 ? int(X>0.) : int(Free==2);
        const double DX=(Id ? Half : -Half)-X,DY=104.-Y;
        if (std::hypot(DX,DY)<34.) return {Step::Wait};
        const int K=Guosun::Direction(DX,DY,Yaw);
        const double A=(Yaw+K*45.)*.017453292519943295;
        const double Run=DX*std::cos(A)+DY*std::sin(A);
        const double End=Y+Run*std::sin(A);
        const double Offset=DX-Run*std::cos(A);
        // The interaction is a 175 cm half-disc. Re-evaluate on every
        // step, keeping a margin both behind the target and at its edge.
        return {Step::Approach,End>=64. && std::hypot(End,Offset)<164. ? K : -1,Id};
    }
}
