"""Independent long-pool water. Reuse the nine-pool reflection graph and its atlases."""
import unreal as u

flags = u.SystemLibrary.get_command_line().lower().split()
apply = '-jincichiwenapply' in flags
rebuild = '-jincichiwenrebuild' in flags
assert not rebuild or apply
lib = u.EditorAssetLibrary
mel = u.MaterialEditingLibrary
source = '/Game/Qiuying/M_QiuyingWater'
target = '/Game/Chiwen/M_ChiwenWater'
slope = 'Surface slope with quiet margins and scattering at stems'
rough = 'Quiet edges'
gleam = 'Sheltered highlights near the floating leaves'
reflection = 'Soft meniscus, wet stems and grazing light'

# Two wind directions in the horizontal plane. A reflected packet runs
# away from the nearest coping, damped near lilies and the planted ends.
waves = """
float2 windDir=float2(.857,.515);
float2 crossDir=float2(-.406,.914);
float2 runCm=float2(dot(q,windDir),dot(q,crossDir));
float2 stepX=ddx(runCm),stepY=ddy(runCm);
float2 reach=abs(stepX)+abs(stepY);
float2 resolved=1.-smoothstep(float2(4.,2.),float2(24.,14.),reach);
float2 windPhase=runCm*float2(.111,.186)-Sec*float2(3.17,4.08);
float2 curve=sin(runCm.yx*float2(.041,.033)+Sec*float2(-.84,.92)+A.yx*1.45);
// The shorter trains bend across the longer waves rather than
// forming a repeating grid in a broadside view.
windPhase+=curve*float2(1.73,1.95)+B.xy*1.6+A.yx*1.8;
windPhase+=.91*sin(windPhase.yx*.54+curve);
float2 packet=resolved*sin(windPhase)*(.76+.24*curve.yx);
float marginCm=max(0.,D.x);
float lilyShelter=(1.-.69*max(D.z,D.w))*smoothstep(.5,37.,D.y);
float exposure=smoothstep(1.,68.,marginCm);
normalSlope+=lilyShelter*(.36+.64*exposure)*(.016*packet.x*windDir+.012*packet.y*crossDir);
// Evaluate both edges in corners. The nearest edge alone would cut
// the reflected highlights on a diagonal across the end stones.
float2 echo=sin(.232*edgeDist-4.02*Sec+curve+1.26*A.xy);
float2 rimFade=(1.-smoothstep(8.,122.,edgeDist))*(1.-smoothstep(3.,13.,pixel));
normalSlope+=inward*(lilyShelter*.011*echo*rimFade);
"""
roughness = """
float distanceFade=smoothstep(1.2,11.,Wave.w);
float breaking=smoothstep(.015,.066,length(Wave.xy));
return .276+.056*distanceFade+.035*breaking+.041*(1.-smoothstep(0.,64.,D.x))+.082*max(D.z,D.w);
"""
specular = """
return .010+.012*smoothstep(-1.,18.,D.y)*(.79+.21*smoothstep(.4,33.,D.x));
"""


def expressions(mat):
    nodes = mel.get_material_expressions(mat)
    tagged = {}
    for node in nodes:
        if isinstance(node, u.MaterialExpressionCustom):
            name = node.get_editor_property('description')
            if name in (slope, rough, gleam, reflection):
                assert name not in tagged
                tagged[name] = node
    assert len(tagged) == 4, list(tagged)
    return tagged


original = u.load_asset(source)
assert original and not original.get_editor_property('tangent_space_normal')
master = expressions(original)
prior = master[slope].get_editor_property('code')
anchor = 'return float4(normalize(float3(normalSlope,1.)),pixel);'
assert prior.count(anchor) == 1 and 'padNormal' in prior and 'windDir' not in prior
old_light = master[reflection].get_editor_property('code')
factor = 'float fres=.041+.154*v+.64*pow(v,4.);'
assert old_light.count(factor) == 1 and 'float2 edgeDist=' in prior
# Keep a little diffuse sky scatter. At low angles use a fifth-power
# rolloff so that the submerged pebbles are still visible at mid distance.
light = old_light.replace(factor, 'float fres=.029+.082*v+.786*pow(v,5.);')
expected = {slope: prior.replace(anchor, waves+anchor), rough: roughness,
            gleam: specular, reflection: light}
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != original
nodes = expressions(mat)
if fresh or rebuild:
    for tag, code in expected.items():
        nodes[tag].set_editor_property('code', code)
    assert lib.save_loaded_asset(mat, False)
assert all(nodes[k].get_editor_property('code') == code for k, code in expected.items())
assert master[slope].get_editor_property('code') == prior
assert mel.get_material_property_input_node(mat, u.MaterialProperty.MP_ROUGHNESS) == nodes[rough]
assert mel.get_material_property_input_node(mat, u.MaterialProperty.MP_SPECULAR) == nodes[gleam]
assert 'RangeProfile' in map(str, mel.get_texture_parameter_names(mat))
assert 'PoolBox' in map(str, mel.get_vector_parameter_names(mat))
assert 'Reeds' in map(str, mel.get_scalar_parameter_names(mat))


def textures(asset):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(asset)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


refs = textures(mat)
assert refs == textures(original) and any('T_QiuyingTrees' in name for name in refs)
assert len(mel.get_material_expressions(mat)) == len(mel.get_material_expressions(original))
u.log(f'JC_CHIWEN_ASSET material={mat.get_name()} fresh={int(fresh)} images={len(refs)} changes={len(nodes)}')
