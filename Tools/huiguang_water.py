"""Preserve the nine original ink cells and boot waves in the last ford."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
source = '/Game/Mohui/M_MohuiWater'
target = '/Game/Huiguang/M_HuiguangWater'


def nodes(mat):
    return {n.get_editor_property('description'): n for n in mel.get_material_expressions(mat)
            if isinstance(n, u.MaterialExpressionCustom)}


def samples(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


def refine(code):
    if 'slope+=Ford.xy;' in code:
        # Decouple the long current from short waves returning off the stone.
        # Both fade at a distance. Keep the foot impulse after the current.
        return code.replace('slope+=Ford.xy;', """
float across=P.y-19.*Sec+17.*Broad.x;
float2 wakes=sin(float2(.072*across+.115*dx,.123*across-.084*dx)+float2(2.*Broad.y,2.8*Fine.x));
float bounced=sin(.24*edgeDist-.064*across+.97*Sec+2.*Broad.y);
float visibleFord=1.-smoothstep(4.,18.,pixel);
slope+=visibleFord*(float2(.035,.021)*wakes.x+float2(-.018,.024)*wakes.y);
slope.x+=sign(dx)*bank*.031*bounced*detail;
slope+=Ford.xy;""")
    if 'float3 turbid=' in code:
        # The nine-mark canal is silted. Vary mineral backscatter with the
        # stationary bed and path length without running the pebble loop.
        return code.replace('float bank=.44+.56*smoothstep(0.,28.,edgeDist);', """
    float silt=saturate(.56*Sediment+.64*mineral-.08);
    float reach=exp2(-.077*waterPath);
    float visibility=saturate(.21+.79*face);
    float fleck=saturate(.47+4.6*Wave.x-2.8*Wave.y);
    float fringe=1.-smoothstep(1.,34.,edgeDist);
    float3 deepColour=float3(.004,.022,.021)+silt*float3(.019,.044,.029);
    turbid=lerp(turbid,deepColour,(1.-reach)*visibility*.74);
    turbid+=sand*reach*visibility*(.17+.34*silt)*(.48+.52*fleck);
    float bank=.53+.47*smoothstep(0.,10.+11.*silt+4.*fleck,edgeDist);
    turbid*=1.-fringe*float3(.13,.035,.09)*silt;
""").replace('Ink*.94)*bank','Ink*.86)*bank')
    if 'float3 reflected=lerp(slate,bankSky,' in code:
        return code.replace('float occlusion=.29+.71*smoothstep(.2,21.,edgeDist);', """
float edgeLight=saturate(.43+5.2*Wave.x-3.8*Wave.y);
float nearBank=1.-smoothstep(3.,23.,edgeDist);
float glimmer=pow(saturate(.16+.57*v+.52*edgeLight),5.);
float shine=(1.-smoothstep(2.,8.,Wave.w))*(.044*glimmer+.018*nearBank*edgeLight);
float occlusion=.43+.57*smoothstep(.2,10.+9.*edgeLight,edgeDist);
""").replace('(.013*seal+.028*glints)','(.011*seal+.026*glints+shine)').replace(
            '(1.-Ink*.48)','(1.-Ink*.36)')
    return code


original = u.load_asset(source)
assert original
old = {k: n.get_editor_property('code') for k,n in nodes(original).items()}
expected = {k: refine(code) for k,code in old.items()}
assert sum(expected[k]!=s for k,s in old.items()) == 3
assert old['Suspended ink against current'] == expected['Suspended ink against current']
assert all(any(token in s for s in expected.values()) for token in
           ('visibleFord', 'deepColour', 'glints+shine', 'Ink*.86', 'Ink*.36'))
fresh = not lib.does_asset_exist(target)
assert not fresh or '-jincihuiguangapply' in u.SystemLibrary.get_command_line().lower().split()
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat!=original
graph = nodes(mat)
if fresh:
    for name,code in expected.items():
        if code!=old[name]:
            graph[name].set_editor_property('code', code)
    assert lib.save_loaded_asset(mat, False)
assert {k:n.get_editor_property('code') for k,n in graph.items()}==expected
assert samples(mat)==samples(original) and samples(mat)
assert len(mel.get_material_expressions(mat))==len(mel.get_material_expressions(original))
assert {'BootL','BootR','Channel','StepA','StepB','StepC'} <= set(map(str,mel.get_vector_parameter_names(mat)))
u.log(f'JC_HUIGUANG_ASSET fresh={int(fresh)} edits=3 marks=9 textures={len(samples(mat))} material={mat.get_name()}')
