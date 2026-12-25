#include "../../Source/JinCi/Xiyin.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
int main()
{
    using namespace JinCi::Xiyin;
    for (double x : {-3250.,-3305.,-3345.,-3385.,-3520.})
    {
        assert(BrakeAtNorthStair(x,560.,242.,-600.,0.));
        assert(!BrakeAtNorthStair(x,560.,242.,0.,0.));
        assert(!BrakeAtNorthStair(x,560.,242.,-600.,90.));
        assert(!BrakeAtNorthStair(x,560.,242.,600.,0.));
        assert(!BrakeAtNorthStair(x,-560.,242.,-600.,0.));
        assert(!BrakeAtNorthStair(x,421.,242.,-600.,0.));
        assert(!BrakeAtNorthStair(x,560.,992.,-600.,0.));
    }
    assert(!BrakeAtNorthStair(-3249.,560.,242.,-600.,0.));
    assert(!BrakeAtNorthStair(-3531.,560.,242.,-600.,0.));
    assert(Guide(-3360.,560.,242.,90.,true,true).State==Leg::Follow);
    assert(Guide(-3360.,560.,242.,90.,true,true).Key==4);
    for(int yaw=-180;yaw<180;++yaw)
        for(double x : {-2900.,-2756.5,-900.})
            for(double y : {2950.,2992.5,3080.})
            {
                const int key=DryNorthEdge(x,y,241.34,yaw);
                assert(key>=0 && key<8);
                assert(std::sin((yaw+key*45.)*.017453292519943295)>.92);
                assert(DryWestEdge(x,y,241.34,yaw)==-1);
            }
    for (int yaw=-180;yaw<180;++yaw)
        for (double x : {-3079.,-3010.,-2950.,-2900.1})
            for (double y : {2900.1,2950.,3010.,3079.})
            {
                const int key=DryNorthWestTurn(x,y,242.,yaw);
                if (std::max(-x,y)<2950.) { assert(key==-1); continue; }
                assert(key>=0 && key<8);
                const double a=(yaw+key*45.)*.017453292519943295;
                const double u=x+2900.,v=y-2900.;
                assert(u*std::cos(a)+v*std::sin(a)>.92*std::hypot(u,v));
                assert(DryWestEdge(x,y,242.,yaw)==-1 && DryNorthEdge(x,y,242.,yaw)==-1);
            }
    assert(DryNorthWestTurn(-3000.,3000.,242.,180.)==7);
    assert(DryNorthWestTurn(-3000.,3000.,242.,-90.)==5);
    assert(DryNorthWestTurn(-2900.,3000.,242.,0.)==-1);
    assert(DryNorthWestTurn(-3000.,2900.,242.,0.)==-1);
    assert(DryNorthWestTurn(-3080.1,3000.,242.,0.)==-1);
    assert(DryNorthWestTurn(-3000.,3080.1,242.,0.)==-1);
    assert(DryNorthWestTurn(-3000.,3000.,209.,0.)==-1);
    assert(DryNorthWestTurn(-3000.,3000.,311.,0.)==-1);
    assert(DryNorthEdge(-2756.5,2992.5,241.34,180.)==6);
    assert(DryNorthEdge(-2756.5,2992.5,241.34,135.)==7);
    assert(DryNorthEdge(-2900.1,3000.,242.,0.)==-1);
    assert(DryNorthEdge(-899.9,3000.,242.,0.)==-1);
    assert(DryNorthEdge(-2700.,3080.1,242.,0.)==-1);
    assert(DryNorthEdge(-2700.,2949.9,242.,0.)==-1);
    assert(DryNorthEdge(-2700.,3000.,209.,0.)==-1);
    assert(DryNorthEdge(-2700.,3000.,311.,0.)==-1);
    for (int yaw=-180;yaw<180;++yaw)
        for (double y : {-2900.,-910.,910.,2756.55,2900.})
        {
            const int key=DryWestEdge(-2992.5,y,241.34,yaw);
            assert(key>=0 && key<8);
            const double heading=(yaw+key*45.)*.017453292519943295;
            assert(std::cos(heading)<-.92);
        }
    assert(DryWestEdge(-3072.,2756.,242.,-90.)==6);
    assert(DryWestEdge(-2992.,2756.,242.,-45.)==5);
    assert(DryWestEdge(-2992.,-2756.,242.,45.)==3);
    assert(DryWestEdge(-3080.01,2756.,242.,0.)==-1);
    assert(DryWestEdge(-2949.,2756.,242.,0.)==-1);
    assert(DryWestEdge(-3000.,900.,242.,0.)==-1);
    assert(DryWestEdge(-3000.,2901.,242.,0.)==-1);
    assert(DryWestEdge(-3000.,2756.,209.,0.)==-1);
    assert(DryWestEdge(-3000.,2756.,311.,0.)==-1);
    for (int yaw=-180;yaw<180;++yaw)
        for (double dx : {-460.,-400.,-320.,-240.,-200.})
            for (double dy : {-135.,-70.,0.,70.,135.})
            {
                const auto side=SideLift(dx,dy,242,yaw);
                if (std::hypot(dx,dy)<240.) assert(side==-1);
                else
                {
                    assert(side>=0 && side<8);
                    const auto a=(yaw+side*45.)*.017453292519943295;
                    // One key can reach the lift. Check the closest point
                    // on its forward ray, including diagonal camera yaws.
                    const double t=-dx*std::cos(a)-dy*std::sin(a);
                    assert(t>0 && std::hypot(dx+t*std::cos(a),dy+t*std::sin(a))<240.);
                }
            }
    assert(SideLift(-400,135.1,242,0)==-1);
    for (int yaw=-180;yaw<180;++yaw)
        for (double dx : {-460.,-380.,-300.,-200.,-180.})
            for (double dy : {-160.,-146.,-135.1,135.1,146.,160.})
            {
                const int key=SideLift(dx,dy,242,yaw,true);
                if (std::hypot(dx,dy)<240.) { assert(key==-1); continue; }
                assert(key>=0 && key<8);
                const double angle=(yaw+key*45.)*.017453292519943295;
                assert(dx*std::cos(angle)+dy*std::sin(angle)<0.);
                assert(std::abs(dx*std::sin(angle)-dy*std::cos(angle))<190.);
                if (yaw==0) assert(key==0);
            }
    assert(SideLift(-380,-160.1,242,0,true)==-1);
    assert(SideLift(-380,-146,242,-90,true)==2);
    assert(SideLift(-380,-146,242,90,true)==6);
    assert(SideLift(-380,-146,180,0,true)==-1);
    assert(SideLift(-461,0,242,0)==-1);
    assert(SideLift(-239,0,242,0)==-1);
    assert(SideLift(-400,0,311,0)==-1);
    assert(SideLift(-400,0,209,0)==-1);
    assert(SideLift(-400,0,242,-90)==2 && SideLift(-400,0,242,90)==6);
    assert(PoolCorner(2900,-2900,242,0,0,0).Side==-1);
    assert(PoolCorner(3200,-400,242,0,0,0).Side==-1);
    assert(PoolCorner(3200,-3200,990,0,0,0).Side==-1);
    assert(PoolCorner(3000,-3000,242,0,0,135).Side==0);
    assert(PoolCorner(3000,-2960,242,0,0,90).Side==2);
    assert(PoolCorner(2960,-3000,242,0,0,90).Side==0);
    assert(PoolCorner(3000.0001,-2960,242,0,0,90).Side==2);
    assert(PoolCorner(2960,-3000.0001,242,0,0,90).Side==0);
    assert(!PoolCorner(3000,-2960,242,100,0,90).Retreat);
    assert(!PoolCorner(2960,-3000,242,0,-100,90).Retreat);
    assert(PoolCorner(3070,-3070,242,0,0,225).Side==6);
    assert(PoolCorner(3070,-2960,242,0,0,90).Side==2);
    assert(PoolCorner(2960,-3070,242,0,0,90).Side==0);
    for (int X=2900;X<=3400;X+=25)
        for (int Y=-3400;Y<=-2900;Y+=25)
        {
            const double DX=std::max(0,X-3000), DY=std::min(0,Y+3000);
            const double D=std::hypot(DX,DY);
            if (!D) continue;
            for (int A=-180;A<180;A+=5)
            {
                const auto Cue=PoolCorner(X,Y,242,-DX*100/D,-DY*100/D,A);
                assert(Cue.Side>=0 && Cue.Side<8 && Cue.Retreat);
                const double U=(A+45*((Cue.Side+4)%8))*.017453292519943295;
                assert((DX*std::cos(U)+DY*std::sin(U))/D>.92);
                assert(!PoolCorner(X,Y,242,DX*100/D,DY*100/D,A).Retreat);
                assert(PoolCorner(X,Y,242,0,0,A).Retreat==(D<=120.));
            }
        }
    for (int sx : {-1,1}) for (int sy : {-1,1})
    {
        for (int yaw=-180;yaw<180;yaw+=5)
        {
            const auto diagonal=PoolCorner(3070*sx,3070*sy,242,-80*sx,-80*sy,yaw,true);
            assert(diagonal.Retreat && diagonal.Side==JinCi::Guosun::Direction(-sx,-sy,yaw));
            assert(!PoolCorner(3070*sx,3070*sy,242,90*sx,90*sy,yaw,true).Retreat);
            assert(PoolCorner(3000*sx,2960*sy,242,0,0,yaw,true).Side==JinCi::Guosun::Direction(-sx,0,yaw));
            assert(PoolCorner(2960*sx,3000*sy,242,0,0,yaw,true).Side==JinCi::Guosun::Direction(0,-sy,yaw));
            assert(PoolCorner(2990*sx,2990*sy,242,0,0,yaw,true).Side==-1);
        }
    }
    for (int yaw=-180;yaw<180;++yaw)
    {
        for (int p=2950;p<3000;++p)
        {
            const auto east=InnerRim(p,2756,242,0,0,yaw),north=InnerRim(2756,p,242,0,0,yaw);
            assert(east.Retreat && east.Side==JinCi::Guosun::Direction(-1,0,yaw));
            assert(north.Retreat && north.Side==JinCi::Guosun::Direction(0,-1,yaw));
            assert(!InnerRim(p,2756,242,100,0,yaw).Retreat);
            assert(!InnerRim(2756,p,242,0,100,yaw).Retreat);
            assert(InnerRim(p,p,242,0,0,yaw).Side==JinCi::Guosun::Direction(-1,-1,yaw));
        }
    }
    for (int yaw=-180;yaw<180;++yaw)
    {
        for (int x=-2940;x<=-900;x+=17)
        {
            const auto side=JinCi::Guosun::Direction(0,-1,yaw);
            const auto near=PoolCorner(x,3095,242,-420,-420,yaw,true,true,true);
            assert(near.Side==side && near.Retreat);
            const auto lip=InnerRim(x,2992,242,0,0,yaw,true);
            assert(lip.Side==side && lip.Retreat);
            assert(!InnerRim(x,2992,242,0,130,yaw,true).Retreat);
            assert(!PoolCorner(x,3095,242,0,130,yaw,true,true,true).Retreat);
        }
    }
    assert(InnerRim(-2990,2990,242,0,0,0,true).Side==7);
    assert(InnerRim(-2995,2980,242,0,0,0,true).Side==-1);
    assert(InnerRim(-899,2995,242,0,0,0,true).Side==-1);
    assert(PoolCorner(-899,3060,242,0,0,0,true,true,true).Side==-1);
    assert(PoolCorner(-3050,2500,242,0,0,0,true,true,true).Side==-1);
    assert(PoolCorner(-2940,3100,990,0,0,0,true,true,true).Side==-1);
    for (int sign=-1;sign<=1;sign+=2)
    {
        for (int yaw=-180;yaw<180;++yaw)
        {
            const auto side=JinCi::Guosun::Direction(1,0,yaw);
            const auto stair=StairLip(-3070.,sign*560.,242.,0.,yaw);
            assert(stair.Retreat && stair.Side==side);
            assert(StairLip(-3210.,sign*480.,242.,60.,yaw).Side==side);
            assert(StairLip(-3120.,sign*660.,210.,0.,yaw).Side==side);
            for (double x : {-3070.,-3121.,-3211.,-3249.})
            {
                const auto moving=StairLip(x,sign*560.,242.,-25.,yaw);
                assert(moving.Side==side && !moving.Retreat);
            }
            assert(!StairLip(-3121.,sign*560.,242.,0.,yaw).Retreat);
            assert(StairLip(-3250.,sign*560.,242.,0.,yaw).Side==-1);
            assert(StairLip(-2949.,sign*560.,242.,0.,yaw).Side==-1);
            assert(StairLip(-3070.,sign*479.,242.,20.,yaw).Side==-1);
            assert(StairLip(-3070.,sign*661.,242.,20.,yaw).Side==-1);
            assert(StairLip(-3070.,sign*560.,190.,20.,yaw).Side==-1);
            const auto lip=WestLip(-2992.5,sign*2756,241,0,yaw);
            assert(lip.Side==side && lip.Retreat);
            assert(WestReturn(-2992.5,sign*2756,241,0,yaw)==(side+4)%8);
            assert(WestReturn(-2992.5,sign*2756,241,-120,yaw)==-1);
            assert(WestReturn(-3001,sign*2756,241,90,yaw)==-1);
            assert(WestReturn(-2992.5,sign*750,241,0,yaw)==-1);
            assert(WestReturn(-2992.5,sign*2995,241,0,yaw)==-1);
            assert(!WestLip(-2992.5,sign*2756,241,-120,yaw).Retreat);
            assert(!WestLip(-3210,sign*910,242,0,yaw).Retreat);
            assert(WestLip(-3210,sign*910,242,80,yaw).Retreat);
        }
        assert(ApproachingLift(-122,sign*400,242,0,-600*sign));
        assert(!ApproachingLift(-122,sign*400,242,0,600*sign));
        assert(!ApproachingLift(80,sign*400,242,0,-600*sign));
        assert(!ApproachingLift(-180,sign*400,242,0,-600*sign));
        assert(!ApproachingLift(-122,sign*400,242,0,-150*sign));
        assert(!ApproachingLift(-122,sign*400,242,100,-600*sign));
        assert(!ApproachingLift(-122,sign*580,242,0,-600*sign));
        assert(WestLip(-3250,sign*2310,242,90,0).Side==-1);
        assert(WestLip(-3040,sign*909,242,90,0).Side==-1);
        assert(WestLip(-2992,sign*2995,242,90,0).Side==-1);
        assert(WestLip(-2992,sign*2960,242,90,0).Side>=0);
        assert(WestLip(-2949,sign*2300,242,90,0).Side==-1);
        assert(WestLip(-3040,sign*1500,311,90,0).Side==-1);
    }
    assert(InnerRim(2999,899,242,0,0,0).Side==-1);
    assert(InnerRim(2999,2756,92,0,0,0).Side==-1);
    assert(InnerRim(2949,2756,242,0,0,0).Side==-1);
    assert(InnerRim(3000,2756,242,0,0,0).Side==-1);
    assert(InnerRim(-2999,2756,242,0,0,0).Side==-1);
    assert(PoolCorner(3095,899,242,0,0,90,true,true).Side==-1);
    assert(PoolCorner(899,3095,242,0,0,0,true,true).Side==-1);
    assert(PoolCorner(3095,2520,242,0,600,90,true).Side==-1);
    for (int t=900;t<=3000;++t)
    {
        const auto east=PoolCorner(3095,t,242,0,600,90,true,true);
        const auto north=PoolCorner(t,3095,242,600,0,0,true,true);
        assert(east.Side==2 && east.Retreat && north.Side==6 && north.Retreat);
        assert(!PoolCorner(3095,t,242,600,0,90,true,true).Retreat);
        assert(!PoolCorner(t,3095,242,0,600,0,true,true).Retreat);
        assert(PoolCorner(3300,t,242,-600,0,90,true,true).Retreat);
        assert(!PoolCorner(3300,t,242,0,600,90,true,true).Retreat);
    }
    for (int Y : {-1850,1850})
    {
        assert(BankBrake(-3357,Y,242,273,0,90)==2);
        assert(BankBrake(-3357,Y,242,273,0,-90)==6);
        assert(BankBrake(-3357,Y,242,0,600,90)==-1);
        assert(BankBrake(-3210,Y,242,-530,0,90)==-1);
        assert(BankBrake(-3361,Y,242,273,0,90)==-1);
        assert(BankBrake(-3190,Y,990,273,0,90)==-1);
        for (int A=-180;A<=180;++A)
        {
            const int K=BankBrake(-3330,Y,242,440,170,A);
            assert(K>=0 && K<8 && std::cos((A+45.*K)*.017453292519943295)<-.92);
        }
    }
    assert(BankBrake(-3320,0,242,273,0,90)==-1);
    assert(Guide(-3007,1850,242,90,true).State==Leg::None);
    assert(Guide(-3007,1850,242,90,true,true).Key==2);
    assert(Guide(-3007,1850,242,-90,true,true).Key==6);
    for (int A=-180;A<=180;++A)
    for (int X=-3020;X<=-3000;++X)
    {
        const auto H=Guide(X,1850,242,A,true,true);
        assert(H.State==Leg::Centre && H.Key>=0 && H.Key<8);
        assert(std::cos((A+45.*H.Key)*.017453292519943295)<-.92);
    }
    assert(Guide(-2999,1850,242,0,true,true).State==Leg::None);
    assert(Guide(-3010,1850,700,0,true,true).State==Leg::None);
    assert(Guide(-3010,0,242,0,true,true).State==Leg::None);
    assert(TerraceCorner(-3970.,910.,242.,-90.).Key==2);
    assert(TerraceCorner(-3970.,-910.,242.,90.).Key==6);
    assert(TerraceCorner(-3970.,910.,242.,-102.).State==Leg::Align);
    assert(TerraceCorner(-3670.,910.,242.,-90.).State==Leg::None);
    assert(TerraceCorner(-3970.,880.,242.,-90.).State==Leg::None);
    assert(TerraceCorner(-3970.,910.,502.,-90.).State==Leg::None);
    for (int S : {-1,1})
    for (int Y=900;Y<=1550;Y+=10)
    for (int X=-4500;X< -3670;X+=41)
    for (int A=-180;A<180;++A)
    {
        auto H=TerraceCorner(X,Y*S,242.,A);
        double Yaw=A;
        if (H.State==Leg::Align)
        {
            Yaw+=SouthTurn(Yaw);
            H=TerraceCorner(X,Y*S,242.,Yaw);
        }
        assert(H.State==Leg::Clear && H.Key>=0 && H.Key<8);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        const double End=Y+S*(-3650.-X)*std::tan(R);
        assert(std::cos(R)>.92 && End>=std::min(910,Y)-.0001 && End<=1550.0001);
    }
    assert(SouthTurn(75.)==15. && SouthTurn(105.)==-15.);
    assert(SouthTurn(-105.)==15. && SouthTurn(-75.)==-15.);
    assert(SouthTurn(67.5)==22.5 && SouthTurn(112.5)==-22.5);
    assert(SouthGuide(-3380,-1850,242,90).Key==0);
    assert(SouthGuide(-3380,-1850,242,-90).Key==4);
    assert(SouthGuide(-3126,-1850,242,90).Key==2);
    assert(SouthGuide(-3380,-910,242,90).State==Leg::None);
    assert(SouthGuide(-3380,-2951,242,90).State==Leg::None);
    assert(SouthGuide(-3380,-1850,920,90).State==Leg::None);
    for (int A=-180; A<180; ++A)
    for (int X=-3670; X<=-3000; X+=10)
    for (int Y=-2950; Y< -910; Y+=85)
    {
        const auto H=SouthGuide(X,Y,242,A);
        if (H.Key<0)
        {
            const double Turn=SouthTurn(A);
            assert(H.State==Leg::Align && std::abs(Turn)>0. && std::abs(Turn)<=22.5);
            const auto Fixed=SouthGuide(X,Y,242,A+Turn);
            assert(Fixed.State==Leg::Follow && Fixed.Key>=0);
            continue;
        }
        const double R=(A+45.*H.Key)*.017453292519943295;
        if (H.State==Leg::Centre) assert((-3345.-X)*std::cos(R)>0.);
        else
        {
            assert(H.State==Leg::Follow && std::sin(R)>.65);
            const double End=X+(-910.-Y)*std::cos(R)/std::sin(R);
            assert(End>=-3420.001 && End<=-3269.999 && std::abs(End+3210.)<240.);
        }
    }
    for (int X=-3385;X<=-3305;X+=5)
    for (int Y=430;Y<=2950;Y+=35)
    for (int A=-180;A<180;++A)
    {
        const auto H=Guide(X,Y,242.,A,true);
        if (H.State!=Leg::Align) continue;
        const double Delta=SouthTurn(A);
        assert(std::abs(Delta)>0. && std::abs(Delta)<=22.5);
        const auto Fixed=Guide(X,Y,242.,A+Delta,true);
        assert(Fixed.State==Leg::Follow && Fixed.Key>=0);
    }
    assert(Guide(-3370,2700,242,-90).Key==0);
    assert(Guide(-3370,2700,242,90).Key==4);
    assert(Guide(-3100,1400,242,90).Key==2);
    assert(Guide(-3370,2700,242,75).State==Leg::Align);
    assert(Guide(-3370,Edge,242,-90).State==Leg::None);
    assert(Guide(-3370,2200,900,-90).State==Leg::None);
    assert(Guide(-2990,2300,242,0).State==Leg::None);
    assert(Guide(-3890,2400,242,0).State==Leg::None);
    assert(BesideWater(-3363.,1850.,0.,-600.,90.));
    assert(BesideWater(-3363.,530.,0.,-600.,90.));
    assert(!BesideWater(-3363.,530.,0.,0.,0.));
    assert(!BesideWater(-3363.,1850.,21.,-500.,180.));
    assert(!BesideWater(-3200.,1850.,-600.,0.,180.));
    assert(!BesideWater(-3310.,300.,0.,500.,90.));
    assert(WaterSide(-3110,1850,242,90)==6);
    assert(WaterSide(-3110,1850,242,-90)==2);
    assert(WaterSide(-3110,1850,242,180)==4);
    assert(WaterSide(-3110,1850,242,0)==0);
    assert(WaterSide(-2999,1850,242,0)==-1);
    assert(BankStation(-2951,true)==-2951 && BankStation(-2950,true)==2950);
    assert(BankStation(-705,true)==-705 && BankStation(-706,true)==706);
    assert(BankStation(-1850,false)==-1850 && BankStation(1850,true)==1850);
    assert(WaterSide(-3110,BankStation(-1850,true),242,90)==6);
    assert(WaterSide(-3500,1850,242,0)==-1);
    assert(WaterSide(-3110,Edge,242,0)==-1);
    assert(WaterSide(-3110,2951,242,0)==-1);
    assert(WaterSide(-3110,1850,940,0)==-1);
    for (int A=-360;A<=360;++A)
    {
        const int Side=WaterSide(-3110,1850,242,A);
        assert(Side>=0 && Side<8 && std::cos((A+Side*45)*.017453292519943295)>.92);
    }
    assert(Guide(-3483,1200,242,-90).Key==0);
    assert(Guide(-3483,1200,242,-90,true).Key==2);
    assert(Guide(-3473,1200,242,-90).Key==0);
    assert(Guide(-3473,1200,242,-90,true).State==Leg::Clear);
    assert(Guide(-3473,1200,242,-90,true).Key==2);
    assert(Guide(-3473,620,242,90,true).Key==6);
    assert(Guide(-3380,620,242,-90,true).Key==0);
    assert(Guide(-3483,460.23,242,-90,true).State==Leg::Clear);
    assert(Guide(-3483,460.23,242,-90,true).Key==2);
    assert(Guide(-3380,425,242,-90,true).State==Leg::None);
    assert(Guide(-3380,500,420,-90,true).State==Leg::None);
    for (int X=-3670;X<=-3020;X+=5)
    for (int Y=426;Y<=1550;Y+=19)
    for (int A=-180;A<180;++A)
    {
        const auto Hint=Guide(X,Y,242,A,true);
        const double R=(A+45.*Hint.Key)*.017453292519943295;
        if (Hint.State==Leg::Follow)
        {
            const double End=X+(-470.-Y)*std::cos(R)/std::sin(R);
            assert(std::sin(R)<-.65 && End>=-3385.001 && End<=-3304.999);
        }
        else if (Hint.State==Leg::Clear || Hint.State==Leg::Centre)
            assert((-3345.-X)*std::cos(R)>0.);
        else assert(Hint.State==Leg::Align && Hint.Key<0);
    }
    int Safe=0;
    for (int X=-3670;X<=-3020;X+=5)
    for (int Y=706;Y<=2950;Y+=37)
    for (int A=0;A<360;A+=2)
    {
        const auto Hint=Guide(X,Y,242,A);
        if (Hint.Key<0) { assert(Hint.State==Leg::Align); continue; }
        const double R=(A+45.*Hint.Key)*.017453292519943295;
        if (Hint.State==Leg::Centre)
        {
            assert((Path-X)*std::cos(R)>0.);
            assert(std::abs((Path-X)*std::tan(R))<160.);
        }
        else
        {
            assert(std::sin(R)<-.65);
            const double End=X+(520.-Y)*std::cos(R)/std::sin(R);
            assert(std::abs(End-Path)<Half+.001);
        }
        ++Safe;
    }
    std::printf("Xiyin %d safe heading and position combinations\n",Safe);
}
