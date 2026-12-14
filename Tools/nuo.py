"""Rebuild the FigJam 23/25 suspension and the editable rest assembly.

Blender -b --factory-startup --python-exit-code 1 -P Tools/nuo.py -- --preview
Append --publish only to write a new artist file.
"""
from pathlib import Path
import sys, json
from math import cos, sin, radians
import bpy as b
from mathutils import Vector as V, Matrix
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import colour, scene, slots, joint, parts, add, loom, tube, ell, export_meshes
import muling_body, muling_limb
import theatre_body, nuo_mask, nuo_votive, nuo_limb

out=root/'Saved/Nuo/mesh'
out.mkdir(exist_ok=True,parents=True)
dest=root/'Art/JinCi_Nuo.blend'
if '--publish' in sys.argv:
    assert not dest.exists(),'Preserve existing artist edits. Choose a fresh target.'
slots['Carving']=slots['Silk'].copy()
slots['Carving'].name='Carving'
for name,rough in [('Bronze',.40),('Lacquer',.52),('Carving',.61)]:
    slots[name].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=rough


# Keep the arched back and its pivots, reducing the red cast in the
# chest. Oxidised bronze on the shell separates it from the lacquer beams.
theatre_body.elm, theatre_body.redwood, theatre_body.verdigris, theatre_body.bronze = map(
    colour,'493931 65503B 3B706A 675140'.split())
theatre_body.build()
parts['NuoBody']=parts.pop('TheatreBody')
nuo_mask.build()
nuo_votive.build()
# UE uses the original weight in /Game/Loom. Include it for alignment only.
muling_body.weight()
muling_body.weather('MulingWeight')
nuo_limb.link()
muling_limb.wood, muling_limb.dark, muling_limb.worn, muling_limb.patina = map(
    colour,'A68663 624637 D8B888 497E70'.split())
roots=[]
muling_limb.hand(lambda path,radii:roots.append(path[0]))
parts['NuoHand']=parts.pop('MulingHand')
script=(root/'Source/JinCi/TheatrePose.h').read_text()
def table(name):
    data=script.split(name+'[]=')[1].split(';')[0].strip()
    return json.loads(data.replace('{','[').replace('}',']'))

digits=table('Digits')
hangers=table('NuoHang')
sizes=table('NuoScale')
sockets=table('NuoSocket')
finials=table('NuoFinial')
assert [d[0] for d in digits]==[list(x) for x in roots]
# Mirror just the geometry, keeping both instance batches right handed.
_,_,verts,faces,paint=parts['NuoHand']
joint('NuoLeft',(0,0,0))
add([(x,-y,z) for x,y,z in verts],[f[::-1] for f in faces],(0,0,0),'Carving')
parts['NuoLeft'][4][:]=paint


def phalanx(tip):
    joint('NuoNail' if tip else 'NuoPin',(0,0,0))
    m=muling_limb
    # Fluted elm, peened cross pin and a lacquered ridge. The open end
    # curves toward the beam. All knuckles pivot at their socket centres.
    ell((0,0,0),(1.04,1.05,1.72),m.dark,m.W,8,4)
    tube([(0,-1.19,0),(0,1.19,0)],.65,m.streak(m.brass,7),m.M,7)
    tube([(0,-1.28,0),(0,1.28,0)],.35,m.patina,m.M,6)
    rows=[(0,.79,0),(1.7,.98,0),(4,.79,-.17),(7,.5,.14),(10,.07,1.36)] if tip else [
        (0,.79,0),(2,.94,0),(7.9,.63,-.14),(10,.57,0)]
    loom([(z,w,w,x,0) for z,w,x in rows],m.streak(m.wood,8),m.W,8)
    loom([(1.6,1.,1.),(2.59,.98,.98)],m.streak(m.bronze,8),m.M,8)
    if tip:
        tube([(-.94,0,2.8),(-.99,0,4),(-.35,0,7),(1.36,0,10)],
             [.25,.34,.29,.055],m.worn,m.M,6)
phalanx(False)
phalanx(True)

