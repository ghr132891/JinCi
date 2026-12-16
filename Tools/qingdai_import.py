"""Silk and oxidised brass for the windward pillar of the offering hall."""
import sys
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

apply='-jinciqingdaiapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Qingdai'
path=folder+'/M_Qingdai'
motion="""
if (Kind < .5) return float3(0.,0.,0.);
float h=UV.x;
float edge=UV.y*2.-1.;
float a=h*8.6-Sec*3.7+Seed.x;
float b=h*14.4-Sec*5.1+Seed.x*.93;
float gust=.72+.28*sin(Sec*1.47-.72*h);
float fold=(1.95*cos(a)+.68*sin(b))*edge;
float bow=sin(a)+.31*sin(b);
float side=cos(a*.91)+.19*sin(b*1.5);
float lift=gust*(8.5*bow+3.7*sin(Sec*1.53+Seed.x));
return h*Seed.y*float3(6.6*side+fold,2.4*bow,lift+edge*1.26*cos(b));
"""
fabric="""
if (Kind < .5) return Dye*(.66+.74*Stone.rgb);
float t=UV.x;
float v=2.*UV.y-1.;
float e=abs(v);
float px=clamp(fwidth(v),.001,.28);
float rim=1.-smoothstep(.034,.034+px,abs(e-.804));
float thin=1.-smoothstep(.014,.014+px,abs(e-.62));
float path=.21*sin(42.*t);
float vine=(1.-smoothstep(.023,.023+px,abs(v-path)))*.36;
float2 w=float2(frac(t*7.+.18)-.5,v);
float motif=1.-smoothstep(.032,.032+px,abs(abs(w.x)*1.6+abs(w.y)*.74-.345));
float stitch=sin(t*1127.)*cos(v*137.)*(1.-smoothstep(.001,.005,fwidth(t)));
float3 silk=Dye*(.86+.105*cos(v*9.+t*12.)+.085*stitch);
float hem=max(rim,.66*thin)*(1.-smoothstep(.13,.42,px));
float gold=max(hem,max(vine,motif*.86)*(1.-smoothstep(.06,.28,px)));
return lerp(silk,float3(.84,.52,.164)*(.81+.34*Stone.g),gold);
"""
if not g.al.does_asset_exist(path):
    assert apply,path
    g.M=folder
    g.folder='/Game/Courtyard'
    g.start('Qingdai')
    g.mat.set_editor_property('two_sided',True)
    colour=g.node('VertexColor',-1570,-290)
    uv=g.node('TextureCoordinate',-1580,16,coordinate_index=0)
    seed=g.node('TextureCoordinate',-1580,350,coordinate_index=1)
    time=g.node('Time',-1580,610)
    kind=(colour,'A')
    stone=g.sample('Limestone_C',-1150,-700,uv)
    base=g.code('Silk with two woven borders',fabric,-672,-388,Dye=colour,Kind=kind,UV=uv,Stone=stone)
    g.output(base,'BASE_COLOR')
    g.output(g.code('Indirect light under the lintel','return Base*(Kind<.5?.045:.205);',-336,-221,Base=base,Kind=kind),'EMISSIVE_COLOR')
    g.output(g.code('Brass and dyed thread','return Kind<.5?.52:0.;',-651,87,1,Kind=kind),'METALLIC')
    g.output(g.code('Muted glints','return Kind<.5?.43:.615;',-653,197,1,Kind=kind),'ROUGHNESS')
    g.output(g.code('Pinned ends and travelling folds',motion,-682,476,UV=uv,Sec=time,Seed=seed,Kind=kind),'WORLD_POSITION_OFFSET')
    g.finish()

mat=u.load_asset(path)
assert mat and mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
code=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert motion in code and fabric in code
for pin in ('BASE_COLOR','EMISSIVE_COLOR','ROUGHNESS','METALLIC','WORLD_POSITION_OFFSET'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
u.log('JC_QINGDAI_ASSET silk=1 brass=1 pinned=1')
