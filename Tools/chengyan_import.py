"""Validate one additive timber kit without editing the original gallery."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincichengyanapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Chengyan/mesh'
folder='/Game/Chengyan'
names=['Chengyan']
mats={'Timber':u.load_asset('/Game/Detail/Materials/M_Timber')}
assert mats['Timber']
info=sculpture_manifest(src,folder,names,apply)
check_sculpture(src,folder,names,mats,info,apply,'JC_CHENGYAN_ASSET')
old=u.load_asset('/Game/Detail/Geometry/SM_North_Gallery')
mesh=u.load_asset(folder+'/SM_Chengyan')
assert old and mesh and old!=mesh
assert mesh.get_num_triangles(0)==12804 and mesh.get_num_sections(0)==1
b=mesh.get_bounding_box()
assert b.min.z>575 and b.max.z<825
assert abs(b.min.x+5350)<.1 and abs(b.max.x-5350)<.1
assert b.min.y>-372 and b.max.y<372
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)
u.log('JC_CHENGYAN_ASSET pairs=15 rafters=342 triangles=12804')
