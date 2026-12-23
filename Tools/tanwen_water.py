"""Build or verify contact shading for the planted end of both east pools."""
from pathlib import Path
import re
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
apply = '-jincitanwenapply' in u.SystemLibrary.get_command_line().lower().split()
source = '/Game/Hanan/M_HananWater'
target = '/Game/Tanwen/M_TanwenWater'
contact = 'Five lily groups, corners and the reed beds'
slope = 'Surface slope with quiet margins and scattering at stems'
rough = 'Quiet edges'
spec = 'Sheltered highlights near the floating leaves'


def selected(mat):
    result = {node.get_editor_property('description'): node for node in mel.get_material_expressions(mat)
              if isinstance(node, u.MaterialExpressionCustom) and node.get_editor_property('description')
              in (contact, slope, rough, spec)}
    assert len(result) == 4, list(result)
    return result


def textures(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
cpp = (root/'Source/JinCi/GardenLife.cpp').read_text(encoding='utf-8')
layout = cpp.split('void PondEnd(double Sign)', 1)[1].split('for (const auto& Site:Sites)', 1)[0]
sites = [tuple(map(int,item)) for item in re.findall(r'\{(\d+),(\d+),(\d+)\}', layout)]
assert len(sites) == 8 and all(709 < y < 1511 and 0 < x < 100 for y,x,h in sites)
# Both banks have the same signed local Y. The actual pool centre and
# half-width come from PoolBox. Start distances at the inner stone face.
field = """
float toeCm=Box.z-21.5-q.x;
if(toeCm<180.)
{
    float footprint=1.;
    float2 shorePt=float2(toeCm,q.y);
    float2 gapCm;
"""
for y,x,h in sites:
    field += f"""
    gapCm=(shorePt-float2({x}.,{y-1110}.))/float2({49+.42*h:.2f},{43+.48*h:.2f});
    footprint=min(footprint,dot(gapCm,gapCm));
"""
field += """
    reed=max(reed,1.-smoothstep(.075,1.,footprint));
}
"""
# The world-space gradient of the shared reed mask supplies the normal
# direction. Derivatives are outside the branch and fade at grazing angles.
wave = """
float2 rootChange=float2(ddx(D.z),ddy(D.z));
float2 rootGrad=float2(dv.y*rootChange.x-du.y*rootChange.y,du.x*rootChange.y-dv.x*rootChange.x);
rootGrad*=sign(det)/max(.0001,abs(det));
float endBand=smoothstep(Box.z-185.,Box.z-145.,q.x);
float fine=1.-smoothstep(2.,10.,pixel);
float wisp=sin(11.*D.z+3.27*Sec+.032*q.y+1.3*A.x);
float eddy=(.24+.76*wisp)*endBand*fine*lilyShelter;
normalSlope+=rootGrad*(.82*eddy/max(1.,17.*length(rootGrad)));
"""
original = u.load_asset(source)
assert original and not original.get_editor_property('tangent_space_normal')
expected = {k:n.get_editor_property('code') for k,n in selected(original).items()}


def insert(key, anchor, prefix):
    assert expected[key].count(anchor) == 1, (key,expected[key][-200:])
    expected[key] = expected[key].replace(anchor,prefix+anchor)


insert(contact,'return float4(bank,lily,Vegetation*reed,Vegetation*pad);',field)
insert(slope,'return float4(normalize(float3(normalSlope,1.)),pixel);',wave)
assert 'D.z' in expected[rough] and 'D.y' in expected[spec]
expected[rough] = expected[rough].replace('return .276+', 'return .276+.092*D.z+')
expected[spec] = expected[spec].replace('return .010+', 'return (1.-.36*D.z)*(.010+').rstrip()
assert '(.010+' in expected[spec] and '.092*D.z' in expected[rough]
expected[spec] = expected[spec].removesuffix(';')+');'
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != original
nodes = selected(mat)
if fresh:
    for key,code in expected.items():
        nodes[key].set_editor_property('code',code)
    assert lib.save_loaded_asset(mat,False)
assert all(nodes[k].get_editor_property('code') == value for k,value in expected.items())
assert len(mel.get_material_expressions(mat)) == len(mel.get_material_expressions(original))
assert textures(mat) == textures(original) and len(textures(mat)) == 9
assert {f'Lianqu{i}' for i in range(5)} | {'PoolBox'} <= set(map(str,mel.get_vector_parameter_names(mat)))
assert 'RangeProfile' in map(str,mel.get_texture_parameter_names(mat))
assert not mat.get_editor_property('tangent_space_normal')
u.log(f'JC_TANWEN_ASSET fresh={int(fresh)} nodes=4 beds={len(sites)} textures=9 material={mat.get_name()}')
