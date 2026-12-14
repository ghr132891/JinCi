"""Elbow offering for the wooden puppet, local centimetres from its hook.

FigJam section 23 supplies the forked, perforated pennant and mismatched
chimes. The broken water strokes, bell reliefs and dimensions are our own.
"""
from math import cos, sin, tau
from random import Random

from pilgrim_shapes import add, colour, ell, joint, tube, value

METAL = 'Bronze'
flax, ochre, fold, ink, wood, cast, brass, patina, inner, jade, mist = map(colour,
    'CAB58B AD8555 785132 36251D 543923 977044 D9AB65 44756A 342820 50AB94 94D6B3'.split())


def _link(x, y, z, angle, width=2.85, height=4.45, gauge=.88, tint=cast):
    # Rotate interleaved links about the vertical, even at the small fittings.
    path = []
    for i in range(9):
        u = width*cos(i*tau/8)
        path.append((x+sin(angle)*u, y+cos(angle)*u, z+height*sin(i*tau/8)))
    tube(path, gauge, tint, METAL, 4, True)


def _pennant(*, flax, ochre, ink, cuts=None):
    cuts = cuts or (23, 14, 19, 10, 2, 6, 20, 25, 38, 42, 48, 45, 41,
            37, 31, 25, 21, 10, 15, 6, 11, 25, 30)
    assert len(cuts)==23 and max(cuts)<=49
    cols, rows = len(cuts)-1, 40
    rng = Random(124)
    # Warp the fabric before adding the brushwork. Ink follows the same
    # surface on the reverse so that a swinging arm can expose either side.
    def point(u, depth, lift=0.):
        t = depth/164
        x = (5*sin(6*t)+5*t+(u-.5)*22*t*sin(5*t)
             + (1.35*sin(15*u+3*t)+1.6*cos(7*u-5*t))*t)
        y = 3+(u-.5)*(40+1.6*sin(5*t))+3*t*t+1.8*sin(t*6)
        return x+lift, y, -26-depth

    verts, faces, colours = [], [], []
    holes = {(0, 7), (0, 8), (1, 8), (21, 13), (21, 14), (20, 14),
             (3, 16), (3, 17), (4, 17), (4, 18), (3, 18), (3, 19),
             (18, 22), (19, 22), (19, 23), (19, 24), (20, 23),
             (0, 24), (0, 25), (1, 25), (1, 26), (0, 26),
             (6, 30), (7, 30), (7, 31), (6, 31), (7, 32),
             (16, 32), (16, 33), (17, 33), (21, 33), (21, 34), (20, 34)}
    frayed = {(i+di,j+dj) for i,j in holes for di in (0,1) for dj in (0,1)}
    for j in range(rows+1):
        for i in range(cols+1):
            t = j/rows
            fray = .37 if j and (i in (0, cols) or (i,j) in frayed) else .05
            if 0 < j < rows:
                t += fray*rng.uniform(-.9,.9)/rows
            u = (i+fray*rng.uniform(-1, 1))/cols
            # Keep the depth strictly increasing even at the fork's apex.
            depth = 164*t-cuts[i]*max(0., (t-.68)/.32)**1.045
            verts.append(point(u, depth))
    warp = [rng.uniform(.87, 1.09) for _ in range(cols)]
    for j in range(rows):
        for i in range(cols):
            if (i, j) in holes:
                continue
            a = i+j*(cols+1)
            quad = (a, a+cols+1, a+cols+2, a+1)
            if (i,j) in ((2,8), (4,16), (5,18), (18,23), (18,33), (8,31)):
                quad = quad[:3]
            faces.append(quad)
            c = flax
            if j in (0,2) or i in (0,21):
                c = fold
            elif j == 3 or i in (2,19) or (j%4 == 0 and i in (1,20)):
                c = ochre
            elif (i-1,j) in holes or (i,j-1) in holes or j == rows-1:
                c = fold
            colours.append(value(c, (.99+.12*cos(.76*i+.21*j)-.40*(j/rows)**3)
                                 *warp[i]*rng.uniform(.94,1.04)))
    used = sorted({v for f in faces for v in f})
    index = {k:i for i,k in enumerate(used)}
    add([verts[k] for k in used], [tuple(index[k] for k in f) for f in faces],
        colours.__getitem__, 'Silk')

    def stroke(path, tint=ink, lift=.34):
        strip = []
        for k,(u,z,w) in enumerate(path):
            a, b = path[max(0,k-1)], path[min(k+1,len(path)-1)]
            du, dz = b[0]-a[0], b[1]-a[1]
            f = w/(du*du+dz*dz)**.5
            strip.extend([(.5+(u+s*f*dz)/40, z-s*f*du) for s in (-1,1)])
        fs = [(i,i+1,i+3,i+2) for i in range(0,len(strip)-2,2)]
        for side in (-1,1):
            add([point(u,z,side*lift) for u,z in strip], fs, tint, 'Silk')

    # Split droplet, three ripples and a pair of sweeping eddies. No text.
    stroke([(1,17,.4),(-5,23,1.4),(-9,30,2),(-7,35,2.5),(-2,38,1.8),
            (4,37,1.4),(9,33,2),(7,27,1.4),(3,22,.3)])
    stroke([(2,25,.4),(-1,30,2.7),(1,34,.3)], fold)
    for k in range(3):
        stroke([(-12+2*i,44+5*k+1.5*sin(.79*i+.4*k),.27+1.4*sin(i*tau/24))
                for i in range(13)])
    for s in (-1,1):
        stroke([(s*u,z,w) for u,z,w in ((1,62,.5),(9,60,1.8),(11,66,1.5),
                (10,73,1.8),(4,74,1.3),(4,68,1.2),(7,67,.2))])
        stroke([(s*u,z,w) for u,z,w in ((.6,79,.5),(6,84,1.5),(11,86,1.8),
                (8,91,1.6),(4,94,1.),(1,99,.2))])
        stroke([(s*u,z,w) for u,z,w in ((1,101,.4),(7,103,1.6),(12,100,1.1),
                (9,107,1.9),(5,111,.2))], fold)
    stroke([(0,58,.3),(-.3,69,2.),(0,78,1.6),(-1,87,.3)],lift=.51)
    for i in (3,5,8,15,18,20):
        x,y,z = verts[rows*(cols+1)+i]
        tube([(x,y,z),(x+.6,y+.3,z-2),(x+.7,y+1,z-5)],
             [.37,.27,.08], ochre, 'Silk', 4)


