"""UE 5.9. Supply -JinCiDetail and -JinCiLintingApply to create missing assets.

Omit the apply flag to read back the two textures and the shared material.
Each shoot carries one species bit across all vertices, including its base.
"""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import baiyin_import as baiyin

folder = '/Game/Linting'


def fans(apply):
    key = 'T_LintingFans'
    path = folder+'/'+key
    if not g.al.does_asset_exist(path):
        assert apply,path
        from linting_fan import bake
        source = root/'Saved/Linting'/(key+'.png')
        bake(source)
        task = u.AssetImportTask()
        for k,v in dict(filename=str(source),destination_path=folder,automated=True,
                        save=False,replace_existing=False).items():
            task.set_editor_property(k,v)
        g.tools.import_asset_tasks([task])
        tex = task.get_objects()[0]
        tex.set_editor_property('srgb',False)
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        for axis in ('address_x','address_y'):
            tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
        assert g.al.save_loaded_asset(tex,False)
    tex = g.al.load_asset(path)
    assert isinstance(tex,u.Texture2D) and not tex.get_editor_property('srgb')
    assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
    assert all(tex.get_editor_property(a)==u.TextureAddress.TA_CLAMP for a in ('address_x','address_y'))
    return tex


def crown(scales, gold, *, layers=None):
    g.mat.set_editor_property('two_sided',True)
    g.mat.set_editor_property('shading_model',baiyin.foliage)
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    g.mat.set_editor_property('opacity_mask_clip_value',.36)
    uv = g.node('TextureCoordinate',-2420,-407)
    dye = g.node('VertexColor',-2420,-118)
    if layers is None:
        packed = sample_pair(uv,dye,scales,gold)
    else:
        tree = g.node('TextureObject',-2420,-890,texture=layers,
                      sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        packed = g.code('Crown layers, fan zero and conifer one',"""
return Texture2DArraySample(Leaves,LeavesSampler,float3(UV.xy,Evergreen));
""",-1860,-821,4,UV=uv,Evergreen=(dye,'A'),Leaves=tree)
    finish_crown(uv,dye,packed)


def sample_pair(uv,dye,scales,gold):
    pine = g.node('TextureObject',-2420,-1130,texture=scales,
                  sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    fan = g.node('TextureObject',-2420,-781,texture=gold,
                 sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    # Gradients are evaluated before branching. Each primitive only needs
    # one RGBA sample, and the choice cannot change midway across a leaf.
    return g.code('Green scales or autumn fans',"""
float2 dx=ddx(UV.xy), dy=ddy(UV.xy);
[branch] if (Evergreen>.5)
    return Texture2DSampleGrad(Scales,ScalesSampler,UV.xy,dx,dy);
return Texture2DSampleGrad(Fans,FansSampler,UV.xy,dx,dy);
""",-1860,-821,4,UV=uv,Evergreen=(dye,'A'),Scales=pine,Fans=fan)


def finish_crown(uv,dye,packed):
    g.output(g.code('Keep holes between tips as the mip levels merge',"""
float t=saturate(1.-UV.y);
float footprint=max(fwidth(UV.x),fwidth(UV.y));
float centre=1.-smoothstep(.22,.53,abs(UV.x-.5)+t*.12);
return Shoot.a+.09*smoothstep(.04,.23,footprint)*(centre-.28);
""",-1100,-855,1,Shoot=packed,UV=uv),'OPACITY_MASK')
    light = g.code('Pale tips, ochre edges, shaded woody joints',"""
float t=saturate(1.-UV.y);
float pine=step(.5,Evergreen);
float age=saturate((Shoot.g-.44)*2.);
float3 cool=lerp(float3(.86,.89,.93),float3(1.13,1.035,.79),.73*t+.27*age);
float value=dot(Dye.rgb,float3(.32,.54,.14));
float3 warm=lerp(Dye.rgb,value.xxx,.31)*float3(.94,1.03,.83);
warm*=lerp(float3(.84,.86,.61),float3(1.09,1.15,1.04),Shoot.b);
float gain=.32+1.34*Shoot.g+.19*(Shoot.b-.5);
float3 leaf=lerp(warm,Dye.rgb*cool,pine)*gain;
float3 twig=float3(.126,.077,.033)*(.39+Shoot.g+.36*Shoot.b);
return saturate(lerp(leaf,twig,.94*Shoot.r));
""",-1130,-410,Shoot=packed,Dye=dye,Evergreen=(dye,'A'),UV=uv)
    g.output(light,'BASE_COLOR')
    g.output(g.code('Thin leaf transmission',"""
return C.rgb*float3(.86,.91,.56)*(.43+.56*(1.-UV.y))*(1.-.91*Shoot.r);
""",-503,-289,C=light,UV=uv,Shoot=packed),'SUBSURFACE_COLOR')
    g.output(g.code('Sky bounce on the outer crown',"""
return C.rgb*float3(.255,.293,.312)*(.81+.23*(1.-UV.y))*(1.-.68*Shoot.r);
""",-509,-36,C=light,UV=uv,Shoot=packed),'EMISSIVE_COLOR')
    g.scalar(.71,'ROUGHNESS',203)
    g.scalar(.16,'SPECULAR',404)
    # Shared tip wind is exactly zero at V=1, keeping the root on its fork.
    baiyin.wind(uv,'Grove')


def install(apply):
    assert g.detail
    scales = baiyin.scales(False)
    gold = fans(apply)
    label = 'M_LintingGrove'
    path = folder+'/'+label
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.mat = g.tools.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
        crown(scales,gold)
        assert g.al.save_loaded_asset(g.mat,False)
    mat = g.al.load_asset(path)
    assert isinstance(mat,u.Material) and mat.get_editor_property('two_sided')
    assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
    assert mat.get_editor_property('shading_model')==baiyin.foliage
    assert abs(mat.get_editor_property('opacity_mask_clip_value')-.36)<.001
    u.log(f'JC_LINTING_GROVE apply={int(apply)} mat={mat.get_name()} scales={scales.get_name()} fans={gold.get_name()}')


if __name__=='__main__':
    install('-jincilintingapply' in u.SystemLibrary.get_command_line().lower())
