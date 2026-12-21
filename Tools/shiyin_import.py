"""Wet boot contacts on stone. One small translucent batch, no new textures."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

film="""
// Shoe-local centimetres, ankle at origin. Raised instep and flared toe.
float2 p=UV.xy;
p.y*=Tint.b>.5 ? 1. : -1.;
float seed=dot(floor(P.xy*1.74),float2(.1031,.1773));
float grit=frac(52.982*frac(seed));
float2 toe=float2(p.x-clamp(p.x,5.,10.8),p.y-.45);
float2 heel=p+float2(1.,.16);
float sole=min(length(toe*float2(.86,1.))-5.15,length(heel)-4.3);
float arch=length((p-float2(4.2,4.4))*float2(.7,1.))-2.35;
sole=max(sole,-arch);
float wet=Tint.g;
float age=Tint.r;
float d=sole+.64*(grit-.5)+1.2*age-1.05*wet;
float spread=max(.48,.58*fwidth(sole));
float dark=1.-smoothstep(-spread,spread,d);
float edge=1.-smoothstep(.2,1.+spread,abs(d-.28));
float dots=min(length(p-float2(7.,-8.4))-.91,length(p-float2(16.1,5.4))-1.13);
dots=min(dots,length(p-float2(-6.,-4.5))-.73);
float beads=(1.-smoothstep(-.3,.48,dots+age))*wet;
float sheen=pow(1.-saturate(abs(Eye.z)),3.);
float streak=smoothstep(.13,.93,grit)*smoothstep(.0,.8,wet);
float3 puddle=float3(.009,.015,.014)+float3(.056,.092,.113)*sheen;
puddle+=float3(.12,.15,.16)*(edge*(.24+.5*streak)+.64*beads)*(1.-age);
float density=saturate(.71*dark+.29*edge+.77*beads)*wet*(.84+.16*grit);
return float4(puddle,density*(1.-smoothstep(.14,1.,age)));
"""

g.M='/Game/Yingbo'
path=g.M+'/M_ShiyinStep'
if not g.al.does_asset_exist(path):
    assert '-jincishiyinapply' in u.SystemLibrary.get_command_line().lower().split()
    g.start('ShiyinStep')
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    wet=g.code('Water on a stone tread',film,-900,105,4,
               UV=g.node('TextureCoordinate',-1470,-210),Tint=g.node('VertexColor',-1470,60),
               Eye=g.node('CameraVectorWS',-1470,308),P=g.node('WorldPosition',-1470,528))
    g.output(g.code('Water colour','return Film.rgb;',-380,60,Film=wet),'EMISSIVE_COLOR')
    g.output(g.code('Moisture','return Film.a;',-380,363,1,Film=wet),'OPACITY')
    g.finish()
mat=u.load_asset(path)
assert mat and mat.get_editor_property('two_sided')
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
assert any(n.get_editor_property('code')==film for n in g.mel.get_material_expressions(mat)
           if isinstance(n,u.MaterialExpressionCustom))
for prop in ('EMISSIVE_COLOR','OPACITY'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
u.log('JC_SHIYIN_ASSET '+mat.get_name())
