"""Shared classic FBX import options for JinCi."""
import unreal as u
tools = u.AssetToolsHelpers.get_asset_tools()
def import_mesh(file, folder, save=True):
    opt = u.FbxImportUI()
    for k,v in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False,
                    automated_import_should_detect_type=False, mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH).items():
        opt.set_editor_property(k,v)
    st = opt.static_mesh_import_data
    for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,
                    vertex_color_import_option=u.VertexColorImportOption.REPLACE,
                    normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():
        st.set_editor_property(k,v)
    task = u.AssetImportTask()
    for k,v in dict(filename=str(file), destination_path=folder,automated=True,options=opt,save=save,replace_existing=True).items():
        task.set_editor_property(k,v)
    tools.import_asset_tasks([task])
    m = task.get_objects()[0]
    u.log('JC_MESH '+file.stem+' '+str(m.get_bounding_box()))
    return m

def sculpture_manifest(src,folder,names,apply):
    """Check the complete FBX set before creating any new assets."""
    import json
    lib=u.EditorAssetLibrary
    manifest=src/'parts.json'
    info=json.loads(manifest.read_text()) if manifest.exists() else {}
    if info:
        assert set(info)=={'SM_'+label for label in names}
    for label in names:
        n='SM_'+label
        if not lib.does_asset_exist(folder+'/'+n):
            assert apply and n in info and (src/(n+'.fbx')).is_file(),n

    return info


def check_sculpture(src,folder,names,mats,info,apply,tag):
    """Only import missing meshes. Existing material bindings stay untouched."""
    lib=u.EditorAssetLibrary
    for label in names:
        n='SM_'+label
        path=folder+'/'+n
        fresh=not lib.does_asset_exist(path)
        assert apply or not fresh,n
        mesh=import_mesh(src/(n+'.fbx'),folder,False) if fresh else lib.load_asset(path)
        assert isinstance(mesh,u.StaticMesh) and mesh.get_path_name()==path+'.'+n
        slots=[str(slot.material_slot_name) for slot in mesh.static_materials]
        assert set(slots)<=set(mats) and 0<len(slots)<=4
        for i,key in enumerate(slots):
            if fresh:
                mesh.set_material(i,mats[key])
            assert mesh.get_material(i)==mats[key]
        count=mesh.get_num_triangles(0)
        assert count>0 and mesh.get_num_sections(0)==len(slots)
        box=mesh.get_bounding_box()
        if info:
            spec=info[n]
            assert set(spec['slots'])==set(slots)
            assert 0<=spec['triangles']-count<max(10,.002*spec['triangles']),(n,count,spec)
            for v,prior in zip([box.min,box.max],spec['bounds']):
                assert (v-u.Vector(*prior)).length()<.2,(n,v,prior)
        if fresh:
            assert lib.save_loaded_asset(mesh,False)
        u.log('%s mesh=%s tris=%d slots=%d z=%.2f..%.2f'%(tag,n,count,len(slots),box.min.z,box.max.z))
