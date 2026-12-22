"""Build only the missing court material, preserving Taigen's root mask."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
apply = '-jincishiluapply' in u.SystemLibrary.get_command_line().lower().split()
source = '/Game/Taigen/M_QingjieCourt'
target = '/Game/Shilu/M_ShiluCourt'


def expressions(mat):
    return {n.get_editor_property('description'): n for n in mel.get_material_expressions(mat)
            if isinstance(n, u.MaterialExpressionCustom)}


def textures(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, u.MaterialExpressionTextureSample) and n.get_editor_property('texture'))


old = u.load_asset(source)
assert old and old.get_editor_property('used_with_instanced_static_meshes')
nodes = expressions(old)
# Retain the stagger and average size. Give chips on opposite edges different outlines.
edits = {
    'Staggered courtyard flags': [('float2(.45,-.35)*(C.r-.53)', 'float2(1.27,-.96)*(C.r-.53)')],
    'Joint, damp, contact and shelter': [('smoothstep(.2,1.6+min(1.,footprint*.23),Flag.x)',
                                          'smoothstep(.18,1.56+min(1.,footprint*.23),Flag.x-.94*(.52-C.r))')],
    'Porous edges': [('.41+.49*R-.29*W.y+.15*W.x,.31,.96',
                      '.525+.365*R-.16*W.y+.16*W.x+.045*W.z,.48,.96')],
    'Hammered grain': [('(.57-.20*W.y)', '(.69-.15*W.y+.31*W.x)')],
}
expected = {key: node.get_editor_property('code') for key, node in nodes.items()}
for key, pairs in edits.items():
    for find, replacement in pairs:
        assert expected[key].count(find) == 1, (key, expected[key])
        expected[key] = expected[key].replace(find, replacement)
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != old
changed = expressions(mat)
if fresh:
    for key in edits:
        changed[key].set_editor_property('code', expected[key])
    assert lib.save_loaded_asset(mat, False)
assert {key: node.get_editor_property('code') for key, node in changed.items()} == expected
assert mat.get_editor_property('used_with_instanced_static_meshes')
assert textures(old) == textures(mat) and len(textures(mat)) == 4
assert sum('/Taigen/T_TaigenGround.' in t for t in textures(mat)) == 1
assert mel.get_num_material_expressions(old) == mel.get_num_material_expressions(mat)
u.log(f'JC_SHILU_ASSET fresh={int(fresh)} textures=4 edits={len(edits)} material={mat.get_name()}')
