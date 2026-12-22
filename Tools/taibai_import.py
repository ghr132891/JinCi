"""Import the terrace crown with the same materials and no collision."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincitaibaiapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Taibai/mesh'
folder='/Game/Taibai'
name='Taibai'
info=sculpture_manifest(src,folder,[name],apply)
old=u.load_asset('/Game/Linglan/SM_Linglan')
assert old and old.get_num_triangles(0)==73460
mats={str(slot.material_slot_name):old.get_material(j) for j,slot in enumerate(old.static_materials)}
assert list(mats)==['Bark','Spray'] and all(mats.values())
check_sculpture(src,folder,[name],mats,info,apply,'JC_TAIBAI_IMPORT')
mesh=u.load_asset(folder+'/SM_'+name)
assert mesh.get_num_triangles(0)==72180 and mesh.get_num_sections(0)==2
assert all(mesh.get_material(j)==old.get_material(j) for j in range(2))
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(key)
u.log(f'JC_TAIBAI_OK apply={int(apply)} trees=10 collision=0')
