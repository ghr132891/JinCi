"""Spring prologue. Backlit shadow player, rubbing lectern and courtyard cypress.
Blender -b --factory-startup --python-exit-code 1 -P Tools/prelude.py -- --preview
Use --publish only for first creation of the artist file.
"""
from pathlib import Path
import sys
import bpy as b
from math import sin, cos, pi, tau, radians
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (scene, slots, colour, value, gilt, joint, add, solid, loom, ell,
    tube, braid, smooth, plaque, parts, export_meshes)
out=root/'Saved/Prelude'
out.mkdir(exist_ok=True,parents=True)
reef,patina=map(colour,['256361','194446'])
for name,metal,rough,glow in [('Inlay',.05,.38,.83),('Carving',.33,.51,0),('Bark',0,.82,0),('Spray',0,.77,0)]:
    mat=b.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    vc=nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Col'
    vc.location=(-285,240)
    bs=nodes.get('Principled BSDF')
    mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if glow:
        mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=glow
    slots[name]=mat

def block(x,y,z,d,w,h,c,m='Carving',r=1.2,angle=0):
    # Chamfered stone or metal casting. Rotation about +X.
    d,w,h=d/2,w/2,h/2
    r=min(r,min(d,w,h)*.42)
    rings=[]
    for v,l in [(-h,r),(-h+r,0),(h-r,0),(h,r)]:
        a,f=d-l,w-l
        rings.append([(x+u,y+j*cos(angle)-v*sin(angle),z+v*cos(angle)+j*sin(angle)) for u,j in
              [(-a+r,-f),(a-r,-f),(a,-f+r),(a,f-r),(a-r,f),(-a+r,f),(-a,f-r),(-a,-f+r)]])
    solid(rings,c,m)

from mathutils.geometry import tessellate_polygon
from random import Random
# Paper is drawn in stage coordinates (to the viewer's right, up). The
# costume is made of separate rimmed sheets with physical gaps between them.
black,night,blue,ocean,malachite,green,ice,ivory,ochre,honey,scarlet,plum,peach,pink,cream=map(colour,
    '23151B 132C47 1B5574 067986 07877E 48B48E 86D8C5 F9DEA0 C37829 F4C161 CC3420 831E28 EE9771 E94D46 FFF1C8'.split())

def xy(x,y,z):return (x,-y,z)
def pen(x,line,c=black,r=.5,m='Carving',loop=False):
    q=[xy(x,*pt) for pt in line]
    tube(q+[q[0]] if loop else q,r,c,m,5,loop)
def sheet(x,line,c,m='Inlay',edge=.49,border=black,width=.72):
    # Concave clipped ends on the sleeves and headdress.
    q=[V((u,v,0)) for u,v in line]
    if sum(a.x*d.y-d.x*a.y for a,d in zip(q,q[1:]+q[:1]))<0:q.reverse()
    n=len(q)
    tris=tessellate_polygon([q])
    if not isinstance(tris[0][0],int):tris=[tuple(q.index(p) for p in f) for f in tris]
    face=[f[::-1] for f in tris]+[tuple(n+j for j in f) for f in tris]
    face+=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    add([(x-t,-p.x,p.y) for t in [0,width] for p in q],face,
        lambda i:c if i<2*len(tris) else value(c,.42),m)
    if edge:pen(x+.02,line,border,edge,loop=True)

def band2(x,a,d,c,edge=.29,border=black,loop=False,m='Inlay',width=.7):
    assert len(a)==len(d)
    n=len(a)
    start=[a[0],a[1],d[1]]
    if sum(f[0]*g[1]-f[1]*g[0] for f,g in zip(start,start[1:]+start[:1]))>0:a,d=d,a
    fs=[]
    for i in range(n if loop else n-1):
        j=(i+1)%n
        fs.extend([(i,j,j+n,i+n),(i+2*n,i+3*n,j+3*n,j+2*n),
                   (i,i+2*n,j+2*n,j),(i+n,j+n,j+3*n,i+3*n)])
    if not loop:fs.extend([(0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)])
    add([xy(x-t,*p) for t in [0,width] for p in a+d],fs,lambda i:c if i%4<2 else value(c,.38),m)
    if edge:
        for path in [a,d]:pen(x+.06,path,border,edge,loop=loop)

