"""Rebuild the FigJam 25 suspension and the editable rest assembly.

Blender -b --factory-startup --python-exit-code 1 -P Tools/muling.py -- --preview
Append --publish only to write a new artist file.
"""
from pathlib import Path
import sys, re, json
from math import cos, sin, pi, tau, radians
from random import Random
import bpy as b
from mathutils import Vector as V, Matrix
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (scene, slots, colour, value, joint, parts, add, loom, tube,
                            braid, ell, circ, export_meshes)
import muling_body, muling_mask, muling_limb

out=root/'Saved/Loom'
out.mkdir(exist_ok=True,parents=True)
dest=root/'Art/JinCi_Muling.blend'
if '--publish' in sys.argv:
    assert not dest.exists(),'Preserve existing artist edits. Choose a fresh target.'
slots['Carving']=slots['Silk'].copy()
slots['Carving'].name='Carving'
for name,rough in [('Bronze',.40),('Lacquer',.52),('Carving',.61)]:
    slots[name].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=rough

muling_body.build()
muling_mask.build()
muling_limb.build()
# Mirror just the geometry, keeping both instance batches right handed.
_,_,verts,faces,paint=parts['MulingHand']
joint('MulingLeft',(0,0,0))
add([(x,-y,z) for x,y,z in verts],[f[::-1] for f in faces],(0,0,0),'Carving')
parts['MulingLeft'][4][:]=paint

def votive():
    joint('MulingVotive',(0,0,0))
    metal='Bronze'
    flax,hem,rust,brass,old,ink,flame,patina=map(colour,
        'C4A479 866144 6D4630 C49B56 4A3725 392520 872D20 406052'.split())
    cord=[(0,0,0),(0,0,-12),(0,0,-24)]
    tube(cord,1.17,rust,'Carving',7)
    circ(0,0,-8,4,6,1.1,brass,n=12)
    tube([(0,-17,-24),(0,17,-24)],1.19,old,metal,10)
    for side in (-1,1):
        tube([(0,side*16,-24),(0,side*19,-24)],1.61,brass,metal,8)
        tube([(0,0,-14),(0,side*14,-24)],.58,rust,'Carving',6)
    # Split the lower edge into unequal tails and nick the selvage.
    rand=Random(1293)
    cuts=[rand.uniform(0,4)+(13 if i in (2,17) else 29 if 8<=i<=10 else 0) for i in range(21)]
    def at(u,v,d=0):
        c=cuts[round(u*20)]*max(0.,(v-.71)/.29)**2
        y=(u-.5)*(31+2*sin(7*v))+(4*v*v)
        x=2.1*sin(9*u+4*v)*v+5*sin(6*v)*v+7*v*v
        return (x+d,y,-24-107*v+c)
    knots=[at(i/20,j/26) for j in range(27) for i in range(21)]
    fs=[]; colors=[]
    for j in range(26):
        for i in range(20):
            a=j*21+i
            if (i,j) in [(3,22),(16,19),(10,14),(1,23),(0,21),(13,23)]: continue
            fs.append((a,a+21,a+22,a+1))
            c=hem if i in (1,18) or j in (1,3) else flax
            colors.append(value(c,(1.-.24*j/26)*rand.uniform(.78,1.05)))
    add(knots,fs,lambda i:colors[i],'Silk')
    # A faded droplet, meanders and three ripples, repeated on both faces.
    def trace(uv,r=.67,c=ink):
        for side in (-1,1):
            tube([at(u,v,.20*side) for u,v in uv],r,c,'Silk',5)
    trace([(.5,.106),(.31,.211),(.36,.258),(.5,.273),(.67,.247),(.69,.215),(.5,.106)],1.13,flame)
    for j in range(3):
        trace([(.20+.05*i,.315+.049*j+.014*cos(i*1.1)) for i in range(13)],.83)
    for a in (-1,1):
        trace([(.5,.495),(.5+.28*a,.495),(.5+.28*a,.624),(.5+.09*a,.624),(.5+.09*a,.548),(.5+.173*a,.548)],.89)
    trace([(.5,.445),(.5,.67),(.34,.71),(.64,.737)],.93,flame)
    # Flared cast bell and hanging clapper on a shorter cord.
    tube([(0,0,-4),(-4,-24,-23),(-6,-25,-58)],.83,old,'Carving',6)
    circ(-6,-25,-60,2.56,4,.8,brass,n=12)
    loom([(z,r,r,-6,-25) for z,r in [(-86,8.8),(-84,9.3),(-81,7.5),(-78,6.45),
        (-69,6.28),(-66,5.6),(-63,3.45),(-62,2)]],patina,metal,16,.026)
    for z,r in [(-85,9.22),(-81,7.64),(-68,6.32),(-65,5.34)]:
        braid(-6,-25,z,r,r,.71,brass,metal,n=16)
    tube([(-6,-25,-85),(-6,-25,-96)],.79,old,metal,7)
    ell((-6,-25,-94),(2.27,2.27,3),brass,metal,9,5)
