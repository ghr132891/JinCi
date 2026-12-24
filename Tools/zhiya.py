"""Rebuild the western shrubs along the existing stems and floral endpoints."""
from math import sin,cos,pi,tau
from random import Random

import numpy as np
from mathutils import Vector as V

from xiye import PATTERN,grow_blade

UP=V((0,0,1))


def sweep(bed,path,radii,sides,dye,rng):
    """Carry the section frame around bends and vary bark grain along the stem."""
    vertices,light,faces,uv=[],[],[],[]
    ref=V((1,0,0))
    grain=[rng.uniform(.77,1.29) for _ in range(sides)]
    arc=0.
    for k,(p,r) in enumerate(zip(path,radii,strict=True)):
        axis=(path[min(k+1,len(path)-1)]-path[max(k-1,0)]).normalized()
        if k: arc+=(p-path[k-1]).length
        v=axis.cross(ref).normalized()
        ref=v.cross(axis).normalized()
        assert ref.length>.999
        for j in range(sides):
            angle=tau*j/sides
            offset=(ref*cos(angle)+v*sin(angle))*r
            vertices.append(p+offset)
            uv.append((.06*j,.011*arc))
            light.append((grain[j]*(.72+.61*k/(len(path)-1)),1.))
            if k:
                a=(k-1)*sides+j
                b=(k-1)*sides+(j+1)%sides
                face=(a,b,b+sides,a+sides)
                faces.append(face)
    for i,f in enumerate(faces):
        a,b,c,d=(vertices[j] for j in f)
        outward=a+b-2*path[i//sides]
        assert (b-a).cross(c-a).dot(outward)>0
        assert (c-a).cross(d-a).dot(outward)>0
    faces.extend((tuple(reversed(range(sides))),tuple(range(len(vertices)-sides,len(vertices)))))
    bed.add(1,vertices,faces,dye,light,uv)


def flush(bed,base,tip,scale,seed,pigment):
    """Alternate young shoots along the last internode, gradually more upright."""
    rng=Random(41315+int(seed))
    angle=rng.uniform(0,tau)
    for k,t in enumerate((rng.uniform(.25,.46),rng.uniform(.61,.82),1.)):
        angle+=rng.uniform(2.17,2.64)
        root=base.lerp(tip,t)
        d=V((cos(angle),sin(angle),0))
        chord=(d*(1.32-.47*k)+UP*(rng.uniform(.05,.46)+.50*k)).normalized()
        length=min(14.4,rng.uniform(10.3,14.6)*scale*(1.-.13*k))
        end=root+chord*length
        width=d.cross(UP)*length*rng.uniform(.174,.221)
        mid=root.lerp(end,.5)
        dye=pigment*np.array((1.31,1.13,.88))*rng.uniform(.91,1.15)
        grow_blade(bed,(root,mid-width,mid,mid+width,end),dye,1000000+seed*3+k)


def bend(beds,leaves,src,points,loops,starts,size,materials,colors,tiles,keep,*,south=False):
    """Match full groups of five twigs, each carrying six attached blades."""
    bark,leaf=[src.materials.find(k) for k in ('Bark','Leaf')]
    twigs=[]
    # Blender +Y is the south walk in UE. Preserve the outer trees
    # in the same tile, including their original wind and twig roots.
    selected=((tiles==5)&(points[loops[starts],1]<5000)) if south else tiles<3
    for i in np.flatnonzero(selected&(materials==bark)&(size==3)):
        if tuple(size[i:i+5])!=(3,3,4,4,4): continue
        a=starts[i+5]
        ids=loops[a:a+12]
        if materials[i+5]==leaf and tuple(ids-ids.min())==PATTERN:
            twigs.append(i)
    assert len(twigs)==(180 if south else 1020)
    count={5:0} if south else [0]*3
    def tube(i,n,rings):
        assert tuple(size[i:i+2])==(n,n) and np.all(size[i+2:i+2+(rings-1)*n]==4)
        faces=slice(i,i+2+(rings-1)*n)
        assert np.all(keep[faces]) and np.all(materials[faces]==bark) and np.all(tiles[faces]==tile)
        keep[faces]=False
        start=loops[starts[i]]
        pts=points[start:start+rings*n].reshape(rings,n,3)
        centers=pts.mean(axis=1,dtype=np.float64)
        radii=np.linalg.norm(pts[:,0]-centers,axis=1)
        dye=colors[starts[i]:starts[faces.stop],:3].mean(axis=0)
        return list(map(V,centers)),radii,dye

    for group in range(0,len(twigs),5):
        first=twigs[group]-12
        tile=int(tiles[first])
        count[tile]+=1
        rng=Random(int(first)+23073)
        (foot,mid,top),(r0,r1,r2),dye=tube(first,5,3)
        side=UP.cross(top-foot).normalized()
        bow=rng.uniform(-.15,.15)*(mid-foot).length
        axis=top-mid
        lean=side*rng.uniform(-.102,.102)*axis.length
        path=[foot-UP*4,foot.lerp(mid,.33)+side*bow*.77,foot.lerp(mid,.68)+side*bow,mid]
        path.extend(mid+axis*(i/5)+lean*sin(pi*i/5) for i in range(1,5))
        path.append(top)
        radii=[r0,r0*.77,r1*1.07,r1*1.12]+[r1+(r2-r1)*i/5 for i in range(1,6)]
        radii[-1]*=.38
        sweep(beds[tile],path,radii,6,dye,rng)
        blade=starts[twigs[group+4]+5+4*5]
        flush(leaves[tile],path[-2],top,r0/2.8,first,colors[blade:blade+12,:3].mean(axis=0))
        for j,i in enumerate(twigs[group:group+5]):
            (root,tip),(thick,thin),dye=tube(i,3,2)
            assert (root-mid.lerp(top,j/5)).length<.004
            base=path[j+3]
            chord=tip-base
            lateral=UP.cross(chord).normalized()*rng.choice((-1,1))
            curve=chord.length*rng.uniform(.068,.148)
            sag=chord.length*rng.uniform(.065,.159)
            twig=[base]
            radii=[thick*1.19]
            for k in range(1,7):
                t=(k+rng.uniform(-.23,.23))/6 if k<6 else 1.
                node=base+chord*t+(lateral*curve-UP*sag)*sin(pi*t)
                node+=lateral*(.017*chord.length*sin(3*pi*t))
                if k==6: node=tip  # Keep flowers on the end of the twig.
                twig.append(node)
                radii.append((thick+(thin-thick)*t)*rng.uniform(.94,1.06))
                f=i+5+4*(k-1)
                ids=loops[starts[f]:starts[f]+12]
                a=ids.min()
                assert tuple(ids-a)==PATTERN and np.all(materials[f:f+4]==leaf)
                assert np.all(tiles[f:f+4]==tile) and np.all(keep[f:f+4])
                old=V(points[a])
                assert (old-root.lerp(tip,k/6)).length<.004
                points[a:a+5]+=np.array(node-old,dtype=np.float32)
                assert (V(points[a])-node).length<.001
            sweep(beds[tile],twig,radii,4,dye,rng)
    assert count==({5:36} if south else [96,48,60]),count
    print('JC_ZHIYA stems',count,'twigs',len(twigs),'nodes',len(twigs)*6,flush=True)
