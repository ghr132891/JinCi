"""Partition Taiting along disconnected islands. Do not cut any stone or leaf."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]
vines='--chuiman' in sys.argv
edition='Chuiman' if vines else 'Fenan'
source='Chuiman' if vines else 'Taiting'
out=root/'Saved'/edition/'mesh'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length=.01
with bpy.data.libraries.load(str(root/f'Art/JinCi_{source}.blend'),link=False) as (_,dst):
    dst.objects=[f'SM_{source}Bank']
bank,=dst.objects
assert bank.matrix_world.is_identity
src=bank.data
assert [m.name for m in src.materials]==['Stone','Leaf','Wood']


def read(items,key,width):
    values=np.empty(len(items)*width,dtype=np.float32)
    items.foreach_get(key,values)
    return values.reshape(-1,width)


xyz=read(src.vertices,'co',3)
uv=read(src.uv_layers['Cloth'].data,'uv',2)
dye=read(src.color_attributes['Col'].data,'color',4)
normal=read(src.corner_normals,'vector',3)
parent=list(range(len(xyz)))


def find(i):
    while parent[i]!=i:
        parent[i]=parent[parent[i]]
        i=parent[i]
    return i


for edge in src.edges:
    a,b=edge.vertices
    parent[find(a)]=find(b)
roots=np.array([find(i) for i in range(len(xyz))])
centres=np.zeros_like(xyz,dtype=np.float64)
np.add.at(centres,roots,xyz)
centre=centres[roots]/np.bincount(roots)[roots,None]
x,y=centre[:,0],-centre[:,1]
sectors=np.where(abs(x)>abs(y),4+2*(x>0)+(y>0),2*(y>0)+(x>0))
faces=[[] for _ in range(8)]
for face in src.polygons:
    faces[sectors[face.vertices[0]]].append(face.index)
assert all(sectors[a]==sectors[b] for a,b in (edge.vertices for edge in src.edges))
manifest={}
for i,group in enumerate(faces):
    name='SM_'+edition+str(i)
    used=np.flatnonzero(sectors==i)
    indices=np.zeros(len(xyz),dtype=int)
    indices[used]=np.arange(len(used))
    polys=[src.polygons[k] for k in group]
    corners=np.array([j for p in polys for j in p.loop_indices])
    m=bpy.data.meshes.new(name)
    m.from_pydata(xyz[used].tolist(),[],[tuple(indices[v] for v in p.vertices) for p in polys])
    m.update()
    assert not m.validate() and len(m.loops)==len(corners)
    m.polygons.foreach_set('use_smooth',[True]*len(group))
    m.set_sharp_from_angle(angle=.70)
    ids=sorted({p.material_index for p in polys})
    for key in ids: m.materials.append(src.materials[key])
    m.polygons.foreach_set('material_index',[ids.index(p.material_index) for p in polys])
    m.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',dye[corners].ravel())
    m.uv_layers.new(name='Cloth').data.foreach_set('uv',uv[corners].ravel())
    m.update()
    assert np.allclose(read(m.corner_normals,'vector',3),normal[corners],atol=.0001)
    assert np.array_equal(read(m.uv_layers['Cloth'].data,'uv',2),uv[corners])
    assert np.array_equal(read(m.color_attributes['Col'].data,'color',4),dye[corners])
    obj=bpy.data.objects.new(name,m)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
        mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
    obj.select_set(False)
    points=xyz[used]*[1,-1,1]
    bounds=[points.min(axis=0).tolist(),points.max(axis=0).tolist()]
    assert max(np.ptp(points,axis=0))<3600,bounds
    manifest[name]=dict(bounds=bounds,triangles=len(m.loop_triangles),slots=[mat.name for mat in m.materials])
    print('JC_FENAN',name,manifest[name],flush=True)
assert sum(v['triangles'] for v in manifest.values())==len(src.loop_triangles)
if not vines: assert len(src.loop_triangles)==214940
(out/'parts.json').write_text(json.dumps(manifest,indent=2))
