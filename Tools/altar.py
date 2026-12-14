"""Four centimetre-scale meshes for the sanctuary. Blender -b -P Tools/altar.py -- --draft"""
import bpy as b
from math import pi, sin, cos, sqrt, radians
from mathutils import Vector
from pathlib import Path
from random import Random
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import colour, value, joint, slots, scene, solid, ell, tube, export_meshes
import altar_bent, altar_shrine

out=root/'Saved/Altar/mesh'
dest=root/'Art/JinCi_Altar.blend'
if '--publish' in sys.argv: assert not dest.exists()
out.mkdir(exist_ok=True,parents=True)
for name in ('Paper','Cascade'):
    mat=slots[name]=slots['Silk'].copy()
    mat.name=name
    nodes=mat.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    mat.node_tree.links.new(next(n for n in nodes if n.type=='VERTEX_COLOR').outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.74 if name=='Paper' else .24
altar_bent.build()
altar_shrine.build()

def lattice():
    joint('AltarLattice',(0,0,0))
    ash, red, umber, green, gilt, blue=map(colour,'50312A 813927 352326 44665E C5914D 88ACB4'.split())
    def rail(x,y,z,w,d,h,c,slot='Lacquer',angle=0):
        # Chamfered tenons. Rotate in the plane of the screen.
        cs,sn=cos(angle),sin(angle)
        a,b=w*.5,h*.5
        l=min(.85,a*.34,b*.34,d*.2)
        rings=[]
        for v,m in ((-d*.5,l),(-d*.5+l,0),(d*.5-l,0),(d*.5,l)):
            rings.append([(x+u*cs-t*sn,y+v,z+u*sn+t*cs) for u,t in
                          ((-a+m,b-m),(a-m,b-m),(a-m,-b+m),(-a+m,-b+m))])
        solid(rings,c,slot)
    rail(0,-9,0,298,4,224,blue,'Paper')
    for s in (1,-1):
        rail(147*s,0,0,11,21,226,ash)
        rail(139*s,6,0,4,12,216,red)
        for z in (s*109,44 if s==1 else -77):
            rail(0,2,z,294,17,10,red)
            rail(0,11,z,286,4,3,green,'Skin')
    for k in range(-8,9):
        rail(k*16,0,-16,6 if k%4==0 else 3.1,10,118,ash if k%4 else red)
        if k%4: rail(k*16,0,-94,3.3,10,24,umber)
        else:
            rail(k*16,0,-94,8,12,24,red)
            ell((k*16,7,-94),(2.45,1.8,2.45),gilt,'Bronze',8,4)
    for x in range(-128,129,64):
        rail(x,-1,76,5,10,55,ash)
        if x==128:break
        mid=x+32
        for side in (-1,1):
            for row in (-1,1):
                rail(mid+side*15,2,76+row*13,41,10,4.5,ash,angle=-side*row*.712)
                rail(mid+side*6,5,76+row*6,18,9,3.1,green,'Skin',-side*row*pi/4)
        rail(mid,5,76,10,9,10,red,angle=pi/4)
        ell((mid,10,76),(3.8,1.8,3.8),gilt,'Bronze',8,5)
        for z in (50,102):rail(mid,4,z,11,10,5,gilt,'Bronze')
lattice()

def cascade():
    # One closed, continuous lip, compressed in Y and Z as the terrace floods.
    # The back sits inside the pool. The foot penetrates the receiving water.
    joint('AltarSpill',(0,0,0))
    deep,teal,pale,silver=map(colour,'153640 28606B 659598 ABC7C0'.split())
    rng=Random(313)
    def width(x):
        return 59+7*sin(.064*x)+3.5*cos(.251*x)+6*sin(.016*x)
    def surface(x,t):
        return x,3-width(x)*t,50.25-51*t*t+sin(pi*t)*(.9*cos(.174*x)+1.95*sin(.079*x+4*t))
    def section(x):
        curve=[surface(x,j/12) for j in range(13)]
        curve.extend([(x,curve[-1][1]+6,-4),(x,4,-4)])
        return curve
    # Winding is CCW as seen along -X.
    solid([section(-1550+5*i) for i in range(621)],
          lambda k: (teal if k%15<9 else pale if k%15<12 else deep),'Cascade')
    for j in range(173):
        x=-1540+(j+rng.random()*.65)*17.7
        dx=rng.uniform(-5,5)
        t0=rng.uniform(.02,.67)
        r=rng.uniform(.55,2.2)
        path=[]
        for i in range(8):
            t=t0+(1.014-t0)*i/7
            u,v,w=surface(x+t*dx,t)
            path.append((u,v-.5*t,w+.45*(1-t)))
        tube(path,[r*f for f in (.14,.44,.84,.68,.91,1,1.75,.3)],teal if j%4 else pale,'Cascade',5)
        if j%3:
            x,y,z=path[-1]
            ell((x,y,1.2),(rng.uniform(5,14),rng.uniform(2,8),rng.uniform(1.4,4)),pale,'Cascade',7,3)
            for k in range(2):
                sz=rng.uniform(.55,1.9)
                ell((x+3*k,y-4-rng.uniform(0,8),rng.uniform(3,9)),(sz,sz,sz*1.24),silver,'Cascade',5,3)
cascade()
manifest,objects=export_meshes('SM_',out,sharp_angle=.69)
for name,m in manifest.items():
    print('JC_ALTAR_SOURCE',name,m['triangles'],m['slots'],m['bounds'])
    assert len(m['slots'])<=4

def place(label,sites):
    obj=objects['Altar'+label]
    for i,(x,y,z,yaw) in enumerate(sites):
        ref=obj
        if i:
            ref=obj.copy()
            scene.collection.objects.link(ref)
        ref.location=(x,-y,z)
        ref.rotation_euler.z=-radians(yaw)
sides=(-1,1)
place('Bent',[(i*340,s*1165,610,180 if s>0 else 0) for i in range(-4,5) for s in sides]+
             [(s*1452,i*334,610,s*90) for i in range(-3,4) for s in sides])
place('Lattice',[(i*340+170,s*1210,486,180 if s>0 else 0) for i in range(-4,4) for s in sides])
place('Spill',[(0,s*450,60,180 if s<0 else 0) for s in sides])
b.ops.object.camera_add(location=(-861,102,231))
cam=scene.camera=b.context.object
cam.rotation_euler=(Vector((1300,0,386))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.angle=radians(81)
cam.data.clip_end=7000
scene.world=b.data.worlds.new('Evening water')
scene.world.color=(.24,.28,.36)
for s in sides:
    b.ops.object.light_add(type='POINT',location=(1130,s*500,360))
    light=b.context.object.data
    light.energy=130000
    light.shadow_soft_size=65
    light.color=(1,.61,.36)
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=1870
            v.region_3d.view_location=(300,0,410)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
elif '--draft' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Altar.blend'),compress=True)
