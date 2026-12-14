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
