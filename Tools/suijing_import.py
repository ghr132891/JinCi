"""Build Suijing distance meshes or reuse them with curved Shuye near leaves."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

args=u.SystemLibrary.get_command_line().lower()
shuye=any(opt in args.split() for opt in ('-jincishuyeapply','-jincishuyeinspect'))
edition='Shuye' if shuye else 'Suijing'
apply=f'-jinci{edition.lower()}apply' in args.split()
commandlet='-run=pythonscript' in args
sub=u.get_default_object(u.StaticMeshEditorSubsystem) if commandlet else u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
lib=u.EditorAssetLibrary
sizes=(1.,.56,.29)
expected=((27808,15454,9672),(28912,15784,9924),(29068,15960,10064),(29184,15964,9948))
if shuye:
    expected=tuple((count,*lods[1:]) for count,lods in zip((53624,58856,58192,58872),expected))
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
        assert (getattr(mesh.get_bounding_box(),edge)-getattr(source.get_bounding_box(),edge)).length()<(1.0 if shuye else .05)
    geom=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not geom.get_editor_property(key)
    u.log(f'JC_{edition.upper()}_ASSET patch={index} counts={counts} screens={sizes} slots=2 collision=0')


for index in range(4):
    source='Suijing' if shuye else 'Zesui'
    base=u.load_asset(f'/Game/{source}/SM_{source}{index}')
    assert sub.get_lod_count(base)==(3 if shuye else 1)
    name=f'SM_{edition}{index}'
    path=f'/Game/{edition}/'+name
    fresh=not lib.does_asset_exist(path)
    if fresh and shuye:
        file=root/'Saved/Shuye/mesh'/(name+'.fbx')
        assert apply and file.is_file()
        mesh=import_mesh(file,'/Game/Shuye',save=False)
        for k in range(2):
            mesh.set_material(k,base.get_material(k))
        for lod in (1,2):
            assert sub.set_lod_from_static_mesh(mesh,lod,base,lod,True)==lod
        assert sub.set_lod_screen_sizes(mesh,list(sizes))
    elif fresh:
        assert base.get_num_triangles(0)==expected[index][0]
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
u.log(f'JC_{edition.upper()}_OK')
