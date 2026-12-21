"""Only the two shallow stair planes transmit scene colour. Do not alter the pond."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import qingbo_water
import tabo_import as tabo

folder='/Game/Qianjie'
name='QianjieWater'
path=folder+'/M_'+name
apply='-jinciqianjieapply' in u.SystemLibrary.get_command_line().lower().split()
# DepthFade samples the first visible opaque surface, including treads,
# risers, rails and the character. Leave the pool seam and side walls solid.
opacity="""
float edge=abs(P.x)-3000.;
float join=smoothstep(.5,34.,edge);
float wall=smoothstep(.1,14.,420.-abs(P.y));
float facing=saturate(dot(Eye,NormalWS));
float transmission=exp2(-Length01*2.53);
float grazing=1.-pow(1.-facing,3.);
float cover=.87*join*wall*grazing*transmission;
return 1.-cover;
"""
bend="""
float edge=abs(P.x)-3000.;
float border=min(edge,min(250.-edge,420.-abs(P.y)));
float gain=smoothstep(.0,31.,border)*smoothstep(.002,.13,Length01);
return 1.+.43*gain*(1.-smoothstep(.62,1.,Length01));
"""

scatter="""
float stair=abs(P.x)-3000.;
float side=smoothstep(0.,23.,420.-abs(P.y));
float layer=smoothstep(0.,.135,Length01)*(1.-.12*smoothstep(.6,1.,Length01));
float seal=smoothstep(.2,21.,stair)*side;
float2 q=P.xy+NormalWS.xy*(17.+36.*Length01);
float a=sin(dot(q,float2(.124,-.068))-.68*Sec+.86*cos(q.y*.087+Sec*.47));
float b=sin(dot(q,float2(-.071,.167))+.71*Sec+.88*cos(q.x*.13-.6*Sec));
float highlight=1.-smoothstep(.015,.26,abs(a+.61*b));
float sky=.72+.28*smoothstep(-.085,.088,NormalWS.x-.43*NormalWS.y);
float3 jade=lerp(float3(.004,.017,.015),float3(.008,.034,.028),sky);
float3 sun=float3(.011,.019,.014)*highlight*highlight*(1.-smoothstep(.4,.86,Length01));
return Image+seal*layer*(jade+sun);
"""

def configure(folder=folder,name=name,tide=tabo.tide,*,refract=True,bed=None):
    g.M=folder
    g.folder='/Game/Courtyard'
    g.start(name)
    mat=g.mat
    mat.set_editor_property('two_sided',False)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    mat.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    mat.set_editor_property('tangent_space_normal',True)
    mat.set_editor_property('refraction_method',u.RefractionMode.RM_PIXEL_NORMAL_OFFSET if refract else u.RefractionMode.RM_NONE)
    if refract:
        mat.set_editor_property('refraction_depth_bias',2.)
    shore=u.load_asset('/Game/Taiting/T_TaitingShore')
    contact=u.load_asset('/Game/Yihe/T_YiheContact')
    assert shore and contact
    qingbo_water._pond(shore,contact,tide=tide)
    normal=g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_NORMAL)
    assert normal
    tangent=g.node('Transform',-314,560,
                   transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
                   transform_type=u.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
    g.wire(normal,tangent,'')
    g.output(tangent,'NORMAL')
    length=g.node('DepthFade',-1040,1656,opacity_default=1.,fade_distance_default=200.)
    eye=g.node('CameraVectorWS',-1030,1376)
    p=g.node('WorldPosition',-1050,1130)
    g.output(g.code('Depth transmission and shore seal',opacity if bed is None else bed.opacity,-546,1310,1,
                    P=p,Eye=eye,NormalWS=normal,Length01=length),'OPACITY')
    if refract:
        g.output(g.code('Shallow normal offset',bend,-541,1824,1,
                        P=p,Length01=length),'REFRACTION')
    mirror=g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
    time=g.node('Time',-1070,2040)
    anchors={} if bed is None else dict(Camera=g.node('CameraPositionWS',-1070,2250),
                                        RangeCm=g.node('PixelDepth',-1070,2440))
    g.output(g.code('Scattering over submerged treads',scatter if bed is None else bed.scatter,-320,-686,3,
                    Image=mirror,P=p,NormalWS=normal,Sec=time,Length01=length,**anchors),'EMISSIVE_COLOR')
    g.finish()

if not g.al.does_asset_exist(path):
    assert apply,path
    configure()
mat=u.load_asset(path)
assert mat and mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert mat.get_editor_property('refraction_method')==u.RefractionMode.RM_PIXEL_NORMAL_OFFSET
assert mat.get_editor_property('tangent_space_normal') and not mat.get_editor_property('two_sided')
assert mat.get_editor_property('translucency_lighting_mode')==u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING
assert mat.get_editor_property('translucency_pass')==u.MaterialTranslucencyPass.MTP_BEFORE_DOF
assert mat.get_editor_property('refraction_depth_bias')==2.
nodes=g.mel.get_material_expressions(mat)
depths=[n for n in nodes if isinstance(n,u.MaterialExpressionDepthFade)]
assert len(depths)==1 and depths[0].get_editor_property('fade_distance_default')==200.
assert isinstance(g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_NORMAL),
                  u.MaterialExpressionTransform)
sources=[node.get_editor_property('code') for node in nodes if isinstance(node,u.MaterialExpressionCustom)]
assert scatter in sources and opacity in sources and bend in sources and any(tabo.tide.slope in s for s in sources)
assert {str(n.get_editor_property('parameter_name')) for n in nodes
        if isinstance(n,u.MaterialExpressionVectorParameter)}==set(tabo.names)
for pin in ('NORMAL','OPACITY','REFRACTION','EMISSIVE_COLOR','BASE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin)),pin
u.log(f'JC_QIANJIE_ASSET material={mat.get_name()} offsets=1 depth=200 events=4')
