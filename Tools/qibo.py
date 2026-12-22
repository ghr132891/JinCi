"""West coping, sheltered ripples and near-shore colour on the high pond."""
from copy import copy

# Court centimetres. Exclude the west water stair, both corners and all
# other banks. Both branches use derivatives computed by the parent graph.
slope = """
float westGain=smoothstep(2220.,2720.,-P.x)*smoothstep(740.,925.,abs(P.y));
westGain*=(1.-smoothstep(2660.,2900.,abs(P.y)))*smoothstep(-72.,109.,P.z);
westGain*=(1.-Leaf.r)*(1.-smoothstep(5.,24.,footprint));
[branch] if(westGain>0.)
{
    float alongBank=.019*P.y+.011*P.x;
    float reflected=.054*P.x-.023*P.y-1.84*Sec+.83*sin(alongBank+.48*Sec);
    float arriving=.072*P.x+.028*P.y+2.29*Sec+.57*cos(.013*P.y-.31*Sec);
    float bounce=sin(reflected)*(.52+.48*cos(.007*P.y+.014*P.x-.62*Sec));
    float incoming=sin(arriving+.72*sin(reflected));
    float2 wavelet=float2(.022,-.009)*bounce+float2(.014,.006)*incoming;
    slope+=westGain*wavelet*(1.-.45*Wash.z);
}
"""

rim = """
float westSpan=max(0.,P.x+3000.-toe);
float westZone=smoothstep(740.,925.,abs(P.y))*(1.-smoothstep(2660.,2900.,abs(P.y)));
westZone*=smoothstep(-72.,109.,P.z)*(1.-Leaf.r)*(1.-smoothstep(8.,32.,Wave.w));
westZone*=1.-smoothstep(272.,730.,westSpan);
[branch] if(westZone>0.)
{
    float shoal=westSpan+39.*sin(.013*P.y)+19.*sin(.044*P.y+Wave.y*21.);
    float shelter=1.-smoothstep(7.,77.,westSpan);
    float shallows=1.-smoothstep(28.,389.,shoal);
    float facingBank=westZone*(1.-.70*Shore.a)*smoothstep(.11,.67,Eye.z);
    float weaveA=sin(.087*P.y+.127*westSpan+Wave.x*33.);
    float weaveB=sin(.052*P.y-.093*westSpan+Wave.y*26.+.62*weaveA);
    float ripple=1.-smoothstep(.05,.52+.042*Wave.w,abs(weaveA+.68*weaveB));
    float ribbon=ripple*ripple*(1.-smoothstep(1.8,6.7,Wave.w));
    float lightGap=saturate(.56+.27*sin(.019*P.y+.013*westSpan)+.22*weaveB);
    float3 mineral=lerp(float3(.002,.010,.012),float3(.026,.051,.032),shallows);
    image*=1.-westZone*shelter*.33;
    image+=facingBank*(1.-shelter*.86)*mineral*(.58+.57*lightGap)*(1.+.46*weaveA);
    rim+=facingBank*ribbon*shallows*lightGap*(.006+.036*bright)*(1.-.88*shelter);
}
"""


def finish(base):
    tide = copy(base)
    tide.slope += slope
    tide.rim += rim
    return tide
