"""Validate outer canopy meshes and their shared inner grove material."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

args=u.SystemLibrary.get_command_line().lower().split()
trim=any(arg in args for arg in ('-jinciyinlin','-jinciyinlinapply'))
layered=any(arg in args for arg in ('-jincicengbai','-jincicengbaiapply'))
assert not (layered and trim)
east=layered or trim or any(arg in args for arg in ('-jincidongbai','-jincidongbaiapply'))
series='Cengbai' if layered else 'Yinlin' if trim else 'Dongbai' if east else 'Yunbai'
tag='JC_'+series.upper()+'_ASSET'
apply='-jinci'+series.lower()+'apply' in args
folder='/Game/'+series
src=root/'Saved'/series/'mesh'
names=[series+('_Ridge_E' if east else '_West_')+str(i) for i in range(2)]
if trim: names+=[key+'_Low' for key in names]
info=sculpture_manifest(src,folder,names,apply)
mats={'Bark':u.load_asset('/Game/Detail/Materials/M_Bark'),
      'Spray':u.load_asset('/Game/Baixi/M_BaixiTips')}
assert all(mats.values())
fresh=sum(not u.EditorAssetLibrary.does_asset_exist(folder+'/SM_'+key) for key in names)
check_sculpture(src,folder,names,mats,info,apply,tag)
for i,key in enumerate(names):
    n,back=(((32,17),(31,22)) if east else ((10,0),(8,0)))[i%2]
    old=u.load_asset('/Game/Xiuzhi/SM_Xiuzhi_'+names[i%2][len(series)+1:])
    mesh=u.load_asset(folder+'/SM_'+key)
    assert old and old.get_num_triangles(0)==1248*n
    total=3624*(n-back)+1860*back
    if layered:
        total=4614*(n-back)+2382*back
    if trim:
        low=(3958,4050)[i%2]
        assert mesh.get_num_triangles(0)==(low if i>=2 else total-low)
    else:
        assert mesh.get_num_triangles(0)==total
    assert [str(s.material_slot_name) for s in mesh.static_materials]==['Bark','Spray']
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(shape)
u.log(f'{tag} ready={len(names)} new={fresh}')
