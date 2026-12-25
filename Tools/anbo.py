"""High-water reflections at the two stone setbacks south of the west stair."""
from copy import copy

# World centimetres. The upper step ends at y=-843 and the next projects
# another 20.6 cm. Fade before the low-water ledge takes over.
bank = """
float anGap=P.x+2976.-20.6*smoothstep(831.,856.,-P.y);
float anReach=smoothstep(420.,495.,-P.y)*(1.-smoothstep(1210.,1390.,-P.y));
anReach*=smoothstep(60.,122.,P.z)*(1.-Leaf.r);
anReach*=smoothstep(-4.,2.,anGap)*(1.-smoothstep(45.,170.,anGap));
"""

# Reverse only the transverse component at the masonry. The two phases
# share along-shore motion so the reflected train does not slide backwards.
slope = bank + """
anReach*=1.-smoothstep(.8,4.8,footprint);
[branch] if(anReach>0.)
{
    float anPhase=.053*P.y-4.27*Sec+.84*sin(.028*P.y+.53*Sec);
    float anCross=.187*anGap;
    float anPulse=.79+.21*sin(.049*P.y-.79*Sec+.037*anGap);
    float anIn=sin(anPhase-anCross);
    float anOut=sin(anPhase+anCross)*(1.-smoothstep(5.,117.,anGap));
    slope+=anReach*anPulse*float2(.025*(anOut-anIn),.007*(anOut+anIn));
}
"""

rim = bank + """
anReach*=(1.-smoothstep(2.,13.,Wave.w))*smoothstep(.05,.47,Eye.z);
[branch] if(anReach>0.)
{
    float anRoll=sin(.081*P.y+.084*anGap+13.*Wave.y);
    float anLight=anReach*smoothstep(1.,22.+5.*anRoll,anGap)*(1.-.73*Shore.a);
    float anFold=sin(.156*anGap+.035*P.y+1.41*anRoll+18.*Wave.x);
    float anFocus=1.-smoothstep(.03,.44+.043*Wave.w,abs(anFold+.61*anRoll));
    seam*=1.-.81*anReach;
    image+=anLight*float3(.024,.079,.072)*(.76+.14*anRoll+.19*anFold);
    rim+=anLight*(.003+.013*anFocus*anFocus)*(.52+.48*bright);
}
"""


def finish(base):
    tide = copy(base)
    tide.slope += slope
    tide.rim += rim
    return tide
