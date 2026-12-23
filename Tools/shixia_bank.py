"""Verify or generate the east long-pool limestone coping material."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
source = '/Game/Xili/M_XiliBank'
target = '/Game/Shixia/M_ShixiaBank'
apply = '-jincishixiaapply' in u.SystemLibrary.get_command_line().lower().split()
wear = 'Waterline, chipped edges and hairline moss'
base = 'Slate and water-darkened edges'
rough = 'Wetted stone'


def nodes(mat):
    return {n.get_editor_property('description'): n for n in mel.get_material_expressions(mat)
            if isinstance(n, u.MaterialExpressionCustom)}


def textures(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, u.MaterialExpressionTextureSample))


old = u.load_asset(source)
assert old and len(textures(old)) == 3
expected = {k: v.get_editor_property('code') for k, v in nodes(old).items()}
assert 'U.x' in expected[wear] and 'W.z' in expected[base] and 'W.x' in expected[rough]
# U.x is setback from the bevel, U.y is the stable per-block seed.
expected[wear] = """float z=P.z-3603.2;
float pits=(.55-C.r)*1.12+(.55-A.g)*1.36;
float fleck=sin(.13*P.x+.083*P.y+U.y*5.3);
float seam=1.-smoothstep(.12,1.18+1.35*U.y,U.x);
float damp=1.-smoothstep(1.5,12.8,z-7.7*pits-1.85*fleck);
float pocket=1.-smoothstep(.5,6.8+3.6*U.y,U.x);
float patina=smoothstep(.08,.69,pits+.18*fleck+.36*U.y);
float wick=pocket*patina*smoothstep(.23,.71,U.y);
float dry=1.-max(damp,.69*wick);
float moss=saturate((.83*damp+.91*wick)*patina);
return float4(dry,seam,moss,U.y);
"""
expected[base] = """float3 col=G.rgb*float3(.313,.329,.319)*(.75+.48*W.w+.58*(F.g-.53));
col*=lerp(.52,1.,W.x)*(1.-.38*W.y);
col*=lerp(float3(.91,.98,1.04),float3(1.06,1.,.89),W.w);
return lerp(col,col*float3(.46,.78,.29),.94*W.z);
"""
expected[rough] = 'return saturate(.39+.39*W.x+.12*W.y+.15*W.z);'
fresh = not lib.does_asset_exist(target)
assert not fresh or apply
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != old
graph = nodes(mat)
if fresh:
    for key in (wear, base, rough):
        graph[key].set_editor_property('code', expected[key])
    assert lib.save_loaded_asset(mat, False)
assert {k: v.get_editor_property('code') for k, v in graph.items()} == expected
assert len(mel.get_material_expressions(mat)) == len(mel.get_material_expressions(old))
assert textures(mat) == textures(old)
assert mel.get_material_property_input_node(mat, u.MaterialProperty.MP_ROUGHNESS) == graph[rough]
u.log(f'JC_SHIXIA_ASSET fresh={int(fresh)} textures=3 material={mat.get_name()}')
