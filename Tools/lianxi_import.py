"""Create once with -JinCiLianxiApply. Default mode verifies the saved asset."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import quanyi_import as source
import surface_materials as g
from lianxi_water import revise

path='/Game/Lianxi/M_LianxiWater'
apply='-jincilianxiapply' in u.SystemLibrary.get_command_line().lower().split()


def custom(mat):
    return [n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionCustom)]


def codes(mat):
    return [n.get_editor_property('code') for n in custom(mat)]


expected=revise(codes(source.mat))
if not g.al.does_asset_exist(path):
    assert apply,path
    copy=g.al.duplicate_asset(source.path,path)
    assert copy and copy!=source.mat
    for n,code in zip(custom(copy),revise(codes(copy))):
        if n.get_editor_property('code')!=code:
            n.set_editor_property('code',code)
    assert sorted(codes(copy))==sorted(expected)
    assert g.al.save_loaded_asset(copy,False)

mat=u.load_asset(path)
assert mat and mat!=source.mat and sorted(codes(mat))==sorted(expected)
assert not mat.get_editor_property('tangent_space_normal')
assert not mat.get_editor_property('two_sided')
for method in (g.mel.get_texture_parameter_names,g.mel.get_vector_parameter_names,g.mel.get_scalar_parameter_names):
    assert set(map(str,method(mat)))==set(map(str,method(source.mat)))
for prop in ('BASE_COLOR','NORMAL','SPECULAR','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
u.log('JC_LIANXI_ASSET leaves=4 stems=2 reflection=1')
