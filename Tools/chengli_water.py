"""Chengli. Resolve refracted channel slopes, submerged stones and silt at the gate."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools'))
import surface_materials as g
import suhen_water as original
import quying_water as previous

# Same -6 cm sheet, 30 cm water column and 36:60 ramps as ATempleWalk.
# Intersect the ray with both side planes and the flat bed. The ramps cross
# the water at +/-110 cm, one cm outside the drawn sheet. Stop at the plinth.
bottom = """
float3 d=refract(-Eye,Wave.xyz,.7502);
float2 slope=clamp(d.xy/max(.55,-d.z)+.86*Wave.xy,-1.38,1.38);
float dx=P.x-Channel.x;
float2 hit=.6*float2(110.-dx,110.+dx)/float2(1.+.6*slope.x,1.-.6*slope.x);
float deep=clamp(min(hit.x,hit.y),0.,30.);
float2 bed=P.xy+slope*deep;
bed.y=clamp(bed.y,-2454.,2454.);
return bed/113.;
"""

# Work in bed space so pebbles remain stationary under both moving wave layers.
bed = """
float edgeDist=max(0.,min(Channel.y-abs(P.x-Channel.x),2454.-abs(P.y)));
float depth=clamp(.6*(110.-abs(BedUV.x*113.-Channel.x)),0.,30.);
float waterPath=length(float3(BedUV*113.-P.xy,depth));
float clear=1.-Channel.w;
float face=saturate(dot(Eye,Wave.xyz));
float mineral=saturate(.42+1.7*(FloorRGB.g-.38)+.37*(Sediment-.48));
float3 sand=lerp(float3(.072,.085,.059),float3(.224,.19,.112),mineral);
// In the nine-mark trough suspended silt hides small stones. Preserve
// the original mineral backscatter under the ink and skip the gravel loop.
[branch] if(Channel.w>.99)
{
    float shallow=1.-smoothstep(1.,30.,depth);
    float3 turbid=lerp(float3(.006,.021,.023),sand,(.074+.53*shallow)*(.39+.61*face));
    float caustic=pow(saturate(1.-abs(17.*(Wave.x+.67*Wave.y))),4.);
    turbid*=.82+.34*mineral+.10*caustic*smoothstep(.18,.85,face);
    float bank=.44+.56*smoothstep(0.,28.,edgeDist);
    return lerp(turbid,float3(.003,.008,.013),Ink*.94)*bank;
}
float sharp=1.-smoothstep(.8,4.4,Wave.w);
float gravel=0.,stones=0.;
[branch] if(sharp>0.)
{
    // Warp the cell axes and cluster the uncovered stones along silt pockets.
    float2 q=BedUV*float2(7.15,8.67);
    q+=.29*sin(q.yx*float2(.61,.87)+q.xy*.31)+.24*(FloorRGB.rb-.38);
    float2 cell=floor(q);
    float island=.5+.23*sin(.71*q.x+.28*q.y)+.21*sin(.46*q.y-.27*q.x)+.4*(Sediment-.5);
    [unroll] for (int k=0;k<4;++k)
    {
        float2 id=cell+float2(k%2,k/2);
        float3 h=frac(id.xyx*float3(.1031,.1030,.0973));
        h+=dot(h,h.yzx+33.33);
        h=frac((h.xxy+h.yzz)*h.zyx);
        float2 v=q-id-(h.xy-.5)*.68;
        float2 axis=normalize(float2(h.x-.499,h.z-.493)+.0007);
        float scale=frac(37.2*h.y+5.6*h.z);
        float2 size=float2(.121+.206*scale,.081+.129*scale+.061*h.x);
        float2 local=float2(dot(v,axis),dot(v,float2(-axis.y,axis.x)))/size;
        float r2=dot(local,local)+.36*min(abs(local.x),abs(local.y))-.13*local.x;
        float exposed=smoothstep(.28,.84,.73*island+.52*frac(h.x*29.71));
        float grain=(1.-smoothstep(.49,1.36,r2))*exposed;
        float lit=saturate(.46+1.84*v.x+1.21*v.y+.27*saturate(1.05-.76*r2));
        float rim=(1.-smoothstep(.82,1.89,r2))*.32*exposed;
        gravel+=grain*(.63*h.y-.68+1.52*lit)-rim;
        stones+=grain;
    }
}
float3 stone=lerp(float3(.093,.119,.105),float3(.308,.284,.201),mineral);
float3 floorTone=lerp(sand,stone,sharp*saturate(stones));
floorTone*=clamp(1.+gravel*sharp*(.39+.95*clear),.28,1.78);
float moss=smoothstep(.24,.71,.73*Sediment+.27*mineral)*(1.-smoothstep(6.,34.,edgeDist));
floorTone=lerp(floorTone,floorTone*float3(.53,.79,.46),moss*.78);
// Match the three loads 0, .49 and 1. Red fades first in the clear trough.
float3 sigma=lerp(float3(.109,.086,.079),float3(.033,.014,.018),clear);
float3 transmission=exp2(-sigma*waterPath*1.442695);
float3 pool=lerp(float3(.009,.021,.022),float3(.007,.087,.079),clear);
float3 body=lerp(pool,floorTone*float3(.95,1.19,1.17),transmission*(.13+.87*clear));
float web=pow(saturate(1.-abs(17.*(Wave.x+.67*Wave.y))),4.);
body*=.78+.45*mineral+(.10+.41*clear)*web*smoothstep(.18,.85,face)*sharp;
float contact=.36+.64*smoothstep(0.,15.+moss*7.,edgeDist);
return lerp(body,float3(.003,.008,.013),Ink*.96)*contact;
"""
# Retain the gauge and lantern silhouettes. Give the shallow floor more
# weight when seen from above without darkening grazing sky reflections.
light = previous.light.replace('float fres=.038+.093*v+.69*pow(v,4.);',
                               'float fres=lerp(.024+.052*v+.727*pow(v,4.),.038+.093*v+.69*pow(v,4.),Channel.w);').replace(
    'return reflected*fres', """
