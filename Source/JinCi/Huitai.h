#pragma once

namespace JinCi
{
    struct ReturnLift
    {
        static constexpr float Duration=1.45f;
        bool Upper=false;
        float Calling=0;

        bool CanBoard(bool Top) const { return Calling==0 && Upper==Top; }
        bool Call(bool Top)
        {
            if (Calling>0 || Upper==Top) return false;
            Calling=Duration;
            return true;
        }
        bool Tick(float Dt)
        {
            if (Calling<=0 || Dt<=0) return false;
            Calling-=Dt;
            if (Calling>0) return false;
            Calling=0;
            Upper=!Upper;
            return true;
        }
        float HeightFraction() const
        {
            const float T=Calling>0 ? 1-Calling/Duration : 0;
            const float S=T*T*(3-2*T);
            return Upper ? 1-S : S;
        }
    };
}