def oval(y,z,w,h,a=0,n=16):
    return [(y+w*cos(t)*cos(a)-h*sin(t)*sin(a),z+w*cos(t)*sin(a)+h*sin(t)*cos(a))
            for t in [i*tau/n for i in range(n)]]
def petal(x,y,z,w,h,a,c,pierce=False,edge=.23):
    def outline(size):
        return [(y+size*(w*u*cos(a)+h*v*sin(a)),z+size*(h*v*cos(a)-w*u*sin(a))) for u,v in
               [(0,-1),(-.78,-.46),(-1,.06),(-.72,.48),(0,1),(.72,.48),(1,.06),(.78,-.46)]]
    if pierce:band2(x,outline(1),outline(.53),c,edge,loop=True)
    else:sheet(x,outline(1),c,edge=edge,width=.43)
def pin(x,y,z,r):
    for t,f,c,m in [(0,1,black,'Carving'),(.19,.86,honey,'Bronze'),(.43,.54,scarlet,'Inlay'),(.66,.29,ivory,'Inlay')]:
        ell(xy(x+t,y,z),(r*.17,r*f,r*f),c,m,10,4)
def rosette(x,y,z,r,c,count=6):
    for j in range(count):
        a=tau*j/count
        petal(x,y+.58*r*sin(a),z+.58*r*cos(a),r*.275,r*.48,a,c,False,0)
    pin(x+.15,y,z,r*.37)
def tendril(x,y,z,r,a,c,rad=.48):
    pen(x,[(y+cos(a+i*.4)*r*(1-i/23),z+sin(a+i*.4)*r*(1-i/23)) for i in range(20)],
        c,[rad*(1-i/27) for i in range(20)],'Inlay')
def ribbon(x,coords,c):
    p=[V((y,z)) for y,z,w in coords]
    sides=[]
    for sign in (-1,1):
        line=[]
        for i,v in enumerate(p):
            a=p[min(i+1,len(p)-1)]-p[max(0,i-1)]
            line.append(tuple(v+V((-a.y,a.x)).normalized()*coords[i][2]*sign))
        sides.append(line)
    band2(x,*sides,c,.35,black)
    pen(x+.16,[((a[0]+3*d[0])/4,(a[1]+3*d[1])/4) for a,d in zip(*sides)],honey,.34,'Inlay')

joint('Paper',(0,0,0))
# A low dance stride with velvet slippers and upturned toes.
for s in [-1,1]:
    a=4*s-2
    sheet(-2,[(a-3,23),(a+6,22),(a+7,8),(a+1,6),(a-3,10)],ivory)
    sheet(-1,[(a-5,8),(a-2,11),(a+5,7),(a+13,7),(a+16,10),(a+15,4),(a+10,2),(a-5,2)],plum)
    pen(-.85,[(a-5,3),(a+8,3),(a+14,5)],honey,.62,'Inlay')
    petal(-.64,a+7,5.8,1.24,3.5,1.75,scarlet)
# Rose and saffron silk streamers seen through the cut work.
ribbon(-3.75,[(-12,123,2),(-31,122,4),(-42,111,4),(-48,86,3),(-58,65,3.2),(-73,55,3),(-83,57,.3)],scarlet)
ribbon(-3.65,[(-10,137,1.7),(-29,145,3),(-40,144,3),(-53,132,2.7),(-61,130,2),(-72,136,.3)],honey)
ribbon(-3.5,[(-13,94,2),(-28,74,4),(-36,50,4.5),(-50,35,4),(-66,34,.4)],ocean)

