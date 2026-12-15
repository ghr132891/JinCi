"""Independent high-detail Shen Ting mesh for the original Spring Envoy clips.
Blender -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_detail.py -- --preview
Use --mingche for the current model, --yanqing, --zhaolin, --qingheng, --lingxiao, --huaijin, --langyu, --jiyue, --heng, --lan, --yun, --jade or --heron for earlier portraits. Use --publish to publish a new .blend and the sole final character FBX.
"""
import sys
from contextlib import contextmanager, nullcontext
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
from shenting_hand import hand
assert sum(key in sys.argv for key in ('--heron','--jade','--yun','--lan','--heng','--jiyue','--langyu','--huaijin','--lingxiao','--qingheng','--zhaolin','--yanqing','--mingche'))<=1
mingche='--mingche' in sys.argv
yanqing='--yanqing' in sys.argv
zhaolin='--zhaolin' in sys.argv
qingheng='--qingheng' in sys.argv
lingxiao='--lingxiao' in sys.argv
huaijin='--huaijin' in sys.argv
langyu='--langyu' in sys.argv
jiyue='--jiyue' in sys.argv
heng='--heng' in sys.argv
lan='--lan' in sys.argv
yun='--yun' in sys.argv
jade_hero='--jade' in sys.argv or yun or lan or heng or jiyue or langyu or huaijin or lingxiao or qingheng or zhaolin or yanqing or mingche
heron='--heron' in sys.argv or jade_hero
if mingche:
    import mingche_mantle as mantle
    from mingche_hair import hairstyle
    from mingche_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Mingche/mesh'
    target=root/'Art/JinCi_ShenTingMingche.blend'
elif yanqing:
    import qingheng_mantle as mantle
    from yanqing_hair import hairstyle
    from yanqing_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Yanqing/mesh'
    target=root/'Art/JinCi_ShenTingYanqing.blend'
elif zhaolin:
    import qingheng_mantle as mantle
    from zhaolin_hair import hairstyle
    from zhaolin_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Zhaolin/mesh'
    target=root/'Art/JinCi_ShenTingZhaolin.blend'
elif qingheng:
    import qingheng_mantle as mantle
    from qingheng_hair import hairstyle
    from qingheng_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Qingheng/mesh'
    target=root/'Art/JinCi_ShenTingQingheng.blend'
elif lingxiao:
    import huaijin_mantle as mantle
    from lingxiao_hair import hairstyle
    from lingxiao_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Lingxiao/mesh'
    target=root/'Art/JinCi_ShenTingLingxiao.blend'
elif huaijin:
    import huaijin_mantle as mantle
    from huaijin_hair import hairstyle
    from huaijin_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Huaijin/mesh'
    target=root/'Art/JinCi_ShenTingHuaijin.blend'
elif langyu:
    import langyu_mantle as mantle
    from langyu_hair import hairstyle
    from langyu_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Langyu/mesh'
    target=root/'Art/JinCi_ShenTingLangyu.blend'
elif jiyue:
    import jiyue_mantle as mantle
    from jiyue_hair import hairstyle
    from jiyue_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Jiyue/mesh'
    target=root/'Art/JinCi_ShenTingJiyue.blend'
elif heng:
    import heng_mantle as mantle
    from heng_hair import hairstyle
    from heng_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Heng/mesh'
    target=root/'Art/JinCi_ShenTingHeng.blend'
elif lan:
    import lan_mantle as mantle
    from lan_hair import hairstyle
    from lan_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Lan/mesh'
    target=root/'Art/JinCi_ShenTingLan.blend'
elif yun:
    import yun_mantle as mantle
    from yun_hair import hairstyle
    from yun_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Yun/mesh'
    target=root/'Art/JinCi_ShenTingYun.blend'
elif jade_hero:
    import jade_mantle as mantle
    from jade_hair import hairstyle
    from jade_face import portrait, track_vertices, expressions, proportions
    out=root/'Saved/Jade/mesh'
    target=root/'Art/JinCi_ShenTingJade.blend'
