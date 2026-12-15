"""Attach the two artist-built ranges to an existing Baiyin cypress.

Creation uses the full editor's -ExecutePythonScript and -JinCiBaiyinApply.
Reruns only read the saved asset. No other packages need to be saved.
"""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

folder = '/Game/Baiyin'
name = 'SM_BaiyinCypress'
sizes = (1.,.46,.23)
command = u.SystemLibrary.get_command_line().lower()
commandlet = '-run=pythonscript' in command
# In a Python commandlet this module can load after subsystem creation.
# Its stateless query methods can still read the saved mesh there.
sub = (u.get_default_object(u.StaticMeshEditorSubsystem) if commandlet
       else u.get_editor_subsystem(u.StaticMeshEditorSubsystem))
assert sub, 'StaticMeshEditorSubsystem unavailable'


def validate(mesh):
    assert len(mesh.static_materials)==2 and sub.get_lod_count(mesh)==3
    for slot,kind in enumerate(('Rind','Spray')):
        assert str(mesh.static_materials[slot].material_slot_name)==kind
        assert mesh.get_material(slot)==u.load_asset(folder+'/M_Baiyin'+kind)
    actual = sub.get_lod_screen_sizes(mesh)
    counts = [mesh.get_num_triangles(i) for i in range(3)]
    assert counts==[69038,34014,17310],counts
    for i,size in enumerate(sizes):
        assert abs(actual[i]-size)<.003 and mesh.get_num_sections(i)==2
        assert [sub.get_lod_material_slot(mesh,i,k) for k in range(2)]==[0,1]
    geom = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for k in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not geom.get_editor_property(k)
    return counts


def install(apply):
    mesh = u.load_asset(folder+'/'+name)
    assert mesh and mesh.get_num_triangles(0)==69038
    fresh = sub.get_lod_count(mesh)==1
    if fresh:
        assert apply and not commandlet and u.get_editor_subsystem(u.AssetEditorSubsystem), 'Use -ExecutePythonScript for LOD creation'
        for lod in (1,2):
            file = root/'Saved/Baiyin/mesh'/f'{name}_LOD{lod}.fbx'
            assert file.is_file(),file
            # These packages stay in memory. The operation copies the editable
            # mesh description and reuses the two material slots on the trunk.
            temporary = folder+'/RangeSources'
            assert not u.EditorAssetLibrary.does_asset_exist(temporary+'/'+file.stem)
            source = import_mesh(file, temporary, save=False)
            assert source.get_num_sections(0)==2 and len(source.static_materials)==2
            for i,slot in enumerate(source.static_materials):
                assert str(slot.material_slot_name)==str(mesh.static_materials[i].material_slot_name)
                source.set_material(i,mesh.get_material(i))
            count = source.get_num_triangles(0)
            assert sub.set_lod_from_static_mesh(mesh,lod,source,0,True)==lod
            assert mesh.get_num_triangles(lod)==count
        assert sub.set_lod_screen_sizes(mesh,list(sizes))
    counts = validate(mesh)
    if fresh:
        assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
    u.log(f'JC_BAIYIN_LODS apply={int(apply)} counts={counts} screens={sizes} slots=2 collision=0')


if __name__=='__main__':
    install('-jincibaiyinapply' in command)
