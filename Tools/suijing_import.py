"""Attach independently authored distance meshes to copies of the Zesui assets."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

args=u.SystemLibrary.get_command_line().lower()
apply='-jincisuijingapply' in args.split()
commandlet='-run=pythonscript' in args
sub=u.get_default_object(u.StaticMeshEditorSubsystem) if commandlet else u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
lib=u.EditorAssetLibrary
sizes=(1.,.56,.29)
expected=((27808,15454,9672),(28912,15784,9924),(29068,15960,10064),(29184,15964,9948))
assert sub
if apply:
    assert not commandlet and u.get_editor_subsystem(u.AssetEditorSubsystem)


def check(mesh,source,index):
    counts=tuple(mesh.get_num_triangles(i) for i in range(3))
    assert counts==expected[index],counts
    screens=sub.get_lod_screen_sizes(mesh)
    assert len(screens)==3 and sub.get_lod_count(mesh)==3 and len(mesh.static_materials)==2
    for i in range(2):
        assert mesh.get_material(i)==source.get_material(i)
        assert str(mesh.static_materials[i].material_slot_name)==('Stone','Leaf')[i]
    for i,size in enumerate(sizes):
        assert mesh.get_num_sections(i)==2 and abs(screens[i]-size)<.003
        assert [sub.get_lod_material_slot(mesh,i,k) for k in range(2)]==[0,1]
    for edge in ('min','max'):
        assert (getattr(mesh.get_bounding_box(),edge)-getattr(source.get_bounding_box(),edge)).length()<.05
    geom=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not geom.get_editor_property(key)
    u.log(f'JC_SUIJING_ASSET patch={index} counts={counts} screens={sizes} slots=2 collision=0')


for index in range(4):
    base=u.load_asset(f'/Game/Zesui/SM_Zesui{index}')
    assert sub.get_lod_count(base)==1 and base.get_num_triangles(0)==expected[index][0]
    name=f'SM_Suijing{index}'
    path='/Game/Suijing/'+name
    fresh=not lib.does_asset_exist(path)
    if fresh:
        assert apply
        sources=[]
        for lod in (1,2):
            file=root/'Saved/Suijing/mesh'/f'{name}_LOD{lod}.fbx'
            tmp='/Game/Suijing/RangeSources'
            assert file.is_file() and not lib.does_asset_exist(tmp+'/'+file.stem)
            part=import_mesh(file,tmp,save=False)
            assert part.get_num_triangles(0)==expected[index][lod],part.get_num_triangles(0)
            for k,slot in enumerate(part.static_materials):
                assert str(slot.material_slot_name)==str(base.static_materials[k].material_slot_name)
                part.set_material(k,base.get_material(k))
            sources.append(part)
        mesh=lib.duplicate_asset(f'/Game/Zesui/SM_Zesui{index}',path)
        for lod,part in enumerate(sources,1):
            assert sub.set_lod_from_static_mesh(mesh,lod,part,0,True)==lod
        assert sub.set_lod_screen_sizes(mesh,list(sizes))
    else:
        mesh=u.load_asset(path)
    check(mesh,base,index)
    if fresh:
        assert lib.save_loaded_asset(mesh,False)
u.log('JC_SUIJING_OK')
