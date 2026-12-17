"""Separate the young pads' contact shadows in the north pool. Keep Anpu intact."""
from pathlib import Path
import re
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import anpu_import as bank
import surface_materials as g

pads=[tuple(map(int,m)) for m in re.findall(r'{(-?\d+), (\d+), (\d+)}',bank.header)]
assert len(pads)==3 and all(7<=r<=16 for _,_,r in pads)
# Use the same shore frame and reed occlusion as Anpu. Keep the occlusion
# for separate leaves local so that open water reappears in the gaps.
prefix=bank.fringe.split('float2 lee=')[0]
footprints='\n'.join(
    f'    distanceToLeaf=min(distanceToLeaf,length(localLeaf-float2({x}.,{y}.))-{r}.*leafSize);'
    for x,y,r in pads)
contact=prefix+"""
reed=max(reed,1.-smoothstep(.12,1.17,dot(bankRoot,bankRoot)));
float2 localLeaf=shoreLocal-float2(.61*site.z,0.);
[branch] if(abs(localLeaf.x)<57. && abs(localLeaf.y-85.)<43.)
{
    float leafSize=.81+.002*site.z;
    float distanceToLeaf=100.;
"""+footprints+"""
    float seal=1.-smoothstep(-2.1,4.4,distanceToLeaf);
    float fringeShade=1.-smoothstep(-1.,10.,distanceToLeaf);
    pad=max(pad,.59*seal+.22*fringeShade);
}
"""
name=bank.north.folder+'/M_LianmaiWater'
if not g.al.does_asset_exist(name):
    assert '-jincilianmaiapply' in u.SystemLibrary.get_command_line().lower().split()
    g.mat=g.al.duplicate_asset(bank.path,name)
    assert g.mat and g.mat!=bank.mat
    edits=[n for n in g.mel.get_material_expressions(g.mat)
           if isinstance(n,u.MaterialExpressionCustom) and bank.fringe in n.get_editor_property('code')]
    assert len(edits)==1
    node=edits[0]
    node.set_editor_property('code',node.get_editor_property('code').replace(bank.fringe,contact))
    assert g.al.save_loaded_asset(g.mat,False)
mat=u.load_asset(name)
assert mat and mat!=bank.mat and not mat.get_editor_property('tangent_space_normal')
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
# Some nodes share the same expression. Compare the entire multiset.
assert sorted(codes)==sorted(c.replace(bank.fringe,contact) for c in bank.codes)
assert sum(contact+bank.mark in c for c in codes)==1
assert not any(bank.fringe in c for c in codes)
textures=[n.get_editor_property('texture') for n in nodes if isinstance(n,u.MaterialExpressionTextureObject)]
assert sorted(t.get_path_name() for t in textures)==sorted(t.get_path_name() for t in bank.textures)
assert 'Reeds' in map(str,g.mel.get_scalar_parameter_names(mat))
u.log('JC_LIANMAI_ASSET groups=8 pads=24 contact=3 atlas=2048x512')
