"""Import only the missing stair mesh. Its collision stays on the map cubes."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture,import_mesh

apply='-jincibaijieapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Baijie'
src=root/'Saved/Baijie/mesh'
names=['BaijieFlight']
info=sculpture_manifest(src,folder,names,apply)
stone=u.load_asset('/Game/Yurun/M_YurunStone')
assert isinstance(stone,u.Material)
check_sculpture(src,folder,names,{'Stone':stone},info,apply,'JC_BAIJIE_ASSET')
mesh=u.load_asset(folder+'/SM_BaijieFlight')
box=mesh.get_bounding_box()
assert abs(box.min.z+742)<.1 and 4<box.max.z<7
assert abs(box.min.y+2.6)<.1 and abs(box.max.y-1500)<1
assert mesh.get_num_sections(0)==1 and 0<mesh.get_num_triangles(0)<30000
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)

# Preserve every other courtyard platform, including the six landing steps.
base=u.load_asset('/Game/Detail/Geometry/SM_Court_Walkways')
materials={str(slot.material_slot_name):base.get_material(i) for i,slot in enumerate(base.static_materials)}
assert all(materials.values())
path=folder+'/SM_BaijieWalkways'
fresh=not u.EditorAssetLibrary.does_asset_exist(path)
assert apply or not fresh
copy=import_mesh(src/'SM_BaijieWalkways.fbx',folder,False) if fresh else u.load_asset(path)
keys=[str(slot.material_slot_name) for slot in copy.static_materials]
assert set(keys)==set(materials) and len(keys)==len(materials),(keys,list(materials))
for i,key in enumerate(keys):
    if fresh:copy.set_material(i,materials[key])
    assert copy.get_material(i)==materials[key]
u.log(f'JC_BAIJIE_ASSET slots={len(keys)} source={base.get_num_triangles(0)} copy={copy.get_num_triangles(0)}')
assert base.get_num_triangles(0)-copy.get_num_triangles(0)==1200
assert copy.get_num_sections(0)==base.get_num_sections(0)
agg=copy.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)
if fresh:assert u.EditorAssetLibrary.save_loaded_asset(copy,False)
u.log(f'JC_BAIJIE_ASSET apply={int(apply)} collision=0 caps=100')
