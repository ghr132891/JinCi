#include "../../Source/JinCi/Zhadao.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Zhadao;
    static_assert(!Open(false,false) && !Open(true,false) && !Open(false,true) && Open(true,true));
    static_assert(Boards.front().Start==1685. && Boards.back().End==3000.);
    static_assert(Width>=150. && Width<=200. && Mid-Width*.5>420.);
    double x=1685.,last=-112.;
    for (const auto& board : Boards)
    {
        assert(x==board.Start && board.End>x && board.Top>=last && board.Top-last<=30.);
        for (;x<board.End;++x)
        {
            assert(OnPath(x,Mid,board.Top+2.15));
            assert(!OnPath(x,Mid,board.Top+110.));
            assert(!OnPath(x,0.,board.Top));
            assert(!OnPath(x,Mid,-700.));
        }
        last=board.Top;
    }
    assert(last==150. && !OnPath(1684.,Mid,-100.) && !OnPath(3001.,Mid,150.));
    std::puts("PASS gate conditions, 1315 path samples, landing and exit");
}