float clear=1.-Channel.w;
float3 tint=lerp(float3(1.,1.,1.),float3(.81,1.02,.96),clear*(1.-.7*v));
return reflected*tint*fres""")
# The lantern is reflected at the surface. Compensate its amber pane separately
# from the transmitted, greenish bed. Retain the original grazing intensity.
light = light.replace('float3(1.15,.64,.198)*glow',
                      'lerp(float3(2.18,.94,.25),float3(1.15,.64,.198),v*v)*glow')
assert '2.18,.94,.25' in light

def install():
    path='/Game/Chengli/M_ChengliWater'
    source='/Game/Quying/M_QuyingWater'
    apply='-jincichengliapply' in u.SystemLibrary.get_command_line().lower().split()

    def nodes(mat):
        return [n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionCustom)]

    codes=[n.get_editor_property('code').strip() for n in nodes(u.load_asset(source))]
    offset,=[code for code in codes if 'return (P.xy+depth*' in code]
    edits={offset:bottom.strip(),original._BED.strip():bed.strip(),previous.light.strip():light.strip()}
    assert all(codes.count(k)==1 for k in edits)
    fresh=not g.al.does_asset_exist(path)
    assert apply or not fresh
    mat=g.al.duplicate_asset(source,path) if fresh else u.load_asset(path)
    assert mat and mat.get_path_name()==path+'.M_ChengliWater'
    if fresh:
        for node in nodes(mat):
            old=node.get_editor_property('code').strip()
            if old in edits:
                node.set_editor_property('code',edits[old])
    final=[n.get_editor_property('code').strip() for n in nodes(mat)]
    assert sorted(final)==sorted(edits.get(k,k) for k in codes)
    assert all(shader.strip() in final for shader in (original._INK,original._WAVE,previous.wall,previous.ray))
    assert any('if (id==1.) root.x=-26027.;' in k for k in final)
    assert 'Channel' in map(str,g.mel.get_vector_parameter_names(mat))
    assert all(g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+name))
               for name in ('NORMAL','BASE_COLOR','ROUGHNESS','EMISSIVE_COLOR'))
    textures={n.get_editor_property('texture').get_name() for n in g.mel.get_material_expressions(mat)
              if isinstance(n,(u.MaterialExpressionTextureSample,u.MaterialExpressionTextureObject))}
    assert textures=={'T_Court','T_BaiyinCypress','T_Silt_C','T_Spring_N'}
    if fresh:
        assert g.al.save_loaded_asset(mat,False)
    u.log(f'JC_CHENGLI_OK apply={int(apply)} changed={len(edits)} nodes={len(final)} textures={len(textures)}')

if __name__=='__main__':
    install()
