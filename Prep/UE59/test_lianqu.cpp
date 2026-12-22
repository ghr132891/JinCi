#include "../../Source/JinCi/Lianqu.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace JinCi::Lianqu;
    int Sites=0;
    for (const auto& B:Beds)
    {
        assert(Find(B.X,B.Y,B.HalfX*2.,B.HalfY*2.)==&B);
        assert(!Find(B.X,B.Y,B.HalfX*2.,B.HalfY));
        for (int K=0;K<5;++K)
        {
            const auto& R=B.Rafts[K];
            // Include the offset outer leaf, the meniscus and the 43 cm curb.
            const double Envelope=59.*R.Scale+22.+21.5;
            assert(std::abs(R.X)+Envelope<B.HalfX && std::abs(R.Y)+Envelope<B.HalfY);
            assert(R.Scale>.5 && R.Scale<1.3 && std::isfinite(R.Angle));
            if (K) assert(R.X-B.Rafts[K-1].X>216.);
            const double A=std::cos(R.Angle)*R.Scale;
            const double C=std::sin(R.Angle)*R.Scale;
            for (int I=0;I<360;++I)
            {
                const double U=I*.017453292519943295;
                const double X=R.X+108.*std::cos(U);
                int Slot=0;
                while (Slot<4 && 2.*X>=B.Rafts[Slot].X+B.Rafts[Slot+1].X) ++Slot;
                assert(Slot==K);
                const double DX=A*std::cos(U)-C*std::sin(U);
                const double DY=C*std::cos(U)+A*std::sin(U);
                assert(std::abs((DX*A+DY*C)/(R.Scale*R.Scale)-std::cos(U))<1.e-6);
                assert(std::abs((-DX*C+DY*A)/(R.Scale*R.Scale)-std::sin(U))<1.e-6);
            }
            ++Sites;
        }
    }
    assert(!Find(-12650.,3970.,3610.,1570.) && !Find(-12650.,-6940.,1460.,1840.));
    assert(Sites==20);
    std::printf("PASS %d flower frames, %d contact probes\n", Sites, Sites*360);
}
