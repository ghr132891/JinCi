"""Create the distant ridge and high cloud layer without editing the original sky."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

folder='/Game/Lanxiu'
flags=u.SystemLibrary.get_command_line().lower().split()
apply='-jincilanxiuapply' in flags
rebuild=apply and '-jincilanxiurebuild' in flags
path=folder+'/T_LanxiuField'
if not g.al.does_asset_exist(path):
    assert apply,path
    task=u.AssetImportTask()
    for k,v in dict(filename=str(root/'Saved/Lanxiu/T_LanxiuField.tga'),destination_path=folder,
                    automated=True,replace_existing=False,save=False).items():
        task.set_editor_property(k,v)
    g.tools.import_asset_tasks([task])
    tex=u.load_asset(path)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb',False)
    for key in ('address_x','address_y'):
        tex.set_editor_property(key,u.TextureAddress.TA_WRAP)
    assert g.al.save_loaded_asset(tex,False)
field=u.load_asset(path)
assert isinstance(field,u.Texture2D) and not field.get_editor_property('srgb')
assert field.blueprint_get_size_x()==field.blueprint_get_size_y()==1024
assert field.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS

def begin(label,cloud=False):
    path=folder+'/'+label
    if g.al.does_asset_exist(path) and not rebuild:
        return False
    assert apply
    if g.al.does_asset_exist(path):
        g.mat=u.load_asset(path)
        g.mel.delete_all_material_expressions(g.mat)
    else:
        g.mat=g.tools.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
    g.mat.set_editor_property('two_sided',True)
    if cloud:
        g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        g.mat.set_editor_property('use_translucency_vertex_fog',False)
    g.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    return True


def mask(x,y,uv):
    s=g.node('TextureSample',x,y,texture=field,
             sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    g.wire(uv,s,'UVs')
    return s


if begin('M_LanxiuHills'):
    uv=g.node('TextureCoordinate',-910,-200)
    grain=mask(-600,-200,uv)
    shade=g.node('VertexColor',-640,165)
    g.output(g.code('Pine stands over shaded folds',"""
float pine=.35*(Field.x-.5)+.13*(Field.b-.5);
float rock=smoothstep(.56,.9,Field.y)*smoothstep(.5,.81,Field.x);
return max(0.,Tint.rgb*(1.+pine)+float3(.029,.023,.014)*rock);
""",-280,0,Field=grain,Tint=shade),'EMISSIVE_COLOR')
    g.finish()

if begin('M_LanxiuVeil',True):
    eye=g.node('CameraVectorWS',-1920,-88)
    time=g.node('Time',-1920,335)
    plane=g.node('WorldPosition',-1920,-360)
    uv=g.code('High wind over the ridge',"""
return P.xy*.00000364+float2(.00103,-.00037)*Sec+float2(.19,.31);
""",-1570,-310,2,P=plane,Sec=time)
    cross=g.code('Shear over thin upper layer',"""
return float2(U.x*.78-U.y*1.21,U.x*1.32+U.y*.8)+float2(-.00045,.00017)*Sec;
""",-1280,99,2,U=uv,Sec=time)
    mass=mask(-991,-400,uv)
    curls=mask(-991,-80,cross)
    veil=g.code('Feathered morning cloud',"""
float3 d=-normalize(Eye.xyz);
float h=saturate(d.z);
float fade=smoothstep(.061,.31,h);
float side=saturate(dot(d,float3(-.78,-.525,.342)));
float density=.76*Mass.x+.24*Curls.x+.08*(Curls.b-.5);
float cover=smoothstep(.46,.77,density);
float silver=pow(side,12.);
float light=.72+.67*(Mass.g-.5)+.18*(Curls.g-.5)+.16*silver;
float3 shade=lerp(float3(.40,.52,.65),float3(.185,.34,.56),smoothstep(.08,.72,h));
float3 cloud=lerp(float3(.71,.75,.78),float3(1.57,1.36,1.04),saturate(light));
cloud*=.86+.52*(Mass.g-.5)+.18*(Curls.g-.5);
float opacity=fade*(.34+.49*cover);
return float4(lerp(shade,cloud,cover),opacity*(1.-.78*pow(side,160.)));
""",-583,-187,4,Eye=eye,Mass=mass,Curls=curls)
    g.output(g.code('Skylight through vapour','return Veil.xyz;',-285,-184,Veil=veil),'EMISSIVE_COLOR')
    g.output(g.code('Keep the horizon clear','return Veil.w;',-285,75,1,Veil=veil),'OPACITY')
    g.finish()

for label,marker in [('M_LanxiuHills','float pine='),('M_LanxiuVeil','float density=')]:
    mat=u.load_asset(folder+'/'+label)
    assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
    assert mat.get_editor_property('two_sided')
    if label.endswith('Veil'):
        assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
        assert not mat.get_editor_property('use_translucency_vertex_fog')
        assert not mat.get_editor_property('disable_depth_test')
    nodes=g.mel.get_material_expressions(mat)
    assert any(marker in n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom))
    u.log(f'JC_LANXIU_ASSET mat={label} nodes={len(nodes)}')
