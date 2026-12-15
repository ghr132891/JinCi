"""Static bark for the small trees in GardenLife. UE 5.9, -JinCiDetail.

Use -JinCiLintingApply to create the missing material. Existing assets
remain untouched. Both scales of colour and relief use the Detail maps.
"""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g


def bark():
    uv = g.node('TextureCoordinate',-2510,-682)
    p = g.node('WorldPosition',-2460,-90)
    dye = g.node('VertexColor',-1470,-203)
    # Coarse grain follows the tapered trunk. Let the shorter cracks run
    # slightly across its twist so the two rings of furrows do not repeat.
    strand = g.code('Short cracks along cambium fibres',"""
return UV.xy*float2(3.83,3.11)+float2(.19*UV.y+.034,.42);
""",-2220,-692,2,UV=uv)
    grain = g.sample('Bark_C',-1880,-975)
    cracks = g.sample('Bark_C',-1880,-656,strand)
    normal = g.sample('Bark_N',-1860,249)
    detail = g.sample('Bark_N',-1860,580,strand)
    # Bed pivots vary across the ten procedural batches. Absolute world Z
    # gives one moisture band across all stems, buttresses and root joints.
    state = g.code('Lichen on the shaded foot and damp seams',"""
float h=P.z-3600.;
float3 q=float3(P.xy,h)*.065;
float bank=sin(q.x-.51*q.z+.8*sin(q.y))*cos(q.y*.86+.4*q.z);
float fleck=sin(dot(q,float3(2.26,-2.58,2.87))+1.96*cos(q.x*3.7-q.z));
float damp=1.-smoothstep(14.,149.,h+21.*bank);
float lichen=max(Coarse.g-1.06*Coarse.r,Fine.g-1.06*Fine.r);
float pit=saturate((.66-Fine.r)*2.17);
float clump=.62*bank+.24*fleck+.36*pit+2.45*lichen;
float moss=smoothstep(.24,.69,clump)*damp;
float close=1.-smoothstep(.24,1.45,length(fwidth(P.xyz)));
return float3(moss,damp,close);
""",-1340,-640,P=p,Coarse=grain,Fine=cracks)
    # The linear vertex tint already records occlusion around the roots.
    # Combine the two scales additively so a pair of dark pits keeps colour.
    colour = g.code('Weathered ridges, exposed timber and soft green moss',"""
float3 tint=Dye.rgb;
float grey=dot(tint,float3(.29,.59,.12));
float3 wood=lerp(tint,grey*float3(1.07,1.,.93),.28);
float micro=(Fine.g-.64)*State.z;
float value=clamp(.78+.87*(Coarse.r-.6)+.53*micro,.27,1.28);
float3 moss=grey*float3(.76,1.17,.54)*(.83+.38*Fine.g);
float3 surface=lerp(wood,moss,State.x*.91);
return surface*value*(1.-.14*State.y);
""",-808,-460,Dye=dye,Coarse=grain,Fine=cracks,State=state)
    g.output(colour,'BASE_COLOR')
    g.output(g.code('Subtle sky return in the shaded forks',"""
return C.rgb*float3(.17,.19,.21)*(.95-.19*State.y);
""",-342,-191,C=colour,State=state),'EMISSIVE_COLOR')
    g.output(g.code('Furrows and fine flaking bark',"""
float2 slope=Ridges.xy*1.19+Fine.xy*(.84*State.z);
return normalize(float3(slope*(1.-.21*State.x),max(.36,Ridges.z)));
""",-846,423,Ridges=normal,Fine=detail,State=state),'NORMAL')
    g.output(g.code('Moist wood and porous lichen',"""
return clamp(Rough-.105*State.y+.147*State.x,.56,.91);
""",-649,46,1,Rough=(grain,'A'),State=state),'ROUGHNESS')
    g.scalar(.19,'SPECULAR',316)


def install(apply):
    assert g.detail
    folder, label = '/Game/Linting','M_LintingBark'
    path = folder+'/'+label
    for name in ('Bark_C','Bark_N'):
        assert g.al.does_asset_exist('/Game/Detail/Textures/T_'+name)
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.mat = g.tools.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
        g.mat.set_editor_property('two_sided',False)
        g.mat.set_editor_property('tangent_space_normal',True)
        bark()
        assert g.al.save_loaded_asset(g.mat,False)
    mat = g.al.load_asset(path)
    assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
    assert mat.get_editor_property('tangent_space_normal')
    assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
    u.log(f'JC_LINTING_BARK apply={int(apply)} mat={mat.get_name()}')


if __name__=='__main__':
    install('-jincilintingapply' in u.SystemLibrary.get_command_line().lower())
