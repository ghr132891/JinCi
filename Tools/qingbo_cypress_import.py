"""Create the approach cypress with -JinCiQingboApply. Otherwise validate only."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import check_sculpture, sculpture_manifest

apply = '-jinciqingboapply' in u.SystemLibrary.get_command_line().lower()
folder = '/Game/Qingbo'
name = 'QingboCypress'
src = root/'Saved/Qingbo/mesh'
info = sculpture_manifest(src,folder,[name],apply)
mats = {k:u.load_asset('/Game/Qinian/M_Qinian'+k) for k in ('Rind','Spray')}
assert all(mats.values())
assert mats['Spray'].get_editor_property('two_sided')
assert mats['Spray'].get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
check_sculpture(src,folder,[name],mats,info,apply,'JC_QINGBO_CYPRESS')
mesh = u.load_asset(folder+'/SM_'+name)
assert mesh.get_num_sections(0)==2
assert {str(m.material_slot_name) for m in mesh.static_materials}==set(mats)
box = mesh.get_bounding_box()
assert abs(box.min.z)<.12 and abs(box.max.z-1600)<.12
geom = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for kind in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not geom.get_editor_property(kind),kind
u.log('JC_QINGBO_CYPRESS_OK apply='+str(int(apply)))
