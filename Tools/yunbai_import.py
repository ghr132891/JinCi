"""Validate both west wall canopy meshes and their shared inner grove material."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jinciyunbaiapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Yunbai'
src=root/'Saved/Yunbai/mesh'
names=['Yunbai_West_0','Yunbai_West_1']
info=sculpture_manifest(src,folder,names,apply)
mats={'Bark':u.load_asset('/Game/Detail/Materials/M_Bark'),
      'Spray':u.load_asset('/Game/Baixi/M_BaixiTips')}
assert all(mats.values())
fresh=sum(not u.EditorAssetLibrary.does_asset_exist(folder+'/SM_'+key) for key in names)
check_sculpture(src,folder,names,mats,info,apply,'JC_YUNBAI_ASSET')
for key,n in zip(names,(10,8)):
    old=u.load_asset('/Game/Xiuzhi/SM_Xiuzhi_'+key[7:])
    mesh=u.load_asset(folder+'/SM_'+key)
    assert old and old.get_num_triangles(0)==1248*n
    assert mesh.get_num_triangles(0)==3624*n
    assert [str(s.material_slot_name) for s in mesh.static_materials]==['Bark','Spray']
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(shape)
u.log(f'JC_YUNBAI_ASSET ready=2 new={fresh}')
