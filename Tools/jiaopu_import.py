"""Import both north-west paving meshes without modifying their predecessors."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

args=u.SystemLibrary.get_command_line().split()
modes=[(edition,action) for edition in ('Jiaopu','Xiguang','Shouyan') for action in ('Apply','Check')
       if f'-JinCi{edition}{action}' in args]
assert len(modes)==1
edition,action=modes[0]
apply=action=='Apply'
folder='/Game/'+edition
src=root/'Saved'/edition/'mesh'
pair={'JiaopuWalkways':('Baijie/SM_BaijieWalkways',1940),
      'JiaopuStone':('Chengfang/SM_ChengfangStone',-84)}
if edition=='Xiguang':
    pair={'XiguangWalkways':('Jiaopu/SM_JiaopuWalkways',482)}
if edition=='Shouyan':
    pair={'ShouyanStone':('Jiaopu/SM_JiaopuStone',672)}
for name in pair:
    if not u.EditorAssetLibrary.does_asset_exist(folder+'/SM_'+name):
        assert apply and (src/('SM_'+name+'.fbx')).is_file(),name
pending=[]
for name,(original,delta) in pair.items():
    base=u.load_asset('/Game/'+original)
    path=folder+'/SM_'+name
    fresh=not u.EditorAssetLibrary.does_asset_exist(path)
    assert apply or not fresh
    mesh=import_mesh(src/('SM_'+name+'.fbx'),folder,False) if fresh else u.load_asset(path)
    assert isinstance(mesh,u.StaticMesh) and mesh.get_path_name()==path+'.SM_'+name
    slots=[str(s.material_slot_name) for s in mesh.static_materials]
    assert slots==[str(s.material_slot_name) for s in base.static_materials] and 'Limestone' in slots
    for i in range(len(slots)):
        mat=base.get_material(i)
        assert mat
        if fresh: mesh.set_material(i,mat)
        assert mesh.get_material(i)==mat
    count=mesh.get_num_triangles(0)
    assert count==base.get_num_triangles(0)+delta and mesh.get_num_sections(0)==base.get_num_sections(0)
    bounds,prior=mesh.get_bounding_box(),base.get_bounding_box()
    assert (bounds.min-prior.min).length()<.1 and (bounds.max-prior.max).length()<.1
    shapes=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not shapes.get_editor_property(key)
    if fresh:pending.append(mesh)
    u.log(f'JC_JIAOPU_OK apply={int(apply)} mesh={name} tris={count} delta={delta} slots={len(slots)} collision=0')
for mesh in pending:
    assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
