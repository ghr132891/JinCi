"""Water-stage sun glitter and a single impulse at the rubbing stand."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import suiying_water as bank
from yingling_water import install

# Centimetres in the apron plane. The shorter ripples fade first as they
# approach the pixel footprint. Keep the reflected skyline from shimmering.
CROSS = """
float2 shortPhase=float2(.458*phase+.107*side,.229*phase-.586*side);
// Small packets change direction over the larger waves. Avoid the
// stationary, evenly spaced crossing pattern of two pure sine trains.
float2 distortion=float2(sin(.76*b+.64*sin(a)),cos(.82*a+.58*sin(c)));
shortPhase+=float2(-6.83,-7.91)*Sec+float2(2.2*bend,1.7*sin(b*.46));
shortPhase+=2.35*distortion+Broad.yx*3.2+Fine.xy*1.4;
float2 resolved=1.-smoothstep(float2(1.4,1.),float2(6.,4.5),span);
float2 capillary=sin(shortPhase)*resolved*(.71+.29*distortion.yx);
slope+=shelter*(wind*.015*capillary.x+across*.013*capillary.y);
// Independent of the two footfalls and the failed-echo pulse.
[branch] if(PrintWave.z>=0.)
{
    float2 radial=delta-PrintWave.xy;
    float radiusCm=length(radial);
    float age=PrintWave.z;
    float trail=radiusCm-188.*age;
    float envelope=smoothstep(0.,.065,age)*(1.-smoothstep(.43,1.35,age));
    float weight=rsqrt(1.+.009*radiusCm)*envelope*(1.-smoothstep(3.,13.,pixel));
    float packet=sin(.286*trail)*exp(-.00132*trail*trail);
    slope+=radial/max(2.,radiusCm)*(.193*weight*packet);
}
"""
ROUGHNESS = """
float unresolved=smoothstep(.9,5.7,Wave.w);
float crest=smoothstep(.008,.065,length(Wave.xy));
return .256+.048*unresolved+.043*crest;
"""
anchor = 'return float4(normalize'
assert bank.water.pool.WAVE.count(anchor) == 1
wave = bank.water.pool.WAVE.replace(anchor, CROSS+anchor)
flags = u.SystemLibrary.get_command_line().lower().split()
apply = '-jincilianguangapply' in flags
rebuild = '-jincilianguangrebuild' in flags
assert not rebuild or apply
install(apply, folder='/Game/Lianguang', label='LianguangWater', bank=bank.atlas(False),
        wave=wave, bed=bank.water.BED, dome=bank.DOME, lesson=True, ray=bank.water.RAY,
        animated_bed=True, imprint=True, roughness=ROUGHNESS, specular=.028, rebuild=rebuild)
