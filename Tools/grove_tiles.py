"""Run in Blender on Art/JinCi_Detail.blend. Do not save over the source scene."""
from collections import defaultdict
import json
from pathlib import Path
import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]

out = root / 'Saved/Grove'
out.mkdir(parents=True, exist_ok=True)
tree = bpy.data.objects['SM_Cypress_Grove']
src = tree.data
assert tree.matrix_world.is_identity, tree.matrix_world
assert [m.name for m in src.materials] == ['Bark','Spray'], list(src.materials)


def read(seq, key, stride=1, dtype=np.int32):
    data = np.empty(len(seq) * stride, dtype=dtype)
    seq.foreach_get(key, data)
    return data.reshape((-1, stride)) if stride > 1 else data


# The source generator emits complete trunks and sprays consecutively.
# Keep the original local coordinates and the vertex/corner order within every tree.
points = read(src.vertices,'co',3,np.float32)
loops = read(src.loops,'vertex_index')
starts = np.append(read(src.polygons,'loop_start'),len(loops))
size = np.diff(starts)
materials = read(src.polygons,'material_index')
colors = read(src.color_attributes['Col'].data,'color',4,np.float32)
uv = read(src.uv_layers['Surface'].data,'uv',2,np.float32)
groups = defaultdict(list)
v = f = 0
while v < len(points):
    x, y, _ = points[v:v+9].mean(axis=0) * (1,-1,1)
    dense = abs(x) < 6000 and abs(y) < 6000
    nv, nf = (3531,1724) if dense else (1272,602)
    start, end = starts[f], starts[f+nf]
    ids = loops[start:end]
    assert ids.min() == v and ids.max() == v+nv-1
    if dense:
        key = 'Court_%d_%d' % (int(x>-1700)+int(x>1700), y>0)
    elif x >= 6000:
        key = 'Ridge_E%d' % (y>0)
    elif x < -6000:
        key = 'West_%d' % (y>0)
    else:
        key = 'Ridge_N' if y>=6000 else 'South'
    groups[key].append((slice(v,v+nv),slice(f,f+nf),slice(start,end)))
    v += nv
    f += nf
assert (v,f) == (len(points),len(materials))

bpy.ops.object.select_all(action='DESELECT')
manifest = {}
for key, pieces in sorted(groups.items()):
    name = 'SM_Grove_' + key
    mesh = bpy.data.meshes.new(name)
    xyz = np.concatenate([points[p] for p,_,_ in pieces])
    faces = np.concatenate([np.arange(q.start,q.stop) for _,q,_ in pieces])
    corners = np.concatenate([np.arange(c.start,c.stop) for _,_,c in pieces])
    indices = []
    base = 0
    for p,_,c in pieces:
        indices.append(loops[c] - p.start + base)
        base += p.stop-p.start
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set('co',xyz.ravel())
    mesh.loops.add(len(corners))
    mesh.loops.foreach_set('vertex_index',np.concatenate(indices).astype(np.int32))
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',(size[faces].cumsum()-size[faces]).astype(np.int32))
    for material in src.materials:
        mesh.materials.append(material)
    mesh.polygons.foreach_set('material_index',materials[faces])
    mesh.update(calc_edges=True)
    # Match detail_finish.smooth without importing the scene generator.
    mesh.polygons.foreach_set("use_smooth",np.ones(len(mesh.polygons),dtype=bool))
    mesh.set_sharp_from_angle(angle=1.14)
    mesh.update()
    mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',colors[corners].ravel())
    mesh.uv_layers.new(name='Surface').data.foreach_set('uv',uv[corners].ravel())
    assert np.array_equal(read(mesh.polygons,'material_index'),materials[faces])
    assert np.array_equal(read(mesh.vertices,'co',3,np.float32)[read(mesh.loops,'vertex_index')],points[loops[corners]])
    assert np.array_equal(read(mesh.uv_layers['Surface'].data,'uv',2,np.float32),uv[corners])
    assert np.array_equal(read(mesh.color_attributes['Col'].data,'color',4,np.float32),colors[corners])
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
        axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True) == {'FINISHED'}
    obj.select_set(False)
    manifest[name] = dict(trees=len(pieces),triangles=len(mesh.loop_triangles),shadow=not key.startswith('Ridge_'))
assert sum(row['trees'] for row in manifest.values()) == 191
assert sum(row['triangles'] for row in manifest.values()) == 398686
assert sum(row['trees'] for row in manifest.values() if not row['shadow']) == 83
(out/'grove.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('JC_GROVE_EXPORTED',len(manifest))
