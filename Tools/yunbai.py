"""West outer grove. Run from baixi.py with --yunbai in JinCi_Detail.blend."""
from math import cos,sin,tau
from random import Random

import numpy as np
from mathutils import Vector as V

import grove_source as g
from xiuzhi import wall_clearance


def fork(mesh,a,b,r,colour):
    """Join the shared origin of two outer sprays to the bough below them."""
    axis=(b-a).normalized()
    u=axis.cross(V((0,0,1))).normalized()
    v=axis.cross(u)
    assert u.length>.999 and (b-a).length>r*8
    start=len(mesh.verts)
    for center,width in ((a,r),(b,r*.29)):
        for k in range(3):
            angle=k*tau/3
            mesh.verts.append(center+width*(u*cos(angle)+v*sin(angle)))
    for k in range(3):
        j=(k+1)%3
        mesh.faces.append((start+k,start+j,start+3+j,start+3+k))
        mesh.uv.extend(((k*.03,0),((k+1)*.03,0),((k+1)*.03,.39),(k*.03,.39)))
        mesh.colors.extend([colour]*4)
        mesh.slots.append(0)


def crown(xyz,seed):
    # Displace the whole connected tree, not individual branch ends.
    # A quadratic lean leaves the base and its initial tangent unchanged.
    root=xyz[:9].mean(axis=0)
    h=xyz[:,2].max()-root[2]
    t=np.clip((xyz[:,2]-root[2]-120)/(h-120),0,1)
    rng=Random(int(seed)+2257)
    width=rng.uniform(.86,1.21)
    bearing=rng.uniform(0,tau)
    gain=rng.uniform(-.045,.193)
    reach=rng.uniform(.037,.105)
    spread=(width-1)*np.sin(t*np.pi)
    xyz[:,:2]+=(xyz[:,:2]-root[:2])*spread[:,None]
    xyz[:,:2]+=np.outer(h*reach*t*t,[cos(bearing),sin(bearing)])
    xyz[:,2]+=h*gain*t*t
    return gain,width


def build(key,pieces,mesh,wood,sprout):
    ranges=[]
    for p,q,_ in pieces:
        offset=len(mesh.verts)
        assert wood(p,q,mesh,None)==99+17*15
        foliage=np.flatnonzero(g.materials[q])+q.start
        assert len(foliage)==306 and np.all(foliage[1::2]==foliage[::2]+1)
        for j,triplet in enumerate(foliage[::2].reshape(-1,3)):
            def origin(face):
                idx=g.loops[g.starts[face]:g.starts[face]+8]
                return (V(g.points[idx[3]])+V(g.points[idx[6]]))*.5
            a,b,end=map(origin,triplet)
            assert (end-b).length<.005
            fork(mesh,a,b,(b-a).length*.057,g.colors[g.starts[q.start]])
            for face in triplet:
                sprout(mesh,None,face,layered=j>=33)
        tree=slice(offset,len(mesh.verts))
        ranges.append((tree,None,None))
    xyz=np.asarray(mesh.verts,dtype=np.float32)
    before=[xyz[s.start:s.start+9].copy() for s,_,_ in ranges]
    shapes=[crown(xyz[s],p.start) for (s,_,_),(p,_,_) in zip(ranges,pieces)]
    indices=np.fromiter((i for face in mesh.faces for i in face),np.int32)
    counts=np.array([len(f) for f in mesh.faces],dtype=np.int32)
    wall_clearance(key,ranges,xyz,indices,counts)
    for base,(s,_,_) in zip(before,ranges):
        assert np.array_equal(base,xyz[s.start:s.start+9])
    assert np.isfinite(xyz).all() and np.all(xyz[:,0]<-4700)
    mesh.verts=xyz
    name='SM_Yunbai_'+key
    count=mesh.export(name,False)
    assert count==3624*len(pieces),count
    ue=xyz*(1,-1,1)
    print("JC_YUNBAI_BAKE",name,len(pieces),count,"growth",np.round(np.ptp(shapes,axis=0),3),flush=True)
    return name,dict(trees=len(pieces),triangles=count,slots=['Bark','Spray'],
                     bounds=[ue.min(axis=0).tolist(),ue.max(axis=0).tolist()])
