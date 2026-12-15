"""Run in Blender on Art/JinCi_Detail.blend. Do not save over the source scene."""
import sys
import json
from pathlib import Path
import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]

border = '--xiuzhi' in sys.argv
out = root / ('Saved/Xiuzhi' if border else 'Saved/Grove')
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0,str(root/"Tools"))
from grove_source import src,points,loops,size,materials,colors,uv,groups,read

bpy.ops.object.select_all(action='DESELECT')
manifest = {}
for key, pieces in sorted(groups.items()):
    if border and key.startswith('Court_'): continue
    name = ('SM_Xiuzhi_' if border else 'SM_Grove_') + key
    mesh = bpy.data.meshes.new(name)
    xyz = np.concatenate([points[p] for p,_,_ in pieces])
    faces = np.concatenate([np.arange(q.start,q.stop) for _,q,_ in pieces])
    corners = np.concatenate([np.arange(c.start,c.stop) for _,_,c in pieces])
    indices = []
    base = 0
    for p,_,c in pieces:
        indices.append(loops[c] - p.start + base)
        base += p.stop-p.start
    indices = np.concatenate(indices).astype(np.int32)
    if border:
        from xiuzhi import wall_clearance
        wall_clearance(key,pieces,xyz,indices,size[faces])
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set('co',xyz.ravel())
    mesh.loops.add(len(corners))
    mesh.loops.foreach_set('vertex_index',indices)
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
    assert np.array_equal(read(mesh.vertices,'co',3,np.float32)[read(mesh.loops,'vertex_index')],xyz[indices] if border else points[loops[corners]])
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
assert sum(row['trees'] for row in manifest.values()) == (120 if border else 191)
assert sum(row['triangles'] for row in manifest.values()) == (149760 if border else 398686)
assert sum(row['trees'] for row in manifest.values() if not row['shadow']) == 83
(out/'grove.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('JC_GROVE_EXPORTED',len(manifest))
