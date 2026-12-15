#include "../../Source/JinCi/NewtMotion.h"
#include "../../Source/JinCi/NewtStroke.h"
#include "../../Source/JinCi/Undercurrent.h"
#include <cassert>
#include <cstdio>

using namespace JinCi;
namespace
{
constexpr double Pi=3.141592653589793;
struct Point { double X,Y,Z; };

// Apply the most distal rest-space delta first. Positive UE roll lowers +Y.
Point Turn(Point P,Point Pivot,NewtStroke::Joint A)
{
    auto Plane=[](double& X,double& Y,double Angle)
    {
        const double S=std::sin(Angle*Pi/180.), C=std::cos(Angle*Pi/180.);
        const double Old=X;
        X=C*X-S*Y;
        Y=S*Old+C*Y;
    };
    P.X-=Pivot.X; P.Y-=Pivot.Y; P.Z-=Pivot.Z;
    Plane(P.Y,P.Z,-A.Roll);
    Plane(P.X,P.Z,A.Pitch);
    Plane(P.X,P.Y,A.Yaw);
    return {Pivot.X+P.X,Pivot.Y+P.Y,Pivot.Z+P.Z};
}

Point Foot(const NewtStroke& Pose,int Side,bool Front,int Digit=-1)
{
    const double S=Side;
    const Point Palm{Front ? 89. : -78.,111*S,9};
    const Point Base{Front ? 94. : -83.,122*S,6};
    Point P{Palm.X,Palm.Y,0};
    if (Digit>=0)
    {
        // Keep the original Abyss / Chenyuan fan from abyss_limbs.py,
        // lowering the ends to the floor instead of the rounded cap height.
        constexpr double Fore[]={132,144,141,129},Hind[]={129,140,145,142,132};
        const double Spread=2.*Digit/(Front ? 3. : 4.)-1.;
        const double Reach=18.+32.6*Spread;
        P={Front ? 80.+Reach : -69.-Reach,(Front ? Fore[Digit] : Hind[Digit])*S,0};
        P=Turn(P,Base,Pose.Toes);
    }
    P=Turn(P,Palm,Pose.Palm);
    P=Turn(P,{Front ? 56. : -45.,74*S,24},Pose.Elbow);
    return Turn(P,{Front ? 80. : -69.,39*S,40},Pose.Upper);
}

// Linear blend between the two joint transforms in mire_rig.weights.
// The remaining ancestors act on both positions in the same bind space.
Point Skin(Point P,Point Pivot,NewtStroke::Joint Joint,double From,double To)
{
    const double T=std::clamp((std::abs(P.Y)-From)/(To-From),0.,1.);
    const double W=T*T*(3.-2.*T);
    if (W<=.006) return P;
    const Point Q=Turn(P,Pivot,Joint);
    if (W>=.994) return Q;
    return {P.X+W*(Q.X-P.X),P.Y+W*(Q.Y-P.Y),P.Z+W*(Q.Z-P.Z)};
}

void FutanSupport(const NewtStroke& Pose,int Side,bool Front,double Lift,bool Grounded)
{
    // dx, lateral reach and bow match the finger rays in futan_limbs.py.
    struct Ray { double Extent,Reach,Bow; };
    constexpr Ray Fore[]={{-17,137,-1.5},{1,150,-.4},{16,147,1.},{30,132,2.}};
    constexpr Ray Hind[]={{-15,132,-1.1},{-6,143,-.7},{6,148,.2},{17,145,.96},{26,135,1.35}};
    const double S=Side;
    const Point Palm{Front ? 89. : -78.,111*S,9};
    const Point Base{Front ? 94. : -83.,122*S,6};
    auto Check=[&](double X,double Y)
    {
        Point P{Front ? 80.+X : -69.-X,Y*S,0};
        const Point Rest=P;
        // The two transition intervals don't overlap.
        P=Skin(P,Base,Pose.Toes,117,131);
        P=Y>=116 ? Turn(P,Palm,Pose.Palm) : Skin(P,Palm,Pose.Palm,93,116);
        P=Turn(P,{Front ? 56. : -45.,74*S,24},Pose.Elbow);
        P=Turn(P,{Front ? 80. : -69.,39*S,40},Pose.Upper);
        assert(Lift+P.Z>=-1.e-9);
        if (Grounded)
            assert(std::abs(P.X-Rest.X)+std::abs(P.Y-Rest.Y)+std::abs(P.Z+Lift)<1.e-9);
    };
    Check(8,110); // underside of the palm
    const int Count=Front ? 4 : 5;
    for (int I=0; I<Count; ++I)
    {
        const auto& R=Front ? Fore[I] : Hind[I];
        const double Root=11.+15.*(2.*I/(Count-1)-1.);
        Check(Root+R.Extent,R.Reach); // conservative projection of the rounded tip
        constexpr double T=23./27.; // actual contact on the distal pad, v = -1
        Check(Root+T*R.Extent+(R.Bow+.32*S)*std::sin(Pi*T),113.+T*(R.Reach-113.));
    }
}

double Difference(NewtStroke A,NewtStroke B)
{
    auto Delta=[](NewtStroke::Joint L,NewtStroke::Joint R)
    {
        return std::max({std::abs(L.Pitch-R.Pitch),std::abs(L.Yaw-R.Yaw),std::abs(L.Roll-R.Roll)});
    };
    return std::max({Delta(A.Upper,B.Upper),Delta(A.Elbow,B.Elbow),
                     Delta(A.Palm,B.Palm),Delta(A.Toes,B.Toes)});
}

void Cycle(int Hz,int Side,bool Front)
{
    const double Dt=1./Hz;
    double HighReach=0;
    for (double Surface : {240.,110.})
    {
        const double Duration=Surface==240. ? 1.6 : 1.4;
        auto Sample=[&](double Time,double Warning=0.,double Recover=0.)
        {
            return NewtStroke::Sample(Time,Surface,Warning,Duration,Recover,Side,Front);
        };
        double Lo=1000,Hi=-1000,Width=0,Braced=0;
        for (int N=0; N<2*Hz; ++N)
        {
            const double Time=N*Dt;
            const auto Idle=Sample(Time);
            const auto Ready=Sample(Time,Duration*.5);
            FutanSupport(Idle,Side,Front,NewtPose::Sample(Time,Surface,0,Duration,0).DiveHeight(Surface),false);
            FutanSupport(Ready,Side,Front,NewtPose::Sample(Time,Surface,Duration*.5,Duration,0).DiveHeight(Surface),false);
            assert(Difference(Idle,Sample(Time+Dt))<70*Dt);
            assert(Difference(Idle,NewtStroke::Sample(Time,Surface,.5,0,0,Side,Front))==0);
            assert(Difference(Sample(Time,Duration,1.2),Sample(Time,0,1.2))==0);
            assert(Difference(Sample(Time,1.e-6,1.2),Sample(Time,0,Surface==240. ? 4.4 : 3.6))<1.e-7);
            const Point P=Foot(Idle,Side,Front);
            const auto Opposite=NewtStroke::Sample(Time+Pi/3.25,Surface,0,Duration,0,-Side,Front);
            const Point Q=Foot(Opposite,-Side,Front);
            assert(std::abs(P.X-Q.X)+std::abs(P.Y+Q.Y)+std::abs(P.Z-Q.Z)<1.e-7);
            Lo=std::min(Lo,P.X);
            Hi=std::max(Hi,P.X);
            Width+=Side*P.Y;
            Braced+=Side*Foot(Ready,Side,Front).Y;
        }
        assert(Hi-Lo>44 && Hi-Lo<58);
        if (Surface==240.) HighReach=Hi-Lo;
        else assert(Hi-Lo>HighReach*1.1);
        assert(Width-Braced>5*2*Hz);
        const double Start=((Side>0)==Front ? 0. : Pi)+(Front ? 0. : .35)-.45;
        auto At=[&](double Phase){return Sample((Start+Phase+2*Pi)/3.25);};
        // Fore-to-aft push passes lower than the returning hand. The distal
        // web is still sweeping back when the upper arm changes direction.
        assert(Foot(At(0),Side,Front).X-Foot(At(Pi),Side,Front).X>40);
        assert(Foot(At(1.5*Pi),Side,Front).Z-Foot(At(.5*Pi),Side,Front).Z>14);
        const auto Back=At(Pi),Later=At(Pi+.5);
        assert(Side*(Later.Upper.Yaw-Back.Upper.Yaw)<0);
        assert(Side*(Later.Toes.Yaw-Back.Toes.Yaw)>0);
    }
}

void Drain(int Hz,int Side,bool Front,double Time)
{
    Undercurrent U;
    const float Dt=1.f/Hz;
    const auto& Boss=U.Foes[5];
    auto Sample=[&](){return NewtStroke::Sample(Time,U.Height(),Boss.Warning,Boss.Duration,Boss.Recover,Side,Front);};
    auto Prev=Sample();
    for (const int Index : {0,1})
    {
        UnderInput I{3,Index ? -1240.f : 1240.f,680,Index ? 150.f : 270.f};
        I.Holding=true;
        for (int N=0; N<4*Hz; ++N)
        {
            U.Step(Dt,I);
            Time+=Dt;
            const auto Next=Sample();
            assert(Difference(Next,Prev)<165*Dt);
            const auto Body=NewtPose::Sample(Time,U.Height(),Boss.Warning,Boss.Duration,Boss.Recover);
            const double Lift=Body.Height;
            FutanSupport(Next,Side,Front,Body.DiveHeight(U.Height()),U.Height()<=58.);
            for (int Digit=0; Digit<(Front ? 4 : 5); ++Digit)
                assert(Lift+Foot(Next,Side,Front,Digit).Z>=0.);
            assert(Lift+Foot(Next,Side,Front).Z>=0.);
            if (U.Height()<=58.) assert(Difference(Next,{})==0);
            Prev=Next;
        }
        assert(U.Level==Index+1);
    }
    assert(Difference(NewtStroke::Sample(Time,58.,.75,1.5,1.,Side,Front),{})==0);
}
}

int main()
{
    for (int Hz : {30,60,120,144})
        for (int Side : {-1,1})
            for (bool Front : {false,true})
            {
                Cycle(Hz,Side,Front);
                for (int Phase=0; Phase<8; ++Phase)
                    Drain(Hz,Side,Front,Phase*Pi/(4.*3.25));
            }
    std::puts("PASS newt limbs: mirrored stroke, hand lift, web delay, windup, landing and Futan palms, 18 tips and pads at 30/60/120/144 Hz");
}
