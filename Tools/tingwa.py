"""Build one stone-set ceramic listening tile and an original ceramic tap."""
from pathlib import Path
from math import cos, sin, pi, exp
import array
import json
import random
import sys
import wave

import bpy
import numpy as np

aged='--tongqin' in sys.argv
out=Path(__file__).resolve().parents[1]/'Saved'/('Tongqin' if aged else 'Tingwa')/'mesh'
out.mkdir(exist_ok=True,parents=True)
bpy.context.scene.unit_settings.scale_length=.01  # one Blender unit per centimetre
verts,faces,tints,indices,uv=[],[],[],[],[]
slots=['Tongqin'] if aged else ['Limestone','Glaze','Gilt']
rng=random.Random(625)
tau=2*pi


def face(ids,material,c,gain):
    faces.append(ids)
    indices.append(0 if aged else material)
    # Alpha separates the three finishes and carries a local exposure mask within each band.
    mask=.39*material+.20*min(1.,max(0.,(gain-.33)/.79)) if aged else 1.
    for k in ids:
        x,y,z=verts[k]
        uv.append(((x+.41*z)/117.,(y+.25*z)/117.))
        tints.append(tuple(min(1.,(v/255.)**2.2*gain) for v in c)+(mask,))


def tiers(outline,rings,material,col,cap=True,origin=(0.,0.)):
    n=len(outline)
    first=len(verts)
    for j,(scale,z,gain) in enumerate(rings):
        start=len(verts)
        verts.extend((origin[0]+x*scale,origin[1]+y*scale,z) for x,y in outline)
        if not j:
            continue
        for i in range(n):
            a,b=start+i,start+(i+1)%n
            face((a-n,b-n,b,a),material,col,gain*rng.uniform(.91,1.05))
    if cap:
        # A centre fan also handles the eight lobes of the glaze medallion.
        centre=len(verts)
        verts.append((*origin,rings[-1][1]))
        for i in range(n):
            face((start+i,start+(i+1)%n,centre),material,col,rings[-1][2])
    assert len(verts)>first


def rim(x,y,c):
    return [(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c),(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c)]


def circle(radius,n,flute=0.):
    return [(radius*cos(a)*(1.+flute*cos(8*a)),radius*sin(a)*(1.+flute*cos(8*a)))
            for a in (tau*i/n for i in range(n))]


stone=(119,119,112)
bronze=(175,134,71)
jade=(57,115,108)
tiers(rim(34.4,47.8,2.65),[(1.,-.7,.22),(1.,1.8,.39),(.971,2.45,.95),(.943,2.53,.88)],0,stone)
tiers(rim(30.3,43.7,3.8),[(1.,2.51,.26),(.98,2.72,.54),(.934,2.85,1.05),(.89,2.86,.69),
      (.86,2.74,.35)],1,(64,81,86))
tiers(rim(26.1,37.95,4.),[(1.,2.78,.4),(.974,2.97,1.),(.95,2.78,.61)],2,bronze,False)
tiers(circle(21.9,64,.09),[(1.,2.72,.35),(.97,3.04,.7),(.91,3.32,1.24),(.86,3.08,.71),
      (.62,3.36,.89),(.35,3.54,.82)],1,jade)
tiers(circle(16.8,48),[(1.,3.16,.6),(.961,3.58,1.14),(.92,3.19,.54)],2,bronze,False)
for i in range(8):
    a=tau*i/8
    d=(cos(a),sin(a))
    petal=[]
    for j in range(12):
        q=tau*j/12
        u=5.5*cos(q)
        v=2.94*sin(q)*(1.-.32*cos(q))
        petal.append((d[0]*u-d[1]*v,d[1]*u+d[0]*v))
    tiers(petal,[(1.,3.22,.44),(.83,3.72,1.),(.47,3.89,.91)],2,bronze,True,(d[0]*10,d[1]*10))
tiers(circle(4.75,24),[(1.,3.52,.54),(.9,3.98,.83),(.75,4.08,1.28)],2,bronze)
tiers(circle(2.81,16),[(1.,4.04,.58),(.81,4.41,1.04)],1,(95,153,138))
for s in (-1,1):
    for k in (-1,0,1):
        tiers(rim(9.-abs(k)*2.3,.52,.41),[(1.,2.68,.41),(.89,3.04,1.04)],2,bronze,
              True,(0.,s*(30.5+k*3.)))
    for t in (-1,1):
        tiers(circle(2.27,12),[(1.,2.68,.38),(.82,3.27,1.),(.58,3.36,.87)],2,bronze,
              True,(20.2*t,31.2*s))

name='SM_Tongqin' if aged else 'SM_Tingwa'
mesh=bpy.data.meshes.new(name)
mesh.from_pydata(verts,[],faces)
mesh.update()
assert not mesh.validate(verbose=True)
for slot in slots:
    mesh.materials.append(bpy.data.materials.get(slot) or bpy.data.materials.new(slot))
mesh.polygons.foreach_set('material_index',indices)
mesh.uv_layers.new(name='Surface').data.foreach_set('uv',np.array(uv,np.float32).ravel())
mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER').data.foreach_set(
    'color',np.array(tints,np.float32).ravel())
mesh.calc_loop_triangles()
obj=bpy.data.objects.new(name,mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
xyz=np.array(verts)*[1,-1,1]
spec=dict(triangles=len(mesh.loop_triangles),slots=slots,bounds=[xyz.min(axis=0).tolist(),xyz.max(axis=0).tolist()])
assert spec['triangles']<2400
assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
    object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
    mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
(out/'parts.json').write_text(json.dumps({name:spec}))
print('JC_TONGQIN_EXPORT' if aged else 'JC_TINGWA_EXPORT',spec)

if not aged:
    # Short contact noise and inharmonic modes of a fired tile, 48 kHz mono.
    samples=[]
    noise=random.Random(731)
    for i in range(21600):
        t=i/48000.
        signal=sum(gain*sin(tau*hz*t)*exp(-decay*t) for hz,gain,decay in
                   [(167,.43,46),(489,.69,15),(806,.34,24),(1384,.21,35),(2431,.13,62)])
        samples.append((signal+.56*noise.uniform(-1.,1.)*exp(-210*t))*
                       (1.-exp(-2100*t))*min(1.,(.45-t)*52.))
    scale=25200./max(map(abs,samples))
    with wave.open(str(out/'S_Tingwa.wav'),'wb') as stream:
        stream.setparams((1,2,48000,len(samples),'NONE','not compressed'))
        stream.writeframes(array.array('h',(round(x*scale) for x in samples)).tobytes())
