"""Import a single tiled cap. Keep the original arch and its camera stops."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincichulanapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Chulan'
src=root/'Saved/Chulan/mesh'
names=['Chulan']
info=sculpture_manifest(src,folder,names,apply)
stone=u.load_asset('/Game/Yurun/M_YurunStone')
assert isinstance(stone,u.Material)
check_sculpture(src,folder,names,{'Stone':stone},info,apply,'JC_CHULAN_ASSET')
mesh=u.load_asset(folder+'/SM_Chulan')
box=mesh.get_bounding_box()
assert abs(box.min.z+2)<.1 and 83<box.max.z<85
assert 271<box.max.x<272 and 72<box.max.y<73
assert mesh.get_num_sections(0)==1 and 59000<mesh.get_num_triangles(0)<61000
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)
u.log(f'JC_CHULAN_ASSET apply={int(apply)} collision=0')
