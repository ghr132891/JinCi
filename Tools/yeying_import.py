"""Create only missing north bank assets and verify the stored material graph."""
import sys
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import suibo_import as original
import surface_materials as g
import yeying_rays

apply='-jinciyeyingapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Xingying'
texture=folder+'/T_YeyingBank'
path=folder+'/M_YeyingWater'
code=yeying_rays.shader((root/'Source/JinCi/NorthBank.h').read_text())

if not g.al.does_asset_exist(texture):
    src=root/'Saved/Yeying/T_YeyingBank.png'
    assert apply and src.is_file()
    task=u.AssetImportTask()
    for key,value in dict(filename=str(src),destination_path=folder,automated=True,
                          replace_existing=False,save=False).items():
        task.set_editor_property(key,value)
    g.tools.import_asset_tasks([task])
    tex=task.get_objects()[0]
    tex.set_editor_property('srgb',False)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    for axis in ('address_x','address_y'):
        tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
    assert g.al.save_loaded_asset(tex,False)

atlas=u.load_asset(texture)
assert isinstance(atlas,u.Texture2D) and not atlas.get_editor_property('srgb')
assert atlas.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
assert (atlas.blueprint_get_size_x(),atlas.blueprint_get_size_y())==(2048,4096)
if not g.al.does_asset_exist(path):
    assert apply
    g.mat=g.al.duplicate_asset(original.name,path)
    assert g.mat and g.mat!=original.mat
    seed=original.one(g.mel.get_material_expressions(g.mat),u.MaterialExpressionCustom,original.code)
    _,pins=original.pins(g.mat)
    obj=g.node('TextureObject',-1670,-2410,texture=atlas,
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    bank=g.code('Reed fans and waterline pebbles',code,-1190,-2350,Bank=obj,**pins)
    g.wire(bank,seed,'Behind')
    assert g.al.save_loaded_asset(g.mat,False)

mat=u.load_asset(path)
assert mat and mat!=original.mat and not mat.get_editor_property('tangent_space_normal')
nodes=g.mel.get_material_expressions(mat)
seed=original.one(nodes,u.MaterialExpressionCustom,original.code)
bank=original.one(nodes,u.MaterialExpressionCustom,code)
light,pins=original.pins(mat)
links=g.mel.get_inputs_for_material_expression
assert seed in links(mat,light) and bank in links(mat,seed)
assert set(links(mat,seed))==(set(pins.values())-{pins['Behind']})|{bank}
objects=[n for n in nodes if isinstance(n,u.MaterialExpressionTextureObject)]
added=[n for n in objects if n.get_editor_property('texture')==atlas]
assert len(added)==1 and set(links(mat,bank))==set(pins.values())|set(added)
textures=[n.get_editor_property('texture') for n in objects]
assert sorted(t.get_path_name() for t in textures)==sorted(t.get_path_name() for t in original.textures+[atlas])
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert sorted(codes)==sorted(original.codes+[code])
u.log('JC_YEYING_ASSET groups=8 views=256 atlas=2048x4096')