# Six open skirt gores with carved lotus ribs and a double row of punched drops.
def gore(u,t):
    return (-4+u*(15+25*t)-6*sin(pi*t)-4*t*t,96-80*t-5*t*cos(u*pi*.62)+2*u*t)
def arc(t,n=22):return [gore(2*i/n-1,t) for i in range(n+1)]
band2(-1.5,arc(.96),arc(1.06),night,.56)
for i in range(6):
    a=i/3-1
    mid=a+1/6
    seq=[0,.13,.29,.41,.59,.73,.9,.96]
    l=[gore(a+f,t) for t,f in zip(seq,[0,0,.024,.05,.028,.067,.04,0])]
    r=[gore(a+1/3-f,t) for t,f in zip(seq,[0,0,.024,.05,.028,.067,.04,0])]
    band2(-1,l,r,[blue,ocean,night,malachite,blue,ocean][i],.51)
    for t in [.4,.58,.74,.88]:
        y,z=gore(mid,t)
        petal(-.45,y,z,1.35+2.4*t,5.4,-mid*.4,[green,ice,honey,ice][round((t-.4)*6)],False,.21)
        petal(-.25,y,z,1.25,2.8,-mid*.4,night,False,0)
    y,z=gore(mid,.97)
    tendril(-.3,y,z+1,3,0,honey)
for t in [.95,1.015,1.055]:pen(-.25,arc(t),honey,.56,'Inlay')
for i in range(7):
    u=i/3-1
    pen(-.3,[gore(u,t/12) for t in range(13)],black,.69)
    pen(-.09,[gore(u,t/12) for t in range(13)],honey,.35,'Inlay')
# A soft central apron carries the spring emblem.
sheet(.27,[(-16,93),(9,93),(14,65),(11,48),(-3,35),(-21,48),(-22,68)],night)
pen(.52,[(-14,91),(-20,68),(-19,49),(-3,38),(9,50),(11,67),(7,91)],honey,.73,'Inlay')
for i in [-1,1]:
    pen(.83,[(-4+i*v,z) for v,z in [(1,45),(5,51),(6,56),(3,63),(1,68)]],green,1.2,'Inlay')
    petal(.92,-4+i*6,72,3.6,10,i*.64,malachite)
    petal(1,-4+i*8,66,2.8,7.7,i*1.09,ice)
    tendril(1,-4+i*7,54,3.77,-1.1*i,honey,.72)
petal(1,-4,76,4.17,9,0,scarlet)
petal(1.15,-4,75,1.8,5,0,honey,False,0)
ribbon(.1,[(-13,96,2),(-27,77,3.9),(-36,51,2.65),(-42,26,3.9),(-56,13,.13)],scarlet)

# Raised arm, bent elbow and hanging water sleeve on the far side of the silhouette.
sheet(-2.9,[(9,126),(20,128),(39,117),(48,120),(48,99),(39,90),(30,91),(15,103)],blue)
sheet(-2.15,[(35,108),(36,116),(53,141),(69,127),(68,94),(60,81),(49,73),(41,76),(46,92)],ocean)
for i,c in enumerate([green,honey,night]):
    pen(-1.9,[(39+i*1.8,117-i),(55+i*1.6,135-i),(66-i*.9,126-i),(64-i,95),(58,83+i),(49,77+i)],c,.74,'Inlay')
