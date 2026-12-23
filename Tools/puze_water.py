"""Create or verify the two west pools. Coordinates come from FBed::Pond in the detail map."""
import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
source = '/Game/Lianqu/M_LianquWater'
target = '/Game/Puze/M_PuzeWater'
apply = '-jincipuzeapply' in u.SystemLibrary.get_command_line().lower().split()
contact = 'Five lily groups, corners and the reed beds'
light = 'Soft meniscus, wet stems and grazing light'
bounds = 'World centre and half sizes in cm'

# Centimetres from the west edge, signed offset from centre, tuft size.
# Keep the two banks separate even where the seed generates only four plants.
ROOTS = {(-1, -1): [(47.131, -240.0, 91.537),
            (111.088, -215.0, 120.232),
            (117.471, -249.0, 69.129),
            (251.793, -210.0, 79.124),
            (281.131, -239.0, 47.568),
            (634.815, -236.0, 54.995),
            (688.322, -213.0, 51.557)],
 (-1, 1): [(76.442, 240.0, 57.538),
           (109.196, 215.0, 113.588),
           (131.334, 249.0, 45.622),
           (268.371, 210.0, 64.754),
           (277.044, 239.0, 74.539),
           (665.377, 236.0, 55.544),
           (676.898, 213.0, 46.393)],
 (1, -1): [(53.05, -240.0, 85.78),
           (108.205, -215.0, 108.194),
           (112.24, -249.0, 51.091),
           (259.609, -210.0, 113.545)],
 (1, 1): [(71.378, 240.0, 70.499),
          (85.87, 215.0, 121.506),
          (132.228, 249.0, 45.687),
          (243.734, 210.0, 65.065)]}


def expressions(mat):
    nodes = mel.get_material_expressions(mat)
    tagged = {x.get_editor_property('description'): x for x in nodes
              if isinstance(x, u.MaterialExpressionCustom)}
    pos, = [x for x in nodes if isinstance(x, u.MaterialExpressionWorldPosition)]
    return tagged[contact], tagged[light], pos, tagged[bounds]


def textures(mat):
    return sorted(x.get_editor_property('texture').get_path_name()
                  for x in mel.get_material_expressions(mat)
                  if isinstance(x, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and x.get_editor_property('texture'))


def plants():
    # Choose a single bank. Contributions fade before the midline.
    for i in range(7):
        def site(side, bank):
            if i >= len(ROOTS[side, bank]):
                return 'float3(0.,0.,0.)'
            x, y, height = ROOTS[side, bank][i]
            return f'float3({x:.3f},{y:.3f},{height:.3f})'
        yield (f'(northPool ? (outerBank ? {site(1, 1)} : {site(1, -1)}) : '
               f'(outerBank ? {site(-1, 1)} : {site(-1, -1)}))')


field = """
// Replace the old rectangular corner approximation only at the planted end.
if(q.x+Box.z<810.)
{
    bool northPool=Box.y>0.;
    bool outerBank=q.y>0.;
    float2 localCm=float2(q.x+Box.z,q.y);
    float rootMask=0.;
"""
reflection = """
float2 pondCm=PondPosition.xy-PondBounds.xy;
pondCm.x+=PondBounds.z;
if(pondCm.x<980. && Wave.w<5.)
{
    bool northPool=PondBounds.y>0.;
    bool outerBank=pondCm.y>0.;
    float coverage=0.;
    float glimmer=0.;
    float travel2=max(.001,dot(R.xy,R.xy));
    float2 across=float2(-R.y,R.x)*rsqrt(travel2);
"""
for site in plants():
    field += """
    {
        float3 rush=""" + site + """;
        float2 offsetCm=localCm-rush.xy;
        float r=7.+rush.z*.295;
        float dist2=dot(offsetCm,offsetCm)/(r*r);
        rootMask=max(rootMask,step(1.,rush.z)*(1.-smoothstep(.028,1.,dist2)));
    }
"""
    reflection += """
    {
        float3 rush=""" + site + """;
        float2 gap=rush.xy-pondCm;
        float t=dot(gap,R.xy)/travel2;
        float h=max(0.,t*R.z)/max(1.,rush.z);
        float distanceCm=dot(gap,across);
        // Low splayed leaves below a narrow, taller central sheath.
        float sway=sin(rush.x*.17)*h*rush.z*.15;
        float widthCm=3.+rush.z*(.105+.12*smoothstep(.02,.28,h));
        float blade=abs(distanceCm+sway)/widthCm;
        float fringe=abs(distanceCm-.61*sway)/widthCm;
        float core=(1.-smoothstep(.20,.52,blade))*(1.-smoothstep(.62,1.13,h));
        float fan=(1.-smoothstep(.19,1.13,fringe))*(1.-smoothstep(.18,.67,h));
        float hit=max(core,fan)*smoothstep(-1.,4.,t)*(1.-smoothstep(115.,207.,t))*step(1.,rush.z);
        coverage=max(coverage,hit);
        glimmer=max(glimmer,hit*saturate(.18+h+.31*fringe+Wave.x*5.));
    }
"""
field += """
    reed=rootMask;
}
"""
reflection += """
    float fade=(1.-smoothstep(1.,5.,Wave.w))*smoothstep(6.,68.,abs(pondCm.y));
    float3 underside=lerp(float3(.012,.024,.009),float3(.107,.138,.032),glimmer);
    reflected=lerp(reflected,underside,coverage*fade*.91);
}
"""
original = u.load_asset(source)
assert original
loc, shine, _, _ = expressions(original)
old = loc.get_editor_property('code')
old_light = shine.get_editor_property('code')
finish = 'return float4(bank,lily,Vegetation*reed,Vegetation*pad);'
start = 'float3 reflected=Image.rgb;'
assert old.count(finish) == 1 and old_light.count(start) == 1
expected = old.replace(finish, field+finish)
lit = old_light.replace(start, start+reflection)
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source, target) if fresh else u.load_asset(target)
assert mat and mat != original
mask, mirror, pos, box = expressions(mat)
if fresh:
    pins = list(mirror.get_editor_property('inputs'))
    for key in ('PondPosition', 'PondBounds'):
        pin = u.CustomInput()
        pin.set_editor_property('input_name', key)
        pins.append(pin)
    mirror.set_editor_property('inputs', pins)
    assert mel.connect_material_expressions(pos, '', mirror, 'PondPosition')
    assert mel.connect_material_expressions(box, '', mirror, 'PondBounds')
    mask.set_editor_property('code', expected)
    mirror.set_editor_property('code', lit)
    assert lib.save_loaded_asset(mat, False)
assert mask.get_editor_property('code') == expected and mirror.get_editor_property('code') == lit
assert loc.get_editor_property('code') == old and shine.get_editor_property('code') == old_light
assert textures(mat) == textures(original) and len(textures(mat)) == 9
assert {f'Lianqu{i}' for i in range(5)} | {'PoolBox'} <= set(map(str, mel.get_vector_parameter_names(mat)))
assert 'RangeProfile' in map(str, mel.get_texture_parameter_names(mat))
u.log(f'JC_PUZE_ASSET fresh={int(fresh)} roots={sum(map(len,ROOTS.values()))} images=9 material={mat.get_name()}')