def _coin(x, y, z, angle):
    # Revolve an embossed rim around an actual square piercing.
    n = 16
    profile = ((2.25,.78,patina),(2.6,.9,brass),(3,.62,cast),(5.8,.62,patina),
               (6.3,.92,brass),(7,.88,cast),(7,-.88,brass),(6.1,-.88,cast),
               (5.8,-.62,brass),(2.6,-.62,cast),(2.25,-.78,brass))
    verts, fs, tones = [], [], []
    for j,(r,d,c) in enumerate(profile):
        for i in range(n):
            a = i*tau/n
            u = r/max(abs(cos(a)),abs(sin(a))) if r <= 3 else r
            verts.append((x+d*cos(angle)+u*cos(a)*sin(angle),
                          y-d*sin(angle)+u*cos(a)*cos(angle), z+u*sin(a)))
            p, q = j*n+i, j*n+(i+1)%n
            fs.append((p,(p+n)%(n*len(profile)),(q+n)%(n*len(profile)),q))
            tones.append(c)
    add(verts,fs,tones.__getitem__,METAL)


def _bell(x, y, z, tall):
    # Crown to turned lip and up the dark inside. Dissimilar casting profiles
    # keep both bells legible even when each is just a few pixels wide.
    if tall:
        profile = ((0,3,cast),(2,4,brass),(3,8,cast),(5,9,patina),(6,10,brass),
                   (8,10,cast),(9,9.4,patina),(18,10.8,cast),(23,11.7,patina),
                   (24,12.6,brass),(26,12.7,cast),(27,12.1,patina),(33,14.9,cast),
                   (34,15.8,brass),(36,16,cast),(36,14.4,brass),(32,12.9,inner),
                   (24,10.6,inner),(9,8,inner))
        h, ribs = 36, 5
    else:
        profile = ((0,3,cast),(1,4,brass),(3,4.2,cast),(4,7,patina),
                   (6,11,cast),(10,14,cast),(13,15,patina),(14,15.4,brass),
                   (16,15.3,cast),(17,14.3,patina),(21,14,cast),(24,15,patina),
                   (26,16.6,brass),(28,16.9,cast),(28,15.4,brass),(24,13.7,inner),
                   (17,12.8,inner),(10,12.3,inner),(6,7,inner))
        h, ribs = 28, 6
    n = 4*ribs
    verts, fs, tones = [], [], []
    for j,(depth,r,c) in enumerate(profile):
        for i in range(n):
            a = tau*i/n
            radius = r*(1+.025*cos(ribs*a))
            dz = (1.5 if tall else .65)*cos(ribs*a)*max(0,1-(h-depth)/8)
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
        ridge = ((9.4,8),(10.8,15),(12,23)) if tall else ((7,4),(11.5,6),(14.2,10),(15.2,14))
        tube([(x+r*cos(a),y+r*sin(a),z-d) for r,d in ridge],.77,brass,METAL,5)
        r,d = (10.5,16) if tall else (13.8,20)
        a += tau/(2*ribs)
        ell((x+r*cos(a),y+r*sin(a),z-d),(1.55,1.55,2.05),brass,METAL,6,3)
    z0 = z-h
    tube([(x,y,z-6),(x,y,z0-7)],.91,cast,METAL,6)
    ell((x,y,z0-1),(3.9,3.9,4.9),jade,'Lacquer',10,5)
    _link(x,y,z0-8,tau/4,2.7,4.5,.89,brass)
    _coin(x,y,z0-17,.32 if tall else -.41)
    tube([(x,y,z0-23),(x+.5,y,z0-26),(x+1,y+1,z0-30),(x+2,y+2,z0-37)],
         [.78,1.6,2.65,.24],jade,'Lacquer',7)
    ell((x+.5,y,z0-26),(1.83,1.83,1.1),mist,'Lacquer',7,3)


def build():
    joint('NuoVotive',(0,0,0))
    tube([(0,0,0),(0,0,-9)],1.42,wood,'Carving',6)
    _link(0,0,-9,0,3.9,4.8,1.15,brass)
    for s in (-1,1):
        tube([(0,0,-12),(0,3+s*19,-26)],1.12,cast,METAL,6)
        tube([(0,3+s*19,-26),(0,3+s*22,-26),(0,3+s*23,-26)],
             [1.7,2.38,1.6],brass,METAL,8)
    tube([(0,-19,-26),(0,25,-26)],1.51,wood,'Carving',8)
    _pennant(flax=flax, ochre=ochre, ink=ink)
    # Offset in depth to separate the upper bell's pendants from the lower
    # suspension, while keeping both within the same narrow elbow envelope.
    for x,y,count,tall in ((-15,-35,4,False),(15,-34,11,True)):
        tube([(0,0,-8),(x*.75,y*.75,-22),(x,y,-31)],1.06,wood,'Carving',6)
        for i in range(count):
            _link(x,y,-34-i*7,.36+tau/4*(i%2),tint=(cast,brass,patina)[i%3])
        _bell(x,y,-37-(count-1)*7,tall)