for i in range(3):petal(-1.7,56+sin(i)*2,111-i*9,2.64,5,.18,ivory)
sheet(-1.34,[(50,138),(55,145),(73,132),(68,124)],plum)
pen(-1.22,[(53,139),(69,127)],honey,1.02,'Inlay')
pin(-.86,38,110,3.58)
# Open hand curling upwards in a theatre gesture.
sheet(-1.7,[(57,143),(61,149),(62,156),(63,158),(64,157),(64,152),(66,151),(73,159),(75,159.6),(75,157.7),(70,151),(71,150.4),(78.3,155.7),(80,155.4),(79.3,153.9),(72,147.7),(72.3,147.1),(79,151),(80.5,150.6),(79.7,149.3),(73,144.3),(73,143.5),(78.5,145),(79.1,144.1),(77.5,142.8),(70,139.2),(66,137)],ivory,edge=.42)
pen(-1.4,[(61,143),(66,145),(67,150)],ochre,.49)
petal(-1.28,71,144.5,.75,4,1.06,peach,False,0)
# Near arm points toward the pool. The free loops project past the solid elbow.
sheet(.59,[(-15,128),(-26,127),(-39,115),(-40,102),(-31,95),(-18,95),(-9,113)],blue)
sheet(1.17,[(-33,113),(-45,110),(-63,93),(-52,79),(-53,64),(-63,49),(-53,46),(-40,53),(-29,70),(-22,98)],malachite)
pen(1.49,[(-33,108),(-43,105),(-57,92),(-47,80),(-50,63),(-57,51),(-41,57),(-32,72),(-26,97)],honey,.81,'Inlay')
sheet(1.74,[(-66,96),(-56,83),(-51,75),(-47,80),(-61,101)],plum)
pen(1.8,[(-62,96),(-51,81)],honey,.85,'Inlay')
rosette(1.61,-38,86,7.42,ice)
tendril(1.87,-39,72,5.52,1.94,honey,.73)
sheet(1.27,[(-61,91),(-70,87),(-80,84),(-82,82),(-77,81),(-69,83),(-72,79),(-77,74),(-76,72),(-70,75),(-62,82),(-58,82),(-55,84)],ivory,edge=.42)
pen(1.46,[(-61,87),(-66,84),(-69,83)],ochre,.4)
pin(2.08,-33,106,3.65)

# Crossed collar, engraved shoulders and joint rivets.
sheet(.92,[(-14,91),(-19,107),(-22,121),(-16,131),(-7,135),(9,134),(19,125),(20,115),(13,106),(8,92)],night)
sheet(1.44,[(-15,127),(-9,132),(15,111),(8,97),(-11,98),(-4,111)],malachite)
for side in [-1,1]:
    pen(1.65,[(side*15,127),(-3+side*7,118),(-1,112),(-2-side*9,101)],ivory,1.31,'Inlay')
    pen(1.69,[(side*17,126),(-3+side*8,116),(-1,110),(-2-side*9,99)],honey,.59,'Inlay')
    pin(2,side*18,122,3.26)
sheet(2,[(-18,99),(12,99),(11,90),(-19,90)],plum)
for z in [91,98]:pen(2.17,[(-18,z),(11,z)],honey,.53,'Inlay')
pin(2.4,-3.6,94.5,5.84)
petal(3.8,-3.6,95,2.54,4.03,0,ice,False,.41)
# Open cut silhouette of the swept hair, temple flowers and tassels.
sheet(.03,[(-11,148),(-9,136),(-12,132),(-2,122),(7,130),(4,143)],ivory)
sheet(.32,[(-8,135),(-20,140),(-24,152),(-19,166),(-10,173),(10,169),(15,162),(8,149),(-1,141)],black,'Carving')
band2(-.54,oval(-23,160,13,10),oval(-23,160,7.8,5.5),night,.56,loop=True)
pen(.22,oval(-23,160,10.66,7.7),honey,.61,'Inlay',True)
sheet(.86,[(-9,148),(-10,158),(-5,165),(9,165),(14,161),(14,156),(19,149),(15,148),
           (15,146),(14,145),(15,144),(13,143),(12,140),(9,138.8),(2,140),(-5,144)],ivory,edge=.55)
