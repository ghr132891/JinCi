"""Import only missing shore sectors. Check them against the original UE mesh."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

args=u.SystemLibrary.get_command_line().lower().split()
vines=any(flag in args for flag in ('-jincichuimanapply','-jincichuiman'))
edition='Chuiman' if vines else 'Fenan'
apply='-jinci'+edition.lower()+'apply' in args
folder='/Game/'+edition
src=root/'Saved'/edition/'mesh'
names=[edition+str(i) for i in range(8)]
info=sculpture_manifest(src,folder,names,apply)
original=u.load_asset('/Game/Taiting/SM_TaitingBank')
mats={str(slot.material_slot_name):original.get_material(i) for i,slot in enumerate(original.static_materials)}
assert set(mats)=={'Stone','Leaf','Wood'} and all(mats.values())
if vines:
    import taiting_import as bank
    leaf=bank.finish('M_ChuimanLeaf',bank.leaf,apply,destination=folder,vines=True)
    code=[n.get_editor_property('code') for n in u.MaterialEditingLibrary.get_material_expressions(leaf)
          if isinstance(n,u.MaterialExpressionCustom)]
    assert any('wind+=ivy' in s for s in code) and any('float veins=' in s for s in code)
    mats['Leaf']=leaf
check_sculpture(src,folder,names,mats,info,apply,'JC_'+edition.upper())
total=0
for name in names:
    mesh=u.load_asset(folder+'/SM_'+name)
    assert mesh.get_num_sections(0)==3
    box=mesh.get_bounding_box()
    assert (box.max-box.min).length()<3600 and box.min.z<-700 and box.max.z>125
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(key)
    total+=mesh.get_num_triangles(0)
expected=225074 if vines else original.get_num_triangles(0)
assert total==expected,(total,expected)
u.log(f'JC_{edition.upper()}_OK apply={int(apply)} pieces=8 triangles={total} collision=0')
