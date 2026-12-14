"""Check Blender assembly against its rest data and front-facing seal clearance.

Range bounds include the maximum swell, yaw and sinking travel of the three
water parts, plus bloom and bob of the spring. Hands and the head are
also checked in motion for the Regalia assembly. This checks the front axis,
not visibility from every lateral view.
"""
from pathlib import Path
import bpy
import json
import numpy as np

root=Path(__file__).resolve().parents[1]
current=Path(bpy.data.filepath).stem in ('Regalia','JinCi_YiJiangRegalia')
src=root/('Saved/Regalia/mesh' if current else 'Saved/Veil')
meta=json.loads((src/'parts.json').read_text())
expected={'SM_Yi'+k for k in ('Vesture','GraceL','GraceR','Visage','Spate','EddyL','EddyR','Spring')}
scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH']
assert len(meshes)==len(expected)
assert set(meta)=={o.name for o in meshes}==expected
assert len({o.data.name for o in meshes})==len(meshes)
assert scene.unit_settings.system=='METRIC' and abs(scene.unit_settings.scale_length-.01)<1e-7
scene_objects={}
world_vertices=[]
def data(arr,key,n,dtype=np.float32):
    raw=np.empty(len(arr)*n,dtype=dtype)
    arr.foreach_get(key,raw)
    assert np.isfinite(raw).all()
    return raw.reshape((-1,n))
for ob in meshes:
    m=ob.data
    name=ob.name
    ref=meta[name]
    spring=name=='SM_YiSpring'
    assert ob.parent is None
    assert np.allclose(ob.scale,1 if spring else .86)
    assert np.allclose(ob.location,(120,0,210) if spring else (0,0,0))
    assert np.allclose(ob.rotation_euler,0)
    assert ref['origin']==[0]*3
    assert ref['slots']==[x.name for x in m.materials]
    assert {p.material_index for p in m.polygons}==set(range(len(ref['slots'])))
    assert all(x.node_tree is not None for x in m.materials)
    co=data(m.vertices,'co',3).astype(np.float64)
    co[:,1]*=-1
    assert np.allclose([co.min(axis=0),co.max(axis=0)],ref['bounds'],atol=.001)
    uv=m.uv_layers['Cloth']
    col=m.color_attributes['Col']
    assert col.domain=='CORNER' and col.data_type=='BYTE_COLOR'
    assert len(col.data)==len(m.loops)==len(uv.data)
    rgba=data(col.data,'color',4)
    assert (rgba[:,3]>.99).all()
    assert np.ptp(rgba[:,:3],axis=0).max()>.001
    st=data(uv.data,'uv',2)
    assert np.ptp(st,axis=0).min()>.0001
    m.calc_loop_triangles()
    tris=data(m.loop_triangles,'vertices',3,np.int32)
    assert len(tris)==ref['triangles']
    xyz=co*np.array(ob.scale)+np.array(ob.location)
    world_vertices.append(xyz)
    scene_objects[name]=xyz[tris]
    print('Read:',name,len(tris),'triangles',len(m.loops),'corners Col, Cloth, slots, bounds, transforms OK')
print('source',len(meshes),'meshes',sum(len(tris) for tris in scene_objects.values()),'triangles',len(set(x for m in meta.values() for x in m['slots'])),'materials')
print('combined bounds, cm',np.array([np.vstack(world_vertices).min(0),np.vstack(world_vertices).max(0)]).round(2))
target=scene_objects.pop('SM_YiSpring')
# Include the extra 8 percent bloom and lamp sway at each triangle.
offset=target-np.array([120.,0.,210.])
expanded=target+.08*offset
lower=np.minimum(target,expanded)-[0.,0.,1.1]
upper=np.maximum(target,expanded)+[0.,0.,1.1]
target=np.concatenate([lower,upper],axis=1)
a,b=target.min(axis=(0,1)),target.max(axis=(0,1))
print('full marker bounds',a.round(2),b.round(2))
print('Conservative front-axis clearance for the water and spring.')

