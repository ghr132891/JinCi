"""Below the Nuo gallery. Render-free Blender assembly and local FBX export."""
import bpy as b
import sys,json
from math import sin,cos,pi,tau,radians
from random import Random
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (colour,value,parts,joint,scene,slots,solid,add,export_meshes)
import well_bent, well_light, well_fern

out=root/'Saved/Well/mesh'
out.mkdir(exist_ok=True,parents=True)
dest=root/'Art/JinCi_Well.blend'
if '--publish' in sys.argv: assert not dest.exists()
spec=(root/'Source/JinCi/WellLayout.h').read_text()
def table(name):
    return json.loads(spec.split('Site '+name+'[]=')[1].split(';')[0].replace('{','[').replace('}',']'))
def level(name):
    return float(spec.split('double '+name+'=')[1].split(';')[0])
frames,lights=table('Frames'),table('Lanterns')
shelf,pool=level('Shelf'),level('Water')
assert len(frames)==len(lights)==14 and pool<shelf<-400

for name,rough in [('Stone',.68),('Carving',.56),('Sky',.79),('Glow',.7),('Water',.18)]:
    mat=slots[name]=slots['Silk'].copy()
    mat.name=name
    nodes=mat.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough
    if name in ('Glow','Sky'):
        mat.node_tree.links.new(next(n for n in nodes if n.type=='VERTEX_COLOR').outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=3. if name=='Glow' else .55
well_bent.build()
well_light.build()
rng=Random(251215)
stone,wood,lacquer='Stone','Carving','Lacquer'
ash,slate,sand,elm,pitch,red,jade,black,gilt,clay,blue=map(colour,
 '857C70 444747 B8A994 664431 322421 844330 3B6965 222825 B1864C 59433E 569A9F'.split())

palette=list(map(colour,'827E72 746F64 797977 88867F 72776F'.split()))

def enclosure():
    joint('WellEnclosure',(0,0,0))
    for quarter in range(4):
        s,c=round(sin(quarter*pi/2)),round(cos(quarter*pi/2))
        long=quarter%2==0
        extent,wall,axis,n=(1320,1020,685,6) if long else (1020,1270,935,5)
        def p(x,y,z):
            return x*c-y*s,x*s+y*c,z
        def beam(x,y,z,w,d,h,color,slot=wood,bevel=0.,angle=0.):
            # Chamfered corners, distinct contact shade on the underside.
            cut=min(bevel,w*.39,d*.39)
            a,v=w*.5,d*.5
            path=[(-a,-v),(a,-v),(a,v),(-a,v)] if not cut else [
                  (-a+cut,-v),(a-cut,-v),(a,-v+cut),(a,v-cut),
                  (a-cut,v),(-a+cut,v),(-a,v-cut),(-a,-v+cut)]
            def pt(u,f,t):
                return p(x+cos(angle)*u-sin(angle)*t,y+f,z+sin(angle)*u+cos(angle)*t)
            lip=min(1.24,h*.14,cut*.44) if slot==stone else 0
            levels=[(-h/2,lip),(h/2,lip)]
            if lip:levels[1:1]=[(-h/2+lip,0),(h/2-lip,0)]
            rings=[[pt(u*(1-b/a),f*(1-b/v),t) for u,f in path] for t,b in levels]
            bottom=(len(rings)-1)*len(path)
            solid(rings,lambda i:value(color,.62 if i==bottom else 1.14 if i==bottom+1 else 1.),slot)

        # The old deck lip remains. Two courses meet the projecting brackets.
        for x,y,z,w,d,h,mat,slot in [
            (0,axis-91,-97,2*axis+346,62,50,elm,wood),
            (0,axis,-98,2*axis+370,78,48,red,wood),
            (0,axis-119,-98,2*axis+337,11,32,jade,lacquer),
            (0,axis-122,-116,2*axis+347,13,6,gilt,lacquer),
            (0,axis-122,-81,2*axis+340,11,5,red,lacquer)]:
            beam(x,y,z,w,d,h,mat,slot)
        for x,y,q in frames:
            if quarter!=q:continue
            u=x*c+y*s
            beam(u,axis+125,-91,56,411,59,red)
            beam(u,axis+193,-130,40,307,19,jade,lacquer)
        # Black reveals behind the brick joints. Different depths on each course.
        beam(0,wall+33,-492,2*extent+8,52,920,black,stone)
        beam(0,wall-84,-751,2*extent+3,170,404,slate,stone)
        for row in range(7):
            x=-extent-(74 if row%2 else 0)
            while x<extent:
                w=min(extent-x,rng.uniform(92,167))
                if w<4:break
                tone=rng.choice(palette)
                beam(x+w/2,wall-163+rng.uniform(-2,1),-578-50.*row,w-1.6,40,48.6,
                     value(tone,rng.uniform(.85,1.11)),stone,3.1)
                x+=w
        for z,y,d,h,col in [(-568,-137,135,10,slate),(-552,-106,212,22,ash),(-540,-109,221,10,sand)]:
            length=2*extent/(13 if long else 10)
            for k in range(13 if long else 10):
                beam(-extent+(k+.5)*length,wall+y,z,length-.85,d,h,
                     value(col,.96+.09*cos(k*13.+z)),stone,2.4)
        # Narrow illuminated lattice behind paired dark stiles. The lights
        # and stone wall are set back a full aisle behind the column line.
        span=400 if long else 370
        for i in range(n):
            x=span*(i+.5-n/2)
            tint=value(blue,rng.uniform(.45,.84))
            beam(x,wall+3,-323,span-15,5,209,tint,'Sky')
            for u in (-.5,0,.5):
                beam(x+span*u,wall-22,-282,25,44,506,red,wood,3)
                beam(x+span*u,wall-24,-466,39,52,120,elm,wood,4)
                beam(x+span*u,wall-24,-493,42,59,14,jade,lacquer)
            for z,height,d,col in [(-172,112,32,elm),(-216,21,52,red),(-238,8,48,gilt),
                                  (-408,12,55,jade),(-426,23,58,elm),(-486,96,27,pitch)]:
                beam(x,wall-16,z,span+.3,d,height,col,wood if col in (elm,red,pitch) else lacquer)
            for u in range(-8,9):
                if u%9==0:continue
                beam(x+u*span/18,wall-10,-321,6.6,17,165,elm)
            for z in (-266,-364,-390):
                beam(x,wall-14,z,span,22,6,elm)
            for side in (-1,1):
                mid=x+side*.25*span
                for a in (-1,1):
                    for t in (-1,1):
                        beam(mid+23*a,wall-27,-314+t*23,69,8,6,jade,lacquer,1,-a*t*pi*.25)
                beam(mid,wall-31,-314,23,9,23,gilt,lacquer,1,pi/4)
                beam(mid,wall-37,-314,15,5,15,elm,wood,1,pi/4)
                beam(mid,wall-33,-479,span*.38,7,52,red,wood,3)
                beam(mid,wall-40,-479,span*.34,9,37,pitch,wood,2)
            for side in (-1,1):
                beam(x+side*span*.24,wall-33,-184,span*.4,15,11,jade,lacquer)
        well_fern.grow(p,quarter,extent,wall)
enclosure()
joint('WellWater',(0,0,0))
add([(-1110,-865,0),(1110,-865,0),(1110,865,0),(-1110,865,0)],[(0,1,2,3)],colour('17474A'),'Water')
manifest,objects=export_meshes('SM_',out,sharp_angle=.66)
for name,m in manifest.items():
    print('JC_WELL_SOURCE',name,m['triangles'],m['slots'],m['bounds'])
    assert len(m['slots'])<=4
def repeat(name,places,z):
    original=objects[name]
    for i,(x,y,q) in enumerate(places):
        o=original
        if i:
            o=original.copy()
            scene.collection.objects.link(o)
        o.location=(x,-y,z)
        o.rotation_euler.z=-q*pi/2
repeat('WellLamp',lights,shelf)
repeat('WellBent',frames,0)
objects['WellWater'].location.z=pool
b.ops.object.camera_add(location=(-706,385,167))
cam=scene.camera=b.context.object
cam.rotation_euler=(V((260,-62,-370))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.angle=radians(80)
cam.data.clip_end=7000
scene.world=b.data.worlds.new('Lantern courtyard')
scene.world.color=(.118,.164,.197)
for x,y,q in lights:
    b.ops.object.light_add(type='POINT',location=(x+.0+sin(q*pi/2)*32,-y+cos(q*pi/2)*32,shelf+69))
    b.context.object.data.energy=12000
    b.context.object.data.shadow_soft_size=24
    b.context.object.data.color=(1,.43,.14)
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=2200
            v.region_3d.view_location=(0,0,-420)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
elif '--draft' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Well.blend'),compress=True)
