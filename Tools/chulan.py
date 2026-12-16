"""A single grey-tiled cap for the drained court arch. Local centimetres."""
import sys
from math import sin, cos, pi
from pathlib import Path
from random import Random
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo

rng=Random(10377)
geo.slots['Stone']=geo.slots['Silk'].copy()
geo.slots['Stone'].name='Stone'
geo.joint('Chulan',(0,0,0))


def lift(x):
    return 19*(abs(x)/268)**6


def slope(y):
    return 5.1+26.7*(1-abs(y)/72)**1.56


def slab(a,b,y0,y1,h0,h1,tone):
    def band(h):
        return [(x,y,h) for x,y in ((a,y0),(b,y0),(b,y1),(a,y1))]
    geo.solid([band(h0),band(h1)],geo.colour(tone),'Stone')


# Conceal the original flat lintel even from a high angle. The tiled eave
# rises at the corners while its undercourse stays seated on the arch.
slab(-244,244,-46,46,-2,5,'555C54')
for k in range(-17,17):
    left,right=k*15,(k+1)*15
    def profile(x):
        return [(x,y,z) for y,z in ((-59,1+lift(x)),(59,1+lift(x)),
                                     (59,5+lift(x)),(39,11+lift(x)),(21,19+lift(x)),
                                     (0,30+lift(x)),(-21,19+lift(x)),(-39,11+lift(x)),(-59,5+lift(x)))]
    geo.solid([profile(left),profile(right)],geo.colour('444C49'),'Stone')


def tile(x,sign,start,end,cap):
    # Closed arch cross sections, long axis +Y. The overlap is a separate lip.
    r=4.95 if cap else 8.55
    def ring(d,lip):
        out=[]
        for lower in (False,True):
            for j in (range(7) if not lower else range(6,-1,-1)):
                theta=(.5-j/6)*pi*.91
                u=x+r*sin(theta)
                arch=4.65*cos(theta)+3 if cap else 3.7*(1-cos(theta))
                z=slope(d)+lift(u)+arch+lip-(1.65 if lower else 0)
                out.append((u,sign*d,z))
        return out if sign<0 else out[::-1]
    tint=geo.colour(rng.choice(('68797A','75817E','657473','536768','7E8580','5D6F72')))
    geo.solid([ring(start,.4),ring(end-2.1,0),ring(end-.45,.3),ring(end,-.25)],
              lambda i:geo.value(tint,.64 if i>=42 else .88 if i>=28 else 1.),'Stone')


for sign in (-1,1):
    for i in range(-17,18):
        x=i*15
        for a,b in ((1,24),(23,46),(45,68)):
            if i<17:
                tile(x+7.5,sign,a,b,False)
            tile(x,sign,a,b+2,True)
        z=slope(70)+lift(x)+2.8
        # An end disc, raised rim and central boss on each roll.
        color=geo.colour(rng.choice(('8B9284','7C8981','8C937B')))
        geo.tube([(x,sign*y,z) for y in (67,69.8,71,71.7)],[4.4,5.6,5.6,4.9],color,'Stone',12)
        geo.tube([(x,sign*y,z) for y in (71,72.4)],[2.35,1.65],geo.value(color,.66),'Stone',10)
    for y,z,w,tone in ((58,2,3.8,'635944'),(62,4.8,2.1,'A78B54')):
        geo.tube([(x,sign*y,z+lift(x)) for x in range(-255,256,15)],w,geo.colour(tone),'Stone',8)

for z,r,c in ((32,9,'404F50'),(39,7,'78847F'),(45,3,'A7986D')):
    geo.tube([(x,0,z+lift(x)) for x in range(-260,261,10)],r,geo.colour(c),'Stone',10)
for sign in (-1,1):
    path=[(sign*x,0,z) for x,z in ((229,43),(249,51),(259,58),(264,67),(264,76),(259,80),(254,76))]
    geo.tube(path,[9,11,10,8,6,4,2],geo.colour('818F7D'),'Stone',10)
    geo.tube([(sign*x,0,34+lift(x)) for x in (236,240,245)],[10,12,10],geo.colour('B09562'),'Stone',12)

out=geo.root/'Saved/Chulan/mesh'
out.mkdir(parents=True,exist_ok=True)
master=geo.root/'Art/JinCi_Chulan.blend' if '--publish' in sys.argv else out/'study.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
manifest,objects=geo.export_meshes('SM_',out,sharp_angle=.84)
assert manifest['SM_Chulan']['slots']==['Stone']
assert all(abs(x)<275 and abs(y)<74 and -4<z<90 for x,y,z in geo.verts)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
        area.spaces.active.region_3d.view_distance=720
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
