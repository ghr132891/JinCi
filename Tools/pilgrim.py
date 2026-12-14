"""Build the original Spring Envoy in UE centimetres. No external texture dependencies.

Blender -b --factory-startup --python-exit-code 1 -P Tools/pilgrim.py -- --preview
Blender -b --factory-startup --python-exit-code 1 -P Tools/pilgrim.py -- --publish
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
out=root/'Saved/Pilgrim'
out.mkdir(exist_ok=True,parents=True)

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
joint('Chest',(0,0,10),'Waist')
loom([(9.5,11.5,15),(15.5,12.5,16.7),(21,11.8,16.2),(31,12.3,17.5),(40,13.8,19.4),(47,12.9,20.7),(50.6,11.3,21.5),(54,9,18),(57,7.8,10)],indigo,n=48,flutes=.027)
# Left over right cross lapels, under collar and bound edge.
for s in (-1,1):
    points=[(6,-9*s,55),(8.45,-8.5*s,51),(11.63,-5*s,46),(13.5,0,40)]
    if s==1:points+=[(13.6,5*s,34),(11,10,28),(6.7,14.7,22),(2,16.2,15.5)]
    smooth(points,2.18,teal)
    smooth([(x+1.72,y-.84*s,z+.61) for x,y,z in points],.4,cream)
    smooth([(x+2.04,y+.81*s,z-.59) for x,y,z in points],.33,gilt,'Bronze')
    smooth([(x+2.11,y,z) for x,y,z in points],.43,celadon)
    smooth([(4,14*s,16),(8.77,11.6*s,20.3),(9.3,11.9*s,26.6),(9.37,12.2*s,29.8),(7.6,13.6*s,34.65)],[.25,.63,.63,.5,.1],denim)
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
# Two wind-blown collar loops and one half hitch.
loom([(47.4,10.6,12.7),(51,13.6,16.4),(56.7,11.9,14.1),(59,9.6,10.8)],berry,flutes=.029)
for i in range(3):
    braid(0,0,51.5+2.5*i,13.4-.66*i,15.9-.67*i,2.1,value(red,1.1-.17*i),dz=(i-1)*2.17,n=72)
braid(0,0,57.4,12.26,14.2,.38,orange,dz=2.18)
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
    for w in (-1,1):tube([pt(i/n,w) for i in range(n+1)],.195,berry,n=5)
    for k in range(2):
        tube([pt(.831+.07*k-.023*cos(i*.35),i/10) for i in range(-10,11)],.24,gilt,'Bronze',6)
streamer(0)
streamer(1)
joint('Head',(0,0,62),'Chest')
loom([(51,6.7,7),(55,5.6,6),(61,5.4,5.9),(68,6,6.6)],skin,'Skin')
# Skull, sloping cheek, narrow jaw and temple. Slight forward chin.
loom([(58.7,1.85,2.5,7.1),(59.6,4.8,4.6,4.95),(61.8,7.28,6.3,2.38),
      (65.1,8.84,7.7,.78),(67.6,9.43,8.25,.29),(69.6,9.1,8.21,.28),
      (72.8,9.47,8.13,.23),(76.1,9.3,8.13,-.16),(79.4,7.76,7.32,-.64),
      (81.75,5.34,5.13,-.8),(82.4,1.33,1.6,-.9)],skin,'Skin',40)
# Nose plane and lips.
loom([(64.03,.65,1.1,9.26),(64.84,1.35,1.28,10.05),(65.7,1.01,1.08,10.09),
      (68.15,.81,.92,9.37),(71.09,.56,.99,9.1)],skin,'Skin',16)
for s in (-1,1):
    ell((9.91,.96*s,64.71),(.62,.57,.47),skin,'Skin',10,5)
    ell((10.32,.99*s,64.41),(.21,.25,.12),leather,'Skin',9,5)
    smooth([(9.68,0,62.65),(9.58,.55*s,62.77),(9.46,1.35*s,62.48),(9.27,2*s,62.54)],[.19,.23,.18,.035],lip,'Skin')
    smooth([(9.72,0,62.19),(9.63,1*s,62.24),(9.3,1.8*s,62.43)],[.24,.18,.04],blush,'Skin')
    ell((.4,8.12*s,66.69),(1.77,1.23,3.06),skin,'Skin',16,8)
    ell((.5,9.05*s,66.86),(1.18,.57,1.88),blush,'Skin',12,6)
    circ(1.07,8.87*s,63.34,.91,1.2,.18,gilt,n=18)
    ell((1.09,8.9*s,61.74),(.56,.5,.86),jade,'Lacquer',12,6)
    # Eyes follow the curved forehead in plan.
    def eyeplane(a,z,h=0):
        return (9.46*sqrt(1-(a/8.29)**2)+.22+h,a*s,z)
    for i in range(12):
        a=1.28+i*.342
        d=a+.342
        def lid(t,q):
            return eyeplane(t,68.45+.082*(t-1.29)+q*max(0,sin(pi*(t-1.28)/4.104)),.155)
        add([lid(a,.643),lid(a,-.491),lid(d,-.491),lid(d,.643)],[(0,1,2,3)] if s==1 else [(3,2,1,0)],cream,'Skin')
    ell(eyeplane(3.15,68.64,.18),(.345,.674,.68),eye,'Lacquer',14,8)
    ell(eyeplane(2.94,68.84,.53),(.062,.137,.157),cream,'Lacquer',8,5)
    smooth([eyeplane(a,z,.24) for a,z in [(1.26,68.54),(2.71,69.13),(4.06,69.25),(5.46,68.98),(5.95,69.2)]],
           [.065,.155,.175,.13,.034],hair,'Skin',6)
    smooth([eyeplane(a,z,.23) for a,z in [(1.28,68.52),(2.35,68.1),(3.47,68.065),(5.37,68.81)]],
           [.032,.08,.095,.028],leather,'Skin',6)
    smooth([eyeplane(a,z,.19) for a,z in [(1.19,70.53),(2,70.65),(3.73,70.96),(5.08,71.28),(6.06,71.14)]],
           [.177,.424,.407,.285,.081],hair,'Skin',8)
    smooth([eyeplane(a,z,.24) for a,z in [(1.75,67.1),(3.12,67.02),(4.12,67.25)]],
           [.016,.06,.03],blush,'Skin',5)
loom([(58.93,3.59,4.93,-5.87),(63.55,5.6,7.81,-5.14),(69,6.89,8.94,-4.27),
      (73,8.16,9.19,-2.74),(76,10.8,9.63,-1.8),(80.68,9.45,8.61,-2.1),
      (83.94,5.86,5.5,-2.41),(84.7,2.1,2,-2.81)],hair,'Lacquer',40)
for s in (-1,1):
    # Swept bangs, tied-off side locks and carved strands.
    for k in range(9):
        f=k/8
        points=[(-3,-.6*s,83.5),(1.48,4.13*s,82.1-f),(5.2+2.1*f,(6.35-2.2*f)*s,79-f*1.6),
            (5.1+4.12*f,(8.4-5.21*f)*s,76.6-1.18*f),(4+3.9*f,(8.71-3.38*f)*s,72.88-1.2*f)]
        if k>4:
            points=[(-3,-.6*s,83.5),(2.5,3.1*s,82.4),(7.2,(3.1-f)*s,80.57),(9.66,(1.24+.32*k)*s,76.8),
                    (9.3-.95*(8-k),(5.66+.41*(8-k))*s,74.94-.18*(8-k)),(5.26,(7.83+.16*(8-k))*s,72.9-.33*(8-k))]
        smooth(points,[.57,1.4,1.26,.88,.66,.065] if k>4 else [.57,1.4,1.26,.88,.11],value(hair,rng.uniform(1,1.86)),'Lacquer',7)
    smooth([(4.9,7.85*s,76.69),(3.7,8.32*s,72.22),(3.48,8.31*s,68.5),(4,7.3*s,63.4),(3.04,6.7*s,61.2)],
           [1.27,1.21,1.17,.74,.076],hair,'Lacquer',9)
    for k in range(5):
        y=(2.12+1.295*k)*s
        smooth([(-6.89,y*.71,60.3),(-10.35+.68*k,y,66.3),(-11.39+.77*k,y,74.9),(-9.33+.52*k,y*.89,80),(-4,y*.3,84.8)],
               [.38,.92,1.11,.9,.42],value(hair,1.54+.17*k),'Lacquer',8)
        smooth([(-6.85,y*.7,60.1),(-11.16+.68*k,y,66.25),(-12.34+.77*k,y,74.83),(-10.17+.52*k,y*.89,79.85),(-4,y*.3,84.95)],
               [.08,.123,.18,.14,.1],sheen,'Lacquer',5)
    # Pair of red-braided temple cords.
    smooth([(-4,3*s,82.9),(-8,6.95*s,78),(-11.89,4.5*s,75),(-12.6,0,74)],.33,red)
ell((-6.54,0,84.3),(6.62,5.66,5.85),hair,'Lacquer')
for k in range(-4,5):
    r=5.82*sqrt(1-(k*.213)**2)
    circ(-6.36+1.27*k,0,84.61,r*.94,r,.31,value(sheen,.65),'Lacquer',24)
braid(-6.9,0,82.5,6.16,5.45,.73,red)
braid(-6.9,0,83.36,6.45,5.48,.34,gilt,'Bronze')
tube([(-5.9,-9.7,82.84),(-6.9,10.71,85.39)],.43,copper,'Bronze')
ell((-7,10,85.3),(1.59,1.57,1.59),jade,'Lacquer')
ell((-7,11.44,85.5),(.65,.62,.7),gilt,'Bronze')
plaque(-13.22,0,73.9,2.52,-1)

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
    loom([(21,7.34,6.76,0,y+s*2),(24,8.18,7.46,-.35,y+2*s),(28,8.39,7.95,-.68,y+1.84*s),
          (35,7.95,7.24,-.39,y+1.09*s),(41.8,8.39,7.45,.13,y+.61*s),(47,8.27,7.38,0,y),
          (50,7.49,7.12,0,y),(54,4.41,4.16,0,y),(55,2.01,1.76,0,y)],denim,n=32,flutes=.025)
    loom([(39.51,9.65,8.67,0,y+s),(43.72,9.33,8.38,0,y+s),(49,8.96,8.02,0,y),
          (53.68,7.28,6.75,0,y),(55.55,5.04,4.57,0,y),(56.24,1.7,2.2,0,y)],teal,n=32)
    for z,r,c in [(39.6,.52,copper),(40.71,.44,gilt),(43.08,.39,celadon),(24.63,.75,teal),(22.6,.46,gilt)]:
        braid(0,y+s*(1 if z>30 else 2),z,9.42 if z>30 else 8.1,8.5 if z>30 else 7.41,r,c,'Bronze' if c in (copper,gilt) else 'Silk')
    for i in range(-2,3):
        a=i*.51
        ell((9.28*sin(a),y+s+8.37*cos(a)*s,45.4),(.79,.77,.8),gilt,'Bronze',10,5)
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
# Relaxed display pose for Blender. UE receives the neutral joint meshes.
for s,side in ((-1,'L'),(1,'R')):
    objects['Arm'+side].rotation_euler=(radians(-s*9),radians(7),0)
    objects['Forearm'+side].rotation_euler=(0,radians(-16),0)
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
cams=[camera('Rear',(-390,133,56),(0,0,0),204),camera('Portrait',(340,-108,91),(0,0,61),72),camera('Front',(391,170,54),(0,0,0),204)]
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
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Pilgrim.blend'
    assert not dest.exists(),'Keep existing artist edits. Use a fresh target.'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if '--preview' in sys.argv:
    for cam in cams:
        scene.camera=cam
        scene.render.resolution_y=910 if cam.name=='Portrait' else 1200
        scene.render.filepath=str(out/(cam.name+'.png'))
        b.ops.render.render(write_still=True)
