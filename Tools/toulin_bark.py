"""Build a sight-aware sibling of Baigu or Baiyin, keeping the opaque source."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
import surface_materials as g

# Orthogonal distance to a vertical section of the camera-to-player cone.
# Project the vertical axis too, so looking down does not shift the opening.
mask = """
#if SHADOW_DEPTH_SHADER
return 1.;
#else
if (Target.z < 3000.) return 1.;
float3 ray = Target.xyz - Eye.xyz;
float3 v = P.xyz - Eye.xyz;
float len2 = max(dot(ray,ray),1.);
float t = dot(ray,v)/len2;
if (t <= 0. || t >= 1.02) return 1.;
float3 side = v - t*ray;
float3 up = float3(0.,0.,1.) - ray*(ray.z/len2);
float h = dot(side,up)/max(.001,dot(up,up));
float gap = length(side - up*clamp(h,-62.*t,43.*t));
// Narrow above the shoulders and below the waist. Retain a trace of
// foreground wood in the transition instead of cutting off whole forks.
float shoulders = 1.-smoothstep(14.*t,46.*t,abs(h));
float radius = 3.+(12.+7.*shoulders)*t;
float edge = smoothstep(radius,radius+7.+19.*t,gap);
edge = max(edge,.12*smoothstep(0.,radius,gap));
edge = max(edge,smoothstep(.935,1.02,t));
float2 pixel = floor(Parameters.SvPosition.xy);
float threshold = frac(52.982*frac(dot(pixel,float2(.06711056,.00583715))));
return step(.001+.998*threshold,edge);
#endif
"""
params=u.SystemLibrary.get_command_line().lower().split()
old_tree='-jincirangbai' in params
source='/Game/Baiyin/M_BaiyinRind' if old_tree else '/Game/Baigu/M_BaiguBark'
path='/Game/Baiyin/M_RangbaiRind' if old_tree else '/Game/Baigu/M_ToulinBark'
if not g.al.does_asset_exist(path):
    assert ('-jincirangbaiapply' if old_tree else '-jincitoulinapply') in params
    g.mat = g.al.duplicate_asset(source, path)
    assert g.mat and g.mat.get_path_name().startswith(path+'.')
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    focus = g.node('VectorParameter',-1450,940,parameter_name='SightTarget',
                   default_value=u.LinearColor(0.,0.,0.,0.))
    clip = g.code('Reveal the walker behind a trunk',mask,-670,850,1,
                  Target=focus,Eye=g.node('CameraPositionWS',-1450,1150),
                  P=g.node('WorldPosition',-1450,1320))
    g.output(clip,'OPACITY_MASK')
    assert g.al.save_loaded_asset(g.mat,False)
mat = u.load_asset(path)
assert mat and not mat.get_editor_property('two_sided')
assert mat.get_editor_property('blend_mode') == u.BlendMode.BLEND_MASKED
assert u.load_asset(source).get_editor_property('blend_mode') == u.BlendMode.BLEND_OPAQUE
extra='WORLD_POSITION_OFFSET' if old_tree else 'EMISSIVE_COLOR'
for pin in ('BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR',extra,'OPACITY_MASK'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
assert g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_OPACITY_MASK).get_editor_property('code') == mask
assert 'SightTarget' in set(map(str,g.mel.get_vector_parameter_names(mat)))
u.log('JC_TOULIN_ASSET '+mat.get_name())
