"""A modular, double-pitched courtyard coping. Authoring units are centimetres."""
from pathlib import Path
from math import cos, sin, pi
from random import Random
from mathutils import Vector
import bpy

out = Path(__file__).resolve().parents[1]/'Saved/Yuyuan'
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length = .01
rng = Random(1215)
verts, faces, colours = [], [], []


def face(points, direction, tone, base=(.096,.114,.124)):
    a,b,c = map(Vector,points[:3])
    n = (b-a).cross(c-a)
    assert abs(n.dot(Vector(direction))) > .00001
    if n.dot(Vector(direction)) < 0:
        points = points[::-1]
    faces.append(tuple(range(len(verts),len(verts)+len(points))))
    verts.extend(points)
    colours.append(tuple(tone*v for v in base)+(1.,))


def roll(x, side, tone):
    # A shallow nested channel between two raised half-round covers.
    def valley(t, y):
        return (x+t,side*y,32.-y*.355-2.3*(1.-(t/12.)**2))
    for a,b in [(-12.,-5.),(-5.,5.),(5.,12.)]:
        face([valley(a,6),valley(b,6),valley(b,70),valley(a,70)],(0,0,1),tone*.85)
    # Pointed drip with a thick clay lip below the channel.
    line=[(-12,7),(-5,5.2),(5,5.2),(12,7)]
    low=[(-12,1),(-5,-4),(5,-4),(12,1)]
    for i in range(3):
        def rim(pair, y=70):
            u,h=pair
            return (x+u,side*y,h)
        face([rim(line[i]),rim(line[i+1]),rim(low[i+1]),rim(low[i])],(0,side,0),tone*.76)
        face([rim(low[i]),rim(low[i+1]),rim(low[i+1],65),rim(low[i],65)],(0,0,-1),tone*.46)
    face([(x-5,side*70, -4),(x,side*70,-7),(x+5,side*70,-4)],(0,side,0),tone*.76)


def cap(x, side, tone):
    # Taper and overlap in the direction of runoff.
    def arch(theta,y,r):
        return (x+r*cos(theta),side*y,31.1-.345*y+r*sin(theta))
    steps=5
    for k in range(steps):
        a,b=pi*k/steps,pi*(k+1)/steps
        normal=(cos((a+b)/2),0,sin((a+b)/2))
        for y,z in [(6,31),(30,53),(52,71)]:
            face([arch(a,y,5.45),arch(a,z,6.12),arch(b,z,6.12),arch(b,y,5.45)],
                 normal,tone*(1.13-.0018*y))
    # Rolled annulus, recessed dark field, raised central button.
    def ring(angle, r, y):
        return (x+r*cos(angle),side*y,6.7+r*sin(angle))
    for k in range(10):
        a,b=2*pi*k/10,2*pi*(k+1)/10
        mid=(a+b)*.5
        def band(r,y,s,v,t,normal=(0,side,0)):
            face([ring(a,r,y),ring(b,r,y),ring(b,s,v),ring(a,s,v)],normal,tone*t)
        band(6.8,68,6.8,72,1.,(cos(mid),0,sin(mid)))
        band(6.8,72,5.6,73,1.4)
        band(5.6,73,4.6,71.7,.79)
        band(4.6,71.7,2.,71.7,.58)
        face([ring(a,2.,71.7),ring(b,2.,71.7),(x,side*73.3,6.7)],(0,side,0),tone*1.17)


for s in (-1,1):
    for i in range(12):
        roll(-132+24*i,s,rng.uniform(.84,1.18))
        cap(-144+24*i,s,rng.uniform(.86,1.21))

# Weathered ridge, warm mortar where the two slopes meet the crest.
for i in range(6):
    x=-144+48*i
    ridge=[(-13,27),(-10,34),(-8,35),(-7,42),(-5,44),(5,44),(7,42),(8,35),(10,34),(13,27)]
    tone=rng.uniform(.91,1.13)
    for (y,z),(v,w) in zip(ridge,ridge[1:]):
        a=x+.5 if z>34 else x
        b=x+47.5 if z>34 else x+48
        face([(a,y,z),(b,y,z),(b,v,w),(a,v,w)],(0,z-w,v-y),tone*(1.14 if z>=35 else .71))
    for s in (-1,1):
        end=x+24+23.5*s
        face([(end,y,z) for y,z in ridge],(s,0,0),tone*.69)

name='SM_YuyuanTiles'
mesh=bpy.data.meshes.new(name)
mesh.from_pydata(verts,[],faces)
mesh.update()
assert not mesh.validate()
colour=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
uv=mesh.uv_layers.new(name='Surface')
for poly in mesh.polygons:
    axis=max(range(3),key=lambda k:abs(poly.normal[k]))
    for i in poly.loop_indices:
        colour.data[i].color=colours[poly.index]
        pos=mesh.vertices[mesh.loops[i].vertex_index].co
        uv.data[i].uv=(pos[(axis+1)%3]/128.,pos[(axis+2)%3]/128.)
obj=bpy.data.objects.new(name,mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
    axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)
count=sum(len(f)-2 for f in faces)
assert count < 3800
print('JC_YUYUAN_BAKE',name,count)
