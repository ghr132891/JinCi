"""Mounded soil and woody, forked cypress sprays beside the east paving."""
from math import sin,cos,tau
from random import Random

import numpy as np
from mathutils import Vector as V
from genpan import Bed, Z, radial, finish_layers
from qinggen import blade, edge
from zhiya import sweep


def hollow(bed,core,rim,rng):
    # Keep the buried edge of the old bed, then break its 17 straight
    # segments into short, scalloped banks. The surrounding walk stays clear.
    pts=[core]
    light=[(.67,.60)]
    faces=[]
    count=3*len(rim)
    tips=[]
    r=rng.uniform
    for i in range(count):
        a=tau*i/count
        k=i//3
        d=rim[k].lerp(rim[(k+1)%len(rim)],(i%3)/3)-core
        d.z=0
        d*=r(.89,1.02)
        f=d.normalized()
        w=Z.cross(f)
        # The Blender loop runs clockwise.
        for j,t in enumerate((.13,.25,.38,.51,.63,.74,.83,.90,.96,1.)):
            b=core+d*t+w*r(-2.,2.)
            rough=sin(.093*b.x+.058*b.y)+.62*sin(.19*b.y-.137*b.x)+.32*sin(.22*b.x)
            b.z=150.+(10.8-8.*t+rough*2.+1.9*cos(4*a+t*6))*(1.-t**10)-2.1*t**8
            pts.append(b)
            light.append((max(.41,.9+.22*rough+.14*cos(a*8)+r(-.09,.09)),.72+.18*t))
            u,v=1+10*i+j,1+10*((i+1)%count)+j
            faces.append((0,v,u) if j==0 else (u-1,v-1,v,u))
        if i%6==2:
            anchor=core+d*.98
            anchor.z=150.
            tips.append((anchor,f,w,r(32,60)))
        if i%3==1:
            foot=core+d*r(.74,.94)
            foot.z=149.
            pigment=rng.choice(((.102,.165,.046),(.143,.185,.062),(.118,.192,.097)))
            for j in range(rng.randint(6,10)):
                direction=radial(a+2.4*j)
                side=Z.cross(direction)
                p=foot+direction*r(1.,10.)
                h=r(14.,39.)
                arch=r(.4,1.15)
                end=p+direction*h*arch+Z*h*(1.15-.47*arch)
                half=r(.72,1.36)
                blade(bed,p,direction,side,h,arch,end,half,(side+Z*r(-.4,.4))*half,pigment,r(1.3,1.9))
    bed.add(0,pts,faces,(.153,.130,.074),light)
    edge(bed,V((core.x,core.y,150.)),59,tips,distant=True)


def bough(bed,axis,index,rng):
    # Root and tip come from the lower and upper edges of the original
    # folded card. Leave gaps between the sprays facing the walking line.
    foot=V(axis[:3].mean(axis=0))
    foot.z=149.
    reach=V(axis[3:].mean(axis=0)-axis[:3].mean(axis=0))
    assert reach.z>0 and reach.length>70
    f=V((reach.x,reach.y,0.)).normalized()
    w=Z.cross(f)
    r=rng.uniform
    bend=r(-.11,.11)*reach.length
    path=[]
    for j in range(6):
        t=j/5
        p=foot+f*(reach.dot(f)*.82*t**1.48)+w*(sin(t*3.14)*bend)
        path.append(p+Z*(reach.z*.86*t+15*sin(t*2.7)))
    sweep(bed,path,[2.4,1.95,1.55,1.12,.73,.38],5,(.151,.083,.039),rng)
    tone=rng.choice(((.043,.114,.052),(.049,.151,.073),(.092,.174,.084),(.062,.133,.058)))
    for j in range(1,6):
        stem=(path[j]-path[j-1]).normalized()
        for sign in (-1,1):
            root=path[j].lerp(path[j-1],.38 if sign<0 else 0.)
            vec=(stem*.81+w*sign*r(.38,1.1)+Z*r(.0,.7)).normalized()
            twig=vec*r(23.,40.)*(1.07-.055*j)
            lateral=vec.cross(f+Z*.08).normalized()
            tip=root+twig
            sweep(bed,[root,tip],[.59,.19],3,(.109,.076,.031),rng)
            # Overlapping, folded sprays taper along both sides of the twig.
            for k in range(7):
                t=k/7
                p=root+twig*t
                d=(vec+lateral*((-1 if k%2 else 1)*(.76-.54*t))+Z*.24).normalized()
                span=r(12.,22.)*(1.-.27*t)
                width=span*r(.11,.21)
                wing=d.cross(w+Z*.52).normalized()*width
                ridge=wing.cross(d)*.45
                mid=p+d*(span*.46)
                vertices=[p,mid-wing,mid+ridge,mid+wing,p+d*span+Z*1.4]
                light=[(c*(.69+.091*j+.18*t),flutter) for c,flutter in
                       ((.41,0.),(.81,.32),(1.19,.32),(.92,.32),(1.34,.75))]
                bed.add(2,vertices,[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],tone,light,
                        [(40.5,0.),(40.,.46),(40.5,.46),(41.,.46),(40.5,1.)])


def replace(src,points,loops,starts,size,materials,colors,tiles):
    a=8229
    core=V(points[loops[starts[a]+2]])
    assert (core-V((3350,2760,161))).length<.01
    leaf,stone,spray=[src.materials.find(k) for k in ('Leaf','Limestone','Spray')]
    assert min(leaf,stone,spray)>=0
    assert (tiles[a:10320]==8).all()
    assert (size[a:a+17]==3).all() and (materials[a:a+17]==leaf).all()
    keep=finish_layers(src,points,loops,starts,size,materials,colors,{0:(core,200)})
    assert np.array_equal(np.flatnonzero(~keep),np.arange(a,a+17))
    assert (materials[a+17:a+17+5*28]==stone).all()
    rim=[V(points[loops[starts[i]+1]]) for i in range(a,a+17)]
    bed=Bed(wind=True)
    rng=Random(84921)
    hollow(bed,core,rim,rng)
    for j,i in enumerate(range(10270,10320,2)):
        ids=loops[starts[i]:starts[i]+8]
        assert np.array_equal(ids-ids.min(),[3,4,1,0,4,5,2,1])
        assert (materials[i:i+2]==spray).all() and (size[i:i+2]==4).all()
        bough(bed,points[np.unique(ids)],j,rng)
        keep[i:i+2]=False
    xyz=np.asarray(bed.xyz)
    assert np.isfinite(xyz).all() and xyz[:,0].min()>3100 and xyz[:,0].max()<3610
    assert xyz[:,1].min()>2370 and xyz[:,1].max()<3000
    assert xyz[:,2].min()>130 and xyz[:,2].max()<370
    print("JC_TAIRANG_EXTENT",xyz.min(0),xyz.max(0),flush=True)
    return keep,bed.chunk(pocket=True)
