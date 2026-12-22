"""Read or build the long-pool material with per-pond lily transforms."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
apply = '-jincilianquapply' in u.SystemLibrary.get_command_line().lower().split()
source = '/Game/Chiwen/M_ChiwenWater'
target = '/Game/Lianqu/M_LianquWater'
original = u.load_asset(source)
assert original and not original.get_editor_property('tangent_space_normal')
fresh = not lib.does_asset_exist(target)
assert not fresh or apply
title = 'Nearest flower offset and scaled axis'


def frame(asset):
    nodes = [n for n in mel.get_material_expressions(asset) if isinstance(n, u.MaterialExpressionCustom)
             and n.get_editor_property('description') == title]
    assert len(nodes) == 1
    return nodes[0]


def textures(asset):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(asset)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


# The midpoint boundaries are outside the 108 cm reflection radius
# on both sides. Nothing downstream needs an extra contact query.
code = """float2 q=P.xy-Box.xy;
float4 a=float4(Raft0,Spin0), b=float4(Raft1,Spin1), c=float4(Raft2,Spin2);
float4 d=float4(Raft3,Spin3), e=float4(Raft4,Spin4);
float2 t=2.*q;
float4 west=t.x<a.x+b.x ? a : b;
float4 east=t.x<d.x+e.x ? d : e;
float4 chosen=t.x<b.x+c.x ? west : (t.x<c.x+d.x ? c : east);
return float4(q-chosen.xy,chosen.zw);
"""
assert '85.' in frame(original).get_editor_property('code')
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != original
node = frame(mat)
pins = [f'{prefix}{i}' for i in range(5) for prefix in ('Raft', 'Spin')]
if fresh:
    inputs = list(node.get_editor_property('inputs'))
    assert [str(v.get_editor_property('input_name')) for v in inputs] == ['P', 'Box']
    for pin in pins:
        item = u.CustomInput()
        item.set_editor_property('input_name', pin)
        inputs.append(item)
    node.set_editor_property('inputs', inputs)
    for i in range(5):
        v = mel.create_material_expression(mat, u.MaterialExpressionVectorParameter, -4140, 1200+225*i)
        v.set_editor_property('parameter_name', 'Lianqu'+str(i))
        v.set_editor_property('default_value', u.LinearColor(410.*(i-2), 0., 1., 0.))
        assert mel.connect_material_expressions(v, '', node, f'Raft{i}')
        assert mel.connect_material_expressions(v, 'A', node, f'Spin{i}')
    node.set_editor_property('code', code)
    assert lib.save_loaded_asset(mat, False)
assert node.get_editor_property('code') == code
assert [str(v.get_editor_property('input_name')) for v in node.get_editor_property('inputs')] == ['P','Box']+pins
assert {f'Lianqu{i}' for i in range(5)} | {'PoolBox'} <= set(map(str, mel.get_vector_parameter_names(mat)))
assert textures(original) == textures(mat) and len(textures(mat)) == 9
assert len(mel.get_material_expressions(mat)) == len(mel.get_material_expressions(original))+5
assert 'RangeProfile' in map(str, mel.get_texture_parameter_names(mat))
u.log(f'JC_LIANQU_ASSET fresh={int(fresh)} vectors=5 textures=9 material={mat.get_name()}')
