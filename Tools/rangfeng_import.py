"""Keep the west wind dial legible when its silk crosses the player."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

# Project a vertical segment through the pawn into the current camera view.
# Use the displaced position, after the existing rolled-edge motion.
mask="""
#if SHADOW_DEPTH_SHADER
return 1.;
#else
if (Kind<.53 || Kind>.69 || Target.z<1.) return 1.;
float3 ray=Target.xyz-Eye.xyz;
float3 toCloth=P.xyz-Eye.xyz;
float len2=max(1.,dot(ray,ray));
float t=dot(ray,toCloth)/len2;
if (t<=0. || t>=1.04) return 1.;
float3 lateral=toCloth-t*ray;
float3 vertical=float3(0.,0.,1.)-ray*(ray.z/len2);
float h=dot(lateral,vertical)/max(.001,dot(vertical,vertical));
float shoulder=1.-smoothstep(13.*t,45.*t,abs(h-23.*t));
float radius=2.+(17.+13.*shoulder)*t;
float gap=length(lateral-vertical*clamp(h,-65.*t,60.*t));
float keep=smoothstep(radius,radius+3.+12.*t,gap);
keep=max(keep,smoothstep(.94,1.04,t));
float2 pixel=floor(Parameters.SvPosition.xy);
float threshold=frac(52.982*frac(dot(pixel,float2(.06711056,.00583715))));
return step(.001+.998*threshold,keep);
#endif
"""
source='/Game/Fengsui/M_Fengjin'
path='/Game/Fengsui/M_Rangfeng'
args=u.SystemLibrary.get_command_line().lower().split()
if not g.al.does_asset_exist(path):
    assert '-jincirangfengapply' in args,path
    g.mat=g.al.duplicate_asset(source,path)
    assert g.mat and g.mat.get_path_name().startswith(path+'.')
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    target=g.node('VectorParameter',-1600,1430,parameter_name='WindTarget',
                  default_value=u.LinearColor(0.,0.,0.,0.))
    color=next(n for n in g.mel.get_material_expressions(g.mat) if isinstance(n,u.MaterialExpressionVertexColor))
    clip=g.code('West dial foreground silk',mask,-490,1460,1,
                Kind=(color,'A'),Target=target,Eye=g.node('CameraPositionWS',-1600,1650),
                P=g.node('WorldPosition',-1600,1820))
    g.output(clip,'OPACITY_MASK')
    assert g.al.save_loaded_asset(g.mat,False)

original=u.load_asset(source)
mat=u.load_asset(path)
assert original.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED and mat.get_editor_property('two_sided')
for pin in ('BASE_COLOR','EMISSIVE_COLOR','METALLIC','ROUGHNESS','WORLD_POSITION_OFFSET','OPACITY_MASK'):
    node=g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
    assert node,pin
    if pin=='OPACITY_MASK':
        assert node.get_editor_property('code')==mask
    else:
        old=g.mel.get_material_property_input_node(original,getattr(u.MaterialProperty,'MP_'+pin))
        assert old.get_editor_property('code')==node.get_editor_property('code'),pin
assert set(map(str,g.mel.get_vector_parameter_names(mat)))=={'WindTarget'}
assert set(map(str,g.mel.get_scalar_parameter_names(mat)))=={'LiftReady'}
assert sum(isinstance(n,u.MaterialExpressionTextureSample) for n in g.mel.get_material_expressions(mat))==1
u.log('JC_RANGFENG_ASSET mask=1 motion=1 signal=1 texture=1')
