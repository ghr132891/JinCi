"""Create an independent playable art pass from the architectural map."""
import unreal as u
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
from surface_import import root, folder, al, src, detail
target='/Game/Maps/L_JinCi_Detail' if detail else '/Game/Maps/L_JinCi_Surface'
if al.does_asset_exist(target):raise RuntimeError('Surface map already exists. Preserve hand edits and use a fresh target.')
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
load=u.EditorLoadingAndSavingUtils.load_map
save=u.EditorLoadingAndSavingUtils.save_map
mats={}
def material(name):
    if name not in mats:
        mats[name]=u.load_asset(folder+'/Materials/M_'+name)
        assert mats[name],name
    return mats[name]
geometry={}
manifest=json.loads((src/'scene.json').read_text())
for name in manifest:
    mesh=geometry[name]=u.load_asset(folder+'/Geometry/'+name)
    assert mesh
    for i,slot in enumerate(mesh.static_materials):
        mesh.set_material(i,material(str(slot.material_slot_name)))
    assert al.save_loaded_asset(mesh,False)
assign={}
for channel,items in {
    'Spring':'Surface',
    'Silt':'Bed',
    'Bank':'Bank BankSeal Edge Abutment Plinth LandingSteps B1 B1Cap Descent BedSteps TerraceSteps Terrace NorthSteps NorthBank OuterCourt Border Apron HallFloor Spine SouthArm NorthArm TunnelSide Portal Beam Pavilion Altar',
    'Plaster':'SideWall EndWall',
    'Coping':'Coping',
    'Posts':'Column SealDoor',
    'Boards':'Capital Retractable SouthWalk ReturnWalk LaunchLanding UpperLink UpperLanding BellWalk',
}.items():
    for item in items.split():assign[item]=material(channel)
w=load(str(root/'Content/Maps/L_JinCi.umap'))
assert w and save(w,target)
w=load(str(root/'Content/Maps'/(target.split('/')[-1]+'.umap')))
assert w.get_path_name().startswith(target+'.')
count=0
seen=set()
for a in actors.get_all_level_actors():
    label=a.get_actor_label()
    if label in ('Sun','Bounce'):
        light=a.get_component_by_class(u.DirectionalLightComponent)
        if label=='Sun':
            a.set_actor_rotation(u.Rotator(pitch=-38,yaw=35),False)
            light.set_intensity(6.12)
            light.set_light_color(u.LinearColor(1,.873,.699,1))
            light.set_editor_property('contact_shadow_length',.035)
        else:light.set_intensity(1.13)
    if label=='Haze':
        haze=a.get_component_by_class(u.ExponentialHeightFogComponent)
        haze.set_fog_density(.038)
    if not isinstance(a,u.StaticMeshActor):continue
    comp=a.static_mesh_component
    source=comp.static_mesh.get_name()
    if source in geometry:
        comp.set_static_mesh(geometry[source])
        comp.set_editor_property('override_materials',[])
        seen.add(source)
    elif label.rsplit('_',1)[0] in assign:
        comp.set_material(0,assign[label.rsplit('_',1)[0]])
        count+=1
extra=set(geometry)-seen
expected={'SM_Undergrowth'}
if detail:
    expected.update(['SM_Wood_Dragons','SM_Architrave','SM_Shades','SM_Garden_Zhou','SM_Garden_Layers'])
    import detail_light
    detail_light.apply(actors)
assert extra==expected,extra
for name in sorted(extra):
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*manifest[name]))
    a.set_actor_label(name)
    a.set_folder_path('06_JinCi/'+('ShengMu' if name in ('SM_Wood_Dragons','SM_Architrave','SM_Shades') else 'Cypress'))
    comp=a.static_mesh_component
    comp.set_static_mesh(geometry[name])
    comp.set_collision_profile_name('BlockAll' if name=='SM_Wood_Dragons' else 'NoCollision')
assert save(w,target)
u.log('JC_SURFACE %s, %s meshes, %s materials, %s block surfaces'%(target,len(geometry),len(mats),count))
