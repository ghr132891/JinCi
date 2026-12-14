"""The east approach in court centimetres. The original steps own collision."""
from math import cos, sin, tau
from random import Random


def build(g):
    rng = Random(7132)
    honed = ('A9A797', 'A39D8E', 'ACA794', 'B1A99A', 'A6A491')
    side = ('848679', '8B897D', '949184', '88897A', '999483')

    def slab(a, b, l, r, floor, colour, lift=None):
        # Leave an open underside inside the existing stone. Clip corners
        # independently so the joints are not identical from slab to slab.
        lift = rng.uniform(1.85, 2.45) if lift is None else lift
        corners = [rng.uniform(1.4, 3.8) for _ in range(4)]
        points, faces = [], []
        for inset, z in ((.42, -.9), (.42, .49), (1.8, lift)):
            x, u = a+inset, b-inset
            y, v = l+inset, r-inset
            p, q, s, t = [k-.53*inset for k in corners]
            for X, Y in ((x+p,y), (u-q,y), (u,y+q), (u,v-s),
                         (u-s,v), (x+t,v), (x,v-t), (x,y+p)):
                points.append((X, Y, floor+z))
        for i in range(16):
            j = i+1 if i%8 != 7 else i-7
            faces.append((i, j, j+8, i+8))
        faces.append(tuple(range(16, 24)))
        g.add(points, faces, lambda i: '585C54' if i < 8 else colour, 'Stone')

    def course(profile, joints, palette):
        # Sweep a dressed front edge in XZ, turning both ends into the
        # substrate. The lip and its recessed shadow line share one shell.
        for left, right in zip(joints, joints[1:]):
            points, faces, tones = [], [], []
            for y, retreat, drop in ((left+.28, 2.4, 1.7), (left+1.86, 0, 0),
                                     (right-1.86, 0, 0), (right-.28, 2.4, 1.7)):
                points.extend((x+retreat, y, z-drop) for x, z in profile)
            n = len(profile)
            stone = rng.choice(honed)
            for k in range(3):
                for i, colour in enumerate(palette):
                    j = i+k*n
                    faces.append((j, j+1, j+n+1, j+n))
                    tones.append((colour or stone) if k == 1 else '777669')
            g.add(points, faces, tones.__getitem__, 'Stone')

    # SM_Court_Walkways sits 4 cm above LandingSteps. Only the first three
    # treads are exposed before SM_Court_Terraces projects across the flight.
    # Keep the turquoise sluice arcs (height 9, thickness 3.5) clear.
    for i, end in enumerate((3050, 3100, 3145)):
        x, z = 3000+i*50, 4+i*30
        a, b = ((86, 234), (113, 266), (83, 208))[i]
        joints = (-419, -b, -a, a, b, 419)
        profile = [(x+1, z+1.9), (x+4, z+2.32), (end-2, z+2.32), (end-.34, z-.3)]
        colours = ['C1B89F', None, '75776C']
        if i:
            profile[:0] = [(x-.82, z-29.6), (x-.82, z-8.4), (x-2.6, z-7.1),
                           (x-2.6, z-.82), (x-.84, z+1.55)]
            colours[:0] = ['8D8C7E', '5A584E', None, 'C7BEA6', 'B5AF9D']
        else:
            profile[:0] = [(x+.12, z-2.8)]
            colours[:0] = ['BDB7A4']
        course(profile, joints, colours)
        for sign in (-1, 1):
            for offset, width, dye in ((239, 9, '666E63'), (248, 3, 'C6BDAA')):
                g.box((x+23, sign*offset, z+2.3), (33, width, .98), dye, 'Stone')

    # The upper apron has two distinct faces, recessed wall and overhanging
    # coping. Stop the lower course behind the original drip at Z=113.
    course(((3144,65), (3144,73), (3143.7,75), (3143.7,108), (3143,114)),
           (-419,-298,-109,109,298,419), ('706E60','AAAA95','929082','69695F'))
    course(((3134,112.6), (3131.4,114.6), (3131.4,118), (3132.2,120),
            (3132.2,140), (3130.8,142), (3130.8,146.6), (3133.8,149),
            (3143.8,149), (3144.4,147.4)),
           (-419,-255,-86,86,255,419),
           ('777461','B6B29D','676658','86867A','635F54','B9B39B','C9C1A8',None,'726D61'))

    # A shallow carved lotus frieze. A -Y horizontal and +Z vertical
    # produce a normal pointing back towards the bridge (-X).
    def petal(point, length, width, colour):
        leaf = ((0,0), (.27,-.79), (.63,-1), (.86,-.54), (1,0),
                (.86,.54), (.63,1), (.27,.79))
        verts = [point(length*t, width*w, 0) for t, w in leaf]
        verts.append(point(length*.52, 0, 1))
        g.add(verts, [(j, (j+1)%8, 8) for j in range(8)], colour, 'Stone')

    for y in (-337,-170,0,170,337):
        for i in (-2,-1,0,1,2):
            a = i*.64
            def front(t, w, h):
                return (3131.9-1.8*h, y-6*i-2.25*(sin(a)*t-cos(a)*w),
                        121.5+cos(a)*t+sin(a)*w)
            petal(front, 17-abs(i)*1.35, 3.7, 'BDB59B' if i%2 == 0 else 'A6A58F')
        for sign in (-1, 1):
            g.box((3131.66, y+sign*60, 129.3), (1.7, 27, 2.3), 'B6AC94', 'Stone', .48)

    # Short returns either side of the steps. The first course sits on the
    # existing bank coping. Keep the eastern valve at (3100,610) unobstructed.
    for sign in (-1, 1):
        slab(2980, 3061, *sorted((sign*332, sign*480)), 151.5, rng.choice(honed), 1.45)
        slab(3061, 3145, *sorted((sign*420, sign*480)), 150, rng.choice(side))
        # The old edge tiles begin at (3003.5, ±480) and stand 1.5 cm
        # above the coping. Keep these two sets of covers disjoint.
        for i in range(8):
            a, b = sorted((sign*(480+i*161.25), sign*(480+(i+1)*161.25)))
            slab(2980, 3003.5, a, b, 151.5, rng.choice(honed), 1.45)
            slab(3003.5, 3145, a, b, 153, rng.choice(side))
        for x, bottom, width in ((3030, 34, 58), (3080, 34, 40), (3117, 64, 33)):
            for lo, hi in ((bottom, 96), (96, 139), (139, 150)):
                g.box((x, sign*420, (lo+hi)/2), (width-1, 3.4, hi-lo-.7),
                      rng.choice(honed if lo == 139 else side), 'Stone', 1.2)

    # Stagger the joints in the side aisles. The darker bordering stones sit
    # inside the front columns' plinths (341 - 69 cm from the centreline).
    rows = (3145, 3320, 3500, 3670, 3850, 4020, 4190, 4370, 4550)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        medallion = i in (4, 5)
        half = 170 if medallion else (91 if i%2 else 120)
        if not medallion:
            slab(a, b, -half, half, 157, rng.choice(honed))
        for sign in (-1, 1):
            def stone(start, end, tone):
                lo, hi = sorted((sign*start, sign*end))
                slab(a, b, lo, hi, 157, tone)
            stone(half, 233, rng.choice(honed))
            stone(233, 261, '666E63' if i%2 else '707568')
            joints = (261, 442-i%2*86, 648-i%2*86, 868-i%2*86, 1072-i%2*86,
                      1270-i%2*86, 1467-i%2*86, 1642-i%2*86, 1770)
            for l, r in zip(joints, joints[1:]):
                stone(l, r, rng.choice(side))

    # A single flush inlaid paving stone beyond the door, echoing the pond's
    # rosette without another glowing interaction marker. Highest point 159.9.
    slab(3850, 4190, -170, 170, 157, '808375', 1.15)
    for radius, z, c in ((157,158.45,'B4AF9B'), (150,158.78,'656D63'),
                         (139,159.1,'939582'), (36,159.4,'C3BBA2'), (28,159.8,'747865')):
        g.col(4020, 0, 156, z, radius, c, 'Stone', 48)
    for i in range(16):
        a = tau*i/16
        def top(t, w, h):
            return (4020+(37+t)*cos(a)-w*sin(a), (37+t)*sin(a)+w*cos(a), 159.45+.45*h)
        petal(top, 96-i%2*17, 15-i%2*3, 'C1B89D' if i%2 else '636F64')
