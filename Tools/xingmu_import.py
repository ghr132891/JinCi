"""Rebuild the north court foliage array from the two clamped source masks."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import linting_grove as canopy
import surface_materials as g

apply='-jincixingmuapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Xingmu'
sources=[canopy.fans(False),canopy.baiyin.scales(False)]
for src in sources:
    assert (src.blueprint_get_size_x(),src.blueprint_get_size_y())==(1024,1024)
# UTexture2DArray defaults to NoMipmaps when populated from sources.
# Both species must use the original filtering for distant leaves and shadows.
mips=sources[0].get_editor_property('mip_gen_settings')
assert mips==sources[1].get_editor_property('mip_gen_settings')
assert 'NO_MIPMAPS' not in str(mips).upper()
label='T_XingmuLayers'
if not g.al.does_asset_exist(folder+'/'+label):
    assert apply
    array=g.tools.create_asset(label,folder,u.Texture2DArray,u.Texture2DArrayFactory())
    assert array
    array.set_editor_property('source_textures',sources)
    array.set_editor_property('mip_gen_settings',mips)
    array.set_editor_property('srgb',False)
    array.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    for axis in ('address_x','address_y','address_z'):
        array.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
    assert g.al.save_loaded_asset(array,False)
array=g.al.load_asset(folder+'/'+label)
assert isinstance(array,u.Texture2DArray)
assert list(array.get_editor_property('source_textures'))==sources
if apply and array.get_editor_property('mip_gen_settings')!=mips:
    array.set_editor_property('mip_gen_settings',mips)
    assert g.al.save_loaded_asset(array,False)
assert array.get_editor_property('mip_gen_settings')==mips
assert not array.get_editor_property('srgb')
assert array.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
assert all(array.get_editor_property(a)==u.TextureAddress.TA_CLAMP for a in ('address_x','address_y','address_z'))

name='M_XingmuGrove'
if not g.al.does_asset_exist(folder+'/'+name):
    assert apply
    g.mat=g.tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    canopy.crown(sources[1],sources[0],layers=array)
    assert g.al.save_loaded_asset(g.mat,False)
mat=g.al.load_asset(folder+'/'+name)
assert mat and mat.get_editor_property('two_sided')
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
assert mat.get_editor_property('shading_model')==canopy.baiyin.foliage
assert abs(mat.get_editor_property('opacity_mask_clip_value')-.36)<.001
nodes=g.mel.get_material_expressions(mat)
assert [n.get_editor_property('texture') for n in nodes if isinstance(n,u.MaterialExpressionTextureObject)]==[array]
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
base=g.al.load_asset('/Game/Linting/M_LintingGrove')
old=[n.get_editor_property('code') for n in g.mel.get_material_expressions(base) if isinstance(n,u.MaterialExpressionCustom)]
assert len(codes)==len(old) and len(set(codes)&set(old))==len(old)-1
assert sum('Texture2DArraySample(' in c for c in codes)==1
u.log('JC_XINGMU_ASSET layers=2 masks=1024x1024 clip=0.36 mips='+str(mips))
