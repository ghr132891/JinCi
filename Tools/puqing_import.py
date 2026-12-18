"""Build a separate material on explicit request. A normal run only checks it."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import pujing_import as source
import surface_materials as g
from puqing_water import reflection,revise

path=source.folder+'/M_PuqingWater'
apply='-jincipuqingapply' in u.SystemLibrary.get_command_line().lower().split()
custom=source.source.custom
codes=source.source.codes
expected=revise(codes(source.mat),source.code)
if not g.al.does_asset_exist(path):
    assert apply,path
    copy=g.al.duplicate_asset(source.path,path)
    assert copy and copy!=source.mat
    for n,body in zip(custom(copy),revise(codes(copy),source.code)):
        if n.get_editor_property('code')!=body:
            n.set_editor_property('code',body)
    assert sorted(codes(copy))==sorted(expected)
    assert g.al.save_loaded_asset(copy,False)

mat=u.load_asset(path)
assert mat and mat!=source.mat and sorted(codes(mat))==sorted(expected)
bank=source.reflection(mat,reflection(source.code))
inputs=source.links(mat,bank)
assert len(inputs)==8 and any(isinstance(n,u.MaterialExpressionTextureObject)
                              and n.get_editor_property('texture')==source.atlas for n in inputs)
assert any(bank in source.links(mat,other) for other in custom(mat))
for method in (g.mel.get_texture_parameter_names,g.mel.get_vector_parameter_names,g.mel.get_scalar_parameter_names):
    assert set(map(str,method(mat)))==set(map(str,method(source.mat)))
for prop in ('BASE_COLOR','NORMAL','SPECULAR','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
u.log('JC_PUQING_ASSET shared_atlas=1 banks=3 views=120 pins=8')
