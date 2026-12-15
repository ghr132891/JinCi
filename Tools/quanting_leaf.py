"""Quanting ground cover. -JinCiQuantingApply creates only missing assets.

GardenLife uses UV0.xy for leaf width and distance to the tip. Static
triangles carry a constant negative pair: -1 stems / litter, -2 pebble,
-3 loam / moss, -4 flowers. These tags never drive vertex displacement.
"""
from pathlib import Path
import sys

import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g


def _finish():
    uv = g.node('TextureCoordinate', -1750, -675)
    dye = g.node('VertexColor', -1750, -940)
    pos = g.node('WorldPosition', -1750, 170)
    sec = g.node('Time', -1750, 1030)

    # Two non-parallel projections avoid repeating the same mineral streaks
    # across the side and crown of a stone. Neither projection needs mesh UVs.
    # On the blades the fine mottling stays attached as their tips sway.
    plane = g.code('Stone pores and leaf flecks', """
if (UV.x>=0.) return float2(.035*UV.x,.21*UV.y)+float2(.28,.61);
return float2(.84*P.x+.54*P.y-.72*P.z, .54*P.x-.84*P.y+.31*P.z)/86.;
""", -1410, 82, 2, P=pos, UV=uv)
    flank = g.code('Soil patches across the bank', """
return float2(.41*P.x-.91*P.y-1.17*P.z,.91*P.x+.41*P.y+.45*P.z)/44.;
""", -1410, 379, 2, P=pos)
    fine = g.sample('Limestone_C', -1100, 90, plane)
    broad = g.sample('Limestone_C', -1100, 399, flank)
    grit = g.sample('Limestone_N', -1100, 699, plane)

    # The vertex normals roll across the leaf. Fill in only the narrower
    # midrib and lateral veins, attenuating each at its own screen footprint.
    ribs = g.code('Filtered rib, branching veins, rolled rim and slope', """
float2 st=saturate(UV.xy);
float s=2.*st.x-1.;
float a=abs(s);
float t=1.-st.y;
float2 pix=fwidth(st);
float width=2.*pix.x;
float fade=1.-smoothstep(.045,.24,width);
float w=.033+.034*(1.-t);
float rib=(1.-smoothstep(.0,w+width,a))*fade*w/(w+.55*width);
float angle=t*46.-a*7.-a*a*4.+s*.95+1.1*sin(5.*t);
float v=saturate(cos(angle));
float veins=v*v*v*v*(1.-a*a)*(1.-smoothstep(.52,2.7,fwidth(angle)));
float rim=smoothstep(.78,.99,a)*fade;
return float4(rib,veins,rim,clamp(20.*s,-1.,1.)*(rib*.27-rim*.12));
""", -1250, -680, 4, UV=uv)

    # Use linear vertex colour as the large-scale occlusion field. Limestone
    # red / green divergence identifies lichen already present in the texture.
    surface = g.code('Young leaf, chalk, lichen, humus and petals', """
float3 c=Paint.rgb;
float grain=Fine.g-.51;
float loose=Patch.g-.51;
float aggregate=clamp(1.+1.57*grain+1.02*loose,.37,1.55);
if (UV.x>=0.) {
    float tip=saturate(1.-UV.y);
    float3 age=lerp(float3(.79,.90,.86),float3(1.12,1.12,.94),tip);
    float3 veins=float3(.53,.38,.17)*Ribs.x+float3(.22,.16,.08)*Ribs.y;
    float3 blade=c*age*(1.+.42*grain+veins+Ribs.z*float3(.19,.12,.04));
    return saturate(blade);
}
if (UV.x< -3.5) {
    float petal=smoothstep(.18,.72,c.b);
    float3 blush=lerp(float3(1.05,.91,.80),float3(.99,.98,1.),petal);
    return saturate(c*blush*(.98+grain*.24+loose*.17));
}
if (UV.x< -2.5) {
    float growth=smoothstep(-.073,.092,.48*grain+loose+(c.g-c.r)*.94);
    float3 base=lerp(c*float3(1.14,.80,.70),c.g*float3(.72,1.18,.52),growth);
    return saturate(base*aggregate*(.98+.49*loose));
}
if (UV.x< -1.5) {
    float moss=smoothstep(.022,.092,Fine.g-Fine.r+.58*(Patch.g-Patch.r));
    float dust=smoothstep(.03,.17,.52*grain+loose);
    float3 rock=c*lerp(float3(.87,.95,1.03),float3(1.14,1.11,.98),dust);
    rock=lerp(rock,c.g*float3(.46,.65,.34),moss);
    return saturate(rock*aggregate);
}
return saturate(c*(.98+.43*grain));
""", -635, -491, UV=uv, Paint=dye, Fine=fine, Patch=broad, Ribs=ribs)
    g.output(surface, 'BASE_COLOR')
    relief = g.code('Tangent relief at the rib and stone pores', """
float stone=step(-3.5,UV.x)*(1.-step(-1.5,UV.x));
float2 xy=Micro.xy*lerp(.055,1.04,stone);
if (UV.x>=0.) xy+=float2(Ribs.w,.058*Ribs.y);
return normalize(float3(xy,1.));
""", -638, 720, UV=uv, Ribs=ribs, Micro=grit)
    g.output(relief, 'NORMAL')
    g.output(g.code('Backlit margins, translucent petals', """
if (UV.x>=0.) {
    float thickness=.32+.35*saturate(1.-UV.y)+.16*Ribs.z-.14*Ribs.x;
    return Tint.rgb*float3(1.23,1.09,.72)*thickness;
}
if (UV.x< -3.5) return Tint.rgb*float3(.59,.44,.37)*smoothstep(.03,.65,Tint.b);
return float3(0.,0.,0.);
""", -295, -177, UV=uv, Tint=surface, Ribs=ribs), 'SUBSURFACE_COLOR')
    g.output(g.code('Diffuse return below overhanging branches', """
return Tint.rgb*float3(.048,.057,.062)*(UV.x>=0. ? 1. : .65);
""", -296, 77, Tint=surface, UV=uv), 'EMISSIVE_COLOR')
    g.output(g.code('Subdued stone and waxy cuticle', """
if (UV.x>=0.) return .58+.095*abs(UV.x*2.-1.)+.07*Ribs.x;
return saturate((UV.x< -3.5 ? .72 : .87)+.31*(Granule.g-.51));
""", -305, 307, 1, UV=uv, Ribs=ribs, Granule=fine), 'ROUGHNESS')
    g.output(g.code('Dry pores and smooth blades', """
return UV.x>=0. ? .28 : .145;
""", -300, 527, 1, UV=uv), 'SPECULAR')

    # Same world field and root weighting as Qingbo. Keep timing in phase
    # with the cypresses and preserve the existing maximum displacement.
    g.output(g.code('Gusts crossing the avenue, anchored roots', """
float w=step(0.,UV.x)*saturate(1.-UV.y);
float phase=Seconds*1.56+dot(P.xy,float2(.017,-.014))+.008*P.z;
float wave=sin(phase)+.32*sin(phase*1.61+.022*P.y);
return float3(.66*wave,.41*wave,.14*cos(phase))*w*w;
""", -538, 1040, UV=uv, P=pos, Seconds=sec), 'WORLD_POSITION_OFFSET')


def make_leaf(apply):
    folder = '/Game/Quanting'
    name = 'M_QuantingLeaf'
    path = folder+'/'+name
    model = next(getattr(u.MaterialShadingModel, k) for k in dir(u.MaterialShadingModel)
                 if k.replace('_', '').upper() == 'MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert apply, path
        g.mat = g.tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
        g.mat.set_editor_property('shading_model', model)
        g.mat.set_editor_property('two_sided', True)
        _finish()
        assert g.al.save_loaded_asset(g.mat, False)
    mat = u.load_asset(path)
    assert mat.get_editor_property('two_sided') and mat.get_editor_property('shading_model') == model
    return mat


if __name__ == '__main__':
    apply = '-jinciquantingapply' in u.SystemLibrary.get_command_line().lower()
    mat = make_leaf(apply)
    u.log(f'JC_QUANTING_LEAF apply={int(apply)} mat={mat.get_path_name()}')
