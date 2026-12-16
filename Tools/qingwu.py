"""Centimetre-scale wind waves on the open pond, shared by still and wake."""
from copy import copy

# Long waves modulate the sky reflection even after the ripples in Spring_N
# have been filtered to a flat normal. Fade each band well before Nyquist.
swell="""
float openPond=1.-smoothstep(2180.,2680.,max(abs(P.x),abs(P.y)));
float waterGap=openPond*(1.-Leaf.r)*smoothstep(-645.,-438.,P.z);
float windGain=waterGap*smoothstep(1.7,14.,footprint)*(1.-smoothstep(76.,168.,footprint));
[branch] if(windGain>0.)
{
    float crosswind=.0029*P.x-.0046*P.y+.31*Sec;
    float breeze=sin(crosswind)+.51*sin(.0082*P.y+.006*P.x-.39*Sec);
    float a=dot(P.xy,float2(.0117,.0051))-3.52*Sec+.71*breeze;
    float b=dot(P.xy,float2(.0178,-.0097))-4.42*Sec+.56*sin(a*.53+.008*P.y);
    float c=dot(P.xy,float2(.0254,.0141))-5.33*Sec+.78*breeze+.35*cos(b);
    float d=dot(P.xy,float2(.0413,-.0178))-6.63*Sec+.60*cos(crosswind+.34*a);
    float2 rolling=.0125*float2(.917,.400)*sin(a);
    rolling+=.0107*float2(.878,-.479)*sin(b)*(1.-smoothstep(51.,110.,footprint));
    rolling+=.0086*float2(.874,.485)*sin(c)*(1.-smoothstep(33.,79.,footprint));
    rolling+=.0068*float2(.918,-.396)*sin(d)*(1.-smoothstep(20.,49.,footprint));
    slope+=windGain*(.81+.22*breeze)*rolling;
}
"""

# Spread a small amount of sky fill over the filtered middle distance.
# The same weight is removed from the directional diffuse component.
weight="""
float openPond=1.-smoothstep(2180.,2680.,max(abs(P.x),abs(P.y)));
float surfaceFill=openPond*(1.-Leaf.r)*smoothstep(-645.,-438.,P.z)
    *smoothstep(3.,27.,Wave.w)*(1.-smoothstep(70.,143.,Wave.w));
"""
scatter=weight+"""
image+=surfaceFill*float3(.011,.027,.028)*(.92+.24*bright);
"""
diffuse=weight+"""
water*=1.-.56*surfaceFill;
"""


def wind(base):
    tide=copy(base)
    tide.slope+=swell
    tide.rim+=scatter
    tide.diffuse=diffuse
    return tide
