"""Import Blender courtyard assets, preserving original gameplay map."""
import unreal as u
from pathlib import Path
import json
root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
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

folder='/Game/JinCiArt'
target='/Game/Maps/L_JinCi'
fbx=root/'Saved/ArtSource'
manifest=json.loads((fbx/'scene.json').read_text())
al=u.EditorAssetLibrary
mel=u.MaterialEditingLibrary
asset_name='M_Mineral'
def vertex_mat():
    if al.does_asset_exist(folder+'/'+asset_name):
        return u.load_asset(folder+'/'+asset_name)
    mat=tools.create_asset(asset_name,folder,u.Material,u.MaterialFactoryNew())
    def node(cls,x,y):
        return mel.create_material_expression(mat,cls,x,y)
    color=node(u.MaterialExpressionVertexColor,-660,0)
    scale=node(u.MaterialExpressionConstant,-660,230)
    scale.set_editor_property('r',1.18)
    mix=node(u.MaterialExpressionMultiply,-310,0)
    assert mel.connect_material_expressions(color,'',mix,'A')
    assert mel.connect_material_expressions(scale,'',mix,'B')
    assert mel.connect_material_property(mix,'',u.MaterialProperty.MP_BASE_COLOR)
    rough=node(u.MaterialExpressionConstant,-310,310)
    rough.set_editor_property('r',.69)
    assert mel.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
    mat.set_editor_property('two_sided',True)
    mel.recompile_material(mat)
    assert al.save_loaded_asset(mat)
    return mat
if al.does_asset_exist(target):
    raise RuntimeError('Choose a fresh target map name to avoid overwriting work.')
mat=vertex_mat()
meshes={}
for name,pivot in manifest.items():
    # Reuse completed imports after an interrupted build only when explicitly requested.
    path=folder+'/'+name
    m=u.load_asset(path) if '-UseSavedJinCiMeshes' in u.SystemLibrary.get_command_line() and al.does_asset_exist(path) else import_mesh(fbx/(name+'.fbx'),folder)
    m.set_material(0,mat)
    body=m.get_editor_property('body_setup')
    body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    al.save_loaded_asset(m,False)
    meshes[name]=m

world=u.EditorLoadingAndSavingUtils.load_map(str(root/'Content/Maps/L_FishPond.umap'))
assert world
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
placed=list(actors.get_all_level_actors())
assert len(placed)>650
assert u.EditorLoadingAndSavingUtils.save_map(world,target)
world=u.EditorLoadingAndSavingUtils.load_map(str(root/'Content/Maps'/(target.split('/')[-1]+'.umap')))
u.log('JC_MAP_CHECK '+world.get_path_name())
assert world.get_path_name().startswith(target+'.')
placed=list(actors.get_all_level_actors())
doors=[]
for a in placed:
    if not isinstance(a,u.StaticMeshActor):continue
    key=a.get_actor_label().rsplit('_',1)[0]
    pos=a.get_actor_location()
    comp=a.static_mesh_component
    if key=='GateLeaf':
        doors.append(a)
        continue
    discard=(key in ['Capital','Plinth','Column','Eaves','Pier','Curb','BridgeRail','Bollard','Compass','Finial',
                     'UpturnedEave','GateWall','HallWall','Tablet','Seal','MiddleBeam','UpperWing','RearScreen','Lintel',
                     'Balcony','Crossing'] or key.endswith(('Ridge','Fascia','Slope')))
    if key in ['Column','Plinth','Capital'] and (abs(pos.y)==2640 or (abs(pos.y)==3500 and pos.z<850)):
        discard=False
    if discard:
        actors.destroy_actor(a)
        continue
    if key in ('Spine','NorthArm','SouthArm','HallFloor','Terrace','Pavilion','LandingSteps','Bank','OuterCourt','Apron','Abutment'):
        comp.set_material(0,u.load_asset('/Game/Blockout/MI_Stone'))
    if key=='Bed':
        comp.set_material(0,u.load_asset('/Game/Blockout/MI_Jade'))
assert len(doors)==2
for i,a in enumerate(doors):
    comp=a.static_mesh_component
    if i==0:
        comp.set_static_mesh(meshes['SM_ShengMu_Doors'])
        comp.set_material(0,mat)
        a.set_actor_scale3d(u.Vector(1,1,1))
        a.set_actor_location(u.Vector(*manifest['SM_ShengMu_Doors']),False,False)
    else:
        comp.set_visibility(False)
        comp.set_cast_shadow(False)
        comp.set_collision_profile_name('NoCollision')
for name,pivot in manifest.items():
    if name=='SM_ShengMu_Doors':continue
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pivot))
    a.set_actor_label(name)
    a.set_folder_path('06_JinCi/'+name.split('_')[1])
    comp=a.static_mesh_component
    comp.set_static_mesh(meshes[name])
    comp.set_material(0,mat)
    solid=name in ('SM_ShengMu_Frame','SM_XianDian_Screen','SM_YuZhao_Parapets','SM_YuZhao_StonePiers','SM_North_Pavilion','SM_South_Pavilion','SM_ShengMu_Gallery')
    comp.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
for a in actors.get_all_level_actors():
    if a.get_actor_label()=='Sun':
        a.set_actor_rotation(u.Rotator(pitch=-34,yaw=28),False)
        a.get_component_by_class(u.DirectionalLightComponent).set_intensity(5.3)
    if a.get_actor_label()=='Bounce':
        a.set_actor_rotation(u.Rotator(pitch=-23,yaw=-33),False)
        a.get_component_by_class(u.DirectionalLightComponent).set_intensity(1.65)
assert u.EditorLoadingAndSavingUtils.save_map(world,target)
u.log('JC_FINISHED '+target+' meshes='+str(len(meshes)))
