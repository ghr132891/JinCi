"""Import only the revised near sector. Preserve the original shore and its materials."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
from mesh_io import sculpture_manifest, check_sculpture

args = u.SystemLibrary.get_command_line().split()
edition = 'Jiaodun' if any(a in args for a in ('-JinCiJiaodunApply','-JinCiJiaodunCheck')) else 'Yanan'
if any(a in args for a in ('-JinCiBeidunApply','-JinCiBeidunCheck')):
    edition='Beidun'
apply = f'-JinCi{edition}Apply' in args
source = root/'Saved'/edition/'mesh'
folder = '/Game/Chuiman/'+edition
sector = '3' if edition=='Beidun' else '1'
names = [edition+sector]
original = u.load_asset('/Game/Chuiman/SM_Chuiman'+sector)
materials = {str(slot.material_slot_name): original.get_material(i) for i,slot in enumerate(original.static_materials)}
assert list(materials) == ['Stone','Leaf','Wood'] and materials['Leaf'].get_name() == 'M_ChuimanLeaf'
info = sculpture_manifest(source, folder, names, apply)
check_sculpture(source, folder, names, materials, info, apply, 'JC_YANAN')
mesh = u.load_asset(folder+'/SM_'+names[0])
assert [str(s.material_slot_name) for s in mesh.static_materials] == list(materials)
assert mesh.get_num_sections(0) == 3
box = mesh.get_bounding_box()
old = original.get_bounding_box()
if edition in ('Jiaodun','Beidun'):
    assert abs(box.max.x-3006.)<.2 and old.max.x<2971.
    assert abs(box.max.y-old.max.y)<.2 and abs(box.max.z-old.max.z)<.2
else:
    assert (box.max-old.max).length()<.2
assert (box.min-old.min).length()<.2
delta = mesh.get_num_triangles(0)-original.get_num_triangles(0)
assert delta == (606 if edition=='Beidun' else 726 if edition=='Jiaodun' else 120),delta
agg = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(key)
u.log(f'JC_{edition.upper()}_OK apply={int(apply)} tris={mesh.get_num_triangles(0)} delta={delta} collision=0')