sheet(1.16,[(-12,142),(-13,163),(-5,170),(12,166),(14,162),(4,164),(-3,161),(-6,155),(-6,145)],black,'Carving',edge=.24)
# Single long eye, sloping brow, carmine lips, blush and ear.
sheet(1.52,[(-1,157),(4,158.8),(11.9,158.1),(6.2,157.9),(1.2,156)],black,'Carving',edge=0)
sheet(1.56,[(-.6,155.4),(3,154.4),(8,154.3),(11.3,152.2),(6.3,151.4),(3.7,152)],black,'Carving',edge=0)
petal(1.75,6.72,153,.61,2.42,1.61,cream,False,0)
ell(xy(1.95,8,153),(.23,.85,1.01),black,'Carving',8,4)
petal(1.61,2,149,1.21,3,1.19,peach,False,0)
sheet(1.78,[(8,145.7),(13.4,146.2),(15,145.9),(13.5,144.9),(14.3,144),(11.7,144.2)],scarlet,edge=.12)
pin(1.73,-6.2,148,2.28)
pen(1.86,[(-6.2,148),(-6.6,141),(-5.5,138)],honey,.5,'Inlay')
petal(2.02,-5.6,137.6,1.8,3.25,.19,scarlet)
for i in range(3):
    y=-27+i*4.15
    h=124+i*5
    pen(.81,[(y,158),(y-1,146),(y,h)],honey,.53,'Inlay')
    for j in range(4):ell(xy(.97,y-.33,h+j*3.8),(.68,1.08,1.17),[scarlet,honey][j%2],'Inlay',7,4)
    petal(1.04,y,h-3,1.51,3.33,.05,ice)
# Hollow crown filigree and four projecting pheasant plumes.
for i in range(7):
    a=(i-3)*.36
    petal(.13,-3+21*sin(a),158+23*cos(a),4,11.73,a,[scarlet,green,honey][i%3],True,.38)
    ell(xy(.28,-3+33*sin(a),158+33*cos(a)),(1,1.62,1.62),ivory,'Inlay',9,5)
for i in range(2):
    path=[(-11,165),(-19,179+i*3),(-29,186+i*4),(-42,188+i*4),(-57,184+i*3),(-67,175+i*1)]
    pen(-.54-i*.1,path,[green,honey][i],.95,'Inlay')
    petal(-.5,-68-i*2.3,174+i,2.6,7,.69,[scarlet,malachite][i],True)
for k in range(5):
    a=(k-2)*.51
    rosette(1.04,-3+19*sin(a),154+15*cos(a),5.04,[scarlet,honey,ice][k%3],5)
rosette(1.71,-14,161,8.5,scarlet,7)

joint('Rubbing',(0,0,0))
# Oxidised bronze lectern. A tilt towards +X lets the player see both blank paper and stamp.
block(0,0,3,45,68,6,patina,'Carving',2)
block(0,0,6.6,42,65,1.8,ochre,'Bronze',.67)
block(0,0,9.1,38,59,4.1,patina,'Carving',1.18)
loom([(10,14,20),(15,12,17),(21,9,12),(34,8,11),(44,10,13),(51,14,18),(56,15,21)],reef,'Carving',22,.048)
for h,w,d in [(15,12,17),(20,9.5,13),(45,11,14),(49,14,17.5),(55,15,21)]:
    braid(0,0,h,w,d,1.01,ochre,'Bronze',n=24)
for s in [-1,1]:
    smooth([(0,s*22,10),(0,s*18,19),(0,s*20,30),(0,s*30,42),(0,s*34,57)],
               [5,4.3,3.3,3.6,5],patina,'Carving',8,3)
    smooth([(3.5,s*22,10),(3.32,s*18,19),(3,s*20,30),(3.3,s*30,42),(3.72,s*34,57)],
               .83,gilt,'Bronze',6,3)
    smooth([(0,s*31,43),(0,s*21,40),(0,s*16,46),(0,s*19,50),(0,s*22,48)],1.45,ochre,'Bronze',6,3)
