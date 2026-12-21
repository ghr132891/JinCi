"""Build a new bed once, always check the source and packed material."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g
from zemai_import import build
from nizong import contact,names
from gongying import reflection

path='/Game/Gongying/M_NizongBed'
assert u.load_asset('/Game/Gongying/M_GongyingBed')
if not g.al.does_asset_exist(path):
    assert '-jincinizongapply' in u.SystemLibrary.get_command_line().lower().split()
    layout=u.load_asset('/Game/Qianhen/T_Qianhen')
    assert layout
    build(layout,arch=True,tracks=True)
mat=u.load_asset(path)
assert mat and not mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
code='\n'.join(n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom))
assert contact in code and reflection in code
assert set(map(str,g.mel.get_vector_parameter_names(mat)))==set(names)|{'SiltWindow'}
assert 'Waterline' in set(map(str,g.mel.get_scalar_parameter_names(mat)))
samples=[n.get_editor_property('texture').get_name() for n in nodes if isinstance(n,u.MaterialExpressionTextureSample)]
assert sorted(samples)==sorted(['T_Silt_C','T_Silt_C','T_Silt_N','T_Court','T_Spring_N','T_Qianhen'])
for slot in ('NORMAL','BASE_COLOR','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+slot))
u.log('JC_NIZONG_ASSET stamps=6 samples=6')
