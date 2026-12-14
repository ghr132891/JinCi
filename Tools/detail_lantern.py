"""Hanging silk lanterns. World coordinates are centimetres in the court frame."""
import jinci_art as j
from math import sin, cos, pi, sqrt
from random import Random

silk=j.linear('D53619')
fringe=j.linear('A32012')
wire=j.tint(j.bronze,.78)
brass=j.tint(j.gold,.79)
def lantern(x,y,z):
    """z is the centre of the shade. Branches project from the longitudinal beam."""
    rng=Random(int(14021+y))
    phase=rng.uniform(-.18,.18)
    def pos(a,r,h):return (x+cos(a)*r,y+sin(a)*r,z+h)
    def ring(h,r,th,c,n=40):
        j.tube([pos(i*2*pi/n,r,h) for i in range(n+1)],th,c,6)
    def cylinder(h,k,r,c,n=40):j.col(x,y,z+h,z+k,r,c,n)
    def ellipse(ax,by,h,radius,c,turn=0):
        j.tube([pos(turn,ax*cos(i*pi/12),h+by*sin(i*pi/12)) for i in range(25)],radius,c,6)
    # Bronze bracket, chased flower pivot and a triangular stay.
    j.beam((x+4,y,z+170),(x+122,y,z+170),6,6,j.tea)
    j.tube([(x+94,y,z+119),(x+59,y,z+131),(x+45,y,z+155),(x+22,y,z+168)], [4,3,3,3],wire,8)
    j.tube([(x+51+10*cos(i*.26),y,z+145+10*sin(i*.26)) for i in range(25)],1.6,wire,6)
    j.bead(x+10,y,z+169,6,brass,12)
    j.tube([(x+10,y,z+169),(x,y,z+161),(x,y,z+82)],1.4,j.tea)
    for i in range(5):ellipse(3,5,80-i*8,1.12,brass,pi/2*(i%2))
    # A gently pleated lathed shade, cinched at the top and bottom.
    ribs=20
    n=ribs*4
    profile=[(-39,17),(-37,23),(-34,30),(-30,36),(-24,40),(-17,43),(-9,44.5),(0,45),
             (9,44.5),(17,43),(24,40),(30,36),(34,30),(37,23),(39,17)]
    verts=[]
    fs=[]
    for q,(h,r) in enumerate(profile):
        for i in range(n):
            a=phase+i*2*pi/n
            verts.append(pos(a,r*(1-.013*cos(2*pi*i/4)),h))
            if q:
                v=(q-1)*n+i
                w=(q-1)*n+(i+1)%n
                fs.append((v,w,w+n,v+n))
    j.add(verts,fs,silk,False)
    for i in range(ribs):
        a=phase+i*2*pi/ribs
        j.tube([pos(a,r*.99+.29,h) for h,r in profile],.65,fringe,5)
    for sign in (-1,1):
        for h,r in [(32,33.4),(33.4,31.6),(36,26)]:
            ring(h*sign,r,.58,brass,60)
        for h,k,r,c in [(37,39,24,wire),(39,41,22,brass),(41,47,19,j.tea),(47,49,21,wire),(49,50,20,brass),(50,53,15,j.tea)]:
            cylinder(*sorted((h*sign,k*sign)),r,c)
        for i in range(24):
            a=phase+i*pi/12
            j.tube([pos(a,19,41*sign),pos(a+.115,19.4,44*sign),pos(a,19,47*sign)],.92,brass,5)
        ring(44*sign,19,.58,wire)
    cylinder(53,58,[10,4],wire,24)
    ellipse(5,6,59,1.5,wire,pi/2)
    for i in range(4):
        a=i*pi/2+phase
        j.tube([pos(a,17,50),pos(a,10,54),pos(a,2,68)],.71,wire,5)
    # Plaited cords, a green stone bead and free individual silk strands.
    cylinder(-61,-53,[3,11],wire,20)
    j.bead(x,y,z-63,4.9,j.jade,12,1.21)
    cylinder(-76,-68,[6,3.2],fringe,20)
    for h in (-76,-73,-70):ring(h,5.3,.8,brass,20)
    for i in range(47):
        a=i*2.39996
        rad=8*sqrt((i+.5)/47)
        f=rng.uniform(-1.2,1.2)
        dx,dy=cos(a)*rad,sin(a)*rad
        j.tube([(x+.48*dx,y+.48*dy,z-73),(x+dx,y+dy,z-85),
                (x+dx+1.3+f,y+dy-.6,z-100),(x+dx*1.3+f+3.4,y+dy*1.2-2.5,z-rng.uniform(111,119))],
               [1,1.1,.84,.38],j.tint(fringe if i%6 else j.rust,rng.uniform(.65,1.33)),4)

def fittings():
    j.group('SM_Shades',(3060,0,642))
    for s in (-1,1):
        for y in (564,1042,1520):lantern(3060,y*s,642)
    # Inset runners and corner fittings on the central plaque.
    j.group('SM_Architrave',(3020,0,791))
    for sign in (-1,1):
        for y in (-186,186):
            z=791+sign*68
            j.box(2992,y,z,4,36,6,j.gold)
            j.box(2992,y,z-14*sign,4,6,32,j.gold)
            j.bead(2989,y,z,4,wire,12)
        j.box(2993,0,791+sign*83,6,430,5,wire)
        j.box(2992,0,791+sign*75,5,416,3,j.gold)
        j.box(2992,sign*205,791,5,3,153,j.gold)
        for t in range(-7,8):
            j.bead(2989,26*t,791+sign*83,2.1,j.gold,8)
