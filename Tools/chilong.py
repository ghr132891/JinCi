"""Eight carved timbers of Shengmu Hall. Work in court cm with an unchanged map pivot."""
from pathlib import Path
from math import sin,cos,pi,tau,sqrt
from random import Random
import sys
import bpy
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo
from yuzhao import Stonework
import chilong_head,chilong_feet

bays=(341,805,1280,1770)
pivot=(3220,0,150)
def coil(side,rank):
    y=side*bays[rank]
    high=rank==2 and side==1
    turns=(1.925,2.027,2.094,1.866)[rank]+.031*side
    def spine(t):
        phase=t
        if high:
            # Turn the breast forward under the raised forearm.
            phase=t/.875 if t<.746 else .85257+.14743*(1-(1-(t-.746)/.254)**3)
        angle=pi+side*((phase-1)*turns*tau+.114*sin(tau*2*t)+.071*sin(tau*3*t))
        axis=V((cos(angle),sin(angle),0))
        radius=3.14+16.36*sqrt(t)*(.975+.025*cos(tau*4*t))
        reach=42.+radius+1.81*sin(5*pi*t)+2.1*sin(tau*2*t)**2+18.5*t**13
        center=V((3220,y,262+t*358+5.1*sin(tau*2*t)))+axis*reach
        return center,axis,radius
    def frame(t):
        c,n,r=spine(t)
        f=(spine(min(1.,t+.0004))[0]-spine(max(0.,t-.0004))[0]).normalized()
        lateral=f.cross(n).normalized()
        return c,lateral.cross(f).normalized(),r,f,lateral
    return frame


def column(g,y,seed):
    """The bearing surface stays on the original z=150 landing."""
    rng=Random(seed)
    def turn(rows,base,slot='Stone',n=48):
        rings=[]
        for z,r in rows:
            ring=[]
            for i in range(n):
                a=tau*i/n
                w=r+.098*sin(7*a+.012*z)+.12*cos(19*a+.001*z+y)
                ring.append((3220+w*cos(a),y+w*sin(a),z))
            rings.append(ring)
        geo.solid(rings,geo.colour(base),slot)
    turn([(150,66),(153,69),(166,69),(169,68),(173,65)],'827E70',n=12)
    turn([(172,61),(175,65),(178,65),(182,62),(185,59),(192,54),
          (195,53),(198,51),(201,48)],'B8AC95')
    turn([(200,46),(202,49),(204,54),(207,55),(210,53),(212,51)],'C4BCA8')
    # Broad, shallow, fluted petals. Apex returns into the sloping stone.
    for k in range(16):
        a=tau*(k+.5)/16
        contours=[]
        for z,r,w,d in [(178,62,.153,1.9),(181,61,.174,3.4),(188,55.7,.165,4.),
                        (195,51,.117,3.5),(199,48,.051,2.4),(201,46,.01,.5)]:
            ring=[]
            for j in range(12):
                t=tau*j/12
                b=a+w*sin(t)
                u=r+d*cos(t)*(.83+.24*cos(6*t))
                ring.append((3220+u*cos(b),y+u*sin(b),z))
            contours.append(ring)
        geo.solid(contours,geo.value(geo.colour('B9AF9A'),rng.uniform(.89,1.014)),'Stone')
    turn([(211,48),(214,49),(224,49),(227,48),(228,45)],'433435','Cinnabar')
    turn([(226,45),(227,47),(230,47),(232,45)],'956239','Cinnabar')
    turn([(231,44),(249,44),(438,43.5),(590,42),(746,41),(873,39.6)],'9B422F','Cinnabar',64)
    turn([(772,42),(774,44),(790,44),(792,43)],'49443D','Cinnabar')
    turn([(832,41),(834,43),(846,43),(847,42)],'9E683B','Cinnabar')


