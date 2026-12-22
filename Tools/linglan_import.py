"""Keep the north-east grove and its shadow proxy paired."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincilinglanapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Linglan/mesh'
folder='/Game/Linglan'
names=['Linglan','LinglanShade']
info=sculpture_manifest(src,folder,names,apply)
for name,prior,count in zip(names,['Baixi','BaixiShade'],[73460,18740]):
    old=u.load_asset('/Game/Baixi/SM_'+prior+'_2_1')
    assert old and old.get_num_triangles(0)==count
    mats={str(slot.material_slot_name):old.get_material(j) for j,slot in enumerate(old.static_materials)}
    assert all(mats.values())
    check_sculpture(src,folder,[name],mats,info,apply,'JC_LINGLAN_IMPORT')
    mesh=u.load_asset(folder+'/SM_'+name)
    assert mesh.get_num_triangles(0)==count and mesh.get_num_sections(0)==len(mats)
    assert all(mesh.get_material(j)==old.get_material(j) for j in range(len(mats)))
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(key)
u.log(f'JC_LINGLAN_OK apply={int(apply)} trees=10 collision=0')
