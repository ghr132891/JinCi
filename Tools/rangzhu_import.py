"""Masked siblings of the east stair commander. Keep shared game materials intact."""
from pathlib import Path
import sys
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

# Project the vertical torso into the camera plane as in toulin_bark.py.
# CameraPositionWS accounts for a shortened spring arm without a frame of lag.
mask="""
#if SHADOW_DEPTH_SHADER
return 1.;
#else
if (Target.x<2200.) return 1.;
float3 ray=Target.xyz-Eye.xyz;
float3 delta=P.xyz-Eye.xyz;
float l2=max(dot(ray,ray),1.);
float t=dot(delta,ray)/l2;
if (t<=0. || t>=1.) return 1.;
float3 offset=delta-t*ray;
float3 axis=float3(0.,0.,1.)-ray*(ray.z/l2);
float height=dot(offset,axis)/max(.001,dot(axis,axis));
float gap=length(offset-axis*clamp(height,-83.*t,46.*t));
float shoulders=1.-smoothstep(18.*t,54.*t,abs(height));
float core=2.+(17.+11.*shoulders)*t;
float coverage=smoothstep(core,core+5.+22.*t,gap);
coverage=max(coverage,smoothstep(.955,1.,t));
float2 pixel=floor(Parameters.SvPosition.xy);
float threshold=frac(52.982*frac(dot(pixel,float2(.06711056,.00583715))));
return step(.001+.998*threshold,coverage);
#endif
"""
apply='-jincirangzhuapply' in u.SystemLibrary.get_command_line().lower().split()
sources=set()
for model in ('Pilgrim/SM_BellWarden','Pilgrim/SM_Halo','Pilgrim/SM_Tide','Pilgrim/SM_BeastHead','Grotto/SM_Rotor'):
    mesh=u.load_asset('/Game/'+model)
    assert mesh
    sources.update(mesh.get_material(i).get_path_name().split('.')[0] for i in range(len(mesh.static_materials)))
assert len(sources)==5 and all(name.startswith('/Game/Pilgrim/M_') for name in sources),sources
for source in sorted(sources):
    mat=u.load_asset(source)
    path='/Game/Rangzhu/'+mat.get_name()
    assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.mat=g.al.duplicate_asset(mat.get_path_name().split('.')[0],path)
        assert g.mat and g.mat!=mat
        g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        target=g.node('VectorParameter',-1420,1510,parameter_name='SightTarget',
                      default_value=u.LinearColor(0.,0.,0.,0.))
        coverage=g.code('Preserve the walker at the gate',mask,-653,1490,1,
                        Target=target,Eye=g.node('CameraPositionWS',-1420,1720),
                        P=g.node('WorldPosition',-1420,1890))
        g.output(coverage,'OPACITY_MASK')
        assert g.al.save_loaded_asset(g.mat,False)
    sibling=u.load_asset(path)
    assert sibling.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
    assert sibling.get_editor_property('two_sided')==mat.get_editor_property('two_sided')
    assert g.mel.get_material_property_input_node(sibling,u.MaterialProperty.MP_OPACITY_MASK).get_editor_property('code')==mask
    assert 'SightTarget' in set(map(str,g.mel.get_vector_parameter_names(sibling)))
    for pin in ('BASE_COLOR','NORMAL','ROUGHNESS','EMISSIVE_COLOR','WORLD_POSITION_OFFSET'):
        channel=getattr(u.MaterialProperty,'MP_'+pin)
        assert bool(g.mel.get_material_property_input_node(mat,channel))==bool(g.mel.get_material_property_input_node(sibling,channel))
u.log(f'JC_RANGZHU_OK apply={int(apply)} slots=5')
