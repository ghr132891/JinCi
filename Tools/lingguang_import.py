"""Run under UE with -JinCiImportRafters. Only -JinCiLingguangApply adds missing art."""
import sys
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import check_sculpture,sculpture_manifest
import surface_materials as graph
from surface_materials import node,code,output,sample,scalar

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportrafters' in flags
apply='-jincilingguangapply' in flags
folder=graph.M='/Game/Lingguang'
src=root/'Saved/Lingguang/mesh'
names=['Lingguang'+s for s in ('Shutter','Bent','Rail','Frieze')]
info=sculpture_manifest(src,folder,names,apply)


def surface(slot):
    dye=node('VertexColor',-1450,-350)
    p=node('WorldPosition',-1450,490)
    if slot=='Silk':
        # Only the twelve lantern globes at 4600+403 use this material.
        # Keep red knots, danger rings, tassels and enemy stripes separate.
        glow=code('Silk between the ribs',"""
float h=abs(P.z-5003.)/43.;
float flame=1.-smoothstep(.05,1.,h);
float weft=1.+.044*cos(P.z*2.6)+.02*sin(P.x*2.3-P.y*2.1);
float3 top=float3(.275,.034,.011);
return lerp(top,float3(1.84,.397,.069),flame*flame)*weft;
""",-511,-260,P=p)
        output(glow,'EMISSIVE_COLOR')
        output(code('Red silk','return float3(.205,.016,.007);',-486,117),'BASE_COLOR')
        scalar(.67,'ROUGHNESS',280)
        scalar(.16,'SPECULAR',415)
        return
    if slot=='Sky':
        # Backlit paper: a gentle upper reveal in vertex colours, then
        # world-space cloud layers across bays. No temporal shimmer.
        emit=code('Diffuse daylight',"""
float across=P.x*.025-P.y*.019;
float light=.81+.14*sin(across*.3+cos(P.z*.026))+.06*cos(across*.79-P.z*.036);
float fleck=1.+.046*sin(P.x*.39-P.z*.12)*cos(P.y*.64-P.z*.58);
return C.rgb*light*fleck*float3(.79,1.08,1.24);
""",-500,-290,C=dye,P=p)
        output(emit,'EMISSIVE_COLOR')
        scalar(.015,'BASE_COLOR',81)
        scalar(.82,'ROUGHNESS',246)
        return
    is_stone=slot=='Stone'
    metal=slot=='Bronze'
    kind=dict(Carving='Timber',Lacquer='Lacquer',Stone='Limestone',Bronze='Glaze')[slot]
    scale=dict(Carving=(.22,.33),Lacquer=(.36,.27),Stone=(.295,.31),Bronze=(.81,.72))[slot]
    uv=code('Local grain','return UV*float2(%s,%s);'%scale,-1677,96,2,
            UV=node('TextureCoordinate',-2000,80))
    tex=sample(kind+'_C',-1360,54,uv)
    coarse=sample(kind+'_N',-941,975,uv)
    output(code('Soft relief','return normalize(float3(A.xy*.63,1));',-501,920,A=coarse),'NORMAL')
    weather=code('Wear below the sill and flecks of patina',"""
float3 q=P.xyz*.052;
float vein=sin(q.x*.69+cos(q.y*.77)+q.z*.22)*sin(q.y+.74*q.z+.64*cos(q.x+q.z));
float minerals=vein*.38+G.g-.47;
float foot=1.-smoothstep(4603.,4657.,P.z+minerals*35.);
float patina=smoothstep(-.07,.42,G.b-.49+vein*.34);
float lichen=smoothstep(.29,.81,.42*foot+.99*minerals);
return float4(foot,lichen,patina,minerals);
""",-950,-170,P=p,G=tex,width=4)
    if is_stone:
        body="""
float3 ash=C.rgb*float3(.78,.957,1.04);
float cloud=.67+.81*G.r+.39*W.w-.24*W.z;
return lerp(ash,ash*float3(.54,.81,.36),W.y)*cloud*(1.-.47*W.x);
"""
    elif metal:
        body="""
return lerp(C.rgb*(.80+G.r),float3(.069,.205,.16),.40*W.z);
"""
    else:
        body="""
float3 board=C.rgb*float3(1.05,1.05,1.04);
return board*clamp(.39+G.r*1.31+.11*W.w-.09*W.z,.45,1.46);
"""
    color=code(kind+' patina',body,-410,-410,C=dye,G=tex,W=weather)
    output(color,'BASE_COLOR')
    output(code('Scattered daylight',"""
float height=smoothstep(4610.,4810.,P.z)*(1.-smoothstep(5010.,5220.,P.z));
return C.rgb*(float3(.067,.089,.109)+float3(.03,.07,.083)*height);
""",-409,146,C=color,P=p),'EMISSIVE_COLOR')
    gloss=code('Surface variation','return saturate(%s+.16*R-.12*W.x+.07*W.y);'%(
        .54 if is_stone else .26 if metal else .42),-395,458,1,R=(tex,'A'),W=weather)
    output(gloss,'ROUGHNESS')
    scalar(.32,'SPECULAR',637)
    if metal:scalar(.54,'METALLIC',795)


def make(slot):
    name='Lingguang'+slot
    path=folder+'/M_'+name
    if not graph.al.does_asset_exist(path):
        assert apply,path
        graph.start(name)
        graph.mat.set_editor_property('two_sided',False)
        graph.mat.set_editor_property('used_with_instanced_static_meshes',True)
        surface(slot)
        graph.finish()
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and mat.get_editor_property('used_with_instanced_static_meshes')
    assert not mat.get_editor_property('two_sided')
    return mat

mats={k:make(k) for k in ('Carving','Lacquer','Stone','Bronze','Sky','Silk')}
check_sculpture(src,folder,names,mats,info,apply,'JC_LINGGUANG')
u.log('JC_LINGGUANG_OK apply=%d'%int(apply))
