"""Create missing south-gallery sprays only. Check both cooked mesh sources on readback."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincilangbaiapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Langbai/mesh'
folder='/Game/Langbai'
names=['Langbai_0_0','Langbai_1_0']
info=sculpture_manifest(src,folder,names,apply)
mats={'Bark':u.load_asset('/Game/Detail/Materials/M_Bark'),
      'Spray':u.load_asset('/Game/Baixi/M_BaixiTips')}
assert all(mats.values())
check_sculpture(src,folder,names,mats,info,apply,'JC_LANGBAI_IMPORT')
for i,name in enumerate(names):
    tree=u.load_asset(folder+'/SM_'+name)
    old=u.load_asset(['/Game/Xibai/SM_Xibai_0_0_2','/Game/Baixi/SM_Baixi_1_0'][i])
    assert tree and old
    assert tree.get_num_sections(0)==2 and tree.get_num_triangles(0)==[26586,52010][i]
    assert old.get_num_triangles(0)==[29384,58768][i]
    assert [str(slot.material_slot_name) for slot in tree.static_materials]==['Bark','Spray']
    for j in range(2):
        assert tree.get_material(j)==old.get_material(j)
    hull=tree.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not hull.get_editor_property(key)
    box=tree.get_bounding_box()
    assert box.max.y < -3700 and box.min.z>110
u.log(f'JC_LANGBAI_OK apply={int(apply)} sectors=2 trees=12 triangles=78596 collision=0')
