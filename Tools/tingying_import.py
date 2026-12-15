"""-JinCiTingyingApply builds only missing assets. Omit for readback."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest, check_sculpture
from tingying_water import FOLDER, make_water
import surface_materials as graph

apply='-jincitingyingapply' in u.SystemLibrary.get_command_line().lower()
src=root/'Saved/Tingying/mesh'
names=['TingyingBank','TingyingLilies']
info=sculpture_manifest(src,FOLDER,names,apply)


def bank(tint,p):
    coord=graph.node('TextureCoordinate',-1860,226)
    uv=graph.code('Riven face','return UV*.27;',-1620,226,2,UV=coord)
    tex=graph.sample('Limestone_C',-1330,215,uv)
    normal=graph.sample('Limestone_N',-920,650,uv)
    graph.output(normal,'NORMAL')
    coarse=graph.code('Bedding planes','return float2(.31*UV.x+.19*UV.y,-.17*UV.x+.21*UV.y);',
                      -1370,-729,2,UV=uv)
    large=graph.sample('Limestone_C',-978,-715,coarse)
    tide=graph.node('ScalarParameter',-1430,-260,parameter_name='Waterline',default_value=125.)
    wet=graph.code('Capillary edge and old high-water mark',"""
float fine=Grain.r-.51;
float coarse=Macro.g-.51;
float stain=19.*fine+33.*coarse+sin(P.x*.07+P.y*.083)*1.9;
float fresh=1.-smoothstep(.2,12.,P.z-Level+stain*.45);
float soaked=1.-smoothstep(92.,150.,P.z+stain);
float salt=1.-smoothstep(.2,2.9,abs(P.z-129.+stain*.26));
return float3(fresh,soaked,salt);
""",-849,130,P=p,Grain=tex,Macro=large,Level=tide)
    rgb=graph.code('Silt, lime and moss',"""
float wav=sin(.032*P.x+.019*P.y+P.z*.042)+.62*cos(P.x*.063-P.y*.038+P.z*.011);
float patina=.91*(Grain.g-.51)+1.23*(Macro.r-.52);
float lichen=smoothstep(.29,.62,Wet.y*.38+.158*wav-patina*1.72);
float3 tint=Dye.rgb*float3(1.04,1.066,1.12)*clamp(1.17+.069*wav+1.71*patina,.53,1.56);
tint*=lerp(float3(1.,1.,1.),float3(.45,.69,.33),lichen);
return (tint+float3(.055,.046,.032)*Wet.z)*(1.-.4*Wet.x-.12*Wet.y);
""",-510,-339,Dye=tint,P=p,Grain=tex,Macro=large,Wet=wet)
    graph.output(rgb,'BASE_COLOR')
    graph.output(graph.code('Soft mineral bounce','return RGB*float3(.072,.083,.088);',
                            -292,-44,RGB=rgb),'EMISSIVE_COLOR')
    graph.output(graph.code('Wet grain','return .72-.32*Wet.x-.096*Wet.y+.14*(R-.5);',
                            -427,245,1,Wet=wet,R=(tex,'A')),'ROUGHNESS')
    graph.scalar(.32,'SPECULAR',476)


def foliage(tint,p):
    blade=graph.code('Cuticle light and chlorophyll',"""
float3 q=P*.32+.32*cos(P.zxy*.48);
float stipple=.5+.166*dot(sin(q),cos(q.zxy));
float wax=smoothstep(.73,.91,stipple);
float pale=smoothstep(.18,.51,Dye.b);
float3 green=Dye.rgb*float3(1.08,1.25,1.13);
return lerp(green,Dye.rgb*1.08,pale)*(.9+.32*stipple+.055*wax);
""",-645,-415,P=p,Dye=tint)
    graph.output(blade,'BASE_COLOR')
    graph.output(graph.code('Thin petals and leaf scatter',"""
float petal=smoothstep(.18,.61,RGB.b);
return RGB*(float3(.181,.206,.147)+petal*float3(.365,.276,.288));
""",-352,-137,RGB=blade),'EMISSIVE_COLOR')
    graph.output(graph.code('Water-retaining blades',"""
return .39+.21*smoothstep(.18,.57,RGB.b)+.054*cos(.93*P.x+1.73*P.y+.84*P.z);
""",-409,145,1,RGB=blade,P=p),'ROUGHNESS')
    graph.scalar(.34,'SPECULAR',380)


def make(name,builder,two_sided):
    path=FOLDER+'/M_'+name
    if u.EditorAssetLibrary.does_asset_exist(path):
        mat=u.load_asset(path)
        assert isinstance(mat,u.Material) and mat.get_editor_property('two_sided')==two_sided
        return mat
    assert apply,path
    graph.M=FOLDER
    graph.folder='/Game/Courtyard'
    graph.start(name)
    graph.mat.set_editor_property('two_sided',two_sided)
    builder(graph.node('VertexColor',-1780,-404),graph.node('WorldPosition',-1780,-126))
    graph.finish()
    return graph.mat


mats={'Stone':make('TingyingStone',bank,False),
      'Wood':u.load_asset('/Game/Yuzhao/M_YuZhaoWood'),
      'Leaf':make('TingyingLeaf',foliage,True)}
assert mats['Wood']
water=make_water(apply)
check_sculpture(src,FOLDER,names,mats,info,apply,'JC_TINGYING')
for n in names:
    mesh=u.load_asset(FOLDER+'/SM_'+n)
    geom=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for kind in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not geom.get_editor_property(kind),(n,kind)
u.log('JC_TINGYING import=ok water='+water.get_path_name())
