"""UE camera studies in an isolated UE process. Never save the scene."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
detail='-JinCiDetail' in u.SystemLibrary.get_command_line()
dest=root/('Saved/DetailProof' if detail else 'Saved/SurfaceProof')
dest.mkdir(exist_ok=True)
command=u.SystemLibrary.get_command_line().lower()
offscreen="-jincistudy" in command and "-executepythonscript" in command
if offscreen:
    assert detail
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith("/Game/Maps/L_JinCi_Detail.")
else:
    assert "-run=pythonscript" in command
    world=u.EditorLoadingAndSavingUtils.load_map(str(root/('Content/Maps/L_JinCi_Detail.umap' if detail else 'Content/Maps/L_JinCi_Surface.umap')))
    assert world

def capture():
    if offscreen:
        q=u.SystemLibrary.get_console_variable_int_value("r.ShadowQuality")
        u.log("JC_STUDY_SHADOW "+str(q))
        assert q>0, "Enable the shadow quality preset before capturing"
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
    studies=[
        ('Dragon',2765,-484,595,6,21,53),
        ('Lantern',2600,-315,615,1,-23,53),
        ('Joinery',2720,990,804,12,-18,55),
        ('Zhou',3410,3300,378,12,20,89),
        ('Veranda',3055,-1377,351,8,79,72),
        ('Canopy',1480,-2230,756,7,35,76),
        ('Tile',2490,-2480,1250,-12,45,55),
        ('Rafter',2390,-1710,965,4,12,53),
        ('Front',-1470,0,417,4,0,65)
    ] if detail else []
    for name,x,y,z,pitch,yaw,fov in studies+[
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

def wait_for_sky():
    # A running editor ticks the SkyLight. Commandlets may render the ground black in shade.
    u.EditorPythonScripting.set_keep_python_script_alive(True)
    tick=0
    def wait(delta):
        nonlocal tick
        tick+=1
        if tick<40:return
        u.unregister_slate_post_tick_callback(handle)
        try:capture()
        finally:u.EditorPythonScripting.set_keep_python_script_alive(False)
    handle=u.register_slate_post_tick_callback(wait)

if offscreen:wait_for_sky()
else:capture()
