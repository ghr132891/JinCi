"""The 20 courtyard cypresses of the water-mirror approach.

Blender -b --factory-startup --python-exit-code 1 -P Tools/qingbo_cypress.py
Append -- --publish only for the first creation of the editable Blender file.
"""
from math import sin, cos, tau
from pathlib import Path
from random import Random
import sys
import bpy
import bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo
from qinian import radial, timber, scar, studio, uv as rind_uv
from qinian_fronds import _spray, uv as leaf_uv
from yuzhao import Stonework

Z = V((0,0,1))
uniform = Random(775931).uniform
r = Random(411653)
out = geo.root/'Saved/Qingbo/mesh'
out.mkdir(exist_ok=True, parents=True)
master = geo.root/'Art/JinCi_QingboCypress.blend' if '--publish' in sys.argv else out/'Cypress.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
for name in ('Rind','Spray'):
    mat = geo.slots['Silk'].copy()
    mat.name = name
    geo.slots[name] = mat
geo.joint('QingboCypress',(0,0,0))
g = Stonework()


def center(z):
    return V((.148*z+34*sin(.007*z), 24*sin(.006*z)-.065*z, z))


# The stem remains at the same origin as the prologue cypress. Twisting ribs,
# bark grain and moss follow the transported frame of the centreline.
heights = [25,56,95,147,216,303,411,530,657,791,925,1057,1176,1290,1370,1465]
points = [center(z) for z in heights]
points[:3] = [V((0,0,25)), V((5,-3,56)), V((17,-2,95))]
radii = [93,78,68,61,57,54,50,47,41,35,30,24,19,14,10,2]
stem = timber(points,radii,.39,n=46,steps=2,gain=.96)
surface = BVHTree.FromPolygons(geo.verts,geo.faces)
for row,a,w,h in [(11,2.43,12,21),(15,-1.02,11,15)]:
    axis = radial(a)
    scar(g, stem[row]+axis*46, axis, w,h,a,surface)

# Low buttresses disappear into the path. Stop each root just below the
# original paving rather than moving the twenty existing placements.
for i in range(10):
    a = i*tau/10 + uniform(-.15,.15)
    ray,side = radial(a),radial(a+tau/4)
    knee = stem[3]+ray*64+side*uniform(-13,13)
    foot = ray*uniform(85,108)+side*uniform(-12,12)+Z*42
    last = foot+ray*uniform(41,82)+side*uniform(-25,29)-Z*32
    timber([stem[7]+radial(a+.42)*29, knee, foot, last, last+ray*13-Z*7],
           [8,24,25,8,1.1],a,n=10,steps=2,gain=1.07)
    if i%2:
        timber([foot,foot+side*29+ray*17-Z*18,last+side*42],[15,10,2],a,n=6,steps=2)

# Two sparsely foliated stubs break the regular whorls above the first fork.
for row,a in ((11,.74),(14,3.75)):
    p = stem[row]
    d,e = radial(a),radial(a+.61)
    twig = timber([p,p+d*63+Z*35,p+d*105+e*20+Z*49,p+d*121+e*37+Z*77],
                  [17,12,9,4],a,n=9,steps=2,bleach=True)
    timber([twig[4],twig[4]+d*12+Z*26,twig[4]+d*27+Z*34],
           [6,4,.9],a,n=5,steps=1,bleach=True)


def fork(origin, az, rise, size, lum):
    # Each side branch carries staggered offshoots. Their growth follows
    # the woody fork, leaving gaps between sprays for the sky and eaves.
    for k in range(2):
        angle = az + (-1 if k else 1)*uniform(.37,1.02)
        direction = radial(angle)
        tip = origin + (direction*uniform(44,84)+Z*(rise+uniform(2,54)))*size
        mid = origin.lerp(tip,.51) - Z*uniform(5,22) + radial(angle+tau/4)*uniform(-15,15)
        g.tube([origin,mid,tip],[2.68*size,1.67*size,.6*size],'775D42','Rind',3)
        old = geo.colour(r.choice(('3B5239','445D3D','395948','355344')))
        new = geo.colour(r.choice(('769551','8FA45F','77945B','648858','879958')))
        for j in range(6):
            t = (.23,.41,.61,.78,.92,1.)[j]
            root = origin.lerp(mid,2*t) if t<.5 else mid.lerp(tip,2*t-1)
            yaw = angle + (uniform(-.29,.29) if j==5 else (-1)**j*uniform(.53,1.34))
            pitch = uniform(.27,1.15) if j==5 else uniform(-.33,.81)
            gain = lum*(.76+.26*t+pitch*.12)*uniform(.84,1.21)
            span = uniform(29,57) if j>=4 else uniform(57,98)
            _spray(r,root,yaw,pitch,size*span,
                   geo.value(old,gain),geo.value(new,gain))