ell((10,0,33),(2.21,12,12),night,'Carving',22,8)
plaque(12.17,0,33,10.3,1)
for k in [-1,1]:
    for i in range(2):
        path=[(13.12,k*(8+2*j),32+3.62*i+1.33*sin(j*.83)) for j in range(9)]
        tube(path,[.79-j*.061 for j in range(9)],gilt,'Bronze',6)
block(0,0,56,36,76,5,patina,'Carving',1.4)
block(0,0,59.3,38,79,2.1,ochre,'Bronze',.8)
a=radians(16)
def desk(x,y,z):return (cos(a)*x+sin(a)*z,y,69-sin(a)*x+cos(a)*z)
def slab(x,y,z,d,w,h,c,m):
    vs=parts['Rubbing'][2]
    first=len(vs)
    block(x,y,z,d,w,h,c,m,.91)
    vs[first:]=[desk(*p) for p in vs[first:]]
for y in [-28,0,28]:
    tube([(13,y,58),(-17,y,70)],[4.1,4.19],patina,'Carving',7)
slab(0,0,-1,55,91,7.5,patina,'Carving')
slab(0,0,2.9,54,90,1.29,ochre,'Bronze')
slab(0,0,3.9,50,86,1.46,night,'Carving')
for y in [-31,31]:
    for k in [-1,1]:
        tube([desk(k*21,y,7.47),desk(k*24,y,7.47)],2.13,gilt,'Bronze',10)
    tube([desk(-21,y,7.47),desk(21,y,7.47)],3.49,ivory,'Silk',16)
    for i in [-1,1]:
        tube([desk(i*17,y,7.47),desk(i*18.2,y,7.47)],3.6,plum,'Silk',14)
def paper(x,y):return desk(x,y,5.05+.12*cos(.23*x+.11*y)+3.1*(abs(y)/28)**14)
for k in range(2):
    xs=[v*.2*19 for v in range(-5,6)]
    ys=[-28,-27,-25,-21,-15,-5,0,5,15,21,25,27,28]
    vs=[V(paper(x,y))-V((0,0,k*.18)) for x in xs for y in ys]
    fs=[(i,i+len(ys),i+len(ys)+1,i+1) for i in range(len(vs)-len(ys)) if i%len(ys)<len(ys)-1]
    add(vs,fs if not k else [f[::-1] for f in fs],cream,'Silk')
for x in [-16,16]:tube([paper(x,y) for y in range(-28,29,2)],.21,ochre,'Silk',5)
for y in [-24,24]:tube([paper(x,y) for x in range(-16,17,2)],.24,ochre,'Silk',5)
slab(11,18,5.4,6,6,.52,scarlet,'Silk')
slab(11,18,5.86,4.7,4.7,.43,ivory,'Silk')
for j in range(3):tube([desk(10+j,16.1,6.19),desk(10+j,19,6.19)],.3,scarlet,'Silk',5)
tube([desk(-14,-38,6.78),desk(13,-38,6.78)],1.68,ochre,'Bronze',10)
tube([desk(10,-38,6.78),desk(15.8,-38,6.78)],2.22,plum,'Silk',10)
ell(desk(-13,-38,7.2),(5.74,4.23,4.53),black,'Carving',12,7)
slab(8,38,7.9,9,9,6.2,plum,'Silk')
slab(8,38,11.3,8.92,8.92,.97,ochre,'Bronze')
ell(desk(8,38,13),(3.11,3.11,3.61),green,'Carving',12,6)

# A single courtyard cypress, with ten spiralling buttresses and three strata of sprays.
joint('Cypress',(0,0,0))
r=Random(410)
up=V((0,0,1))
bark=colour('634635')
sprig=colour('789467')
def radial(a):return V((cos(a),sin(a),0))
def core(t):return V((.17*t+39*sin(.007*t),26*sin(t*.006)-.075*t,t))
path=[core(t) for t in range(0,1431,110)]
radii=[91,65,56,53,49,45,41,37,31,26,20,14,10,3]
tube(path,radii,bark,'Bark',13)
for j in range(10):
    a=j*tau/10
    foot=radial(a)*r.uniform(110,181)
    p=[foot,foot*.71+up*27]+[core(t)+radial(a+.0015*t)*w*.9 for t,w in zip(range(88,969,110),radii[1:])]
    tube(p,[5,17,25,16,14,11,9,7,5,3,1],value(bark,r.uniform(.69,1.44)),'Bark',6)
