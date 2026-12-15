#pragma once
#include "CoreMinimal.h"

namespace JinCiGarden
{
    // Shared by the placed trees and the worker-generated roots. Positions
    // are relative to the paving plane, before the trunk's 2 cm burial.
    constexpr int32 CypressCount=20;
    inline FVector CypressPlace(int32 Id,bool Taigen)
    {
        static const FVector Points[]={
            {-28730,1710,0},{-26124,1855,0},{-23530,1587,0},{-21495,1792,0},
            {-14660,1920,0},{-11030,1835,0},{-15160,3700,0},{-10210,3700,0},
            {-15100,6865,0},{-10200,6832,0}};
        static_assert(UE_ARRAY_COUNT(Points)*2==CypressCount);
        const double SideSign=Id<10 ? -1. : 1.;
        const FVector& P=Points[Id%10];
        // Leave room for the existing buttress mesh beside the channel and the third pool.
        const double X=Taigen && Id==1 ? -26027. : Taigen && Id==9 ? -10080. : P.X+SideSign*91.;
        return {X,P.Y*SideSign,0};
    }

    inline double CypressScale(int32 Id) { return .69+.06*((Id*3)%7); }
}
