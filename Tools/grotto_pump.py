"""Split the existing waterwheel by disconnected islands, keeping its paint and UVs."""
from pathlib import Path
from mathutils import Vector
import bpy as b
import bmesh
import json
import sys
from math import hypot

root=Path(__file__).resolve().parents[1]
out=root/'Saved/Grotto/Pump'
out.mkdir(exist_ok=True,parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.01
with b.data.libraries.load(str(root/'Art/JinCi_Grotto.blend'),link=False) as (source,target):
    assert 'SM_Pump' in source.meshes
    target.meshes=['SM_Pump']
data=target.meshes[0]
adj=[[] for v in data.vertices]
for edge in data.edges:
    a,d=edge.vertices
    adj[a].append(d)
    adj[d].append(a)
seen=set()
wheel=set()
for v in data.vertices:
    if v.index in seen:continue
    island={v.index}
    todo=[v.index]
    while todo:
        for j in adj[todo.pop()]:
            if j not in island:
                todo.append(j)
                island.add(j)
    seen.update(island)
    # The fixed axle extends through both supports. Wheel, bucket, spoke
    # and trim islands fit strictly within the space between the supports.
    if max(abs(data.vertices[i].co.x) for i in island)<26:
        wheel.update(island)
assert wheel and len(wheel)<len(seen)
assert max(hypot(data.vertices[i].co.y,data.vertices[i].co.z-126) for i in wheel)<97
manifest={}
for name,z in [('SM_Mount',0),('SM_Rotor',126)]:
    mesh=data.copy()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    remove=[v for v in bm.verts if (v.index in wheel)!=(z==126)]
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    for v in mesh.vertices:v.co.z-=z
    mesh.update()
    mesh.name=name+'_Geometry'
    obj=b.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    obj.select_set(True)
    b.context.view_layer.objects.active=obj
    b.ops.object.material_slot_remove_unused()
    assert mesh.color_attributes.get('Col') and mesh.uv_layers.get('Cloth')
    assert not mesh.validate(verbose=True)
    b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
        axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)
    obj.select_set(False)
    obj.location.z=z
    manifest[name]=dict(slots=[m.name for m in mesh.materials],triangles=sum(len(p.vertices)-2 for p in mesh.polygons),
        bounds=[[f(col) for col in zip(*(tuple(v.co) for v in mesh.vertices))] for f in [min,max]])
assert sum(m['triangles'] for m in manifest.values())==sum(len(p.vertices)-2 for p in data.polygons)
print('JC_SPLIT',manifest)
(out/'parts.json').write_text(json.dumps(manifest,indent=2))
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=257
            v.region_3d.view_location=(0,0,103)
            v.region_3d.view_rotation=Vector((-450,-120,-75)).to_track_quat('-Z','Y')
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Pump.blend'
    assert not dest.exists(),'Use an empty target.'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
