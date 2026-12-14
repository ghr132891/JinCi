"""Water lilies in centimetres, local Z=0 at the moving water plane."""
from math import cos, pi, sin, sqrt
from random import Random


# Centre, drift direction, two patch radii, pad count and bloom scale.
# Spacing opens over the bridge approaches, with sparse echoes of the two
# foreground drifts along the quieter banks.
_DRIFTS = (
    (-1100, -1550,  .58, 183, 103, 18, 1.04),
    (-1095,  -814, -.22, 129,  65, 10,  .75),
    (-2440, -2770,  .27, 130,  72, 12, 1.00),
    (-2045, -2560, -.53,  98,  52,  6, 0),
    ( 1520, -2310, 1.38, 197,  91, 17,  .92),
    ( 2380,  1420, -.76, 106,  67,  9, 0),
    ( 1170,  2480, -.27, 178,  88, 16,  .88),
    (-2070,  1640, 1.03, 156, 103, 13, 0),
)


def build(g):
    for cx, cy, angle, length, breadth, count, bloom in _DRIFTS:
        rng = Random(4771 + cx*7901 + cy)
        occupied = []
        if bloom:
            _flower(g, rng, cx, cy, bloom)
            occupied.append((cx, cy, 16*bloom))
        # Place the larger mature pads first, then tuck young ones between
        # them. Leave real water in the gaps even in the densest clusters.
        for i in range(count):
            r = rng.uniform(15, 23) if i < count*.55 else rng.uniform(8, 15)
            for _ in range(90):
                a, dist = rng.uniform(0, 2*pi), sqrt(rng.random())
                u, v = length*dist*cos(a), breadth*dist*sin(a)
                x = cx + u*cos(angle) - v*sin(angle)
                y = cy + v*cos(angle) + u*sin(angle)
                if not (700 + 1.1*r < abs(x) < 2870 - 1.1*r and
                        700 + 1.1*r < abs(y) < 2870 - 1.1*r):
                    continue
                if all((x-p)**2 + (y-q)**2 > (r+s+1)**2 for p, q, s in occupied):
                    occupied.append((x, y, r))
                    _pad(g, rng, x, y, r)
                    break


def _pad(g, rng, x, y, r):
    # Open sinus with rounded tips on each side. Offset the root toward the
    # notch and ripple the rim, while the centre remains just above the water.
    palette = rng.choice((
        ('B7BB58', '8FA745', '65893E', '52733C'),
        ('B6B958', '849F43', '547F44', '416938'),
        ('ADAF55', '7D9740', '5F8033', '4A6D35'),
        ('9BAA50', '659241', '447B42', '39663C'),
        ('C4BD59', '9BA648', '79893A', '627C36'),
    ))
    turn = rng.uniform(0, 2*pi)
    notch = rng.uniform(.13, .37)
    phase = rng.uniform(0, 2*pi)
    aspect = rng.uniform(.81, .99)
    lift = rng.uniform(.47, 1.18)
    n = 24 if r >= 15 else 18
    verts = [(x, y, lift)]
    faces, colors = [], []
    for k in range(n+1):
        t = k/n
        a = notch + (2*pi - 2*notch)*t
        edge = min(k, n-k)
        width = (.76, .95, 1)[min(edge, 2)] * rng.uniform(.973, 1.025)
        ripple = .33*sin(3*a + phase) + .16*cos(7*a + phase)
        for f in (.13, .43, .87, 1):
            u = r*f*(width*cos(a)-.075)
            v = r*f*width*aspect*sin(a)
            z = lift + f*f*(.55 + ripple) + .3*f*sin(a)
            if f == 1:
                z += .4 + .57*cos(a+phase) + (.74 if edge == 0 else 0)
            verts.append((x+u*cos(turn)-v*sin(turn), y+u*sin(turn)+v*cos(turn), z))
        if k:
            j = 1 + (k-1)*4
            faces.append((0, j, j+4))
            colors.append(palette[0])
            for layer in range(3):
                b = j+layer
                faces.extend(((b, b+1, b+5), (b, b+5, b+4)))
                # Thin lighter wedges extend the radial veins into the lamina.
                colors.extend((palette[layer+1], palette[layer if k%4 == 0 else layer+1]))
    g.add(verts, faces, colors.__getitem__, 'Leaf')
    g.tube([(x-1.4, y+.7, -4), (x, y, lift)], [.49, .7], '536C30', 'Leaf', n=4)


def _flower(g, rng, x, y, scale):
    turn = rng.uniform(0, 2*pi)
    base = 5.1*scale
    g.tube([(x+1, y-1, -4), (x, y, base)], [.91, 1.7], '718444', 'Leaf', n=6)
    # Cupped, overlapping whorls. Outer petals spread over the water, inner
    # petals rise toward the heart. A crease catches light on each petal.
    for layer, (count, reach, high, half) in enumerate(((10, 15, 5, 3.8),
                                                        (8, 11.8, 8.3, 3.2),
                                                        (6, 8.4, 10, 2.6))):
        turn += .41
        for j in range(count):
            a = turn + 2*pi*j/count + rng.uniform(-.055, .055)
            length = reach*rng.uniform(.91, 1.07)
            height = high*rng.uniform(.87, 1.13)
            tilt = rng.uniform(-.27, .27)
            verts = []
            for t, width in ((0, .32), (.42, 1), (.78, .68), (1, 0)):
                for s in ((-1, 0, 1) if width else (0,)):
                    u = 1.15 + (length-1.15)*t
                    v = s*half*width
                    h = height*(.33*t+.67*t*t) + tilt*v + abs(s)*width*.84
                    verts.append((x+scale*(u*cos(a)-v*sin(a)),
                                  y+scale*(u*sin(a)+v*cos(a)), base+scale*(h+.63*layer)))
            faces = ((0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2),
                     (3, 6, 7), (3, 7, 4), (4, 7, 8), (4, 8, 5),
                     (6, 9, 7), (7, 9, 8))
            petal = ('F6BCB5', 'FFF0DC', 'F5A9BA') if layer == 0 else (
                'FFD8AE', 'FFF6E6', rng.choice(('FFD4D4', 'FFF3EB', 'F9C1CB')))
            g.add(verts, faces, lambda i: petal[i//4], 'Leaf')
    g.ell((x, y, base+3*scale), (3.3*scale, 3.3*scale, 3.4*scale),
          'ECB238', 'Leaf', n=9, rings=4)
    for j in range(13):
        a = turn + 2*pi*j/13
        h = rng.uniform(6.5, 8.2)
        p = [(x+r*scale*cos(a), y+r*scale*sin(a), base+z*scale)
             for r, z in ((2, 3.2), (3.55, h))]
        g.tube(p, [.3, .49], 'FFD86A', 'Leaf', n=4)
