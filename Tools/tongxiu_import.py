"""Build only missing courtyard finishes, then verify their bindings and graphs."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

g.M = '/Game/Tongxiu'
apply = '-jincitongxiuapply' in u.SystemLibrary.get_command_line().lower().split()

# Stationary geometry only. Project in world cm so the original sculpt and
# its reduced copies share continuous marks, including across the inset rails.
grain = 'return float2(.91*P.x-.86*P.y,.38*P.x+.63*P.y+P.z)/82.;'
runoff = 'return float2(P.x+.87*P.y,.14*P.x-.31*P.y+P.z)/float2(103.,319.);'
weather = """
float foot=1.-smoothstep(3602.,3662.,P.z);
float exposure=.5+.5*sin(.0051*P.x+.0037*P.y+.0027*P.z);
float pits=saturate(.48+(.5-Fine.g)*2.9+(.49-Rain.r)*1.1);
float stain=smoothstep(.24,.91,pits+.16*exposure+.26*foot);
return float3(pits,stain,foot);
"""
# Base, roughness, fraction of metal still exposed, pore strength.
recipes = {
    'Stone': ("""
float3 body=Tint.rgb*(1.36-.76*Wear.x-.19*Wear.z);
float3 damp=lerp(body,float3(.042,.054,.023),.71);
return lerp(body,damp,Wear.y*(.22+.78*Wear.z));
""", '.67+.22*Wear.x-.13*Wear.z', '0.', .49),
    'Bronze': ("""
float3 bronze=Tint.rgb*(1.07-.45*Wear.x);
return lerp(bronze,float3(.032,.123,.092)*(.63+.7*Wear.x),.91*Wear.y*Wear.y);
""", '.29+.21*Wear.x+.27*Wear.y', '.89-.82*Wear.y*Wear.y', .16),
    'Carving': ("""
float3 relief=Tint.rgb*(1.38-.86*Wear.x);
float3 oxide=float3(.038,.124,.093)*(.52+.8*Wear.x);
return lerp(relief,oxide,(.31+.3*Wear.z)*Wear.y*Wear.y);
""", '.43+.26*Wear.x+.1*Wear.y', '.32-.24*Wear.y', .24),
    'Lacquer': ("""
float3 paint=Tint.rgb*(1.18-.51*Wear.x);
return lerp(paint,float3(.091,.047,.022),.46*smoothstep(.8,1.,Wear.y));
""", '.39+.19*Wear.x+.16*Wear.y', '.06', .12),
}

def finish(kind, recipe):
    base, rough, metal, depth = recipe
    label = 'Tongxiu'+kind
    path = g.M+'/M_'+label
    normal = f'return normalize(float3(N.xy*{depth},1.));'
    channels = [('BASE_COLOR', base, 3), ('ROUGHNESS', 'return '+rough+';', 1),
                ('METALLIC', 'return '+metal+';', 1), ('NORMAL', normal, 3)]
    fresh = not g.al.does_asset_exist(path)
    if fresh:
        assert apply, path
        g.start(label)
        g.mat.set_editor_property('two_sided', False)
        g.mat.set_editor_property('used_with_instanced_static_meshes', True)
        p = g.node('WorldPosition', -2500, -210)
        uv = g.code('Pores', grain, -2180, -340, 2, P=p)
        wet = g.code('Rain tracks', runoff, -2180, 80, 2, P=p)
        fine = g.sample('Limestone_C', -1810, -450, uv)
        rain = g.sample('Limestone_C', -1810, -60, wet)
        relief = g.sample('Limestone_N', -1810, 440, uv)
        wear = g.code('Minerals and splash zone', weather, -1330, -170, P=p, Fine=fine, Rain=rain)
        tint = g.node('VertexColor', -1350, -530)
        for i, (pin, src, width) in enumerate(channels):
            args = dict(N=relief) if pin=='NORMAL' else dict(Wear=wear)
            if pin=='BASE_COLOR':
                args['Tint'] = tint
            g.output(g.code(pin, src, -780, -460+310*i, width, **args), pin)
        g.finish()
    mat = u.load_asset(path)
    assert mat and mat.get_editor_property('used_with_instanced_static_meshes')
    expr = g.mel.get_material_expressions(mat)
    assert sorted(n.get_editor_property('code') for n in expr if isinstance(n,u.MaterialExpressionCustom)) == sorted(
        [grain, runoff, weather]+[src for _,src,_ in channels])
    assert sorted(n.get_editor_property('texture').get_name() for n in expr if isinstance(n,u.MaterialExpressionTextureSample)) == [
        'T_Limestone_C','T_Limestone_C','T_Limestone_N']
    u.log(f'JC_TONGXIU_FINISH kind={kind} fresh={int(fresh)} samples=3')

for shape in ('Arch','Stele'):
    mesh = u.load_asset('/Game/Taimu/SM_Taimu'+shape)
    slots = [s.material_interface.get_name() for s in mesh.static_materials]
    u.log(f'JC_TONGXIU_SOURCE shape={shape} slots={slots}')
    for key in recipes:
        prefix = 'M_Pilgrim_' if key in ('Bronze','Lacquer') else 'M_Ritual_'
        assert slots.count(prefix+key)==1, slots
for key, recipe in recipes.items():
    finish(key, recipe)
