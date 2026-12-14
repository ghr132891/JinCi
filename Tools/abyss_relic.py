"""Fractured fangding on the back of the blind newt, in rig centimetres.

The large FigJam plate shows an overturned square vessel with a broken
side wall. The three overhead studies show a circular aperture. Cast the
second shape into the first and recess the game's landing glyph inside it.
"""
from math import sin, cos, tau, hypot
from random import Random


def build(g):
    rng = Random(53517)
    age = Random(8678)
    iron, shadow, patina, blue, bronze, worn, clay, bark, knot, moss = map(
        g.colour, '3F3328 141216 39574C 67977E 815B38 A88656 643E2A 352720 54352B 474737'.split())

    def cast(rows, color, rim=None):
        # Copper salts pool in the recesses. Break the colour of the lip
        # with ochre abrasion on the very same vertices as the relief.
        n = len(rows[0])
        start = len(g.points)
        g.solid(rows, color, 'Carving')
        for i in range(start, len(g.points)):
            x, y, z = g.points[i]
            k = g.fbm(x+4, y-12.7, z, .098)
            dust = g.fbm(x, y-3., z+2.4, .259)
            c = rim[(i-start) % n] if rim else color
            c = g.mix(c, blue, .82*g.ease(k+.33*dust, .06, .67))
            c = g.mix(c, clay, .57*g.ease(dust-k, .2, .71))
            g.pigments[i] = g.value(c, .88+.36*dust+.21*k)

    def block(x, y, z, w, d, chamfer=2.):
        return [(x+u, y+v, z) for u, v in (
            (-w+chamfer, -d), (w-chamfer, -d), (w, -d+chamfer), (w, d-chamfer),
            (w-chamfer, d), (-w+chamfer, d), (-w, d-chamfer), (-w, -d+chamfer))]

    def breadth(z):
        return 66-.143*(z-92), 45-.142*(z-92)

    # An actual irregular gap between two solid halves, including through
    # each of the horizontal courses. Shade the recessed core nearly black.
    fractures = [(66, -1, 1), (86, 1, 2.4), (92, 4, 1.9), (97, -1, 2.75),
                 (101, -1.4, 3.1), (105, 1.4, 3.8), (109, -2, 4.1),
                 (114, -2.1, 4.8), (117, 1.1, 4.8), (120, -1.6, 5.6),
                 (125, .65, 6.3), (128, -1.4, 7.1), (132, -1.85, 8.8)]

    def cleft(z, half):
        for (a, x, r), (b, y, t) in zip(fractures, fractures[1:]):
            if z <= b:
                u = (z-a)/(b-a)
                return x+u*(y-x)+half*(r+u*(t-r))
        return fractures[-1][1]+half*fractures[-1][2]

    def split(z, half, rise):
        w, d = breadth(z)
        w += rise
        d += rise
        inner = cleft(z, half)
        # Short chamfer just at the torn edge, wide chamfer at the casting.
        ring = [(inner, -d+1.2, z), (inner+half*1.3, -d, z),
                (half*(w-6), -d, z), (half*w, -d+6, z),
                (half*w, d-6, z), (half*(w-6), d, z),
                (inner+half*1.3, d, z), (inner, d-1.2, z)]
        return ring if half > 0 else ring[::-1]

    cast([block(0, 0, z, w, d, 7.) for z, w, d in
          [(68, 42, 31), (88, 54, 36), (119, 53, 31), (129, 50, 27)]], shadow)
    for half in (-1, 1):
        cast([split(z, half, 0) for z, _, _ in fractures], iron,
             [patina, bronze, iron, patina, patina, iron, bronze, patina])
        for a, b, h, c in [(83, 91, 3.4, patina), (91, 95, 2, shadow),
                           (95, 98, 3.1, bronze), (98, 101, 1.18, patina),
                           (122, 125, 2.6, bronze), (125, 128, 3.6, patina),
                           (128, 131.8, 2, iron)]:
            cast([split(z, half, r) for z, r in
                  [(a, -.4), (a+.7, h), (b-.7, h), (b, .36)]], c)

    def relief(wall, path, width, direction, height=2.47):
        # Mitre flat ribbons at each turn of the thunder pattern. The
        # projecting edge catches a narrow highlight at a grazing angle.
        def normal(p, q):
            x, z = q[0]-p[0], q[1]-p[1]
            return -z/hypot(x, z), x/hypot(x, z)
        rows = []
        for i, point in enumerate(path):
            x, z = point
            a, b = normal(path[i-1], point) if i else normal(*path[:2])
            u, v = normal(point, path[i+1]) if i+1 < len(path) else (a, b)
            k = width/(1+a*u+b*v)
            du, dz = k*(a+u), k*(b+v)
            rows.append([wall(x+t*du*direction, z+t*dz*direction, h) for t, h in
                         [(-1., -.48), (-1., height-.48), (-.74, height),
                          (.74, height), (1., height-.48), (1., -.48)]])
        cast(rows, patina, [shadow, patina, worn, bronze, patina, shadow])

    for s in (-1, 1):
        for across in (False, True):
            def wall(u, z, depth):
                w, d = breadth(z)
                return (u, s*(d+depth), z) if across else (s*(w+depth), u, z)
            sign = s if across else -s
            for j in (-1, 1):
                for centre in ((19, 41) if across else (15,)):
                    k = 1 if across else 1.18
                    curve = [(-9.7, -8.85), (8.9, -8.85), (8.9, 8.9), (-8.3, 8.9),
                             (-8.3, -4.33), (4.42, -4.33), (4.42, 4.48), (-3.91, 4.48),
                             (-3.91, -.07), (.71, -.07)]
                    relief(wall, [(j*(centre+u*k), 111.51+v) for u, v in curve], 1.43, sign)
                # Buttresses project over the dark ground on either side.
                axis = (53.1 if across else 29.7)*j
                relief(wall, [(axis, 88), (axis, 103), (axis, 118), (axis, 131.6)],
                       2.24, sign, 5.15)
                for z in (96.6, 124.8):
                    x, y, _ = wall(axis, z, 3.7)
                    cast([block(x, y, z+dz, r, r, 1.3) for dz, r in
                          [(-3.46, 3.4), (-2.38, 4.28), (2.5, 4.28), (3.01, 3.49)]], patina)
            if not across:
                relief(wall, [(0, 88), (0, 131.5)], 2.26, sign, 4.53)

    def foot(x, y, height, lean, shift, broken):
        # A flared heel with an upset shoulder, a narrow shank and a torn
        # hollow face. Fractures expose the skin of the casting at the top.
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        def center(t):
            return x+lean*t, y+shift*t, 125+(height-125)*t
        def rim(t, scale):
            return block(*center(t), 10.75*scale, 9.03*scale, 2.03)
        cast([rim(t, k) for t, k in [(-.24, 1.23), (.08, 1.24), (.18, 1.13),
                                      (.21, .89), (.59, .812)]], patina)
        cast([rim(t, k) for t, k in [(.07, 1.23), (.09, 1.29), (.137, 1.29),
                                      (.16, 1.21)]], bronze)
        profile = [(.55, .761), (.66, .773), (.7, 1.), (.755, 1.023)] if not broken else [(.45, .87), (.77, .848)]
        rows = [rim(t, r) for t, r in profile]
        jag = [(rng.uniform(-1.5, 1.4) if not broken else rng.uniform(-7.8, 1.1))
               for _ in range(8)]
        jag[rng.randrange(8)] -= 4.2
        for t, k in [(1., .877), (.987, .74), (.963, .573)]:
            rows.append([(a, b, z+jag[i]) for i, (a, b, z) in enumerate(rim(t, k))])
        rows.append(rim(.56, .48))
        start = len(g.points)
        cast(rows, iron)
        first = len(g.points)-32
        for i in range(first, len(g.points)):
            g.pigments[i] = g.mix(g.pigments[i], worn if i < first+24 else shadow, .89 if i >= first+24 else .46)
        # Split facets at the point of impact and patches of malachite.
        for i in (1, 3, 5, 7):
            a = g.points[first+(i+1)%8]
            b = g.points[first+(i+2)%8]
            for j in range(4):
                t = age.uniform(.16, .85)
                yn = i in (3, 7)
                n = (0, 1 if i == 3 else -1, .05) if yn else (1 if i == 1 else -1, 0, .05)
                q = max(.65, min(.92, age.uniform(.67, .97)))
                sx0, sy0 = center(q)[:2]
                dx = 8.64 if broken else 10.11
                pt = (sx0+n[0]*dx+(2*t-1)*6.43*int(yn),
                      sy0+n[1]*(dx*.82)+(2*t-1)*5.3*int(not yn),
                      min(a[2]-1.1, b[2]-1.1, center(q)[2]))
                r = age.uniform(.34, 1.61)
                g.oval(pt, n, (r, r*age.uniform(.63, 1.81), r*.49),
                       age.choice((patina, iron, shadow, bronze, blue)), 'Carving', 6, 3, axis=(0, 0, 1))
        if not broken:
            cast([rim(t, k) for t, k in [(.678, .87), (.693, 1.044), (.727, 1.034)]], bronze)
        for side in (False, True):
            def stripe(u, z, d):
                t = (z-125)/(height-125)
                a, b, _ = center(t)
                r = .89-.21*(t-.21)
                return (a+u, b+sy*(9.03*r+d), z) if side else (a+sx*(10.75*r+d), b+u, z)
            pattern = [(-4, .211), (-4, .579), (3.8, .579), (3.8, .334), (-.81, .334), (-.81, .484)]
            relief(stripe, [(u, 125+t*(height-125)) for u, t in pattern],
                   .87 if broken else 1.048, sy if side else -sx, 1.63)
        # Dark pits inside the break.
        for i in range(start, start+8):
            g.pigments[i] = g.mix(g.pigments[i], shadow, .43)

    for params in [(-43, -25, 169, -6., -4., False), (-43, 25, 151, -4., 3., True),
                   (43, -25, 161, 3., -5., False), (43, 25, 154, 6., 3., True)]:
        foot(*params)

    # Hairline cracks travel across the rim towards the torn face.
    for s in (-1, 1):
        for side in (-1, 1):
            x = side*(46+age.uniform(-4, 5))
            line = [(x, s*13, 132.2), (x*.82, s*11.61, 132.27),
                    (x*.76, s*14.53, 132.22), (x*.67, s*14.6, 132.2),
                    (x*.57, s*23.53, 132.3), (x*.37, s*27.24, 132.28),
                    (x*.23, s*37.07, 132.11)]
            g.sweep(line, [.41, .92, .64, .79, .44, .61, 1.04], shadow, 'Carving', 6)
            for j in range(13):
                u = age.uniform(7., 53.)*side
                z = age.uniform(95., 129.)
                y = s*(breadth(z)[1]+(2.7 if z < 101 or z > 122 else 1.74))
                r = age.uniform(.49, 1.91)
                g.oval((u, y, z), (0, s, .11), (r, r*.67, .68*r),
                       age.choice((blue, patina, iron, clay)), 'Carving', 6, 3)
            for j in range(5):
                z = age.uniform(103., 130.)
                x = cleft(z, side)+2*side
                y = s*(breadth(z)[1]-2.09)
                g.oval((x, y, z), (.21, s, .31), (1.07, 2.08, 1.47),
                       age.choice((patina, blue, iron)), 'Carving', 6, 3)

    # A circular, segmented seat. Retain the three luminous currents
    # from the earlier model and place the fractured lip outside the mark.
    cast([block(0, 0, z, r, r, 10.) for z, r in
          [(124, 29), (132.2, 28), (132.44, 25)]], shadow)
    for j in range(18):
        if j in (4, 13, 16):
            continue
        h = rng.uniform(2.4, 5.69)
        rows = []
        for i in range(5):
            a = tau*(j+i*.244)/18
            rows.append([(r*cos(a), r*sin(a), z) for z, r in
                         [(129, 26), (132+h, 26), (133+h, 27), (133+h, 30),
                          (132+h, 31.6), (129, 31.6)]])
        cast(rows, bronze, [shadow, bronze, worn, worn, patina, patina])
    mark = [(25, 0), (0, 21), (-25, 0), (0, -21), (25, 0)]
    g.tube([(x*.931, y*.931, 132.64) for x, y in mark], .65, g.turquoise, 'Inlay', 6, True)
    for j in (-1, 0, 1):
        extent = 14-5*abs(j)
        g.sweep([(j*6.65+1.36*sin(v*.39), v, 133.12) for v in range(-extent, extent+1, 2)],
                1.14, g.turquoise, 'Radiance', 7)

    # Torn hanging stems group into a thicker seam along the lower rim.
    for s in (-1, 1):
        for j in range(8):
            x = -54+15*j+age.uniform(-6, 6)
            z = age.uniform(78, 94)
            for k in range(5):
                pt = (x+age.uniform(-6., 6.), s*age.uniform(46.5, 50.), z+age.uniform(-5., 6.))
                r = age.uniform(2.3, 5.)
                g.oval(pt, (0, s, .31), (r*1.24, r*.91, r*.82),
                       age.choice((bark, knot, iron, moss)), g.wet, 7, 3)

    # Twisted red-brown rhizomes straddle the seam between the metal and
    # the living flank. Branches draw together in irregular hanging knots.
    for s in (-1, 1):
        for i in range(19):
            x = -62+i*6.89+rng.uniform(-3, 3)
            tip = rng.uniform(90, 115) + (12 if abs(x) < 12 else 0)
            bend = rng.uniform(-10, 11)
            seed = rng.uniform(46, 59)
            phase = rng.uniform(0, tau)
            path = []
            for n in range(16):
                t = n/15
                z = tip+(seed-tip)*t
                y = breadth(z)[1]+1.22+1.41*cos(t*9+phase)+9.62*g.ease(t, .29, .75)
                y -= 8*g.ease(t, .79, 1)
                path.append((x+bend*t+3.75*sin(9*t+phase)*t**.52, s*y, z))
            w = rng.uniform(1.32, 3.1)
            g.sweep(path, [.12+w*sin(n*tau/30)**.67 for n in range(16)],
                    rng.choice((bark, knot, moss)), g.wet, 6)
            fork = []
            for n in range(12):
                a, b, z = path[n+2]
                fork.append((a+3.82*sin(n*1.27), b+2*s*cos(n*1.27), z+sin(n*2)))
            g.sweep(fork, [.19+1.28*sin(n*tau/22)**.51 for n in range(12)],
                    rng.choice((bark, knot, clay)), g.wet, 5)
            for n in rng.sample(range(2, 11), 4):
                d = rng.uniform(1.38, 3.18)
                g.oval(fork[n], (0, s, .28), (d*1.14, d, d*.93), rng.choice((knot, bark, clay, moss)), g.wet, 7, 4)
        for j in range(13):
            y = rng.uniform(-37, 37)
            x = s*64
            z = 95-.006*y*y
            g.ell((x, y, z), (rng.uniform(4., 7.62), 5.4, 7.92), rng.choice((knot, bark, moss)), g.wet, 8, 5)
            g.ridge([(s*61, y, 116+rng.uniform(-10, 9)), (s*67, y-4, z+5),
                     (s*76, y, z-2), (s*88, y+rng.uniform(-9, 9), z-8)],
                    [.09, 2.72, 2.22, .19], bark, g.wet, 7, 3)
        # Loose, alternating chain links emerging from a verdigris lug.
        x0 = s*28
        for j in range(8 if s < 0 else 6):
            x = x0+s*4.4*sin(j*.46)
            y = s*(47+17*g.ease(j, -.75, 4))
            z = 96-7.4*j
            a = .44 if j % 2 else 1.42
            link = [(x+cos(a)*3.57*cos(tau*u/12), y+sin(a)*3.57*cos(tau*u/12)
                     -s*1.89*sin(tau*u/12)*g.ease(j, 5, 1), z+5.62*sin(tau*u/12))
                    for u in range(13)]
            g.tube(link, 1.18, iron if j % 2 else bronze, 'Carving', 6, True)
        g.ell((x0, s*46.4, 96), (4.86, 3.92, 4.93), patina, 'Carving', 12, 7)
