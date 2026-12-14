"""Verify Veil, -JinCiRegalia, -JinCiLotus, -JinCiXuanbo or -JinCiChengyi. The per-version Apply flag only creates missing assets."""
from pathlib import Path
import sys
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportsanctum' in flags
flags=set(flags.split())
lotus='-jincilotus' in flags
current='-jinciregalia' in flags
xuanbo='-jincixuanbo' in flags
chengyi='-jincichengyi' in flags
assert sum((lotus,current,xuanbo,chengyi)) <= 1
edition='Chengyi' if chengyi else 'Xuanbo' if xuanbo else 'Lotus' if lotus else 'Regalia' if current else 'Veil'
write_flag='-jinci'+edition.lower()+'apply'
apply=write_flag in flags
assert not flags.intersection({'-jinciveilapply','-jinciregaliaapply','-jincilotusapply','-jincixuanboapply','-jincichengyiapply'}-{write_flag})
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture
from atelier_materials import SWATCHES,make
import surface_materials as graph

src=root/'Saved'/edition
if current or lotus or xuanbo or chengyi: src=src/'mesh'
folder='/Game/'+edition
tag='JC_'+edition.upper()
names=('YiVisage','YiVesture','YiGraceL','YiGraceR','YiSpate','YiEddyL','YiEddyR','YiSpring')
info=sculpture_manifest(src,folder,names,apply)
channels={'Bronze':'M_Repousse','Skin':'M_GoldLeaf','Silk':'M_GildedSilk','Lacquer':'M_Hairpin'}
# Local space keeps the gilding fixed to the sculpt as it moves.
gilt="""
float3 p=ST.xyz;
float3 phase=.14*p+.55*cos(p.zxy*.17)+.34*sin(.28*p.yzx);
float patina=dot(cos(phase*1.71),sin(phase.zxy*.85))*.333;
float3 dust=p*5.74+cos(p.zxy*1.2);
float grain=dot(cos(dust),sin(dust.zxy))*.333*(1.-smoothstep(.63,4.82,length(fwidth(dust))));
float worn=smoothstep(.31,.72,patina+.28*grain);
float3 tint=Dye.rgb;
"""
SWATCHES.update({
'M_Repousse':(True,.65,.45,gilt+"""
float3 gilt=tint*(1.15+.15*patina+.13*grain-.17*worn);
return float4(lerp(gilt,gilt.g*float3(.43,.74,.66),.26*worn),.31+.082*worn+.056*grain);
"""),
'M_GoldLeaf':(True,.29,.39,gilt+"""
float3 sheet=abs(frac((p+sin(p.zxy*.42)*.12)/14.6)-.5);
float trace=(1.-smoothstep(.002,.023,min(sheet.z,min(sheet.x,sheet.y))))*(1.-smoothstep(.1,1.5,length(fwidth(p))));
float3 leaf=tint*(1.085+.064*patina-.044*trace+.061*grain-.092*worn);
return float4(leaf*float3(1.,.967,.86),.416+.038*trace+.064*grain+.047*worn);
"""),
'M_GildedSilk':(True,.21,.37,gilt+"""
float2 uv=float2(p.y+.77*p.x,p.z);
float filigree=cos(uv.x*1.53+sin(.72*uv.y))*cos(uv.y*1.74+sin(uv.x*.92));
float jacquard=(1.-smoothstep(.02,.142,abs(filigree-.25)))*(1.-smoothstep(.28,1.35,length(fwidth(uv))));
return float4(tint*(1.04+.076*patina+.19*jacquard+.12*grain),.52-.09*jacquard+.075*grain);
"""),
'M_Hairpin':(True,.17,.43,gilt+"""
float striation=sin(p.y*4.6+cos(p.x*3.25)+phase.z)*(1.-smoothstep(.15,1.,length(fwidth(p))));
return float4(tint*(.94+.09*striation+.08*grain+.12*patina),.325+.057*grain+.044*striation);
""")})

def torrent():
    # Analytic glints pick up the hall lanterns and the cool waterline.
    # No transparency, depth writes or global renderer settings are changed.
    name=folder+'/M_RiverSilt'
    if u.EditorAssetLibrary.does_asset_exist(name):
        return u.load_asset(name)
    assert apply,name
    graph.M=folder
    graph.start('RiverSilt')
    graph.mat.set_editor_property('two_sided',False)
    tint=graph.node('VertexColor',-1700,-320)
    n=graph.node('PixelNormalWS',-1700,0)
    pos=graph.node('LocalPosition',-1700,250)
    t=graph.node('Time',-1700,470)
    eye=graph.node('CameraVectorWS',-1700,670)
    flow=graph.code('Silt eddies',"""
float3 q=P*.082;
float phaseLine=sin(q.z*1.5+T*1.82+sin(q.y*.85-T*.6)+cos(q.x*1.34));
float swirl=cos(q.x+q.y*.44+T*.89+phaseLine);
return float3(phaseLine,swirl,sin(q.y*3.84+phaseLine+swirl+T*2.16));
""",-1350,210,P=pos,T=t)
    graph.output(graph.code('Wet sediment',"""
return Dye.rgb*(.92+.16*F.x+.1*F.y+.075*F.z);
""",-810,-384,Dye=tint,F=flow),'BASE_COLOR')
    graph.output(graph.code('Sliding gold and sky reflections',"""
float3 r=reflect(-Eye,normalize(N+.037*F));
float edge=pow(1.-saturate(dot(Eye,N)),3.);
float verticalBands=pow(saturate(.5+.5*cos(14.*atan2(r.y,r.x))),7.);
float lamp=verticalBands*exp(-11.*abs(r.z-.29))*(.18+.48*edge);
float sky=pow(saturate(r.z),4.)*(.12+.31*edge);
return float3(1.,.56,.21)*lamp+float3(.36,.52,.65)*sky+edge*float3(.058,.079,.095);
""",-784,60,F=flow,N=n,Eye=eye),'EMISSIVE_COLOR')
    graph.output(graph.code('Current roughness','return .226+.032*F.x+.028*F.y;',-510,336,1,F=flow),'ROUGHNESS')
    graph.scalar(.16,'METALLIC',470)
    graph.scalar(.39,'SPECULAR',607)
    graph.finish()
    return graph.mat

