"""Import a separate western hill and side valley asset. Leave SM_Hills intact."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincicengluapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Cenglu/mesh'
folder='/Game/Cenglu'
names=['Cenglu']
mats={'Ridge':u.load_asset('/Game/Detail/Materials/M_Ridge'),
      'Spurs':u.load_asset('/Game/Lanxiu/M_LanxiuHills')}
assert all(mats.values())
info=sculpture_manifest(src,folder,names,apply)
check_sculpture(src,folder,names,mats,info,apply,'JC_CENGLU_ASSET')
old=u.load_asset('/Game/Detail/Geometry/SM_Hills')
mesh=u.load_asset(folder+'/SM_Cenglu')
assert old and mesh and old!=mesh
counts=(old.get_num_triangles(0),mesh.get_num_triangles(0))
assert counts==(84850,83954),counts
assert [str(s.material_slot_name) for s in mesh.static_materials]==['Ridge','Spurs']
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)
u.log('JC_CENGLU_ASSET spurs=4 original=84850 triangles=83954')
