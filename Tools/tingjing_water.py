"""Create a separate east-pool material or verify its registered planting sites."""
from pathlib import Path
import re

import unreal as u

lib, mel = u.EditorAssetLibrary, u.MaterialEditingLibrary
source = '/Game/Tanwen/M_TanwenWater'
target = '/Game/Tingjing/M_TingjingWater'
apply = '-jincitingjingapply' in u.SystemLibrary.get_command_line().lower().split()
contact = 'Five lily groups, corners and the reed beds'
light = 'Soft meniscus, wet stems and grazing light'
bounds = 'World centre and half sizes in cm'
slope = 'Surface slope with quiet margins and scattering at stems'


def expressions(mat):
    nodes = mel.get_material_expressions(mat)
    tagged = {n.get_editor_property('description'): n for n in nodes
              if isinstance(n, u.MaterialExpressionCustom)}
    pos, = [n for n in nodes if isinstance(n, u.MaterialExpressionWorldPosition)]
    return tagged[contact], tagged[light], tagged[slope], pos, tagged[bounds]


def textures(mat):
    return sorted(n.get_editor_property('texture').get_path_name() for n in mel.get_material_expressions(mat)
                  if isinstance(n, (u.MaterialExpressionTextureSample, u.MaterialExpressionTextureObject))
                  and n.get_editor_property('texture'))


root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
cpp = (root/'Source/JinCi/GardenLife.cpp').read_text(encoding='utf-8')
layout = cpp.split('void LaneRushes(double Sign)', 1)[1].split('};', 1)[0]
pairs = [tuple(map(int,re.findall(r'-?\d+',s))) for s in re.findall(r'\{(-\d+,[^{}]+)\}',layout)]
assert len(pairs)==8 and all(len(pair)==6 for pair in pairs)
field = """
// Measure from world-space root positions, in centimetres.
if(abs(P.y)<840.)
{
    float maskLane=0.;
"""
reflection = """
if(abs(PondPosition.y)<1010. && Wave.w<5.)
{
    float coverLane=0.;
    float tintLane=0.;
    float runLane=max(.001,dot(R.xy,R.xy));
    float2 sideLane=float2(-R.y,R.x)*rsqrt(runLane);
"""
for x,y,h,a,b,c in pairs:
    assert -14500<x<-11000 and -14500<a<-11000 and 709<min(y,b)<=max(y,b)<810
    pair = f'float3({x}.,{y}.,{h}.) : float3({a}.,{-b}.,{c}.)'
    field += """
    {
        float3 siteLane=Box.y>0. ? """+pair+""";
        float2 diffLane=P.xy-siteLane.xy;
        float radiusLane=18.+.38*siteLane.z;
        maskLane=max(maskLane,1.-smoothstep(.04,1.,dot(diffLane,diffLane)/(radiusLane*radiusLane)));
    }
"""
    reflection += """
    {
        float3 siteLane=PondBounds.y>0. ? """+pair+""";
        float2 deltaLane=siteLane.xy-PondPosition.xy;
        float travelLane=dot(deltaLane,R.xy)/runLane;
        float levelLane=max(0.,travelLane*R.z)/siteLane.z;
        float offsetLane=dot(deltaLane,sideLane)+siteLane.z*.10*levelLane*sin(.03*siteLane.x+Wave.x*8.);
        float spreadLane=abs(offsetLane)/(8.+.23*siteLane.z);
        float stemLane=(1.-smoothstep(.15,.42,spreadLane))*(1.-smoothstep(.6,1.08,levelLane));
        float fanLane=(1.-smoothstep(.19,1.22,spreadLane))*(1.-smoothstep(.20,.72,levelLane));
        float hitLane=max(stemLane,fanLane)*smoothstep(0.,5.,travelLane)*(1.-smoothstep(115.,215.,travelLane));
        coverLane=max(coverLane,hitLane);
        tintLane=max(tintLane,hitLane*saturate(.24+.74*levelLane+.31*spreadLane+Wave.x*5.));
    }
"""
field += """
    reed=max(reed,maskLane);
}
"""
reflection += """
    float3 hueLane=lerp(float3(.015,.022,.008),float3(.095,.133,.034),tintLane);
    reflected=lerp(reflected,hueLane,.84*coverLane*(1.-smoothstep(1.,5.,Wave.w)));
}
"""
original = u.load_asset(source)
assert original and not original.get_editor_property('tangent_space_normal')
old = [node.get_editor_property('code') for node in expressions(original)[:3]]
end = 'return float4(bank,lily,Vegetation*reed,Vegetation*pad);'
start = 'float3 reflected=Image.rgb*lerp(float3(.89,.97,1.03),float3(.64,.84,.93),v*v);'
band = 'float endBand=smoothstep(Box.z-185.,Box.z-145.,q.x);'
assert all(code.count(key)==1 for code,key in zip(old,(end,start,band)))
# D.z already includes vegetation contact. Let its derivative perturb
# the inner margin as well as the planted eastern end.
expected = [old[0].replace(end,field+end),old[1].replace(start,start+reflection),
            old[2].replace(band,band+'\nendBand=max(endBand,1.-smoothstep(110.,152.,Box.w+sign(Box.y)*q.y));')]
fresh = not lib.does_asset_exist(target)
assert apply or not fresh
mat = lib.duplicate_asset(source,target) if fresh else u.load_asset(target)
assert mat and mat!=original
mask,mirror,normal,pos,box = expressions(mat)
if fresh:
    pins = list(mirror.get_editor_property('inputs'))
    for name in ('PondPosition','PondBounds'):
        pin = u.CustomInput()
        pin.set_editor_property('input_name',name)
        pins.append(pin)
    mirror.set_editor_property('inputs',pins)
    assert mel.connect_material_expressions(pos,'',mirror,'PondPosition')
    assert mel.connect_material_expressions(box,'',mirror,'PondBounds')
    for node,code in zip((mask,mirror,normal),expected):
        node.set_editor_property('code',code)
    assert lib.save_loaded_asset(mat,False)
assert [n.get_editor_property('code') for n in expressions(mat)[:3]]==expected
assert [n.get_editor_property('code') for n in expressions(original)[:3]]==old
assert textures(mat)==textures(original) and len(textures(mat))==9
assert {f'Lianqu{i}' for i in range(5)} | {'PoolBox'} <= set(map(str,mel.get_vector_parameter_names(mat)))
assert 'RangeProfile' in map(str,mel.get_texture_parameter_names(mat))
u.log(f'JC_TINGJING_ASSET fresh={int(fresh)} sites={2*len(pairs)} textures=9 material={mat.get_name()}')
