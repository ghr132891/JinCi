"""Create missing exterior meshes once, then check correspondence to the detail map."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

apply='-jincixiuzhiapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Xiuzhi'
al=u.EditorAssetLibrary
for key,n in {'West_0':10,'West_1':8,'South':19,'Ridge_N':20,'Ridge_E0':32,'Ridge_E1':31}.items():
    old=u.load_asset('/Game/Detail/Geometry/Grove/SM_Grove_'+key)
    name='SM_Xiuzhi_'+key
    path=folder+'/'+name
    fresh=not al.does_asset_exist(path)
    if fresh:
        assert apply,path
        mesh=import_mesh(root/'Saved/Xiuzhi'/(name+'.fbx'),folder,False)
    else:
        mesh=u.load_asset(path)
    assert mesh.get_num_triangles(0)==old.get_num_triangles(0)==1248*n
    assert mesh.get_num_sections(0)==old.get_num_sections(0)==2
    for i,slot in enumerate(mesh.static_materials):
        assert slot.material_slot_name==old.static_materials[i].material_slot_name
        mat=old.get_material(i)
        if fresh: mesh.set_material(i,mat)
        assert mat and mesh.get_material(i)==mat
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(shape)
    if fresh: assert al.save_loaded_asset(mesh,False)
    u.log(f'JC_XIUZHI_ASSET tile={key} count={n} fresh={int(fresh)}')
