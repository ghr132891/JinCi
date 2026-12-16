"""Add only the local canal water pass. Never rewrite existing pond materials."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import lianbo

args=u.SystemLibrary.get_command_line().lower().split()
deferred='-jincishoulanapply' in args or '-jincishoulancheck' in args
name='Shoulan' if deferred else 'Lianbo'
g.M='/Game/'+name
path=g.M+'/M_'+name
apply='-jinci'+name.lower()+'apply' in args
shader=lianbo.reflected(deferred)
if not g.al.does_asset_exist(path):
    assert apply
    g.start(name)
    g.mat.set_editor_property('two_sided',False)
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    g.mat.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    g.mat.set_editor_property('refraction_method',u.RefractionMode.RM_NONE)
    pos=g.node('WorldPosition',-2010,-210)
    eye=g.node('CameraVectorWS',-1260,-720)
    sec=g.node('Time',-2010,201)
    def band(i,name,expr):
        uv=g.code(name,'return '+expr+';',-1720,i*384,2,P=pos,Sec=sec)
        return g.sample('Spring_N',-1400,i*384,uv)
    wide=band(-1,'Current','float2(P.y+.21*P.x,P.x-.21*P.y)/float2(1730.,1070.)+Sec*float2(.005,-.011)')
    fine=band(0,'Wind','float2(P.x+P.y,P.y-P.x)/734.+Sec*float2(-.015,.009)')
    micro=band(1,'Short waves','float2(P.x-.42*P.y,P.y+.42*P.x)/float2(315.,184.)+Sec*float2(.023,-.026)')
    slope=g.code('Shared pond normals',lianbo.wave,-1050,0,P=pos,Sec=sec,Wide=wide,Fine=fine,Micro=micro)
    glaze=g.code('Submerged portal and lantern reflections',shader,-722,-124,4,P=pos,Eye=eye,Wave=slope,Sec=sec)
    g.output(g.code('Gate and lamps','return L.xyz;',-350,-250,L=glaze),'EMISSIVE_COLOR')
    g.output(g.code('Local coverage','return L.w;',-350,50,1,L=glaze),'OPACITY')
    g.finish()
mat=u.load_asset(path)
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
nodes=g.mel.get_material_expressions(mat)
sources=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert shader in sources and lianbo.wave in sources
textures=[n.get_editor_property('texture').get_name() for n in nodes if isinstance(n,u.MaterialExpressionTextureSample)]
assert textures==['T_Spring_N']*3
for pin in ('EMISSIVE_COLOR','OPACITY'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
u.log('JC_'+name.upper()+'_ASSET water=1 bands=3')