elif heron:
    import heron_mantle as mantle
    from heron_hair import hairstyle
    from heron_face import portrait, track_vertices, expressions
    out=root/'Saved/Heron/mesh'
    target=root/'Art/JinCi_ShenTingHeron.blend'
else:
    import shenting_mantle as mantle
    from shenting_hair import hairstyle
    from shenting_face import portrait
    out=root/'Saved/Willow/mesh'
    target=root/'Art/JinCi_ShenTing.blend'
if '--publish' in sys.argv:
    assert not target.exists(), 'Keep existing artist edits.'
out.mkdir(exist_ok=True,parents=True)

# Male hero variant. Keep the bind pose and the four shared channel names.
from pilgrim_shapes import colour
deep,indigo,denim,dusk,teal,jade,celadon,cream,copper,gilt,red,berry,orange,leather,skin=map(colour,
'101D2D 152B42 243C54 162235 123E47 277668 87AC97 E8D4AB B47F4B E3BE78 852A25 471A21 B66D45 432C2C E8B28E'.split())
if mingche:
    deep,indigo,denim,dusk,teal,jade,celadon,cream,copper,gilt,red,berry,orange,leather,hide=map(colour,
        '171D24 202D36 34424C 1C2024 304247 485D60 787E7B 9C9984 675548 957A53 41313A 212432 665458 352D2C 473831'.split())
joint('Waist',(0,0,1))
loom([(-10,10,15),(-6,12,18),(3,12,17.6),(9,11.8,16),(15,11.7,15.8)],deep,flutes=.022)
band(0,0,11.6,12.6,17.2,7.4,red)
braid(0,0,14.8,12.9,17.35,.58,berry,dz=.7)
braid(0,0,13.9,13,17.3,.29,gilt,'Bronze',dz=.7)
band(0,0,8,13.26,18.02,6.9,leather,'Lacquer')
for z in (5.3,10.65):braid(0,0,z,13.45,18.18,.32,copper,'Bronze')
if mingche:
    # Worn rectangular belt clasp, two stitches and a short tucked end.
    for x,y,z,rx,ry,rz,col in [(13.38,0,8,1.18,4.46,2.86,copper),(14.04,0,8,.92,3.76,2.28,leather)]:
        ell((x,y,z),(rx,ry,rz),col,'Bronze' if col==copper else 'Lacquer',18,8)
    for s in (-1,1):
        ell((14.71,s*2.13,8),(.38,.43,.47),gilt,'Bronze',10,5)
    smooth([(12.74,5.45,7.9),(12.06,8.44,7.55),(10.04,12.7,6.4),(7.54,15.73,4.3)],.85,hide,'Lacquer')
else:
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
    elif not mingche:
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
        z=5.4-t*((30 if sign<0 else 25)+(4 if jade_hero else 0)-4.73*abs(u))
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
    if jade_hero and not mingche: mantle.flap(sign,flap)
from math import exp

def bell(x,width):
    return exp(-(x/width)**2)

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
if heron: mantle.neckline(coat)

def tunic(a,z):
    rx,ry=section(coat,z)
    crease=(.25*sin(10*a+.12*z)+.12*sin(17*a-.21*z)+.25*cos(.86*z+5*a))*sin(a)**2
    return ((rx+crease)*cos(a),(ry+crease)*sin(a),z)
solid([[tunic(i*tau/68,9.5+47.5*k/38) for i in range(68)] for k in range(39)],indigo,'Silk')
if heron:
    mantle.robe(tunic,cloth_panel)
