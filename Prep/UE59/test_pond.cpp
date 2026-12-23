#include "FishPondRules.h"
#include "../../Source/JinCi/BridgeGuide.h"
#include "../../Source/JinCi/PondWake.h"
#include "../../Source/JinCi/SiltTrail.h"
#include "../../Source/JinCi/Shiyin.h"
#include <cstdio>
using namespace JinCi;
using A = PondAction;
using P = PondPhase;
#define CHECK(condition) do { if (!(condition)) { std::fprintf(stderr, "FAIL line %d: %s\n", __LINE__, #condition); return 1; } ++checks; } while (false)

int main()
{
    int checks = 0;
    for (int Side : {-1,1})
        for (int Channel=0;Channel<3;++Channel)
            for (int Fps : {30,60,120,144})
            {
                const double X=FShequ::Centre(Channel),Bank=X+Side*150.;
                const float Dt=1.f/Fps,Dry[2]{},Left[]={1.f,0.f};
                FShiyin S;
                S.Road(Dt,X,0,Dry);
                CHECK(!S.Avenue && !S.Active());
                S.Road(Dt,X,0,Left);
                S.Road(Dt,X+Side*100.,0,Dry);
                S.Road(Dt,Bank,0,Dry);
                CHECK(S.Avenue && S.Damp[0]>.9 && S.Damp[1]==0);
                CHECK(S.Pave(1,Bank,0,0)<0 && S.Pave(0,Bank,451,0)<0);
                CHECK(S.Pave(0,X+Side*142.,0,0)<0 && !S.Trail.Active());
                CHECK(S.Pave(0,Bank,0,0)==0 && S.Pave(0,Bank,0,0)<0);
                CHECK(S.Stones[0].Low==(Side>0 ? -4.f : -21.f));
                CHECK(S.Stones[0].High==(Side>0 ? 21.f : 4.f));
                const float Film=S.Damp[0];
                S.Road(0,X+600.,0,Dry);
                CHECK(S.Trail.Marks[0].Age==0 && Film==S.Damp[0]);
                for (int i=0;i<Fps/3;++i) S.Road(Dt,Bank,0,Dry);
                S.Trail.Held[0]=false;
                CHECK(S.Pave(0,Bank+80.*Side,0,0)==1);
                CHECK(S.Stones[1].Moisture<S.Stones[0].Moisture);
                for (int i=0;i<Fps*4;++i) S.Road(Dt,Bank,0,Dry);
                CHECK(!S.Active() && !S.Avenue);
                S.Road(Dt,X,0,Left);
                S.Road(Dt,X+1200.,0,Dry);
                CHECK(!S.Active() && S.Pave(0,Bank,0,0)<0);
            }
    for (int Side : {-1,1})
    {
        FShiyin S;
        S.Advance(.03f,Side*3300,0,-Side*360,false,false,false,true);
        CHECK(!S.Returning && !S.Active());
        S.Advance(.03f,Side*3125,0,-Side*360,false,false,true,true);
        CHECK(!S.Returning && S.Water==1);
        S.Advance(.03f,Side*2970,0,-Side*240,false,true,false,false);
        CHECK(!S.Returning && S.Water==1);
        S.Advance(.03f,Side*3010,0,Side*240,true,false,true,true);
        CHECK(S.Returning && S.Water==1);
        S.Advance(.1f,Side*3300,0,Side*240,false,false,false,true);
        CHECK(S.Returning && S.Water>.9f && S.Water<1);
        CHECK(S.Trail.Plant(1,true,Side*3300,0,0)==0);
        S.Advance(0,Side*3300,0,-Side*240,false,false,false,true);
        CHECK(S.Returning && S.Trail.Marks[0].Age==0);
        S.Advance(.03f,Side*3290,0,-Side*240,false,false,false,true);
        CHECK(!S.Returning && S.Active());
        S.Advance(2.2f,Side*3510,0,0,false,false,false,false);
        CHECK(!S.Returning && S.Water==0 && S.Trail.Active());
        S.Advance(1.4f,Side*3510,0,0,false,false,false,false);
        CHECK(!S.Active());
        S.Advance(.03f,Side*3010,0,Side*240,true,false,true,true);
        S.Advance(.03f,-Side*3300,0,0,false,false,false,true);
        CHECK(!S.Returning && !S.Active());
    }
    {
        FSiltTrail T;
        CHECK(!T.Active());
        CHECK(T.Plant(0,true,123,456,1.f)==0 && T.Active());
        CHECK(T.Plant(0,true,124,468,1.f)==-1);
        T.Tick(0);
        CHECK(T.Marks[0].Age==0 && T.Marks[0].X==123);
        CHECK(T.Plant(0,false,0,0,0)==-1 && T.Plant(0,true,123,467,1.f)==-1);
        T.Tick(.20f);
        CHECK(T.Plant(1,true,205,495,-1.f)==1);
        T.Tick(1.30f);
        CHECK(T.Active() && T.Marks[0].Age<0 && T.Marks[1].Yaw==-1.f);
        T.Tick(.20f);
        CHECK(!T.Active());
        T={};
        for (int I=0;I<11;++I)
        {
            T.Tick(.11f);
            T.Plant(I%2,false,0,0,0);
            CHECK(T.Plant(I%2,true,I*60,0,0)==I%FSiltTrail::Count);
        }
        CHECK(T.Marks[4].X==600 && T.Marks[5].X==300);
        T={};
        CHECK(!T.Active() && !T.Held[0] && !T.Held[1]);
    }
    {
        using namespace BridgeGuide;
        CHECK(RailKey(-234,1364,-90)==2 && RailKey(234,1364,-90)==6);
        CHECK(RailKey(205,1364,-90)<0 && RailKey(-270,1364,-90)<0);
        CHECK(RailKey(234,620,-90)<0 && RailKey(234,1800,-90)<0);
        CHECK(RailKey(234,625,-75)<0 && RailKey(-234,1795,-75)<0);
        int shifts=0;
        for (int X : {-269,-234,-206,206,234,269})
        for (int Y : {621,720,1364,1690,1799})
        for (int Yaw=-360;Yaw<360;++Yaw)
        {
            const int K=RailKey(X,Y,Yaw);
            if (K<0) continue;
            const double A=(Yaw+45.*K)*.017453292519943295;
            const double DX=std::cos(A);
            CHECK(X*DX<0 && std::abs(DX)>.92);
            const double End=Y-X*std::sin(A)/DX;
            CHECK(End>620. && End<1800.);
            ++shifts;
        }
        CHECK(shifts>14000);
        int turns=0;
        for (int X : {-269,-175,-40,0,40,175,269})
        for (int Y : {621,875,1364,1799})
        for (int Yaw=-360;Yaw<360;++Yaw)
        {
            auto Exit=[=](double A,int K) {
                return X+Y*std::tan((A+45.*K+90.)*.017453292519943295);
            };
            int A=Yaw;
            const int K=Guosun::Direction(-X,-Y,A);
            if (std::abs(Exit(A,K))<=205.) continue;
            const int Turn=LotusTurn(X,Y,A,K);
            CHECK(Turn==1 || Turn==-1);
            for (int I=0;I<23 && std::abs(Exit(A,K))>205.;++I)
            {
                CHECK(LotusTurn(X,Y,A,K)==Turn);
                A+=Turn;
            }
            CHECK(Guosun::Direction(-X,-Y,A)==K);
            CHECK(std::abs(Exit(A,K))<=205.);
            CHECK(ToLotus(X,Y,A).Decimetres>0);
            ++turns;
        }
        CHECK(turns>8000);
        for (const auto Phase : {P::Flooded,P::CrossingOpen,P::Draining})
        {
            PondProgress Hidden{Phase,true,true};
            CHECK(!AtFork(Hidden,0,0,92));
            CHECK(!OnLotus(Hidden,0,0,92));
            CHECK(!Prepared(Hidden,Way::Hall));
            CHECK(!Prepared(Hidden,Way::Palace) && !Prepared(Hidden,Way::Gallery));
        }
        for (int Mask=0;Mask<4;++Mask)
        {
            const PondProgress State=OnLoad({P::Exposed,bool(Mask&1),bool(Mask&2)});
            CHECK(AtFork(State,0,0,92) && AtFork(State,620,0,92));
            CHECK(OnLotus(State,0,0,92.15) && OnLotus(State,-240,0,92));
            CHECK(ToLotus(-256.55,0,0).Decimetres==2 && ToLotus(-256.55,0,0).Key==0);
            CHECK(ToLotus(-496.55,76.55,180).Decimetres==27 && ToLotus(-496.55,76.55,180).Key==4);
            for (int Step=0;Step<720;++Step)
            {
                const double Yaw=.5*Step;
                const auto Cue=ToLotus(-620,0,Yaw);
                const double A=(Yaw+45.*Cue.Key)*.017453292519943295;
                auto Inside=[&](double D) { return OnLotus(State,-620+D*std::cos(A),D*std::sin(A),96); };
                CHECK(Cue.Key>=0 && Cue.Key<8 && Cue.Decimetres>=38);
                CHECK(Inside(Cue.Decimetres*10.) && !Inside(Cue.Decimetres*10.-10.));
            }
            CHECK(!OnLotus(State,0,241,92) && !OnLotus(State,200,200,92));
            CHECK(!OnLotus(State,0,0,-608) && !OnLotus(State,0,0,990));
            CHECK(OnLotus(State,1,1,52) && OnLotus(State,1,1,142));
            CHECK(!OnLotus(State,1,1,51) && !OnLotus(State,1,1,143));
            CHECK(!AtFork(State,-621,0,92) && !AtFork(State,0,0,-608) && !AtFork(State,0,0,960));
            CHECK(Prepared(State,Way::Hall));
            CHECK(Prepared(State,Way::Palace)==bool(Mask&1));
            CHECK(Prepared(State,Way::Gallery)==bool(Mask&2));
        }
        CHECK(AtFork(OnLoad({P::Draining,false,false}),0,0,92));
        CHECK(Needle(Way::Hall,0,0,0).Y<-.999);
        CHECK(Needle(Way::Palace,0,0,0).X<-.999);
        CHECK(Needle(Way::Gallery,0,0,0).X>.999);
        CHECK(Needle(Way::Palace,0,0,180).X>.999);
        CHECK(Needle(Way::Gallery,0,0,180).X<-.999);
        CHECK(Needle(Way::Hall,0,0,180).Y>.999);
        CHECK(Needle(Way::Palace,0,0,-90).Y<-.999);
        CHECK(Needle(Way::Gallery,0,0,90).Y<-.999);
        CHECK(Needle(Way::Hall,0,500,0).X<-.4);
        for (auto Path : {Way::Hall,Way::Palace,Way::Gallery})
        {
            const auto L=Needle(Path,-286,218,-127.);
            const auto R=Needle(Path,-286,218,233.);
            CHECK(std::abs(L.X-R.X)<1e-9 && std::abs(L.Y-R.Y)<1e-9);
            CHECK(std::abs(L.X*L.X+L.Y*L.Y-1.)<1e-9);
        }
    }
    for (int fps:{30,60,120,144})
    for (int y:{-2950,-2700,-1850,-706,706,1850,2700,2950})
    {
        FPondWake edge;
        auto approach=[&](double x) {return edge.Update(x,y,242.,125.,true,true,1.f/fps,true,true);};
        CHECK(approach(-3360)==-1 && edge.Warning && !edge.Active());
        CHECK(approach(-3151)==-1 && !edge.AtLip);
        CHECK(approach(-3150)==1 && edge.AtLip && !edge.Immersed);
        CHECK(edge.Rings[1].X==-2888 && edge.Rings[1].Y==y);
        for (int i=0;i<2*fps;++i)
            CHECK(approach(i%2 ? -3220 : -3120)==-1);
        CHECK(!edge.Active() && edge.Warning);
        CHECK(approach(-3221)==-1 && !edge.AtLip);
        CHECK(approach(-3100)==2 && edge.Rings[2].Y==y);
        CHECK(edge.Update(-2950,y,200.,125.,false,true,1.f/fps,true,false)==0 && edge.Immersed);
        CHECK(edge.Rings[0].X==-2950 && edge.Rings[0].Y==y);
        CHECK(edge.Update(0,0,0,125.,true,false,0.,true,false)==-1 && !edge.AtLip && !edge.Active());
    }
    FPondWake flow;
    CHECK(flow.Surface(0)==125 && flow.Surface(.5)==-352.5 && flow.Surface(1)==-830);
    auto step=[&](double x,double y,double z,double tide=125.,bool grounded=true,float dt=.05f)
    {
        return flow.Update(x,y,z,tide,grounded,true,dt);
    };
    CHECK(step(-3401,0,242)==-1 && !flow.Warning && !flow.Immersed);
    CHECK(step(-3130,0,242)==1 && flow.Warning && !flow.Immersed && flow.Active());
    CHECK(flow.Rings[1].X==-2888 && flow.Rings[1].Y==0);
    CHECK(step(-3390,0,242)==-1 && flow.Warning);
    CHECK(step(-3002,0,92)==-1 && flow.Warning && !flow.Immersed);
    CHECK(step(-2950,0,242,125,false)==-1 && !flow.Warning && !flow.Immersed);
    CHECK(step(-2950,0,210)==-1 && !flow.Immersed);
    CHECK(step(-2950,0,209,125,false)==0 && flow.Immersed);
    CHECK(step(-2800,0,92,125,true,0)==-1 && flow.Rings[0].Age==0.f);
    CHECK(step(-2870,0,92)==-1 && flow.Immersed);
    CHECK(step(-2868,0,92)==2 && step(-2786,0,92)==3 && step(-2704,0,92)==1);
    CHECK(flow.Rings[0].Age>0 && flow.Rings[0].X==-2950);
    CHECK(step(-2704,0,92,7.01)==-1 && flow.Immersed);
    CHECK(step(-2704,0,92,7.)==-1 && !flow.Immersed && !flow.Warning);
    CHECK(step(-2704,0,92,-100,true,1.3f)==-1 && !flow.Active());
    CHECK(step(-3100,0,992)==-1 && !flow.Warning);
    CHECK(step(0,3100,242)==2 && flow.Warning && flow.Rings[2].Y==2888);
    CHECK(flow.Update(0,0,0,125,true,false,0)==-1 && !flow.Immersed && !flow.Warning && !flow.Active());
    for (int fps : {30,60,120})
    {
        int wetFrames=0;
        for (int f=0; f<=fps*3.5; ++f)
        {
            step(0,0,92,flow.Surface(f/(fps*3.5)),true,1.f/fps);
            if (flow.Immersed) ++wetFrames;
        }
        CHECK(wetFrames>.74*fps && wetFrames<.82*fps && !flow.Active());
    }
    // The first five treads are shallow and never start the deep-water timer.
    for (int side : {-1,1})
    {
        FPondWake stair;
        auto walk=[&](double x,double y,double z,double tide=125.)
        {
            return stair.Update(side*x,y,z,tide,true,true,1.f/60,true);
        };
        CHECK(walk(3330,0,242)==1 && stair.Warning && !stair.Wading);
        CHECK(walk(3230,0,212)==-1 && !stair.Wading);
        CHECK(walk(3210,0,207)==2 && stair.Wading && !stair.Immersed);
        CHECK(walk(3110,0,150)==3 && stair.Wading && !stair.Immersed);
        CHECK(stair.Rings[3].X==side*3110 && stair.Rings[3].Power<.8f);
        CHECK(walk(3000,0,92)==1 && stair.Wading && !stair.Immersed);
        CHECK(walk(2999,0,92)==0 && stair.Immersed && !stair.Wading);
        CHECK(walk(3010,0,92)==2 && !stair.Immersed && stair.Wading);
        CHECK(walk(3010,0,92,6)==-1 && !stair.Wading);
        CHECK(walk(3130,430,145)==-1 && !stair.Wading);
    }
    PondProgress pond;
    CHECK(!Routes(pond).CrossCourt);
    CHECK(!Apply(pond, A::NorthWinch));
    CHECK(!Apply(pond, A::FinishDrain));
    CHECK(!Apply(pond, A::CollectWedge));
    CHECK(!Apply(pond, A::ArmPillar));
    CHECK(!IsDeepWaterFatal(pond, 3000));
    CHECK(IsDeepWaterFatal(pond, 3001));
    CHECK(Apply(pond, A::SouthMechanism));
    CHECK(!Apply(pond, A::SouthMechanism));
    pond = OnLoad(pond);
    CHECK(Routes(pond).CrossCourt);
    CHECK(!Routes(pond).MainGate && !Routes(pond).Underground && !Routes(pond).UpperVent);
    CHECK(Apply(pond, A::NorthWinch));
    CHECK(!Apply(pond, A::NorthWinch));
    CHECK(!Routes(pond).MainGate && !Routes(pond).Underground && !Routes(pond).UpperVent);
    CHECK(OnLoad(pond).Phase == P::Exposed);
    CHECK(Apply(pond, A::FinishDrain));
    CHECK(!Apply(pond, A::FinishDrain));
    CHECK(!IsDeepWaterFatal(pond, 6000));
    CHECK(Routes(pond).MainGate && Routes(pond).Underground && Routes(pond).UpperVent);
    for (int mask = 0; mask < 4; ++mask)
    {
        for (int order = 0; order < 2; ++order)
        {
            auto branch = pond;
            for (int i = 0; i < 2; ++i)
            {
                const int bit = 1 << (i ^ order);
                if (!(mask & bit)) continue;
                const auto event = bit == 1 ? A::CollectWedge : A::ArmPillar;
                CHECK(Apply(branch, event));
                CHECK(!Apply(branch, event));
                branch = OnLoad(branch);
            }
            CHECK(Routes(branch).MainGate);
            CHECK(branch.HasWedge == bool(mask & 1));
            CHECK(branch.PillarReady == bool(mask & 2));
            std::printf("pond: exposed=1 gate=1 wedge=%d pillar=%d order=%d\n",
                        branch.HasWedge, branch.PillarReady, order);
        }
    }
    std::printf("PASS %d checks (standalone C++, no Unreal world)\n", checks);
}
