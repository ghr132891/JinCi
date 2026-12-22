#include "../../Source/JinCi/Zhongbai.h"
#include <cassert>
#include <limits>

int main()
{
    using namespace JinCi::Zhongbai;
    assert(Gap(-1.)==-1 && Gap(std::numeric_limits<double>::quiet_NaN())==-1);
    assert(Gap(0.)==0 && Gap(Reach)==0 && Gap(std::nextafter(460.,461.))==1);
    assert(Gap(LockRange)==39 && Gap(std::nextafter(850.,851.))==-1);
    for (int mm=0;mm<=9000;++mm)
    {
        const int expected=mm>8500 ? -1 : mm<=4600 ? 0 : (mm-4600+99)/100;
        assert(Gap(mm*.1)==expected);
    }
}
