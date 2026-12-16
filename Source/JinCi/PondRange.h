#pragma once

#include <cmath>

namespace JinCiGarden
{
    // Stay inside the conservative box tested in Tools/yinlin.py, with
    // room to restore branches before the view clears the solid walls.
    inline bool HideEastBoughs(double X,double Y,double Z,bool Hidden)
    {
        const double Margin=Hidden ? 0. : 100.;
        return X>=-5600.+Margin && X<=-1300.-Margin && std::abs(Y)<=1150.-Margin &&
               Z>=245.+Margin && Z<=760.-Margin*.5;
    }

    // Eye and tide are in court cm. Measure the nearest foliage, not the
    // centre of a single 60 m mesh. Keep a dead band when crossing a limit.
    struct FPondRange
    {
        bool BankFar=false;
        bool HighBank=false;
        bool PadsFar=false;
        bool StairsFar=false;
        bool RestoringSteps=false;

        void Update(double X, double Y, double Z, double Fov, double Tide, bool Wake=false)
        {
            const auto Sq=[](double D){ return D*D; };
            const auto Outside=[](double D,double Span){ return D>Span ? D-Span : 0.; };
            const double Scale=std::tan((Fov>5. && Fov<175. ? Fov : 90.)*.008726646259971648);
            const double Ring=std::fmax(std::abs(X),std::abs(Y));
            const double BankD2=Sq(Outside(std::abs(Ring-3000.),190.))+Sq(Outside(std::abs(Z-130.),215.));
            BankFar=BankD2*Sq(Scale)>Sq(BankFar ? 660. : 780.);

            // The shortened bank omits only islands wholly below Z=101.
            // Return to the full shore before the tide can expose any of them.
            HighBank=BankFar && Tide>=(HighBank ? 117. : 124.) && Z>Tide+35. && !Wake;

            // Both 250 x 840 cm stair surfaces share a single material.
            // Measure the nearest point of either surface, including zoom.
            const double StairsD2=Sq(Outside(std::abs(std::abs(X)-3125.),125.))
                +Sq(Outside(std::abs(Y),420.))+Sq(Z-Tide);
            const bool Distant=!Wake && StairsD2*Sq(Scale)>Sq(StairsFar ? 1040. : 1240.);
            // The distortion pass can start one render frame after the near
            // proxy is shown. Keep the unwarped water for this frame only.
            RestoringSteps=StairsFar && !Distant;
            StairsFar=Distant;

            // Boxes bound the ten drifts of tingying_lilies.py, including
            // leaves outside the centres. They move with the water only.
            constexpr double Beds[][4]={{-2250,-2640,580,270},{-1100,-1210,280,620},
                {1520,-2310,220,260},{2380,1420,200,200},{1170,2480,260,230},{-2070,1640,230,210}};
            const double Height=Sq(Outside(std::abs(Z-Tide),25.));
            const double Limit=Sq(PadsFar ? 530. : 650.);
            PadsFar=true;
            for (const auto& Bed:Beds)
            {
                const double D2=Height+Sq(Outside(std::abs(X-Bed[0]),Bed[2]))+Sq(Outside(std::abs(Y-Bed[1]),Bed[3]));
                if (D2*Sq(Scale)<=Limit) { PadsFar=false; break; }
            }
        }
    };
}
