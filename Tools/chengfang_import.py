"""Import the terrace copy once. Keep all original limestone surfaces and material."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

folder='/Game/Chengfang'
name='SM_ChengfangStone'
source=u.load_asset('/Game/Detail/Geometry/SM_Court_Terraces')
assert isinstance(source,u.StaticMesh)
fresh=not u.EditorAssetLibrary.does_asset_exist(folder+'/'+name)
assert not fresh or '-jincichengfangapply' in u.SystemLibrary.get_command_line().lower().split()
asset=(import_mesh(root/'Saved/Chengfang/mesh'/(name+'.fbx'),folder,False)
       if fresh else u.load_asset(folder+'/'+name))
assert isinstance(asset,u.StaticMesh)
slots={str(m.material_slot_name):source.get_material(i) for i,m in enumerate(source.static_materials)}
keys=[str(m.material_slot_name) for m in asset.static_materials]
u.log(f'JC_CHENGFANG_SLOTS source={list(slots)} retained={keys} old={source.get_num_triangles(0)} new={asset.get_num_triangles(0)}')
assert keys==['Limestone'] and slots['Limestone']
assert asset.get_num_triangles(0)==source.get_num_triangles(0)-264
assert asset.get_num_sections(0)==1
if fresh:
    asset.set_material(0,slots['Limestone'])
assert asset.get_material(0)==slots['Limestone']
agg=asset.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)
if fresh:
    assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
u.log(f'JC_CHENGFANG_ASSET created={int(fresh)} collision=0 removed=6')
