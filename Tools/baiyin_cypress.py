"""The 20 courtyard cypresses of the water-mirror approach.

This script generates and packs the RGBA scale mask with baiyin_scales.bake.
Blender -b --factory-startup --python-exit-code 1 -P Tools/baiyin_cypress.py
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
from mathutils.kdtree import KDTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo
from qinian import radial, timber, scar, studio, uv as rind_uv
from baiyin_scales import bake
from yuzhao import Stonework

Z = V((0,0,1))
uniform = Random(775931).uniform
r = Random(411653)
out = geo.root/'Saved/Baiyin/mesh'
out.mkdir(exist_ok=True, parents=True)
master = geo.root/'Art/JinCi_BaiyinCypress.blend' if '--publish' in sys.argv else out/'Cypress.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
for name in ('Rind','Spray'):
    mat = geo.slots['Silk'].copy()
    mat.name = name
    geo.slots[name] = mat
geo.joint('BaiyinCypress',(0,0,0))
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


shoots = []
normals = {}
leaf_uv = {}


def forward(az, pitch):
    return radial(az)*cos(pitch)+Z*sin(pitch)


def fork(origin, az, rise, size, lum):
    # Branches grow in two loose ranks. Each carries three bent, woody
    # side shoots and smaller, ascending sprays along its own central axis.
    for hand in (-1,1):
        yaw = az+hand*uniform(.28,1.08)
        tip = origin+(radial(yaw)*uniform(47,91)+Z*(rise+uniform(-21,44)))*size
        mid = origin.lerp(tip,.51)-Z*uniform(5,21)+radial(yaw+tau/4)*uniform(-15,15)
        g.tube([origin,mid,tip],[2.68*size,1.67*size,.6*size],'775D42','Rind',3)
        old = geo.colour(r.choice(('385340','3E5942','405A46','335146')))
        new = geo.colour(r.choice(('729156','80945D','71925D','64865C','86995F')))
        wash = lum*uniform(.86,1.08)
        lean = uniform(-.27,.44)+.21*rise/50
        for j in range(7):
            t = (.13,.27,.40,.53,.68,.85,1.)[j]
            root = origin.lerp(mid,2*t) if t<.5 else mid.lerp(tip,2*t-1)
            side = hand if j%2 else -hand
            a = yaw+side*uniform(.64,1.42) if j<6 else yaw+uniform(-.32,.32)
            pitch = lean+uniform(-.48,.47) if j<6 else lean+uniform(.15,.67)
            gain = wash*(.8+.19*t+.08*pitch)*uniform(.91,1.09)
            length = size*uniform(47,71)*(1.07-.15*t)
            roll = uniform(-1.09,1.09)
            if j in (0,3,4):
                # A lateral splits in the middle, then turns upwards. Each
                # scale cluster starts on the actual centreline of this fork.
                end = root+forward(a,pitch)*length*.85
                knee = root.lerp(end,.49)+radial(a+tau/4)*uniform(-7,7)-Z*uniform(3,10)
                g.tube([root,knee,end],[1.09*size,.68*size,.28*size],'7C6345','Rind',3)
                for k in range(4):
                    p = (root.lerp(knee,.56),knee,knee.lerp(end,.54),end)[k]
                    turn = side*(-1)**k*uniform(.58,1.13) if k<3 else uniform(-.17,.17)
                    tilt = min(1.31,pitch*.61+uniform(-.32,.69)+.08*k)
                    shoots.append((p,a+turn,tilt,roll+uniform(-.64,.64),
                                   length*uniform(.69,1.04),old,new,gain*(.84+.071*k)))
            else:
                shoots.append((root,a,pitch,roll,length,old,new,gain))


def plume(p, az, pitch, roll, length, old, new, gain):
    axis = forward(az,pitch)
    lateral = radial(az+tau/4)
    wing = lateral*cos(roll)+axis.cross(lateral)*sin(roll)
    face = axis.cross(wing)
    turn, lift = uniform(-.22,.22),uniform(.10,.34)
    fan, twist = uniform(.76,1.14),uniform(-.57,.57)
    verts, faces, coords, colors = [], [], [], {}
    for row,t in enumerate((0.,.47,1.)):
        spine = p+length*(axis*t+wing*turn*t*t+Z*lift*(t*t-.39*t))
        edge = wing*cos(t*twist)+face*sin(t*twist)
        for col,s in enumerate((-.5,0.,.5)):
            # Fold around the rib and roll the tip, with a softly rounded
            # normal field shared across both sides of each crease.
            width = fan*(.7+.29*sin(3.14*t))
            v = spine+length*(edge*s*width+face*(.15*abs(s)-.04*t))
            n = (face*.52+Z*.64+axis*.17+edge*(.41*s-.29*t*twist)).normalized()
            normals[len(geo.verts)+len(verts)] = (n.x,-n.y,n.z)
            a = min(1.,.83*t+.26*abs(s))
            light = gain*(.75+.32*t)*(.91 if col==1 else 1.)
            colors[tuple(v)] = tuple((d+(h-d)*a)*light for d,h in zip(old,new))
            coords.append((.5+s if turn>=0 else .5-s,t))
            if row and col:
                i = len(verts)
                quad = (i-4,i-1,i,i-3)
                leaf_uv[len(geo.faces)+len(faces)] = [coords[j] for j in quad]
                faces.append(quad)
            verts.append(v)
    geo.add(verts,faces,lambda i:lambda x,y,z:colors[x,y,z],'Spray')


for i in range(28):
    t = i/27
    angle = .41+i*2.399963+uniform(-.36,.36)
    axis,side = radial(angle),radial(angle+tau/4)
    base = stem[11+round(t*17)]
    span = uniform(235,337)*(1-.39*t-.13*t**5)
    end = base + axis*span + Z*(uniform(54,146)+17*t)
    knee = base.lerp(end,.43)+side*uniform(-46,56)-Z*uniform(14,62)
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
        head = start+(radial(az)*uniform(44,103)+Z*uniform(24,84))*size
        joint = start.lerp(head,.54)+side*uniform(-18,18)-Z*uniform(7,27)
        # Round the turn without moving the end joint shared by the next fork.
        a = joint.lerp(start,.29)
        b = joint.lerp(head,.29)
        g.tube([start,a,.25*(a+2*joint+b),b,head],
               [6*size,4.14*size,3.3*size,2.71*size,1.27*size],'836144','Rind',5)
        fork(head,az,21+26*t,size,(.85+.07*j+.25*t)*uniform(.92,1.12))
for j in range(7):
    fork(stem[27+j//2],j*2.4,49,.79,1.39)

# Estimate sky occlusion from the density of neighbouring foliage overhead.
# Write the result once into vertex colour instead of sampling in the shader.
cloud = KDTree(len(shoots))
for i,(p,a,pitch,roll,length,*_) in enumerate(shoots):
    cloud.insert(p+forward(a,pitch)*(.53*length),i)
cloud.balance()
for p,a,pitch,roll,length,old,new,gain in shoots:
    q = p+forward(a,pitch)*(.62*length)+Z*38
    shade = sum(1.-d/93 for _,_,d in cloud.find_range(q,93))
    plume(p,a,pitch,roll,length*1.06,old,new,gain*(.66+.45/(1.+.041*shade)))

source = geo.verts.copy()
z1 = max(p[2] for p in source)
# Match the Qingbo bole and root flare up to the first scaffold branch.
lower = 293.6622619628906/source[460][2]
def level(i,z):
    if i<46:
        return 0.
    if z<310:
        return max(.03,z)*min(1.,max(.05,(z-12)/48))*lower
    return 310*lower+(z-310)*(1600-310*lower)/(z1-310)
geo.verts[:] = [(x,y,level(i,z)) for i,(x,y,z) in enumerate(source)]
for i,(color,material) in enumerate(geo.paints):
    if callable(color):
        palette = {geo.verts[v]:color(*source[v]) for v in geo.faces[i]}
        geo.paints[i] = (lambda x,y,z,p=palette:p[(x,y,z)], material)
assert not (rind_uv.keys() & leaf_uv.keys())
manifest,objects = geo.export_meshes('SM_',out,sharp_angle=1.01,
                                     corner_uv=lambda part,i:rind_uv.get(i) or leaf_uv.get(i))
obj = objects['BaiyinCypress']
data = obj.data
data.normals_split_custom_set([normals.get(c.vertex_index,(0.,0.,0.)) for c in data.loops])
data.update()
mesh = data.copy()
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.normals_split_custom_set([normals.get(c.vertex_index,(0.,0.,0.)) for c in mesh.loops])
mesh.update()
mesh.calc_tangents()
assert not any(loop.tangent.length<.1 or loop.bitangent.length<.1 for loop in mesh.loops)
assert not any(poly.area<1.e-5 for poly in mesh.polygons)
assert len(mesh.polygons)<=70000
obj.data = mesh
obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,
    object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
    mesh_smooth_type='FACE',use_triangles=False)
obj.select_set(False)
obj.data = data
bpy.data.meshes.remove(mesh)
studio()
# Preview the actual linear mask used in the game. Its channels contain
# stem, brightness, relief and coverage, so only G is a colour multiplier.
spray = geo.slots['Spray'].node_tree
image = next(n for n in spray.nodes if n.type=='TEX_IMAGE')
bake(out.parent/'T_BaiyinScales.png')
scales = bpy.data.images.load(str(out.parent/'T_BaiyinScales.png'))
scales.colorspace_settings.name = 'Non-Color'
scales.alpha_mode = 'CHANNEL_PACKED'
scales.pack()
image.image = scales
image.location.x = -1440
channels = spray.nodes.new('ShaderNodeSeparateColor')
channels.location = (-1140,235)
bright = spray.nodes.new('ShaderNodeMath')
bright.operation = 'MULTIPLY'
bright.inputs[1].default_value = 1.6
bright.location = (-902,217)
mix = next(n for n in spray.nodes if n.type=='MIX_RGB')
mix.inputs[0].default_value = 1.
spray.links.new(image.outputs['Color'],channels.inputs[0])
spray.links.new(channels.outputs[1],bright.inputs[0])
spray.links.new(bright.outputs[0],mix.inputs[2])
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
print('JC_BAIYIN_CYPRESS',len(leaf_uv)//4,'sprays',manifest,master)
