#include "../../Source/JinCi/Resonance.h"
#include "../../Source/JinCi/BowlProfile.h"
#include <cassert>
#include <cmath>
#include <cstdio>
using namespace JinCi;

static void TestCupFlow()
{
    double Previous=0;
    for (int I=0;I<=100;++I)
    {
        const double Fill=I*.01;
        const double Z=BowlProfile::Height(Fill);
        const double Bottom=BowlProfile::Volume(29.25), Top=BowlProfile::Volume(66.75);
        assert(Z>Previous && Z>=29.25 && Z<=66.75);
        assert(std::abs((BowlProfile::Volume(Z)-Bottom)/(Top-Bottom)-Fill)<.0001);
        assert(BowlProfile::Radius(Z)>=16 && BowlProfile::Radius(Z)<40);
        Previous=Z;
    }
    for (int L=0;L<=5;++L)
        for (int S=0;S<=3;++S)
            for (int K=0;K<=6;++K)
            {
                if (L && L<5 && S && S<3) continue;
                Shrine State;
                State.Faces={0,2,3,1};
                State.Large=L; State.Small=S;
                Shrine Target=State;
                CupStream Motion;
                const bool Valid=Target.Pour(K);
                assert(Motion.Start(State,K)==Valid);
                if (!Valid) { assert(!Motion.Active()); continue; }
                assert(!Motion.Start(State,1) && Motion.Step(0)==-1);
                Motion.Leave=true;
                for (int I=1;I<20;++I)
                {
                    assert(Motion.Step(Motion.Duration/20)==-1);
                    assert(Motion.Active() && Motion.Leave && !State.Solved());
                    assert(State.Large==L && State.Small==S);
                    const float Large=Motion.Large(State),Small=Motion.Small(State);
                    assert(Large>=0 && Large<=5 && Small>=0 && Small<=3);
                    if (K>=5) assert(std::abs(Large+Small-L-S)<.00001f);
                }
                assert(Motion.Step(2)==K && !Motion.Active() && Motion.Step(2)==-1);
                assert(State.Pour(K) && State.Large==Target.Large && State.Small==Target.Small);
                assert(Motion.Large(State)==State.Large && Motion.Small(State)==State.Small);
            }
    std::puts("PASS cup volume profile, all legal transitions, conservation, deferred exit, single commit");
}

static void TestCupGuide()
{
    Shrine S;
    assert(S.NextPour()==0);
    S.Faces={0,2,3,1};
    // Compute distances independently by relaxing edges backwards from (4,3).
    int Cost[6][4];
    for (auto& Row:Cost) for (int& Value:Row) Value=100;
    Cost[4][3]=0;
    for (int Pass=0;Pass<24;++Pass)
        for (int L=0;L<=5;++L)
            for (int B=0;B<=3;++B)
                for (int K=1;K<=6;++K)
                {
                    Shrine To=S;
                    To.Large=L; To.Small=B;
                    if (To.Pour(K)) Cost[L][B]=std::min(Cost[L][B],1+Cost[To.Large][To.Small]);
                }
    assert(Cost[0][0]==6);
    int Checked=0;
    for (int L=0;L<=5;++L)
        for (int B=0;B<=3;++B)
        {
            if (L && L<5 && B && B<3) continue;
            S.Large=L; S.Small=B;
            ++Checked;
            CupGuide Menu;
            Menu.Hint(S);
            assert(S.Large==L && S.Small==B);
            if (S.Solved()) { assert(!Menu.Suggested && S.NextPour()==0); continue; }
            assert(Menu.Suggested && Cost[L][B]<24);
            Menu.Select(2);
            assert(!Menu.Suggested);
            Menu.RequestReset(S);
            assert(Menu.ResetPending==bool(L || B));
            Menu.Select(Menu.Selection);
            assert(!Menu.ResetPending && S.Large==L && S.Small==B);
            for (int Left=Cost[L][B];Left>0;--Left)
            {
                Menu.Hint(S);
                assert(Menu.Suggested && S.Pour(Menu.Accept()));
                assert(!Menu.Suggested && Cost[S.Large][S.Small]==Left-1);
            }
            assert(S.Solved());
        }
    assert(Checked==16);
    S.Large=2; S.Small=3;
    CupGuide Menu;
    Menu.RequestReset(S);
    assert(Menu.ResetPending && S.Pour(Menu.Accept()) && !Menu.ResetPending);
    assert(!S.Large && !S.Small && Menu.Selection==1);
    std::puts("PASS 16 legal cup states, shortest hints, preview isolation and reset confirmation");
}

