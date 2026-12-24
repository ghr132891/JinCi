"""Import only the revised near sector. Preserve the original shore and its materials."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
from mesh_io import sculpture_manifest, check_sculpture

args = u.SystemLibrary.get_command_line().split()
apply = '-JinCiYananApply' in args
source = root/'Saved/Yanan/mesh'
folder = '/Game/Chuiman/Yanan'
names = ['Yanan1']
original = u.load_asset('/Game/Chuiman/SM_Chuiman1')
materials = {str(slot.material_slot_name): original.get_material(i) for i,slot in enumerate(original.static_materials)}
assert list(materials) == ['Stone','Leaf','Wood'] and materials['Leaf'].get_name() == 'M_ChuimanLeaf'
info = sculpture_manifest(source, folder, names, apply)
check_sculpture(source, folder, names, materials, info, apply, 'JC_YANAN')
mesh = u.load_asset(folder+'/SM_Yanan1')
assert [str(s.material_slot_name) for s in mesh.static_materials] == list(materials)
assert mesh.get_num_sections(0) == 3
box = mesh.get_bounding_box()
old = original.get_bounding_box()
assert (box.min-old.min).length() < .2 and (box.max-old.max).length() < .2
delta = mesh.get_num_triangles(0)-original.get_num_triangles(0)
assert delta == 120,delta
agg = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(key)
u.log(f'JC_YANAN_OK apply={int(apply)} tris={mesh.get_num_triangles(0)} delta={delta} collision=0')
