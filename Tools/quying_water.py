"""Filter gate wall reflections and project the Quming gauge and stone lamps."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import suhen_water as original

# The eaves are 25 m from the centre of the path. Filter their projected
# height, including the angular width of a small patch of moving water.
wall=original._REFLECT.replace('float3 wall=', """
float band=clamp(.77*fwidth(h)+.013*t,6.,84.);
float3 wall=""").replace('68.,88.', '66.-band,90.+band').replace(
    '306.,340.', '306.-band,340.+band').replace('382.,399.', '382.-band,399.+band')

# Keep the original wave field for lighting, silt and ink. A distant
# reflection sees a wider patch of the surface than a submerged stone.
ray="""
float blur=smoothstep(.3,4.,Wave.w);
float3 n=normalize(float3(Wave.xy*lerp(.77,.51,blur),Wave.z));
float3 r=reflect(-Eye,n);
return float3(r.xy,max(.001,r.z));
"""

# Positions in TempleWalk.cpp, profiles in quandeng.py and quming.py.
# The sheet is at local Z=-6. Trace only the bank facing the reflected ray.
shore="""
float3 bankSky=Sky;
float crossRay=abs(R.x);
float facing=smoothstep(.08,.36,crossRay);
float2 slope=R.yz/max(.08,crossRay);
float spread=clamp(.55*length(fwidth(slope)),.003,.055);
float first=1.-step(-27000.,Channel.x);
float east=step(0.,R.x);
float lampEast=Channel.x<-27000.?-27530.:(Channel.x<-25500.?-25920.:-24100.);
float lampWest=Channel.x<-27000.?-28100.:(Channel.x<-25500.?-27530.:-25920.);
float lampX=lerp(lampWest,lampEast,east);
float dx=abs(lampX-P.x);
float2 hit=float2(P.y,-6.)+dx*slope;
float small=first*(1.-east);
float size=lerp(.92,.74,small);
float2 q=float2(lerp(abs(hit.x)-603.,hit.x+815.,small),hit.y)/size;
float aa=clamp((.6*Wave.w+dx*spread)/size,1.6,20.);
float support=facing*(1.-smoothstep(710.,1110.,dx));
[branch] if(support>.001 && abs(q.x)<76. && q.y>-26. && q.y<202.)
{
    float width=abs(q.x);
    float head=smoothstep(83.,96.,q.y);
    float foot=1.-smoothstep(10.,36.,q.y);
    float post=16.4+15.6*foot+13.5*head;
    float roof=smoothstep(133.-aa,140.+aa,q.y);
    float radius=lerp(post,lerp(35.5,4.,smoothstep(142.,159.,q.y)),roof);
    float edge=max(width-radius,max(-q.y,q.y-164.));
    float mask=1.-smoothstep(-aa,aa,edge);
    float pane=max(width-22.,abs(q.y-118.)-15.);
    float glow=(1.-smoothstep(-aa,aa,pane))*(.70+.30*(1.-saturate(width/21.)));
    float3 stone=lerp(float3(.105,.099,.073),float3(.024,.044,.039),max(roof,.7*head));
    float lattice=abs(length(float2(q.x,q.y-118.))-6.7);
    glow*=1.-.58*(1.-smoothstep(.65,1.45+aa,lattice))*(1.-smoothstep(2.,12.,aa));
    float3 lantern=stone+float3(1.15,.64,.198)*glow;
    bankSky=lerp(bankSky,lantern,mask*support*.91);
}

