"""South cypresses. Reuse the existing foliage graph and its wind, masks and pigments."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import linting_grove as grove
from linting_grove import g

name='M_QuanbaiGrove'
path=grove.folder+'/'+name
# Narrow the opening towards the lens. Only foliage between the camera
# and torso can be screened out. Keep the full canopy in shadow depth.
sight="""
#if SHADOW_DEPTH_SHADER
return Mask;
#else
if (Target.z<3000.) return Mask;
float3 aim=Target.xyz-Eye.xyz;
float3 v=P.xyz-Eye.xyz;
float t=dot(v,aim)/max(1.,dot(aim,aim));
if (t<=0. || t>=1.03) return Mask;
float3 nearRay=v-aim*t;
float halfHeight=54.*t;
nearRay.z-=clamp(nearRay.z,-halfHeight,halfHeight);
float gap=length(nearRay);
float radius=12.+26.*t;
float amount=smoothstep(radius-.8,radius+26.,gap);
amount=max(amount,smoothstep(.94,1.03,t));
return Mask*amount;
#endif
"""
if not g.al.does_asset_exist(path):
    assert '-jinciquanbaiapply' in u.SystemLibrary.get_command_line().lower().split()
    scales=grove.baiyin.scales(False)
    fans=grove.fans(False)
    g.mat=g.tools.create_asset(name,grove.folder,u.Material,u.MaterialFactoryNew())
    assert g.mat
    grove.crown(scales,fans)
    base=g.mel.get_material_property_input_node(g.mat,u.MaterialProperty.MP_OPACITY_MASK)
    focus=g.node('VectorParameter',-1270,-1200,parameter_name='SightTarget',
                 default_value=u.LinearColor(0.,0.,0.,0.))
    clip=g.code('Clear the walker silhouette',sight,-610,-1130,1,Mask=base,
                P=g.node('WorldPosition',-1590,-1510),Eye=g.node('CameraPositionWS',-1200,-1430),Target=focus)
    g.output(clip,'OPACITY_MASK')
    assert g.al.save_loaded_asset(g.mat,False)
mat=u.load_asset(path)
assert mat and mat.get_editor_property('two_sided')
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
assert mat.get_editor_property('shading_model')==grove.baiyin.foliage
assert g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_OPACITY_MASK).get_editor_property('code')==sight
assert g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
assert 'SightTarget' in set(map(str,g.mel.get_vector_parameter_names(mat)))
u.log('JC_QUANBAI_ASSET '+mat.get_name())
