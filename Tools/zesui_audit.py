"""Compare the artist masters without touching the UE meshes or original files."""
import bpy
from collections import Counter
from math import hypot
from pathlib import Path

art=Path(__file__).resolve().parents[1]/'Art'


def read(edition):
    keys=[f'SM_{edition}{i}' for i in range(4)]
    with bpy.data.libraries.load(str(art/f'JinCi_{edition}.blend'),link=False) as (src,dst):
        assert set(keys)<=set(src.objects)
        dst.objects=keys
    return dst.objects


def inspect(obj):
    mesh=obj.data
    assert obj.matrix_world.is_identity
    sites=[(v.co.x,-v.co.y,v.co.z) for v in mesh.vertices]
    uv=mesh.uv_layers['Cloth'].data
    stones,reeds=Counter(),Counter()
    starts=set()
    spread=[]
    for face in mesh.polygons:
        points=tuple(sites[k] for k in face.vertices)
        if face.material_index==0:
            stones[points]+=1
            continue
        u=[uv[i].uv.x for i in face.loop_indices]
        if max(u)<1.1:
            reeds[points]+=1
            continue
        assert (1.99<=min(u)<=max(u)<=3.01 or 4.4<=min(u)<=max(u)<=4.6 or
                5.04<=min(u)<=max(u)<=5.96)
        for i,p in zip(face.loop_indices,points):
            if min(u)<3.1 and uv[i].uv.y<.001:
                assert p[2]<-700
                starts.add(p)
            spread.append(p)
    return stones,reeds,starts,spread


additional=0
for i,(before,after) in enumerate(zip(read('Tingpu'),read('Zesui'))):
    a,b,_,_=inspect(before)
    c,d,roots,plants=inspect(after)
    # Basal sheaths and shoots share the original reed UV band. Check
    # multiplicities for every old polygon, then audit the surplus separately.
    assert a and b and a==c and not (b-d),('stone or reed drift',i)
    assert roots and plants
    fresh=d-b
    additional+=sum(fresh.values())
    plants.extend(p for face in fresh for p in face)
    desk=min(hypot(x-1720,y+1900) for x,y,z in plants)
    stair=min(abs(abs(x)-1450) for x,y,z in plants)
    assert desk>140 and stair>235,(i,desk,stair)
    print(f'JC_ZESUI_AUDIT part={i} stone={sum(a.values())} reed={sum(b.values())} '
          f'root_vertices={len(roots)} desk={desk:.2f} stair={stair:.2f}')
assert additional==(168+47*4)*10,additional
