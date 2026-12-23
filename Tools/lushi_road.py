"""Per-slab texture origins and foot traffic on the main approach. Preserve the old atlas."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
source = '/Game/Qingjie/M_QingjieRoad'
target = '/Game/Lushi/M_LushiRoad'
apply = '-jincilushiapply' in u.SystemLibrary.get_command_line().lower().split()
grain = 'Stone grain'
cloud = 'Mineral clouds'
colour = 'Grey limestone, worn edges and accumulated soil'
rough = 'Porous edges'
normal = 'Hammered grain'
edge = 'Distance to bevel and quarry seed'
weather = 'Joint, damp, contact and shelter'


def nodes(asset):
    return {n.get_editor_property('description'): n for n in mel.get_material_expressions(asset)
            if isinstance(n, u.MaterialExpressionCustom)}


def maps(asset):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(asset)
                  if isinstance(n, u.MaterialExpressionTextureSample))


# FPaver::Lay assigns one seed to every vertex on a single stone. The offset
# is constant within a primitive, so it doesn't contaminate mip derivatives.
changes = {
    grain: """
float2 shift=frac(Slab.y*float2(47.71,19.37));
float2 q=P.xy+float2(4.,3.)*sin(P.yx*float2(.018,.015)+P.xy*.004);
return shift+float2(.923*q.x+.385*q.y,.923*q.y-.385*q.x)/137.;
""",
    cloud: """
float2 block=frac(Slab.y*float2(11.87,27.63));
return block+float2(.8*P.x+.6*P.y,.8*P.y-.6*P.x)/482.;
""",
    colour: """
float tint=.5+(Flag.y-.5)*.49+.16*(V.r-.53);
float3 base=lerp(float3(.398,.423,.437),float3(.607,.568,.481),tint);
float3 stone=base*clamp(.554+(C.rgb-.53)*.78+(V.rgb-.53)*.52,.26,.95);
float pale=smoothstep(.41,.71,C.r+.16*(V.g-.5));
float roundEdge=(1.-smoothstep(1.1,5.8,Flag.x))*(1.-W.x);
stone+=roundEdge*(.008+.024*pale);
stone*=1.+Traffic*(.034+.059*pale);
stone*=lerp(1.,float3(.54,.63,.66),W.y);
float silt=saturate((.66-V.r)*3.4+(.48-C.r)*1.15);
stone=lerp(stone,float3(.081,.087,.052)*C.r,(.55*W.z+.22*W.y)*silt);
return stone*(1.-(.37+.19*silt)*W.x)*(1.-.44*W.z)*(1.-.29*W.w);
""",
    rough: 'return clamp(.43+.45*R-.29*W.y+.14*W.x-.115*Traffic,.32,.95);',
    normal: """
float strength=(.68-.22*W.y)*(1.-.27*Traffic);
return normalize(float3(float2(.923*N.x-.385*N.y,.385*N.x+.923*N.y)*strength,1));
"""
}

original = u.load_asset(source)
assert original and not original.get_editor_property('two_sided')
old = nodes(original)
before = {k:n.get_editor_property('code') for k,n in old.items()}
assert set(changes) <= set(old) and edge in old and weather in old
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source,target) if fresh else u.load_asset(target)
assert mat and mat != original
m = nodes(mat)
label = 'Polished limestone on the approach'
traffic = """
float y=abs(P.y+19.*sin(P.x*.0034)+9.*sin(P.x*.0107));
float path=1.-smoothstep(89.,312.,y+31.*(Slab.y-.5));
float surface=smoothstep(.9,6.,Slab.x)*(1.-.67*Wear.y)*(1.-Wear.x);
return path*surface*saturate(.91-.46*Wear.z-.22*Wear.w);
"""


def connect(node,pairs):
    pins=[] if node.get_editor_property('description')==label else list(node.get_editor_property('inputs'))
    for key,_ in pairs:
        pin=u.CustomInput()
        pin.set_editor_property('input_name',key)
        pins.append(pin)
    node.set_editor_property('inputs',pins)
    for key,src in pairs:
        assert mel.connect_material_expressions(src,'',node,key)


if fresh:
    world,=[n for n in mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionWorldPosition)]
    for tag in (grain,cloud):
        connect(m[tag],[('Slab',m[edge])])
    # The same wear factor drives colour, normal strength and roughness.
    polish=mel.create_material_expression(mat,u.MaterialExpressionCustom,-861,1210)
    polish.set_editor_property('description',label)
    polish.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
    polish.set_editor_property('code',traffic)
    connect(polish,[('P',world),('Slab',m[edge]),('Wear',m[weather])])
    for tag in (colour,rough,normal):
        connect(m[tag],[('Traffic',polish)])
    for tag,code in changes.items():
        m[tag].set_editor_property('code',code)
    assert lib.save_loaded_asset(mat,False)
after=nodes(mat)
assert after[label].get_editor_property('code')==traffic
assert all(after[k].get_editor_property('code')==changes.get(k,v) for k,v in before.items())
assert all(n.get_editor_property('code')==before[k] for k,n in old.items())
assert maps(original)==maps(mat) and len(maps(mat))==4
assert mel.get_material_property_input_node(mat,u.MaterialProperty.MP_NORMAL)==after[normal]
u.log(f'JC_LUSHI_ASSET fresh={int(fresh)} maps=4 material={mat.get_name()}')
