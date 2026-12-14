"""Rebuild the four linked loft models and a full, centimetre-scale assembly."""
import sys
from math import cos, sin, pi, tau, radians, hypot
from pathlib import Path
import bpy as b
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import colour,value,parts,joint,scene,slots,solid,export_meshes,tube
from lingguang_shutter import _rail
import lingguang_shutter,lingguang_bent,lingguang_rail

out=root/'Saved/Lingguang/mesh'
out.mkdir(exist_ok=True,parents=True)
dest=root/'Art/JinCi_Lingguang.blend'
if '--publish' in sys.argv: assert not dest.exists()
for name,rough in [('Stone',.68),('Carving',.56),('Sky',.79)]:
    mat=slots[name]=slots['Silk'].copy()
    mat.name=name
    nodes=mat.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough
    if name=='Sky':
        mat.node_tree.links.new(next(n for n in nodes if n.type=='VERTEX_COLOR').outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.62
lingguang_shutter.build()
lingguang_bent.build()
lingguang_rail.build()

def frieze():
    joint('LingguangFrieze',(0,0,0))
    wood,paint,metal='Carving','Lacquer','Bronze'
    elm,jade,ink,blue,celadon,vermilion,gilt,dust=map(colour,
        '68442D 386D67 213239 2D505B 70A693 993F28 C69854 A98456'.split())
    _rail(0,0,554,440,79,56,elm,wood,3)
    _rail(0,-40,554,440,6,38,blue,paint,1.1)
    _rail(0,-43,554,440,2,30,ink,paint,.6)
    for s in (-1,1):
        for h,d,w,c,slot in [(23,13,6,vermilion,paint),(20,17,3,gilt,metal),
                             (16,15,4,jade,paint),(13,15,1.2,dust,paint)]:
            _rail(0,-38,554+s*h,440,d,w,c,slot,min(.85,.3*w))
    # Three nested scalloped bosses. Axis -Y, outward towards the well.
    def rosette(x,r,y):
        def disk(layers,c,slot,lobe=0,n=32):
            rings=[]
            for depth,k in layers:
                row=[]
                for i in range(n):
                    a=i*tau/n
                    q=r*k*(1+lobe*cos(8*a))
                    row.append((x+q*cos(a),y-depth,554+q*sin(a)))
                rings.append(row)
            solid(rings,lambda i:value(c, (.67,1.26,1.,.83)[min(3,i//n)]),slot)
        disk([(0,.9),(2,.99),(3,.92),(3.4,.78)],gilt,metal,.12)
        disk([(3,.83),(4,.77),(4.6,.56)],vermilion,paint,.12)
        disk([(4,.71),(5,.65),(6,.33)],celadon,paint,-.19)
        disk([(5.5,.38),(6.8,.32),(7.8,.2)],gilt,metal,n=16)
    rosette(0,18.4,-43)
    # Painted tendrils swell into leaf shapes, taper to fine hairlines.
    for sign in (-1,1):
        rosette(sign*117,10,-43)
        def stroke(path,c,y=-44.35):
            tube([(sign*x,y,554+z) for x,z,r in path],[r for x,z,r in path],c,paint,6)
        stroke([(16,1,.46),(27,-4,1.6),(45,-7,2),(58,-5,2.2),(67,2,2.3),
                (64,7,2.1),(56,8,1.4),(53,4,1.1),(57,2,.46)],celadon)
        stroke([(20,1,.33),(32,6,1.8),(43,7,2),(48,4,1.4),(45,0,1),
                (39,1,.28)],dust,-44.65)
        stroke([(57,-9,.42),(69,-5,1.2),(81,4,2.3),(91,6,1.9),
                (99,4,1.1),(106,0,.3)],jade)
        stroke([(71,0,.37),(81,-4,1.9),(93,-5,2.2),(98,-2,1.3),
                (95,1,.29)],gilt,-44.86)
        for s in (-1,1):
            stroke([(127,0,.44),(138,s*6,1.6),(158,s*8,1.9),
                    (182,s*7,1.5),(193,s*3,.42)],celadon if s==1 else jade)
frieze()
manifest,objects=export_meshes('SM_',out,sharp_angle=.86)
for name,m in manifest.items():
    print('JC_LINGGUANG_SOURCE',name,m['triangles'],m['slots'],m['bounds'])
    assert len(m['slots'])<=4 and m['triangles']<20000
verts=parts['LingguangRail'][2]
grip=[hypot(y,z) for x,y,z in verts if abs(x)<=150]
assert abs(min(x for x,y,z in verts)+251)<.02 and abs(max(x for x,y,z in verts)-251)<.02
assert len(grip)>500 and all(11.96<=d<=12.04 for d in grip)
assert all(any(abs(x-s*213)<5 and abs(y+166)<5 and abs(z-397)<5 for x,y,z in verts) for s in (-1,1))

count={k:0 for k in objects}
def place(key,x,y,q,sx=1.,z=0.):
    name='Lingguang'+key
    o=objects[name]
    if count[name]:
        o=o.copy()
        scene.collection.objects.link(o)
    o.location=(x,-y,z)
    o.scale=(sx,1,1)
    o.rotation_euler.z=-q*pi/2
    count[name]+=1
for q in range(4):
    c,s=cos(q*pi/2),sin(q*pi/2)
    half,depth,n=(1400,1150,6) if not q%2 else (1150,1400,5)
    span=2*(half-58)/n
    def p(x,y):
        return (x*c-(depth+y)*s,x*s+(depth+y)*c,q)
    for i in range(n):
        x=58-half+i*span
        mid=x+span/2
        place('Shutter',*p(mid,0),span/440)
        place('Frieze',*p(mid,-58),span/440)
        place('Bent',*p(x,-58))
place('Rail',57,214,0,z=459)
place('Rail',57,-214,2,z=459)
assert sorted(count.values())==[2,22,22,22]
print('JC_LINGGUANG_ASSEMBLY',count,sum(m['triangles']*count[key[3:]] for key,m in manifest.items()))
b.ops.object.camera_add(location=(-758,403,160))
cam=scene.camera=b.context.object
cam.rotation_euler=(V((234,-582,328))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.angle=radians(73)
cam.data.clip_end=7000
scene.world=b.data.worlds.new('Mist above the gallery')
scene.world.color=(.135,.162,.189)
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=1990
            v.region_3d.view_location=(0,0,350)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
elif '--draft' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Lingguang.blend'),compress=True)