votive()

manifest,obj=export_meshes('SM_',out)
assert len(manifest)==7
for n,spec in manifest.items():
    assert spec['origin']==(0,0,0) and set(spec['slots'])<=set(slots)
    print('JC_LOOM_SOURCE',n,spec['triangles'],spec['slots'],spec['bounds'],flush=True)

# Assemble the artist scene from the very same segment definitions used at runtime.
text=(root/'Source/JinCi/MulingPose.h').read_text()
arms=json.loads(text.split('constexpr Arm Arms[]=')[1].split(';')[0].strip().replace('{','[').replace('}',']'))
assert len(arms)==6
used=set()
def place(name,p,z,x=(1,0,0),scale=(1,1,1)):
    o=obj[name]
    if name in used:
        o=o.copy()
        scene.collection.objects.link(o)
    used.add(name)
    def mirror(a):
        return V((a[0],-a[1],a[2]))
    up=mirror(z).normalized()
    across=up.cross(mirror(x)).normalized()
    forward=across.cross(up)
    o.location=mirror(p)
    o.rotation_euler=Matrix([forward,across,up]).transposed().to_euler()
    o.scale=scale
    return o

obj['MulingMask'].location=(114,0,175)
obj['MulingMask'].rotation_euler.y=radians(12)
obj['MulingWeight'].location=(-57,0,576)
for s in (-1,1):
    for i,row in enumerate(arms):
        p,a,w,d=[V((x,s*y,z)) for x,y,z in row]
        k=(1.05,1.,1.09,1.,.86,.89)[i]
        for start,end in [(p,a),(a,w)]:
            place('MulingLink',start,end-start,scale=(k,k,(end-start).length/100))
        place('MulingHand' if s>0 else 'MulingLeft',w,d,scale=(k,k,k))
        if i in (1,3,5):
            v=.75 if i!=3 else 1.06
            place('MulingVotive',a,(0,0,1),scale=(v,v,v))
scene.world=b.data.worlds.new('Gallery')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.029,.032,.043,1)
for pt,energy,rgb in [((231,140,246),4.8,(1,.84,.62)),((110,-179,-36),2.37,(.52,.76,1)),((-115,-80,214),3.88,(1,.69,.38))]:
    b.ops.object.light_add(type='SUN',location=pt)
    light=b.context.object
    light.rotation_euler=(-V(pt)).to_track_quat('-Z','Y').to_euler()
    light.data.energy=energy
    light.data.color=rgb
    light.data.angle=radians(16)
b.ops.object.camera_add(location=(1566,275,12))
cam=scene.camera=b.context.object
cam.rotation_euler=(V((0,0,354))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=1140
cam.data.clip_end=8400
scene.render.resolution_x=1080
scene.render.resolution_y=932
scene.cycles.samples=4
scene.cycles.max_bounces=3
scene.render.filepath='//Muling.png'
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=1120
            v.region_3d.view_location=(0,0,332)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if '--preview' in sys.argv:
    scene.render.filepath=str(out/'Muling.png')
    b.ops.render.render(write_still=True)
