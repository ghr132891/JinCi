#include "../../Source/JinCi/YiJiangPose.h"
#include <cassert>
#include <cstdio>

using namespace JinCi;

namespace
{
PondProgress Prepared(int Mask)
{
    PondProgress P;
    assert(Apply(P,PondAction::SouthMechanism));
    assert(Apply(P,PondAction::NorthWinch));
    assert(Apply(P,PondAction::FinishDrain));
    if (Mask&1) assert(Apply(P,PondAction::CollectWedge));
    if (Mask&2) assert(Apply(P,PondAction::ArmPillar));
    return P;
}

struct Trial
{
    Sanctum B;
    Resonance S;
    SanctumInput I;
    explicit Trial(int Mask=0)
    {
        auto P=Prepared(Mask);
        assert(!B.Prepare(PondProgress{}));
        assert(!B.Begin(S));
        assert(B.Prepare(P) && B.Cue()==SanctumCue::Confirm);
        assert(B.Available==Mask && B.Begin(S) && B.Fighting() && B.Attempt==1);
        assert(!B.Begin(S) && !B.Prepare(P));
        assert(!B.Clean && !B.Broken && B.Phase==1 && B.Mist==1000);
        assert(P.HasWedge==bool(Mask&1) && P.PillarReady==bool(Mask&2));
        I.Height=80;
        I.Side=-1;
    }
    SanctumEvent Tick(double Dt)
    {
        if (B.Fighting() && !I.Paused) S.Step(float(Dt));
        auto Event=B.Step(Dt,I,S);
        I.Q=I.G=I.Seal=I.Skip=false;
        return Event;
    }
    SanctumEvent Cast(bool Q,bool G)
    {
        I.Q=Q;
        I.G=G;
        return Tick(0);
    }
    SanctumEvent Seal(double Dt)
    {
        I.Distance=380;
        I.Seal=true;
        return Tick(Dt);
    }
    void Resume()
    {
        assert(B.Transition==2 && B.State==SanctumState::Change);
        assert(!Tick(1.999).Resumed && Tick(.001).Resumed && B.Fighting());
        assert(B.Time==0 && B.Cycle==0 && B.Phase==2);
    }
};

void TestTools()
{
    for (int Mask=0;Mask<4;++Mask)
    {
        Trial T(Mask);
        assert(T.Seal(0).Blocked && !T.B.Won());
        const auto E=T.Cast(true,true);
        assert(E.MissingQ==!(Mask&1) && E.MissingG==!(Mask&2));
        assert(E.QUsed==bool(Mask&1) && E.GUsed==bool(Mask&2));
        assert(T.B.UsedMask()==Mask && T.B.Mist==((Mask&2) ? 500 : 1000));
        if (Mask&2)
        {
            assert(E.PhaseChanged);
            assert(T.Cast(true,true).Wait);
            T.Resume();
        }
        auto Again=T.Cast(true,true);
        assert(!Again.QUsed && !Again.GUsed && !Again.MistDamage);
    }
    Trial FirstG(3);
    assert(FirstG.Cast(false,true).PhaseChanged);
    assert(FirstG.Cast(true,false).Wait && !FirstG.B.Clean);
    FirstG.I.Skip=true;
    FirstG.I.Seal=true;
    assert(FirstG.Tick(0).Resumed && FirstG.B.Mist==500);
    assert(FirstG.Cast(true,false).QUsed && FirstG.B.UsedMask()==3);
    Trial FirstQ(3);
    assert(FirstQ.Cast(true,false).QUsed && !FirstQ.B.Broken);
    assert(FirstQ.Cast(false,true).GUsed);
    FirstQ.Resume();
    assert(FirstQ.B.UsedMask()==3);
    for (int Mist=1; Mist<=1000; ++Mist)
    {
        Trial T(2);
        T.B.Mist=Mist;
        T.B.Phase=Mist<=500 ? 2 : 1;
        const auto E=T.Cast(false,true);
        assert(T.B.Mist==std::max(0,Mist-500));
        assert(T.B.Won()==(Mist<=500) && E.Commit==T.B.Won());
        if (!T.B.Won())
        {
            T.Resume();
            assert(T.B.Limit==Mist-500 && T.B.Broken && T.B.Open());
            assert(!T.Cast(false,true).GUsed && T.B.Mist==Mist-500);
        }
    }
}

void TestCore()
{
    Trial T;
    T.I.Distance=460;
    T.Tick(1.81);
    assert(T.S.Start(MoveKind::Echo));
    T.I.Frame=10;
    auto E=T.Tick(.19);
    assert(E.Ring && E.Reflected && E.WindowOpened && T.B.Mist==950);
    assert(T.S.Life==100 && T.S.SpentEcho && T.S.Breath==100);
    assert(!T.Seal(.25).SealHit && T.B.Time==2); // duplicate frame
    T.I.Frame=11;
    T.I.Visible=false;
    assert(!T.Seal(.25).SealHit);
    T.I.Frame=12;
    T.I.Visible=true;
    T.I.Seal=true;
    T.I.Distance=461;
    assert(!T.Tick(.25).SealHit);
    T.I.Frame=13;
    assert(T.Seal(3.499).SealHit && T.B.Cue()==SanctumCue::LotusOpen);
    T.I.Frame=14;
    assert(T.Seal(.001).Blocked && !T.B.Open() && T.B.Mist==925);
    T.I.Frame=15;
    E=T.Tick(8);
    assert(E.CycleEnd && E.Healed==15 && T.B.Mist==940 && T.B.Time==0);
    assert(!T.Tick(14).CycleEnd && T.B.Mist==940);

    Trial Late;
    Late.I.Distance=460;
    Late.Tick(1.8);
    assert(Late.S.Start(MoveKind::Echo));
    const auto Hit=Late.Tick(.2);
    assert(Hit.Damage==20 && !Hit.Reflected && Late.B.Missed==1);
    Late.I.Distance=461;
    const auto Miss=Late.Tick(14);
    assert(Miss.WindowOpened && Late.B.Open() && Late.S.Life==80);

    Trial Avoid;
    Avoid.I.Distance=100;
    Avoid.Tick(1.9);
    assert(Avoid.S.Start(MoveKind::Dodge));
    assert(Avoid.Tick(.1).Evaded && Avoid.S.Life==100 && Avoid.B.Missed==1);
    Avoid.I.Distance=800;
    Avoid.Tick(14);
    assert(Avoid.B.Window==4 && !Avoid.B.Missed);
    Avoid.B.Mist=501;
    E=Avoid.Seal(.1);
    assert(E.PhaseChanged && Avoid.B.Mist==476 && !Avoid.B.Window);
    Avoid.Resume();
    assert(Avoid.B.Limit==500 && Avoid.B.Period()==12);
    Avoid.I.Side=-1;
    Avoid.I.Distance=600;
    assert(Avoid.Tick(12).Healed==15 && Avoid.B.Mist==491);
    Avoid.I.Side=1;
    assert(Avoid.Tick(12).Healed==9 && Avoid.B.Mist==500);

    Trial Cap(3);
    Cap.B.Mist=760;
    Cap.Cast(false,true);
    Cap.Resume();
    assert(Cap.B.Mist==260 && Cap.B.Limit==260);
    assert(Cap.Seal(1).SealHit && Cap.B.Mist==235);
    Cap.I.Distance=1000;
    assert(Cap.Tick(11).Healed==15 && Cap.B.Mist==250);
    Cap.I.Side=1;
    assert(Cap.Tick(12).Healed==10 && Cap.B.Mist==260);
    Cap.Seal(1);
    Cap.I.Distance=700;
    Cap.I.Q=true;
    assert(!Cap.Tick(11).Healed && Cap.B.Mist==235);
}

void TestTide()
{
    Trial T(1);
    T.I.Side=0;
    T.I.Height=0;
    T.Tick(6);
    assert(T.B.Cue()==SanctumCue::Rise && T.B.SpeedScale()==1);
    T.Tick(1);
    assert(T.B.SpeedScale()==.5 && T.B.Wet>.7 && T.S.Life==100);
    T.I.Height=80;
    T.Tick(.1);
    assert(T.B.SpeedScale()==1 && !T.B.Wet);
    T.I.Height=0;
    T.Tick(.8);
    assert(T.B.Wet>.79 && T.S.Life==100);
    T.I.Q=true;
    assert(T.S.Start(MoveKind::Echo));
    auto E=T.Tick(.1);
    assert(E.Wave && E.QUsed && !E.Reflected && E.Damage==30);
    assert(T.B.SpeedScale()==1 && !T.B.Wet && !T.B.Broken);
    assert(T.B.WaterHeight(-1)==60 && T.B.WaterHeight(1)==60);
    assert(!T.Tick(6).WetDamage && T.B.WaterHeight(1)==-10);
    assert(T.S.Life==70 && !T.B.Open());

    Trial D;
    D.I.Height=0;
    D.Tick(7.85);
    assert(D.S.Start(MoveKind::Dodge));
    E=D.Tick(.15);
    assert(E.Wave && E.Evaded && !E.Damage && D.S.Life==97);
    E=D.Tick(6);
    assert(E.WetDamage==18 && E.Damage==18 && D.S.Life==79);

    Trial S(3);
    S.Cast(true,true);
    S.Resume();
    assert(S.B.SafeSide()==-1);
    S.Tick(8);
    assert(S.S.Life==100 && S.B.WaterHeight(1)==110 && S.B.WaterHeight(-1)==60);
    assert(S.B.Cue()==SanctumCue::Crest);
    S.Tick(2);
    assert(S.B.Cue()==SanctumCue::Falling);
    S.Tick(2);
    assert(S.B.SafeSide()==1 && S.B.Cycle==1);
    E=S.Tick(8);
    assert(E.Wave && E.Damage==30 && !E.WetDamage);
}

// LotusStage uses the 80 cm upper tread as the overflow threshold. Sample
// both rise and retreat, including the exact instants the lip is level.
void TestOverflow(int Hz)
{
    for (bool Clean : {false,true})
    {
        Trial T(3);
        for (int Frame=0; Frame<=14*Hz; ++Frame)
        {
            T.B.Time=double(Frame)/Hz;
            assert(T.B.WaterHeight(-1)<=60 && T.B.WaterHeight(1)<=60);
        }
        T.B.Time=0;
        T.Cast(Clean,true);
        T.Resume();
        for (int Cycle=0; Cycle<2; ++Cycle)
        {
            T.B.Cycle=Cycle;
            const int Dry=Cycle ? 1 : -1;
            for (int Frame=0; Frame<=12*Hz; ++Frame)
            {
                T.B.Time=double(Frame)/Hz;
                const double Low=T.B.WaterHeight(0), High=T.B.WaterHeight(-Dry);
                assert(T.B.SafeSide()==Dry && T.B.WaterHeight(Dry)==Low && Low<=60);
                assert((High>80)==(Frame*2>15*Hz && Frame*2<21*Hz));
                const double Gap=High-Low;
                assert(Gap>=0 && Gap<=50);
                if (High>80) assert(Low>42.5 && Gap>37.5);
            }
        }
    }
}

void TestPriorityAndRetry()
{
    // Simulate a valid last seal, lethal wave and full second of black water
    // ending on the same frame. Victory or transition must cancel both hits.
    for (int Mist : {25,501})
    {
        Trial T;
        T.I.Height=0;
        T.I.Distance=390;
        T.B.Mist=Mist;
        T.B.Phase=Mist==25 ? 2 : 1;
        T.B.Broken=true;
        T.B.Time=7;
        T.S.Life=1;
        auto E=T.Seal(1);
        assert(!E.Damage && T.S.Life==1 && !E.Wave && !E.Failure);
        assert(E.Victory==(Mist==25) && E.PhaseChanged==(Mist==501));
    }
    Trial End;
    End.B.Mist=25;
    End.B.Phase=2;
    End.B.Time=11.9;
    End.B.Broken=true;
    auto Last=End.Seal(.1);
    assert(Last.Commit && !Last.Healed && !Last.CycleEnd && End.B.Won());

    for (int Mask=0;Mask<4;++Mask)
    {
        Trial T(Mask);
        T.Cast(true,true);
        if (Mask&2) T.Resume();
        T.I.Height=0;
        T.S.Life=10;
        T.I.Distance=380;
        assert(T.Tick(2).Failure && T.S.Life==0 && T.B.Cue()==SanctumCue::Retry);
        const int Before=T.B.Mist;
        assert(!T.Tick(100).Healed && T.B.Mist==Before);
        assert(T.B.Retry(T.S) && T.S.Life==100 && T.B.Available==Mask && T.B.Attempt==2);
        assert(!T.B.UsedMask() && !T.B.Missed && T.B.Mist==1000 && T.B.Phase==1);
        assert(T.B.Retreat(T.S) && !T.B.Fighting() && T.B.Prepare(Prepared(3)));
        assert(T.B.Begin(T.S) && T.B.Available==3 && T.B.Attempt==3);
        T.I.Paused=true;
        T.Cast(true,true);
        T.Tick(28);
        assert(!T.B.Time && !T.B.UsedMask() && T.S.Life==100);
    }
}

void TestEnding()
{
    for (int Used=0;Used<4;++Used)
    {
        Trial T(3);
        T.Cast(Used&1,Used&2);
        if (Used&2) T.Resume();
        T.B.Phase=2;
        T.B.Mist=25;
        T.B.Window=1;
        auto E=T.Seal(.01);
        assert(E.Victory && E.Commit && T.B.Won() && T.B.Outcome==Used);
        assert(!T.B.Retry(T.S) && !T.B.Prepare(Prepared(3)) && !T.B.Retreat(T.S));
        assert(T.B.Shot()==SanctumShot::Lotus);
        assert(!T.Tick(3).Commit);
        assert(T.B.Shot()==((Used&2) ? SanctumShot::EmptyLock : SanctumShot::Beam));
        T.Tick(2);
        assert(T.B.Shot()==((Used&1) ? SanctumShot::Bronze : SanctumShot::Pier));
        T.Tick(2);
        assert(T.B.Shot()==SanctumShot::Bridge);
        assert(T.Tick(5).Returned && !T.Tick(.01).Returned);
        assert(!T.B.Replay(T.B));
        Sanctum Copy;
        assert(T.B.Replay(Copy) && Copy.ReplayOnly && Copy.Available==3);
        Resonance Separate;
        assert(Copy.Begin(Separate));
        Copy.Mist=25;
        SanctumInput I;
        I.G=true;
        auto R=Copy.Step(0,I,Separate);
        assert(R.Victory && !R.Commit && T.B.Outcome==Used);
        I.Skip=true;
        assert(Copy.Step(0,I,Separate).Returned && Copy.Outcome==2);

        Sanctum Saved;
        assert(!Saved.RestoreEnding(4) && !Saved.RestoreEnding(3,1));
        assert(Saved.RestoreEnding(Used,3) && Saved.Won() && Saved.Outcome==Used);
        assert(Saved.State==SanctumState::Cleared && !Saved.Prepare(Prepared(3)));
    }
}

// Same conservative dry route as test_finale.py. Stand back for every ring,
// spend four grounded casts at most, then move to the marked high platform.
// Using the actual Resonance clock covers payment and exhaustion between casts.
int DryRoute(int Mask,bool UseTools,int Hz)
{
    Trial T(Mask);
    if (UseTools) T.Cast(true,true);
    const float Dt=1.f/Hz;
    int Cycles=1, Imprints=0, Attempts=0, Rings=0;
    for (int N=0;N<Hz*600;++N)
    {
        auto& B=T.B;
        T.I.Side=B.SafeSide() ? B.SafeSide() : -1;
        T.I.Distance=700;
        T.I.Seal=false;
        if (B.Fighting())
        {
            if (B.Time>=2.5 && B.Time<5.95 && B.Open())
            {
                T.I.Distance=380;
                if (T.S.Ready() && Attempts<4)
                {
                    assert(T.S.Start(MoveKind::Seal,0));
                    ++Attempts;
                }
            }
            T.I.Seal=T.S.Step(Dt);
        }
        T.I.Frame=N+1;
        auto E=B.Step(Dt,T.I,T.S);
        if (E.Ring) ++Rings;
        if (E.SealHit) ++Imprints;
        assert(!E.Blocked && !E.Failure && !E.Reflected && T.S.Life==100);
        if (E.Victory)
        {
            assert(E.Commit && B.Outcome==(UseTools ? Mask : 0) && Rings==Cycles);
            return Cycles;
        }
        if (E.CycleEnd || E.PhaseChanged)
        {
            assert(Imprints<=4);
            Attempts=Imprints=0;
            ++Cycles;
        }
    }
    assert(false);
    return 0;
}

void TestRecoil()
{
    assert(YiJiangPose::Recoil(-1,0)==0 && YiJiangPose::Recoil(.45,0)==0);
    assert(YiJiangPose::Recoil(.57,0)>.08 && YiJiangPose::Recoil(.57,1)==0);
    assert(YiJiangPose::Recoil(.82,1)>.109 && YiJiangPose::Recoil(1.54,1)==0);
    for (int Side : {0,1})
        for (int Rate : {24,30,60,120,144})
        {
            const double PeakTime=.66+.16*Side;
            double MaxDip=0.;
            int PeakFrame=0;
            for (int Frame=0;Frame<=Rate*2;++Frame)
            {
                const double Time=double(Frame)/Rate;
                const double Dip=YiJiangPose::Recoil(Time,Side);
                assert(Dip>=0 && Dip<=.145);
                if (Time<PeakTime-.21 || Time>PeakTime+.71) assert(Dip<1.e-12);
                if (Dip>MaxDip) { MaxDip=Dip; PeakFrame=Frame; }
            }
            assert(std::abs(PeakFrame-Rate*PeakTime)<1.);
            assert(std::abs(MaxDip-(.145-.035*Side))<.002);
        }
}

void TestApparition(int Hz)
{
    Sanctum B;
    B.State=SanctumState::Combat;
    double Last=YiJiangPose::DrumBase(0);
    assert(Last>1000 && YiJiangPose::DrumBase(.45)==548. && YiJiangPose::DrumBase(.54)==548.);
    for (int K=1;K<=2*Hz;++K)
    {
        const double T=double(K)/Hz;
        const double Base=YiJiangPose::DrumBase(T);
        assert(Base>=548 && (T<.45 ? Base<=Last : (T<=.54 || Base>=Last)));
        Last=Base;
    }
    assert(Last>1000);
    const auto Rest=YiJiangPose::Sample(B,-1,-1);
    assert(Rest.Current==0 && Rest.Gesture==0 && Rest.Veil==1);
    B.Time=2;
    assert(YiJiangPose::Sample(B,-1,-1).Gesture>3.5);
    B.Time=8;
    assert(YiJiangPose::Sample(B,.48,-1).Bow>5);
    const auto First=YiJiangPose::Sample(B,-1,-1);
    B.Phase=2;
    const auto Second=YiJiangPose::Sample(B,-1,-1);
    assert(First.Current>0 && First.Current<Second.Current && Second.Current==1);
    B.Clean=true;
    double Prior=1;
    for (int K=0;K<2*Hz;++K)
    {
        const auto P=YiJiangPose::Sample(B,-1,double(K)/Hz);
        assert(P.Veil<=Prior && P.Veil>=0 && P.Current==1);
        Prior=P.Veil;
    }
    assert(Prior==0 && B.Time==8 && B.WaterHeight(1)==110);
    B.State=SanctumState::Defeat;
    const auto Retry=YiJiangPose::Sample(B,-1,-1);
    assert(Retry.Current==0 && Retry.Veil==1 && Retry.Gesture==0);
}

void TestRate(int Hz)
{
    constexpr int Expected[]={28,20,6,5};
    for (int Mask=0;Mask<4;++Mask)
    {
        assert(DryRoute(Mask,false,Hz)==28);
        assert(DryRoute(Mask,true,Hz)==Expected[Mask]);
    }
    Trial T;
    T.I.Height=0;
    int Rings=0,Waves=0,Ticks=0;
    for (int N=0;N<Hz*14;++N)
    {
        const auto E=T.Tick(1.f/Hz);
        Rings+=int(E.Ring);
        Waves+=int(E.Wave);
        Ticks+=E.WetDamage/3;
    }
    assert(Rings==1 && Waves==1 && Ticks==7 && T.S.Life==49 && T.B.Cycle==1);
}
}

int main()
{
    TestTools();
    TestCore();
    TestTide();
    TestPriorityAndRetry();
    TestEnding();
    TestRecoil();
    for (int Hz:{30,60,120,144}) { TestRate(Hz); TestApparition(Hz); TestOverflow(Hz); }
    std::puts("PASS sanctum: apparition and purification, 1000 pillar thresholds, echo/armor, tide, priority, retry, endings, isolated replay and dry routes 28/20/6/5 at 30/60/120/144 Hz");
}
