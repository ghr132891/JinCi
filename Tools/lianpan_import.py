"""Build only the missing south pad material and verify it after reload."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import puqing_import as source
import surface_materials as g
from lianpan_water import revise

path='/Game/Pujing/M_LianpanWater'
apply='-jincilianpanapply' in u.SystemLibrary.get_command_line().lower().split()
header=(root/'Source/JinCi/SouthPads.h').read_text()
expected=revise(source.codes(source.mat),header)
if not g.al.does_asset_exist(path):
    assert apply,path
    copy=g.al.duplicate_asset(source.path,path)
    assert copy and copy!=source.mat
    for n,body in zip(source.custom(copy),revise(source.codes(copy),header)):
        if n.get_editor_property('code')!=body:
            n.set_editor_property('code',body)
    assert sorted(source.codes(copy))==sorted(expected)
    assert g.al.save_loaded_asset(copy,False)

mat=u.load_asset(path)
assert mat and mat!=source.mat and sorted(source.codes(mat))==sorted(expected)
bank=source.source.reflection(mat,source.bank.get_editor_property('code'))
inputs=g.mel.get_inputs_for_material_expression(mat,bank)
assert len(inputs)==8 and any(isinstance(n,u.MaterialExpressionTextureObject)
                              and n.get_editor_property('texture')==source.source.atlas for n in inputs)
for method in (g.mel.get_texture_parameter_names,g.mel.get_vector_parameter_names,g.mel.get_scalar_parameter_names):
    assert set(map(str,method(mat)))==set(map(str,method(source.mat)))
for prop in ('BASE_COLOR','NORMAL','SPECULAR','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
u.log('JC_LIANPAN_ASSET groups=6 pads=42 shared_atlas=1')
