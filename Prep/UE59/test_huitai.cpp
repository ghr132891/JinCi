#include "../../Source/JinCi/Huitai.h"
#include <initializer_list>
#include <cassert>

int main()
{
    JinCi::ReturnLift car;
    for (bool top : {true,false})
    {
        const float origin=top ? 0.f : 1.f;
        assert(car.CanBoard(!top) && !car.Call(!top));
        assert(car.Call(top) && car.HeightFraction()==origin);
        assert(!car.CanBoard(true) && !car.CanBoard(false));
        assert(!car.Tick(0) && !car.Tick(-1));
        assert(!car.Tick(car.Duration*.5f));
        assert(car.HeightFraction()==.5f);
        assert(!car.Call(true) && !car.Call(false));
        assert(car.Tick(car.Duration*.5f));
        assert(!car.Tick(1) && car.CanBoard(top));
        assert(car.HeightFraction()==1-origin);
    }
    assert(car.Call(true) && car.Tick(10) && car.CanBoard(true));
}
