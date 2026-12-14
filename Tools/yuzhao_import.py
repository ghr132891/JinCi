"""JinCi detail court. -JinCiYuzhaoApply creates missing art assets once.
Run again without the flag in a fresh editor commandlet for readback.
"""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest, check_sculpture
from atelier_materials import SWATCHES,make
from yuzhao_water import FOLDER,make_water
import surface_materials as graph

apply='-jinciyuzhaoapply' in u.SystemLibrary.get_command_line().lower()
src=root/'Saved/Yuzhao/mesh'
names=['YuZhao'+s for s in ('Piers','Rails','Deck','Bank','Lilies')]
info=sculpture_manifest(src,FOLDER,names,apply)


def weathered(name,texture,stone=False):
    path=FOLDER+'/M_'+name
    if u.EditorAssetLibrary.does_asset_exist(path):
        mat=u.load_asset(path)
        assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
        return mat
    assert apply,path
    graph.M=FOLDER
    graph.start(name)
    graph.mat.set_editor_property('two_sided',False)
    dye=graph.node('VertexColor',-1170,-355)
    pos=graph.node('WorldPosition',-1170,-120)
    coord=graph.node('TextureCoordinate',-1680,226)
    uv=graph.code('Surface grain','return UV * '+('.24;' if stone else 'float2(.235,.43);'),
                  -1420,226,2,UV=coord)
    tex=graph.sample(texture+'_C',-1140,215,uv)
    normal=graph.sample(texture+'_N',-1140,566,uv)
    graph.output(normal,'NORMAL')
    if stone:
        coarse=graph.code('Larger strata','return float2(.29*UV.x+.17*UV.y,-.17*UV.x+.29*UV.y);',
                          -1050,-752,2,UV=uv)
        large=graph.sample(texture+'_C',-731,-691,coarse)
        rgb=graph.code('Limestone, sediment and lichen',"""
float air=sin(dot(P.xy,float2(.0147,.0193))+P.z*.012)+.63*cos(P.x*.009-P.y*.007+P.z*.029);
float iron=(Grain.r-.51)*.72+(Macro.g-.52)*.65;
float wet=1.-smoothstep(-280.,-56.,P.z+air*44.+144.*iron);
float lichen=smoothstep(.42,.82,.44*wet+air*.17-iron*1.62);
float3 tint=Dye.rgb*float3(1.,1.045,1.102)*clamp(.991+.061*air+iron*1.31,.47,1.36);
return tint*lerp(1.,.71,wet)*lerp(float3(1.,1.,1.),float3(.44,.62,.36),lichen);
""",-450,-272,Dye=dye,P=pos,Grain=tex,Macro=large)
        graph.output(graph.code('Water polished grain',"""
return lerp(.39,.67,smoothstep(-120.,144.,P.z))+.13*(R-.5);
""",-451,116,1,P=pos,R=(tex,'A')),'ROUGHNESS')
    else:
        rgb=graph.code('Oxide wash over worn timber',"""
float grain=clamp(1.+1.16*(Grain.r-.51)+.07*cos(P.z*.18+P.x*.027-P.y*.05),.61,1.34);
float split=smoothstep(.64,.86,Grain.g)*.28;
return lerp(Dye.rgb*grain,float3(.38,.204,.093),split);
""",-450,-228,P=pos,Grain=tex,Dye=dye)
        graph.output(graph.code('Warm timber bounce','return RGB*float3(.113,.094,.076);',
                                -265,468,RGB=rgb),'EMISSIVE_COLOR')
        graph.output(graph.code('Worn lacquer','return .33+R*.32;',-382,135,1,R=(tex,'A')),'ROUGHNESS')
    graph.output(rgb,'BASE_COLOR')
    graph.scalar(.32,'SPECULAR',314)
    graph.finish()
    return graph.mat


SWATCHES.update({
    'M_YuZhaoBronze':(True,.51,.43,"""
float3 q=ST*.18+.19*cos(ST.yzx*.46);
float w=.5+.166*dot(sin(q),cos(q.zxy));
float oxide=smoothstep(.67,.85,w);
return float4(lerp(Dye.rgb*(1.24-.21*w),float3(.092,.187,.136),.73*oxide),.32+.15*w+.14*oxide);
"""),
    'M_YuZhaoLeaf':(True,0.,.29,"""
float3 q=ST*.17+.25*cos(ST.zxy*.22);
float mottling=.5+.166*dot(sin(q),cos(q.zxy));
float glint=smoothstep(.76,.92,mottling);
return float4(Dye.rgb*(.92+.24*mottling),.52+.09*mottling-.22*glint);
""")})
mats={'Stone':weathered('YuZhaoStone','Limestone',True),
      'Wood':weathered('YuZhaoWood','Timber'),
      'Paint':weathered('YuZhaoPaint','Lacquer'),
      'Metal':make('M_YuZhaoBronze',apply,folder=FOLDER),
      'Leaf':make('M_YuZhaoLeaf',apply,folder=FOLDER,double_sided=True)}
assert mats['Leaf'].get_editor_property('two_sided')
water=make_water(apply)
check_sculpture(src,FOLDER,names,mats,info,apply,'JC_YUZHAO')
u.log('JC_YUZHAO import=ok water='+water.get_path_name())
