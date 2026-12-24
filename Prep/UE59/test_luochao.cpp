#include "../../Source/JinCi/Luochao.h"
#include <cassert>
#include <initializer_list>
using namespace JinCi::Luochao;

int main()
{
    auto Prior=At(-1.);
    assert(Prior.Level==125. && Prior.Percent==0 && !Prior.Foam);
    for (int I=0;I<=1050;++I)
    {
        auto Now=At(I/1050.);
        assert(Now.Level<=Prior.Level && Now.Drop>=Prior.Drop && Now.Scale<=Prior.Scale);
        assert(Now.Percent>=Prior.Percent && Now.Percent<100);
        assert(Now.Foam==(Now.Level<124. && Now.Level>=-706.));
        assert(Now.Scale>.95 && Now.Scale<1.08);
        Prior=Now;
    }
    assert(At(.5).Percent==50 && At(.5).Foam);
    assert(At(2.).Drop==1. && At(2.).Level==-830. && !At(2.).Foam);
    assert(PreviewWind(67,300,3500,992,true));
    assert(PreviewWind(99,40,3160,992,true));
    assert(!PreviewWind(66,300,3500,992,true));
    assert(!PreviewWind(81,300,3500,992,false));
    assert(!PreviewWind(72,300,3500,880,true));
    assert(!PreviewWind(92,300,-3500,992,true));
    assert(!PreviewWind(96,300,3034.9,992,true));
    assert(!PreviewWind(78,926,3500,992,true));
    assert(TowardDeck(300,2646,-90)==4);
    for (int S:{-1,1})
    for (int K=0;K<8;++K)
    {
        const double Yaw=90.*S-K*45.;
        assert(TowardDeck(300,2650*S,Yaw)==K);
        assert(TowardDeck(300,900*S,Yaw+19.)==-1);
        assert(TowardDeck(300,900*S,Yaw-19.)==-1);
        assert(TowardDeck(501,2900*S,Yaw)==-1);
    }
}
