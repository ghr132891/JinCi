"""Verify the tiled cypress grove. Pass -JinCiGroveApply for initial migration."""
import json
import sys
from pathlib import Path
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
from mesh_io import import_mesh

apply = '-JinCiGroveApply' in u.SystemLibrary.get_command_line()
folder = '/Game/Detail/Geometry/Grove/'
legacy = '/Game/Detail/Geometry/SM_Cypress_Grove'
target = '/Game/Maps/L_JinCi_Detail'
src = root/'Saved/Grove'
manifest = json.loads((src/'grove.json').read_text())
assert len(manifest)==12 and sum(r['trees'] for r in manifest.values())==191
assert sum(r['triangles'] for r in manifest.values())==398686
assert sum(r['trees'] for r in manifest.values() if not r['shadow'])==83
al = u.EditorAssetLibrary
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
world = u.EditorLoadingAndSavingUtils.load_map(str(root/'Content/Maps/L_JinCi_Detail.umap'))
assert world and world.get_path_name().startswith(target+'.')
old, tiles = [], {}
for actor in actors.get_all_level_actors():
    if not isinstance(actor,u.StaticMeshActor):
        continue
    mesh = actor.static_mesh_component.static_mesh
    if not mesh:
        continue
    path = mesh.get_path_name().split('.')[0]
    if path == legacy:
        old.append(actor)
    elif path.startswith(folder):
        assert mesh.get_name() not in tiles
        tiles[mesh.get_name()] = actor

assert (len(old)==1 and not tiles and apply) or (not old and set(tiles)==set(manifest))
origin = old[0] if old else tiles[sorted(tiles)[0]]
component = origin.static_mesh_component
u.log('JC_GROVE_SOURCE %s %s %s' % (origin.get_actor_label(),component.get_collision_profile_name(),
                                    component.static_mesh.get_num_triangles(0)))
assert str(component.get_collision_profile_name())=='NoCollision'
assert not component.get_editor_property('override_materials')
pigments = {k:u.load_asset('/Game/Detail/Materials/M_'+k) for k in ('Bark','Spray')}
assert all(pigments.values())
meshes = {}
for name, row in manifest.items():
    path = folder+name
    new = not al.does_asset_exist(path)
    if new:
        assert apply and old and (src/(name+'.fbx')).is_file()
        mesh = import_mesh(src/(name+'.fbx'),folder.rstrip('/'),False)
    else:
        mesh = u.load_asset(path)
    assert mesh.get_path_name().split('.')[0]==path
    assert {str(slot.material_slot_name) for slot in mesh.static_materials}==set(pigments)
    for i,slot in enumerate(mesh.static_materials):
        material = pigments[str(slot.material_slot_name)]
        if new:
            mesh.set_material(i,material)
        assert mesh.get_material(i)==material
    assert mesh.get_num_triangles(0)==row['triangles'], (name,mesh.get_num_triangles(0),row['triangles'])
    if new:
        assert al.save_loaded_asset(mesh,False)
    meshes[name] = mesh

# Spawn directly. DuplicateActor depends on the interactive editor selection.
# Keep the original actor and all references to it for the first tile.
if old:
    assert component.static_mesh.get_num_triangles(0)==398686
    for i,name in enumerate(sorted(meshes)):
        actor = origin
        if i:
            actor = actors.spawn_actor_from_class(u.StaticMeshActor, origin.get_actor_location(),
                                                  origin.get_actor_rotation())
            actor.set_actor_scale3d(origin.get_actor_scale3d())
            actor.set_folder_path(origin.get_folder_path())
            actor.static_mesh_component.set_collision_profile_name('NoCollision')
        tiles[name] = actor
    for name, actor in tiles.items():
        actor.set_actor_label(name)
        c = actor.static_mesh_component
        c.set_static_mesh(meshes[name])
        c.set_cast_shadow(manifest[name]['shadow'])
for name, actor in tiles.items():
    c = actor.static_mesh_component
    assert c.static_mesh==meshes[name] and not c.get_editor_property('override_materials')
    assert c.get_editor_property('cast_shadow')==manifest[name]['shadow']
    assert str(c.get_collision_profile_name())=='NoCollision'
    assert actor.get_actor_location()==origin.get_actor_location()
    assert actor.get_actor_rotation()==origin.get_actor_rotation()
    assert actor.get_actor_scale3d()==origin.get_actor_scale3d()
if old:
    assert u.EditorLoadingAndSavingUtils.save_map(world,target)
u.log('JC_GROVE_OK tiles=12 trees=191 triangles=398686 shadow_trees=108 migrated=%d'%len(old))
