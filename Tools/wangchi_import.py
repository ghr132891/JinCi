"""High-water far bank. Validate and reuse Chengting's three materials."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jinciwangchiapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Wangchi/mesh'
folder='/Game/Wangchi'
names=['WangchiBank']
info=sculpture_manifest(src,folder,names,apply)
old=u.load_asset('/Game/Chengting/SM_ChengtingBank')
mats={str(s.material_slot_name):old.get_material(i) for i,s in enumerate(old.static_materials)}
assert list(mats)==['Stone','Leaf','Wood'] and all(mats.values())
check_sculpture(src,folder,names,mats,info,apply,'JC_WANGCHI')
mesh=u.load_asset(folder+'/SM_WangchiBank')
assert [str(s.material_slot_name) for s in mesh.static_materials]==list(mats)
assert mesh.get_num_sections(0)==3
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(key)
assert 75876<=mesh.get_num_triangles(0)<=75896
box=mesh.get_bounding_box()
assert abs(box.max.z-old.get_bounding_box().max.z)<.1 and box.min.z>-80
u.log(f'JC_WANGCHI_OK apply={int(apply)} triangles={mesh.get_num_triangles(0)} old={old.get_num_triangles(0)} collision=0')
