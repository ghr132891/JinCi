"""Rebuild west-court shrub leaves from the authored fork positions."""
from math import sin,cos,pi
from random import Random

import numpy as np
from mathutils import Vector as V

# Reversed winding of detail_garden._blade after the Blender axis conversion.
PATTERN=(2,1,0,3,2,0,4,1,2,4,2,3)


def grow_blade(bed,vertices,pigment,index):
    root,left,_,right,end=map(V,vertices)
    chord=end-root
    u=(right-left).normalized()
    axis=chord.normalized()
    normal=u.cross(axis).normalized()
    assert normal.z>0 and abs(axis.dot(u))<.002
    r=Random(36711+int(index)).uniform
    half=(right-left).length*r(.38,.58)
    arch=chord.length*r(.058,.182)
    twist=r(-.78,.78)
    roll=r(-.48,.48)-.5*twist
    drift=half*r(-.36,.36)
    sag=half*r(.16,.45)
    # The same plant carries long drooping leaves and smaller upright shoots.
    rows=[(.23,.69),(.53,1.),(.81,.62)] if chord.length>=15 else [(.32,.89),(.69,.78)]
    pts=[root]
    uv=[(40.5,0.)]
    colors=[(.52,.0)]
    faces=[]
    for t,w in rows:
        theta=roll+twist*t
        side=u*cos(theta)+normal*sin(theta)
        crest=normal*cos(theta)-u*sin(theta)
        center=root+chord*t+normal*(arch*sin(t*pi))+u*(drift*sin(t*pi))
        k=len(pts)
        for sign in (-1,0,1):
            pts.append(center+side*(sign*half*w*r(.93,1.08))-crest*(abs(sign)*sag*w))
            uv.append((40.5+.5*sign*w,t))
            colors.append((.66+.48*t+(.11 if not sign else 0),t*t))
        if k==1:
            faces.extend([(0,2,1),(0,3,2)])
        else:
            faces.extend([(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)])
    tip=len(pts)
    faces.extend([(tip-3,tip-2,tip),(tip-2,tip-1,tip)])
    pts.append(end)
    uv.append((40.5,1.))
    colors.append((1.24,1.))
    assert pts[0]==root and pts[-1]==end and colors[0][1]==0
    for face in faces:
        for j,a in enumerate(face):
            b,c=face[(j+1)%len(face)],face[(j+2)%len(face)]
            assert (pts[b]-pts[a]).cross(pts[c]-pts[a]).dot(normal)>0,(index,face,a,roll,twist)
    bed.add(2,pts,faces,pigment,colors,uv)


def reshape(beds,src,points,loops,starts,size,materials,colors,tiles,keep,*,south=False):
    leaf=src.materials.find('Leaf')
    counts={5:0} if south else [0,0,0]
    # Blender +Y is the south walk in UE. Preserve the outer trees
    # in the same tile, including their original wind and twig roots.
    selected=((tiles==5)&(points[loops[starts],1]<5000)) if south else tiles<3
    for i in np.flatnonzero(selected&(materials==leaf)&(size==3)):
        if not keep[i]: continue
        a=starts[i]
        ids=loops[a:a+12]
        first=ids.min()
        if tuple(ids-first)!=PATTERN: continue
        tile=int(tiles[i])
        assert np.all(size[i:i+4]==3) and np.all(materials[i:i+4]==leaf)
        assert np.all(tiles[i:i+4]==tile) and np.all(keep[i:i+4])
        grow_blade(beds[tile],points[first:first+5],colors[a:a+12,:3].mean(axis=0),i)
        keep[i:i+4]=False
        counts[tile]+=1
    assert counts==({5:1080} if south else [2880,1440,1800]),counts
    print('JC_XIYE_BLADES',counts,flush=True)
