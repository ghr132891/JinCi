"""Gate fords. Keep the wake, bank reflection and first ford's drifting leaves."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
args = u.SystemLibrary.get_command_line().lower().split()
middle = '-jinciyingqu' in args
source = '/Game/Chengli/M_ShequWater' if middle else '/Game/Piaoxing/M_ShequFanWater'
target = '/Game/Yingqu/M_YingquWater' if middle else '/Game/Quchi/M_QuchiWater'


def nodes(mat):
    custom = [n for n in mel.get_material_expressions(mat) if isinstance(n, u.MaterialExpressionCustom)]
    return [n for n in custom if 'return float4(XYA,Gain);' not in n.get_editor_property('code')]


def expressions(mat):
    return sorted(n.get_editor_property('code') for n in mel.get_material_expressions(mat)
                  if isinstance(n, u.MaterialExpressionCustom))


def samples(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


def finish(code):
    if 'float lean=.32*sin(phase*2.1);' in code:
        # Preserve the original 135 cm cells and their phase. Keep both ends
        # inside the cell as the filaments drift against the surface.
        ink = code.split('float lean=')[0]+"""
float upstream=y+Sec*16.;
float2 curl=sin(float2(.081,.043)*upstream+phase+2.6*Curl.xy);
float cut=(y+4.*curl.y)/(57.+5.*seed);
float veil=1.-smoothstep(.36,1.,abs(cut));
float offset=5.3*curl.x+3.8*curl.y+10.*Curl.x+.18*y*sin(phase*1.8);
float dx=P.x-Channel.x-23.*sin(cy)+offset+18.*Wave.x;
float width=6.4+1.5*curl.y+1.3*seed-1.2*cut;
float core=dx/width;
float detail=1.-smoothstep(.48,2.9,Wave.w);
float flow=.5+.5*sin(dx*.92+upstream*.14+3.7*Curl.y);
float filaments=lerp(.71,.38+.64*flow,detail);
float plume=exp2(-1.48*core*core)*filaments;
float filamentX=(dx+(j*2.-1.)*(width+3.1*curl.x)-2.*curl.y)/2.15;
float strand=exp2(-1.6*filamentX*filamentX)*(.22+.12*curl.x)*detail;
float wash=exp2(-.19*core*core)*(.15+.05*curl.y);
return saturate((plume+strand+wash)*veil*(.82+.12*curl.y));
"""
        if middle:
            # Five siltier marks, with more diffuse edges. Alternate which
            # side sheds a filament without moving outside the five cells.
            ink = ink.replace('23.*sin(cy)', '(23.+15.*Channel.w)*sin(cy)').replace(
                '6.4+1.5*curl.y+1.3*seed', '7.7+2.1*curl.y+2.6*seed').replace(
                '(j*2.-1.)', '(frac(.5*j)*4.-1.)').replace(
                '.15+.05*curl.y', '.21+.07*curl.y').replace('.82+.12*curl.y', '.95+.08*curl.y')
        return ink
    if 'slope+=Ford.xy;' in code:
        if middle:
            # Longer waves carry the lamp reflection across the central
            # path. Fade the short reflected wave at coarse pixel footprints.
            return code.replace('slope+=Ford.xy;', """
float stream=P.y-21.*Sec;
float deflect=.75*Broad.x+.38*Fine.y;
float2 crossing=sin(float2(.089*stream+.163*dx,.13*stream-.104*dx)+float2(deflect,-deflect));
float returnSlope=sin(.108*stream+.29*edgeDist+1.8*Broad.y+crossing.x);
float resolve=1.-smoothstep(4.,17.,pixel);
slope+=resolve*(float2(.029,.016)*crossing.x+float2(-.015,.021)*crossing.y);
slope.x+=sign(dx)*bank*.031*returnSlope*detail;
slope+=Ford.xy;""")
        # The original oblique wave was limited to the off-axis pools.
        # Extend its low frequencies into the walked span, preserving the
        # leaf eddies far from the road and all three foot impulses.
        return code.replace('slope+=Ford.xy;', """
float central=(1.-reach)*resolved*(.82+.18*shear);
float backwash=sin(1.2*turn+.081*run-.206*edgeDist+Broad.x*2.1);
slope+=central*(drift*(.65+.54*shore)+float2(sign(dx)*.023*backwash*bank,.009*ripple.y));
slope+=Ford.xy;""")
    if 'float contact=.36+.64*smoothstep' in code:
        return code.split('float contact=.36+')[0]+"""
// Flooded limestone slopes scatter a little green light in the shallows.
float shore=1.-smoothstep(1.,34.,edgeDist);
float broken=saturate(.24+.47*mineral+.26*Sediment+1.9*Wave.x);
float contact=.56+.44*smoothstep(0.,8.+broken*11.,edgeDist);
body=lerp(body,body*float3(1.29,1.23,1.07),shore*broken);
return lerp(body,float3(.003,.008,.013),Ink*.93)*contact;
"""
    if 'float3 reflected=lerp(slate,bankSky,' in code:
        return code.replace('float occlusion=.29+.71*smoothstep(.2,21.,edgeDist);', """
float nearBank=1.-smoothstep(3.,25.,edgeDist);
float broken=saturate(.58+6.*Wave.y-2.6*Wave.x);
float occlusion=.45+.55*smoothstep(.2,12.+broken*7.,edgeDist);
float glancing=pow(saturate(.37+.48*v+4.1*Wave.x-3.8*Wave.y),4.);
float visible=1.-smoothstep(1.65,6.5,Wave.w);
float glimmer=visible*(glancing*.045+nearBank*broken*.021+seal*.018);
""").replace('(1.-Ink*.73)', '(1.-Ink*.39)').replace(
            '(.013*seal+.028*glints)', '(.009*seal+.021*glints+glimmer)')
    return code


original = u.load_asset(source)
assert original
expected = sorted(finish(code) for code in expressions(original))
assert sum(finish(s)!=s for s in expressions(original)) == 4
assert all(any(marker in code for code in expected) for marker in (
    'float plume=', 'float returnSlope=' if middle else 'slope+=central', 'float contact=.56', 'glints+glimmer', 'StepC', 'BootL'))
fresh = not lib.does_asset_exist(target)
assert not fresh or ('-jinciyingquapply' if middle else '-jinciquchiapply') in args
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat!=original
if fresh:
    for node in nodes(mat):
        old = node.get_editor_property('code')
        new = finish(old)
        if new!=old:
            node.set_editor_property('code', new)
    assert lib.save_loaded_asset(mat, False)
assert expressions(mat)==expected
assert samples(mat)==samples(original) and samples(mat)
assert len(mel.get_material_expressions(mat))==len(mel.get_material_expressions(original))
assert {'BootL','BootR','Channel','StepA','StepB','StepC'} <= set(map(str,mel.get_vector_parameter_names(mat)))
label = 'JC_YINGQU_ASSET' if middle else 'JC_QUCHI_ASSET'
u.log(f'{label} fresh={int(fresh)} edits=4 marks={5 if middle else 2} textures={len(samples(mat))} material={mat.get_name()}')
