"""Xianyin. Open flared bells and a ragged ochre pennant below the elbow.
The lower ends stay on the NuoFinial drip points, in centimetres.
"""
from math import cos, sin, tau
from pilgrim_shapes import add, colour, ell, joint, tube, value
from nuo_votive import _link, _coin, _pennant

METAL='Bronze'
wood, cast, brass, patina, inner, jade, mist=map(colour,
    '4D3727 826440 BD9957 456956 2A211E 48967E 9CCAB0'.split())


def _bell(x, y, z, tall):
    # Crown to turned lip and up the dark inside. Dissimilar casting profiles
    # keep both bells legible even when each is just a few pixels wide.
    if tall:
        profile = ((0,3,cast),(2,4,brass),(3,8,cast),(5,9,patina),(6,10,brass),
                   (8,10,cast),(9,8.6,patina),(18,10.1,cast),(23,11.7,patina),
                   (24,12.6,brass),(26,12.7,cast),(27,12.1,patina),(33,14.4,cast),
                   (34,16.1,brass),(36,17,cast),(36,14.4,brass),(32,12.9,inner),
                   (24,10.6,inner),(9,8,inner))
        h, ribs = 36, 5
    else:
        profile = ((0,3,cast),(1,4,brass),(3,4.2,cast),(4,7,patina),
                   (6,8.4,cast),(10,10.8,cast),(13,11.6,patina),(14,12.7,brass),
                   (16,12.7,cast),(17,12.1,patina),(21,13.3,cast),(24,15,patina),
                   (26,16.6,brass),(28,16.9,cast),(28,15.4,brass),(24,13.7,inner),
                   (17,10.7,inner),(10,9.05,inner),(6,6.68,inner))
        h, ribs = 28, 6
    n = 4*ribs
    verts, fs, tones = [], [], []
    for j,(depth,r,c) in enumerate(profile):
        for i in range(n):
            a = tau*i/n
            radius = r*(1+.041*cos(ribs*a))
            dz = (2.2 if tall else 1.21)*cos(ribs*a)*max(0,1-(h-depth)/8)
            verts.append((x+radius*cos(a),y+radius*sin(a),z-depth+dz))
            if j:
                p, q = j*n+i, j*n+(i+1)%n
                fs.append((p-n,p,q,q-n))
                tones.append(value(c,.92+.18*sin(1.6*i+.64*j)))
    fs.extend([tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))])
    tones.extend([cast,inner])
    add(verts,fs,tones.__getitem__,METAL)
    for i in range(ribs):
        a = tau*i/ribs
        ridge = ((9.8,8),(10.2,15),(12.2,23)) if tall else ((7,4),(8.5,6),(11.1,10),(12.8,14))
        tube([(x+r*cos(a),y+r*sin(a),z-d) for r,d in ridge],.72,brass,METAL,5)
        # Raised scallops span the panels, with a green boss in each valley.
        chain=[]
        for j in range(7):
            b=a+tau*j/(6*ribs)
            t=sin(j*tau/12)
            r,d=(10.1+1.21*t,11+10*t) if tall else (8.53+3.1*t,6+7*t)
            chain.append((x+r*cos(b),y+r*sin(b),z-d))
        tube(chain,.53,cast,METAL,4)
        r,d = (9.74,16) if tall else (10.04,10)
        a += tau/(2*ribs)
        ell((x+r*cos(a),y+r*sin(a),z-d),(1.33,1.33,1.99),patina,METAL,6,3)
    z0 = z-h
    tube([(x,y,z-6),(x,y,z0-7)],.91,cast,METAL,6)
    ell((x,y,z0-1),(3.9,3.9,4.9),jade,'Lacquer',10,5)
    _link(x,y,z0-8,tau/4,2.7,4.5,.89,brass)
    _coin(x,y,z0-17,.32 if tall else -.41)
    tube([(x,y,z0-23),(x+.5,y,z0-26),(x+1,y+1,z0-30),(x+2,y+2,z0-37)],
         [.78,1.6,2.65,.24],jade,'Lacquer',7)
    ell((x+.5,y,z0-26),(1.83,1.83,1.1),mist,'Lacquer',7,3)


def build():
    joint('XianyinVotive',(0,0,0))
    tube([(0,0,0),(0,0,-9)],1.42,wood,'Carving',6)
    _link(0,0,-9,0,3.9,4.8,1.15,brass)
    for s in (-1,1):
        tube([(0,0,-12),(0,3+s*19,-26)],1.12,cast,METAL,6)
        tube([(0,3+s*19,-26),(0,3+s*22,-26),(0,3+s*23,-26)],
             [1.7,2.38,1.6],brass,METAL,8)
    tube([(0,-19,-26),(0,25,-26)],1.51,wood,'Carving',8)
    _pennant(flax=colour("C89F5C"),ochre=colour("8A552A"),ink=colour("312017"),
             cuts=(38,29,23,11,0,18,12,21,29,41,46,49,42,37,25,29,22,15,10,16,13,23,31))
    # Offset in depth to separate the upper bell's pendants from the lower
    # suspension, while keeping both within the same narrow elbow envelope.
    for x,y,count,tall in ((-15,-35,4,False),(15,-34,11,True)):
        tube([(0,0,-8),(x*.75,y*.75,-22),(x,y,-31)],1.06,wood,'Carving',6)
        for i in range(count):
            _link(x,y,-34-i*7,.36+tau/4*(i%2),tint=(cast,brass,patina)[i%3])
        _bell(x,y,-37-(count-1)*7,tall)