else:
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
if not mingche:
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
        if yanqing or zhaolin or qingheng or lingxiao or huaijin or langyu or jiyue or heng or lan:
            # Follow the narrower coat rather than bridging it with a free cord.
            def back_dart(t):
                a=pi-s*(.34+.37*t+.052*sin(1.5*pi*t))
                x,y,z=tunic(a,29.-13.*t)
                d=.18-.76*(2.*t-1.)**4
                return x+d*cos(a),y+d*sin(a),z
            tube([back_dart(i/24.) for i in range(25)],.34,denim,n=6)
        else:
            smooth([(-14,5*s,28),(-13,8*s,24),(-11,10*s,22),(-9,11*s,16)],.67,denim)
    ell((-15.9,0,36.2),(1.86,8.64,8.64),deep)
    plaque(-17.7,0,36.2,7.9,-1)
mantle.collar()

joint('Scarf',(-11,-7,55),'Chest')
def streamer(idx):
    n=28
    def pt(t,w):
        q=1 if idx else -1
        depth=59 if idx else 38
        if mingche:
            # Narrow ends follow the left shoulder with the existing scarf rig.
            depth=55 if idx else 42
        x=-11-9.8*sin(2.8*t)-13*t-3.6*cos(7.4*t)+.44*w*w+1.5*sin(t*3.4+w*.7)
        y=-9-12*t-q*(4.8*t+5*sin(t*3.12))+sin(6.8*t)*2+w*(5.1 if idx else 3.6)
        z=54-t*depth+.45*w+1.2*sin(t*5.1)+max(0,t-.9)*32*abs(w)
        if mingche:
            # Feed the two ends into the left shoulder, away from the bound hair.
            root_fold=max(0.,1.-t/.21)**2
            x+=1.63*t+.76*sin(2.38*w+4.41*t)+5.15*root_fold
            y-=4.78+.41*sin(t*3.12)+w*(1.86 if idx else 1.39)
            z-=3.43*root_fold+.67*sin(pi*.84*t+w*.63)
        return x,y,z
    for u,v,c in [(-1,-.84,berry),(-.84,-.76,orange),(-.76,0,red),(0,.78,value(red,.88)),(.78,.86,orange),(.86,1,berry)]:
        p=[pt(i/n,w) for i in range(n+1) for w in (u,v)]
        add(p,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],c,'Silk')
    for w in (-1,1):
        tube([pt(i/n,w) for i in range(n+1)],.195,berry,n=5)
        if mingche: continue
        for i in range(2,27):
            tube([pt((i+k*.69)/n,.687*w) for k in (0,.5,1)],.067,gilt,n=5)
    if mingche: return
    for k in range(2):
        tube([pt(.831+.07*k-.023*cos(i*.35),i/10) for i in range(-10,11)],.24,gilt,'Bronze',6)
streamer(0)
streamer(1)
joint('Head',(0,0,62),'Chest')
portrait(section,cloth_panel)
hairstyle()
if jade_hero: proportions()

