"""Outer groves. Run from baixi.py with --yunbai or --dongbai in JinCi_Detail.blend."""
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


def crown(xyz,seed,original_top=None):
    # Displace the whole connected tree, not individual branch ends.
    # A quadratic lean leaves the base and its initial tangent unchanged.
    root=xyz[:9].mean(axis=0)
    h=(xyz[:,2].max() if original_top is None else original_top)-root[2]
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


def distant(mesh,face):
    """Six triangles per scale spray on the second ridge. Fold the two wings
    around a raised spine and give the lateral tip its own tilted plane."""
    a=g.starts[face]
    ids=g.loops[a:a+8]
    tip,base,right,far=(V(g.points[ids[i]]) for i in (0,3,5,6))
    root=(base+far)*.5
    axis=(tip+right)*.5-root
    wing=far-base
    w=wing.normalized()
    n=axis.cross(w).normalized()
    if n.z<0: n.negate()
    rand=Random(int(face)+653).uniform
    span=min(wing.length,axis.length*1.24)*rand(.75,1.05)
    rgb=V(g.colors[a,:3])*rand(.89,1.11)
    side=1 if rand(-1,1)>0 else -1
    joint=root+axis*.42+n*span*rand(.085,.18)
    apex=root+axis+w*span*rand(-.19,.19)
    left=joint-w*span*.47-n*span*rand(.09,.26)
    right=joint+w*span*.48-n*span*rand(.09,.26)
    # Sharing vertex 2 also shares its wind weight.
    end=joint+axis*rand(.28,.49)+span*(side*w*rand(.38,.60)+n*rand(-.34,.40))
    cross=(end-joint).cross(w*side+n*.62).normalized()*(span*.245)
    mid=joint.lerp(end,.48)
    pts=[root,left,joint,right,apex,mid-cross,mid+cross,end]
    assert abs((left-root).dot((joint-root).cross(apex-root)))>.0001,face
    mesh.add(pts,[(0,1,2),(0,2,3),(1,4,2),(2,4,3),(2,5,6),(6,5,7)],
             [(.5,.014),(.014,.42),(.487,.42),(.986,.42),(.46,.94),
              (.18,.63),(.81,.63),(.46,.94)],
             [(*(rgb*gain),t) for gain,t in ((.67,0),(.8,.18),(.91,.18),(.88,.18),
                                             (1.18,1),(.92,.48),(1.01,.48),(1.23,.94))])


def build(key,pieces,mesh,wood,sprout,yinlin=False,cengbai=False,lingcui=False):
    if cengbai:
        from cengbai import spray
    reference_heights=[]
    east=key.startswith('Ridge_E')
    ranges=[]
    back=front=0
    for p,q,_ in pieces:
        x,y,_=g.points[p.start:p.start+9].mean(axis=0)
        far=east and (x>8000 or abs(y)>6000)
        back+=int(far)
        terrace=lingcui and key=='Ridge_E1' and not far and 1000<=-y<=4600
        front+=int(terrace)
        # Use the previous crown height for the lean transform so the
        # trunk and woody forks stay fixed when only leaf geometry changes.
        reference=type(mesh)() if cengbai else mesh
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
                if far:
                    distant(reference,face)
                else:
                    sprout(reference,None,face,layered=j>=33)
                if cengbai:
                    spray(mesh,face,far,j>=33,terrace)
        reference_heights.append(np.float32(max(v[2] for v in reference.verts)) if cengbai else None)
        tree=slice(offset,len(mesh.verts))
        ranges.append((tree,None,None))
    # The southern tile consumes the previous random sequence used for the
    # reference crown heights. Keep it out of this single-asset export.
    if lingcui and key=='Ridge_E0': return {}
    xyz=np.asarray(mesh.verts,dtype=np.float32)
    before=[xyz[s.start:s.start+9].copy() for s,_,_ in ranges]
    shapes=[crown(xyz[s],p.start,h) for (s,_,_),(p,_,_),h in zip(ranges,pieces,reference_heights)]
    indices=np.fromiter((i for face in mesh.faces for i in face),np.int32)
    counts=np.array([len(f) for f in mesh.faces],dtype=np.int32)
    wall_clearance(key,ranges,xyz,indices,counts)
    for base,(s,_,_) in zip(before,ranges):
        assert np.array_equal(base,xyz[s.start:s.start+9])
    assert np.isfinite(xyz).all() and np.all(xyz[:,0]*(1 if east else -1)>4700)
    mesh.verts=xyz
    name=('SM_Dongbai_' if east else 'SM_Yunbai_')+key
    expected=3624*(len(pieces)-back)+1860*back
    if cengbai:
        assert east and not yinlin
        name='SM_Cengbai_'+key
        expected=4614*(len(pieces)-back)+2382*back
    if yinlin:
        assert east
        from yinlin import trim
        name='SM_Yinlin_'+key
        return trim(name,mesh,indices,counts,expected,len(pieces))
    if lingcui:
        assert cengbai and key=='Ridge_E1' and front==7 and len(pieces)==31
        name='SM_Lingcui_Ridge_E1'
        print('JC_LINGCUI_BAKE trees',len(pieces),'reshaped',front,'sprays',front*153)
    count=mesh.export(name,False)
    assert count==expected,(count,expected)
    ue=xyz*(1,-1,1)
    print("JC_CENGBAI_BAKE" if cengbai else "JC_DONGBAI_BAKE" if east else "JC_YUNBAI_BAKE",name,len(pieces),count,"back",back,"growth",np.round(np.ptp(shapes,axis=0),3),flush=True)
    return {name:dict(trees=len(pieces),triangles=count,slots=['Bark','Spray'],
                      bounds=[ue.min(axis=0).tolist(),ue.max(axis=0).tolist()])}
