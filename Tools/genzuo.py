"""Root flare, moss shelves and swept fern groups on the east return of the pond."""
from math import cos,sin,tau
from random import Random

import numpy as np
from mathutils import Vector
import grove_source as grove
from genpan import Bed,Z,radial
from qiangyin import colony


def sites():
    starts=sorted(part.start for key,items in grove.groups.items() if key.startswith("Court_")
                  for part,_,_ in items)
    assert len(starts)==71
    found={}
    for i in (14,19,20,22,24):
        p=grove.points[starts[i]:starts[i]+9]
        centre=p.mean(0)
        radius=float(np.linalg.norm(p[0]-centre))
        x,y,z=centre
        assert 3650<x<5450 and 2500<y<4300 and 147<=z<=151 and 36<radius<69
        found[i]=Vector((x,y,150.)),radius
    a,r=found[20]
    b,s=found[24]
    assert (a-b).length<r+s
    # One pocket in the paving for both stems. Keep both original trees.
    found[20]=a.lerp(b,s/(r+s)),.5*((a-b).length+r+s)
    del found[24]
    return found


def select(tiles):
    assert len(tiles)==952*71
    ids=np.arange(len(tiles))//952
    for i in (14,19,20,24):
        assert (tiles[ids==i]==8).all()
    # Never cut individual fronds. Thirty polygons on the far side of
    # tree 22 belong to complete clusters in tile 7 and remain there.
    assert np.array_equal(np.bincount(tiles[ids==22],minlength=9)[7:],[30,922])
    return ~np.isin(ids,[14,19,20,22,24])


def verge(bed,index,centre,radius):
    # Follow the run of the roots with overlapping, tapered cushions. Leave
    # breaks at the water end so the player can see the dry flagstones.
    rng=Random(14321+index*113)
    rand=rng.uniform
    sectors={14:(2.91,4.49),19:(3.41,1.06),20:(2.49,),22:(2.83,.75,1.82)}
    for axis in sectors[index]:
        for i in range(8):
            a=axis+rand(-.43,.43)
            f,w=radial(a),radial(a+tau*.25)
            pivot=centre+f*(radius+rand(36.,116.))
            rx,ry=rand(17,46),rand(10,24)
            h=rand(4.,11.)
            pts=[pivot+Z*h]
            light=[(1.1,.91)]
            faces=[]
            for j in range(11):
                angle=tau*j/11
                offset=(f*(rx*cos(angle))+w*(ry*sin(angle)))*rand(.76,1.19)
                pts.extend([pivot+offset*.63+Z*(h*rand(.56,.88)),pivot+offset-Z*2.4])
                light.extend([(rand(.65,1.09),.78),(.42,.56)])
                k,l=1+2*j,1+2*((j+1)%11)
                faces.extend([(0,k,l),(k,k+1,l+1,l)])
            bed.add(0,pts,faces,rng.choice([(.106,.146,.048),(.089,.115,.042),(.149,.15,.074)]),light)
    colony(bed,index,centre,radius,pockets={
        14:((3.45,.46,48),),19:((2.91,.32,54),),20:((2.82,.34,43),),
        22:((2.24,.38,57),(.72,.28,32))})


def build():
    bed=Bed(wind=True)
    for index,(p,r) in sites().items():
        bed.grow(index,p,r,fine=True,sparse=index in (19,20))
        verge(bed,index,p,r)
    xyz=np.asarray(bed.xyz)
    assert np.isfinite(xyz).all() and (xyz[:,0]>3400).all()
    assert xyz[:,0].max()<5680 and xyz[:,1].min()>2250 and xyz[:,1].max()<4500
    assert 110<xyz[:,2].min() and xyz[:,2].max()<370
    assert set(bed.slots)=={0,1,2}
    print("JC_GENZUO_PLANT",len(bed.faces),xyz.min(0),xyz.max(0),flush=True)
    return bed.chunk(east=True)