def ink_crest():
    # Keep the old two tides intact. A dark water surface in the hall gets
    # its light from an analytic projection of lanterns, posts and the idol.
    name=folder+'/M_InkCrest'
    if u.EditorAssetLibrary.does_asset_exist(name):
        return u.load_asset(name)
    assert apply,name
    graph.M=folder
    graph.start('InkCrest')
    graph.mat.set_editor_property('two_sided',False)
    graph.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    world=graph.node('WorldPosition',-2200,-185)
    eye=graph.node('CameraVectorWS',-2200,94)
    time=graph.node('Time',-2200,337)
    a=graph.code('Long waves','return P.xy/630 + T*float2(.035,.004);',-1840,-530,2,P=world,T=time)
    b=graph.code('Surface eddies','return float2(P.x-P.y,P.x+P.y)/371 - T*float2(.018,.024);',
                 -1840,440,2,P=world,T=time)
    waves=graph.sample('Spring_N',-1460,-530,a)
    ripples=graph.sample('Spring_N',-1460,440,b)
    mirror=graph.code('Ink pool under the lanterns',"""
float3 q=P-float3(15000.,0.,7000.);
float3 n=normalize(float3(Ripples.xy*.215+Waves.xy*.49,1.));
float3 r=reflect(-Eye,n);
float2 d=(float2(1530.,1240.)-sign(r.xy)*q.xy)/max(abs(r.xy),.001);
float3 wall=q+r*min(d.x,d.y);
float grid=(d.x<d.y ? wall.y : wall.x)/392.;
float lamp=pow(saturate(.5+.5*cos(grid*6.283185)),23.)*exp(-abs(wall.z-414.)*.006);
float post=1.-.64*pow(saturate(.5-.5*cos(grid*6.283185)),6.);
float f=pow(1.-saturate(dot(n,Eye)),3.);
float dist=length(q.xy);
float at=clamp(-dot(q.xy,r.xy)/max(.001,dot(r.xy,r.xy)),0.,1800.);
float3 idol=q+at*r;
float sh=(1.-smoothstep(54.,151.,length(idol.xy)))*(1.-smoothstep(415.,524.,idol.z));
float gild=sh*smoothstep(232.,360.,idol.z)*(.65+.35*sin(idol.z*.072));
float foam=pow(saturate(.5+.5*cos(.099*dist+8.*n.x-2.7*T)),10.)*exp(-abs(dist-223.)*.013);
float3 abyss=float3(.008,.017,.025)*(1.2+.87*n.y);
float3 vault=float3(.055,.115,.145)*post*(.13+1.31*f)*(1.-.97*sh);
return abyss+vault+float3(1.,.46,.13)*(lamp*(.35+1.1*f)*(1.-sh)+.25*gild)+float3(.074,.17,.19)*foam;
""",-825,-90,P=world,Eye=eye,T=time,Waves=waves,Ripples=ripples)
    graph.output(mirror,'EMISSIVE_COLOR')
    graph.finish()
    return graph.mat


if chengyi:
    import chengyi_materials
    mats=chengyi_materials.finishes(folder,apply)
elif xuanbo:
    import xuanbo_materials
    mats=xuanbo_materials.finishes(folder,apply)
elif lotus:
    import lotus_materials
    mats=lotus_materials.finishes(folder,apply)
elif current:
    import regalia_materials
    mats=regalia_materials.finishes(folder,apply)
else:
    mats={key:make(name,apply,folder=folder,double_sided=key=='Silk') for key,name in channels.items()}
    mats['Torrent']=torrent()
ink=u.load_asset('/Game/Regalia/M_InkCrest') if (lotus or xuanbo or chengyi) else ink_crest()
assert ink.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
u.log(tag+'_TIDE '+ink.get_path_name())
mats['Radiance']=u.load_asset('/Game/Grotto/M_Grotto_Radiance')
for key,mat in mats.items():
    assert isinstance(mat,u.MaterialInterface),key
    if key!='Radiance':
        assert mat.get_editor_property('two_sided')==(key=='Silk'),key
check_sculpture(src,folder,names,mats,info,apply,tag)
u.log(tag+'_OK apply=%d'%int(apply))
