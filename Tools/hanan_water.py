"""Create or verify the east-pool variant of the existing lily material."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
apply = '-jincihananapply' in u.SystemLibrary.get_command_line().lower().split()
source = '/Game/Lianqu/M_LianquWater'
target = '/Game/Hanan/M_HananWater'
bed = 'Mineral shallows, deep green and light through ripples'
glint = 'Soft meniscus, wet stems and grazing light'
ray = 'Oblique reflected ray'


def selected(mat):
    return {node.get_editor_property('description'): node for node in mel.get_material_expressions(mat)
            if isinstance(node, u.MaterialExpressionCustom) and node.get_editor_property('description')
            in (bed, glint, ray)}


def textures(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


def replace(text, anchor, value):
    assert text.count(anchor) == 1, anchor
    return text.replace(anchor, value)


old = u.load_asset(source)
assert old and not old.get_editor_property('tangent_space_normal')
expected = {key: node.get_editor_property('code') for key, node in selected(old).items()}
# Preserve the existing sediment, heightfield refraction, ray intersections,
# leaves and wind. Vary the submerged shelf along both edges in world cm.
expected[bed] = replace(expected[bed], 'float shallow=1.-smoothstep(50.,347.,D.x+67.*low-43.*grain);', """
float2 rel=P.xy-Box.xy;
float2 sideCm=Box.zw-21.5-abs(rel);
float2 profile=sin(.021*rel.yx+2.3*low)+.43*sin(.063*rel.yx+.77*grain);
float2 shoal=sideCm*(1.+.22*profile);
float reachCm=min(shoal.x,shoal.y);
float shallow=1.-smoothstep(24.,294.,reachCm+49.*low-31.*grain);
""")
expected[bed] = replace(expected[bed], '28.,177.,D.x+28.*low', '18.,156.,reachCm+27.*low')
expected[bed] = replace(expected[bed], '4.,200.,D.x', '4.,181.,reachCm')
expected[bed] = replace(expected[bed], 'return water*max', """
// Occlusion under the projecting coping. Use the tightest visibility
// at corners and soften the penumbra by the projected pixel footprint.
float spread=min(Wave.w,15.);
float2 lipCm=float2(22.,31.)+6.*profile+10.*grain;
float2 skyView=smoothstep(2.-spread,lipCm+spread,sideCm);
float cover=1.-min(skyView.x,skyView.y);
float shelf=smoothstep(3.,34.,D.x)*(1.-smoothstep(41.,123.,reachCm));
float gleam=saturate(.52+.27*low+.29*gravel+1.8*Wave.x);
water*=lerp(float3(.79,.96,1.03),float3(1.06,1.04,.91),shallow);
water*=lerp(float3(1.,1.,1.),float3(.34,.55,.59),cover);
bed+=shelf*(.26*gleam-.04)*ndv;
return water*max""")
expected[glint] = replace(expected[glint], 'float fres=.029+.082*v+.786*pow(v,5.);', """
float fres=.031+.096*v+.665*pow(v,4.);
float bankOpen=smoothstep(0.,24.+min(20.,Wave.w),D.x);
fres*=.53+.47*bankOpen;
""")
expected[glint] = replace(expected[glint], 'float3 reflected=Image.rgb;', """
// Keep the dark tree and roof silhouettes against the brighter sky.
float3 reflected=Image.rgb*lerp(float3(.89,.97,1.03),float3(.64,.84,.93),v*v);
""")
expected[ray] = replace(expected[ray], '1.-.74*taper', '1.-.55*taper')
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != old
nodes = selected(mat)
if fresh:
    for key, code in expected.items():
        nodes[key].set_editor_property('code', code)
    assert lib.save_loaded_asset(mat, False)
assert all(nodes[k].get_editor_property('code') == value for k, value in expected.items())
assert len(mel.get_material_expressions(mat)) == len(mel.get_material_expressions(old))
assert textures(mat) == textures(old) and len(textures(mat)) == 9
assert {f'Lianqu{i}' for i in range(5)} | {'PoolBox'} <= set(map(str, mel.get_vector_parameter_names(mat)))
assert 'RangeProfile' in map(str, mel.get_texture_parameter_names(mat))
assert not mat.get_editor_property('tangent_space_normal')
u.log(f'JC_HANAN_ASSET fresh={int(fresh)} nodes=3 textures=9 material={mat.get_name()}')
