#if __has_include("Prologue.h")
#include "Prologue.h"
#else
#include "../../Source/JinCi/Prologue.h"
#endif
#include "../../Source/JinCi/ListeningTiles.h"
#include <cassert>
#include <cstdio>

using namespace JinCi;

namespace
{
void TestListeningTiles()
{
    using T=ListeningTiles;
    for (int j=0;j<4;++j)
        for (int i=-2;i<=2;++i)
        {
            assert(T::Contact(T::X(i),T::Y(j))==5*j+i+2);
            assert(T::Contact(T::X(i)+36,T::Y(j))<0);
            assert(T::Contact(T::X(i),T::Y(j)+49)<0);
        }
    T quiet;
    assert(quiet.Step(T::X(0),T::Y(0),true,false,.1)<0);
    assert(quiet.Step(T::X(0),T::Y(0),true,true,.1)<0);
    assert(quiet.Step(T::X(1),T::Y(0),false,true,.1)<0);
    assert(quiet.Step(T::X(1),T::Y(0),true,true,.1)==3);
    assert(quiet.Step(T::X(1)+36,T::Y(0),true,true,.01)<0);
    assert(quiet.Step(T::X(1),T::Y(0),true,true,.01)<0);
    assert(T::Within(T::X(1)+36,T::Y(0)));
    assert(quiet.Step(T::X(1)+36,T::Y(0),true,true,.2)<0);
    assert(quiet.Step(T::X(1),T::Y(0),true,true,.2)<0);
    assert(T::Gain(true)<T::Gain(false));
    for (int fps:{30,60,120})
        for (double speed:{240.,600.})
        {
            T path;
            int hits=0;
            for (double x=T::X(-3);x<T::X(3);x+=speed/fps)
            {
                const int cell=path.Step(x,T::Y(1),true,true,1./fps);
                if (cell>=0) { assert(cell==5+hits); ++hits; }
            }
            assert(hits==5);
        }
}

void TestYardGuide()
{
    for (double Y:{-2930.,0.,2930.})
        assert(YardAt(-16100,Y,true,false,false,false,false)==YardCue::Outside);
    for (double X:{-23000.,-18400.,-7800.,-7000.})
        assert(YardAt(X,-4900,true,false,false,false,false)==YardCue::Outside);
    for (double Y:{-5600.,5600.})
    {
        assert(YardAt(-14700,Y,true,false,false,false,false)==YardCue::AlongWall);
        assert(YardAt(-9200,Y,true,false,false,false,false)==YardCue::Return);
    }
    assert(YardAt(-16100,4900,true,false,false,false,false)==YardCue::Listen);
    assert(YardAt(-16100,-4900,false,false,false,false,false)==YardCue::AlongWall);
    assert(YardAt(-16100,-4900,true,false,false,false,false)==YardCue::SeekCups);
    assert(YardAt(-16100,-4900,true,false,true,true,true)==YardCue::AlongWall);
    assert(YardAt(-16100,-5560,true,true,false,false,true)==YardCue::TryCups);
    for (bool Full:{false,true})
    {
        assert(YardAt(-16100,-5560,true,true,true,true,Full)==YardCue::Pouring);
        assert(YardAt(-16100,-5560,true,true,false,true,Full)==
            (Full ? YardCue::SmallFull : YardCue::LargeEmpty));
    }
}

void TestJournal()
{
    Prologue P;
    assert(!P.Note(-1) && !P.Note(6) && !P.Has(32));
    assert(!P.Learn(2) && !P.Knows(-1) && !P.Teach(4));
    assert(P.Learn(1) && !P.Learn(1) && P.Knows(1) && !P.Knows(0));
    assert(P.Learn(0) && P.Clues==3 && P.Count()==0 && P.Hint()==0);
    P.Restore(-1,-1,-1);
    assert(!P.Rubbings && !P.Clues && !P.Lessons);
    P.Restore(64|1,4|2,16|8);
    assert(P.Rubbings==1 && P.Clues==2 && P.Lessons==8);
    std::array<int,6> Order{0,1,2,3,4,5};
    int Paths=0;
    do
    {
        P.Restore(0,3,0);
        for (int N=1; N<=6; ++N)
        {
            const int Id=Order[N-1];
            assert(!P.Has(Id) && P.Note(Id) && P.Has(Id));
            assert(P.Count()==N && !P.Note(Id) && P.Count()==N);
            assert(P.Branches()==(N>=2) && P.Returns()==(N>=4));
            // Finish first, collect later; or collect first and clear later.
            assert(!P.Epilogue(false) && P.Epilogue(true)==(N==6));
            Prologue Reloaded;
            Reloaded.Restore(P.Rubbings,P.Clues,P.Lessons);
            assert(Reloaded.Count()==N && Reloaded.Knows(0) && Reloaded.Knows(1));
            assert(Reloaded.Has(Id) && !Reloaded.Note(Id) && Reloaded.Hint()==0);
            P=Reloaded;
        }
        assert(P.Rubbings==63 && P.Epilogue(true));
        ++Paths;
    }
    while (std::next_permutation(Order.begin(),Order.end()));
    assert(Paths==720);
}

struct Practice
{
    Prologue P;
    Resonance Spirit;
    static constexpr int Paper=99;
    PrologueEvent Frame(float Dt,bool Near=true,bool Locked=true,bool Visible=true)
    {
        const bool Contact=Spirit.Step(Dt) && Spirit.Aim==Paper && Visible;
        return P.Step(Dt,Spirit,Near,Locked,Contact);
    }
    void StartRing()
    {
        assert(Frame(.01f).Changed && P.Hint()==1);
        assert(Spirit.Start(MoveKind::Seal,Paper));
        assert(!Frame(.13f).Changed && !P.Warning);
        assert(Frame(.02f).Changed && P.Hint()==2 && P.Warning==P.Duration);
    }
};

void TestPractice()
{
    Practice A;
    auto& P=A.P;
    auto& S=A.Spirit;
    A.StartRing();
    assert(S.Breath==88 && S.Life==100);
    A.Frame(1.875f);
    assert(S.Start(MoveKind::Echo));
    const auto Echo=A.Frame(.125f);
    assert(Echo.Changed && Echo.Reflected && !Echo.Missed);
    assert(P.Hint()==3 && !P.Warning && S.SpentEcho && S.Breath==100);
    assert(!S.Start(MoveKind::Dodge)); // The echo animation is still active.
    assert(!A.Frame(.5f).Changed && P.Hint()==3);
    assert(S.Start(MoveKind::Dodge));
    assert(A.Frame(.01f).Changed && S.Breath==75 && P.Hint()==4);
    assert(!A.Frame(.5f).Changed && P.Lessons==15);
    // Repeat the exercise after completion. Mastery is not awarded twice.
    assert(S.Start(MoveKind::Seal,Practice::Paper));
    assert(!A.Frame(.15f).Changed && P.Warning==2);
    A.Frame(1.9f);
    assert(S.Start(MoveKind::Echo));
    const auto Again=A.Frame(.1f);
    assert(Again.Reflected && !Again.Changed && P.Hint()==4 && !P.Warning);
}

void TestSkipAndResume()
{
    Practice A;
    auto& P=A.P;
    auto& S=A.Spirit;
    assert(!A.Frame(.1f,false).Changed && P.Lessons==0);
    assert(S.Start(MoveKind::Seal,Practice::Paper));
    assert(!A.Frame(.15f,true,false).Changed && !P.Warning); // No F lock.
    assert(A.Frame(.5f).Changed && P.Hint()==1);
    assert(S.Start(MoveKind::Seal,Practice::Paper));
    assert(!A.Frame(.15f,true,true,false).Changed && !P.Warning); // Missed trace.
    A.Frame(.5f);
    assert(S.Start(MoveKind::Seal,17));
    assert(!A.Frame(.15f).Changed && !P.Warning); // Other target.
    A.Frame(.5f);
    assert(S.Start(MoveKind::Seal,Practice::Paper));
    assert(A.Frame(.15f).Changed && P.Warning==2);
    A.Frame(.5f,false);
    assert(!P.Warning && P.Hint()==2);
    A.Frame(.1f,true,false);
    assert(!P.Warning);
    assert(!A.Frame(.1f).Changed && P.Warning==2);
    P.Restore(3,1,P.Lessons);
    assert(P.Hint()==2 && !P.Warning && P.Branches() && P.Knows(0));
    assert(P.Teach(3) && !P.Teach(3) && P.Hint()==2);
    assert(P.Teach(2) && P.Hint()==4);
    A.Frame(.1f);
    assert(!P.Warning);
}

void TestReleaseDuringEcho()
{
    for (int Hz:{30,60,120,144})
    {
        Practice A;
        A.StartRing();
        auto& P=A.P;
        assert(P.Note(1) && P.Learn(0));
        for (int N=0;N<Hz*2;++N) A.Frame(1.f/Hz);
        const auto Breath=A.Spirit.Breath;
        assert(P.Warning>0 && P.StopPracticeWave() && !P.StopPracticeWave());
        assert(!P.Warning && P.Hint()==2 && P.Has(1) && P.Knows(0));
        assert(A.Spirit.Breath==Breath && A.Spirit.Life==100);
        for (int N=0;N<Hz*3;++N)
        {
            const auto E=A.Frame(1.f/Hz,true,false);
            assert(!E.Missed && !E.Changed && !E.Reflected && !P.Warning);
        }
        A.Frame(1.f/Hz);
        assert(P.Warning==P.Duration && P.Hint()==2);
        A.Frame(1.9f);
        assert(A.Spirit.Start(MoveKind::Echo) && A.Frame(.1f).Reflected);
        assert(P.Hint()==3 && !P.Warning && !P.StopPracticeWave());
    }
}

void TestHarmlessWindow()
{
    Practice A;
    A.StartRing();
    auto& P=A.P;
    auto& S=A.Spirit;
    S.Life=40;
    A.Frame(1.8f);
    assert(S.Start(MoveKind::Echo));
    const auto Late=A.Frame(.20f);
    assert(Late.Missed && !Late.Reflected && !Late.Changed && P.Warning==2);
    assert(S.Life==40 && S.Motion==MoveKind::Echo && S.Breath==85 && !S.SpentEcho);
    assert(!S.Recoil && !S.Invulnerable && P.Hint()==2);
    A.Frame(1.9f);
    assert(S.Start(MoveKind::Dodge));
    assert(A.Frame(.1f).Missed && P.Hint()==2 && S.Motion==MoveKind::Dodge);
    A.Frame(1.f);
    assert(S.Start(MoveKind::Seal,Practice::Paper));
    A.Frame(.15f);
    assert(P.Warning<.86f && P.Warning>.84f);
    assert(A.Frame(.85f).Missed && S.Life==40 && !S.Recoil && !S.Invulnerable);
    assert(P.Warning==2 && P.Hint()==2 && S.Drinks==2);
    A.Frame(1.95f);
    assert(S.Start(MoveKind::Echo));
    Bell Other;
    assert(S.Wave(Other,true)==WaveResult::Reflected);
    assert(A.Frame(.05f).Missed && P.Hint()==2); // One reflection per window.
    S.Life=0;
    assert(!A.Frame(.1f).Changed && !P.Warning);
}

void TestRates(int Hz)
{
    Practice A;
    const float Tick=1.f/Hz;
    A.Frame(Tick);
    assert(A.Spirit.Start(MoveKind::Seal,Practice::Paper));
    for (int N=0; N<Hz && !A.P.Warning; ++N) A.Frame(Tick);
    assert(A.P.Warning==2);
    for (int N=0; N<2*Hz; ++N)
    {
        if (N==2*Hz-Hz/10) assert(A.Spirit.Start(MoveKind::Echo));
        const auto E=A.Frame(Tick);
        assert(!E.Missed && E.Reflected==(N==2*Hz-1));
    }
    assert(A.P.Hint()==3 && !A.P.Warning);
}
}

int main()
{
    TestListeningTiles();
    TestYardGuide();
    TestJournal();
    TestPractice();
    TestSkipAndResume();
    TestReleaseDuringEcho();
    TestHarmlessWindow();
    for (int Hz:{30,60,120,144}) TestRates(Hz);
    std::puts("Prologue: 720 journal orders, clues, practice, skip, reload and reflection windows passed");
}
