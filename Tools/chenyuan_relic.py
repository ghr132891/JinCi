"""Chenyuan. Retain the FigJam broken fangding and the playable seal.
The sheared lips, damaged meanders and shoulder growths are interpretations.
Coordinates here precede the final nape lift in abyss_body.profile.
"""
from math import sin, cos, pi, hypot
from random import Random

import deep_relic


class Casting:
    """Identify the old casting's sections before weathering and rigging."""

    def __init__(self, g):
        self.g = g
        self.lips = []

    def __getattr__(self, key):
        return getattr(self.g, key)

    def solid(self, rows, colour, material, close=True):
        shape = len(rows), len(rows[0])
        if material == 'Carving' and shape == (10, 6):
            # The square spirals have six vertices across the bevel. Sink
            # whole returns into the casting so the highest parts break off.
            x, y, _ = rows[4][0]
            across = abs(y) > 37
            u, side = (x, y) if across else (y, x)
            phase = .163*u + .078*side
            lost = (u*side > 0) != (across and abs(u) > 31)
            for k, row in enumerate(rows):
                bite = max(0., 1.-abs(k-(5 if side > 0 else 7))*.52)
                inset = (4.5 if lost else 1.5)*bite + .43*sin(phase+k)
                inward = -inset if side > 0 else inset
                for j, (a, b, z) in enumerate(row):
                    dz = .68*sin(phase+1.5*k) - bite*.73
                    row[j] = (a if across else a+inward, b+inward if across else b, z+dz)
        if material == 'Carving' and shape in ((6, 8), (8, 8)) and rows[-4][0][2] > 136:
            self.lips.append(len(self.points)+(len(rows)-4)*8)
        self.g.solid(rows, colour, material, close)


def build(g):
    first = len(g.points)
    cast = Casting(g)
    deep_relic.build(cast)
    assert len(cast.lips) == 4
    rng = Random(39124)
    tar, bark, clay, moss, rust, green, worn, edge = map(g.colour,
        '19141A 352626 704331 484431 68432C 386653 98703E C79C66'.split())
    bronze = 'Carving'

    # Splay and thicken the hollow feet. Keep the entire circular insert
    # fixed. The longest rear shank is compressed below the old height cap.
    for i in range(first, len(g.points)):
        x, y, z = g.points[i]
        if hypot(x, y) < 32 or z < 119:
            continue
        front = x > 0
        side = 1 if y > 0 else -1
        heel = g.ease(abs(x), 27, 36)*g.ease(abs(y), 9, 19)
        t = heel*g.ease(z, 120 if front else 131, 139 if front else 154)
        cx = 45 if front else -51
        cy = side*(33 if y > 0 else 26)
        u = x+t*(.26*(x-cx) + (4 if front else -4))
        v = y+t*(.29*(y-cy)+side*4.1)
        h = z+t*(.16*(x-cx)-.19*(y-cy)+(4 if front and side < 0 else -1.5))
        g.points[i] = u, v, h

    # Grow coarse broken sections out of both walls of each socket. Follow
    # each deformed rim vertex directly, including the tilted inner bore.
    for n, base in enumerate(cast.lips):
        for j in range(8):
            a, b = j, (j+1)%8
            if j%2 and (j+n)%3:
                continue
            rows = []
            crest = rng.uniform(3., 8.) if n != 0 else 2.8
            for t, rise in ((.005, .3), (.21, .52), (.37, 1.), (.58, .43),
                            (.64, .17), (.78, .46), (.994, .21)):
                p = g.mix(g.points[base+a], g.points[base+b], t)
                q = g.mix(g.points[base+16+a], g.points[base+16+b], t)
                h = crest*rise
                row = []
                for f, dz in ((-.11,-2.8), (-.2,h-.45), (.04,h), (.66,h*.73),
                              (1.07,h*.46), (.88,-3.3)):
                    x, y, z = g.mix(p,q,f)
                    row.append((x,y,min(177.7,z+dz)))
                rows.append(row)
            start = len(g.points)
            # The original socket runs anticlockwise. Sweep back around it
            # so the outside of each chipped section faces outwards.
            g.solid(rows[::-1], rust, bronze)
            for k in range(start, len(g.points)):
                c = (green, green, edge, worn, rust, tar)[(k-start)%6]
                g.pigments[k] = g.value(c,rng.uniform(.42,1.21))

    # A torn ridge of the front casting, partly engulfed by wet tissue.
    # The two outcrops have unequal lengths, leaving one return readable.
    for s in (-1, 1):
        rows = []
        for z, x, y, w in ((84,74,24,7), (93,73,21,7.7), (99,71,18,5.8),
                           (103,70,18.8,6.1), (106,69,15,4.3), (111,67,12,5.2),
                           (115,65,14,3.5), (120,64,12,3.2), (124,62,9,1.1)):
            if s > 0 and z > 106:
                break
            row = [(x+dx,s*(y+w*dy),z+dz) for dx,dy,dz in
                   ((-7,-1,0),(2,-1,.2),(4,-.68,.6),(3.6,.38,0),
                    (1.5,1,-.55),(-8,.91,0))]
            rows.append(row if s > 0 else row[::-1])
        start = len(g.points)
        g.solid(rows, green, bronze)
        for k in range(start,len(g.points)):
            j = (k-start)%6
            c = (tar,rust,worn,green,green,tar)[j if s>0 else 5-j]
            g.pigments[k] = g.value(c,rng.uniform(.46,1.02))

        # Ropey growth runs diagonally around the corner, from the broken
        # wall into the nape, with side shoots and clustered cuticles.
        for j in range(3):
            path = []
            phase = j*2.3+s*.6
            for k in range(21):
                t = k/20
                x = 57+37*t+3*sin(9*t+phase)+j*2
                y = 13+j*9+26*t+3*sin(11*t+phase)
                z = 118-49*t-4*j+2.8*cos(13*t+phase)
                x += 6.4*sin(pi*t)**.6-10*g.ease(t,.81,1.)
                path.append((x,s*y,z))
            widths = [.31+(3.7-.63*j)*sin(pi*k/20)**.6*(1+.24*sin(k*1.33+phase))
                      for k in range(21)]
            g.sweep(path,widths,bark if j != 1 else moss,g.wet,8)
            vein = [(x+1.9*sin(.61*k), y+2.6*s*cos(.61*k), z+1.6)
                    for k,(x,y,z) in enumerate(path)]
            g.sweep(vein,[.44*w for w in widths],clay if j == 0 else bark,g.wet,5)
            for k in rng.sample(range(4,18),6):
                x,y,z = vein[k]
                d = rng.uniform(1.3,3.25)
                g.oval((x+1,y,z),(.6,s,.58),(1.32*d,d,.91*d),
                       rng.choice((bark,clay,moss,green)),g.wet,7,4)
