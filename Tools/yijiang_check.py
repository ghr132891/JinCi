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
lotus=Path(bpy.data.filepath).stem in ('Lotus','JinCi_YiJiangLotus')
xuanbo=Path(bpy.data.filepath).stem in ('Xuanbo','JinCi_YiJiangXuanbo')
chengyi=Path(bpy.data.filepath).stem in ('Chengyi','JinCi_YiJiangChengyi')
current=chengyi or xuanbo or lotus or Path(bpy.data.filepath).stem in ('Regalia','JinCi_YiJiangRegalia')
src=root/('Saved/Chengyi/mesh' if chengyi else 'Saved/Xuanbo/mesh' if xuanbo else 'Saved/Lotus/mesh' if lotus else 'Saved/Regalia/mesh' if current else 'Saved/Veil')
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
    if lotus or xuanbo or chengyi:
        # Check the actual hand surfaces, including nails and rings. Sweep
        # the full range of motion even when the hall is paused mid-spell.
        # The shoulder turns by pitch/roll/yaw, the whole assembly by yaw.
        # Bounds use roll samples padded by the extreme rotation arc; the
        # falling water is swept vertically all the way to the floor.
        for name in ('SM_YiGraceL','SM_YiGraceR'):
            hand=scene_objects[name]
            hand=hand[(hand[:,:,0].max(1)>50*.86)&(hand[:,:,2].min(1)<326*.86)]
            assert len(hand)>3000
            side=1 if name.endswith('L') else -1
            pivot=np.array([0.,55.*side,436.])*.86
            x,y,z=np.moveaxis(hand-pivot,2,0)
            radius=np.hypot(y,z)
            # UE roll about +X is clockwise. Roll is -side * gesture.
            # Bound pitch and both yaw terms by horizontal and axial travel.
            drift=radius*np.radians(.5)
            pitch,yaw,face=np.radians([1.5,1.2,1.4])
            # Group adjacent triangles in narrow depth bands. One large box
            # would fill the void beneath an open palm with the wrist.
            bands=np.floor(hand.mean(1)/6)
            index=np.lexsort(bands.T)
            edges=np.r_[0,np.where((np.diff(bands[index],axis=0)!=0).any(1))[0]+1]
            def reduce(arr,op):
                return op.reduceat(op.reduce(arr,axis=1)[index],edges,axis=0)
            limits=[]
            for angle in np.arange(-5.,11.)*side:
                r=np.radians(angle)
                u,v=y*np.cos(r)-z*np.sin(r),y*np.sin(r)+z*np.cos(r)
                rotated=np.stack([x,u,v],axis=2)
                # For each axis |sin(a)| <= |a| and 1-cos(a) <= a*a/2.
                dx=(abs(v)+drift)*pitch+abs(x)*pitch*pitch*.5
                dz=drift+abs(x)*pitch+(abs(v)+drift)*pitch*pitch*.5
                dy=drift+(abs(x)+dx)*yaw+(abs(u)+drift)*yaw*yaw*.5
                dx+=(abs(u)+drift)*yaw+(abs(x)+dx)*yaw*yaw*.5
                du=(abs(x)+dx)*face+(abs(u+pivot[1])+dy)*face*face*.5
                dx+=(abs(u+pivot[1])+dy)*face+(abs(x)+dx)*face*face*.5
                delta=np.stack([dx,dy+du,dz],axis=2)
                lo=reduce(rotated-delta,np.minimum)+pivot-[0.,0.,1.5]
                hi=reduce(rotated+delta,np.maximum)+pivot+[0.,0.,2.6]
                limits.append((lo,hi))
            lo,hi=map(np.vstack,zip(*limits))
            for part in ('Spate','EddyL','EddyR'):
                pts=scene_objects['SM_Yi'+part]
                travel=np.linalg.norm(pts[:,:,:2],axis=-1).max(1)*np.radians(1.7 if part=='Spate' else 4.)
                expansion=np.column_stack([travel,travel,np.zeros(len(pts))])
                low,high=pts.min(1)-expansion,pts.max(1)+expansion
                low[:,2]=0.
                if part!='Spate':high[:,2]*=1.099
                # Spatial pruning. Treat a gap beyond the 12 cm band as 12.
                ids=np.maximum(low-hi.max(0),lo.min(0)-high).max(1)<12.
                dist=12.
                for a0,b0 in zip(low[ids],high[ids]):
                    near=np.maximum(a0-hi,lo-b0).max(1)
                    if near.min()<dist:
                        dist=near.min()
                        worst=(lo[near.argmin()],hi[near.argmin()],a0,b0)
                print('JC_CHENGYI_HAND' if chengyi else 'JC_XUANBO_HAND' if xuanbo else 'JC_LOTUS_HAND',name,part,'tris',len(hand),'gap',round(float(dist),3))
                assert dist>1.,(name,part,dist,np.array(worst).round(1))
def water_sightlines():
    """Sample the luminous centre through the moving water from approach
    angles. The front-axis test above also covers the whole lamp frame."""
    from math import cos, sin, radians
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    rays = []
    for angle in range(-45, 46, 5):
        theta = radians(angle)
        for pitch in (-12, 0, 12):
            phi = radians(pitch)
            rays.append((angle, pitch, Vector((cos(theta)*cos(phi), sin(theta)*cos(phi), sin(phi)))))
    count = 0
    for part in ('Spate', 'EddyL', 'EddyR'):
        tris = scene_objects['SM_Yi'+part]
        verts = tris.reshape(-1, 3)
        ids = np.arange(len(verts)).reshape(-1, 3)
        tree = BVHTree.FromPolygons(verts.tolist(), ids.tolist(), all_triangles=True)
        yaw = 1.7 if part=='Spate' else 4.
        stretch = (1.,) if part=='Spate' else (.71, 1., 1.099)
        for az in (-yaw, 0., yaw):
            c, s = cos(radians(az)), sin(radians(az))
            for scale in stretch:
                for depth in (0., 15., 42., 80., 144.):
                    for dz in (-6., 0., 6.):
                        origin = Vector((120.*c, -120.*s, (210.+dz+depth)/scale))
                        for angle, pitch, (x, y, z) in rays:
                            # Transform the light-to-viewer ray, not the surface.
                            ray = Vector((x*c+y*s, y*c-x*s, z/scale))
                            hit = tree.ray_cast(origin, ray.normalized())[0]
                            assert hit is None, (part, az, scale, depth, dz, angle, pitch, hit)
                            count += 1
    print('JC_CHENGYI_SIGHTLINES' if chengyi else 'JC_XUANBO_SIGHTLINES', count, 'blocked=0')


if xuanbo or chengyi:
    water_sightlines()

print('JC_READBACK_YI_OK',gap)
