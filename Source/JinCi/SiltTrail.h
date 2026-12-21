#pragma once
#include <cmath>

namespace JinCi
{
    // Transient shoe contacts, in centimetres on the exposed pond floor.
    // Never serialize XY positions into a journey or advance during pause.
    struct FSiltTrail
    {
        static constexpr int Count=6;
        struct FStep { float X=0,Y=0,Age=-1,Yaw=0; };
        FStep Marks[Count]{};
        bool Held[2]{};
        int Next=0;
        bool Active() const
        {
            for (const auto& M:Marks) if (M.Age>=0) return true;
            return false;
        }
        void Tick(float Dt,float Lifetime=1.48f)
        {
            if (Dt<=0) return;
            for (auto& M:Marks)
                if (M.Age>=0 && (M.Age+=Dt)>=Lifetime) M=FStep{};
        }
        int Plant(int Foot,bool Down,float X,float Y,float Yaw)
        {
            const bool Strike=Down && !Held[Foot];
            Held[Foot]=Down;
            if (!Strike) return -1;
            // IK may release its anchor during a quick turn. Don't stamp
            // a second time at the same point within one support interval.
            for (const auto& M:Marks)
                if (M.Age>=0 && M.Age<.17f && std::hypot(X-M.X,Y-M.Y)<29.f) return -1;
            const int Id=Next;
            Marks[Id]={X,Y,0,Yaw};
            Next=(Next+1)%Count;
            return Id;
        }
    };
}
