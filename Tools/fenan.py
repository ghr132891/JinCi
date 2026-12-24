"""Select or partition bank meshes without cutting connected islands."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]
beipu='--beipu' in sys.argv
north='--beidun' in sys.argv or beipu
fern='--xijue' in sys.argv
west='--xidun' in sys.argv or fern
assert not (west and north)
corner='--jiaodun' in sys.argv or north or west
coping='--yanan' in sys.argv or corner
vines='--chuiman' in sys.argv or coping
high='--wangchi' in sys.argv
rushes='--puxian' in sys.argv
assert sum((vines,high,rushes))<=1
edition='Wangchi' if high else 'Chuiman' if vines else 'Fenan'
source='Chengting' if high else 'Chuiman' if vines else 'Taiting'
out=root/'Saved'/edition/'mesh'
master=root/f'Art/JinCi_{source}.blend'
if coping:
    edition='Xidun' if west else 'Beidun' if north else 'Jiaodun' if corner else 'Yanan'
    out=root/'Saved'/edition/'mesh'
if beipu or fern:
    edition=source='Xijue' if fern else 'Beipu'
    out=root/'Saved'/edition/'mesh'
    master=out.parent/'source/study.blend'
if rushes:
    edition=source='Puxian'
    tag=sys.argv[sys.argv.index('--puxian')+1]
    assert tag.isascii() and tag.isalnum()
    out=root/'Saved'/edition/tag/'mesh'
    master=out.parent/'source/study.blend'
out.mkdir(parents=True,exist_ok=not rushes)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length=.01
with bpy.data.libraries.load(str(master),link=False) as (_,dst):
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
if high:
    # Keep the whole island if even its tip can reach the flood surface.
    # Retain the full coping and a margin below it for wind and tide.
    peak=np.full(len(xyz),-np.inf)
    np.maximum.at(peak,roots,xyz[:,2])
    sectors=np.where(peak[roots]>=101.,0,-1)
    removed=xyz[sectors<0]
    assert np.max(removed[:,2])<101. and len(src.loop_triangles)==101956
    print('JC_WANGCHI_HIDDEN',len(removed),'max_z',float(np.max(removed[:,2])))
faces=[[] for _ in range(1 if high else 8)]
for face in src.polygons:
    region=sectors[face.vertices[0]]
    if region>=0: faces[region].append(face.index)
assert all(sectors[a]==sectors[b] for a,b in (edge.vertices for edge in src.edges))
manifest={}
for i,group in enumerate(faces):
    if beipu and i not in (3,7): continue
    if west and i not in ((2,5) if fern else (0,2)): continue
    if coping and not (beipu or west) and i!=(3 if north else 1): continue
    if rushes and i!=4: continue
    name='SM_'+edition+('Bank' if high else str(i))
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
    if coping and (not beipu or i==3) and (not fern or i==2):
        sys.path.insert(0,str(root/'Tools'))
        from yanan import roll
        m=roll(m,read,corner,north=north or (west and i==2),west=west)
    obj=bpy.data.objects.new(name,m)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
        mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
    obj.select_set(False)
    points=read(m.vertices,'co',3)*[1,-1,1]
    bounds=[points.min(axis=0).tolist(),points.max(axis=0).tolist()]
    assert max(np.ptp(points,axis=0))<(6300 if high else 3600),bounds
    manifest[name]=dict(bounds=bounds,triangles=len(m.loop_triangles),slots=[mat.name for mat in m.materials])
    print('JC_FENAN',name,manifest[name],flush=True)
total=sum(v['triangles'] for v in manifest.values())
if beipu:
    assert total==22530+606+29468+len(src.loop_triangles)-225074
    for i,original in ((3,23136),(7,29468)):
        part=manifest['SM_Beipu'+str(i)]
        assert part['slots']==['Stone','Leaf','Wood'] and original<part['triangles']<original+18000
elif fern:
    assert total==24428+23938+len(src.loop_triangles)-225074
    for i,original in ((2,24428),(5,23938)):
        part=manifest['SM_Xijue'+str(i)]
        assert part['slots']==['Stone','Leaf','Wood'] and original<part['triangles']<original+22000
elif west:
    for i,original in ((0,44724),(2,23822)):
        part=manifest['SM_Xidun'+str(i)]
        assert part['slots']==['Stone','Leaf','Wood'] and part['triangles']==original+606
elif north:
    assert total==22530+606 and manifest['SM_Beidun3']['slots']==['Stone','Leaf','Wood']
elif corner:
    assert total==27950+9*62+32+16 and manifest['SM_Jiaodun1']['slots']==['Stone','Leaf','Wood']
elif coping:
    assert 27830<total<28000 and manifest['SM_Yanan1']['slots']==['Stone','Leaf','Wood']
elif rushes:
    assert total-23648==len(src.loop_triangles)-225074
    assert 23648<total<38000 and manifest['SM_Puxian4']['slots']==['Stone','Leaf','Wood']
elif high:
    assert total==sum(1 for f in src.loop_triangles if sectors[f.vertices[0]]==0)
    assert total<80000 and manifest['SM_WangchiBank']['slots']==['Stone','Leaf','Wood']
else:
    assert total==len(src.loop_triangles)
    if not vines: assert total==214940
(out/'parts.json').write_text(json.dumps(manifest,indent=2))