print('Spin through +/-4 degrees, Z scale 100..110%, including interpolated poses.')
# Overlap projected triangle bounding boxes, adding the arc travelled
# between angular samples. Compare depths wherever the boxes overlap.
def clear(pts,water):
    first=pts.min(1)
    last=pts.max(1)
    if water:
        last[:,2]*=1.1
        first[:,2]-=383
    else:
        last[:,2]+=2.6
        first[:,2]-=1.5
    mask=(last[:,2]>=a[2])&(first[:,2]<=b[2])&(first[:,1]<=70)&(last[:,1]>=-70)
    cand=pts[mask]
    if not len(cand):return np.inf,np.inf
    first=first[mask]
    last=last[mask]
    start,end=target.min(1),target.max(1)
    gap=np.inf
    back=np.inf
    for angle in np.arange(-3.875,4,.25) if water else np.arange(-1.375,1.5,.25):
        c=np.cos(np.radians(angle))
        d=np.sin(np.radians(angle))
        x=c*cand[:,:,0]-d*cand[:,:,1]
        y=d*cand[:,:,0]+c*cand[:,:,1]
        rad=np.linalg.norm(cand[:,:,:2],axis=-1).max(axis=1)*np.radians(.125)
        right=x.max(1)+rad
        lefty=y.min(1)-rad
        righty=y.max(1)+rad
        maybe=(lefty<=b[1])&(righty>=a[1])
        if not maybe.any():continue
        back=min(back,a[0]-right[maybe].max())
        probe=maybe&(right>=a[0]-12.)
        for index in np.where(probe)[0]:
            flag=(start[:,1]<=righty[index])&(end[:,1]>=lefty[index])&(start[:,2]<=last[index,2])&(end[:,2]>=first[index,2])
            if flag.any():
                gap=min(gap,start[flag,0].min()-right[index])
    return min(gap,12.),back
gap=np.inf
for name,pts in scene_objects.items():
    w=name.startswith(('SM_YiSpate','SM_YiEddy'))
    test=clear(pts,w)
    print(name,'triangle clearance %.3f cm (capped at 12); back plane %.3f cm'%test)
    gap=min(gap,test[0])
assert gap>1.
if current:
    # An angular arc length bounds the motion of each arm vertex even
    # when warning, tide and posture offsets land on the same frame.
    for side,name in [(1,'SM_YiGraceL'),(-1,'SM_YiGraceR')]:
        pts=scene_objects[name]
        socket=np.array([0.,55.*side,436.])*.86
        radius=np.linalg.norm(pts-socket,axis=-1)
        roll=4.9+2.75+1.7+.97
        drift=radius*np.radians(roll+1.5+1.2+1.4)+np.linalg.norm(socket[:2])*np.radians(1.4)+2.6
        lo=(pts-drift[:,:,None]).min(axis=1)
        hi=(pts+drift[:,:,None]).max(axis=1)
        dist=np.max(np.maximum(lo-b,a-hi),axis=-1).min()
        print('JC_REGALIA_ARM',name,'min_gap=%.3f'%dist)
        assert dist>1.
    # Bound the highest crown point under any pivot rotation.
    neck=465*.86
    head=scene_objects['SM_YiVisage'].reshape(-1,3)
    max_head=neck+np.linalg.norm(head-[0,0,neck],axis=1).max()+2.6
    assert max_head<548., max_head
    print('JC_REGALIA_CROWN ceiling=548 max_cm=%.3f min_gap=%.3f'%(max_head,548.-max_head))
    for part in ('Spate','EddyL','EddyR'):
        points=scene_objects['SM_Yi'+part].reshape(-1,3)
        radius=np.linalg.norm(points[:,:2],axis=1).max()
        sink=290. if part=='Spate' else 290.*1.32
        peak=points[:,2].max()*(1. if part=='Spate' else 1.099)-sink*.999
        assert peak<0 and radius<205., (part,radius,peak)
        print('JC_REGALIA_SINK',part,'max_at_hide=%.3f radius=%.3f'%(peak,radius))
print('JC_READBACK_YI_OK',gap)
