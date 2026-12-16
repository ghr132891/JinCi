"""Matted water weeds and gravel at four submerged stair feet. UE centimetres."""
from math import cos,sin,tau,pi,hypot
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo

for label in ('Leaf','Stone'):
    geo.slots[label]=geo.slots['Silk'].copy()
    geo.slots[label].name=label
corners={}
rng=Random(10809)


def pebble(x,y,r,h):
    # Irregular rings leave a flattened contact patch buried in the wet silt.
    n=8 if r>=11 else 6
    phi=rng.random()*tau
    squash=rng.uniform(.50,.94)
    lip=[rng.uniform(.87,1.12) for i in range(n)]
    rings=[]
    for z,s in [(-.50,.71),(.12,1.),(.74,.77),(1.,.43)]:
        ring=[]
        for i in range(n):
            a=tau*i/n
            u=r*s*lip[i]*cos(a)+.12*r*z
            v=r*s*lip[i]*sin(a)*squash
            ring.append((x+u*cos(phi)-v*sin(phi),y+v*cos(phi)+u*sin(phi),
                         -700+h*(z+rng.uniform(-.075,.075))))
        rings.append(ring)
    dye=geo.colour(rng.choice(('A8A18A','8A877B','989071','767D75','928C7E','7D8475','B3AB95')))
    geo.solid(rings,lambda f:geo.value(dye,[.53,.82,1.,1.03][min(f//n,3)]),'Stone')


def blade(root,a,reach,rise,width,twist,age):
    # Narrow strips have a raised central rib, a curved spine and a rolled tip.
    # Root t=0 maps to V=1 in UE. TaitingLeaf keeps the base motionless.
    along=Vector((cos(a),sin(a),0))
    side=Vector((-sin(a),cos(a),0))
    up=Vector((0,0,1))
    verts,uv,faces,dyes=[],[],[],[]
    color=geo.colour(rng.choice(('9B8748','A99B59','B2A163') if age else
                                ('719947','85A554','739B63','91B46C','99AE50','A3BE6E','6A8848')))
    bend=rng.uniform(-.28,.28)*reach
    fall=rng.uniform(.08,.53) if age else rng.uniform(.32,.94)
    samples=(0.,.16,.29,.39,.47,.54,.61,.68,.77,.86,.94,1.) if rise>19 else (0.,.23,.40,.53,.64,.79,.93,1.)
    for j,t in enumerate(samples):
        height=rise*(sin(t*pi*.96)*.69+fall*t)
        mid=root+along*(reach*t**1.53)+side*(bend*sin(pi*t)*t)+up*height
        across=side*cos(twist*t)+up*sin(twist*t)*.72
        r=width*(.52+.53*sin(pi*t))*(1.-.96*t**3)
        # Fold along the midrib, without facing the camera.
        for s in (-1,0,1):
            p=mid+across*(r*s)+up*(r*(.26 if s==0 else -.11))
            verts.append(tuple(p))
            uv.append((.5+.5*s,t))
        if j:
            for k in (0,1):
                i=3*(j-1)+k
                faces.append((i,i+1,i+4,i+3))
                dyes.append(geo.value(color,(.42+.62*t)*(.81 if k else 1.05)))
    first=len(geo.faces)
    geo.add(verts,faces,dyes.__getitem__,'Leaf')
    for j,face in enumerate(faces):
        corners[part][first+j]=[uv[i] for i in face]


def tuft(x,y,size,flow):
    root=Vector((x,y,-702.4))
    count=rng.randint(11,16) if size>28 else rng.randint(7,11)
    for k in range(count):
        age=k<3
        a=flow+rng.uniform(-1.35,1.35) if age else flow+tau*k/count
        reach=size*rng.uniform(.74,1.46) if age else size*rng.uniform(.26,1.04)
        height=size*rng.uniform(.24,.58) if age else size*rng.uniform(.59,1.18)
        blade(root+Vector((rng.uniform(-4,4),rng.uniform(-4,4),0)),a,reach,height,
              rng.uniform(1.12,2.72),rng.uniform(-1.5,1.5),age)


def rosette(x,y,bearing,*,emit=True):
    # Low cupped leaves on the damp fringe. The central ridge and lifted
    # margins pick up light separately as the player circles a clump.
    for k in range(rng.randint(6,10)):
        a=bearing+k*2.39996
        along=Vector((cos(a),sin(a),0))
        across=Vector((-sin(a),cos(a),0))
        start=Vector((x,y,-701.6))
        length=rng.uniform(9,21)
        height=rng.uniform(5,15)
        width=rng.uniform(2.6,5.2)
        tilt=rng.uniform(-.62,.62)
        dye=geo.colour(rng.choice(('4F804F','799548','8DAB5F','6A9449','598361','A7A552')))
        if not emit: continue  # retain the layout random stream for later stones and reeds
        verts,faces,uv=[],[],[]
        for j,(t,w) in enumerate(((0,.08),(.35,.33),(.63,.92),(.83,.84),(1.,.07))):
            z=height*(.73*sin(pi*.84*t)+.45*t)
            axis=start+along*t*length+Vector((0,0,z))
            for s in (-1,0,1):
                verts.append(tuple(axis+across*width*w*s+Vector((0,0,(.86 if s==0 else tilt*s)*w))))
                uv.append((2.5+.5*s,t))
            if j:
                i=(j-1)*3
                faces.extend([(i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4)])
        first=len(geo.faces)
        geo.add(verts,faces,lambda i:geo.value(dye,.54+.073*i),'Leaf')
        for j,face in enumerate(faces):
            corners[part][first+j]=[uv[i] for i in face]


def pocket(x0,y0,sign,away,depth,scale,understory=None):
    x=x0+sign*(236+away)
    y=y0* (1810-depth)
    for _ in range(11):
        r=rng.uniform(7,25)*scale
        pebble(x+sign*rng.uniform(-15,22),y+rng.uniform(-59,59)*scale,r,r*rng.uniform(.41,.89))
    for _ in range(19):
        r=rng.uniform(2.1,8.7)
        pebble(x+sign*rng.uniform(-12,65),y+rng.uniform(-107,107)*scale,r,r*rng.uniform(.29,.73))
    flow=-y0*pi*.5+rng.uniform(-.48,.48)
    for j in range(5):
        off=rng.uniform(-65,65)*scale
        radius=rng.uniform(34.,51.) if j<2 else rng.uniform(15.,32.)
        tuft(x+sign*rng.uniform(-12,31),y+off,scale*radius,flow)
    starts=[]
    for j in range(8):
        off=rng.uniform(-93,93)*scale
        starts.append((x+sign*rng.uniform(-22,58),y+off))
        rosette(*starts[-1],flow,emit=understory is None)
    if understory:
        understory(starts,x,y,flow,sign,scale)
    # A lighter scatter of washed shoots leaning towards the bridge.
    for j in range(3):
        off=scale*rng.uniform(66.,142.)
        tuft(x+sign*rng.uniform(-17,48),y-y0*off,rng.uniform(12,23),flow)


def build(edition='Tingpu',understory=None):
    global part
    out=geo.root/'Saved'/edition/'mesh'
    out.mkdir(parents=True,exist_ok=True)
    master=geo.root/'Art'/f'JinCi_{edition}.blend' if '--publish' in sys.argv else out/'study.blend'
    if '--publish' in sys.argv and master.exists():
        raise FileExistsError(master)
    for i,(sx,sy) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
        part=edition+str(i)
        corners[part]={}
        geo.joint(part,(0,0,0))
        x=1450*sx
        for sign in (-1,1):
            # Leave room for the rubbing desk at (1720,-1900).
            nearDesk=i==2 and sign==1
            first=199 if nearDesk else rng.uniform(31,139)
            pocket(x,sy,sign,35,first,rng.uniform(.89,1.12),understory)
            pocket(x,sy,sign,rng.uniform(27,56),rng.uniform(317,472),rng.uniform(.52,.81),understory)
        assert all(abs(px-x)>200 and -718<pz<-607 and hypot(px-1720,py+1900)>140
                   for px,py,pz in geo.verts),part
    manifest,objects=geo.export_meshes('SM_',out,sharp_angle=.87,
                                     corner_uv=lambda name,index:corners[name].get(index))
    assert all(set(item['slots'])=={'Stone','Leaf'} for item in manifest.values())
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='VERTEX'
            area.spaces.active.region_3d.view_location=(1450,1610,-680)
            area.spaces.active.region_3d.view_distance=721
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)


if __name__=='__main__':
    build()
