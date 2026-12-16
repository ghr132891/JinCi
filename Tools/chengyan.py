"""Additional framing for SM_North_Gallery in JinCi_Detail.blend, in cm."""
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path
from random import Random
import json

import bpy
from mathutils import Vector as V
import numpy as np

out=Path(__file__).resolve().parents[1]/'Saved/Chengyan/mesh'
out.mkdir(parents=True,exist_ok=True)
old=bpy.data.objects['SM_North_Gallery']
assert tuple(old.location)==(0.,-5170.,150.)
assert np.allclose(np.max(np.array(old.bound_box),axis=0),(5470.,372.,868.5),atol=.05)
rng=Random(9137)
verts,faces,colors,uv=[],[],[],[]
red,rust,cedar,ink,jade,lapis,gold='9E4932 B76640 6B3926 412B25 397167 355868 D89949'.split()


@lru_cache(None)
def pigment(hexcode):
    return tuple((int(hexcode[i:i+2],16)/255.)**2.2 for i in (0,2,4))


def timber(a,b,w,h,colour,bevel=0.,rounds=0):
    axis=V(b)-V(a)
    length=axis.length
    assert length>0 and min(w,h)>0
    axis.normalize()
    u=V((0,0,1)).cross(axis) if abs(axis.z)<.95 else V((0,1,0)).cross(axis)
    u.normalize()
    v=axis.cross(u)
    x,y=w*.5,h*.5
    if rounds:
        ring=[(x*cos(i*2*pi/rounds),y*sin(i*2*pi/rounds)) for i in range(rounds)]
    elif bevel:
        e=min(bevel,.28*x,.28*y)
        ring=[(-x,-y+e),(-x+e,-y),(x-e,-y),(x,-y+e),(x,y-e),(x-e,y),(-x+e,y),(-x,y-e)]
    else:
        ring=[(-x,-y),(x,-y),(x,y),(-x,y)]
    n=len(ring)
    start=len(verts)
    offset=rng.random()
    var=rng.uniform(.89,1.08)
    for p in (a,b):
        verts.extend(V(p)+u*s+v*t for s,t in ring)
    def face(indices,coords,gain):
        faces.append(tuple(start+i for i in indices))
        # M_Timber follows V along each piece. Wrap U around the section
        # so that the grain continues across bevels and purlin facets.
        uv.extend((offset+t/187.,-s/238.) for s,t in coords)
        colors.extend([tuple(min(1.,q*gain*var) for q in pigment(colour))+(1.,)]*len(indices))
    face(list(reversed(range(n))),reversed(ring),.68)
    face(list(range(n,2*n)),ring,.68)
    arc=0.
    for i in range(n):
        j=(i+1)%n
        ds,dt=V(ring[j])-V(ring[i])
        span=(ds*ds+dt*dt)**.5
        face([i,j,j+n,i+n],[(0,arc),(0,arc+span),(length,arc+span),(length,arc)],.90-.10*ds/span)
        arc+=span


def rail(x,y,z,span,depth,height,colour,e=0.):
    timber((x-span/2,y,z),(x+span/2,y,z),depth,height,colour,e)


# The source has fifteen column pairs at 700 cm intervals. Its existing
# tie tops out at 585 and the small corbel shoulder reaches 621.55.
stations=range(-4900,4901,700)
for x in stations:
    timber((x,-285,633),(x,285,633),33,25,red,1.4)
    timber((x,0,645),(x,0,772),26,26,red,1.5)
    for s in (-1,1):
        timber((x,0,702),(x,163*s,644),19,20,cedar)
        timber((x,116*s,643),(x,116*s,726),24,26,jade)
        rail(x,s*116,723,83,30,15,rust)
        rail(x,s*210,602,44,42,38,red,1.5)
        rail(x,s*270,646,89,54,8,gold)
for s in (-1,1):
    # Recessed infill above the existing tie, outside the walkable volume.
    rail(0,s*198,611,9920,13,55,ink)
    rail(0,s*213,588,9950,34,8,rust)
    rail(0,s*212,638,10060,40,17,red,1.25)
    rail(0,s*270,639,10530,36,31,red,1.4)
    rail(0,s*288,648,10530,4,4,gold)
    timber((-5300,s*269,676),(5300,s*269,676),45,45,cedar,rounds=12)
    timber((-5280,s*116,743),(5280,s*116,743),34,34,ink,rounds=10)
    rail(0,s*350,673,10700,13,21,rust,1.1)
    # Intermediate bracket sets carry the projecting purlin between posts.
    for x in range(-4550,4551,700):
        rail(x,s*216,597,52,54,27,cedar,1.5)
        rail(x,s*231,610,147,24,13,jade)
        for handed in (-1,1):
            rail(x+handed*60,s*230,623,24,26,16,gold,1.3)
            timber((x+handed*15,s*239,601),(x+handed*88,s*239,627),13,11,lapis)
        timber((x,s*189,612),(x,s*310,623),21,19,rust,1.1)
        rail(x,s*265,624,84,32,9,jade)
    # Rafters follow the original tile bed. Their tips enter the fascia.
    for k in range(-85,86):
        x=k*62.
        timber((x,0,805),(x,s*354,673),12,22,cedar if k%4 else rust)
    # Bargeboards close each end of the gable, with a recessed triangular panel.
    for side in (-1,1):
        x=side*5020.
        timber((x,0,794),(x,s*342,667),23,26,rust,1.3)
        for i in range(9):
            d=18.+36.*i
            timber((x,s*d,646),(x,s*d,796.-.37*d),22,36,cedar)
        timber((x,0,643),(x,s*342,643),38,20,red,1.3)
timber((-5320,0,784),(5320,0,784),36,36,cedar,rounds=12)
# Caps and UVs use the original gallery's Blender-space handedness.
name='SM_Chengyan'
mesh=bpy.data.meshes.new(name)
mesh.from_pydata(verts,[],faces)
mesh.update()
assert not mesh.validate(verbose=True)
mesh.materials.append(old.data.materials['Timber'])
mesh.uv_layers.new(name='Surface').data.foreach_set('uv',np.array(uv,np.float32).ravel())
mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER').data.foreach_set(
    'color',np.array(colors,np.float32).ravel())
mesh.calc_loop_triangles()
obj=bpy.data.objects.new(name,mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
xyz=np.array(verts)*[1,-1,1]
spec=dict(triangles=len(mesh.loop_triangles),slots=['Timber'],bounds=[xyz.min(axis=0).tolist(),xyz.max(axis=0).tolist()])
assert max(abs(xyz[:,0]))<=5470 and max(abs(xyz[:,1]))<372
assert xyz[:,2].min()>575 and xyz[:,2].max()<825
assert spec['triangles']<20000
assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
    object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
    mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
(out/'parts.json').write_text(json.dumps({name:spec}))
print('JC_CHENGYAN_EXPORT',spec)
