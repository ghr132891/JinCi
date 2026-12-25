"""Import missing gallery cypresses. Verify the replacement against the source mesh."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

flags=set(u.SystemLibrary.get_command_line().lower().split())
shoots=bool({'-jincishushaoapply','-jincishushaocheck'} & flags)
north=shoots or bool({'-jincizhongbaiapply','-jincizhongbaicheck'} & flags)
xizhen=bool({'-jincixizhenapply','-jincixizhencheck'} & flags)
assert not (xizhen and north)
series='Xizhen' if xizhen else 'Shushao' if shoots else 'Zhongbai' if north else 'Langbai'
apply=f'-jinci{series.lower()}apply' in flags
src=root/'Saved'/series/'mesh'
folder='/Game/'+series
names=[series+'_1_1'] if north else ['Langbai_0_0','Langbai_1_0']
old_paths=['/Game/Zhongbai/SM_Zhongbai_1_1'] if shoots else ['/Game/Baixi/SM_Baixi_1_1'] if north else ['/Game/Xibai/SM_Xibai_0_0_2','/Game/Baixi/SM_Baixi_1_0']
counts=[49686] if north else [26586,52010]
old_counts=[49686] if shoots else [51422] if north else [29384,58768]
if xizhen:
    names=['Xizhen_0_0']
    old_paths=['/Game/Langbai/SM_Langbai_0_0']
    counts,old_counts=[30410],[26586]
info=sculpture_manifest(src,folder,names,apply)
mats={'Bark':u.load_asset('/Game/Detail/Materials/M_Bark'),
      'Spray':u.load_asset('/Game/Baixi/M_BaixiTips')}
assert all(mats.values())
check_sculpture(src,folder,names,mats,info,apply,f'JC_{series.upper()}_IMPORT')
for i,name in enumerate(names):
    tree=u.load_asset(folder+'/SM_'+name)
    old=u.load_asset(old_paths[i])
    assert tree and old
    assert tree.get_num_sections(0)==2 and tree.get_num_triangles(0)==counts[i]
    assert old.get_num_triangles(0)==old_counts[i]
    assert [str(slot.material_slot_name) for slot in tree.static_materials]==['Bark','Spray']
    for j in range(2):
        assert tree.get_material(j)==old.get_material(j)
    hull=tree.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not hull.get_editor_property(key)
    box=tree.get_bounding_box()
    assert box.min.z>110 and (box.min.y>3700 if north else box.max.y< -3700)
u.log(f'JC_{series.upper()}_OK apply={int(apply)} sectors={len(names)} trees={4 if xizhen else 7 if north else 12} triangles={sum(counts)} collision=0')
