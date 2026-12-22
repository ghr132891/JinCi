"""A feather trace registered to the gallery's 420 x 140 cm swept attack."""
from pathlib import Path
import sys
import unreal as u
sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

apply='-jinciliangyinapply' in u.SystemLibrary.get_command_line().lower().split()
g.M='/Game/Liangyin'
path=g.M+'/M_Liangyin'
trace="""
// Anchor is the last tracked attack centre and yaw in radians.
// Derive the pattern from world length, independent of cube UV orientation.
float2 v=P.xy-Anchor.xy;
float2 axis=float2(cos(Anchor.z),sin(Anchor.z));
float2 q=float2(dot(v,axis),dot(v,float2(-axis.y,axis.x)));
float2 edge=float2(210.,70.)-abs(q);
float dist=min(edge.x,edge.y);
float aa=clamp(fwidth(dist),.5,3.);
float frame=1.-smoothstep(2.4,4.+aa,dist);
float seam=1.-smoothstep(.65,1.35+aa,abs(dist-8.));
float x=(q.x+210.)/420.;
float y=abs(q.y)/70.;
float t=saturate(1.-Seconds/1.5);
float lock=1.-step(.30001,Seconds);
float slide=smoothstep(t-.055,t,x)*(1.-smoothstep(t,t+.015,x));
float central=1.-smoothstep(.5,2.6+aa,abs(q.y));
float bend=x*8.+y*(1.4-.62*y);
float ridge=abs(frac(bend+.5)-.5)*52.;
float feathers=(1.-smoothstep(.95,2.5+aa,ridge))*(1.-smoothstep(.52,.91,y));
float tips=smoothstep(.66,.85,y)*(1.-smoothstep(.82,.93,y));
float arrows=(1.-smoothstep(.05,.12,abs(frac(x*8.)-.5)))*tips;
float sharp=max(frame,max(.72*seam,max(arrows,.54*central)));
float energy=max(sharp,max(.9*feathers,slide));
float3 red=lerp(float3(.54,.026,.011),float3(.96,.073,.014),lock);
float3 gold=lerp(float3(1.2,.29,.048),float3(2.8,1.31,.24),lock);
float3 colour=lerp(red,gold,saturate(.84*sharp+slide+.23*feathers));
float alpha=saturate(.18+lock*.09+.13*step(x,t)+.76*energy);
return float4(colour,alpha);
"""
if not g.al.does_asset_exist(path):
    assert apply,path
    g.start('Liangyin')
    g.mat.set_editor_property('two_sided',False)
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    g.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    point=g.node('WorldPosition',-1430,-267)
    anchor=g.node('VectorParameter',-1430,32,parameter_name='Anchor',default_value=u.LinearColor(0.,0.,0.,0.))
    seconds=g.node('ScalarParameter',-1430,314,parameter_name='Seconds',default_value=1.5)
    ribbon=g.code('Locked feather imprint',trace,-937,102,4,P=point,Anchor=anchor,Seconds=seconds)
    g.output(g.code('Trace tint','return Stroke.rgb;',-450,-112,Stroke=ribbon),'EMISSIVE_COLOR')
    g.output(g.code('Leave the boards visible','return Stroke.a;',-450,225,1,Stroke=ribbon),'OPACITY')
    g.finish()
mat=u.load_asset(path)
assert mat and mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
assert not mat.get_editor_property('two_sided')
assert 'Anchor' in set(map(str,g.mel.get_vector_parameter_names(mat)))
assert 'Seconds' in set(map(str,g.mel.get_scalar_parameter_names(mat)))
assert any(isinstance(n,u.MaterialExpressionCustom) and n.get_editor_property('code')==trace
           for n in g.mel.get_material_expressions(mat))
for pin in ('EMISSIVE_COLOR','OPACITY'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
u.log(f'JC_LIANGYIN_OK apply={int(apply)} params=2')
