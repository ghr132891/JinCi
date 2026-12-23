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


# West cap intersections of RushSeams with Z = 125 cm. Cover the three
# groups of submerged tips. The dry outer fans only affect the atlas.
rush_contact = """
[branch] if(westZone>0. && westSpan<114. && P.y< -1340. && P.y> -2010. && P.z>103.)
{
    float2 tip=float2(westSpan,P.y);
    float2 tuftA=(tip-float2(24.,-1424.))/float2(29.,33.);
    float2 tuftB=(tip-float2(27.,-1641.))/float2(41.,39.);
    float2 tuftC=(tip-float2(24.,-1685.))/float2(29.,31.);
    float2 tuftD=(tip-float2(27.,-1906.))/float2(49.,54.);
    float2 tuftE=(tip-float2(29.,-1836.))/float2(47.,64.);
    float fallA=smoothstep(120.,125.,P.z);
    float fallB=smoothstep(115.,125.,P.z);
    float fallC=smoothstep(103.,123.,P.z);
    float rushA=(1.-smoothstep(.02,1.,dot(tuftA,tuftA)))*fallA;
    float rushB=(1.-smoothstep(.02,1.,min(dot(tuftB,tuftB),dot(tuftC,tuftC))))*fallB;
    float rushC=(1.-smoothstep(.01,1.,min(dot(tuftD,tuftD),dot(tuftE,tuftE))))*fallC;
    float coverRush=max(rushA,max(rushB,rushC))*westZone;
    float brokenRush=sin(.27*P.y+.19*westSpan+31.*Wave.x)+.6*sin(.51*P.y-29.*Wave.y);
    float wiggle=.44+.27*brokenRush;
    float edgeRush=1.-smoothstep(.25,2.2+Wave.w*.48,abs(westSpan-26.+6.*brokenRush+Wash.x*39.));
    image*=1.-coverRush*(.21+.35*wiggle)*float3(1.,.77,.93);
    rim+=coverRush*edgeRush*wiggle*(.012+.061*bright)*(1.-smoothstep(1.3,4.,Wave.w));
}
"""
