"""Gongji. A small through arch under the foot of each return flight, UE cm."""
from math import cos,sin,pi
from pathlib import Path
from random import Random
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from baijie import flight,geo,stone

rng=Random(6221)
flight('GongjiFlight',fillets=False)
base=len(geo.verts)


def block(a,b,z0,z1,r,tone):
    stone.box((0,(a+b)*.5,(z0+z1)*.5),(2*r,b-a,z1-z0),tone,'Stone',1.6)


def ashlar(outline,reach,dye,edge=1.25):
    # Extrude a counterclockwise YZ section along X. Recess the joints at
    # both mouths, leaving the inner vault continuous through the stair.
    cy,cz=(sum(c)/len(c) for c in zip(*outline))
    def ring(x,cut):
        return [(x,y+(cy-y)*cut,z+(cz-z)*cut) for y,z in outline]
    shade=geo.colour(dye)
    n=len(outline)
    def tint(i):
        return geo.value(shade,(.85,.55,1.07,.94)[min(i//n,3)])
    geo.solid([ring(-reach,.095),ring(-reach+edge,0),
               ring(reach-edge,0),ring(reach,.095)],tint,'Stone')


# Every base is tucked inside the first seven 470 x 60 cm collision boxes.
# The tallest gap here is 126 cm (player height 180 cm). Leave the rest open.
block(98,205,-709,-653,211,'7B796A')
block(198,263,-709,-622,212,'8D897B')
block(256,286,-709,-683.8,216,'797D70')
block(374,412,-709,-683.8,216,'797D70')
block(202,280,-706,-695,218,'6C7566')
block(380,414,-706,-695,218,'6C7566')
block(208,286,-692,-683.5,219,'999681')
block(374,411,-692,-683.5,219,'999681')

# Eleven radial voussoirs. Do not cap the opening with a dark face.
def radial(t,r):
    return (330-r*cos(t),-684+r*sin(t))


for k in range(11):
    a,b=k*pi/11,(k+1)*pi/11
    key=k==5
    radius=63 if key else 61
    ashlar([radial(a,44),radial(b,44),radial(b,radius),radial(a,radius)],
           221 if key else rng.uniform(216.5,218.5),
           'C4B799' if key else rng.choice(('ABA491','959584','B6AD99','A5A595')))
    # Inner haunches follow the outer face of each arch stone.
    l=radial(a,60.5)
    r=radial(b,60.5)
    ashlar([l,r,(r[0],-597),(l[0],-597)],211,'858678',.45)
block(244,270,-684,-603,213,'949280')
block(390,409,-684,-597,213,'95907B')
block(357,410,-603,-570,214,'858378')
block(247,359,-614,-594,214,'A19F90')
block(120,194,-702,-686,216,'7A8170')
assert all(abs(x)<=221 and 95<=y<=414 and -709<=z<=-570 for x,y,z in geo.verts[base:])

# Sloping edge stones follow the rise of all 25 treads. Each end stays
# within the old carved lip and above the underside of its collision box.
rail=len(geo.verts)
for side in (-1,1):
    def course(a,b,lo,hi,outer,tone):
        def section(y,t):
            u,v=231+t,outer-t
            h=-672+28*y/60
            # Counterclockwise in ZX for rings along +Y.
            points=[(side*x,y,h+z) for z,x in ((lo+t,u),(hi-t,u),(hi-t,v),(lo+t,v))]
            return points if side>0 else points[::-1]
        geo.solid([section(a,.75),section(a+1,0),section(b-1,0),section(b,.75)],
                  geo.colour(tone),'Stone')
    for a in range(0,1500,120):
        b=min(a+120,1500)
        course(a+.3,b-.3,-69,-44,235.1,rng.choice(('898779','938E7D','999580')))
        course(a+.6,b-.6,-65,-61,235.9,'BCB294')
        course(a+.6,b-.6,-52,-49,235.9,'B3AC96')
assert all(abs(x)<236 and -70 < z-(-672+28*int(y/60)) < -12 for x,y,z in geo.verts[rail:])

out=geo.root/'Saved/Gongji/mesh'
out.mkdir(parents=True,exist_ok=True)
master=geo.root/'Art/JinCi_Gongji.blend' if '--publish' in sys.argv else out/'study.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
manifest,objects=geo.export_meshes('SM_',out,sharp_angle=.78)
assert manifest['SM_GongjiFlight']['slots']==['Stone']
print('JC_GONGJI',manifest['SM_GongjiFlight'])
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
        area.spaces.active.region_3d.view_location=(207,-311,-641)
        area.spaces.active.region_3d.view_distance=475
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
