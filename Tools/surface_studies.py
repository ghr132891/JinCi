"""UE camera studies in an isolated rendering commandlet. Never save the scene."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
dest=root/'Saved/SurfaceProof'
dest.mkdir(exist_ok=True)
assert "-run=pythonscript" in u.SystemLibrary.get_command_line().lower()
world=u.EditorLoadingAndSavingUtils.load_map(str(root/'Content/Maps/L_JinCi_Surface.umap'))
assert world
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in actors.get_all_level_actors():
    if any(a.actor_has_tag(t) for t in ('Crosswalk','Vent')):
        a.static_mesh_component.set_visibility(False)
    if a.actor_has_tag('Water'):water=a
actor=actors.spawn_actor_from_class(u.SceneCapture2D,u.Vector(0,0,1350))
c=actor.get_component_by_class(u.SceneCaptureComponent2D)
c.set_editor_property('capture_every_frame',False)
c.set_editor_property('capture_on_movement',False)
c.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
r=u.RenderingLibrary
target=r.create_render_target2d(world,1920,1080,u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
target.set_editor_property('target_gamma',1.68)
c.set_editor_property('texture_target',target)
u.AutomationLibrary.finish_loading_before_screenshot()
for name,x,y,z,pitch,yaw,fov in [
    ('Hall',-1340,-930,435,5,12,68),
    ('Bracket',2680,-817,635,16,27,73),
    ('Eaves',1840,-2780,1900,-11,46,68),
    ('Courtyard',-2840,-1000,435,3,10,65),
    ('Wood',2860,100,426,4,40,62),
    ('Garden',2820,-2180,322,7,-33,72),
    ('Piers',-1380,-1560,-395,4,47,74),
    ('Stone',680,-85,187,-10,4,72)]:
    if name=='Piers':water.static_mesh_component.set_visibility(False)
    c.set_editor_property('fov_angle',fov)
    actor.set_actor_location_and_rotation(u.Vector(x,y,z),u.Rotator(pitch=pitch,yaw=yaw),False,False)
    c.capture_scene()
    r.export_render_target(world,target,str(dest),name+'.png')
    u.log('JC_STUDY '+name)