for s,suffix in ((-1,'L'),(1,'R')):
    y=s*10
    joint('Thigh'+suffix,(0,y,1),'Waist')
    loom([(-45,6.65,6.63,0,y),(-40,7.58,7.4,0,y),(-34,8.3,8,0,y),(-28,9,8.7,0,y),(-12,10.2,9,0,y),(-3,10,9.4,0,y),(2,8.33,8,0,y)],deep,n=24,flutes=.028)
    # Split skirt fronts and rear panels move with the stride.
    def cloth(t,q):
        a=s*(-1.51+q*4.57)
        w=1+.031*sin(10*a+.074*t)
        x=(11.63+3.52*t)*cos(a)*w-1.6*t
        z=5.4-((26.5 if jade_hero else 23)+11*q+6*sin(pi*q)+3*sin(2*pi*q))*t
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
    if jade_hero and not mingche: mantle.skirt(s,cloth)
    ell((0,y,-41.5),(6.81,6.97,6.65),deep,n=16)
    joint('Shin'+suffix,(0,y,-42),'Thigh'+suffix)
    loom([(-81,4.92,4.84,0,y),(-74,5.26,5.33,0,y),(-70,5.41,5.52,0,y),(-59,6.37,6.44,-.56,y),
          (-52,7.37,6.95,-.51,y),(-46,6.74,6.52,0,y),(-42,6.43,6.29,0,y)],dusk,n=24)
    for i in range(6):
        r=5.43+.29*i
        braid(-.07*i,y,-72+3.91*i,r,r,.85,deep if i%2 else indigo,dz=s*1.26,n=30)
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
    solid([[sleeve_point(i*tau/42,z) for i in range(42)] for z in
           [21.,23.,24.]+[25+j*.39 for j in range(40)]+[42,45,47,50,54,55]],denim,'Silk')
    mantle.sleeve(s)
    if not mingche:
        for z,r,c in [(24.63,.75,teal),(23.18,.19,celadon),(22.6,.46,gilt)]:
            braid(0,y+s*2,z,8.1,7.41,r,c,'Bronze' if c==gilt else 'Silk')
    if mingche or yanqing or zhaolin or qingheng or lingxiao or huaijin or langyu or jiyue or heng or lan or yun: mantle.tailor(s)
    y=s*22
    joint('Forearm'+suffix,(0,y,22),'Arm'+suffix)
    loom([(-5,4.11,3.42,0,y),(3,4.92,4.05,0,y),(12,5.8,5.5,0,y),(19,6.95,6.32,0,y),(23,6.67,6.1,0,y)],indigo,n=24)
    loom([(-4,4.5,3.86,0,y),(0,5.13,4.37,0,y),(13,6.35,5.93,0,y),(15,6.35,5.92,0,y)],leather,'Lacquer',24)
    if not mingche:
        for z,r,k in [(-3,4.8,4),(0,5.19,4.4),(13,6.4,5.93),(15,6.38,5.9)]:
            braid(0,y,z,r,k,.53,gilt if z in [13,-3] else copper,'Bronze')
    for i in range(2):
        braid(0,y,4+4.2*i,5.93,5.32,.72,red,dz=s*(1 if i else -1)*2.3)
    hand(s)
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
if heron: track_vertices(parts['Head'].data)
b.context.view_layer.objects.active = parts['Waist']
b.ops.object.join()
mesh = b.context.object
mesh.name = 'SK_ShenTing'+out.parent.name
if heron: expressions(mesh)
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
@contextmanager
def skinned_pose():
    # Blender 5.2 writes a second, mesh-only bind pose when shape keys are
    # present. For this one-mesh export the full armature pose already
    # includes that node. Limit the hook to this export in this process.
    from io_scene_fbx import export_fbx_bin as exporter
    original=exporter.fbx_data_bindpose_element
    full=[]
    def bind(root,obj,data,scene_data,arm_obj=None,mat_world_arm=None,bones=()):
        if arm_obj is None and obj.bdata==mesh:
            return
        full.append(len(bones))
        return original(root,obj,data,scene_data,arm_obj,mat_world_arm,bones)
    exporter.fbx_data_bindpose_element=bind
    try:
        yield
    finally:
        exporter.fbx_data_bindpose_element=original
    assert full==[21],full
    print("JC_HERON_BIND armatures=1 bones=21")

with skinned_pose() if heron else nullcontext():
    b.ops.export_scene.fbx(filepath=str(out/(mesh.name+'.fbx')),use_selection=True,
        object_types={'MESH','ARMATURE'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
        mesh_smooth_type='FACE',use_mesh_modifiers=not heron,use_triangles=True,add_leaf_bones=False,armature_nodetype='NULL',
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
elif '--draft' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(out/'ShenTing.blend'),compress=True)
if '--preview' in sys.argv:
    scene.cycles.samples=4
    camera('Face',(330,-20,62),(1,0,65),70)
    for angle in ('Face','Portrait','Rear','Front'):
        scene.camera=b.data.objects[angle]
        scene.render.resolution_y=910 if angle in ('Portrait','Face') else 1200
        scene.render.filepath=str(out/(angle+'.png'))
        b.ops.render.render(write_still=True)
