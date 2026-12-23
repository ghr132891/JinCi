"""Duplicate the live boot-wake graph and refine only the third channel's ink."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
apply = '-jincimohuiapply' in u.SystemLibrary.get_command_line().lower().split()
source = '/Game/Chengli/M_ShequWater'
target = '/Game/Mohui/M_MohuiWater'
ink = 'Suspended ink against current'
light = 'Edge glints and bronze trim'


def nodes(mat):
    items = [n for n in mel.get_material_expressions(mat) if isinstance(n, u.MaterialExpressionCustom)]
    result = {n.get_editor_property('description'): n for n in items}
    assert len(result) == len(items)
    return result


def textures(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


old = u.load_asset(source)
assert old
expected = {key: n.get_editor_property('code') for key, n in nodes(old).items()}
assert 'float j=clamp(' in expected[ink] and 'float upstream=y+Sec*16.;' in expected[ink]
# Keep each 135 cm clue cell and its original cross-channel anchor.
# The same upstream curl texture drives the body and the finer trails.
expected[ink] = expected[ink].split('float lean=')[0] + """
float upstream=y+Sec*16.;
float u=upstream*(.067+.035*seed)+phase;
float2 eddy=sin(float2(u,.54*u-1.7*phase)+2.1*Curl.xy);
float centre=Channel.x+(23.+15.*Channel.w)*sin(cy);
float reach=46.+18.*seed;
float along=(y-5.*sin(phase+Sec*.72))/reach;
float envelope=(1.-smoothstep(.41,1.02,abs(along)))*(1.-smoothstep(53.,66.,abs(y)));
float resolved=1.-smoothstep(.65,3.65,Wave.w);
float bend=(.13+.21*seed)*y*sin(phase*2.1)+(.16-.22*seed)*y*along;
float drift=(3.+5.*seed)*eddy.x+6.2*eddy.y+10.*Curl.x;
float x=P.x-centre-bend+drift+21.*Wave.x;
float spread=(6.3+5.1*seed)*(1.+.28*eddy.y-.29*along);
float scale=max(2.8,spread);
float core=x/scale;
float slip=sin(.27*x+.07*upstream+3.4*Curl.y);
float ribbon=exp2(-1.74*core*core)*(.74+.14*slip);
float side=seed<.5?-1.:1.;
float fork=(x-side*scale*(1.24+.42*eddy.x)+3.*slip)/max(1.65,.28*scale);
float fringe=exp2(-1.26*fork*fork)*(.17+.16*eddy.y);
float haze=exp2(-.24*core*core)*(.24+.08*eddy.x);
float thread=.5+.5*sin(.83*x+.094*upstream+3.*Curl.y);
float mixed=ribbon*lerp(.88,.54+.59*thread,resolved)+haze+fringe*resolved;
return saturate(mixed*envelope*(.89+.09*eddy.y));
"""
# Ink is suspended under the surface. A reflected sun and the foot
# wave remain visible even over a dense strand.
assert expected[light].count('(1.-Ink*.73)') == 1
expected[light] = expected[light].replace('(1.-Ink*.73)', '(1.-Ink*.48)')
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != old
graph = nodes(mat)
if fresh:
    for key in (ink, light):
        graph[key].set_editor_property('code', expected[key])
    assert lib.save_loaded_asset(mat, False)
assert {k: n.get_editor_property('code') for k, n in graph.items()} == expected
assert len(mel.get_material_expressions(mat)) == len(mel.get_material_expressions(old))
assert textures(mat) == textures(old) and textures(mat)
assert {'Channel', 'BootL', 'BootR', 'StepA', 'StepB', 'StepC'} <= set(map(str, mel.get_vector_parameter_names(mat)))
u.log(f'JC_MOHUI_ASSET fresh={int(fresh)} steps=3 marks=9 material={mat.get_name()}')
