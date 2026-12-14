"""Append five sanctum pieces using existing materials. Never replace source assets."""
from pathlib import Path
import json
import unreal as u
flags=u.SystemLibrary.get_command_line().lower()
verify='-jincichecksanctum' in flags
assert verify or '-jinciimportsanctum' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
src=root/'Saved/Sanctum'
folder='/Game/Sanctum'
assets=u.EditorAssetLibrary
manifest=json.loads((src/'parts.json').read_text())
assert set(manifest)=={'SM_YiJiang','SM_Throne','SM_Lock','SM_Petal','SM_Silt'}
materials={}
for source,names in [('Pilgrim',['Silk','Lacquer','Bronze']),('Ritual',['Carving','Inlay'])]:
    for name in names:
        materials[name]=u.load_asset('/Game/Pilgrim/M_'+source+'_'+name)
        assert materials[name],name
materials['Radiance']=u.load_asset('/Game/Grotto/M_Grotto_Radiance')
assert materials['Radiance']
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
    if name in ('SM_YiJiang','SM_Throne','SM_Silt'):
        assert max(abs(box.min.x+box.max.x),abs(box.min.y+box.max.y),abs(box.min.z))<.13,name
    if name=='SM_Petal':
        assert box.min.z<0<box.max.z and box.min.x<0<box.max.x and box.max.z>130
    if name=='SM_Lock':
        assert 55<box.min.z<64 and 90<box.max.z<100
    for k,c in enumerate((box.min,box.max)):
        assert max(abs(a-b) for a,b in zip((c.x,c.y,c.z),info['bounds'][k]))<.12,name
    if not verify:
        for i,slot in enumerate(slots):mesh.set_material(i,materials[slot])
        assert assets.save_loaded_asset(mesh,False)
    for i,slot in enumerate(slots):assert mesh.get_material(i)==materials[slot],slot
    if verify:assert mesh.get_num_sections(0)==len(slots)
    u.log('JC_SANCTUM '+name+' '+str(slots)+' '+str(box))
u.log(('JC_SANCTUM_READBACK' if verify else 'JC_SANCTUM_IMPORTED')+' 5 meshes including hinge and lock with all six shared materials')
