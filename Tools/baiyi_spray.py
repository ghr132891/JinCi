"""Read or create the four east-pool cypresses' foliage material in UE."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
apply = '-jincibaiyiapply' in u.SystemLibrary.get_command_line().lower().split()
source = '/Game/Baiyin/M_BaiyinSpray'
target = '/Game/Baiyi/M_BaiyiSpray'
cover = 'Coverage of scale-bearing shoots'
shade = 'Blue-green shaded shoots and warm young scales'
sky = 'Soft sky fill under neighbouring branches'


def functions(asset):
    return {n.get_editor_property('description'): n for n in mel.get_material_expressions(asset)
            if isinstance(n, u.MaterialExpressionCustom)}


def textures(asset):
    return [n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(asset)
            if isinstance(n, u.MaterialExpressionTextureSample)]


old = u.load_asset(source)
assert old and textures(old) == ['/Game/Baiyin/T_BaiyinScales.T_BaiyinScales']
expected = {key: n.get_editor_property('code') for key, n in functions(old).items()}
assert '.093*distanceFade' in expected[cover] and 'mottling' in expected[shade]
# Preserve the actual alpha cutout close up. At small projected sizes,
# fill only the midrib, tapering to both edges before the last mip.
expected[cover] = """float t=saturate(1.-UV.y);
float wing=abs(UV.x-.5)+t*.106;
float feather=1.-smoothstep(.19,.52,wing);
float footprint=max(fwidth(UV.x),fwidth(UV.y));
float distanceFade=smoothstep(.038,.23,footprint);
return Opacity+distanceFade*(.143*feather-.033);
"""
# The source trunk leans along (.148, -.065). FBX reflects local Y.
# A broad, tapered core keeps the depth term stable across mesh LODs.
expected[shade] = """float t=saturate(1.-UV.y);
float crown=saturate((Stem.z-390.)/1160.);
float2 radial=Stem.xy-float2(.148,.065)*Stem.z;
float r=1./(420.-157.*crown);
float openSky=saturate(.22*crown+.93*dot(radial,radial)*r*r);
float gain=.32+1.34*Scales.g+.19*(Scales.b-.5);
float age=saturate((Scales.g-.44)*2.);
float3 shade=lerp(float3(.78,.875,.89),float3(1.095,1.06,.805),.57*t+.23*age+.20*openSky);
float3 leaf=Dye.rgb*shade*gain*lerp(.59,1.14,openSky);
float3 stem=float3(.122,.079,.038)*(.39+Scales.g+.36*Scales.b);
return saturate(lerp(leaf,stem,.88*Scales.r));
"""
expected[sky] = """return C.rgb*float3(.197,.238,.30)*(.74+.31*(1.-UV.y))*(1.-.67*Scales.r);
"""
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != old
nodes = functions(mat)
if fresh:
    # Replace the old world-space colour mottling input only. Wind still
    # samples the world field shared with the woody branch tips.
    node = nodes[shade]
    pins = list(node.get_editor_property('inputs'))
    names = [str(p.get_editor_property('input_name')) for p in pins]
    assert names == ['UV', 'P', 'Dye', 'Scales'], names
    pins[1].set_editor_property('input_name', 'Stem')
    node.set_editor_property('inputs', pins)
    local = mel.create_material_expression(mat, u.MaterialExpressionLocalPosition, -1760, 460)
    assert mel.connect_material_expressions(local, '', node, 'Stem')
    for key in (shade, cover, sky):
        nodes[key].set_editor_property('code', expected[key])
    assert lib.save_loaded_asset(mat, False)
assert {key: n.get_editor_property('code') for key, n in nodes.items()} == expected
assert mat.get_editor_property('two_sided') and mat.get_editor_property('blend_mode') == u.BlendMode.BLEND_MASKED
assert mat.get_editor_property('shading_model') == old.get_editor_property('shading_model')
assert abs(mat.get_editor_property('opacity_mask_clip_value')-.36)<.001 and textures(mat) == textures(old)
assert mel.get_num_material_expressions(mat) == mel.get_num_material_expressions(old)+1
assert any(isinstance(n, u.MaterialExpressionLocalPosition)
           for n in mel.get_inputs_for_material_expression(mat, nodes[shade]))
u.log(f'JC_BAIYI_ASSET fresh={int(fresh)} local=1 mask=1 wind=original material={mat.get_name()}')
