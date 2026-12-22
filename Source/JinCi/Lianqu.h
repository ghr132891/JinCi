#pragma once
#include <cmath>

namespace JinCi::Lianqu
{
    // In centimetres relative to the pool centre. Keep each half-way
    // boundary outside the 108 cm local reflection of either flower.
    struct Site { double X,Y,Scale,Angle; };
    struct Bed { double X,Y,HalfX,HalfY; Site Rafts[5]; };
    inline constexpr Bed Beds[]={
        {-22600.,1020.,1390.,305.,{
            {-922.,113.,.74,1.7},{-677.,58.,1.05,4.4},{-136.,-126.,.64,2.2},
            {384.,-88.,1.21,.67},{616.,43.,.81,5.5}}},
        {-22600.,-1020.,1390.,305.,{
            {-898.,-26.,1.10,2.7},{-352.,-132.,.71,4.8},{-122.,-96.,.94,.18},
            {272.,114.,.85,3.7},{919.,-37.,1.19,1.27}}},
        {-12650.,1110.,2205.,422.5,{
            {-1735.,-131.,1.12,1.95},{-1468.,-57.,.69,4.16},{-333.,197.,.87,5.62},
            {1019.,-208.,.76,2.52},{1276.,-139.,1.25,.43}}},
        {-12650.,-1110.,2205.,422.5,{
            {-1542.,110.,.81,2.2},{-820.,-218.,.95,.79},{188.,-133.,1.20,3.68},
            {466.,-204.,.67,4.9},{1528.,163.,1.03,1.32}}}
    };

    inline const Bed* Find(double X,double Y,double Width,double Height)
    {
        for (const auto& B:Beds)
            if (B.X==X && B.Y==Y && B.HalfX*2.==Width && B.HalfY*2.==Height) return &B;
        return nullptr;
    }
}
