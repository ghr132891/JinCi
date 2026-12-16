"""Rock shelves and water plantain in the eight recessed sides of the court."""
from math import cos, sin, pi, tau, hypot
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import tingpu as plants
from tingying_shore import _frame

geo=plants.geo


def bedding(u,d,length,width,height):
    # Preserve layers around each individual piece, including the exposed ends.
    n=12
    corners=[(i*tau/n+rng.uniform(-.11,.11),rng.uniform(.88,1.09)) for i in range(n)]
    tilt=rng.uniform(-.13,.13)
    rings=[]
    for z,rad in ((-.34,.78),(.05,1.),(.36,.95),(.43,.88),(.50,.94),(.82,.85),(1.,.64)):
        band=[]
        for angle,r in corners:
            x=cos(angle)*r
            y=sin(angle)*r
            band.append(point(u+length*(x*rad+.093*z),d+width*(y*rad-.21*z),
                              -700+height*(z+tilt*x+rng.uniform(-.024,.024))))
        rings.append(band)
    stone=geo.colour(rng.choice(('716F63','7C8277','777D6B','807D69','656F68','868579')))
    crown=geo.colour(rng.choice(('898D64','7B845A','74804E','939079','8F9373')))
    tones=(.49,.77,.53,.66,.88,1.)
    def shade(i):
        if i==n*6: return geo.value(stone,.38)
        if i>n*6: return crown
        return geo.value(stone,tones[i//n]*rng.uniform(.94,1.06))
    geo.solid(rings,shade,'Stone')


def plantain(u,d,size):
    # New leaves curl inward. Older ones droop over stones and lose green.
    for k in range(9):
        a=-1.48+2.96*((.618034*k)%1)
        length=size*rng.uniform(.67,1.11)
        width=length*rng.uniform(.084,.152)
        side=Vector(point(1,0,0))-Vector(point(0,0,0))
        inward=Vector(point(0,1,0))-Vector(point(0,0,0))
        aim=side*sin(a)+inward*cos(a)
        across=side*cos(a)-inward*sin(a)
        up=Vector((0,0,1))
        root=Vector(point(u+rng.uniform(-4,4),d+rng.uniform(-2,2),-702.5))
        reach=.27+.078*k
        twist=rng.uniform(-.95,.95)
        dye=geo.colour(rng.choice(('779755','8CA74B','769853','659162','8AAB63')
                                 if k<7 else ('8B8449','A19355','8B9145')))
        v,uv,faces=[],[],[]
        for j,(t,w) in enumerate(((0,.045),(.26,.055),(.37,.16),(.47,.69),(.61,1),(.76,.82),(.9,.44),(1,.045))):
            mid=root+length*(aim*reach*t*t+up*(1.25*t-.79*reach*t**3)+across*twist*.16*sin(pi*t)*t)
            for s in (-1,0,1):
                v.append(mid+width*w*(across*s*cos(twist*t)+up*(s*sin(twist*t)+(.26 if not s else -.06))))
                uv.append((2.5+.5*s,t))
            if j:
                i=(j-1)*3
                faces.extend(((i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4)))
        start=len(geo.faces)
        geo.add(v,faces,lambda f:geo.value(dye,(.34+.054*f)*(1.09 if f%2 else .89)),'Leaf')
        for j,face in enumerate(faces):
            plants.corners[name][start+j]=[uv[i] for i in face]


def seam(at,scale):
    rock=rng.uniform(53,86)*scale
    bedding(at,42,rock,34*scale,rng.uniform(21,39)*scale)
    for sign in (-1,1):
        bedding(at+sign*rock*.93,51,rock*.59,24*scale,rng.uniform(12,23)*scale)
        x,y,_=point(at+sign*rock*rng.uniform(.62,1.23),63,0)
        plants.tuft(x,y,scale*rng.uniform(28,48),flow)
    plantain(at+rock*rng.uniform(-.7,.7),69,scale*rng.uniform(45,70))
    for _ in range(4):
        x,y,_=point(at+rng.uniform(-1.8,1.8)*rock,rng.uniform(69,91),0)
        plants.rosette(x,y,flow)
    for _ in range(18):
        x,y,_=point(at+rng.uniform(-2.,2.)*rock,50+abs(rng.gauss(0,31)),0)
        r=rng.uniform(3,17)*scale
        plants.pebble(x,y,r,r*rng.uniform(.35,.84))


out=geo.root/'Saved/Shixi/mesh'
out.mkdir(parents=True,exist_ok=True)
master=geo.root/'Art/JinCi_Shixi.blend' if '--publish' in sys.argv else out/'study.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
for i in range(8):
    name='Shixi'+str(i)
    plants.part=name
    plants.corners[name]={}
    geo.joint(name,(0,0,0))
    point=_frame(i//2)
    flow=(i//2)*pi/2+pi
    rng=plants.rng=Random(90132+i)
    sign=(-1,1)[i%2]
    for a,b in ((1070,1240),(1410,1640),(1750,1980),(2160,2350),(2500,2700)):
        seam(sign*rng.uniform(a,b),rng.uniform(.57,1.12))
    assert all(850<min(abs(x),abs(y)) and 2780<max(abs(x),abs(y))<3005 and
               -724<z<-580 and hypot(x-1450,y-2130)>600 and hypot(x-1720,y+1900)>700
               for x,y,z in geo.verts),name
    print(name,len(geo.verts),min(p[2] for p in geo.verts),max(p[2] for p in geo.verts))
manifest,objects=geo.export_meshes('SM_',out,sharp_angle=.96,
                                  corner_uv=lambda part,index:plants.corners[part].get(index))
assert all(set(item['slots'])=={'Stone','Leaf'} for item in manifest.values())
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
        area.spaces.active.region_3d.view_location=(1420,2925,-667)
        area.spaces.active.region_3d.view_distance=642
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
