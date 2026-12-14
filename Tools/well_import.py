"""Run under UE with -JinCiImportRafters. Only -JinCiWellApply adds missing art."""
import sys
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import check_sculpture,sculpture_manifest
import surface_materials as graph
from surface_materials import node,code,output,sample,scalar
from well_water import pool,load_bakes

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportrafters' in flags
apply='-jinciwellapply' in flags
folder=graph.M='/Game/Well'
src=root/'Saved/Well/mesh'
names=['Well'+s for s in ('Enclosure','Bent','Lamp','Water')]
info=sculpture_manifest(src,folder,names,apply)
textures=load_bakes(src,folder,apply)


def surface(slot):
    dye=node('VertexColor',-1450,-350)
    p=node('WorldPosition',-1450,490)
    if slot in ('Glow','Sky'):
        # Luminous silk vs the cool high slits. A mottled pane leaves the
        # outline of the lantern lattice readable from across the shaft.
        glow=slot=='Glow'
        tint='float3(3.4,2.12,1.45)' if glow else 'float3(.93,1.35,1.58)'
        emit=code('Lantern silk' if glow else 'Light through the shutters',"""
float falloff=.74+.26*cos(P.x*.022-P.y*.025+P.z*.016);
float fleck=.98+.061*sin(P.z*.131+P.x*.2)*cos(P.y*.61-P.z*.53);
return C.rgb*fleck*falloff*"""+tint+""";
""",-500,-290,C=dye,P=p)
        output(emit,'EMISSIVE_COLOR')
        scalar(.015,'BASE_COLOR',81)
        scalar(.82,'ROUGHNESS',246)
        return
    is_stone=slot=='Stone'
    metal=slot=='Bronze'
    kind=dict(Carving='Timber',Lacquer='Lacquer',Stone='Limestone',Bronze='Glaze')[slot]
    scale=dict(Carving=(.32,.175),Lacquer=(.36,.27),Stone=(.295,.31),Bronze=(.81,.72))[slot]
    uv=code('Local grain','return UV*float2(%s,%s);'%scale,-1677,96,2,
            UV=node('TextureCoordinate',-2000,80))
    tex=sample(kind+'_C',-1360,54,uv)
    coarse=sample(kind+'_N',-941,975,uv)
    output(code('Soft relief','return normalize(float3(A.xy*.63,1));',-501,920,A=coarse),'NORMAL')
    weather=code('Tide line, mineral deposits and wear',"""
float3 q=P.xyz*.046;
float vein=sin(q.x*.69+cos(q.y*.77)+q.z*.22)*sin(q.y+.74*q.z+.64*cos(q.x+q.z));
float minerals=vein*.43+G.g-.47;
float track=pow(saturate(.55+.4*cos((q.x+q.y)*3.+.27*sin(q.z*3.))+.4*G.r-.17),4.);
float wet=1.-smoothstep(3740.,3908.,P.z+minerals*76.-54.*track);
float dark=smoothstep(-.16,.34,G.b-.5+vein*.26);
float lichen=smoothstep(.26,.81,.52*wet+.94*minerals+.14*track);
return float4(wet,lichen,dark,minerals);
""",-950,-170,P=p,G=tex, width=4)
    if is_stone:
        body="""
float3 ash=C.rgb*float3(.78,.957,1.04);
float cloud=.67+.81*G.r+.39*W.w-.24*W.z;
return lerp(ash,ash*float3(.54,.81,.36),W.y)*cloud*(1.-.47*W.x);
"""
    elif metal:
        body="""
return lerp(C.rgb*(.80+G.r),float3(.069,.235,.17),.53*W.z);
"""
    else:
        body="""
float3 board=C.rgb*float3(1.05,1.05,1.04);
return board*clamp(.39+G.r*1.31+.11*W.w-.09*W.z,.45,1.46);
"""
    color=code(kind+' patina',body,-410,-410,C=dye,G=tex,W=weather)
    output(color,'BASE_COLOR')
    output(code('Lower court fill',"""
float lower=1.-smoothstep(3700.,4190.,P.z);
float haze=.83+.17*cos(P.x*.013+P.y*.02);
float r=P.x*.044+P.y*.051;
float w=sin(r+T*.68+cos(P.z*.09-T*.77))+cos(.046*P.z+2.*r-T*.57);
float caustic=pow(saturate(1.-abs(w)*.8),3.)*(1.-smoothstep(3740.,3860.,P.z));
return C.rgb*(float3(.041,.067,.079)+float3(.014,.109,.13)*lower*haze+float3(.06,.28,.29)*caustic);
""",-409,146,C=color,P=p,T=node('Time',-812,519)),'EMISSIVE_COLOR')
    gloss=code('Surface variation','return saturate(%s+.16*R-.21*W.x+.07*W.y);'%(
        .54 if is_stone else .26 if metal else .42),-395,458,1,R=(tex,'A'),W=weather)
    output(gloss,'ROUGHNESS')
    scalar(.32,'SPECULAR',637)
    if metal:scalar(.54,'METALLIC',795)


def make(slot):
    name='Well'+slot
    path=folder+'/M_'+name
    if not graph.al.does_asset_exist(path):
        assert apply,path
        graph.start(name)
        graph.mat.set_editor_property('two_sided',False)
        graph.mat.set_editor_property('used_with_instanced_static_meshes',True)
        if slot=='Water':pool(textures)
        else:surface(slot)
        graph.finish()
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and mat.get_editor_property('used_with_instanced_static_meshes')
    assert not mat.get_editor_property('two_sided')
    return mat

mats={k:make(k) for k in ('Carving','Lacquer','Stone','Bronze','Glow','Sky','Water')}
check_sculpture(src,folder,names,mats,info,apply,'JC_WELL')
u.log('JC_WELL_OK apply=%d'%int(apply))
