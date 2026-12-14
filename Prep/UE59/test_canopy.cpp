#include "../../Source/JinCi/Canopy.h"
#include "../../Source/JinCi/TheatrePose.h"
#include "../../Source/JinCi/WellLayout.h"
#include <cassert>
#include <cmath>
#include <cstdio>

using namespace JinCi;

namespace
{
constexpr float Tick=1.f/60;
const CanopyInput East{1800,3950};

CanopyInput At(int Id,float Offset=0)
{
    CanopyInput I{Canopy::KnotX(Id), Canopy::KnotY(Id)};
    if (Id==0) I.Y-=Offset;
    if (Id==1) I.X-=Offset;
    if (Id==2) I.Y+=Offset;
    return I;
}

void Advance(Canopy& C,const CanopyInput& I,int Frames,float Dt=Tick)
{
    for (int N=0;N<Frames;++N) C.Step(Dt,I);
}

void Release(Canopy& C,int Id)
{
    auto I=At(Id,185);
    I.Holding=true;
    const int Before=C.Count();
    assert(C.NearKnot(I)==Id);
    Advance(C,I,47);
    assert(C.Count()==Before && C.Hold>.78f);
    const auto Event=C.Step(Tick,I);
    assert(Event.Knot==Id && !Event.Damage && Event.Victory==(Before==2));
    assert(C.Count()==Before+1 && C.NearKnot(I)==-1 && C.Hold==0);
    const auto Again=C.Step(Tick,I);
    assert(!Again.Victory && Again.Knot==-1 && !C.Hold);
}

void TestOrders()
{
    std::array<int,3> Order{0,1,2};
    int Tested=0;
    do
    {
        Canopy C;
        C.Restore(3,false);
        for (int Id:Order) Release(C,Id);
        assert(C.Won() && !C.Rain && !C.Warning && !C.Rest && C.Active==-1);
        assert(!C.CanDelay() && !C.Delay());
        Advance(C,East,600);
        assert(C.Won() && !C.Warning);
        C.Reset();
        assert(C.Won() && C.BirdMask()==3 && C.Count()==3);
        ++Tested;
    }
    while (std::next_permutation(Order.begin(),Order.end()));
    assert(Tested==6);
}

void TestHolds()
{
    Canopy C;
    C.Restore(3,false);
    auto I=At(0,220);
    assert(C.NearKnot(I)==0 && C.NearKnot(At(0,221))==-1);
    I.Holding=true;
    Advance(C,I,47);
    I.Interrupted=true;
    C.Step(Tick,I);
    assert(C.Mask==0 && !C.Hold);
    I.Interrupted=false;
    Advance(C,I,47);
    I.Holding=false;
    C.Step(Tick,I);
    assert(C.Mask==0 && !C.Hold);
    I.Holding=true;
    Advance(C,I,47);
    I.Grounded=false;
    C.Step(Tick,I);
    assert(!C.Hold && C.NearKnot(I)==-1);
    I.Grounded=true;
    Advance(C,I,47);
    I.Z=4500;
    C.Step(Tick,I);
    assert(!C.Hold && C.NearKnot(I)==-1);
    I.Z=4600;
    Advance(C,I,45);
    auto Other=At(2,185);
    Other.Holding=true;
    C.Step(Tick,Other);
    assert(C.Hold<.02f && C.Mask==0);
    C.Step(Tick,East);
    Release(C,2);
    auto Fall=East;
    Fall.Grounded=false;
    Fall.Z=3800;
    C.Step(Tick,Fall);
    assert(C.Mask==4 && !C.Won());
    C.Reset();
    assert(C.Mask==0 && !C.Warning && !C.Rain && C.BirdMask()==3);
    C.Restore(1,false);
    assert(C.Birds[0].Mist==0 && C.Birds[1].Mist==75);
    C.Restore(2,true);
    assert(C.Birds[0].Mist==75 && C.Birds[1].Mist==0 && C.Won());
}

void TestCycle(int Hz)
{
    Canopy C;
    C.Restore(3,false);
    const float Dt=1.f/Hz;
    assert(!C.CanDelay());
    C.Step(Dt,East);
    assert(C.Active==0 && C.Duration==1.5f && !C.Mask);
    assert(C.CanDelay() && C.Delay() && !C.Delay());
    Advance(C,East,Hz*3/2-1,Dt);
    assert(C.Rain>2.49f && !C.Warning && !C.CanDelay());
    int Hits=0;
    for (int N=1; N<=Hz*5/2; ++N)
    {
        auto H=C.Step(Dt,At(0,145));
        if (H.Damage)
        {
            assert(H.Damage==5 && H.Source==2 && N%(Hz/2)==0);
            ++Hits;
        }
    }
    assert(Hits==5 && C.Rest>2.99f && !C.Rain && C.Active==-1);
    Advance(C,East,Hz*3,Dt);
    assert(C.Active==1 && C.Warning>2.49f && C.Duration==2.5f && C.CanDelay());
    Advance(C,East,Hz*5/2,Dt);
    assert(C.Rain>2.49f);
    for (int N=0; N<Hz*5/2; ++N) assert(!C.Step(Dt,At(1,146)).Damage);
    Advance(C,East,Hz*3,Dt);
    assert(C.Active==2 && C.Duration==1.5f); // Delay expired.
    Advance(C,East,7*Hz,Dt);
    assert(C.Active==0 && C.Mask==0);
}

// Check the actual phalange segments against the round beam across two
// full steps, including the opposed thumb on its way out from underneath.
void TestTheatre(int Hz)
{
    using namespace Muling;
    int Releases[2]={};
    for (int N=0;N<=Hz*6;++N)
    {
        const double T=double(N)/Hz;
        assert(Traverse(0,T).Hold==1. || Traverse(1,T).Hold==1.);
        for (int I=0;I<2;++I)
        {
            const auto S=Traverse(I,T);
            const int Side=I ? -1 : 1;
            const auto Prev=Traverse(I,T-1./Hz);
            if (S.Hold==0 && Prev.Hold>0) ++Releases[I];
            assert(std::abs(S.X-Prev.X)*Hz<240.);
            if (S.Hold==1.) assert((S.X==1. || S.X==113.) && S.Inward==0 && S.Down==0);
            for (int K=0;K<5;++K)
            {
                double Y=195.-S.Inward+1.05*Digits[K].Root.X-RailY;
                double Z=423.-S.Down+1.05*Digits[K].Root.Z-RailZ;
                double Closest=1000.;
                // Y in the planted palm runs along the suspended beam. Bound
                // both hands by accumulating absolute segment projections,
                // with two root radii reserved for hardware around the joints.
                double Span=std::abs(S.X-57.)+1.05*(std::abs(Digits[K].Root.Y)+2.*Digits[K].Radius);
                const double Bend=Clasp(0,K,Side,T,1.,S.Hold,0.);
                for (int J=0;J<3;++J)
                {
                    const auto V=Bone(K,J,Side,Bend,true);
                    const auto Mirror=Bone(K,J,-Side,Bend,true);
                    assert(V.X==Mirror.X && V.Z==Mirror.Z && V.Y==-Mirror.Y);
                    Span+=1.05*std::abs(V.Y);
                    assert(Span<150.); // LingguangRail leaves the centre 300 cm unbound.
                    const double DY=1.05*V.X,DZ=1.05*V.Z;
                    const double F=std::clamp(-(Y*DY+Z*DZ)/(DY*DY+DZ*DZ),0.,1.);
                    Closest=std::min(Closest,std::hypot(Y+DY*F,Z+DZ*F));
                    Y+=DY;
                    Z+=DZ;
                }
                assert(Closest>RailRadius+3.);
                if (S.Hold==1.) assert(Closest<RailRadius+7. && Y>RailRadius && (K==4 ? Z<0 : Z>0));
            }
        }
    }
    assert(Releases[0]==2 && Releases[1]==2);
}

void TestMulingSignal(int Hz)
{
    using namespace Muling;
    Canopy C;
    C.Restore(3,false);
    const float Dt=1.f/Hz;
    // Play through the standard warning, a bell delay and the longer warning.
    // The first wet frame must take over at full extension, without a reset.
    assert(Signal(0,0,0)==0 && Signal(1,0,0)==0);
    for (int Frames : {3*Hz/2,5*Hz/2})
    {
        double Prev=0;
        for (int N=1;N<=Frames;++N)
        {
            C.Step(Dt,East);
            if (N==1 && Frames==3*Hz/2) assert(C.Delay());
            assert(C.Duration*Hz==Frames);
            const double Now=Signal(C.Warning,C.Duration,C.Rain);
            assert(Now>=Prev && Now<=1 && Now-Prev<=1.51/Frames);
            if (N==Frames/2) assert(std::abs(Now-.5)<.76/Frames);
            if (N==Frames) assert(C.Rain==2.5f && !C.Warning && Now==1 && Prev>.998);
            else assert(!C.Rain && C.Warning>0);
            Prev=Now;
        }
        for (int N=0;N<5*Hz/2;++N)
        {
            C.Step(Dt,East);
            const double Now=Signal(C.Warning,C.Duration,C.Rain);
            assert(Now<=Prev && Now>=0 && Prev-Now<=1.51*Dt/.57);
            if (C.Rain>=.57f) assert(Now==1);
            Prev=Now;
        }
        assert(Prev==0 && C.Active==-1);
        Advance(C,East,3*Hz,Dt);
        assert(C.Warning==C.Duration && Signal(C.Warning,C.Duration,C.Rain)==0);
    }
}

// A free hand can withdraw from the beam. A planted hand cannot slide
// if the body rolls away from it. Include long beats between the different
// swing clocks, in addition to the six-second contact test above.
void TestQiansiReach()
{
    using namespace Muling;
    const auto& A=Arms[0];
    auto Distance=[](Point X,Point Y){ return std::hypot(X.X-Y.X,X.Y-Y.Y,X.Z-Y.Z); };
    const double U=Distance(A.Elbow,A.Base), V=Distance(A.Wrist,A.Elbow);
    constexpr double Rad=.017453292519943295;
    double Longest=0.;
    for (int N=0;N<3600*60;++N)
    {
        const double T=double(N)/60;
        const auto Left=Traverse(0,T), Right=Traverse(1,T);
        const double Travel=(Left.X+Right.X)*.5-57., Yaw=Rad*(180+2.2*std::sin(.94*T));
        const double Rock=4*std::sin(1.22*T);
        for (double Charge : {0.,.5,1.})
        {
            const double Roll=QiansiRoll(Rock,Charge,0.);
            assert(Roll<12. && Roll>0.);
            assert(std::abs(QiansiRoll(Rock,Charge,1.)-(Rock+14.))<1.e-6);
            const double R=Roll*Rad;
            for (int Side : {-1,1})
            {
                const auto S=Side>0 ? Left : Right;
                const double Y=Side*A.Base.Y*std::cos(R)+A.Base.Z*std::sin(R);
                const Point Shoulder{Travel+A.Base.X*std::cos(Yaw)-Y*std::sin(Yaw),
                    11*std::sin(.77*T)+A.Base.X*std::sin(Yaw)+Y*std::cos(Yaw),
                    -53+8*std::sin(1.74*T)+A.Base.Z*std::cos(R)-Side*A.Base.Y*std::sin(R)};
                const Point Palm{S.X,-Side*(195.-S.Inward),423.-S.Down};
                const double D=Distance(Shoulder,Palm);
                Longest=std::max(Longest,D);
                assert(D>std::abs(U-V)+.01 && D<U+V-.01);
            }
        }
    }
    std::printf("PASS Qiansi: 1296000 shoulder/wrist pairs at 60 Hz, max %.3f of %.3f cm\n",Longest,U+V-.01);
}

void CheckMulingRods(int I,int Side,const Muling::Bend& B)
{
    using Muling::Point;
    // Rest distances squared in cm. Protect the exported rig against accidental
    // changes of pivot or scale when posing the six different pairs of arms.
    constexpr int Lengths[][2]={
        {27881,12942},{30315,20723},{24890,21037},
        {22193,21102},{22469,31866},{15603,18084}
    };
    const auto& A=Muling::Arms[I];
    auto Place=[&](Point Root,Point From,Point To,double Angle,int Link)
    {
        // Match the two absolute local +X rotations used by RafterGallery.
        const double R=Side*Angle*std::acos(-1.)/180.;
        const double X=To.X-From.X,Y=Side*(To.Y-From.Y),Z=To.Z-From.Z;
        const Point End{Root.X+X,Root.Y+Y*std::cos(R)-Z*std::sin(R),
                        Root.Z+Y*std::sin(R)+Z*std::cos(R)};
        const double DY=End.Y-Root.Y,DZ=End.Z-Root.Z;
        assert(std::abs(X*X+DY*DY+DZ*DZ-Lengths[I][Link])<1e-8);
        assert(Side*End.Y>0);
        return End;
    };
    const Point Base{A.Base.X,Side*A.Base.Y,A.Base.Z};
    const auto Elbow=Place(Base,A.Base,A.Elbow,B.Shoulder,0);
    const auto Wrist=Place(Elbow,A.Elbow,A.Wrist,B.Elbow,1);
    if (I<2) assert(Wrist.Z>240);
    if (I>=4) assert(Wrist.Z<150);
}

void TestMulingFall(int Hz)
{
    using namespace Muling;
    static_assert(sizeof(Arms)/sizeof(Arms[0])==6);
    const double Impact=(std::sqrt(65.*65+4.*490*130)-65)/(2.*490);
    auto Prev=Drop::Sample(-1);
    assert(Prev.Descent==0 && Prev.BodyFall==0 && Prev.Collapse==0);
    for (int N=0;N<=std::ceil(1.2*Hz);++N)
    {
        const double T=double(N)/Hz;
        const auto Pose=Drop::Sample(T);
        assert(Pose.Descent>=Prev.Descent && Pose.BodyFall>=Prev.BodyFall);
        assert(Pose.Collapse>=Prev.Collapse && Pose.Collapse<=1);
        if (T<Impact) assert(!Pose.BodyFall && !Pose.Collapse);
        else assert(std::abs(Pose.Descent-Pose.BodyFall-130)<1e-8);
        for (int S : {-1,1}) for (int I=0;I<6;++I)
        {
            const auto Idle=Flex(I,S,T,0,0), Lifted=Flex(I,S,T,1,0);
            // Lower hands rise further than the two pairs beside the crown.
            const double Lift=I<2 ? 3. : I==5 ? 12. : 8.;
            assert(std::abs(Lifted.Shoulder-Idle.Shoulder-Lift)<1e-8);
            assert(std::abs(Lifted.Elbow-Idle.Elbow-(13-I))<1e-8);
            const auto B=Flex(I,S,T,1,Pose.Collapse);
            CheckMulingRods(I,S,Idle);
            CheckMulingRods(I,S,B);
            assert(B.Shoulder>=-24 && B.Shoulder<=15.7 && B.Elbow>=-29 && B.Elbow<=18.4);
            assert(B.Palm>=-24 && B.Palm<=8.7 && B.Twist>=-12 && B.Twist<=26);
            if (Pose.Collapse==1)
                assert(B.Shoulder==-14-2*I && B.Elbow==I-29 && B.Palm==-24 && B.Twist==26);
        }
        Prev=Pose;
    }
    const auto End=Drop::Sample(1.2);
    assert(Prev.Descent==End.Descent && std::abs(End.BodyFall-653.6)<1e-8 && End.Collapse==1);
}

void TestPending()
{
    Canopy C;
    C.Restore(3,false);
    C.Step(Tick,At(1));
    assert(C.Active==1);
    Release(C,2);
    Advance(C,East,370);
    assert(C.Active==0); // Skip south.
    Release(C,0);
    assert(C.Count()==2 && C.Rest>3.97f);
    Advance(C,East,239);
    assert(C.Active==1 && C.Warning>1.49f);
    Advance(C,East,90);
    auto Center=At(1);
    Center.Holding=true;
    Advance(C,Center,29);
    assert(C.Hold>.47f);
    auto H=C.Step(Tick,Center);
    assert(H.Damage==5 && !C.Hold && !C.Won());
    Advance(C,Center,28);
    C.Step(Tick,At(1,170));
    // Leaving rain clears the partial 0.5 s contact timer.
    Advance(C,Center,2);
    assert(C.Hold>.03f && C.Hold<.04f);
    C.Step(Tick,East);
    Release(C,1);
    assert(C.Won() && !C.Rain);
}

void TestWell()
{
    using namespace Well;
    static_assert(sizeof(Frames)/sizeof(Site)==14 && sizeof(Lanterns)/sizeof(Site)==14);
    for (auto Sites : {Frames,Lanterns})
    {
        for (int I=0;I<14;++I)
        {
            const Site& S=Sites[I];
            assert(S.Quarter>=0 && S.Quarter<=3);
            const double X=std::abs(S.X),Y=std::abs(S.Y);
            if (Sites==Frames)
                assert((S.Quarter%2==0 && Y==685 && (X==200 || X==600)) ||
                       (S.Quarter%2==1 && X==935 && (Y==0 || Y==370)));
            else assert((S.Quarter%2==0 && Y==852) || (S.Quarter%2==1 && X==1102));
            bool Partner=false;
            for (int J=0;J<14;++J)
            {
                const Site& B=Sites[J];
                assert(I==J || S.X!=B.X || S.Y!=B.Y);
                if (B.X==-S.X && B.Y==-S.Y && B.Quarter==(S.Quarter+2)%4) Partner=true;
            }
            assert(Partner);
        }
    }
    assert(ExtraDepth(1.2)==0 && First>1.2 && RippleEnd>End);
    for (double Start : {515.,523.,531.})
    {
        const double Hit=Contact(Start);
        assert(First<Hit && Hit<End);
        const auto Down=[](double T) { return T*(65.+490.*T); };
        assert(std::abs(Start-Down(Hit)-Water)<1.e-8);
        assert(std::abs(Down(1.2)+ExtraDepth(Hit)-Down(Hit))<1.e-8);
        assert(Start+240.-Down(End)<Water);
    }
}

void TestFeathers()
{
    Canopy C;
    CanopyInput Rear{2010,4810};
    assert(C.NearBird(Rear)==-1);
    Rear.Quiet=true;
    assert(C.NearBird(Rear)==0);
    assert(!C.Unbind(1,Rear) && !C.Unbind(-1,Rear));
    Rear.Grounded=false;
    assert(!C.Unbind(0,Rear));
    Rear.Grounded=true;
    Rear.Visible0=false;
    assert(!C.Unbind(0,Rear));
    Rear.Visible0=true;
    Rear.X=2240;
    assert(!C.Unbind(0,Rear));
    Rear.X=2010;
    assert(C.Unbind(0,Rear) && !C.Unbind(0,Rear) && C.BirdMask()==1);
    Rear.X=3680;
    Rear.Y=3080;
    assert(C.Unbind(1,Rear) && C.BirdMask()==3);

    C=Canopy{};
    Advance(C,East,150);
    assert(C.Birds[0].X>2300 && C.Birds[1].X<3400 && !C.Birds[0].Alert);
    Advance(C,East,410);
    assert(C.Birds[0].Dwell>0 && C.Birds[0].X==3540 && C.Birds[0].Yaw==180);
    Rear.Y=4810;
    assert(C.Unbind(0,Rear));

    C=Canopy{};
    CanopyInput Target{2600,4810};
    Target.Visible0=false;
    Advance(C,Target,30);
    assert(!C.Birds[0].Alert);
    Target.Visible0=true;
    Target.Quiet=true;
    Advance(C,Target,30);
    assert(std::abs(C.Birds[0].Alert-20)<.01f);
    Target.Quiet=false;
    Advance(C,Target,60);
    assert(C.Birds[0].Warning>1.49f);
    Advance(C,Target,73);
    auto Miss=C;
    auto Side=C;
    auto Canceled=C;
    auto Edge=C;
    Target.Y+=71;
    for (int J=0; J<17; ++J) assert(!Miss.Step(Tick,Target).Damage);
    assert(Miss.Birds[0].Recover>2.49f);
    Target.Y-=1;
    Target.X+=210;
    Advance(Edge,Target,16);
    auto H=Edge.Step(Tick,Target);
    assert(H.Source==0 && H.Damage==15 && Edge.Birds[0].Recover>2.49f);
    Target.X+=1;
    Advance(Side,Target,16);
    assert(!Side.Step(Tick,Target).Damage);
    assert(!Canceled.Clean(0,-25) && !Canceled.Clean(3,25));
    for (int J=0;J<3;++J) assert(Canceled.Clean(0,25));
    assert(!Canceled.Clean(0,25) && !Canceled.Birds[0].Warning);
    Target.X=2600;
    Target.Y=4810;
    for (int J=0; J<17; ++J) assert(!Canceled.Step(Tick,Target).Damage);
}
}

int main()
{
    TestOrders();
    TestHolds();
    for (int Hz : {30,60,120,144})
    {
        TestCycle(Hz);
        TestMulingSignal(Hz);
        TestMulingFall(Hz);
        TestTheatre(Hz);
    }
    std::puts("PASS Muling: six arm pairs, warning to rain, counterweight contact and collapse at 30/60/120/144 Hz");
    std::puts("PASS Theatre: two alternating grips, thumb and cuff clearance, 30/60/120/144 Hz");
    TestQiansiReach();
    TestWell();
    std::puts("PASS Well: 14 frames and 14 lamps, weight impact and clearance");
    TestPending();
    TestFeathers();
    std::puts("PASS canopy: six orders, holds, rain and bell timing at 30/60/120/144 Hz, recovery, two patrols, wind and unbinding");
}
