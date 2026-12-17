"""Install only a missing gauge, then validate both material bindings and clearance."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jinciqumingapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Quming'
src=root/'Saved/Quming/mesh'
names=['Quming']
info=sculpture_manifest(src,folder,names,apply)
mats={k:u.load_asset('/Game/Quandeng/M_Quandeng'+k) for k in ('Stone','Bronze')}
assert all(isinstance(m,u.Material) for m in mats.values())
check_sculpture(src,folder,names,mats,info,apply,'JC_QUMING_ASSET')
mesh=u.load_asset(folder+'/SM_Quming')
box=mesh.get_bounding_box()
assert (box.min-u.Vector(-28.5,-47.5,-1)).length()<.1
assert (box.max-u.Vector(28.5,47.5,221.5)).length()<.1
assert mesh.get_num_sections(0)==2 and 8646<mesh.get_num_triangles(0)<=8656
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)
u.log(f'JC_QUMING_OK apply={int(apply)} collision=0')
