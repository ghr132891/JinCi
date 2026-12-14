"""Only create missing gallery assets with -JinCiLangyingApply; verify on every run."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import check_sculpture,sculpture_manifest
import surface_materials as graph
from surface_materials import node,code,output,sample,scalar

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportrafters' in flags
apply='-jincilangyingapply' in flags
folder=graph.M='/Game/Langying'
src=root/'Saved/Langying/mesh'
names=['Langying'+s for s in ('Long','Short','Fascia','Bent')]
info=sculpture_manifest(src,folder,names,apply)


def boards():
    # Per-board UV offsets follow the sawn direction, including the return
    # at the corners. The low-frequency wear is continuous in world space.
    uv=node('TextureCoordinate',-2170,0)
    dye=node('VertexColor',-1310,-491)
    p=node('WorldPosition',-2110,463)
    wood=sample('Timber_C',-1670,24,uv)
    normal=sample('Timber_N',-1020,1090,uv)
    wear=code('Path across the boards',"""
float2 xy=abs(P.xy-float2(2900,3950));
float2 outer=float2(1400.,1150.)-xy;
float d=min(outer.x,outer.y);
float2 q=P.xy*.017;
float mottling=.45*sin(q.x+.68*sin(q.y*2.23))+.43*cos(q.y+sin(q.x*.76));
float tract=1.-smoothstep(34.,214.,abs(d-298.+mottling*41.));
float polished=tract*smoothstep(.085,.88,.44+mottling*.5+G.r*.21);
float edge=smoothstep(491.,598.,d);
float wash=smoothstep(454.,581.,d+mottling*47.+G.g*17.);
float dirt=1.-smoothstep(68.,182.,d+14.*mottling);
return float4(polished,edge,wash,dirt);
""",-1050,313,4,P=p,G=wood)
    pigment=code('Heartwood and rubbed fibres',"""
float3 old=C.rgb*clamp(.17+1.49*G.rgb,.29,1.69);
float3 faded=old*float3(1.16,1.27,1.36);
float3 oak=lerp(old,faded,.28+.69*W.x);
oak*=lerp(float3(1,1,1),float3(.61,.75,.79),W.z);
return oak*(1.-.36*W.w);
""",-580,-400,C=dye,G=wood,W=wear)
    output(pigment,'BASE_COLOR')
    output(code('Open well bounce',"""
return B.rgb*(float3(.066,.081,.102)+W.y*float3(.022,.064,.082))*(1.-.59*W.w);
""",-476,11,B=pigment,W=wear),'EMISSIVE_COLOR')
    output(code('Damp and traffic sheen',"""
return clamp(.18+.75*R-.17*W.x-.19*W.z+.057*W.w,.28,.82);
""",-437,361,1,R=(wood,'A'),W=wear),'ROUGHNESS')
    output(code('Wood pores','return normalize(float3(N.xy*(.72-.26*W.x),1.));',
                -377,822,N=normal,W=wear),'NORMAL')
    output(code('Contact shade','return 1.-.27*W.w;',-403,624,1,W=wear),'AMBIENT_OCCLUSION')
    scalar(.32,'SPECULAR',523)


def surface(slot):
    if slot=='Plank':
        boards()
        return
    kind=dict(Carving='Timber',Lacquer='Lacquer',Stone='Limestone',Bronze='Glaze')[slot]
    scale=dict(Carving=(.22,.33),Lacquer=(.36,.27),Stone=(.55,.58),Bronze=(.81,.72))[slot]
    uv=code('Local grain','return UV*float2(%s,%s);'%scale,-1680,129,2,
            UV=node('TextureCoordinate',-2010,124))
    dye=node('VertexColor',-1430,-389)
    p=node('WorldPosition',-1560,612)
    tex=sample(kind+'_C',-1350,55,uv)
    coarse=sample(kind+'_N',-950,1103,uv)
    strength=dict(Carving=.63,Lacquer=.53,Stone=.86,Bronze=.42)[slot]
    output(code('Carved surface','return normalize(float3(A.xy*%s,1));'%strength,
                -447,978,A=coarse),'NORMAL')
    weather=code('Foot of the post and water stains',"""
float3 q=P.xyz*.058;
float vein=sin(q.x*.69+cos(q.y*.77)+q.z*.22)*sin(q.y+.74*q.z+.64*cos(q.x+q.z));
float pores=.37*vein+G.g-.51;
float damp=1.-smoothstep(4600.,4631.,P.z+pores*39.);
float patina=smoothstep(.09,.57,G.b-.47+vein*.46);
float lichen=smoothstep(.36,.93,.49*damp+1.05*pores);
return float4(damp,lichen,patina,pores);
""",-956,-143,4,P=p,G=tex)
    if slot=='Stone':
        body="""
float3 stone=C.rgb*float3(1.10,1.11,1.09);
float pits=smoothstep(.19,.36,-W.a);
float light=clamp(.55+.92*G.r+.31*W.a-.12*pits,.28,1.6);
return lerp(stone,stone*float3(.49,.71,.39),.72*W.y)*light*(1.-.33*W.x);
"""
    elif slot=='Bronze':
        body="""
float freckles=smoothstep(.21,.57,W.a+.26*G.g);
return lerp(C.rgb*(.76+G.r+.15*W.a),float3(.05,.151,.12),.45*W.z+.35*freckles);
"""
    else:
        body="""
float3 board=C.rgb*float3(1.06,1.05,1.04);
float flake=smoothstep(.29,.52,W.a+.14*W.x-.15*W.z);
return lerp(board, float3(.088,.047,.022),.49*flake)*clamp(.38+G.r*1.33+.19*W.a-.13*W.z,.41,1.46);
"""
    base=code(kind+' close up',body,-407,-381,C=dye,G=tex,W=weather)
    output(base,'BASE_COLOR')
    # Match the upper truss to the previous room. At the foot and below
    # the lip only, mix in the cool light scattered out of the well.
    output(code('Indirect light from the well',"""
float height=smoothstep(4610.,4810.,P.z)*(1.-smoothstep(5010.,5220.,P.z));
float low=1.-smoothstep(4640.,4740.,P.z);
return C.rgb*(float3(.067,.089,.109)+float3(.03,.07,.083)*height+low*float3(.103,.117,.125));
""",-406,120,C=base,P=p),'EMISSIVE_COLOR')
    rough=dict(Carving=.42,Lacquer=.38,Stone=.56,Bronze=.27)[slot]
    output(code('Patina','return saturate(%s+.16*R-.091*W.x+.09*W.y+.18*W.z);'%rough,
                -405,457,1,R=(tex,'A'),W=weather),'ROUGHNESS')
    scalar(.32,'SPECULAR',647)
    if slot=='Bronze':scalar(.51,'METALLIC',806)


def make(slot):
    name='Langying'+slot
    path=folder+'/M_'+name
    if not graph.al.does_asset_exist(path):
        assert apply,path
        graph.start(name)
        graph.mat.set_editor_property("two_sided",False)
        graph.mat.set_editor_property('used_with_instanced_static_meshes',True)
        surface(slot)
        graph.finish()
    material=u.load_asset(path)
    assert isinstance(material,u.Material) and material.get_editor_property('used_with_instanced_static_meshes')
    assert not material.get_editor_property('two_sided')
    return material

mats={k:make(k) for k in ('Plank','Carving','Lacquer','Stone','Bronze')}
check_sculpture(src,folder,names,mats,info,apply,'JC_LANGYING')
u.log('JC_LANGYING_OK apply=%d'%int(apply))
