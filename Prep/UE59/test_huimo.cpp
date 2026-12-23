#include "../../Source/JinCi/Huimo.h"
#include "../../Source/JinCi/Prologue.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi;
    FInkReading guide;
    for (double side:{-1.,1.})
    {
        assert(!guide.CentreGate(side*175.));
        assert(guide.CentreGate(side*225.));
        assert(guide.CentreGate(side*155.));
        assert(!guide.CentreGate(side*15.));
    }
    assert(guide.TowardsRuler(750,-490,0)==7);
    assert(guide.TowardsRuler(300,-120,0)==7);
    assert(guide.TowardsRuler(300,-120,180)==4);
    guide.Arrive(false);
    assert(guide.ApproachKey<0 && !guide.AlignSide);
    for (int hz:{30,60,120,144})
    {
        FInkReading ink;
        const double dt=1./hz;
        ink.Read(false,true);
        for (int i=0;i<hz/8;++i) ink.Advance(dt,true,true);
        ink.Advance(dt,false,true);
        assert(ink.Lens.Amount()==0. && ink.Rise()>0.);
        ink.Advance(NAN,true,true);
        assert(std::isfinite(ink.Time));
        for (int i=0;i<3*hz;++i) ink.Advance(dt,true,true);
        assert(!ink.Lens.Armed && ink.Rise()==0. && !ink.Advance(dt,false,true));
        for (bool release:{false,true})
        {
            ink.Read(true,true);
            for (int i=0;i<hz;++i) ink.Advance(dt,true,true);
            assert(ink.Lens.Amount()==1. && ink.Rise()==0. && ink.Clean && ink.Reviewed);
            ink.Advance(dt,!release,release);
            for (int i=0;i<hz/3;++i) ink.Advance(dt,true,true);
            assert(!ink.Lens.Armed && ink.Lens.Amount()==0.);
        }
        ink.Read(false,true);
        ink.Advance(.85,true,true);
        ink.Arrive(true);
        assert(ink.Lens.Amount()==0. && !ink.Lens.Armed && ink.Clean && !ink.Reviewed && ink.Rise()==0.);
    }
    for (int i=0;i<8;++i)
    {
        double a=i*std::acos(-1.)/4.;
        for (double offset:{-720.,0.,720.})
        {
            assert(FInkReading::Bearing(std::cos(a),std::sin(a),offset)==i);
            assert(FInkReading::Bearing(std::cos(a),std::sin(a),offset+90.)==(i+6)%8);
        }
    }
    for (int last=0;last<6;++last)
    {
        Prologue journal;
        for (int i=0;i<6;++i) if (i!=last) journal.Note(i);
        assert(!journal.Epilogue(true));
        assert(journal.Note(last) && journal.Epilogue(true) && !journal.Epilogue(false));
        assert(!journal.Note(last) && journal.Count()==6);
    }
    std::puts("PASS Huimo lens, interruption, bearing, ink and journal");
}
