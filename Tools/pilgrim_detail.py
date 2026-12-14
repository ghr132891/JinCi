"""Independent high-detail Shen Ting mesh for the original Spring Envoy clips.
Blender -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --preview
Use --publish to publish a new .blend and the sole final character FBX.
"""
import sys
from pathlib import Path
import bpy as b
from mathutils import Vector as V
from math import sin, cos, pi, tau, sqrt, radians
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (scene, rng, deep, indigo, denim, dusk, teal, jade, celadon,
    cream, copper, gilt, red, berry, orange, ink, hair, sheen, leather, hide, skin,
    blush, lip, eye, value, joint, add, loom, ell, band, tube, braid, circ, smooth, plaque, export_meshes)
from mathutils import Matrix,Vector
import json
out=root/'Saved/Atelier/hero/lead'
target=root/'Art/JinCi_ShenTingHero.blend'
if '--publish' in sys.argv:
    assert not target.exists(), 'Keep existing artist edits.'
out.mkdir(exist_ok=True,parents=True)

# Male hero variant. Keep the bind pose and the four shared channel names.
from pilgrim_shapes import colour
deep,indigo,denim,dusk,teal,jade,celadon,cream,copper,gilt,red,berry,orange,leather,skin=map(colour,
'101D2D 152B42 243C54 162235 123E47 277668 87AC97 E8D4AB B47F4B E3BE78 852A25 471A21 B66D45 432C2C E8B28E'.split())
joint('Waist',(0,0,1))
loom([(-10,10,15),(-6,12,18),(3,12,17.6),(9,11.8,16),(15,11.7,15.8)],deep,flutes=.022)
band(0,0,11.6,12.6,17.2,7.4,red)
braid(0,0,14.8,12.9,17.35,.58,berry,dz=.7)
braid(0,0,13.9,13,17.3,.29,gilt,'Bronze',dz=.7)
band(0,0,8,13.26,18.02,6.9,leather,'Lacquer')
for z in (5.3,10.65):braid(0,0,z,13.45,18.18,.32,copper,'Bronze')
for i in range(19):
    a=tau*i/19
    ell((13.27*cos(a),18.1*sin(a),8),(.67,.67,.85),gilt,'Bronze',10,5)
ell((13.55,0,8),(1.7,5.65,3.9),copper,'Bronze')
plaque(15.14,0,8,3.6,1)
for s in (-1,1):
    # Tamper seals on the belt and a waxed silk map pouch.
    if s==-1:
        y=17.7*s
        loom([(-4,4.4,3.8,-2,y),(-2.5,6,4.35,-2,y),(5,6,4.3,-2,y),(8,5.8,4,-2,y)],hide,'Lacquer',20)
        band(-2,y,5,6.26,4.49,5.3,leather,'Lacquer')
        braid(-2,y,2.8,6.32,4.55,.22,copper,'Bronze')
        ell((-2,y-4.5,3),(.88,.42,.88),gilt,'Bronze',12,5)
    else:
        smooth([(-8,15,10),(-10,19,7),(-9,21,2),(-6,20,0)],.49,red)
        ell((-7,20,-1),(1.9,1.9,2.4),celadon,'Lacquer')
        circ(-7,20,-6.7,3.44,3.9,.7,jade,'Lacquer')
        for i in range(9):
            y=20+rng.uniform(-1,1)
            tube([(-7,20,-10.3),(-7,y,-13),(-7+rng.uniform(-1,1),y,-21+rng.random()*1.4)],[.32,.45,.25],value(red,rng.uniform(.6,1.2)),n=5)
        braid(-7,20,-13,1.1,1.27,.33,gilt,'Bronze')

# Bridge the coat split with independent front and back pleats. Keep the
# moving hems on the thighs and only the shorter middle panels on the belt.
for sign in (-1,1):
    def flap(t,u):
        x=sign*(12.4+4.91*t-.55*u*u+.47*cos(t*3.5+5*u))
        y=(8.32+2.12*t)*u
        z=5.4-t*((30 if sign<0 else 25)-4.73*abs(u))
        return x,y,z
    cuts=[0,.25,.48,.72,.76,.8,.922,.953,1]
    swatches=[indigo,indigo,indigo,denim,jade,teal,gilt,deep]
    for k,c in enumerate(swatches):
        n=22
        fs=[(i,i+n+1,i+n+2,i+1) for i in range(n)]
        add([flap(t,-1+2*i/n) for t in cuts[k:k+2] for i in range(n+1)],fs if sign>0 else [f[::-1] for f in fs],c,'Silk')
    for w in (-1,1):
        tube([flap(j/15,w) for j in range(16)],.375,copper,'Bronze',6)
        smooth([flap(t,w*u) for t,u in [(.43,0),(.58,.267),(.63,.23),(.685,0)]],.32,celadon)
    tube([flap(.863+.023*cos(i*.75),i/10) for i in range(-10,11)],.22,cream,n=5)
from math import exp
from pilgrim_shapes import solid, colour
# Parametric embroidery patches. Rows follow V, columns U, normal U x V.
def cloth_panel(fn,nu,nv,dye,mat='Silk',reverse=False):
    pts=[fn(i/nu,k/nv) for k in range(nv+1) for i in range(nu+1)]
    faces=[]
    for j in range(nv):
        for i in range(nu):
            q=j*(nu+1)+i
            f=(q,q+1,q+nu+2,q+nu+1)
            faces.append(f[::-1] if reverse else f)
    add(pts,faces,dye,mat)

def section(rows,z):
    for k,(a,c) in enumerate(zip(rows, rows[1:])):
        if z<=c[0]:
            u=max(0,(z-a[0])/(c[0]-a[0]))
            b0,d=rows[max(0,k-1)],rows[min(len(rows)-1,k+2)]
            return [a[j]+(c[j]-a[j])*u*u*(3-2*u)+(c[0]-a[0])*u*(1-u)*(
                        (1-u)*(c[j]-b0[j])/(c[0]-b0[0])-u*(d[j]-a[j])/(d[0]-a[0]))
                    for j in range(1,len(a))]
    return rows[-1][1:]

