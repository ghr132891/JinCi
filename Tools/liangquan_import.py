"""Import the south court exhibit. Leave SM_Cup and the palace materials unchanged."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh
import surface_materials as g

folder='/Game/Liangquan'
apply='-jinciliangquanapply' in u.SystemLibrary.get_command_line().lower().split()
model=folder+'/SM_Liangquan'
g.M=folder
if not g.al.does_asset_exist(model):
    assert apply
    mesh=import_mesh(root/'Saved/Liangquan/SM_Liangquan.fbx',folder,False)
else:
    mesh=u.load_asset(model)

def verify(label,code):
    mat=u.load_asset(folder+'/M_'+label)
    assert mat and any(isinstance(n,u.MaterialExpressionCustom) and n.get_editor_property('code')==code
                       for n in g.mel.get_material_expressions(mat)),label
    return mat

# Patina pools below the cast detail. Reuse the courtyard's tileable mineral masks.
alloy="""
float3 q=P.xyz-float3(-16100.,-5934.,3697.);
float wear=saturate(.41+(.53-Fine.g)*4.7+(.53-Coarse.r)*3.9);
float thread=sin(q.z*6.3+Coarse.g*4.)*(1.-saturate(fwidth(q.z)*1.9));
float run=smoothstep(.5,.81,wear+.09*thread);
float3 copper=Dye.rgb*(.94+.042*thread+.81*(Fine.r-.53)-.22*wear);
float3 oxide=float3(.029,.103,.076)*(.42+Fine.r);
return lerp(copper,oxide,run*.63);
"""
def metal(name,polished):
    label='Liangquan'+name
    if apply:
        g.start(label)
        g.mat.set_editor_property('two_sided',False)
        p=g.node('WorldPosition',-2540,30)
        uv=g.code('Mineral scale','return (P.xy+P.z*float2(.32,-.59))/62.;',-2210,-120,2,P=p)
        broad=g.code('Weathering','return (P.xy+float2(-.73,.34)*P.z)/205.;',-2210,290,2,P=p)
        a=g.sample('Limestone_C',-1770,-170,uv)
        b=g.sample('Limestone_C',-1770,210,broad)
        tint=g.node('VertexColor',-1430,-520)
        g.output(g.code('Cast bronze and verdigris',alloy,-820,-380,P=p,Fine=a,Coarse=b,Dye=tint),'BASE_COLOR')
        # Reduced specular response in oxidised patches.
        g.output(g.code('Patina roughness',
                        'return saturate(Base+(.56-Fine.g)*1.14+(.54-Cloud.r)*.67);',
                        -810,40,1,Base=g.node('Constant',-1200,490,r=.32 if polished else .44),
                        Fine=a,Cloud=b),'ROUGHNESS')
        g.scalar(.7 if polished else .32,'METALLIC',410)
        g.finish()
    return verify(label,alloy)

assert sorted(str(s.material_slot_name) for s in mesh.static_materials)==['Bronze','Lacquer']
for i,slot in enumerate(mesh.static_materials):
    name=str(slot.material_slot_name)
    material=metal(name,name=='Bronze')
    if apply:
        mesh.set_material(i,material)
    assert mesh.get_material(i)==material
if apply:
    assert g.al.save_loaded_asset(mesh,False)

water="""
float3 reflected=reflect(-normalize(Eye.xyz),normalize(N.xyz));
float rim=pow(1.-saturate(abs(dot(Eye.xyz,N.xyz))),3.);
float spark=pow(saturate(dot(reflected,normalize(float3(-.62,.34,.71)))),92.);
float3 sky=lerp(float3(.022,.057,.054),Sky.rgb*float3(.62,.78,.84),smoothstep(-.06,.32,reflected.z));
return lerp(Tint.rgb,sky,.17+.55*rim)+spark*float3(1.34,1.16,.82);
"""
if apply:
    g.start('LiangquanWater')
    tint=g.node('VertexColor',-1240,-330)
    n=g.node('PixelNormalWS',-2080,-130)
    eye=g.node('CameraVectorWS',-2080,65)
    uv=g.code('Reflected hemisphere',"""
float3 r=reflect(-normalize(Eye.xyz),normalize(N.xyz));
return float2(.5+atan2(r.y,r.x)*.15915494,1.-asin(saturate(r.z))*.63661977);
""",-1720,230,2,Eye=eye,N=n)
    env=g.sample('Court',-1320,290,uv)
    surface=g.code('Water in the bronze measures',water,-870,-130,Eye=eye,N=n,Tint=tint,Sky=env)
    g.output(surface,'BASE_COLOR')
    g.output(g.code('Soft reflection in the shade','return Surface.rgb*.46;',-436,205,Surface=surface),'EMISSIVE_COLOR')
    g.scalar(.21,'ROUGHNESS',410)
    g.scalar(.5,'SPECULAR',530)
    g.finish()
mat=verify('LiangquanWater',water)
u.log(f'JC_LIANGQUAN_ASSET mesh={mesh.get_name()} water={mat.get_name()}')