# Bright lower meniscus and a tapered neck hang from the pierced coins.
# The origin is the very top. During flight the UE transform stretches
# along -Z without pulling the attachment away from the pendant.
joint('NuoDew',(0,0,0))
dew=[(-5.8,.12,'5ECCA6'),(-5.4,1.05,'8FD8A1'),(-4.4,1.42,'46B18B'),
     (-3.4,1.31,'218677'),(-2.15,.8,'309F89'),(0,.16,'4AC389')]
loom([(z,a,a) for z,a,c in dew],lambda i:colour(dew[min(i//8,5)][2]),'Lacquer',8)

manifest,obj=export_meshes('SM_',out,sharp_angle=.94)
assert len(manifest)==10
for n,spec in manifest.items():
    assert spec['origin']==(0,0,0) and set(spec['slots'])<=set(slots)
    print('JC_NUO_SOURCE',n,spec['triangles'],spec['slots'],spec['bounds'],flush=True)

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


manifest.pop('SM_MulingWeight')
(out/'parts.json').write_text(json.dumps(manifest,indent=2))
obj['NuoMask'].location=(112,0,170)
obj['NuoMask'].rotation_euler=(Matrix.Rotation(radians(-10),3,'Z') @
    Matrix.Rotation(radians(19),3,'Y') @ Matrix.Rotation(radians(-13),3,'X')).to_euler()
obj['NuoMask'].scale=(.91,)*3
obj['MulingWeight'].location=(-57,0,576)
for s in (-1,1):
    for i,row in enumerate(arms):
        p,a,w,d=[V((x,s*y,z)) for x,y,z in row]
        k=(1.05,1.,1.09,1.,.86,.89)[i]
        x=V((1,0,0))
        if i==0:
            l1,l2=(a-p).length,(a-w).length
            w=V((-57,s*195,476))
            d=V((0,0,1))
            x=V((0,s,0))
            axis=(w-p).normalized()
            reach=(l1*l1-l2*l2+(w-p).length_squared)/(2*(w-p).length)
            pole=V((-1,0,.25))
            a=p+reach*axis+(l1*l1-reach*reach)**.5*(pole-pole.dot(axis)*axis).normalized()
        for start,end in [(p,a),(a,w)]:
            place('NuoLink',start,end-start,scale=(k,k,(end-start).length/100))
        place('NuoHand' if s>0 else 'NuoLeft',w,d,x,scale=(k,k,k))
        z=d.normalized()
        y=z.cross(x).normalized()
        x=y.cross(z)
        def world(v):
            return k*(v[0]*x+v[1]*y+v[2]*z)
        for j,(pos,lens,spread,radius) in enumerate(digits):
            q=w+world((pos[0],pos[1]*s,pos[2]))
            angles=([83,83,46] if not i else [67,51,33]) if j==4 else (
                    ([10,85,149] if j==3 else [18,93,157]) if not i else [10,42,77])
            for h,(angle,size) in enumerate(zip(angles,lens)):
                g=radians(spread*(.2 if not i else .75)*(.45 if h==2 else 1))
                rot=radians(angle)
                axis=world((sin(rot)*cos(g),s*sin(g),cos(rot)*cos(g)))
                u=k*radius*(1.,.83,.65)[h]
                place('NuoNail' if h==2 else 'NuoPin',q,axis,y.cross(axis),(u,u,size*k*.1))
                q+=size*axis
        if i in (1,3,5):
            v=sizes[i//2]
            dx,dy,dz=hangers[i//2]
            anchor=V((dx,dy*s,dz))
            socket=a.lerp(w,sockets[i//2])
            stem=a+anchor-socket
            place('NuoPin',socket,stem,(0,0,1),(2.84,2.84,stem.length*.1))
            yaw=radians(s*17.)
            face=(cos(yaw),sin(yaw),0)
            place('NuoVotive',a+anchor,(0,0,1),face,(v,v,v))
            for px,py,pz in finials:
                pt=V((px*cos(yaw)-py*sin(yaw),px*sin(yaw)+py*cos(yaw),pz))
                place('NuoDew',a+anchor+pt*v,(0,0,1))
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
scene.render.filepath='//Nuo.png'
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
elif '--draft' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Nuo.blend'),compress=True)
if '--preview' in sys.argv:
    scene.render.filepath=str(out/'Nuo.png')
    b.ops.render.render(write_still=True)
