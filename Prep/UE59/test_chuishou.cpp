#include "../../Source/JinCi/Chuishou.h"
#include <cassert>
#include <cstdio>

using namespace JinCi::Chuishou;

int main()
{
    JinCi::Canopy C;
    for (int Mask=0;Mask<8;++Mask)
    {
        C.Mask=Mask;
        for (int Id=0;Id<3;++Id)
        {
            const double X=C.KnotX(Id), Y=C.KnotY(Id);
            const bool Open=(Mask&(1<<Id))!=0;
            C.Active=Id;
            C.Rain=.3f;
            const auto Wet=Guide(C,X,Y,0.);
            assert(Wet.Kind==(C.Won() ? Step::None : Open ? Step::Done : Step::Rain));
            const auto Edge=Guide(C,X-146.,Y,90.);
            assert(Edge.Kind==(C.Won() ? Step::None : Open ? Step::Done : Step::Hold));
            C.Rain=0;
            const auto At=Guide(C,X-220.,Y,135.);
            assert(At.Kind==Edge.Kind && (C.Won() || At.Id==Id));
        }
        assert(Guide(C,2900.,3950.,0.).Kind==Step::None);
        const auto East=Guide(C,1800.,3950.,0.);
        if (Mask==7) assert(East.Kind==Step::None);
        else if ((Mask&5)==5) assert(East.Kind==Step::West);
        else if (!(Mask&5)) assert(East.Kind==Step::Fork && East.Key==2 && East.Other==6);
        else assert(East.Kind==Step::Corner && East.Key==(Mask&1 ? 6 : 2));
    }
    C.Reset();
    C.Mask=0;
    for (int Yaw=-360;Yaw<360;++Yaw)
    {
        const auto Fork=Guide(C,1800.,3950.,Yaw);
        assert(Fork.Kind==Step::Fork);
        if (Fork.Key>=0 && Fork.Other>=0) assert((Fork.Key+4)%8==Fork.Other);
        for (const int Id:{0,2})
        for (int X=1630;X<2680;X+=20)
        for (int D=-155;D<=155;D+=31)
        {
            const auto Tip=Guide(C,X,C.KnotY(Id)+D,Yaw);
            if (Tip.Kind==Step::Face) continue;
            assert(Tip.Kind==Step::Along && Tip.Id==Id && Tip.Key>=0 && Tip.Key<8);
            const double Angle=(Yaw+45*Tip.Key)*.017453292519943295;
            assert(std::cos(Angle)>.65);
            assert(std::abs(D+std::tan(Angle)*(2900-X))<=159.);
        }
    }
    for (int I=0;I<1000;++I) assert(Unfurl(I*.001)<=Unfurl((I+1)*.001));
    assert(Unfurl(-.5)==0. && Unfurl(.14)==0. && Unfurl(1.)==1.);
    puts("PASS three knots, eight masks, 720 camera angles, corner containment, rain and unfurl");
}
