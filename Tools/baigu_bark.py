"""Author the editable approach bark graph. Reuse Detail's linear height and normal maps."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
import surface_materials as g


def bark():
    uv = g.node('TextureCoordinate', -2720, -672)
    p = g.node('WorldPosition', -2660, -40)
    dye = g.node('VertexColor', -1670, -104)
    coarse = g.sample('Bark_C', -2410, -921)
    # UVs follow the growing axis, even on the curved undercuts of a bough.
    # The low frequency warp drifts across the strip without detaching flakes.
    strand = g.code('Fibre direction along the curved cambium', """
float drift=.039*(Field.g-.56)+.011*sin(UV.y*13.+Field.r*3.);
return (UV.xy+float2(drift,.013*Field.r))*float2(4.13,2.83)+float2(.18*UV.y,.42);
""", -2070, -668, 2, UV=uv, Field=coarse)
    fine = g.sample('Bark_C', -1700, -726, strand)
    normal = g.sample('Bark_N', -1810, 348)
    detail = g.sample('Bark_N', -1450, 632, strand)
    # Two families of offset, interrupted fissures. Filter each by its screen
    # footprint before applying the edge slope to the tangent-space normal.
    split = g.code('Riven outer bark and sloping edges', """
float2 v=Strand.xy;
float a=4.9*v.x+.13*sin(4.2*v.y+Coarse.g*5.)+.41*Coarse.r+.16*Fine.r;
float b=2.19*a+.27*sin(v.y*8.+v.x*5.)+.59*Fine.g;
float2 w=fwidth(float2(a,b));
float2 d=frac(float2(a,b)+.5)-.5;
float2 keep=1.-smoothstep(.045,.46,w);
float2 depth=keep*(1.-smoothstep(.021,.17+min(w,.14),abs(d)));
depth*=smoothstep(float2(.15,.27),float2(.66,.78),float2(.98-Coarse.r*.58+.46*(Fine.r-.6),1.-Fine.r));
float2 lip=keep*(1.-smoothstep(.01,.14,abs(abs(d)-.185)));
float pit=saturate(depth.x+.67*depth.y);
float slope=dot(depth*clamp(d*19.,-1.,1.),float2(.91,.65));
return float3(pit,slope,saturate((lip.x+.41*lip.y)*(.31+.68*Fine.g)));
""", -1240, -840, Strand=strand, Fine=fine, Coarse=coarse)
    state = g.code('Waterline and broken lichen colonies', """
float3 q=float3(P.xy,P.z-3600.)*.059;
float bank=sin(q.x-.51*q.z+.8*sin(q.y))*cos(q.y*.86+.4*q.z);
float spot=sin(dot(q,float3(2.26,-2.58,2.87))+1.96*cos(q.x*3.7-q.z));
float damp=1.-smoothstep(14.,154.,q.z/.059+23.*bank);
float lichen=max(Coarse.g-1.06*Coarse.r,Fine.g-1.06*Fine.r);
float clump=.52*bank+.26*spot+.35*saturate((.66-Fine.r)*2.17)+3.3*lichen;
float moss=smoothstep(.21,.65,clump)*damp;
float close=1.-smoothstep(.23,1.38,length(fwidth(P.xyz)));
return float3(moss,damp,close);
""", -1220, -474, P=p, Coarse=coarse, Fine=fine)
    colour = g.code('Silvered ridges, warm seams and root moss', """
float grey=dot(Dye.rgb,float3(.29,.59,.12));
float wash=saturate(.32+.39*Coarse.g+.28*Crack.z-.16*State.y);
float3 wood=lerp(Dye.rgb,grey*float3(1.13,1.07,.98),wash);
float value=clamp(.91+1.03*(Coarse.r-.6)+.76*(Fine.g-.64)*State.z,.27,1.48);
float3 moss=grey*float3(.73,1.11,.55)*(.74+.51*Fine.g);
float3 fibre=lerp(wood,moss,State.x*.88);
return fibre*value*(1.-.125*State.y)*(1.-.67*Crack.x+.22*Crack.z);
""", -731, -530, Dye=dye, Coarse=coarse, Fine=fine, State=state, Crack=split)
    g.output(colour, 'BASE_COLOR')
    g.output(g.code('Diffuse sky in fork shade', """
return C.rgb*float3(.13,.15,.18)*(.95-.19*State.y);
""", -342, -190, C=colour, State=state), 'EMISSIVE_COLOR')
    g.output(g.code('Flaking tangent slopes', """
float2 slope=Ridges.xy*1.29+Fine.xy*(.97*State.z)-float2(Crack.y,.08*Crack.y);
return normalize(float3(slope*(1.-.26*State.x),max(.42,Ridges.z)));
""", -788, 427, Ridges=normal, Fine=detail, State=state, Crack=split), 'NORMAL')
    g.output(g.code('Damp bark and porous exposed fibres', """
return clamp(Rough-.093*State.y+.13*State.x+.084*Crack.z,.54,.93);
""", -640, 51, 1, Rough=(coarse,'A'), State=state, Crack=split), 'ROUGHNESS')
    g.scalar(.19, 'SPECULAR', 330)


def install(apply):
    assert g.detail
    folder, label = '/Game/Baigu', 'M_BaiguBark'
    path = folder+'/'+label
    for name in ('Bark_C', 'Bark_N'):
        assert g.al.does_asset_exist('/Game/Detail/Textures/T_'+name)
    if not g.al.does_asset_exist(path):
        assert apply, path
        g.mat = g.tools.create_asset(label, folder, u.Material, u.MaterialFactoryNew())
        g.mat.set_editor_property('two_sided', False)
        g.mat.set_editor_property('tangent_space_normal', True)
        bark()
        assert g.al.save_loaded_asset(g.mat, False)
    mat = g.al.load_asset(path)
    assert isinstance(mat, u.Material) and not mat.get_editor_property('two_sided')
    assert mat.get_editor_property('tangent_space_normal')
    assert mat.get_editor_property('blend_mode') == u.BlendMode.BLEND_OPAQUE
    u.log(f'JC_BAIGU_ASSET apply={int(apply)} mat={mat.get_name()}')


if __name__ == '__main__':
    install('-jincibaiguapply' in u.SystemLibrary.get_command_line().lower())