def spray(at,a,w,L,h,c):
    axis=radial(a)*cos(h)+up*sin(h)
    lateral=radial(a+pi/2)
    norm=axis.cross(lateral).normalized()
    tilt=r.uniform(-1.15,1.15)
    wing=(lateral*cos(tilt)+norm*sin(tilt))*w*.5
    tip=at+axis*L
    add([at-wing,at-norm*w*.095,at+wing,tip-wing,tip-norm*w*.095,tip+wing],
        [(0,1,4,3),(1,2,5,4)],value(sprig,c),'Spray')
for j in range(24):
    t=j/24
    a=2.4*j+r.uniform(-.29,.29)
    at=core(344+967*t)
    end=at+radial(a)*r.uniform(202,377)*(1-.61*t)+up*r.uniform(114,189)
    elbow=at.lerp(end,.56)+radial(a+pi/2)*r.uniform(-58,64)+up*r.uniform(-54,-16)
    tube([at,elbow,end],[22-15*t,12-8*t,3.3],value(bark,r.uniform(.74,1.17)),'Bark',7)
    for k in range(5):
        m=a+(k-2)*.72
        base=elbow.lerp(end,r.uniform(.24,.89))
        tip=base+radial(m)*r.uniform(38,103)+up*r.uniform(24,78)
        tube([base,tip],[6,2],bark,'Bark',5)
        for w in range(5):
            spray(tip if w else base,m+w*2.4,r.uniform(125,203),r.uniform(119,221),r.uniform(-.38,1.18),r.uniform(.55,1.22)*(.81+t*.6))
for j in range(28):spray(core(1396),2.4*j,172,r.uniform(157,233),r.uniform(.37,1.47),r.uniform(.85,1.55))

# Apply folded-card UVs before re-exporting the one tree. Reuse the Detail garden channels.
data=slots['Spray'].node_tree
source=root/'Saved/Detail/T_Spray.png'
tex=data.nodes.new('ShaderNodeTexImage')
if source.is_file():
    tex.image=b.data.images.load(str(source))
    tex.image.pack()
elif (root/'Art/JinCi_Prelude.blend').is_file():
    with b.data.libraries.load(str(root/'Art/JinCi_Prelude.blend'),link=False) as (src,dst):
        dst.images=['T_Spray.png']
    tex.image=dst.images[0]
else:
    raise FileNotFoundError('Generate T_Spray.png via Tools/detail_patterns.py before the initial source build.')
data.links.new(tex.outputs['Alpha'],data.nodes.get('Principled BSDF').inputs['Alpha'])
for name,h in [('Paper',195),('Rubbing',86),('Cypress',1600)]:
    v=parts[name][2]
    if name=='Cypress':
        v[:]=[(x,y,max(0,z-14)) for x,y,z in v]
    low=min(p[2] for p in v)
    f=h/(max(p[2] for p in v)-low)
    xc,yc=(0,0) if name=='Cypress' else [(max(c)+min(c))*.5 for c in list(zip(*v))[:2]]
    v[:]=[((x-xc)*f,(y-yc)*f,(z-low)*f) for x,y,z in v]
manifest,objs=export_meshes('SM_',out)
obj=objs['Cypress']
geo=obj.data
uv=geo.uv_layers.active.data
n=0
for p in geo.polygons:
    mat=geo.materials[p.material_index].name
    if mat=='Spray':
        t=.5*(n%2)
        for j,coord in zip(p.loop_indices,[(t,1),(t+.5,1),(t+.5,0),(t,0)]):uv[j].uv=coord
        n+=1
    else:
        for j in p.loop_indices:
            u,v=uv[j].uv
            uv[j].uv=(u*38/187,v*38/238)