joint('Chest',(0,0,10),'Waist')
coat=[(9.5,11.5,15),(15.5,12.5,16.7),(21,11.8,16.2),(31,12.3,17.5),(40,13.8,19.4),
      (46,12.9,19.6),(49,11.2,16.3),(52,9.8,12.7),(55,7.42,8.95),(57,4.43,5.51)]
def tunic(a,z):
    rx,ry=section(coat,z)
    crease=(.25*sin(10*a+.12*z)+.12*sin(17*a-.21*z)+.25*cos(.86*z+5*a))*sin(a)**2
    return ((rx+crease)*cos(a),(ry+crease)*sin(a),z)
solid([[tunic(i*tau/80,9.5+47.5*k/48) for i in range(80)] for k in range(49)],indigo,'Silk')
# Woven left over right lapels on the actual curved chest. Gold piping,
# alternating chevrons, pale inner facing and indigo recessed welts.
for s in (-1,1):
    def lapel(u,v,h=0):
        w=(u-.5)*5.13
        z=53-v*(38 if s==1 else 12.84)
        a=(40-z)*(.041+.000019*(40-z)**2)*s+w/16
        x,y,z=tunic(a,z)
        r=.76+.39*s+.25*cos(.7*w)+h-max(0,z-47)*.27
        return (x+r*cos(a),y+r*sin(a),z)
    n=54 if s==1 else 22
    def brocade(i):
        x=i%12
        return [deep,gilt,teal,deep,deep,deep,deep,deep,deep,teal,cream,deep][x]
    cloth_panel(lapel,12,n,brocade,reverse=True)
    for w in (.025,.975):
        tube([lapel(w,k/n,.04) for k in range(n+1)],.14,copper,'Bronze',6)
    for i in range(n//2):
        tube([lapel(.27+.46*k/4,(i*2+.33+.84*(1-abs(k-2)/2))/n,.05) for k in range(5)],
             .084,celadon if i%4 else gilt,'Silk',5)
    for i in range(3):
        def seam(u):
            a=.55+.71*u
            x,y,z=tunic(a*s,18+5*i+4.32*u+.46*sin(u*pi))
            return (x,y,z)
        tube([seam(j/18) for j in range(19)],
             [.018+.19*sin(j*pi/18) for j in range(19)],value(denim,.88),'Silk',6)
for i in range(3):
    z=19.2+5.62*i
    smooth([(10.9,-6,z),(12.3,-4,z+.8),(12.69,0,z),(12.05,3,z)],.43,deep)
    ell((12.4,-2.4,z+1),(.65,.79,.7),copper,'Bronze',9,5)
# Short, scalloped mantle. Cut the front away for the crossed collar.
def shoulder(a,t):
    edge=(1-cos(a))*.5
    z=54-12*t+8*cos(a)*t+3*cos(2*a)*t
    return (cos(a)*(9+6.1*t+1.15*edge*t),sin(a)*(12+15*t),z)
rows=[0,.3,.59,.79,.85,.88,.968,1]
swatches=[teal,teal,jade,denim,cream,deep,gilt]
for j in range(len(rows)-1):
    ring=[0.95+i*(tau-1.9)/48 for i in range(49)]
    add([shoulder(a,t) for t in (rows[j],rows[j+1]) for a in ring],[(i,i+49,i+50,i+1) for i in range(48)],swatches[j],'Bronze' if j==6 else 'Silk')
for s in (-1,1):
    smooth([(-1,16*s,53),(-8,16*s,49),(-12,11*s,47),(-16,5*s,44),(-16.2,1*s,39)],.55,copper,'Bronze')
    smooth([(-14,5*s,28),(-13,8*s,24),(-11,10*s,22),(-9,11*s,16)],.67,denim)
ell((-15.9,0,36.2),(1.86,8.64,8.64),deep)
plaque(-17.7,0,36.2,7.9,-1)
# Continuous bias-cut vermilion wrap. Asymmetric arcs compress near the knot.
def wrap(a,t,lift=0):
    p=sin(a+.25)
    base=48.1+2.56*p+.54*sin(2*a+.2)-2.68*cos(a)
    rim=57.92-1.51*p+.73*cos(3*a-1)-.38*cos(a)
    z=base+(rim-base)*t+.41*sin(3*a+t*4)
    phase=t*16.1+.79*sin(a+3*t)+.78*cos(2*a+.9)
    fold=.55*cos(phase)+.135*sin(phase*2)+.13*sin(5*a+12*t)
    r=1.46*sin(pi*t)-3.63*t*t+.36*sin(3*a-t)+fold+lift
    return ((15.36+r-1.44*t)*cos(a),(19.45+r-3.66*t-3.20*sin(a)**6)*sin(a),z)
def vermilion(i):
    u=(i%100+.5)/100
    t=(i//100+.5)/36
    shade=.84+.19*cos(t*16.1+.79*sin(u*tau+3*t)+.78*cos(2*u*tau+.9))
    return value(red,shade) if 0<i//100<35 else berry
cloth_panel(lambda u,t:wrap(u*tau,t),100,36,vermilion)
for t in (0,1):
    tube([wrap(i*tau/120,t) for i in range(121)],.19,berry,n=7,closed=True)
    h=.045 if not t else .95
    tube([wrap(i*tau/120,h,.06) for i in range(121)],.075,orange,n=5,closed=True)
    for i in range(68):
        tube([wrap((i+k*.6)*tau/68,.09 if not t else .906,.093) for k in (0,.5,1)],.063,gilt,n=5)
    def foldback(u,v):
        x,y,z=wrap(u*tau,t,-v*(7.5 if t else 4))
        return x,y,z+(.37*sin(v*pi*4)-v*1.76)*(1 if t else -1)
    cloth_panel(foldback,100,12,berry,reverse=not t)
# Enamel fastening for the turned end.
a=.91
x,y,z=wrap(a,.37,.45)
ell((x,y,z),(1.1,1.62,1.85),copper,'Bronze',16,8)
ell((x+.53,y+.62,z),(.79,1.18,1.35),jade,'Lacquer',14,8)
ell((-11,-7,54.5),(4.83,5.7,5.1),red)
ell((-14,-9,55),(2.2,2.9,3.1),gilt,'Bronze')

joint('Scarf',(-11,-7,55),'Chest')
def streamer(idx):
    n=28
    def pt(t,w):
        q=1 if idx else -1
        depth=59 if idx else 38
        x=-11-9.8*sin(2.8*t)-13*t-3.6*cos(7.4*t)+.44*w*w+1.5*sin(t*3.4+w*.7)
        y=-9-12*t-q*(4.8*t+5*sin(t*3.12))+sin(6.8*t)*2+w*(5.1 if idx else 3.6)
        z=54-t*depth+.45*w+1.2*sin(t*5.1)+max(0,t-.9)*32*abs(w)
        return x,y,z
    for u,v,c in [(-1,-.84,berry),(-.84,-.76,orange),(-.76,0,red),(0,.78,value(red,.88)),(.78,.86,orange),(.86,1,berry)]:
        p=[pt(i/n,w) for i in range(n+1) for w in (u,v)]
        add(p,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],c,'Silk')
    for w in (-1,1):
        tube([pt(i/n,w) for i in range(n+1)],.195,berry,n=5)
        for i in range(2,27):
            tube([pt((i+k*.69)/n,.687*w) for k in (0,.5,1)],.067,gilt,n=5)
    for k in range(2):
        tube([pt(.831+.07*k-.023*cos(i*.35),i/10) for i in range(-10,11)],.24,gilt,'Bronze',6)
streamer(0)
streamer(1)
joint('Head',(0,0,62),'Chest')
loom([(49,7.6,9.8,-1.74),(53,6.72,7.31,-.74),(57,5.94,6.31,-.31),(61,5.44,5.96,-.16),(68,6,6.6)],skin,'Skin')
# Tapered adult jaw, high zygomatic arch and a square chin under the lips.
# A single continuous surface carries the planes of the face.
skull=[(58.30,1.34,1.42,7.24),(58.61,3.14,2.62,5.85),(59.18,4.71,3.44,4.33),
       (60.03,6.06,4.57,2.72),(61.51,7.32,5.73,1.63),(62.89,8.23,6.41,1.02),
       (64.91,8.68,7.09,.61),(66.32,8.99,7.69,.41),(67.94,9.11,7.94,.29),
       (69.71,9.19,7.79,.19),(71.4,9.46,7.83,.12),(74.,9.33,7.91,.05),
       (76.41,9.19,7.91,-.07),(79.52,7.69,7.27,-.49),(81.8,5.13,5.24,-.86),(82.4,1.31,1.6,-1.)]
def bell(x,width):
    return exp(-(x/width)**2)
def sculpt(y,z):
    a=abs(y)
    bridge=2.48*bell(a,1.06+.36*bell(z-69.83,1.7))*bell(z-66.61,3.35)
    tip=1.52*bell(a,.94)*bell(z-65.13,.695)
    wing=1.06*bell(a-1.03,.635)*bell(z-64.86,.51)
    cheek=.38*bell(a-4.87,2.62)*bell(z-67.18,1.87)
    orbit=-.32*bell(a-3.13,1.94)*bell(z-68.95,.86)
    brow=.47*bell(a-2.82,2.49)*bell(z-70.43-.12*(a-2),.73)
    chin=.36*bell(a,2.31)*bell(z-59.73,.99)
    philtrum=.108*bell(a-.46,.28)*bell(z-63.41,.56)
    lips=.56*bell(a,2.49)*bell(z-62.42,1.49)
    jaw=.21*bell(a-4.5,1.98)*bell(z-61.68,1.81)
    temple=-.35*bell(a-6.12,1.19)*bell(z-70.68,2.)
    return bridge+tip+wing+cheek+orbit+brow+chin+philtrum+lips+jaw+temple
def face(y,z,h=0):
    rx,ry,dx=section(skull,z)
    return (dx+rx*sqrt(max(0,1-(y/ry)**2))+sculpt(y,z)+h,y,z)
def skullrow(z):
    rx,ry,dx=section(skull,z)
    row=[]
    for a in angles:
        y=ry*sin(a)
        x=dx+rx*cos(a)
        if cos(a)>0: x+=sculpt(y,z)
        row.append((x,y,z))
    return row
angles=[-.82+1.64*i/80 for i in range(80)]+[.82+(tau-1.64)*i/48 for i in range(48)]
levels=[58.30+i*.21 for i in range(74)]+[74.,75.,76.1,78.,79.4,80.4,81.75,82.4]
def complexion(i):
    z=levels[min(len(levels)-1,i//128)]
    y=8.2*sin(angles[i%128])
    flush=.31*bell(abs(y)-4.,2.)*bell(z-66.4,1.57)
    return (skin[0]*(1-.045*flush),skin[1]*(1-.17*flush),skin[2]*(1-.17*flush))
solid([skullrow(z) for z in levels],complexion,'Skin')

# Closed mouth with muted lip vermilion and a straight relaxed centre line.
def mouth(u,t,upper):
    y=4.71*(u-.5)
    f=max(.001,sin(pi*u))**.84
    mid=62.49-.039*cos(y*2.76)+.019*abs(y)
    z=mid+f*t*(.214+.151*bell(abs(y)-.65,.47) if upper else -.367)
    return face(y,z,.043+f*(.21-.175*t+.125*sin(pi*t)))
for top in (True,False):
    cloth_panel(lambda u,t:mouth(u,t,top),40,6,colour('B47564' if top else 'CD8F79'),'Skin',not top)
tube([mouth(i/32,0,True) for i in range(33)],[.014+.049*sin(i*pi/32) for i in range(33)],colour('694639'),'Skin',6)
for s in (-1,1):
    smooth([face(s*y,z,.042) for y,z in [(.57,64.55),(.83,64.57),(1.01,64.56),(1.26,64.71)]],
           [.014,.077,.069,.013],colour('714536'),'Skin',7)
    ell((-.64,7.68*s,66.81),(1.81,1.28,3.03),skin,'Skin',18,12)
    ell((-.5,8.57*s,66.86),(1.18,.61,1.9),colour('C78B6A'),'Skin',14,7)
    smooth([(-.58,8.96*s,65.6),(-1.02,9.06*s,67.),(-.65,9.04*s,68.71),(.5,8.92*s,68.39)],
           [.07,.21,.17,.035],skin,'Skin',7)
    # The iris sits on the same lens as the sclera. Clip at both lid edges
    # for a focused, partially hooded gaze in frontal and profile views.
    centre=3.26
    start,width=1.44,3.71
    def eyeball(a,z,h=0):
        return face(a*s,z,.046+.59*bell(a-centre,1.82)*bell(z-68.91,1.22)+h)
    def lid(u,t,h=0):
        a=start+width*u
        f=max(.001,sin(pi*u))**.74
        z=68.71+.329*u+f*((1.061-.082*u)*t-.505-.063*u)
        return eyeball(a,z,h)
    cloth_panel(lid,36,12,lambda i:value(colour('EADFCF'), .84-.31*(i//36/11)**3),'Skin',s<0)
    for top in (0,1):
        def rim(u,t):
            x,y,z=lid(u,top)
            a=abs(y)
            f=max(.01,sin(pi*u))**.67
            z+=f*t*(.53 if top else -.63)
            d=eyeball(a,z)[0]-face(a*s,z)[0]
            return face(a*s,z,(1-t)*d+.072*f*sin(t*pi)+.023)
        cloth_panel(rim,36,8,value(skin,.77 if top else .98),'Skin',(s<0)==bool(top))
        tube([lid(i/36,top,.034) for i in range(37)],
             [.019+(.087 if top else .019)*sin(pi*i/36)**.64 for i in range(37)],
             colour('231D1C') if top else colour('AC765B'),'Skin',6)
        if top:
            tube([rim(i/36,.77) for i in range(3,34)],
                 [.009+.028*sin(pi*i/36) for i in range(3,34)],colour('905F4A'),'Skin',5)
    def iris(u,t):
        a=centre+1.19*(u-.5)
        r=sqrt(max(.0001,.60**2-(a-centre)**2))
        v=(a-start)/width
        z0=max(68.89-r,lid(v,0)[2]+.019)
        z1=min(68.89+r,lid(v,1)[2]-.026)
        return eyeball(a,z0*(1-t)+z1*t,.033)
    def iris_tint(i):
        a=centre+1.19*((i%32+.5)/32-.5)
        z=iris((i%32+.5)/32,(i//32+.5)/20)[2]
        r=sqrt((a-centre)**2+(z-68.89)**2)
        if r>.514 or r<.353:return colour('171921')
        return value(colour('674732'),.81+.18*cos(i*2.4)+.54*(68.89-z))
    cloth_panel(iris,32,20,iris_tint,'Lacquer',s<0)
    ell(eyeball(centre-.17*s,69.03,.068),(.09,.116,.105),cream,'Lacquer',10,6)
    ell(eyeball(centre+.29*s,68.61,.058),(.06,.06,.043),value(cream,.88),'Lacquer',8,4)
    # Dense sword brows with a feathered start and sharp rising tails.
    def brow(u,t):
        a=1.01+4.78*u+.23*t
        z=69.985+.819*u+.23*sin(2.91*u)+.044*sin(7*u)
        thickness=.64*(.71+.42*sin(4.02*u))*min(1.,(1.006-u)*3.4)
        return face(s*a,z+thickness*(t-.5),.062)
    cloth_panel(brow,36,8,ink,'Skin',s<0)
    for j in range(5):
        t=j/4
        smooth([brow(u,t) for u in [-.032+.021*sin(2*j),.054,.137]],
               [.006,.027,.007],ink,'Skin',5)
# Combed black hair with a raised hairline and an off-centre part. The
# locks sweep back towards the crown, keeping the eyes and jaw exposed.
hair=colour('131926')
shine=colour('333443')
loom([(60.9,3.36,4.43,-5.72),(64.41,4.62,7.01,-5.6),(68.41,6.24,8.01,-4.72),
      (72.81,7.68,8.28,-3.1),(76.8,9.67,8.88,-1.86),(80.63,9.21,7.92,-2.1),
      (83.89,5.63,5.52,-2.39),(85.61,2.06,2.14,-2.92)],hair,'Lacquer',48)
for s in (-1,1):
    for j in range(11):
        t=j/10
        # A swept-back peak, lifted on one side, feathered at the temple.
        path=[(-4.01,-.44*s,84.79),(1.21,s*(.46+4.12*t),84.28-.99*t),
              (6.95-3.27*t,s*(.71+5.2*t)+.81,81.91-1.81*t),
              (9.48-3.81*t,s*(.85+6.49*t)+.72,79.81-3.41*t-.25*s),
              (9.41-5.66*t,s*(1.32+6.51*t)+.46,77.41-4.19*t-.56*s),
              (8.81-5.16*t,s*(3.02+4.99*t)+.23,75.18-4.51*t-.27*s)]
        radius=[.44,1.31,1.24,1.13,.84,.056]
        smooth(path,radius,value(hair,1.53+.49*cos(4*j)),'Lacquer',10,5)
        pts=[(x+r*(.89-.35*t),y+s*r*(.21+.47*t),z+r*.51) for (x,y,z),r in zip(path,radius)]
        smooth(pts,[.03,.067,.071,.092,.05,.012],value(shine,.74+.21*cos(j)),'Lacquer',5,5)
    for k in range(7):
        q=k/6
        h=(2.07+q*6.49)*s
        path=[(-6.91,h*.66,62.13),(-10.16+4.4*q,h,68.21),(-11.37+5.17*q,h,75.25),
              (-9.58+5.21*q,h*.89,80.41),(-4.61,h*.31,84.91)]
        smooth(path,[.36,.92,1.12,.94,.34],value(hair,1.2+.84*q),'Lacquer',8)
        smooth([(x-.87,y+s*.17,z) for x,y,z in path],[.03,.106,.115,.09,.025],
               value(shine,.71+.19*q),'Lacquer',5)
    # Long temple locks and fine flyaways. The longest lock crosses a single
    # shoulder, letting the silhouette remain asymmetrical in a close shot.
    for k in range(5):
        t=k/4
        path=[(4.2,6.03*s,77.7),(4.91-1.8*t,(7.07+.51*t)*s,74.2),
              (3.42-2.05*t,(7.93+.53*t)*s,68.55),
              (3.31-2.14*t,(7.57+.87*t)*s,64.37),
              (4.73-2.11*t,(7.11+1.56*t)*s,60.91-2*t),
              (6.41-2.03*t,(7.96+1.04*t)*s,58.2-3.25*t+1.14*s)]
        smooth(path,[.3,.91,.793,.63,.37,.012],value(hair,1.31+.26*k),'Lacquer',8,6)
        smooth([(x+.46,y+.29*s,z+.18) for x,y,z in path],[.04,.1,.067,.049,.027,.01],
               value(shine,.7+.04*k),'Lacquer',5,6)
    for k in range(4):
        q=k/3
        p=[(4.51,7.62*s,76.91),(.81,8.51*s,73.8),(-3.67,8.61*s,67.01),(-3.12,10.15*s,60.5),
           (-.52,(12.33+q*2)*s,55.78),(-1.88,(14.74+q*2)*s,51.13+q*3)]
        smooth(p,[.21,.54,.65,.54,.42,.014],value(hair,1.81+.23*k),'Lacquer',7)
# A deliberately loose forelock, clear of the eye.
for k in range(6):
    m=k/5
    path=[(3.22,2.7,83.66),(8.79,.33-.33*m,81.31),(10.42,-1.41-.46*m,77.82),
          (9.53,-3.31-.61*m,75.42+.51*m),(8.26,-5.09-.66*m,73.5+.56*m),
          (6.94,-5.8-.36*m,71.36+.87*m)]
    smooth(path,[.23,.61,.49,.31,.17,.013],value(hair,1.76+.22*k),'Lacquer',7)
# Fine independent wisps break the hard outline of the swept hair.
for j in range(5):
    t=j/4
    smooth([(5.51,4.09,80.06),(8.47,3.55+t*.58,77.71),
            (9.26-.33*t,3.39+.52*t,75.11),(8.42-.69*t,4.78+.41*t,73.52),
            (7.41-.61*t,5.12+.42*t,71.32-.53*t)],
           [.09,.21,.19,.13,.012],value(hair,1.74+.19*j),'Lacquer',6,6)
    smooth([(7.85,-4.41,79.),(8.9-.13*t,-4.51-.38*t,76.),(7.91,-5.59-.41*t,73.62),
            (6.69,-6.38-.37*t,71.54),(6.49,-6.81-.25*t,68.14+.64*j)],
           [.18,.26,.23,.17,.014],value(hair,1.93+.24*j),'Lacquer',6,5)
# Slim pierced purple-gold hair crown with a gilt spine and inlaid jade.
plum=colour('392749')
bronze=colour('C08240')
loom([(82.78,4.21,4.65,-3.61),(84.,4.3,4.5,-3.84),(86.21,3.59,3.7,-4.11),
      (89.46,3.01,3.46,-4.45),(91.45,3.4,3.71,-4.75)],plum,'Lacquer',32,flutes=.049)
for z,x,w,d,r in [(83.7,-3.76,4.33,4.63,.21),(84.29,-3.8,4.25,4.54,.13),
                  (85.32,-4.1,3.94,4.11,.18),(90.86,-4.7,3.41,3.72,.14),(91.45,-4.75,3.47,3.78,.21)]:
    braid(x,0,z,w,d,r,gilt if r<.17 else bronze,'Bronze')
for side in (-1,1):
    p=[(.29,4.22*side,83.71),(.39,2.23*side,85.9),(-.76,1.58*side,89.01),
       (-1.16,2.48*side,92.47),(-1.36,3.04*side,94.53)]
    smooth(p,[.31,.36,.41,.29,.018],gilt,'Bronze')
    smooth([(x-.81,y*1.43,z) for x,y,z in p],[.24,.19,.23,.21,.014],bronze,'Bronze')
    smooth([(-4.82,3.62*side,88.31),(-4.81,5.23*side,88.31),(-5.66,7.56*side,89.51),
            (-6.12,9.61*side,89.84)],[.37,.46,.3,.033],bronze,'Bronze')
    ell((-4.8,5.26*side,88.33),(.67,.87,.65),jade,'Lacquer',12,6)
loom([(84.12,.47,.24,.21),(86.91,.56,1.55,.14),(89.21,.35,1.14,-.76),
      (93.82,.09,.071,-1.41)],gilt,'Bronze',12)
loom([(85.46,.21,.12,.71),(87.11,.41,1.06,.48),(89.61,.16,.07,-.44)],jade,'Lacquer',12)
# High tail with a full arc over the clasp, spreading into tapered ribbons.
# Its lower strands fall on the opposite side from the moving vermilion scarf.
for j in range(16):
    u=j/15
    a=j*2.4
    px=cos(a)*(1.5+u*2.05)
    py=sin(a)*(1.25+u*2.68)
    h=37.2+11.6*u+4.4*sin(1.77*j)
    path=[(-5+px*.49,py*.55,89.7),(-7.11+px*.53,py*.77,92.88+.37*px),
          (-12.84+px*.66,py+.81,91.74+px*.77),(-16.11+px,py+1.96,86.71),
          (-17.26+px,py+2.51,78.91),(-16.1+px,py+4.81,70.86),
          (-17.81+px,py+7.51,62.91),(-22.12+px,py+9.71,55.13),
          (-24.91+px,py+10.52,50.11),(-23.66+px,py+10.21+(u-.5)*5.62,h)]
    radii=[.86,1.47,1.47,1.48,1.31,1.23,1.08,.91,.63,.017]
    smooth(path,radii,value(hair,1.08+.99*u),'Lacquer',8,5)
    smooth([(x-r*.88,y+r*.36,z) for (x,y,z),r in zip(path,radii)],
           [.07,.11,.12,.11,.09,.08,.08,.063,.035,.011],value(shine,.85+.32*u),'Lacquer',5,5)

for s,suffix in ((-1,'L'),(1,'R')):
    y=s*10
    joint('Thigh'+suffix,(0,y,1),'Waist')
    loom([(-45,6.65,6.63,0,y),(-40,7.58,7.4,0,y),(-34,8.3,8,0,y),(-28,9,8.7,0,y),(-12,10.2,9,0,y),(-3,10,9.4,0,y),(2,8.33,8,0,y)],deep,n=24,flutes=.028)
    # Split skirt fronts and rear panels move with the stride.
    def cloth(t,q):
        a=s*(-1.51+q*4.57)
        w=1+.031*sin(10*a+.074*t)
        x=(11.63+3.52*t)*cos(a)*w-1.6*t
        z=5.4-(23+11*q+6*sin(pi*q)+3*sin(2*pi*q))*t
        return (x,y+(.9*t+1.4)*s+(9.78+2.95*t)*sin(a)*w,z)
    cuts=[0,.23,.51,.72,.8,.82,.91,.944,.972,1]
    lines=[indigo,indigo,indigo,denim,cream,teal,deep,gilt,dusk]
    for j,c in enumerate(lines):
        n=28
        fs=[(i,i+n+1,i+n+2,i+1) for i in range(n)]
        add([cloth(t,i/n) for t in cuts[j:j+2] for i in range(n+1)],fs if s>0 else [f[::-1] for f in fs],c,'Bronze' if c==gilt else 'Silk')
    for q in [0,1]:
        tube([cloth(i/10,q) for i in range(11)],.41,gilt,'Bronze',6)
    for i in range(8):
        tube([cloth(.865+.033*sin(tau*(i+q/8)),.013+.973*(i+q/8)/8) for q in range(9)],.172,celadon,n=5)
    ell((0,y,-41.5),(6.81,6.97,6.65),deep,n=16)
    joint('Shin'+suffix,(0,y,-42),'Thigh'+suffix)
    loom([(-81,4.92,4.84,0,y),(-74,5.26,5.33,0,y),(-70,5.41,5.52,0,y),(-59,6.37,6.44,-.56,y),
          (-52,7.37,6.95,-.51,y),(-46,6.74,6.52,0,y),(-42,6.43,6.29,0,y)],dusk,n=24)
    for i in range(6):
        r=5.43+.29*i
        braid(-.07*i,y,-72+3.91*i,r,r,.85,deep if i%2 else indigo,dz=s*1.26)
    for i in (-1,1):
        smooth([(4.42,y+i*3.34,-73.41),(5.27,y-i*3.65,-65),(5.4,y+i*4,-56),(6.23,y-i*4.34,-49)],.57,hide,'Lacquer')
    band(.1,y,-50,7.75,7.45,4.25,leather,'Lacquer')
    braid(0,y,-48,7.81,7.54,.36,copper,'Bronze')
    ell((4.71,y+5.83*s,-50),(.94,.94,.96),gilt,'Bronze',10,6)
    band(0,y,-75,5.82,5.66,5.75,leather,'Lacquer')
    braid(0,y,-75.96,6.13,5.73,.42,hide)
    joint('Foot'+suffix,(0,y,-80),'Shin'+suffix)
    loom([(-90,11.37,5.11,5.3,y),(-89.47,11.83,5.9,5.61,y),(-87.46,11.91,6.09,5.6,y),(-87,11.73,5.94,5.57,y)],ink,'Lacquer',24)
    loom([(-87.39,11.67,5.89,5.63,y),(-86.34,11.62,5.96,5.59,y),(-83.96,10.43,5.85,4.73,y),
          (-82.27,7.32,5.45,2.16,y),(-79,5.87,5.28,.32,y),(-75.41,5.49,5.51,0,y)],deep,'Silk',24)
    braid(5.6,y,-87,11.52,5.73,.41,hide,'Lacquer')
    band(0,y,-77.24,5.95,5.79,2.6,ink,'Lacquer')
    smooth([(10.71,y-5,-85.42),(12.5,y-2.54,-83.34),(13.23,y,-83.3),(12.5,y+2.54,-83.34),(10.71,y+5,-85.42)],.51,copper,'Bronze')

    y=s*20
    joint('Arm'+suffix,(0,y,51),'Chest')
    sleeve=[(21,7.34,6.76,0,y+s*2),(24,8.18,7.46,-.35,y+2*s),(28,8.39,7.95,-.68,y+1.84*s),
          (35,7.95,7.24,-.39,y+1.09*s),(41.8,8.39,7.45,.13,y+.61*s),(47,8.27,7.38,0,y),
          (50,7.49,7.12,0,y),(54,4.41,4.16,0,y),(55,2.01,1.76,0,y)]
    def sleeve_point(a,z):
        rx,ry,ox,oy=section(sleeve,z)
        v=(z-25)*.46
        phase=v*3.4-3.8*sin(a*s+.55)+.69*cos(2*a+v)
        d=(.35*sin(phase)+.17*cos(phase*2)+.18*sin(6*a+v))*bell(z-32,6.4)
        return (ox+(rx+d)*cos(a),oy+(ry+d)*sin(a),z)
    solid([[sleeve_point(i*tau/48,z) for i in range(48)] for z in
           [21.,23.,24.]+[25+j*.39 for j in range(40)]+[42,45,47,50,54,55]],denim,'Silk')
    # Chased shoulder cap with recessed bands, scalloped scales, gold piping
    # and a jade cabochon. Centre and radius follow the changing arm taper.
    cap=[(39.5,9.7,8.75,1.),(42.,9.53,8.62,1.),(45.,9.27,8.42,.73),
         (48.,9.06,8.17,.29),(51.,8.56,7.95,.1),(53.,7.67,7.26,0.),
         (55.,6.1,5.51,0.),(56.15,3.84,3.6,0.),(56.8,1.03,1.08,0.)]
    def cap_pt(a,z,h=0):
        rx,ry,off=section(cap,z)
        pleat=.16*(cos(12*a)**2-.5)*bell(z-51,4)
        rise=bell(z-52,5.34)
        return ((rx+h+pleat+.66*rise)*cos(a),y+s*(off+.34+1.1*rise)+(ry+h+pleat+1.56*rise)*sin(a),
                z+.89*rise*(.86+s*sin(a))+.93*rise*max(0,s*sin(a))**4)
    def enamel(i):
        k=i//64
        return deep if k<6 else jade if k==6 else value(teal,.49+.21*cos(tau*(i%64)/64*6)**2)
    solid([[cap_pt(tau*i/64,39.5+k*17.3/33) for i in range(64)] for k in range(34)],enamel,'Silk')
    for z,w,c in [(39.52,.32,copper),(40.08,.14,gilt),(42.39,.12,gilt),(42.94,.23,celadon),
                    (46.24,.13,copper),(53.11,.14,copper),(53.55,.10,gilt)]:
        tube([cap_pt(i*tau/64,z,.048) for i in range(65)],w,c,'Silk' if c==celadon else 'Bronze',6,True)
    for j in range(12):
        a=j*tau/12
        tube([cap_pt(a+.2618*(k-4)/4,46.55+5.8*(1-cos(k*pi/4))*.5,.086)
              for k in range(9)],.118,copper,'Bronze',6)
        ell(cap_pt(a,44.64,.13),(.45,.45,.51),gilt,'Bronze',9,5)
        ell(cap_pt(a,49.23,.16),(.32,.32,.68),jade,'Lacquer',8,5)
        tube([cap_pt(a+q*.13,41.29+.62*cos(q*pi),.056) for q in range(-2,3)],.095,jade,'Silk',5)
    for z,r,c in [(24.63,.75,teal),(23.18,.19,celadon),(22.6,.46,gilt)]:
        braid(0,y+s*2,z,8.1,7.41,r,c,'Bronze' if c==gilt else 'Silk')
    y=s*22
    joint('Forearm'+suffix,(0,y,22),'Arm'+suffix)
    loom([(-5,4.11,3.42,0,y),(3,4.92,4.05,0,y),(12,5.8,5.5,0,y),(19,6.95,6.32,0,y),(23,6.67,6.1,0,y)],indigo,n=24)
    loom([(-4,4.5,3.86,0,y),(0,5.13,4.37,0,y),(13,6.35,5.93,0,y),(15,6.35,5.92,0,y)],leather,'Lacquer',24)
    for z,r,k in [(-3,4.8,4),(0,5.19,4.4),(13,6.4,5.93),(15,6.38,5.9)]:
        braid(0,y,z,r,k,.53,gilt if z in [13,-3] else copper,'Bronze')
    for i in range(2):
        braid(0,y,4+4.2*i,5.93,5.32,.72,red,dz=s*(1 if i else -1)*2.3)
    ell((0,y,-8.44),(4.2,2.69,6.65),skin,'Skin')
    band(0,y,-5.45,4.23,3.49,3.92,deep)
    for i in range(4):
        x=2.82-i*1.88
        length=[5.43,6.8,6.11,4.38][i]
        smooth([(x,y,-11.47),(x,y-.65*s,-12.7-length*.4),(x-.27,y-1.51*s,-11.59-length),(x-.58,y-2.34*s,-11.15-length)],
               [1.02,.95,.83,.5],skin,'Skin',8)
    smooth([(2.81,y-.1*s,-6.58),(4.34,y-.96*s,-9.3),(4.45,y-2.3*s,-11.69),(3.77,y-2.98*s,-12.45)],
           [1.3,1.43,1.21,.75],skin,'Skin',9)
manifest,objects=export_meshes('SM_Pilgrim_',out)
assert len(manifest)==14
print('PILGRIM_TOTAL',sum(v['triangles'] for v in manifest.values()))
scene.world=b.data.worlds.new('Spring dawn')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.36,.44,1)
def lamp(name,direction,power,angle,rgb):
    b.ops.object.light_add(type='SUN',location=direction)
    obj=b.context.object
    obj.name=name
    obj.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler()
    obj.data.energy=power
    obj.data.angle=radians(angle)
    obj.data.color=rgb
lamp('Warm sun',(200,130,250),4.5,19,(1,.81,.63))
lamp('Sky return',(-185,90,175),2.3,20,(.65,.89,1))
lamp('Edge',(-20,-120,55),2.7,13,(.93,.73,.54))
def camera(name,eye,centre,scale):
    b.ops.object.camera_add(location=eye)
    obj=b.context.object
    obj.name=name
    obj.rotation_euler=(V(centre)-V(eye)).to_track_quat('-Z','Y').to_euler()
    obj.data.type='ORTHO'
    obj.data.ortho_scale=scale
    obj.data.clip_end=8000
    scene.camera=obj
    return obj
cams=[camera('Rear',(-390,133,56),(0,0,0),204),camera('Portrait',(340,-108,91),(0,0,64),73),camera('Front',(391,170,54),(0,0,0),204)]
scene.render.resolution_x=768
scene.render.resolution_y=1200
scene.render.film_transparent=False
scene.cycles.samples=10
scene.cycles.max_bounces=4
scene.render.filepath='//Pilgrim.png'
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=224
            v.region_3d.view_location=(0,0,0)
            v.region_3d.view_rotation=V((-1,-.33,-.15)).to_track_quat('-Z','Y')
sc = b.context.scene
assert abs(sc.unit_settings.scale_length-.01)<1e-7
parts = {o.name.removeprefix('SM_Pilgrim_'):o for o in sc.objects if o.type=='MESH'}
assert len(parts)==14
for o in parts.values():
    o.rotation_euler = (0,0,0)
b.context.view_layer.update()
world = {n:o.matrix_world.copy() for n,o in parts.items()}
for name,o in parts.items():
    o.parent = None
    o.data.transform(world[name])
    o.matrix_world = Matrix.Identity(4)

# Rig coordinates in cm, +X forward, +Y left in Blender. The FBX reader
# reflects the Y coordinates to Unreal. Bone axes follow anatomical segments.
joints = {}
def bone(name, parent, start, end):
    if start is None:
        start = tuple(world[name].translation)
    if isinstance(end,str):
        end = tuple(world[end].translation)
    joints[name] = parent,start,end

bone('Root',None,(0,0,-90),(0,0,-75))
bone('Waist','Root',None,'Chest')
bone('Chest','Waist',None,(0,0,35))
bone('Spine','Chest',(0,0,35),(0,0,56))
bone('Neck','Spine',(0,0,56),'Head')
bone('Head','Neck',None,(0,0,82))
bone('Scarf','Spine',None,(-19,13,38))
bone('Ribbon','Scarf',(-19,13,38),(-27,20,18))
bone('Hem','Ribbon',(-27,20,18),(-30,27,-6))
for side,sgn in (('L',1),('R',-1)):
    bone('Thigh'+side,'Waist',None,'Shin'+side)
    bone('Shin'+side,'Thigh'+side,None,'Foot'+side)
    bone('Foot'+side,'Shin'+side,None,(15,10*sgn,-86))
    bone('Arm'+side,'Spine',None,'Forearm'+side)
    bone('Forearm'+side,'Arm'+side,None,(0,22*sgn,-5))
    bone('Hand'+side,'Forearm'+side,(0,22*sgn,-5),(0,22*sgn,-17))

arm = b.data.armatures.new('SpringEnvoy')
rig = b.data.objects.new('Armature',arm)
sc.collection.objects.link(rig)
b.ops.object.select_all(action='DESELECT')
rig.select_set(True)
b.context.view_layer.objects.active = rig
b.ops.object.mode_set(mode='EDIT')
for n,(parent,head,tail) in joints.items():
    joint = arm.edit_bones.new(n)
    joint.head,joint.tail = head,tail
    if parent:
        joint.parent = arm.edit_bones[parent]
        joint.use_connect = (joint.parent.tail-joint.head).length<.0001
b.ops.object.mode_set(mode='OBJECT')
arm.display_type = 'OCTAHEDRAL'
rig.show_in_front = True

def blend(start,end,t):
    u = min(max((t-start)/(end-start),0.),1.)
    return u*u*(3-2*u)

# Ease the tunic onto the belt, split coat panels onto the thighs, and wrap
# the flexible layers of each sleeve/boot across its anatomical joint.
def pair(a,b0,t):
    if t < .004: return [(a,1.)]
    if t > .996: return [(b0,1.)]
    return [(a,1-t),(b0,t)]

def skin(part,pos):
    x,y,z = pos
    suffix = part[-1]
    if part=='Chest':
        if z<22: return pair('Waist','Chest',blend(10,21,z))
        return pair('Chest','Spine',blend(22,43,z))
    if part=='Head':
        if x < -12 and z<74:
            return pair('Spine','Head',.29+.71*blend(39,74,z))
        if z<56: return pair('Spine','Neck',blend(51,56,z))
        return pair('Neck','Head',blend(56,61,z))
    if part=='Scarf':
        if z>47: return pair('Spine','Scarf',blend(54,47,z))
        if z>28: return pair('Scarf','Ribbon',blend(46,29,z))
        return pair('Ribbon','Hem',blend(26,10,z))
    if part=='Waist' and z<4 and abs(y)<11 and abs(x)>11:
        return pair(part,'ThighL' if y>0 else 'ThighR',
                    .53*blend(4,-17,z)*blend(0,8,abs(y)))
    if part.startswith('Thigh'):
        if z>-14: return pair('Waist',part,blend(5,-14,z))
        return pair(part,'Shin'+suffix,.65*blend(-37,-48,z))
    if part.startswith('Shin'):
        if z>-50: return pair(part,'Thigh'+suffix,.58*blend(-50,-41,z))
        return pair(part,'Foot'+suffix,.51*blend(-75,-81,z))
    if part.startswith('Foot'):
        return pair(part,'Shin'+suffix,.51*blend(-83,-76,z))
    if part.startswith('Arm'):
        if z>44: return pair(part,'Spine',.61*blend(44,56,z))
        return pair(part,'Forearm'+suffix,.49*blend(28,21,z))
    if part.startswith('Forearm'):
        if z>14: return pair(part,'Arm'+suffix,.58*blend(15,23,z))
        return pair(part,'Hand'+suffix,blend(-3,-8,z))
    return [(part,1.)]

b.ops.object.select_all(action='DESELECT')
for name,o in parts.items():
    o.select_set(True)
    groups = {n:o.vertex_groups.new(name=n) for n in joints}
    for v in o.data.vertices:
        for n,w in skin(name,v.co):
            groups[n].add([v.index],w,'REPLACE')
b.context.view_layer.objects.active = parts['Waist']
b.ops.object.join()
mesh = b.context.object
mesh.name = 'SK_ShenTingHero'
mesh.data.name = mesh.name
modifier = mesh.modifiers.new('SpringEnvoy','ARMATURE')
modifier.object = rig
mesh.parent = rig
rig.select_set(True)
b.context.view_layer.objects.active = rig
b.context.view_layer.update()
assert len(mesh.data.materials)==4 and mesh.data.color_attributes.get('Col') and mesh.data.uv_layers.active
assert all(abs(sum(g.weight for g in v.groups)-1.)<.00001 for v in mesh.data.vertices)
deforming = sum(len(v.groups)>1 for v in mesh.data.vertices)
assert deforming>2000
print('JC_RIG_SKIN',len(mesh.data.vertices),deforming,len(arm.bones),len(mesh.data.loop_triangles))
(out/'bind.json').write_text(json.dumps({n:[parent,[x,-y,z]] for n,(parent,(x,y,z),_) in joints.items()},indent=2))


assert len(arm.bones)==21
assert set(m.name for m in mesh.data.materials)=={'Silk','Skin','Bronze','Lacquer'}
print('JC_DETAIL_MATERIALS',[m.name for m in mesh.data.materials])
# The reference rig is appended into the finished asset as local actions.
# Keep only the mesh and armature in the exported FBX.
b.ops.export_scene.fbx(filepath=str(out/(mesh.name+'.fbx')),use_selection=True,
    object_types={'MESH','ARMATURE'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
    mesh_smooth_type='FACE',use_triangles=True,add_leaf_bones=False,armature_nodetype='NULL',
    bake_anim=False)
with b.data.libraries.load(str(root/'Art/JinCi_PilgrimRig.blend'),link=False) as (source,dest):
    dest.actions=[n for n in source.actions if n.startswith('A_ST_')]
assert len(dest.actions)==9
for a in dest.actions:a.use_fake_user=True
rig.animation_data_create()
rig.animation_data.action=b.data.actions['A_ST_Idle']
rig.show_in_front=False
scene.render.fps=60
scene.frame_start=1
scene.frame_end=181
scene.frame_set(1)
if '--publish' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    import shutil
    shutil.copyfile(out/(mesh.name+'.fbx'),out.parent.parent/(mesh.name+'.fbx'))
if '--preview' in sys.argv:
    scene.cycles.samples=4
    camera('Face',(330,-20,62),(1,0,65),70)
    for angle in ('Face','Portrait','Rear','Front'):
        scene.camera=b.data.objects[angle]
        scene.render.resolution_y=910 if angle in ('Portrait','Face') else 1200
        scene.render.filepath=str(out/(angle+'.png'))
        b.ops.render.render(write_still=True)
