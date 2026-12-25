#include "../../Source/JinCi/Sansuo.h"
#include "../../Source/JinCi/Xisuo.h"
#include <cassert>
#include <set>

int main()
{
    using namespace JinCi::Sansuo;
    std::set<Order> Seen;
    for (const auto& O:Orders)
    {
        assert(Seen.insert(O).second && Mask(O,3)==7);
        int Node=0;
        for (int Count=0;Count<=3;++Count)
        {
            const int Target=Goal(O,Count);
            for (int N=0;Node!=Target;++N)
            {
                assert(N<4);
                const int Next=Toward(Node,Target);
                auto A=Ring[Node],B=Ring[Next];
                for (int J=0;J<=100;++J)
                {
                    double X=A.X+(B.X-A.X)*J/100.,Y=A.Y+(B.Y-A.Y)*J/100.;
                    assert(!JinCi::Xisuo::InCut(X,Y));
                }
                Node=Next;
            }
            if (Count<3) assert(Mask(O,Count+1)==Mask(O,Count)+(1<<O[Count]));
        }
        assert(!Node);
    }
    assert(Seen.size()==6);
}