assert n==1256
geo.update()
obj.select_set(True)
b.context.view_layer.objects.active=obj
b.ops.export_scene.fbx(filepath=str(out/'SM_Cypress.fbx'),use_selection=True,object_types={'MESH'},
    axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)
obj.select_set(False)

def tangent_audit(obj):
    # FBX triangulates polygon caps. Catch tiny curved trims whose frame collapses on UV seams.
    import bmesh
    temp=obj.data.copy()
    bm=bmesh.new()
    bm.from_mesh(temp)
    if obj.name=='SM_Paper':
        assert all(edge.is_contiguous for edge in bm.edges if edge.is_manifold)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(temp)
    bm.free()
    temp.calc_tangents()
    bad=sum(loop.tangent.length<.1 or loop.bitangent.length<.1 for loop in temp.loops)
    b.data.meshes.remove(temp)
    print('JC_PRELUDE_BASIS',obj.name,bad,flush=True)
    assert bad==0
for obj in objs.values():tangent_audit(obj)
objs['Rubbing'].location=(16,145,0)
objs['Cypress'].location=(-380,-565,0)
scene.world=b.data.worlds.new('Water mirror')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.075,.137,.18,1)
for pt,pwr,rgb in [((115,85,210),3.58,(1,.89,.73)),((145,-185,76),1.86,(.58,.87,1)),((-135,45,56),3.41,(.94,.66,.35))]:
    b.ops.object.light_add(type='SUN',location=pt)
    l=b.context.object
    l.rotation_euler=(-V(pt)).to_track_quat('-Z','Y').to_euler()
    l.data.energy=pwr
    l.data.color=rgb
    l.data.angle=radians(16)
b.ops.object.camera_add()
cam=scene.camera=b.context.object
cam.data.type='ORTHO'
cam.data.clip_end=10000
def view(focus,offset,span,w,h):
    cam.location=V(focus)+V(offset)
    cam.rotation_euler=(V(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    scene.render.resolution_x=w
    scene.render.resolution_y=h
view((0,47,95),(480,117,127),335,1220,885)
scene.render.filepath='//Prelude.png'
scene.cycles.samples=4
scene.cycles.max_bounces=3
scene.cycles.transparent_max_bounces=21
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=299
            v.region_3d.view_location=(0,47,95)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Prelude.blend'
    assert not dest.exists(),'Preserve existing artist edits.'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    b.ops.wm.open_mainfile(filepath=str(dest))
    for name,info in manifest.items():
        obj=b.data.objects[name]
        assert obj.data.uv_layers.active and obj.data.color_attributes.get('Col')
        assert len(obj.data.loop_triangles)==info['triangles']
        assert [m.name for m in obj.data.materials]==info['slots']
    assert b.data.images.get('T_Spray.png').packed_file
    print('JC_PRELUDE_SOURCE_OK')
    sys.exit(0)
if '--preview' in sys.argv:
    b.ops.mesh.primitive_plane_add(size=9999,location=(0,0,-.1))
    floor=b.data.materials.new('River bank')
    floor.use_nodes=True
    floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.033,.056,.062,1)
    b.context.object.data.materials.append(floor)
    for name,pos,span,offset,w,h in [('Prelude',(0,47,95),335,(488,111,151),1150,840),
                      ('Paper',(0,0,98),215,(504,14,22),780,925),
                      ('Rubbing',(13,145,46),129,(299,120,226),875,830),
                      ('Cypress',(-380,-565,800),1750,(2380,-540,210),820,930)]:
        if name=='Cypress':
            objs['Paper'].hide_render=True
            objs['Rubbing'].hide_render=True
        view(pos,offset,span,w,h)
        scene.render.filepath=str(out/(name+'.png'))
        b.ops.render.render(write_still=True)
