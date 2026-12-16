"""Import only the missing stair mesh. Its collision stays on the map cubes."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincigongjiapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Gongji'
src=root/'Saved/Gongji/mesh'
names=['GongjiFlight']
info=sculpture_manifest(src,folder,names,apply)
stone=u.load_asset('/Game/Yurun/M_YurunStone')
assert isinstance(stone,u.Material)
check_sculpture(src,folder,names,{'Stone':stone},info,apply,'JC_GONGJI_ASSET')
mesh=u.load_asset(folder+'/SM_GongjiFlight')
box=mesh.get_bounding_box()
assert abs(box.min.z+742)<.1 and 4<box.max.z<7
assert abs(box.min.y+2.6)<.1 and abs(box.max.y-1500)<1
assert mesh.get_num_sections(0)==1 and mesh.get_num_triangles(0)==18196
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)

original=u.load_asset('/Game/Baijie/SM_BaijieFlight')
assert original.get_num_sections(0)==mesh.get_num_sections(0)
old=original.get_bounding_box()
for p,q in ((old.min,box.min),(old.max,box.max)):
    assert max(abs(p.x-q.x),abs(p.y-q.y),abs(p.z-q.z))<.16
u.log(f'JC_GONGJI_ASSET apply={int(apply)} original={original.get_num_triangles(0)} new={mesh.get_num_triangles(0)} collision=0')
