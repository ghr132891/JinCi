"""West stair returns reflected at the actual water level, in court centimetres."""
from copy import copy

# Shouyan: west wall x=-2976, cap x=-2979.5, end face at |y|=332.
# Use the reflected ray, not the water pixel, to choose the visible stone.
extent = """
[branch] if(R.x<-.12 && P.x<-2510. && abs(P.y)<1100. && P.z>-92.)
{
    float biTravel=max(0.,2976.+P.x)/(-R.x);
    float biY=abs(P.y+biTravel*R.y);
    float biWall=smoothstep(326.,339.,biY)*(1.-smoothstep(648.,671.,biY));
    biWall*=smoothstep(-92.,-24.,P.z)*(1.-smoothstep(-2800.,-2510.,P.x));
    float biFace=2976.+3.5*smoothstep(132.,136.,P.z+biTravel*R.z);
    extent=lerp(extent,biFace,biWall*smoothstep(.12,.28,-R.x));
}
"""

# The west strip is the third quarter of the bank atlas. The Blender
# generator mirrors Y, so its positive side has positive Coord.w here.
ashlar = """
[branch] if(Coord.y>.5 && Coord.y<.75 && P.x<-2510. && P.z>-92.)
{
    float biStation=abs(Coord.w);
    float biBlock=smoothstep(332.,338.,biStation)*(1.-smoothstep(649.,664.,biStation));
    biBlock*=smoothstep(-92.,-24.,P.z)*(1.-smoothstep(-2800.,-2510.,P.x));
    biBlock*=1.-smoothstep(3.,14.,Wave.w);
    opening*=1.-biBlock;
    float biCourse=lerp(483.,541.,step(52.,Coord.z));
    biCourse=lerp(biCourse,507.,step(134.5,Coord.z))+6.*sign(Coord.w);
    float biCut=min(abs(Coord.z-52.),abs(Coord.z-134.5));
    float biGrain=sin(.13*biStation+.09*Coord.z)+.47*sin(.39*Coord.z-.073*biStation);
    float biGroove=min(abs(biStation-biCourse),biCut)+.36*biGrain;
    float biShade=smoothstep(.75,3.6+.48*Wave.w,biGroove);
    float3 biLime=lerp(float3(.061,.098,.088),float3(.18,.185,.142),smoothstep(105.,152.,Coord.z));
    float biMask=biBlock*(1.-smoothstep(144.,152.,Coord.z));
    rgb=lerp(rgb,biLime*(.48+.52*biShade)*(.95+.13*biGrain),.84*biMask);
}
"""

# Both small waves and subsurface colour follow the moving waterline.
zone = """
float biGap=P.x+2976.;
float biZone=smoothstep(331.,360.,abs(P.y))*(1.-smoothstep(591.,660.,abs(P.y)));
biZone*=smoothstep(-92.,-24.,P.z)*(1.-Leaf.r)*smoothstep(-2.,2.,biGap)
       *(1.-smoothstep(65.,193.,biGap));
"""
slope = zone + """
biZone*=1.-smoothstep(1.3,6.,footprint);
[branch] if(biZone>0.)
{
    float biPhase=.078*P.y+2.63*Sec+.59*sin(.017*P.y-1.07*Sec);
    float biD=.236*biGap;
    float biLap=sin(biPhase+biD)-.86*sin(biPhase-biD);
    float biDrift=sin(.106*P.y-.073*biGap-3.71*Sec+.55*biLap);
    slope+=biZone*float2(.018*biLap,.016*biDrift+.007*cos(biPhase));
}
"""
rim = zone + """
biZone*=(1.-smoothstep(2.,11.,Wave.w))*(1.-saturate(Wash.z));
[branch] if(biZone>0.)
{
    float biWarp=sin(.062*P.y+.097*biGap+22.*Wave.y)+.51*sin(.163*P.y+37.*Wave.x);
    float biContact=1.-smoothstep(0.,16.+3.*biWarp,biGap);
    float biLine=abs(.17*biGap+.8*biWarp+18.*Wave.x-1.17);
    float biFilm=1.-smoothstep(.025,.52+.064*Wave.w,biLine);
    float biBreak=1.-smoothstep(17.,98.,biGap+9.*biWarp);
    float biPool=biZone*(1.-biContact)*smoothstep(.04,.46,Eye.z);
    image*=1.-biZone*(.41*biContact+.08*biBreak);
    image+=biPool*float3(.009,.079,.084)*(.83+.21*biWarp)*(1.-.4*Shore.a);
    seam*=1.-biZone;
    rim+=.013*biZone*biFilm*biFilm*(.25+.75*bright);
}
"""


def finish(base):
    tide=copy(base)
    tide.extent+=extent
    anchor='// Match the rising wet edge'
    assert tide.shell.count(anchor)==1
    tide.shell=tide.shell.replace(anchor,ashlar+anchor)
    tide.slope+=slope
    tide.rim+=rim
    return tide
