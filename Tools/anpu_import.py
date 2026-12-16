"""North bank reed contact and sheltered pad ripples. Keep the original autumn water intact."""
from pathlib import Path
import re
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import xingying_import as north
import surface_materials as g

header=(root/'Source/JinCi/NorthBank.h').read_text()
sites=[tuple(map(int,m)) for m in re.findall(r'{(-?\d+), (-?\d+), (\d+), (\d+), (-?1)}',header)]
assert len(sites)==8
for i,(x,y,width,height,drift) in enumerate(sites):
    assert (1 if i<4 else -1)*y in range(710,740)
    assert abs(x)+width<1490 and 30<=height<=80 and 30<=width<=95
    if i%4:
        assert x-sites[i-1][0]>2*max(width,sites[i-1][2])+80


def select(row):
    if len(row)==1:
        x,y,w,_,drift=row[0]
        return f'float4({x}.,{y}.,{w}.,{drift}.)'
    split=len(row)//2
    edge=(row[split-1][0]+row[split][0])*.5
    return f'(q.x<{edge}?{select(row[:split])}:{select(row[split:])})'


# A sector contains at most one bed. The contact masks are zero before any
# sector boundary, so the shader only evaluates one root and one pad patch.
fringe=f"""
float4 site=q.y>0.?{select(sites[:4])}:{select(sites[4:])};
float2 shoreLocal=(q-site.xy)*float2(site.w,-sign(site.y));
float s=shoreLocal.x/site.z;
float2 bankRoot=float2(s*.82,(shoreLocal.y-15.*saturate(s*s))/27.);
float2 lee=(shoreLocal-float2(.61*site.z,83.))/float2(50.,34.);
reed=max(reed,1.-smoothstep(.12,1.17,dot(bankRoot,bankRoot)));
pad=max(pad,1.-smoothstep(.09,1.15,dot(lee,lee)));
"""
mark='return float4(bank,lily,Vegetation*reed,Vegetation*pad);'
path=north.folder+'/M_AnpuWater'
if not g.al.does_asset_exist(path):
    assert '-jincianpuapply' in u.SystemLibrary.get_command_line().lower().split()
    g.M,g.folder=north.folder,'/Game/Courtyard'
    g.start('AnpuWater')
    g.mat.set_editor_property('two_sided',False)
    north.autumn.halls.sky.base.water(sky_override=north.reflection)
    candidates=[n for n in g.mel.get_material_expressions(g.mat)
                if isinstance(n,u.MaterialExpressionCustom) and mark in n.get_editor_property('code')]
    assert len(candidates)==1
    node=candidates[0]
    node.set_editor_property('code',node.get_editor_property('code').replace(mark,fringe+mark))
    g.finish()
mat=u.load_asset(path)
assert mat and mat!=north.mat and not mat.get_editor_property('tangent_space_normal')
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
for token in [fringe+mark,north.trees,'padNormal','pillarDist','refract(','ProfileSampler','stir*max(D.z,D.w)']:
    assert sum(token in c for c in codes)==1,token
textures=[n.get_editor_property('texture') for n in nodes if isinstance(n,u.MaterialExpressionTextureObject)]
assert textures.count(north.atlas)==1 and len(textures)==len(north.textures)
assert 'Reeds' in map(str,g.mel.get_scalar_parameter_names(mat))
u.log('JC_ANPU_ASSET groups=8 pads=24 atlas=2048x512')
