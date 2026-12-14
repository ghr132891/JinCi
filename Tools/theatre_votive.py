"""Suspended, wind-torn brocade and bronze wind chime. Elbow pivot at Z=0.

The drip, twin currents and broken water seals are original emblems.
The cast bell has a returning lip so it can also be seen from the pit.
"""
from math import cos, sin, tau
from random import Random

from pilgrim_shapes import add, colour, ell, joint, tube, value


BRONZE = 'Bronze'
silk, edge, binding, cord, umber, bronze, gold, jade, soot, cinnabar = map(colour,
    'C5A472 977040 6F472B 5B3121 443225 97673A D1A460 386057 2C211D 863622'.split())


def _link(x, y, z, r, h, gauge, tint, twist=False):
    # Alternate the planes of the links, sharing the end profile at the seam.
    path = []
    for i in range(13):
        u, v = r*cos(tau*i/12), h*sin(tau*i/12)
        path.append((x+u if twist else x, y if twist else y+u, z+v))
    tube(path, gauge, tint, BRONZE, 5, True)


def _brocade():
    # Coordinates are laid out across the loom and then bent down from the rod.
    # Two long tears, one ragged fork and shorter edge nicks break the silhouette.
    cuts = (14, 9, 14, 5, 1, 4, 17, 27, 56, 47, 54, 39, 33, 26, 23,
            13, 30, 14, 7, 9, 15, 29, 24)
    cols, rows = len(cuts)-1, 36

    def point(u, v, lift=0.):
        tear = cuts[round(u*cols)]*max(0., (v-.69)/.31)**1.46
        length = 163*v-tear
        t = length/163
        twist = 2.1*sin(t*5)*t
        x = (sin(t*7)*5 + t*7 + (u-.5)*16*twist +
             (1.4*sin(u*16+t*2)+2.1*cos(u*6-t*4))*t + lift)
        y = (u-.5)*(34+1.7*sin(7*t))+5*t*t+sin(t*5)*2
        return x, y, -26-length

    verts = [point(i/cols, j/rows) for j in range(rows+1) for i in range(cols+1)]
    faces, tones = [], []
    rand = Random(592)
    # Warp fading is continuous down each stripe. Only the perimeter frays.
    fading = [rand.uniform(.87, 1.08) for _ in range(cols)]
    rents = {(0, 8), (0, 18), (0, 19), (1, 19), (21, 11), (21, 26), (20, 27),
             (21, 27), (3, 29), (4, 29), (16, 32), (0, 34), (0, 35), (1, 35)}
    for j in range(rows):
        for i in range(cols):
            if (i, j) in rents:
                continue
            a = i+j*(cols+1)
            face = (a, a+cols+1, a+cols+2, a+1)
            if (i, j) in ((1, 18), (2, 19), (20, 26), (2, 35), (3, 28)):
                face = face[:3]
            faces.append(face)
            c = silk
            if j in (0, 2) or i in (0, 21):
                c = binding
            elif i in (2, 19) or j == 3:
                c = edge
            if j == 1 or (i in (1, 20) and j%4 == 1):
                c = gold
            shade = .94+.12*cos(i*.73+j*.18)-.38*(j/rows)**3
            tones.append(value(c, shade*fading[i]*rand.uniform(.96, 1.05)))
    used = sorted({k for face in faces for k in face})
    index = {k:i for i,k in enumerate(used)}
    add([verts[k] for k in used], [tuple(index[k] for k in f) for f in faces],
        tones.__getitem__, 'Silk')

    def stroke(path, width, tint=soot):
        # Follow the same folds on both sides. The varying cut width mimics
        # worn ink on the weave while avoiding geometry as thick as a cord.
        strip = []
        for k, (u, v) in enumerate(path):
            a, b = path[max(0, k-1)], path[min(k+1, len(path)-1)]
            dy, dz = 34*(b[0]-a[0]), b[1]-a[1]
            f = width[k]/(dy*dy+dz*dz)**.5
            strip.extend([(u+s*dz*f/34, (v-s*dy*f)/163) for s in (-1, 1)])
        fs = [(i, i+1, i+3, i+2) for i in range(0, len(strip)-2, 2)]
        for side in (-1, 1):
            add([point(u, v, .36*side) for u,v in strip], fs, tint, 'Silk')

    stroke([(.49, 17), (.39, 23), (.30, 29), (.32, 34), (.44, 37),
            (.56, 37), (.72, 33), (.66, 26), (.49, 17)],
           [1., 2., 1.8, 2.1, 1.7, 1.8, 1.4, 1.9, .8], cinnabar)
    stroke([(.53, 24), (.46, 30), (.51, 34)], [.4, 2.6, .5])
    for j in range(3):
        stroke([(.21+.058*i, 43+5*j+1.35*sin(1.11*i+.6*j)) for i in range(11)],
               [.42, .66, .98, 1.6, 1.3, .81, 1.1, 1.27, 1.2, .7, .25])
    for s in (-1, 1):
        stroke([(.5+s*u, z) for u,z in ((.02, 61), (.26, 59), (.25, 66),
                 (.27, 73), (.10, 74), (.11, 67), (.16, 66))],
               [.8, 1.7, 1.5, 1.25, 1.3, 1.5, .55])
        stroke([(.5+s*u, z) for u,z in ((.01, 78), (.13, 83), (.29, 85),
                 (.19, 89), (.09, 91), (.02, 96))],
               [.5, 1.1, 1.75, 1., 1.6, .22])
    stroke([(.5, 55), (.51, 64), (.49, 72), (.50, 78), (.52, 83), (.46, 86)],
           [.5, 1.2, 1.75, 1.2, .9, .35], cinnabar)
    stroke([(.29, 97), (.47, 101), (.71, 97), (.64, 102), (.50, 106),
            (.42, 110), (.28, 112)], [.3, 1.8, .7, 1.1, 2., 1.2, .2])
    stroke([(.60, 110), (.67, 114), (.78, 116)], [.6, 1.8, .2], cinnabar)
    # Threads pulled from the raw lower edge. The attachment points coincide
    # with mesh vertices, including the narrow tongue near the deepest cut.
    for col in (4, 6, 12, 17, 21):
        x, y, z = point(col/cols, 1)
        tube([(x,y,z), (x+.72,y+.8,z-2), (x+.4,y+1.3,z-4.6)],
             [.36, .26, .10], edge, 'Silk', 4)


