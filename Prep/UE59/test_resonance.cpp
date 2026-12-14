#include "../../Source/JinCi/Resonance.h"
#include <cassert>
#include <cstdio>
using namespace JinCi;
int main()
{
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
    for (int i : {0,1,1,2,2,3,3,3}) assert(S.Turn(i));
    assert(S.Aligned() && !S.Turn(0));
    for (int i : {1,5,4,5,1,5}) assert(S.Pour(i));
    assert(S.Solved() && !S.Pour(0));
    std::puts("PASS standard and extended resonance windows, stamina, drink interruption, recovery, four heads, dual cups");
}
