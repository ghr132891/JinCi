"""Create the matched pad/water pair once. Default mode verifies saved graphs."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import lianpan_import as pool
import yeju_import as grass
import surface_materials as g
import lianyao_wave as wave

apply='-jincilianyaoapply' in u.SystemLibrary.get_command_line().lower().split()
links=g.mel.get_inputs_for_material_expression


def clock(mat):
    time,=[n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionTime)]
    return time


def pair(original,path,marker,change,add_time):
    codes=pool.source.codes
    expected=codes(original)
    old,=[body for body in expected if marker in body]
    new=change(old)
    expected[expected.index(old)]=new
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.mat=g.al.duplicate_asset(original.get_path_name().split('.')[0],path)
        assert g.mat and g.mat!=original
        n,=[n for n in pool.source.custom(g.mat) if n.get_editor_property('code')==old]
        n.set_editor_property('code',new)
        if add_time:
            pin=u.CustomInput()
            pin.set_editor_property('input_name','PadClock')
            n.set_editor_property('inputs',list(n.get_editor_property('inputs'))+[pin])
            g.wire(clock(g.mat),n,'PadClock')
        assert g.al.save_loaded_asset(g.mat,False)
    mat=u.load_asset(path)
    assert mat and mat!=original and sorted(codes(mat))==sorted(expected)
    n,=[n for n in pool.source.custom(mat) if n.get_editor_property('code')==new]
    assert clock(mat) in links(mat,n)
    assert len(links(mat,n))==len(n.get_editor_property('inputs'))
    for method in (g.mel.get_texture_parameter_names,g.mel.get_vector_parameter_names,g.mel.get_scalar_parameter_names):
        assert set(map(str,method(original)))==set(map(str,method(mat)))
    for prop in ('BASE_COLOR','NORMAL','ROUGHNESS','EMISSIVE_COLOR','WORLD_POSITION_OFFSET'):
        field=getattr(u.MaterialProperty,'MP_'+prop)
        get=g.mel.get_material_property_input_node
        assert bool(get(mat,field))==bool(get(original,field))
    return mat


leaf=pair(grass.mat,'/Game/Pujing/M_LianyaoLeaf','float ripple=.146',lambda s:wave.LEAF+s,False)
water=pair(pool.mat,'/Game/Pujing/M_LianyaoWater','float dist=length(offsetToHub);',wave.water,True)
assert leaf.get_editor_property('two_sided')
assert grass.breeze(leaf)==g.mel.get_material_property_input_node(leaf,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
u.log('JC_LIANYAO_ASSET paired=1 groups=6 pads=42')
