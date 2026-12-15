"""Author limewash and damp brick for the approach, import modular clay coping."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
from mesh_io import import_mesh

folder='/Game/Yuyuan'
flags=u.SystemLibrary.get_command_line().lower().split()
apply='-jinciyuyuanapply' in flags


def wall():
    pos=g.node('WorldPosition',-2500,-380)
    plane=g.code('Centimetres along each wall and above court paving',"""
float3 a=abs(cross(ddx(P),ddy(P)));
return float2(a.x>a.y?P.y:P.x,P.z-3600.);
""",-2170,-260,2,P=pos)
    def texuv(label,expr,y):
        return g.code(label,'return '+expr+';',-1830,y,2,Q=plane)
    fine=texuv('Raked lime','float2(Q.x,-Q.y)/137.',-900)
    wet=texuv('Broad tide marks','float2(Q.x-.17*Q.y,-Q.y)/391.',-492)
    streak=texuv('Wind-driven trails','float2(.0109*Q.x-.00019*Q.y,-.0028*Q.y)',-55)
    chalk=g.sample('Limestone_C',-1500,-960,fine)
    cloud=g.sample('Limestone_C',-1510,-550,wet)
    water=g.sample('Limestone_C',-1510,-150,streak)
    grain=g.sample('Limestone_N',-1270,539,fine)
    state=g.code('Soaked edge, broken plaster and mineral deposits',"""
float h=Q.y;
float mass=.53*sin(Q.x*.011+h*.013)+.31*sin(Q.x*.026-h*.019)+.16*sin(Q.x*.059);
float wash=saturate(.48+(C.r-.53)*2.3+(A.g-.54)*.61+.33*mass);
float run=saturate(.27+(.54-T.r)*2.8+.2*mass+.19*(C.g-.56));
float edge=h+33.*(A.r-.55)+66.*(C.g-.54)-18.*run+17.*mass;
float damp=1.-smoothstep(62.,143.,edge);
float brick=max(1.-step(77.6,h),1.-smoothstep(70.,74.,edge+19.*wash));
float moss=smoothstep(.34,.79,run*.42+.39*(1.-wash)+.82*(.54-A.r))*damp;
return float4(damp,brick,moss,run);
""",-1020,-528,4,Q=plane,A=chalk,C=cloud,T=water)
    joint=g.code('Staggered grey brick, anti-aliased mortar and individual firing colour',"""
float2 p=Q/float2(37.,9.5);
p.x+=.5*fmod(abs(floor(p.y)),2.);
float2 d=abs(frac(p+.5)-.5)*float2(37.,9.5);
float w=min(4.,.3+length(fwidth(Q))*.33);
float gap=1.-smoothstep(.2-w,.55+w,min(d.x,d.y));
float edge=1.-smoothstep(.33,2.+w,min(d.x,d.y));
float tone=frac(52.982*frac(dot(floor(p),float2(.06711,.005837))));
return float3(gap,edge,tone);
""",-1020,-880,Q=plane)
    colour=g.code('Chalk, exposed blue-grey brick and shaded moss',"""
float3 lime=float3(.72,.67,.565)*(.49+.44*(A.r-.52)+.43*(C.r-.51));
lime*=1.-.091*W.w-.125*W.x;
float3 stone=float3(.126,.143,.148)*(.85+.34*J.z+.98*(A.r-.5)+.72*(C.r-.53));
stone=lerp(stone*(1.-.27*J.y),float3(.178,.168,.142)*(.6+.55*A.g),.78*J.x);
float3 base=lerp(lime,stone,W.y);
float salt=saturate(1.-abs(.56-W.x)*6.)*saturate(.25+3.*(C.g-.52));
base=base*(1.-.13*W.x)+salt*.036;
return lerp(base,base*float3(.46,.61,.28),W.z*.79);
""",-545,-696,A=chalk,C=cloud,W=state,J=joint)
    g.output(colour,'BASE_COLOR')
    g.output(g.code('Broken lime grain','return normalize(float3(N.xy*(.4+.38*W.y),1.));',
                    -551,450,N=grain,W=state),'NORMAL')
    g.output(g.code('Damp masonry','return clamp(.86-.22*W.x+.055*J.y,.48,.96);',
                    -536,-208,1,W=state,J=joint),'ROUGHNESS')
    g.output(g.code('Recessed joints','return 1.-.42*J.y*W.y-.15*W.z;',
                    -520,751,1,W=state,J=joint),'AMBIENT_OCCLUSION')
    g.scalar(.29,'SPECULAR',133)


name='M_YuyuanLime'
path=folder+'/'+name
exists=g.al.does_asset_exist(path)
if not exists or (apply and '-jinciyuyuanrebuild' in flags):
    assert apply,path
    if exists:
        g.mat=g.al.load_asset(path)
        assert isinstance(g.mat,u.Material) and g.mat.get_path_name()==path+'.'+name
        g.mel.delete_all_material_expressions(g.mat)
    else:
        g.mat=g.tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    g.mat.set_editor_property('two_sided',False)
    g.mat.set_editor_property('used_with_instanced_static_meshes',True)
    wall()
    assert g.al.save_loaded_asset(g.mat,False)
mat=g.al.load_asset(path)
assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
assert mat.get_editor_property('used_with_instanced_static_meshes')
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE

name='SM_YuyuanTiles'
path=folder+'/'+name
clay=u.load_asset('/Game/Detail/Materials/M_Earthen')
assert isinstance(clay,u.Material)
fresh=not g.al.does_asset_exist(path)
if fresh:
    assert apply,path
    mesh=import_mesh(root/'Saved/Yuyuan'/(name+'.fbx'),folder,False)
    mesh.set_material(0,clay)
else:
    mesh=g.al.load_asset(path)
assert isinstance(mesh,u.StaticMesh) and mesh.get_path_name()==path+'.'+name
assert len(mesh.static_materials)==1 and mesh.get_material(0)==clay
count=mesh.get_num_triangles(0)
box=mesh.get_bounding_box()
assert 3500<=count<=3540,count
assert (box.min-u.Vector(-150.8,-73.3,-7.)).length()<.2,box
assert (box.max-u.Vector(144,73.3,44.)).length()<.2,box
if fresh:
    assert g.al.save_loaded_asset(mesh,False)
u.log(f'JC_YUYUAN_ASSET mesh={name} tris={count} wall={mat.get_name()} fresh={int(fresh)}')
