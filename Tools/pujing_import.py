"""Create missing south pool assets once, then verify them in a fresh editor."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import lianxi_import as source
import surface_materials as g
from pujing_rays import shader

folder='/Game/Pujing'
texture=folder+'/T_PujingBank'
path=folder+'/M_PujingWater'
apply='-jincipujingapply' in u.SystemLibrary.get_command_line().lower().split()
fans=source.source.rushes
code=shader(fans)
expected=source.codes(source.mat)
expected[expected.index(fans)]=code
links=g.mel.get_inputs_for_material_expression


def reflection(material,body):
    node,=[n for n in source.custom(material) if n.get_editor_property('code')==body]
    return node


if not g.al.does_asset_exist(texture):
    src=root/'Saved/Pujing/T_PujingBank.png'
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
assert (atlas.blueprint_get_size_x(),atlas.blueprint_get_size_y())==(4096,4096)
if not g.al.does_asset_exist(path):
    assert apply
    g.mat=g.al.duplicate_asset(source.path,path)
    assert g.mat and g.mat!=source.mat
    n=reflection(g.mat,fans)
    pins=list(n.get_editor_property('inputs'))
    bank=u.CustomInput()
    bank.set_editor_property('input_name','Bank')
    n.set_editor_property('inputs',pins+[bank])
    n.set_editor_property('code',code)
    n.set_editor_property('description','Measured southern reed reflections')
    obj=g.node('TextureObject',-1340,-1780,texture=atlas,
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    g.wire(obj,n,'Bank')
    assert len(links(g.mat,n))==8
    assert g.al.save_loaded_asset(g.mat,False)

mat=u.load_asset(path)
assert mat and mat!=source.mat and sorted(source.codes(mat))==sorted(expected)
n=reflection(mat,code)
inputs=links(mat,n)
assert len(inputs)==8
assert [str(p.get_editor_property('input_name')) for p in n.get_editor_property('inputs')]==[
    'P','R','Wave','Box','Sec','Behind','Plants','Bank']
assert any(isinstance(t,u.MaterialExpressionTextureObject) and t.get_editor_property('texture')==atlas for t in inputs)
assert any(n in links(mat,other) for other in source.custom(mat))
for method in (g.mel.get_texture_parameter_names,g.mel.get_vector_parameter_names,g.mel.get_scalar_parameter_names):
    assert set(map(str,method(mat)))==set(map(str,method(source.mat)))
for prop in ('BASE_COLOR','NORMAL','SPECULAR','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
u.log('JC_PUJING_ASSET banks=3 views=120 pins=8')
