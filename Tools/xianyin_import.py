"""Add the ten Xianyin assets and four surfaces. Without -JinCiXianyinApply only verify."""
from pathlib import Path
import sys
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportrafters' in flags
apply='-jincixianyinapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest, check_sculpture
from atelier_materials import SWATCHES, make

src=root/'Saved/Xianyin/mesh'
folder='/Game/Xianyin'
names=tuple('Xianyin'+s for s in ('Body','Mask','Link','Hand','Left','Pin','Nail','Votive','Dew','Silk'))
channels={'Carving':'M_XianyinElm','Lacquer':'M_XianyinPowder','Bronze':'M_XianyinBronze','Silk':'M_XianyinVotive'}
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
'M_XianyinElm': (True,0.,.36,common+"""
float2 r=p.xy+w.xy*.58+float2(1.7,4.3);
float phase=length(r)*4.75+sin(p.z*.089+w.x)+.43*sin(p.x*3.3)+v*2.6;
float growth=(1.-smoothstep(.47,3.5,fwidth(phase)))*sin(phase);
float fissure=smoothstep(.8,.99,growth)*smoothstep(-.21,.19,w.y+.43*v);
float blade=p.y*1.46+p.x*.74+w.x*.54+sin(.069*p.z+w.z);
float abrasion=smoothstep(.52,.98,sin(blade))*smoothstep(-.37,.44,w.y-.42*b)*(1.-smoothstep(.5,3.8,fwidth(blade)));
// Fine vertical fibres keep their phase across the paired wooden rails.
float strand=(p.y-.72*p.x)*9.2+1.12*sin(.17*p.z+.24*p.x)+2.3*w.x;
float fibre=sin(strand)*(1.-smoothstep(.72,3.5,fwidth(strand)));
float3 worn=base*float3(.97,1.,1.04)*(1.02+.31*growth-.52*fissure-.29*stain+.17*fibre);
return float4(worn*(1.+.24*abrasion),.56+.16*fissure+.12*stain-.074*grain-.11*abrasion-.061*fibre);
"""),
'M_XianyinPowder': (True,0.,.38,common+"""
float mark=sin(p.z*.75+1.3*w.x+sin(p.y*.51))+.71*cos(p.y*.6+w.y);
float craquelure=(1.-smoothstep(.018,.086,abs(mark)))*smoothstep(-.15,.42,v+b)*(1.-smoothstep(.36,1.8,length(fwidth(p))));
float flaked=smoothstep(.61,.86,v+.47*grain+.37*b);
float soot=smoothstep(.23,.57,-b+.48*v+.23*grain);
float3 plaster=base*float3(1.15,1.12,1.08)*(1.-craquelure*.54-.16*stain);
plaster*=lerp(float3(1.,1.,1.),float3(.80,.70,.59),soot);
return float4(lerp(plaster,plaster*float3(.51,.26,.16),flaked),.62+.12*stain+.14*flaked+.061*grain);
"""),
'M_XianyinBronze': (True,.53,.4,common+"""
float3 patina=float3(.036,.124,.089)*(.94+.47*v+.35*grain);
float oxide=stain*smoothstep(.029,.15,max(base.r,base.g));
float pits=smoothstep(.36,.78,grain+.4*v);
float scale=smoothstep(.2,.58,v+.53*b+grain*.58);
float3 relic=lerp(base*(1.09-.42*pits)*float3(1.02,.97,.94),patina,oxide*.71);
relic*=1.06-.47*scale+.22*grain;
float scuff=sin(p.z*2.17+.28*w.y+sin(.35*p.y));
float wear=aa*smoothstep(.68,.99,scuff)*smoothstep(.11,.56,v+.6*b);
return float4(relic*(1.+.55*wear),.397+.20*oxide+.14*pits+.10*scale+.07*grain-.22*wear);
"""),
'M_XianyinVotive': (True,0.,.33,common+"""
float2 weave=p.yz*float2(8.5,9.2)+.46*w.yz;
float warp=sin(weave.x)*cos(weave.y)*(1.-smoothstep(.3,3.2,length(fwidth(weave))));
float mildew=smoothstep(.14,.65,v-.58*b+.38*grain)*smoothstep(2.,142.,-p.z);
float3 tea=lerp(float3(1.07,1.04,.97),float3(.54,.42,.27),mildew);
float track=smoothstep(.25,.95,sin(p.y*.85+.8*w.z)+grain*.6)*smoothstep(.14,.5,v+.51*b);
float hem=smoothstep(74.,163.,-p.z+12.*w.x);
return float4(base*tea*(1.+.24*warp-.31*stain-.32*track-.08*hem),.77+.08*grain-.11*track+.07*hem);
""")})
info=sculpture_manifest(src,folder,names,apply)

mats={key:make(name,apply,folder=folder,instanced=True,double_sided=key=='Silk')
      for key,name in channels.items()}
for key,mat in mats.items():
    assert mat.get_editor_property('used_with_instanced_static_meshes'),key
    assert mat.get_editor_property('two_sided')==(key=='Silk'),key

check_sculpture(src,folder,names,mats,info,apply,'JC_XIANYIN')
u.log('JC_XIANYIN_OK apply=%d'%int(apply))
