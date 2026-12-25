"""Re-bed the north-west paving in the existing terrace and walkway copies."""
from itertools import product
from math import sin
from random import Random

import bmesh


def dress(mesh,walk,face_keys,*,landing=False):
    # Absolute west / north distances in court cm. Both axes reverse
    # in Blender, so the top winding is preserved.
    boxes=([(2654.5,2945.5,3000.5,3259.5,145.,153.),
            (3003.5,3276.5,2629.,2933.,145.,153.)] if walk else
           [(2761.5,2988.5,2970.5,3015.5,114.,150.),
            (2979.5,3060.5,2649.,2978.,134.5,151.5)])
    # Continue down the west walk as far as the last intact slab
    # before the landing. The cap stones have a different spacing.
    for j in range(1,6):
        boxes.append((3003.5,3276.5,2629.-307*j,2933.-307*j,145.,153.) if walk else
                     (2979.5,3060.5,2649.-331*j,2978.-331*j,134.5,151.5))
    if landing:
        assert walk
        boxes.extend((3003.5,3276.5,y,y+304.,145.,153.) for y in (480.,787.))
    assert len(boxes)==(9 if landing else 7)
    corners={(-x,-y,z) for a,b,c,d,e,f in boxes for x,y,z in product((a,b),(c,d),(e,f))}
    ids={v.index for v in mesh.vertices if tuple(v.co) in corners}
    assert len(ids)==len(corners)==8*len(boxes)
    slot=mesh.materials.find('Limestone')
    faces={p.index for p in mesh.polygons if set(p.vertices)<=ids}
    assert len(faces)==6*len(boxes) and all(mesh.polygons[k].material_index==slot for k in faces)
    assert all(not ids.intersection(p.vertices) for p in mesh.polygons if p.index not in faces)
    retained=face_keys(mesh,faces)
    start=len(mesh.loop_triangles)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in ids],context='VERTS')
    bm.to_mesh(mesh)
    mesh.update()
    assert face_keys(mesh,set())==retained
    if not walk:
        bm.free()
        assert len(mesh.loop_triangles)==start-84
        print('JC_JIAOPU_STONE removed=7 retained=',len(mesh.loop_triangles))
        return

    # Restart after deleting boxes so their vacant face slots cannot
    # interleave new paving loops with the retained platform indices.
    bm.free()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    rng=Random(11350)
    col=bm.loops.layers.color['Col']
    uv=bm.loops.layers.uv['Surface']
    blocks=[]
    def flag(a,b,c,d):
        # Stagger the paving joints. Set the inner row just behind the
        # wall's buried edge at 3007, with a drop towards the water.
        assert (a>=3007.5 or c>=3007.5) and min(b-a,d-c)>42.
        assert all(min(b,r)<=max(a,l) or min(d,t)<=max(c,s) for l,r,s,t in blocks)
        blocks.append((a,b,c,d))
        gain=rng.uniform(.83,1.08)
        phase=rng.uniform(0.,6.28)
        crown=rng.uniform(152.58,153.08)-(1.04 if b<=3075. and d<=3083. else .25)
        cut=[rng.uniform(1.1,3.4) for _ in range(4)]
        cut[rng.randrange(4)]+=rng.uniform(.4,1.8)
        def face(loop,tone):
            f=bm.faces.new(loop)
            f.material_index=slot
            f.normal_update()
            assert f.calc_area()>.01
            horizontal=abs(f.normal.z)>.55
            for corner in f.loops:
                x,y,z=corner.vert.co
                # The source blocks use 187 x 238 cm surface projection.
                corner[uv].uv=(x/187.,-y/238.) if horizontal else ((x if abs(f.normal.y)>.55 else y)/187.,z/238.)
                level=gain*tone*(1.+.051*sin(phase+x*.112+y*.023))
                # BMesh BYTE_COLOR stores sRGB bytes. Each limestone
                # component here lies above the linear toe of sRGB.
                corner[col]=(*(1.055*(level*k)**(1./2.4)-.055 for k in (.406,.358,.252)),1.)
            return f
        rings=[]
        for i,(h,bevel) in enumerate(((140.,.45),(crown-1.25,0.),(crown,1.56))):
            x0,x1,y0,y1=a+bevel,b-bevel,c+bevel,d-bevel
            k,l,m,n=cut
            stations=((x0+k,y0),(x1-l,y0),(x1,y0+l),(x1,y1-m),
                      (x1-m,y1),(x0+n,y1),(x0,y1-n),(x0,y0+k))
            ring=[]
            for j,(x,y) in enumerate(stations):
                wear=.21*sin(phase+2.1*(((j+1)//2)%4))+.035*sin(phase+j)
                fall=.52*max(0.,1.-(max(x,y)-3008.)/112.)
                ring.append(bm.verts.new((-x,-y,h-(wear+fall if i else 0.))))
            rings.append(ring)
            if i:
                lower=rings[i-1]
                for j in range(8):
                    face([lower[j-1],lower[j],ring[j],ring[j-1]],.5 if i==1 else .8)
            else:
                face(ring[::-1],.45)
        mid=bm.verts.new((-(a+b)/2.,-(c+d)/2.,crown+.16))
        for j in range(8):
            assert face([ring[j-1],ring[j],mid],1.).normal.z>.99
        assert all(e.is_manifold and e.is_contiguous for v in [mid]+sum(rings,[]) for e in v.link_edges)

    # Narrow outer courses at the coping, broader paving at the back.
    for lo,hi,seams in [(3007.5,3083.,(2654.5,2760.,2852.,2950.,3066.)),
                         (3084.4,3259.5,(2654.5,2802.,2945.5))]:
        for a,b in zip(seams,seams[1:]): flag(a+.65,b-.65,3017. if lo<3010. and a<2760. else lo,hi)
    for lo,hi,seams in [(3008.,3074.,(2629.,2747.,2859.,2950.,3006.5)),
                         (3075.4,3276.5,(2629.,2772.,2933.))]:
        for c,d in zip(seams,seams[1:]): flag(lo,hi,c+.65,d-.65)
    # Three broken courses. Offset the two long joints to avoid a
    # regular grid when seen obliquely from the approach to the steps.
    for lo,hi,count in ((3008.,3074.,14),(3075.4,3163.,9),(3164.4,3276.5,9)):
        seams=[1094.]
        for j in range(1,count):
            offset=42. if lo>3164. else 0.
            seams.append(1094.+1534.*j/count+offset+rng.uniform(-15.,15.))
        seams.append(2628.)
        for c,d in zip(seams,seams[1:]):
            flag(lo,hi,c+.65,d-.65)
    if landing:
        # The two cap stones next to the stair are still part of the
        # terrace. Stop 1.5 cm behind them and 60 cm clear of the risers.
        # Keep the old RNG sequence for all 44 existing blocks.
        for a,b,seams in ((3062.,3145.,(480.,573.,694.,795.,910.,995.,1092.5)),
                          (3146.5,3276.5,(480.,635.,780.,938.,1092.5))):
            for c,d in zip(seams,seams[1:]):
                flag(a,b,c+.65,d-.65)
        flag(3008.,3060.5,994.,1091.85)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert len(blocks)==(55 if landing else 44) and not mesh.validate()
    count=len(blocks)*25
    new={p.index for p in mesh.polygons if p.index>=len(mesh.polygons)-count}
    colors=mesh.color_attributes['Col'].data
    tops=[colors[p.loop_start].color[0] for p in mesh.polygons if p.index in new and p.normal.z>.99]
    assert len(tops)==8*len(blocks) and .32<sum(tops)/len(tops)<.48
    print('JC_JIAOPU_LINEAR',sum(tops)/len(tops))
    kept=face_keys(mesh,new)
    assert kept==retained, ((kept-retained).total(),(retained-kept).total())
    delta=len(blocks)*46-len(boxes)*12
    assert len(mesh.loop_triangles)==start+delta
    print(f'JC_JIAOPU_WALK removed={len(boxes)} blocks={len(blocks)} delta={delta} total=',len(mesh.loop_triangles))