for i in range(28):
    t = i/27
    angle = .41+i*2.399963+uniform(-.36,.36)
    axis,side = radial(angle),radial(angle+tau/4)
    base = stem[11+round(t*17)]
    span = uniform(238,348)*(1-.59*t)
    end = base + axis*span + Z*uniform(73,147)
    knee = base.lerp(end,.43)+side*uniform(-46,56)-Z*uniform(14,48)
    bend = base.lerp(end,.76)+side*uniform(-31,28)-Z*uniform(7,30)
    width = uniform(16,23)*(1-.71*t)
    limb = timber([base,knee,bend,end],[width,width*.66,width*.41,2.7],
                  angle,n=7,steps=2,gain=.92)
    # Most secondary branches lean outwards, a few growing back inwards
    # to break the clear gap that otherwise opens around the upper stem.
    for j in (2,3,4,5,6):
        az = angle + (-1 if j%2 else 1)*uniform(.68,1.53) if j<6 else angle
        size = uniform(.84,1.14)*(1-.28*t*t)
        start = limb[j]
        head = start+(radial(az)*uniform(44,103)+Z*uniform(31,92))*size
        joint = start.lerp(head,.54)+side*uniform(-18,18)-Z*uniform(4,24)
        g.tube([start,joint,head],[6*size,3.3*size,1.27*size],'836144','Rind',5)
        fork(head,az,21+26*t,size,(.85+.07*j+.25*t)*uniform(.92,1.12))
for j in range(7):
    fork(stem[27+j//2],j*2.4,49,.79,1.39)

# Normalise in UE centimetres. Preserve per-corner colour interpolation,
# including the differently shaded sides of a single fork.
source = geo.verts.copy()
z1 = max(p[2] for p in source)
# Flatten only the bottom cap. The tiny ends of the separate buttresses
# enter the paving at the existing 2 cm offset, including at minimum scale.
def level(i,z):
    if i<46:
        return 0.
    return (max(.03,z)*min(1.,max(.05,(z-12)/48)))*1600/z1
geo.verts[:] = [(x,y,level(i,z)) for i,(x,y,z) in enumerate(source)]
for i,(color,material) in enumerate(geo.paints):
    if callable(color):
        palette = {geo.verts[v]:color(*source[v]) for v in geo.faces[i]}
        geo.paints[i] = (lambda x,y,z,p=palette:p[(x,y,z)], material)
assert not (rind_uv.keys() & leaf_uv.keys())
manifest,objects = geo.export_meshes('SM_',out,sharp_angle=1.01,
                                     corner_uv=lambda part,i:rind_uv.get(i) or leaf_uv.get(i))
obj = objects['QingboCypress']
mesh = obj.data.copy()
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.calc_tangents()
assert not any(loop.tangent.length<.1 or loop.bitangent.length<.1 for loop in mesh.loops)
assert not any(poly.area<1.e-5 for poly in mesh.polygons)
bpy.data.meshes.remove(mesh)
studio()
scene = geo.scene
aim = V((94,10,801))
cam = scene.camera
sky = scene.world.node_tree.nodes.get("Background")
sky.inputs['Color'].default_value = (.61,.72,.86,1.)
sky.inputs['Strength'].default_value = 1.38
sun = next(x for x in scene.objects if x.type=='LIGHT')
sun.rotation_euler = V((.22,.72,-.66)).to_track_quat('-Z','Y').to_euler()
sun.data.angle = .07
cam.location = (1790,-2470,746)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 1790
cam.rotation_euler = (aim-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x,scene.render.resolution_y = 1200,1600
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space = area.spaces.active
        space.clip_end = 20000
        space.shading.type = 'MATERIAL'
        space.overlay.show_overlays = False
        space.region_3d.view_location = aim
        space.region_3d.view_distance = 1820
        space.region_3d.view_rotation = cam.rotation_euler.to_quaternion()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
print('JC_QINGBO_CYPRESS',len(leaf_uv)//4,'sprays',manifest,master)
