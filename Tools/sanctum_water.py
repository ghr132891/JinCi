"""Rippled dark and purified tides for the indoor lotus, in world centimetres."""
import sys
from pathlib import Path
import unreal as u
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as m

m.M='/Game/Sanctum'
for name in ('BlackTide','ClearTide'):
    path=m.M+'/M_'+name
    if m.al.does_asset_exist(path):
        assert u.load_asset(path).get_editor_property('used_with_instanced_static_meshes')
        continue
    m.start(name)
    m.mat.set_editor_property('two_sided',False)
    m.mat.set_editor_property('used_with_instanced_static_meshes',True)
    pos=m.node('WorldPosition',-2070,-80)
    view=m.node('CameraVectorWS',-2070,130)
    time=m.node('Time',-2070,380)
    a=m.code('Crossing current','return P.xy/630 + T*float2(.035,.004);',-1710,-390,2,P=pos,T=time)
    b=m.code('Short ripples','return float2(P.x-P.y,P.x+P.y)/371 - T*float2(.018,.024);',-1710,420,2,P=pos,T=time)
    long_wave=m.sample('Spring_N',-1460,-390,a)
    small_wave=m.sample('Spring_N',-1460,420,b)
    normal=m.code('Intersecting ripples','return normalize(float3(Fine.xy*.26+Broad.xy*.6,1));',
                  -1120,382,Fine=small_wave,Broad=long_wave)
    m.output(normal,'NORMAL')
    tint='float3(.013,.014,.032)' if name=='BlackTide' else 'float3(.018,.103,.094)'
    m.output(m.code('Tide pigment','return '+tint+'*(1.0+Wave.y*1.3);',-470,-260,Wave=normal),'BASE_COLOR')
    # A stylized reflection of the repeated pendant lights, pilasters and lotus aureole.
    sheen=m.code('Lantern glow and ripples',"""
float3 q=P-float3(15000.,0.,7000.);
float3 r=reflect(-Eye,Wave);
float2 wall=(float2(1530.,1240.)-sign(r.xy)*q.xy)/max(abs(r.xy),.001);
float3 hit=q+r*min(wall.x,wall.y);
float rep=(wall.x<wall.y?hit.y:hit.x)/392.;
float glint=pow(saturate(.5+.5*cos(6.283185*rep)),26.);
float high=exp(-abs(hit.z-412.)*.008);
float d=length(q.xy);
float frost=pow(saturate(.5+.5*cos(d*.057+Wave.x*5.-T*2.2)),16.)*exp(-abs(d-249.)*.013);
float fres=pow(1.-saturate(dot(Wave,Eye)),2.);
return float3(1.,.47,.14)*glint*high*(.6+fres)+float3(.11,.51,.49)*frost*.44+float3(.052,.115,.15)*fres;
""",-660,130,P=pos,Wave=normal,Eye=view,T=time)
    m.output(sheen,'EMISSIVE_COLOR')
    m.scalar(.16,'ROUGHNESS',366)
    m.scalar(.19,'SPECULAR',489)
    m.finish()
u.log('JC_TIDES ready')
