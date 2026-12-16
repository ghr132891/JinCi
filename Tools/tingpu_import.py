"""Read back the four pockets. Only install missing meshes on explicit apply."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincitingpuapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Tingpu'
src=root/'Saved/Tingpu/mesh'
names=['Tingpu'+str(i) for i in range(4)]
info=sculpture_manifest(src,folder,names,apply)
mats={'Stone':u.load_asset('/Game/Yurun/M_YurunStone'),'Leaf':u.load_asset('/Game/Taiting/M_TaitingLeaf')}
assert all(isinstance(m,u.Material) for m in mats.values()) and mats['Leaf'].get_editor_property('two_sided')
check_sculpture(src,folder,names,mats,info,apply,'JC_TINGPU_ASSET')
total=0
for name in names:
    mesh=u.load_asset(folder+'/SM_'+name)
    box=mesh.get_bounding_box()
    assert -718<box.min.z<-700 and -680<box.max.z<-607
    assert mesh.get_num_sections(0)==2
    total+=mesh.get_num_triangles(0)
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(shape)
assert 20000<total<92000,total
u.log(f'JC_TINGPU_ASSET apply={int(apply)} total={total} collision=0')
