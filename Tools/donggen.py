"""Register the planting on the actual shifted Taibai trunk in the north-east court."""
from math import cos,sin,tau
from random import Random

from mathutils import Vector as V
import numpy as np

import grove_source as grove
from genpan import Bed,finish_layers
from qiangyin import colony
from tairang import hollow


def rings():
    found=[]
    for part,polys,_ in grove.groups['Court_2_1']:
        points=grove.points[part.start:part.start+18].reshape(2,9,3)
        offset=grove.terrace_offset(points[0].mean(0))
        if offset is not None:
            found.append((points+offset,polys.start,part.start,offset))
    (stem,first,start,shift),=found
    lo,hi=stem.mean(1)
    assert np.linalg.norm(lo-(4217.8,-3717.1,148.))<.1
    assert hi[2]>350 and hi[1]>lo[1]
    # The trunk side quads use two different projections. Derive the
    # projection and tint from each original face, including UV seams.
    sides=[]
    for i in range(9):
        f=first+2+i
        ix=slice(grove.starts[f],grove.starts[f+1])
        vertices=grove.loops[ix]
        assert list(vertices-start)==[9+i,9+(i+1)%9,(i+1)%9,i]
        points=grove.points[vertices]
        uv=grove.uv[ix]
        coord=0 if np.allclose(uv[:,0],points[:,0]/187) else 1
        assert np.allclose(uv[:,0],points[:,coord]*(1 if coord==0 else -1)/187)
        assert np.allclose(uv[:,1],points[:,2]/238)
        sides.append((coord,shift,grove.colors[ix].mean(0)))
    return stem,sides


def collar(bed,stem,sides):
    # Use the inclined stem axis, not a vertical cylinder. The final ring
    # retracts into the bark. The foot disappears under the paving.
    lo,hi=stem
    axis=stem.mean(1)
    rng=Random(28477)
    verts,tones,faces=[],[],[]
    samples=45
    levels=((144.,1.59),(156.,1.46),(176.,1.27),(202.,1.09),
            (235.,1.026),(268.,1.006),(292.,.993),(315.,.95))
    for j,(height,gain) in enumerate(levels):
        for i in range(samples+1):
            k=i%samples
            t=k%5/5
            a,b=k//5,(k//5+1)%9
            p=lo[a]*(1.-t)+lo[b]*t
            q=hi[a]*(1.-t)+hi[b]*t
            u=tau*k/samples
            z=height+min(j,3)*(3*sin(4*u)+1.7*sin(7*u+.4))
            centre=axis[0]+(axis[1]-axis[0])*((z-axis[0,2])/(axis[1,2]-axis[0,2]))
            surface=p+(q-p)*((z-p[2])/(q[2]-p[2]))
            rib=.65*cos(9*u+.19*j)+.35*sin(5*u-.31*j)
            radius=gain+rib*.18*(1-j/7)**2.6
            verts.append(V(centre+(surface-centre)*radius))
            blend=max(0.,1.-j/4.)
            gain0=(.86+.22*rib+rng.uniform(-.055,.055))*min(1.,.44+j*.18)
            tones.append((1.+blend*(gain0-1.),1.-.41*blend))
            n=len(verts)-1
            if j and i: faces.append((n-samples-2,n-1,n,n-samples-1))
    start=len(bed.xyz)
    bed.xyz.extend(verts)
    for k,face in enumerate(faces):
        coord,shift,original=sides[(k%samples)//5]
        bed.faces.append(tuple(start+i for i in face))
        bed.slots.append(1)
        for i in face:
            v=verts[i]
            u=(v[coord]-shift[coord])*(1 if coord==0 else -1)
            bed.uv.append((u/187,v.z/238))
            light,ao=tones[i]
            bed.colors.append((*[float(c)*light for c in original[:3]],float(original[3])*ao))


def replace(src,points,loops,starts,size,materials,colors,tiles):
    # The little flower pocket in front of the root was a separate flat fan.
    # Preserve its stone islands, blossoms and foliage, including their wind UVs.
    first=19101
    core=V(points[loops[starts[first]+2]])
    assert (core-V((3920,-3790,161))).length<.01
    keep=finish_layers(src,points,loops,starts,size,materials,colors,{0:(core,150)})
    assert np.array_equal(np.flatnonzero(~keep),np.arange(first,first+17))
    assert (tiles[~keep]==6).all()
    rim=[V(points[loops[starts[i]+1]]) for i in range(first,first+17)]
    bed=Bed(wind=True)
    hollow(bed,core,rim,Random(24318))
    stem,sides=rings()
    base=V(stem[0].mean(0))
    radius=float(np.linalg.norm(stem[0,0]-np.asarray(base)))
    base.z=150.
    bed.grow(47,base,radius,fine=True,sparse=True)
    collar(bed,stem,sides)
    colony(bed,47,base,radius,pockets={47:((2.54,.41,51),(.88,.28,39))})
    xyz=np.asarray(bed.xyz)
    assert np.isfinite(xyz).all() and (xyz[:,0]>3620).all() and (xyz[:,0]<4520).all()
    assert xyz[:,1].min()>-4140 and xyz[:,1].max()< -3420
    assert 110<xyz[:,2].min() and xyz[:,2].max()<340
    print('JC_DONGGEN_ROOT',list(base),radius,xyz.min(0),xyz.max(0),flush=True)
    return keep,bed.chunk(pocket=True)
