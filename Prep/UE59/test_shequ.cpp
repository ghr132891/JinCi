#include "../../Source/JinCi/Shequ.h"
#include <cassert>
#include <cstdio>
using JinCi::FShequ;

int main()
{
    using Line=FShequ::Line;
    for (double y:{-1.,1.})
    {
        int sign=0;
        assert(FShequ::Align(-27740,y*400,sign)==Line::Free);
        assert(FShequ::Align(-27740,y*603,sign)==Line::In);
        assert(FShequ::Align(-27640,y*400,sign)==Line::In);
        assert(FShequ::Align(-27600,y*115,sign)==Line::Free && sign==0);
        assert(FShequ::Align(-27500,y*600,sign)==Line::In);
        assert(FShequ::Align(-26520,y*300,sign)==Line::Free && sign==0);
        assert(FShequ::Align(-26280,y*620,sign,true)==Line::Free);
        assert(FShequ::Align(-25930,y*833,sign,true)==Line::Back);
        assert(FShequ::Align(-25920,y*833,sign,true)==Line::Ahead);
        assert(FShequ::Align(-25780,y*603,sign,true)==Line::In);
        assert(FShequ::Align(-25700,y*390,sign,true)==Line::In);
        assert(FShequ::Align(-25690,y*110,sign,true)==Line::Free);
        assert(FShequ::Align(-25020,y*603,sign,true)==Line::Free);
        assert(FShequ::Causeway(-27780,y*603)==Line::Free);
        assert(FShequ::Causeway(-27740,y*603)==Line::In);
        assert(FShequ::Causeway(-27540,y*803)==Line::Back);
        assert(FShequ::Causeway(-27530,y*803)==Line::Ahead);
        assert(FShequ::Causeway(-27405,y*803)==Line::In);
        assert(FShequ::Causeway(-27530,y*440)==Line::Free);
        assert(FShequ::Causeway(-26520,y*600)==Line::Free);
    }
    for (int fps:{30,60,120,144})
        for (int dir:{-1,1})
            for (bool slow:{false,true})
            {
                const double dt=1./fps;
                FShequ state;
                auto tick=[&](double x,double z,bool ground=true) {
                    assert(state.Advance(dt,dir*x,0.,z,ground,slow,true)<0);
                };
                tick(-186,3602);
                tick(-100,3586);
                FShequ::Boot feet[]={{-110.*dir,7.,1.},{-85.*dir,-12.,.08}};
                assert(state.Resolve(feet,-100.*dir,0.,slow)<0 && !state.Active());
                tick(-90,3586);
                feet[0]={NAN,7.,1.};
                feet[1].Depth=.7;
                assert(state.Resolve(feet,-90.*dir,0.,slow)==0);
                assert(state.Resolve(feet,-90.*dir,0.,slow)<0);
                assert(state.LastFoot==1 && state.Steps[0].X==feet[1].X && state.Steps[0].Y==-12.);
                assert(std::abs(state.Steps[0].Gain-(.66+.34*.7)*(slow ? .49 : 1.))<1.e-6);
                for (int i=0;i<fps/3;++i)
                {
                    tick(-90,3568);
                    assert(state.Resolve(feet,-90.*dir,0.,slow)<0);
                }
                tick(-12,3568);
                feet[0]={-7.*dir,7.,.89};
                feet[1]={-17.*dir,-7.,1.};
                assert(state.Resolve(feet,-12.*dir,0.,slow)==1 && state.LastFoot==0);
                tick(-150,3602);
                assert(state.Result==FShequ::Landing::Return && !state.Exit && state.Show>0.);
                const auto age=state.Steps[1].Age;
                state.Advance(0.,0.,0.,3570.,true,slow,true);
                assert(state.Steps[1].Age==age && state.Show==1.2);
                tick(0,3730,false);
                assert(!state.Show && !state.Exit);
                tick(160,3602);
                assert(state.Exit==dir && state.Result==FShequ::Landing::Jump);
                for (int i=0;i<2*fps;++i) tick(222,3602);
                assert(!state.Active() && !state.Show);
                tick(0,3690,false);
                tick(0,3570);
                assert(state.Resolve(feet,0.,0.,slow)==2);
                tick(-160,3602);
                assert(state.Exit==-dir && state.Result==FShequ::Landing::Walk);
            }
    for (int fps:{30,60,120,144})
        for (int dir:{-1,1})
            for (bool quiet:{false,true})
                for (bool jump:{false,true})
                {
                    FShequ state;
                    int count=0;
                    const double dt=1./fps;
                    const double velocity=quiet ? 240. : 600.;
                    for (double pos=-280.;pos<240.;pos+=velocity*dt)
                    {
                        const bool air=jump && std::abs(pos)<150.;
                        double z=air ? 3685. : 3566.+.6*std::clamp(std::abs(pos)-60.,0.,60.);
                        int slot=state.Advance(dt,pos*dir,0.,z,!air,quiet);
                        if (slot<0) continue;
                        assert(!jump && slot==count++%3);
                        const auto& r=state.Steps[slot];
                        assert(r.Gain==(quiet ? .49 : 1.) && r.Age==0. && std::abs(r.X)<107.);
                    }
                    assert(state.Exit==dir && state.Show>0.);
                    assert(jump ? !count : count>=2 && count<=4);
                    for (int i=0;i<2*fps;++i) state.Advance(dt,265.*dir,0.,3602.,true,quiet);
                    assert(!state.Active() && state.Show==0. && !state.Wet);
                }
    FShequ f;
    f.Advance(.1,-180.,0.,3600.,true,false);
    assert(f.Advance(.1,-70.,0.,3588.,true,false)==0);
    for (int i=0;i<60;++i) assert(f.Advance(.04,-70.,0.,3588.,true,false)<0);
    assert(f.Wet && !f.Active());
    f.Advance(.1,-144.,0.,3602.,true,false);
    assert(!f.Exit && !f.Show);
    f.Advance(.1,200.,0.,3602.,true,false);
    assert(!f.Exit);
    assert(f.Advance(.1,0.,0.,3700.,false,false)<0 && !f.Active());
    assert(f.Advance(.1,0.,4400.,3566.,true,false)<0 && !f.Wet);
    assert(f.Advance(NAN,0.,0.,3566.,true,false)<0);
    std::puts("PASS Shequ: walk, slow, pause, backtrack, jump, dry ground and both directions");
}
