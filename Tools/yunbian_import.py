"""Install missing approach boards and verify their saved material slots."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

args=u.SystemLibrary.get_command_line().lower().split()
hall='-jincixianbian' in args
label='Xianbian' if hall else 'Yunbian'
apply=f'-jinci{label.lower()}apply' in args
folder='/Game/'+label
src=root/'Saved'/label/'mesh'
names=[label] if hall else ['YunbianGate','YunbianStage']
info=sculpture_manifest(src,folder,names,apply)
mats={k:u.load_asset('/Game/Yuzhao/M_YuZhao'+k) for k in ('Wood','Bronze')}
assert all(isinstance(m,u.Material) for m in mats.values())
check_sculpture(src,folder,names,mats,info,apply,f'JC_{label.upper()}_ASSET')
for name in names:
    mesh=u.load_asset(folder+'/SM_'+name)
    box=mesh.get_bounding_box()
    assert (box.min-u.Vector(-24.81,-279,-84)).length()<.2
    assert (box.max-u.Vector(19.5,279,84)).length()<.2
    assert mesh.get_num_sections(0)==2 and 9900<mesh.get_num_triangles(0)<13000
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(shape)
u.log(f'JC_{label.upper()}_OK apply={int(apply)} collision=0')