[branch] if(small*facing>.001)
{
    // Reflect the back of the stone shaft, its overhanging cap and foot.
    float reach=abs(-28077.-P.x);
    float2 gauge=float2(P.y+586.,-6.)+slope*reach;
    float soft=clamp(.67*Wave.w+reach*spread,1.4,13.);
    float crown=smoothstep(184.-soft,197.+soft,gauge.y);
    float halfWidth=33.+crown*(14.5-22.*smoothstep(201.,222.,gauge.y))
                     +4.*(1.-smoothstep(4.,17.,gauge.y));
    float outline=max(abs(gauge.x)-halfWidth,max(-gauge.y,gauge.y-221.5));
    float mask=1.-smoothstep(-soft,soft,outline);
    float3 limestone=lerp(float3(.14,.128,.091),float3(.244,.209,.155),
                          smoothstep(-25.,24.,gauge.x));
    float3 coping=lerp(float3(.033,.048,.047),float3(.142,.085,.038),
                       smoothstep(210.-soft,215.+soft,gauge.y));
    float3 pillar=lerp(limestone,coping,crown);
    bankSky=lerp(bankSky,pillar,mask*facing*.93);

    // +Y facing rubbing desk. Seen across the channel, the tilted
    // parchment slopes down towards +Y. Fade the thin roll at distance.
    float depth=abs(-28100.-P.x);
    float2 desk=float2(P.y+490.,-6.)+slope*depth;
    float filterWidth=clamp(.67*Wave.w+depth*spread,1.6,13.);
    float top=desk.y+.286*desk.x;
    float baseWidth=10.+12.*(1.-smoothstep(8.,20.,desk.y))
                        +10.*smoothstep(40.,56.,desk.y);
    float leg=max(abs(desk.x)-baseWidth,max(-desk.y,desk.y-59.));
    float scroll=max(abs(desk.x)-25.,abs(top-67.)-12.);
    float cover=1.-smoothstep(-filterWidth,filterWidth,min(leg,scroll));
    float paper=smoothstep(67.-filterWidth,72.+filterWidth,top);
    float3 deskTint=lerp(float3(.017,.039,.035),float3(.204,.164,.097),paper);
    bankSky=lerp(bankSky,deskTint,cover*facing*.94);
}
"""
light=original._LIGHT.replace('float3 reflected=lerp(slate,Sky,',
                              shore+'float3 reflected=lerp(slate,bankSky,').replace(
    'clamp(Wave.w*.76,.82,6.)','clamp(Wave.w*.76+.62*fwidth(height),1.2,8.)').replace(
    '2465.-abs(P.y)', '2454.-abs(P.y)')
old_ray='float3 r=reflect(-Eye,Wave.xyz); return float3(r.xy,max(.001,r.z));'
edits={original._REFLECT.strip():wall.strip(),old_ray:ray.strip(),original._LIGHT.strip():light.strip()}

def install():
    apply='-jinciquyingapply' in u.SystemLibrary.get_command_line().lower().split()
    path='/Game/Quying/M_QuyingWater'
    source='/Game/Taigen/M_SuhenWater'
    def custom(mat):
        return [node for node in g.mel.get_material_expressions(mat) if isinstance(node,u.MaterialExpressionCustom)]
    prior=u.load_asset(source)
    codes=[n.get_editor_property('code').strip() for n in custom(prior)]
    assert all(codes.count(k)==1 for k in edits)
    fresh=not g.al.does_asset_exist(path)
    assert apply or not fresh
    mat=g.al.duplicate_asset(source,path) if fresh else u.load_asset(path)
    assert mat and mat.get_path_name()==path+'.M_QuyingWater'
    nodes=custom(mat)
    if fresh:
        for node in nodes:
            old=node.get_editor_property('code').strip()
            if old in edits:
                node.set_editor_property('code',edits[old])
        # The first rendered standalone run compiles the saved graph on Metal.
    final=[n.get_editor_property('code').strip() for n in nodes]
    assert sorted(final)==sorted(edits.get(k,k) for k in codes)
    assert all(shader.strip() in final for shader in (original._INK,original._BED,original._WAVE))
    assert any('if (id==1.) root.x=-26027.;' in k for k in final)
    assert 'Channel' in map(str,g.mel.get_vector_parameter_names(mat))
    assert all(g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
               for pin in ('NORMAL','BASE_COLOR','ROUGHNESS','EMISSIVE_COLOR'))
    assets={n.get_editor_property('texture').get_name() for n in g.mel.get_material_expressions(mat)
            if isinstance(n,(u.MaterialExpressionTextureSample,u.MaterialExpressionTextureObject))}
    assert assets=={'T_Court','T_BaiyinCypress','T_Silt_C','T_Spring_N'}
    if fresh:
        assert g.al.save_loaded_asset(mat,False)
    u.log(f'JC_QUYING_OK apply={int(apply)} changed={len(edits)} nodes={len(nodes)} textures={len(assets)}')

if __name__=='__main__':
    install()
