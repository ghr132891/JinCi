"""Add the nine Nuo assets and four surfaces. Without -JinCiNuoApply only verify."""
from pathlib import Path
import sys
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportrafters' in flags
apply='-jincinuoapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest, check_sculpture
from atelier_materials import SWATCHES, make

src=root/'Saved/Nuo/mesh'
folder='/Game/Nuo'
names=tuple('Nuo'+s for s in ('Body','Mask','Link','Hand','Left','Pin','Nail','Votive','Dew'))
channels={'Carving':'M_NuoElm','Lacquer':'M_NuoPowder','Bronze':'M_NuoBronze','Silk':'M_NuoVotive'}
# Rest coordinates in cm, shared across material boundaries. Filter the smaller
# bands in the distance so moving timber bars do not alternate dark/light.
common="""
float3 p = ST.xyz;
float3 k = p*.096;
float3 w = sin(k.zxy+sin(k*2.5)+.41*cos(k.yzx*1.43));
float v = dot(sin(k*3.5+w),cos(k.zxy*1.37+w.yzx))*.333;
float b = dot(sin(k.yzx*1.13+cos(k*.72)),cos(k.zxy*.89))*.333;
float3 q=p*1.82+.69*w;
float aa=1.-smoothstep(.68,4.,length(fwidth(q)));
float grain=dot(sin(q*1.34+sin(q.zxy)),cos(q.yzx))*.333*aa;
float stain=smoothstep(.16,.49,b*.68+v*.8+grain*.38);
float3 base=Dye.rgb*(1.04+.32*v+.21*grain);
"""
SWATCHES.update({
'M_NuoElm': (True,0.,.36,common+"""
float2 r=p.xy+w.xy*.58+float2(1.7,4.3);
float phase=length(r)*4.75+sin(p.z*.089+w.x)+.43*sin(p.x*3.3)+v*2.6;
float growth=(1.-smoothstep(.47,3.5,fwidth(phase)))*sin(phase);
float fissure=smoothstep(.8,.99,growth)*smoothstep(-.21,.19,w.y+.43*v);
float blade=p.y*1.46+p.x*.74+w.x*.54+sin(.069*p.z+w.z);
float abrasion=smoothstep(.52,.98,sin(blade))*smoothstep(-.37,.44,w.y-.42*b)*(1.-smoothstep(.5,3.8,fwidth(blade)));
float3 worn=base*float3(1.19,1.29,1.43)*(1.04+.21*growth-.49*fissure-.34*stain);
return float4(worn*(1.+.24*abrasion),.54+.17*fissure+.13*stain-.081*grain-.15*abrasion);
"""),
'M_NuoPowder': (True,0.,.38,common+"""
float mark=sin(p.z*.75+1.3*w.x+sin(p.y*.51))+.71*cos(p.y*.6+w.y);
float craquelure=(1.-smoothstep(.018,.086,abs(mark)))*smoothstep(-.15,.42,v+b)*(1.-smoothstep(.36,1.8,length(fwidth(p))));
float flaked=smoothstep(.61,.86,v+.47*grain+.37*b);
float3 plaster=base*float3(1.11,1.12,1.18)*(1.-craquelure*.61-.22*stain);
return float4(lerp(plaster,plaster*float3(.51,.26,.16),flaked),.578+.08*stain+.16*flaked+.044*grain);
"""),
'M_NuoBronze': (True,.53,.4,common+"""
float3 patina=float3(.039,.193,.165)*(.94+.47*v+.35*grain);
float oxide=stain*smoothstep(.029,.15,max(base.r,base.g));
float pits=smoothstep(.36,.78,grain+.4*v);
float3 relic=lerp(base*(1.24-.39*pits),patina,oxide*.86);
return float4(relic,.32+.32*oxide+.15*pits+.077*grain);
"""),
'M_NuoVotive': (True,0.,.33,common+"""
float2 weave=p.yz*float2(13.,14.);
float warp=sin(weave.x)*cos(weave.y)*(1.-smoothstep(.3,3.2,length(fwidth(weave))));
float mildew=smoothstep(.14,.65,v-.58*b+.38*grain)*smoothstep(2.,142.,-p.z);
float3 tea=lerp(float3(1.03,1.065,1.14),float3(.54,.42,.27),mildew);
return float4(base*tea*(1.+.19*warp-.33*stain),.74+.08*grain);
""")})
info=sculpture_manifest(src,folder,names,apply)

mats={key:make(name,apply,folder=folder,instanced=True,double_sided=key=='Silk')
      for key,name in channels.items()}
for key,mat in mats.items():
    assert mat.get_editor_property('used_with_instanced_static_meshes'),key
    assert mat.get_editor_property('two_sided')==(key=='Silk'),key

check_sculpture(src,folder,names,mats,info,apply,'JC_NUO')
u.log('JC_NUO_OK apply=%d'%int(apply))
