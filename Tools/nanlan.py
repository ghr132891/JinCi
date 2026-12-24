"""Sheltered south water below the long gallery. Pond coordinates in cm."""
from copy import copy


slope = """
// Fade out before reaching the stairs, corners and exposed low-water bed.
// Preserve the authored wakes and contact normals under the floating leaves.
float southWater = smoothstep(250.,1630.,-P.y)*(1.-smoothstep(2410.,2930.,abs(P.x)));
southWater *= smoothstep(-230.,95.,P.z)*(1.-Leaf.r)*(1.-saturate(Wash.z));
[branch] if(southWater>0.)
{
    float fromWall = max(0.,P.y+2956.);
    float shadowBand = 1.-smoothstep(26.,382.,fromWall);
    float bendSouth = sin(.0084*P.x-.0111*P.y+.37*Sec);
    float crossSouth = cos(.0067*P.y+.0137*P.x-.54*Sec+1.6*bendSouth);
    float phaseSouth = .012*P.x+.027*fromWall-3.65*Sec+1.32*bendSouth+.66*crossSouth;
    float leeSouth = .018*P.x-.044*fromWall-4.33*Sec+.85*crossSouth+.58*sin(phaseSouth);
    float filterSouth = 1.-smoothstep(18.,62.,footprint);
    float2 trainSouth = float2(.0047,.0104)*sin(phaseSouth);
    trainSouth += float2(.0035,-.0086)*sin(leeSouth)*(1.-smoothstep(6.,29.,footprint));
    float reboundSouth = .012*P.x-.027*fromWall-3.65*Sec+.94*bendSouth;
    trainSouth += float2(.004,-.008)*sin(reboundSouth)*shadowBand;
    float2 localSouth = (slope-Wash.xy)*float2(.58,.69);
    localSouth += trainSouth*filterSouth*(.79+.21*crossSouth);
    slope=lerp(slope,Wash.xy+localSouth*(1.-.32*shadowBand),southWater);
}
"""

rim = """
// Submerged ledge: hold a narrow contact shadow against the stones,
// then let the reflected colour break over the irregular shallow bed.
float spanSouth = max(0.,3000.+P.y-toe);
float marginSouth = (1.-smoothstep(270.,820.,spanSouth))*(1.-smoothstep(2380.,2860.,abs(P.x)));
marginSouth *= smoothstep(-185.,106.,P.z)*(1.-Leaf.r)*(1.-saturate(Wash.z));
marginSouth *= 1.-smoothstep(13.,39.,Wave.w);
[branch] if(marginSouth>0.)
{
    float undulation = sin(.0118*P.x+.016*spanSouth+Wave.x*21.);
    float scatterSouth = .61*undulation+.39*cos(.034*P.x-.023*spanSouth+Wave.y*14.);
    float underSouth = 1.-smoothstep(3.,63.+14.*scatterSouth,spanSouth);
    float shelfSouth = 1.-smoothstep(28.,415.,spanSouth+52.*scatterSouth);
    float lightSouth = marginSouth*smoothstep(.12,.62,Eye.z)*(1.-.84*Shore.a);
    float causticA = sin(.039*P.x+.061*spanSouth+23.*Wave.y+.9*scatterSouth);
    float causticB = cos(.052*P.x-.037*spanSouth+28.*Wave.x+1.27*undulation);
    float focusSouth = 1.-smoothstep(.07,.49+.03*Wave.w,abs(causticA+.84*causticB));
    image *= 1.-marginSouth*(.31*underSouth+.09*shelfSouth);
    image += lightSouth*lerp(float3(.004,.021,.025),float3(.059,.098,.056),shelfSouth)
             *(.86+.29*scatterSouth)*(1.-.94*underSouth);
    rim += lightSouth*(1.-underSouth)*(.003+.016*shelfSouth)*focusSouth*focusSouth
           *(.44+.56*bright)*(1.-smoothstep(3.,14.,Wave.w));
}
"""


def finish(base):
    tide = copy(base)
    tide.slope += slope
    tide.rim += rim
    return tide
