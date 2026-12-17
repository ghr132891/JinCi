"""Jinglan. Shallow theatre pool with short cross-waves and a broken contact line."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root / 'Tools'))
import jianbo_water as stone
import yingling_water as paper

# The old near-field attenuation removes almost all motion at playing distance.
# Keep longer waves visible at grazing angles, then filter by footprint.
BREEZE = """
float2 wind=float2(.839,.544);
float2 across=float2(.497,-.868);
float phase=dot(delta,wind);
float side=dot(delta,across);
float bend=sin(.033*side-.94*Sec+Broad.x*.66);
float a=phase*.094-3.07*Sec+1.38*bend+.57*sin(.047*phase+1.1*Sec);
float b=side*.145-3.72*Sec+.8*sin(.038*phase-1.51*Sec);
float c=.227*phase+.058*side-4.26*Sec+1.2*bend+.46*sin(b);
float2 drift=.017*wind*sin(a)*(1.-smoothstep(12.,36.,pixel));
drift+=.011*across*sin(b)*(1.-smoothstep(9.,23.,pixel));
drift+=.008*wind*sin(c)*(1.-smoothstep(5.,15.,pixel));
float shelter=.35+.65*smoothstep(1.,49.,edge);
slope+=drift*shelter*(.81+.19*cos(.041*side-.88*Sec));
float returnWave=.011*sin(.31*edge+3.38*Sec+.91*bend);
slope+=bank*returnWave*(1.-smoothstep(3.,58.,edge))*(1.-smoothstep(3.,11.,pixel));
// One fading wave packet per missed echo. Never displace the two footfalls.
[branch] if (Lesson.z>=0.) {
    float2 at=delta-Lesson.xy;
    float radius=length(at);
    float phaseCm=radius-202.*Lesson.z;
    float decay=smoothstep(0.,.085,Lesson.z)*(1.-smoothstep(.34,1.02,Lesson.z));
    float crest=sin(.295*phaseCm)*exp(-.0016*phaseCm*phaseCm);
    slope+=at/max(2.,radius)*(.142*decay*crest)*(1.-smoothstep(4.,17.,pixel));
}
"""
WAVE = stone.WAVE.replace("return float4(normalize", BREEZE+"return float4(normalize")

BED = """
float2 gap=Box.zw-abs(P.xy-Box.xy);
float edge=max(0.,min(gap.x,gap.y));
float facing=saturate(dot(Eye,Wave.xyz));
float sediment=saturate(.5+2.1*(Silt.g-.43)+.58*(Dust-.5));
float depth=smoothstep(0.,111.,edge+7.*(sediment-.5));
float2 tile=BedXY/float2(82.,56.);
tile.x+=.5*frac(.5*floor(tile.y))*2.;
float2 block=floor(tile);
float tint=frac(52.982*frac(dot(block,float2(.06711,.005837))));
float2 joint=abs(frac(tile+.5)-.5)*float2(82.,56.);
float dist=min(joint.x,joint.y);
float aa=.44+.44*Wave.w;
float seam=(1.-smoothstep(.18,.35+aa,dist))*(1.-smoothstep(2.,8.,Wave.w));
float3 silt=lerp(float3(.064,.077,.062),float3(.202,.182,.133),sediment);
silt*=(.88+.22*tint)*(1.-.57*seam);
float3 water=lerp(silt,float3(.012,.078,.067),depth*(.42+.34*(1.-facing)));
float algae=(1.-smoothstep(1.,28.,edge))*smoothstep(.32,.76,sediment);
water=lerp(water,float3(.046,.071,.034),.62*algae);
float gather=saturate(1.-abs(10.*(Wave.x+.78*Wave.y)));
return water*(.26+.74*smoothstep(0.,11.,edge))*(.52+.42*facing+.19*gather*gather*facing);
"""

# Preserve the two-sided animated puppet projection. Narrow its angular spread
# so the cyan lesson ring and reflected embroidery remain distinguishable.
DOME = paper.DOME.replace("Wave.xy*.67","Wave.xy*.46").replace(
    "1.04+log2(max(1.,Wave.w))+.58*abs(Wave.y)*12.,1.,5.",
    ".78+log2(max(1.,Wave.w*.55))+.31*abs(Wave.y)*12.,.8,4.25")
DOME = DOME.replace("float light=pow", """
float band=smoothstep(.003,.023,Wave.x*.78-Wave.y*.64);
float fleck=smoothstep(.009,.028,Wave.x*.44+Wave.y*.91);
float tide=1.-smoothstep(.65,4.2,abs(edge-1.2+14.*Wave.y));
float3 sky=float3(.65,.83,.89)*(.032*band*fleck+.024*tide*(.21+.79*band));
float light=pow""").replace("return env*","return sky+env*")
assert BREEZE in WAVE and "Wave.xy*.46" in DOME and "return sky+" in DOME
if __name__ == '__main__':
    apply='-jincijinglanapply' in u.SystemLibrary.get_command_line().lower().split()
    paper.install(apply,folder='/Game/Jinglan',label='JinglanWater',wave=WAVE,bed=BED,dome=DOME,lesson=True)
