"""Add the seven Loom assets and four surfaces. Without -JinCiLoomApply only verify."""
import json
from pathlib import Path
import sys
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportrafters' in flags
apply='-jinciloomapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh
from atelier_materials import SWATCHES, make

src=root/'Saved/Loom'
folder='/Game/Loom'
lib=u.EditorAssetLibrary
names=('MulingBody','MulingWeight','MulingLink','MulingHand','MulingLeft','MulingMask','MulingVotive')
channels={'Carving':'M_AgedElm','Lacquer':'M_CrazedGesso','Bronze':'M_ExcavatedBronze','Silk':'M_FadedVotive'}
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
float3 base=Dye.rgb*(.97+.26*v+.17*grain);
"""
SWATCHES.update({
'M_AgedElm': (True,0.,.36,common+"""
float2 r=p.xy+w.xy*.58+float2(1.7,4.3);
float phase=length(r)*4.75+sin(p.z*.089+w.x)+.43*sin(p.x*3.3)+v*2.6;
float growth=(1.-smoothstep(.47,3.5,fwidth(phase)))*sin(phase);
float fissure=smoothstep(.8,.99,growth)*smoothstep(-.21,.19,w.y+.43*v);
return float4(base*(1.05+.16*growth-.39*fissure-.32*stain),.51+.13*fissure+.09*stain-.08*grain);
"""),
'M_CrazedGesso': (True,0.,.38,common+"""
float mark=sin(p.z*.75+1.3*w.x+sin(p.y*.51))+.71*cos(p.y*.6+w.y);
float craquelure=(1.-smoothstep(.018,.086,abs(mark)))*smoothstep(-.15,.42,v+b)*(1.-smoothstep(.36,1.8,length(fwidth(p))));
float flaked=smoothstep(.61,.86,v+.47*grain+.37*b);
float3 plaster=base*float3(1.09,1.055,1.03)*(1.-craquelure*.48-.15*stain);
return float4(lerp(plaster,plaster*float3(.51,.26,.16),flaked),.486+.08*stain+.16*flaked+.044*grain);
"""),
'M_ExcavatedBronze': (True,.62,.43,common+"""
float3 patina=float3(.048,.155,.13)*(.82+.44*v+.35*grain);
float oxide=stain*smoothstep(.029,.15,max(base.r,base.g));
float pits=smoothstep(.36,.78,grain+.4*v);
float3 relic=lerp(base*(1.05-.38*pits),patina,oxide*.70);
return float4(relic,.35+.22*oxide+.14*pits+.085*grain);
"""),
'M_FadedVotive': (True,0.,.33,common+"""
float2 weave=p.yz*float2(13.,14.);
float warp=sin(weave.x)*cos(weave.y)*(1.-smoothstep(.3,3.2,length(fwidth(weave))));
return float4(base*(1.+.13*warp-.27*stain),.69+.05*grain);
""")})
manifest=src/'parts.json'
info=json.loads(manifest.read_text()) if manifest.exists() else {}
if info:
    assert set(info)=={'SM_'+label for label in names}
for label in names:
    n='SM_'+label
    if not lib.does_asset_exist(folder+'/'+n):
        assert apply and n in info and (src/(n+'.fbx')).is_file(),n

mats={key:make(name,apply,folder=folder,instanced=True,double_sided=key=='Silk')
      for key,name in channels.items()}
for key,mat in mats.items():
    assert mat.get_editor_property('used_with_instanced_static_meshes'),key
    assert mat.get_editor_property('two_sided')==(key=='Silk'),key

for label in names:
    n='SM_'+label
    path=folder+'/'+n
    fresh=not lib.does_asset_exist(path)
    mesh=import_mesh(src/(n+'.fbx'),folder,False) if fresh else lib.load_asset(path)
    assert isinstance(mesh,u.StaticMesh) and mesh.get_path_name()==path+'.'+n
    slots=[str(slot.material_slot_name) for slot in mesh.static_materials]
    assert set(slots)<=set(mats) and 0<len(slots)<=4
    for i,key in enumerate(slots):
        if fresh:
            mesh.set_material(i,mats[key])
        assert mesh.get_material(i)==mats[key]
    count=mesh.get_num_triangles(0)
    assert count>0 and mesh.get_num_sections(0)==len(slots)
    box=mesh.get_bounding_box()
    if info:
        spec=info[n]
        assert set(spec['slots'])==set(slots)
        assert 0<=spec['triangles']-count<max(10,.002*spec['triangles']),(n,count,spec)
        for v,prior in zip([box.min,box.max],spec['bounds']):
            assert (v-u.Vector(*prior)).length()<.2,(n,v,prior)
    if fresh:
        assert lib.save_loaded_asset(mesh,False)
    u.log('JC_LOOM mesh=%s tris=%d slots=%d z=%.2f..%.2f'%(n,count,len(slots),box.min.z,box.max.z))
u.log('JC_LOOM_OK apply=%d'%int(apply))
