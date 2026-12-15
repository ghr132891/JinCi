"""Import only missing Qingjie assets. Run qingjie_mask.py first."""
import sys
from pathlib import Path
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

g.M='/Game/Qingjie'
apply='-jinciqingjieapply' in u.SystemLibrary.get_command_line().lower().split()
name='T_QingjieGround'
if apply and not g.al.does_asset_exist(g.M+'/'+name):
    task=u.AssetImportTask()
    for key,value in dict(filename=str(g.root/'Saved/Qingjie'/(name+'.png')),
                          destination_path=g.M,automated=True,replace_existing=False,save=False).items():
        task.set_editor_property(key,value)
    g.tools.import_asset_tasks([task])
    tex=u.load_asset(g.M+'/'+name)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb',False)
    for axis in ('address_x','address_y'):
        tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
    assert g.al.save_loaded_asset(tex,False)
tex=u.load_asset(g.M+'/'+name)
assert tex and not tex.get_editor_property('srgb')
assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
assert tex.blueprint_get_size_x()==tex.blueprint_get_size_y()==2048


def build(label,road):
    g.start(label)
    g.mat.set_editor_property('two_sided',False)
    if not road:
        g.mat.set_editor_property('used_with_instanced_static_meshes',True)
    pos=g.node('WorldPosition',-2440,-150)
    atlas=g.code('Approach in centimetres','return (P.xy+float2(32100,8800))/float2(26400,17600);',-2150,-610,2,P=pos)
    mask=g.node('TextureSample',-1870,-610,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    g.wire(atlas,mask,'UVs')
    # Continuous derivatives even across narrow seams.
    fine=g.code('Stone grain',"""
float2 q=P.xy+float2(15.,12.)*sin(P.yx*float2(.018,.015)+P.xy*.004);
return float2(.923*q.x+.385*q.y,.923*q.y-.385*q.x)/161.;""",-2160,120,2,P=pos)
    wide=g.code('Mineral clouds','return float2(.8*P.x+.6*P.y,.8*P.y-.6*P.x)/617.;',-2190,480,2,P=pos)
    tone=g.sample('Limestone_C',-1740,40,fine)
    n=g.sample('Limestone_N',-1740,720,fine)
    cloud=g.sample('Limestone_C',-1740,380,wide)
    if road:
        paving=g.code('Distance to bevel and quarry seed','return UV.xy;',-1360,-930,2,
                      UV=g.node('TextureCoordinate',-1700,-930))
    else:
        paving=g.code('Staggered courtyard flags',"""
float2 q=P.xy+float2(.45,-.35)*(C.r-.53);
q.x+=45.*frac(.5*floor(q.y/52.))*2.;
float2 id=floor(q/float2(90,52));
float2 d=(.5-abs(frac(q/float2(90,52))-.5))*float2(90,52);
float3 h=frac(id.xyx*float3(.1031,.1030,.0973));
h+=dot(h,h.yzx+33.33);
return float2(min(d.x,d.y),frac((h.x+h.y)*h.z));""",-1360,-930,2,P=pos,C=tone)
    wear=g.code('Joint, damp, contact and shelter',"""
float footprint=max(0.5,length(fwidth(P.xy)));
float edge=(1.-smoothstep(.2,1.6+min(1.,footprint*.23),Flag.x))*(1.-smoothstep(2.,11.,footprint));
float weather=saturate((.56-C.r)*3.2+.39+(.54-V.r)*2.4);
float damp=saturate(Field.g*(.75+weather*.48)+Field.r*weather*.33);
return float4(edge,damp,saturate(Field.r*(.91+weather*.24)),Field.b);""",
                -990,-420,4,Flag=paving,Field=mask,P=pos,C=tone,V=cloud)
    rgb=g.code('Grey limestone, worn edges and accumulated soil',"""
float seed=Flag.y;
float3 rock=lerp(float3(.422,.445,.452),float3(.62,.588,.521),seed);
float3 stone=rock*max(.24,.54+(C.rgb-.53)*.54+(V.rgb-.53)*.42);
float rim=(1.-smoothstep(1.,5.,Flag.x))*(1.-W.x);
stone+=rim*.022;
stone*=lerp(1.,float3(.54,.63,.66),W.y);
stone=lerp(stone,float3(.081,.087,.052)*C.r,(.55*W.z+.22*W.y)*saturate((.63-V.r)*4.));
return stone*(1.-.53*W.x)*(1.-.44*W.z)*(1.-.29*W.w);""",
               -590,-680,Flag=paving,W=wear,C=tone,V=cloud)
    g.output(rgb,'BASE_COLOR')
    g.output(g.code('Porous edges','return clamp(.41+.49*R-.29*W.y+.15*W.x,.31,.96);',
                    -540,-150,1,R=(tone,'A'),W=wear),'ROUGHNESS')
    g.output(g.code('Hammered grain','return normalize(float3(float2(.923*N.x-.385*N.y,.385*N.x+.923*N.y)*(.57-.20*W.y),1));',
                    -520,520,N=n,W=wear),'NORMAL')
    g.output(g.code('Crevices','return (1.-.46*W.x)*(1.-.64*W.z)*(1.-.19*W.w);',
                    -520,860,1,W=wear),'AMBIENT_OCCLUSION')
    g.scalar(.34,'SPECULAR',190)
    g.finish()


for label,road in [('QingjieRoad',True),('QingjieCourt',False)]:
    path=g.M+'/M_'+label
    if apply and not g.al.does_asset_exist(path):
        build(label,road)
    mat=u.load_asset(path)
    assert mat and not mat.get_editor_property('two_sided')
    assert road or mat.get_editor_property('used_with_instanced_static_meshes')
    assert g.mel.get_num_material_expressions(mat)>=15
    u.log(f'JC_QINGJIE_MATERIAL {path} expressions={g.mel.get_num_material_expressions(mat)} apply={int(apply)}')