def hide(g,frame,seed):
    # Cut each scale into two curving facets above the undercoat, starting
    # with dark pits. Edges overlap towards the tail, never towards the face.
    rng=Random(seed+73)
    def at(t):
        c,n,r,f,s=frame(t)
        return [c+(n*cos(tau*i/20)+s*sin(tau*i/20))*r for i in range(20)]
    geo.solid([at(j/120) for j in range(121)],geo.colour('6F4632'),'Carving')
    steps=78
    for i in range(steps):
        t=.029+.942*i/steps
        c,n,r,f,s=frame(t)
        h=(frame(t+.006)[0]-frame(t-.006)[0]).length
        for k in range(-5,6):
            theta=.426*(k+(.25 if i%2 else -.25))
            out=n*cos(theta)+s*sin(theta)
            across=out.cross(f)
            center=c+out*r
            def xy(a,b,z):
                return center+f*(a*h)+across*(b*r)+out*(z*r)
            lip=rng.uniform(.073,.1)
            pts=[xy(.74,0,-.115),xy(.31,.221,-.055),xy(-.21,.24,-.008),
                 xy(-.62,.174,lip*.5),xy(-.87,0,lip),xy(-.62,-.174,lip*.5),
                 xy(-.21,-.24,-.008),xy(.31,-.221,-.055),
                 xy(-.21,-.008,.126),xy(-.53,.003,.16),
                 xy(-.62,.162,-.159),xy(-.87,0,-.176),xy(-.62,-.162,-.159)]
            faces=[(0,1,8),(1,2,8),(2,3,9,8),(3,4,9),(4,5,9),(5,6,8,9),
                   (6,7,8),(7,0,8),(2,10,3),(3,10,11,4),(4,11,12,5),(5,12,6)]
            shade=rng.uniform(.766,1.075)*(1-.049*abs(k))
            patina=geo.colour(rng.choice(('AB7850','AF805A','AD794B','A6754F','99714E')))
            g.add(pts,faces,lambda j:geo.value(patina,shade*(.52 if j>7 else 1.09 if j in (3,4) else 1.)),'Carving')
    # A low, serrated ridge of flame-shaped lobes down the spine.
    for j in range(44):
        t=.033+.927*j/44
        c,n,r,f,s=frame(t)
        l=r*rng.uniform(.45,.81)
        for k in (-1,1):
            root=c+n*(r*.81)+s*(k*r*.146)
            path=[root+f*2,root+n*(l*.43)-f*.75,root+n*l-f*(l*.49)+s*(k*1.97),
                  root+n*(l*1.06)-f*(l*1.06)+s*(k*1.21)]
            g.tube(path,[r*.17,r*.165,r*.116,.14],rng.choice(('93623F','A3754D','BA8E60')),'Carving',5)
    c,n,r,f,s=frame(.013)
    for k in (-2,-1,0,1,2):
        line=[c+f*2,c-f*9+s*k*2+n*2,c-f*21+s*k*4+n*8,
              c-f*32+s*k*6+n*12,c-f*46+s*k*7+n*(7+cos(k)*4)]
        g.tube(line,[2.7,3.6,3.1,2.,.26],'A06C45' if k%2 else 'B17A55','Carving',7)


def studio():
    # A self-contained vertex-colour look for the editable master.
    camera=bpy.data.objects.new('Under the eaves',bpy.data.cameras.new('Carving study'))
    geo.scene.collection.objects.link(camera)
    geo.scene.camera=camera
    camera.location=(2638,536,493)
    camera.rotation_euler=(V((3120,334,569))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=42
    sun=bpy.data.lights.new('East',type='SUN')
    sun.energy=2.35
    key=bpy.data.objects.new('Morning light',sun)
    geo.scene.collection.objects.link(key)
    key.rotation_euler=V((1,.58,-1.27)).to_track_quat('-Z','Y').to_euler()
    geo.scene.world=bpy.data.worlds.new('Portico')
    geo.scene.world.color=(.43,.47,.52)
    for area in bpy.context.screen.areas:
        if area.type!='VIEW_3D':continue
        v=area.spaces.active
        v.overlay.show_overlays=False
        v.shading.color_type='VERTEX'
        v.shading.show_cavity=True
        v.clip_end=20000
        v.region_3d.view_location=(3190,0,515)
        v.region_3d.view_distance=3070
        v.region_3d.view_rotation=V((1,.23,.018)).to_track_quat('-Z','Y')


if __name__=='__main__':
    out=geo.root/'Saved/ChiLong/mesh'
    out.mkdir(parents=True,exist_ok=True)
    master=geo.root/'Art/JinCi_ChiLong.blend' if '--publish' in sys.argv else out/'study.blend'
    if '--publish' in sys.argv and master.exists():raise FileExistsError(master)
    for name in ('Stone','Carving','Cinnabar'):
        mat=geo.slots['Silk'].copy()
        mat.name=name
        geo.slots[name]=mat
    g=Stonework()
    for i,y in enumerate(sorted(list(bays)+[-d for d in bays])):
        side=1 if y>0 else -1
        rank=bays.index(abs(y))
        seed=7943+y
        geo.joint('ChiLong%02d'%(i+1),pivot)
        column(g,y,seed)
        frame=coil(side,rank)
        hide(g,frame,seed)
        chilong_feet.build(g,frame,side,rank,seed)
        chilong_head.build(g,frame(1.)[0],side,rank,seed)
    info,objects=geo.export_meshes('SM_',out,sharp_angle=1.01)
    studio()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    print('JC_CHILONG_SOURCE',sum(m['triangles'] for m in info.values()),master)