int main()
{
    TestCupFlow();
    TestCupGuide();
    using K=MoveKind;
    using R=WaveResult;
    Resonance P;
    Bell Duo[2];
    assert(FirstThreat(Duo,3)==-1);
    Duo[0].Warning=.8f; Duo[1].Warning=.1f;
    assert(FirstThreat(Duo,3)==1 && FirstThreat(Duo,1)==0);
    assert(FirstThreat(Duo,0)==-1);
    Duo[0].Warning=.1f;
    assert(FirstThreat(Duo,3)==0);
    Duo[0].Clean(100);
    assert(FirstThreat(Duo,3)==1);
    Duo[1].ResetEncounter();
    assert(FirstThreat(Duo,3)==-1);
    Bell A, B;
    P.Breath=11;
    assert(!P.Start(K::Seal) && P.Breath==11);
    P.Breath=12;
    assert(P.Start(K::Seal,1) && !P.Start(K::Dodge) && !P.Step(.13f));
    assert(P.Step(.02f) && !P.Step(.6f) && P.Breath==0 && P.Ready());
    P.Step(.4f);
    assert(P.Breath>9.999f && P.Breath<10.001f);
    P={};
    assert(P.Start(K::Dodge));
    P.Step(.219f);
    assert(P.Wave(A,true)==R::Evaded);
    P.Step(.002f);
    assert(P.Wave(A,true)==R::Hurt && P.Life==80);
    assert(P.Wave(B,true)==R::Protected);
    P.Step(.7f);
    assert(P.Start(K::Echo));
    P.Step(.199f);
    assert(P.Wave(A,true)==R::Reflected && A.Mist==50);
    assert(P.Wave(B,true)==R::Protected && B.Mist==100);
    P.Step(.5f);
    assert(P.Start(K::Echo));
    P.Step(.20f);
    assert(P.Wave(B,false)==R::Miss && P.Wave(B,true)==R::Hurt);
    P.Step(.7f);
    assert(P.Start(K::Drink));
    P.Step(.3f);
    assert(P.Wave(A,true)==R::Hurt && P.Drinks==2);
    P.Step(.8f);
    assert(P.Start(K::Drink));
    P.Step(.8f);
    assert(P.Life==75 && P.Drinks==1);
    A.Clean(50);
    assert(A.Cleared() && P.Wave(A,true)==R::Miss);
    A.ResetEncounter();
    assert(A.Cleared());
    for (bool Assist:{false,true})
    {
        for (float Age:{.199f,.20f,.29f,.349f,.35f,.36f})
        {
            Bell Primary,Nearby;
            Resonance Player;
            assert(Player.Start(K::Echo,-1,Assist));
            Player.Step(Age);
            // A second press or changed setting cannot replace the running action.
            assert(!Player.Start(K::Echo,-1,!Assist));
            const bool InTime=Age<(Assist ? .35f : .20f);
            assert(Player.Wave(Primary,true)==(InTime ? R::Reflected : R::Hurt));
            assert(Player.Wave(Nearby,true)==R::Protected && Nearby.Mist==100);
            assert(Primary.Mist==(InTime ? 50 : 100));
            Player.Step(1);
            assert(Player.Start(K::Echo,-1,!Assist));
            Player.Step(.28f);
            assert(Player.Wave(Nearby,true)==(Assist ? R::Hurt : R::Reflected));
        }
    }
    Resonance Fixed;
    Bell Block;
    assert(Fixed.Start(K::Echo,-1,true));
    Fixed.Step(.25f);
    assert(Fixed.Wave(Block,true,20,false)==R::Hurt);
    Shrine S;
    assert(!S.Pour(1) && !S.Turn(4));
    assert(!S.CanResetHeads() && !S.ResetHeads());
    for (int i : {0,1,1,2,2}) assert(S.Turn(i));
    assert(S.CanResetHeads() && S.ResetHeads() && S.Faces==Shrine{}.Faces);
    assert(!S.ResetHeads());
    for (int i : {0,1,1,2,2,3,3,3}) assert(S.Turn(i));
    assert(S.Aligned() && !S.Turn(0) && !S.ResetHeads());
    for (int i : {1,5,4,5,1,5}) assert(S.Pour(i));
    assert(S.Solved() && !S.Pour(0));
    std::puts("PASS standard and extended resonance windows, stamina, drink interruption, recovery, four heads, dual cups");
}
