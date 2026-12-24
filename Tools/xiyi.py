"""Redistribute direct light over the sheltered west shallows of the fish pond."""
from copy import copy

# Both nodes see the same world position, wake and floating-leaf coverage.
# Keep the west stair, receding shoreline and the distant view on Nanlan.
weight = """
float westReach = smoothstep(1820.,2570.,-P.x)*smoothstep(670.,1070.,abs(P.y));
westReach *= smoothstep(-125.,108.,P.z)*(1.-Leaf.r)*(1.-saturate(Wash.z));
westReach *= (1.-smoothstep(7.,32.,Wave.w))*smoothstep(.08,.56,Eye.z);
"""

diffuse = weight + """
water *= 1.-.61*westReach;
"""

rim = weight + """
[branch] if(westReach>0.)
{
    float westGap=max(0.,3000.-toe-max(-P.x,abs(P.y)));
    float roll=sin(.017*P.y+.009*P.x+16.*Wave.x);
    float shelf=1.-smoothstep(32.,605.,westGap+57.*roll+27.*sin(.031*P.x-.022*P.y));
    float toeShade=1.-smoothstep(1.,82.+14.*roll,westGap);
    float westLight=westReach*(1.-.89*toeShade)*(1.-.82*Shore.a)*(1.-.58*Bay.a);
    float longArc=sin(.038*P.x+.013*P.y+1.1*roll+21.*Wave.x);
    float shortArc=sin(.019*P.x-.046*P.y+.7*longArc+28.*Wave.y);
    float causticWest=1.-smoothstep(.04,.48+.041*Wave.w,abs(longArc+.72*shortArc));
    float3 bedWest=lerp(float3(.009,.043,.055),float3(.039,.096,.079),shelf);
    float shadeWest=.84+.12*longArc+.09*shortArc+.13*roll;
    image*=1.-.24*westReach*toeShade;
    image+=westLight*bedWest*shadeWest;
    rim+=.012*westLight*shelf*causticWest*causticWest*(.47+.53*bright)
         *(1.-smoothstep(2.,11.,Wave.w));
}
"""


def finish(base):
    tide = copy(base)
    tide.diffuse += diffuse
    tide.rim += rim
    return tide
