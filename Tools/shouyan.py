"""Rebuild the two exposed ends of the west stair in the terrace copy."""
from itertools import product
from math import sin
from random import Random

import bmesh


def returns(mesh,face_keys):
    # World cm, expressed as positive offsets from the stair centreline.
    courses=[(2976.,3026.,332.5,660.5,-30.5,50.5),
             (2976.,3026.,332.5,660.5,53.5,134.5),
             (2979.5,3060.5,332.,661.,134.5,151.5)]
    corners={(-x,side*y,z) for a,b,c,d,e,f in courses
             for side,x,y,z in product((-1,1),(a,b),(c,d),(e,f))}
    ids={v.index for v in mesh.vertices if tuple(v.co) in corners}
    slot=mesh.materials.find('Limestone')
    removed={p.index for p in mesh.polygons if set(p.vertices)<=ids}
    assert len(ids)==48 and len(removed)==36 and slot>=0
    assert all(mesh.polygons[i].material_index==slot for i in removed)
    assert all(not ids.intersection(p.vertices) for p in mesh.polygons if p.index not in removed)
    retained=face_keys(mesh,removed)
    start=len(mesh.loop_triangles)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in ids],context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert face_keys(mesh,set())==retained
    bm=bmesh.new()
    bm.from_mesh(mesh)
    col=bm.loops.layers.color['Col']
    uv=bm.loops.layers.uv['Surface']
    rng=Random(1358)
    made=[]

    def face(vertices,gain):
        f=bm.faces.new(vertices)
        f.material_index=slot
        f.normal_update()
        assert f.calc_area()>.01
        made.append(f)
        for corner in f.loops:
            x,y,z=corner.vert.co
            corner[uv].uv=(x/187.,-y/238.) if abs(f.normal.z)>.55 else (
                (x if abs(f.normal.y)>.55 else y)/187.,z/238.)
            wet=min(1.,max(0.,(133.-z)/23.))
            level=gain*(1.-.38*wet)*(1.+.055*sin(.039*y+.08*z))
            corner[col]=(*(1.055*(level*k)**(1./2.4)-.055 for k in (.406,.358,.252)),1.)

    def stone(side,a,b,c,d,lo,hi,core=False):
        # Keep the 3.5 cm outer shelf under the sedges at y=-452 and -578.
        # Stagger vertical joints. The inner backing closes the dry waterline.
        tone=.35 if core else rng.uniform(.71,.93)
        y0,y1=sorted((side*c,side*d))
        cut=[rng.uniform(2.,5.5) for _ in range(4)]
        cut[rng.randrange(4)]+=2.4
        bevel=.54 if hi==134.5 else 1.35
        rings=[]
        heights=[(lo,0.),(hi,0.)] if core else [(lo,.8),(lo+1.25,0.),(hi-1.45,0.),(hi,bevel)]
        for i,(z,inset) in enumerate(heights):
            x,w=-b+inset,-a-inset
            y,h=y0+inset,y1-inset
            k,l,m,n=cut
            pts=[(x,y),(w,y),(w,h),(x,h)] if core else [
                (x+k,y),(w-l,y),(w,y+l),(w,h-m),(w-m,h),(x+n,h),(x,h-n),(x,y+k)]
            ring=[bm.verts.new((u,v,z)) for u,v in pts]
            if i:
                prev=rings[-1]
                for j in range(len(ring)):
                    face((prev[j-1],prev[j],ring[j],ring[j-1]),tone*(.69 if i==1 else 1.))
            rings.append(ring)
        face(tuple(reversed(rings[0])),tone*.42)
        face(rings[-1],tone)

    for side in (-1,1):
        stone(side,2984.,3052.,340.,655.,-28.,147.,True)
        for i,(a,b,c,d,lo,hi) in enumerate(courses):
            seam=(483.,541.,507.)[i]+side*6.
            for s,t in ((c,seam-.68),(seam+.68,d)):
                stone(side,a,3060.5 if i==2 else 3058.,s,t,lo,hi)
    assert len(made)==324 and all(e.is_manifold and e.is_contiguous for f in made for e in f.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate() and len(mesh.loop_triangles)==start+672
    assert retained==face_keys(mesh,set(range(len(mesh.polygons)-len(made),len(mesh.polygons))))
    print('JC_SHOUYAN blocks=12 backing=2 delta=672')