def _chime():
    x, y = -6., -33.
    tube([(0,0,-8), (-4,-24,-27), (x,y,-42), (x,y,-60)], .9, cord, 'Carving', 6)
    for k in range(3):
        _link(x,y,-62-6.3*k, 2.55, 4.1, .81, (bronze,gold,jade)[k], k == 1)
    # Outer profile goes from crown to mouth and returns up inside the bell.
    # Small variations in lip height keep the rim recognisably hand-cast.
    profile = ((-77,2.4,bronze), (-80,3.4,gold), (-81,5.8,bronze),
               (-83,7.4,jade), (-86,8.6,bronze), (-88,8.6,gold),
               (-89,8.1,jade), (-94,8.4,jade), (-98,9.3,bronze),
               (-99,10.1,gold), (-101,10.2,bronze), (-106,12.,jade),
               (-107,13.1,gold), (-109,13.2,bronze), (-109,11.9,umber),
               (-105,10.9,umber), (-98,8.2,umber), (-87,6.9,umber))
    n = 20
    verts, faces, tones = [], [], []
    for j, (z,r,c) in enumerate(profile):
        for i in range(n):
            a = tau*i/n
            b = r*(1+.035*cos(a*5)) if 6 <= j <= 8 else r
            verts.append((x+b*cos(a), y+b*sin(a), z+.44*cos(5*a)*max(0,(-z-99)/10)))
            if j:
                p, q = j*n+i, j*n+(i+1)%n
                faces.append((p-n, p, q, q-n))
                tones.append(value(c, .89+.17*sin(1.4*i+j*.7)))
    faces += [tuple(range(n)), tuple(reversed(range(len(verts)-n,len(verts))))]
    tones += [bronze, umber]
    add(verts, faces, tones.__getitem__, BRONZE)
    tube([(x,y,-87), (x,y,-126)], .77, umber, BRONZE, 6)
    ell((x,y,-109), (3.4,3.4,4.4), gold, BRONZE, 8, 4)
    _link(x,y,-121, 5.2, 5.8, 1.18, bronze)
    ell((x,y,-121), (2.6,2.9,3.3), jade, 'Lacquer', 8, 4)
    tube([(x,y,-126), (x-1,y,-130), (x-1.6,y+1,-144)],
         [1.35,2.3,.88], cinnabar, 'Silk', 7)


def build():
    joint('TheatreVotive', (0,0,0))
    tube([(0,0,0), (0,0,-9)], 1.18, cord, 'Carving', 6)
    _link(0,0,-9, 3.5, 4.4, 1., gold)
    for s in (-1,1):
        tube([(0,0,-12), (0,s*15,-26)], .87, bronze, BRONZE, 6)
        tube([(0,s*16,-26), (0,s*19,-26), (0,s*20,-26)],
             [1.47,2.12,1.37], gold, BRONZE, 8)
    tube([(0,-19,-26), (0,19,-26)], 1.24, umber, 'Carving', 8)
    _brocade()
    _chime()
