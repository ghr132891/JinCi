"""Append three rain mantle meshes using existing materials. Never replace source assets."""
from pathlib import Path
import json
import unreal as u
flags=u.SystemLibrary.get_command_line().lower()
verify='-jincicheckcloak' in flags
assert verify or '-jinciimportcloak' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
src=root/'Saved/Cloak'
folder='/Game/Cloak'
assets=u.EditorAssetLibrary
manifest=json.loads((src/'parts.json').read_text())
assert set(manifest)=={'SM_Yoke','SM_Mantle','SM_Fringe'}
materials={name:u.load_asset('/Game/Pilgrim/M_Pilgrim_'+name) for name in ('Silk','Bronze','Lacquer')}
assert all(materials.values())
assert [manifest[k]['origin'] for k in ('SM_Yoke','SM_Mantle','SM_Fringe')]==[[-13,6,51],[-21,6,34],[-26,6,12]]
if not verify:
    for name,info in manifest.items():
        assert (src/(name+'.fbx')).is_file()
        assert all(materials[slot] for slot in info['slots'])
        assert not assets.does_asset_exist(folder+'/'+name),name

def import_new(name):
    opt=u.FbxImportUI()
    for k,v in dict(import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,
            automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH).items():
        opt.set_editor_property(k,v)
    st=opt.static_mesh_import_data
    for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,
            vertex_color_import_option=u.VertexColorImportOption.REPLACE,
            normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():
        st.set_editor_property(k,v)
    task=u.AssetImportTask()
    for k,v in dict(filename=str(src/(name+'.fbx')),destination_path=folder,automated=True,
            options=opt,save=False,replace_existing=False).items():
        task.set_editor_property(k,v)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh=task.get_objects()[0]
    assert mesh.get_path_name()==folder+'/'+name+'.'+name
    return mesh

for name,info in manifest.items():
    mesh=u.load_asset(folder+'/'+name) if verify else import_new(name)
    assert isinstance(mesh,u.StaticMesh),name
    slots=[str(slot.material_slot_name) for slot in mesh.static_materials]
    assert set(slots)==set(info['slots']),(name,slots)
    box=mesh.get_bounding_box()
    for k,c in enumerate((box.min,box.max)):
        assert max(abs(a-b) for a,b in zip((c.x,c.y,c.z),info['bounds'][k]))<.12,name
    if not verify:
        for i,slot in enumerate(slots):mesh.set_material(i,materials[slot])
        assert assets.save_loaded_asset(mesh,False)
    for i,slot in enumerate(slots):assert mesh.get_material(i)==materials[slot],slot
    if verify:assert mesh.get_num_sections(0)==len(slots)
    u.log('JC_CLOAK '+name+' '+str(slots)+' '+str(box))
u.log(('JC_CLOAK_READBACK' if verify else 'JC_CLOAK_IMPORTED')+' 3 hinged meshes with shared Shen Ting materials')
