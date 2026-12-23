#include "../../Source/JinCi/Guihuan.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

int main()
{
    using namespace JinCi::Guihuan;
    constexpr double Ring=-7000.;
    for (double sign:{-1.,1.})
    {
        assert(FromWindow(-6740.,sign*740.,0.).Key==4);
        assert(FromWindow(-6740.,sign*740.,180.).Key==0);
        assert(FromWindow(-7000.,sign*740.,0.).Key==(sign>0. ? 6 : 2));
        assert(FromWindow(-7000.,sign*740.,180.).Key==(sign>0. ? 2 : 6));
        assert(FromWindow(-6950.,sign*740.,0.).Path==Leg::Axis);
        assert(FromWindow(-6949.,sign*740.,0.).Path==Leg::Lane);
        assert(FromWindow(-6900.,sign*480.,0.).Path==Leg::None);
        assert(FromWindow(-7000.,sign*350.,0.).Path==Leg::None);
        assert(FromWindow(-7000.,sign*951.,0.).Path==Leg::None);
        assert(FromWindow(-7600.,sign*740.,0.).Path==Leg::None);
        assert(FromWindow(-6900.,sign*480.,0.,true).Key==4);
        assert(FromWindow(-6750.,sign*580.,0.,true).Path==Leg::Window);
        assert(FromWindow(-6750.,sign*580.,0.,true).Key==(sign>0. ? 2 : 6));
        assert(FromWindow(-6717.,sign*482.,180.,true).Key==(sign>0. ? 2 : 6));
        assert(FromWindow(-6717.,sign*482.,2.,true).Key<0);
        // Follow the actual response one 20 cm step at a time. A capsule
        // beside a post must not be directed back through the 98 cm box.
        for (int x=-6910;x<=-6660;x+=5)
            for (int y=355;y<590;y+=5)
            {
                double px=x,py=y;
                auto clear=[&](){
                    const double dx=std::fmax(0.,std::abs(px+6814.)-49.14);
                    const double dy=std::fmax(0.,std::abs(py-482.)-49.14);
                    return dx*dx+dy*dy>=35.*35.;
                };
                if (!clear()) continue;
                for (int step=0;step<40 && py>350.;++step)
                {
                    const auto hint=FromWindow(px,sign*py,0.,true);
                    assert(hint.Key==2 || hint.Key==4 || hint.Key==6);
                    if (hint.Key==4) px-=20.;
                    else py+=sign*(hint.Key==2 ? 20. : -20.);
                    assert(clear());
                }
                assert(py<=350.);
            }
        const auto turn=FromWindow(-6740.,sign*740.,17.);
        assert(turn.Key<0 && std::abs(turn.Turn+17.)<.01);
    }
    assert(Guide(-9166.,-1890.,90.,Ring).Key==0);
    assert(Guide(-9166.,1890.,-90.,Ring).Key==0);
    assert(Guide(-9166.,-201.,90.,Ring).Path==Leg::Axis);
    assert(Guide(-9166.,-200.,90.,Ring).Key==6);
    assert(Guide(-9166.,0.,-90.,Ring).Key==2);
    assert(Guide(-9166.,0.,0.,Ring).Key==0);
    assert(Guide(-9166.,0.,-16.,Ring).Turn==16.);
    assert(Guide(-9166.,-1901.,90.,Ring).Path==Leg::None);
    assert(Guide(-7870.,-603.,90.,Ring).Path==Leg::None);
    assert(Guide(-7264.,0.,0.,Ring).Path==Leg::None);
    // The last lamp and both pillars lie outside the door corridor.
    assert(Guide(-7840.,321.,-21.,Ring).Path==Leg::None);
    assert(Guide(-7840.,321.,-21.,Ring,true).Key==0);
    assert(Guide(-7840.,-321.,21.,Ring,true).Key==0);
    assert(Guide(-6670.,0.,0.,Ring,true).Key==4);
    assert(Guide(-6610.,0.,0.,Ring,true).Key==4);
    assert(Guide(-6609.,0.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-6814.,482.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-7870.,-603.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-7265.,0.,0.,Ring,true).Key==0);
    assert(Guide(-7264.,0.,0.,Ring,true).Path==Leg::None);
    assert(Guide(-7264.,0.,0.,Ring,true,30.).Key==0);
    int Checked=0;
    for (int X=-8640;X<=-6610;X+=35)
    for (int Y=-350;Y<=350;Y+=25)
    for (int A=-180;A<180;++A)
    {
        double Yaw=A;
        auto H=Guide(X,Y,Yaw,Ring,true,2.15);
        if (std::hypot(X-Ring,Y)<265.)
        {
            assert(H.Path==Leg::None);
            continue;
        }
        assert(H.Path==Leg::Ring);
        if (H.Key<0)
        {
            Yaw+=H.Turn;
            H=Guide(X,Y,Yaw,Ring,true,2.15);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+H.Key*45.)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Y+H.Travel*std::sin(R);
        assert(std::abs(std::hypot(EndX-Ring,EndY)-230.)<.001);
        assert(std::abs(EndY)<231. && EndX< -6610.);
        ++Checked;
    }
    std::printf("PASS %d final doorway headings\n",Checked);
    // Both banks have an offset rock group. Rejoin before walking past
    // the shrubs, then check that drift does not lead into the opposite bed.
    int Rejoins=0;
    for (int Bank : {-1,1})
    for (int X=-9750;X<=-8650;X+=25)
    for (int Y=680;Y<=1900;Y+=61)
    for (int A=-180;A<180;++A)
    {
        double Yaw=A;
        auto H=Guide(X,Bank*Y,Yaw,Ring,true,2.15,true);
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>.001 && std::abs(H.Turn)<=22.50001);
            Yaw+=H.Turn;
            H=Guide(X,Bank*Y,Yaw,Ring,true,2.15,true);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Bank*Y+H.Travel*std::sin(R);
        assert(std::abs(EndX+9200.)<=335.001);
        if (std::abs(X+9200)>335)
        {
            assert(H.Path==Leg::Lane && std::abs(EndY-Bank*Y)<18.);
            const auto Next=Guide(EndX,EndY,Yaw,Ring,true,2.15,true);
            assert(Next.Path==Leg::Axis);
        }
        else assert(H.Path==Leg::Axis && std::abs(EndY)<.001);
        ++Rejoins;
    }
    // An outward four-degree strafe used to leave the hint region before
    // the runner could recover from a 5.5 m offset.
    const auto Boundary=Guide(-9750.,-1900.,-139.,Ring,true,2.15,true);
    assert(Boundary.Path==Leg::Lane && Boundary.Key==-1 && Boundary.Turn==4.);
    assert(Guide(-8720.,650.,-90.,Ring,true,2.15,true).Path==Leg::Axis);
    assert(Guide(-8720.,1901.,-90.,Ring,true,2.15,true).Path==Leg::None);
    assert(Guide(-8720.,1880.,-90.,Ring,true,2.15,true).Key==6);
    assert(Guide(-9680.,1880.,-90.,Ring,true,2.15,true).Key==2);
    std::printf("PASS %d rock bed approaches\n",Rejoins);
    // At the pond end, face away from the hall and strafe between the lamps.
    assert(Guide(-10185.,740.,180.,Ring,true,2.,true,true).Key==2);
    assert(Guide(-10185.,-740.,-180.,Ring,true,2.,true,true).Key==6);
    assert(Guide(-10185.,740.,180.,Ring,true,2.,true).Path==Leg::None);
    assert(Guide(-10206.,401.,90.,Ring,true,2.,true,true).Path==Leg::None);
    assert(Guide(-10205.,756.,90.,Ring,true,2.,true,true).Path==Leg::None);
    assert(Guide(-10801.,0.,0.,Ring,true,2.,true,true).Path==Leg::None);
    int Corners=0;
    for (int X : {-10800,-10300,-10205,-10185,-9850,-9751})
    for (int Y : {-755,-740,-401,-400,-201,-200,0,200,201,400,401,740,755})
    for (int A=-180;A<180;++A)
    {
        if (X< -10205 && std::abs(Y)>400) continue;
        double Yaw=A;
        auto H=Guide(X,Y,Yaw,Ring,true,2.,true,true);
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>1.e-6 && std::abs(H.Turn)<=22.50001);
            Yaw+=H.Turn;
            H=Guide(X,Y,Yaw,Ring,true,2.,true,true);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Y+H.Travel*std::sin(R);
        if (std::abs(Y)>200)
        {
            assert(H.Path==Leg::Axis && std::abs(EndY)<.001);
            assert(EndX>=(std::abs(Y)>400 ? -10205.001 : -10800.001));
            assert(EndX<= -8649.999);
        }
        else
        {
            assert(H.Path==Leg::Ring && std::abs(EndY)<231.);
            assert(std::abs(std::hypot(EndX-Ring,EndY)-230.)<.001);
        }
        ++Corners;
    }
    std::printf("PASS %d pond-end headings\n",Corners);
    // Clear the stone lamp, including an outward strafe on the
    // boundary, then reacquire the axis from either side of the pool.
    assert(Guide(-10358.,740.,0.,Ring,true,2.,true,true).Path==Leg::None);
    for (int Y : {699,756,-699,-756})
        assert(Guide(-10358.,Y,0.,Ring,true,2.,true,true,true).Path==Leg::None);
    assert(Guide(-10391.,740.,0.,Ring,true,2.,true,true,true).Path==Leg::None);
    assert(Guide(-10205.,740.,0.,Ring,true,2.,true,true,true).Path==Leg::Axis);
    int Lamps=0;
    for (int Bank : {-1,1})
    for (int X=-10390;X< -10205;X+=4)
    for (int Y : {700,701,725,740,754,755})
    for (int A=-180;A<180;++A)
    {
        double Yaw=A;
        auto H=Guide(X,Bank*Y,Yaw,Ring,true,2.,true,true,true);
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>.001 && std::abs(H.Turn)<=22.50001);
            Yaw+=H.Turn;
            H=Guide(X,Bank*Y,Yaw,Ring,true,2.,true,true,true);
        }
        assert(H.Path==Leg::Lamp && H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Bank*Y+H.Travel*std::sin(R);
        assert(std::abs(EndX+10185.)<.001 && Bank*EndY>=699.999 && Bank*EndY<=755.001);
        const auto Next=Guide(EndX,EndY,Yaw,Ring,true,2.,true,true,true);
        assert(Next.Path==Leg::Axis);
        ++Lamps;
    }
    std::printf("PASS %d lamp approaches\n",Lamps);
    // Stay clear of the two 47 cm bases with a 35 cm capsule. Check
    // continuity inside the flank as well as at the avenue handoff.
    int Flanks=0;
    for (int Bank : {-1,1})
    for (int X : {-10390,-10382,-10375,-10225,-10216,-10206})
    for (int Y : {401,510,511,600,670,699})
    for (int A=-180;A<180;++A)
    {
        double Yaw=A;
        auto H=Guide(X,Bank*Y,Yaw,Ring,true,2.,true,true,true,true);
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>.001 && std::abs(H.Turn)<=22.50001);
            Yaw+=H.Turn;
            H=Guide(X,Bank*Y,Yaw,Ring,true,2.,true,true,true,true);
        }
        assert(H.Path==Leg::Axis && H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        for (int I=0; I<=20; ++I)
        {
            const double T=I*.05;
            const double Px=X+T*H.Travel*std::cos(R),Py=Bank*Y+T*H.Travel*std::sin(R);
            assert(std::abs(Py)<510.001 || std::abs(Px+10300.)>74.999);
            auto Next=Guide(Px,Py,Yaw,Ring,true,2.,true,true,true,true);
            if (Next.Path==Leg::None)
            {
                std::printf("flank gap %d %d %.1f %.1f %.1f\n",X,Y,Yaw,Px,Py);
                return 1;
            }
            if (I==20) assert(Next.Path==Leg::Ring && std::abs(Py)<.001);
        }
        ++Flanks;
    }
    assert(Guide(-10300.,603.,0.,Ring,true,2.,true,true,true,true).Path==Leg::None);
    assert(Guide(-10382.,670.,-90.,Ring,true,2.,true,true,true).Path==Leg::None);
    std::printf("PASS %d lamp flank angles\n",Flanks);
    // Follow either short bank and hand off behind the lamp, without
    // grazing the coping or drifting across the rock bed.
    for (int Fps : {30,60,120})
    {
        LookMotion View;
        const double Dt=1./Fps;
        assert(LookMotion::FromLamp(-10800.,200.));
        assert(!LookMotion::FromLamp(-10801.,0.) && !LookMotion::FromLamp(-9750.,0.));
        assert(!LookMotion::FromLamp(-10185.,201.));
        View.Observe(179.8,Dt);
        View.Observe(-179.8,Dt);
        assert(!View.Changing(Leg::Shore));
        for (int N=1;N<=Fps;++N)
        {
            View.Observe(-179.8+180.*N*Dt,Dt);
            assert(View.Changing(Leg::Lamp) && View.Changing(Leg::Shore));
            assert(!View.Changing(Leg::Ring) && !View.Changing(Leg::Axis));
            for (int Bank : {-1,1})
            {
                const bool FromBank=LookMotion::FromLamp(-10185.,Bank*46.54);
                assert(View.Changing(Leg::Ring,FromBank) && !View.Changing(Leg::Axis,FromBank));
            }
            assert(View.Changing(Leg::Ring,true) && !View.Changing(Leg::Axis,true));
        }
        for (int N=0;N<Fps/10;++N) View.Observe(.2,Dt);
        assert(!View.Changing(Leg::Lamp) && !View.Changing(Leg::Ring,true));
        View.Observe(174.,.5);
        assert(!View.Changing(Leg::Lamp) && !View.Changing(Leg::Ring,true));
    }
    int Shores=0;
    for (int Bank : {-1,1})
    for (int X : {-10390,-10388,-10358,-10317,-10315})
    for (int Y : {756,780,989,1200,1453,1510})
    for (int A=-180;A<180;++A)
    {
        double Yaw=A;
        auto H=Guide(X,Bank*Y,Yaw,Ring,true,2.,true,true,true,true,true);
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>.001 && std::abs(H.Turn)<=22.50001);
            Yaw+=H.Turn;
            H=Guide(X,Bank*Y,Yaw,Ring,true,2.,true,true,true,true,true);
        }
        assert(H.Path==Leg::Shore && H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+45.*H.Key)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Bank*Y+H.Travel*std::sin(R);
        assert(EndX>=-10390.001 && EndX<=-10314.999 && std::abs(EndY-740.*Bank)<.001);
        assert(Guide(EndX,EndY,Yaw,Ring,true,2.,true,true,true,true,true).Path==Leg::Lamp);
        ++Shores;
    }
    assert(Guide(-10358.,1453.,180.,Ring,true,2.,true,true,true,true).Path==Leg::None);
    assert(Guide(-10358.,1511.,180.,Ring,true,2.,true,true,true,true,true).Path==Leg::None);
    assert(Guide(-10358.,755.,180.,Ring,true,2.,true,true,true,true,true).Path==Leg::Lamp);
    std::printf("PASS %d shore approaches\n",Shores);
    int N=0;
    for (int X=-9750;X<=-6750;X+=50)
    for (int Y=-1900;Y<=1900;Y+=50)
    for (int A=-180;A<180;++A)
    {
        auto H=Guide(X,Y,A,Ring);
        if (H.Path==Leg::None) continue;
        double Yaw=A;
        if (H.Key<0)
        {
            assert(std::abs(H.Turn)>.01 && std::abs(H.Turn)<=22.500001);
            Yaw+=H.Turn;
            H=Guide(X,Y,Yaw,Ring);
        }
        assert(H.Key>=0 && H.Key<8 && H.Travel>0.);
        const double R=(Yaw+H.Key*45.)*.017453292519943295;
        const double EndX=X+H.Travel*std::cos(R),EndY=Y+H.Travel*std::sin(R);
        if (H.Path==Leg::Axis)
            assert(EndX>=-9750.001 && EndX<=-8649.999 && std::abs(EndY)<.001);
        else
            assert(std::abs(std::hypot(EndX-Ring,EndY)-230.)<.001 && std::abs(EndY)<=230.);
        ++N;
    }
    std::printf("PASS %d headings from side gates and central walk\n",N);
}
