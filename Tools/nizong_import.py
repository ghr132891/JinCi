"""Build a new bed once, always check the source and packed material."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g
from zemai_import import build
from nizong import contact,names
from gongying import reflection

flags=set(u.SystemLibrary.get_command_line().lower().split())
pools=bool(flags & {'-jincichihenapply','-jincichihencheck'})
stair=bool(flags & {'-jincijieyiapply','-jincijieyicheck'})
if stair:
    assert not pools and u.load_asset('/Game/Gongying/M_ChihenBed')
    pools=True
edition='Jieyi' if stair else 'Chihen' if pools else 'Nizong'
path=f'/Game/Gongying/M_{edition}Bed'
if pools:
    assert u.load_asset('/Game/Gongying/M_NizongBed')
assert u.load_asset('/Game/Gongying/M_GongyingBed')
if not g.al.does_asset_exist(path):
    assert f'-jinci{edition.lower()}apply' in flags
    layout=u.load_asset('/Game/Qianhen/T_Qianhen')
    assert layout
    build(layout,arch=True,tracks=True,pools=pools,stair=stair)
mat=u.load_asset(path)
assert mat and not mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
code='\n'.join(n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom))
if pools:
    from chihen import bank,glint
    if stair:
        import jieyi
        assert code.count(jieyi.bank)==1 and code.count(jieyi.glint)==1
        code=code.replace(jieyi.glint,'')
    assert bank in code and glint in code and code.replace(glint,'').count(reflection)==1
else:
    assert reflection in code
assert contact in code
assert set(map(str,g.mel.get_vector_parameter_names(mat)))==set(names)|{'SiltWindow'}
assert 'Waterline' in set(map(str,g.mel.get_scalar_parameter_names(mat)))
samples=[n.get_editor_property('texture').get_name() for n in nodes if isinstance(n,u.MaterialExpressionTextureSample)]
assert sorted(samples)==sorted(['T_Silt_C','T_Silt_C','T_Silt_N','T_Court','T_Spring_N','T_Qianhen'])
for slot in ('NORMAL','BASE_COLOR','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+slot))
u.log(f'JC_{edition.upper()}_ASSET stamps=6 samples=6')
