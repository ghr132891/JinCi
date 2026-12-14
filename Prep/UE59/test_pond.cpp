#include "FishPondRules.h"
#include <cstdio>
using namespace JinCi;
using A = PondAction;
using P = PondPhase;
#define CHECK(condition) do { if (!(condition)) { std::fprintf(stderr, "FAIL line %d: %s\n", __LINE__, #condition); return 1; } ++checks; } while (false)

int main()
{
    int checks = 0;
    PondProgress pond;
    CHECK(!Routes(pond).CrossCourt);
    CHECK(!Apply(pond, A::NorthWinch));
    CHECK(!Apply(pond, A::FinishDrain));
    CHECK(!Apply(pond, A::CollectWedge));
    CHECK(!Apply(pond, A::ArmPillar));
    CHECK(!IsDeepWaterFatal(pond, 3000));
    CHECK(IsDeepWaterFatal(pond, 3001));
    CHECK(Apply(pond, A::SouthMechanism));
    CHECK(!Apply(pond, A::SouthMechanism));
    pond = OnLoad(pond);
    CHECK(Routes(pond).CrossCourt);
    CHECK(!Routes(pond).MainGate && !Routes(pond).Underground && !Routes(pond).UpperVent);
    CHECK(Apply(pond, A::NorthWinch));
    CHECK(!Apply(pond, A::NorthWinch));
    CHECK(!Routes(pond).MainGate && !Routes(pond).Underground && !Routes(pond).UpperVent);
    CHECK(OnLoad(pond).Phase == P::Exposed);
    CHECK(Apply(pond, A::FinishDrain));
    CHECK(!Apply(pond, A::FinishDrain));
    CHECK(!IsDeepWaterFatal(pond, 6000));
    CHECK(Routes(pond).MainGate && Routes(pond).Underground && Routes(pond).UpperVent);
    for (int mask = 0; mask < 4; ++mask)
    {
        for (int order = 0; order < 2; ++order)
        {
            auto branch = pond;
            for (int i = 0; i < 2; ++i)
            {
                const int bit = 1 << (i ^ order);
                if (!(mask & bit)) continue;
                const auto event = bit == 1 ? A::CollectWedge : A::ArmPillar;
                CHECK(Apply(branch, event));
                CHECK(!Apply(branch, event));
                branch = OnLoad(branch);
            }
            CHECK(Routes(branch).MainGate);
            CHECK(branch.HasWedge == bool(mask & 1));
            CHECK(branch.PillarReady == bool(mask & 2));
            std::printf("pond: exposed=1 gate=1 wedge=%d pillar=%d order=%d\n",
                        branch.HasWedge, branch.PillarReady, order);
        }
    }
    std::printf("PASS %d checks (standalone C++, no Unreal world)\n", checks);
}
