"""Yihe pond margin in court centimetres. Keep the Tingying masonry exact.

Local u runs along the bank, d runs into the pond. All the roots are
fixed to the stone or paving, including when the water drops below them.
"""
from math import cos, pi, sin, sqrt
from random import Random

import tingying_shore as coping
import yuzhao_shore as rocks


class _StonePass:
    """Replay the old stone generator and its random stream, omitting leaves."""

    def __init__(self, target):
        self.target = target

    def add(self, vertices, faces, tint, slot):
        if slot == 'Stone':
            self.target.add(vertices, faces, tint, slot)

    def tube(self, *args, **kwargs):
        pass


def _dye(rgb):
    return tuple((int(rgb[i:i+2], 16)/255.)**2.2 for i in (0, 2, 4))


def _shade(rgb, value):
    return tuple(a*value for a in rgb)


def _ribbon(g, point, rows, tip, tint):
    """Two curving wings share a central vein. V measures root to tip."""
    verts, faces, colours, uv = [], [], [], []
    for t, centre, left, right, gain in rows:
        k = len(verts)
        for j, p in enumerate((left, centre, right)):
            verts.append(point(*p))
            colours.append(_shade(tint, gain*(.83, 1.14, .95)[j]))
            uv.append((j*.5, t))
        if k:
            faces.extend(((k-3, k, k+1, k-2), (k-2, k+1, k+2, k-1)))
    k = len(verts)
    verts.append(point(*tip))
    colours.append(_shade(tint, 1.23))
    uv.append((.5, 1.))
    faces.extend(((k-3, k, k-2), (k-2, k, k-1)))
    if hasattr(g, 'leaf_uv'):
        g.leaf_uv(verts, faces, colours, uv)
    else:
        g.leaf(verts, faces, colours)


def _fan(g, point, rng, u, d, z, height, lean, count, close):
    """Two ranks of young sword leaves surrounded by arching older blades."""
    draw = rng.uniform
    phase = draw(-.84, .84)
    for j in range(count):
        age = j/(count-1)
        side = 1 if j % 2 else -1
        # The first few centimetres share a sheath. The outer rank diverges
        # earlier, twisting over the coping and catching the reflected light.
        a = phase+draw(-.35, .35)+(pi if side < 0 else 0.)+lean*.49*age
        ca, sa = cos(a), sin(a)
        length = height*draw(.81, 1.15)
        reach = (.12+.81*age)*draw(.72, 1.18)
        sag = .11+.89*age*age
        twist = draw(-1.31, 1.32)
        fold = draw(.17, .38)
        width = min(2.52, .36+length*draw(.014, .028))
        dry = age > .69 and rng.random() < .23
        tint = _dye(rng.choice(('A4864B', 'BC9B5D', '98834E') if dry else
                               ('69813B', '547842', '728737', '5E8045', '819547')))
        x, y = u+side*age*5., d+2.*age

        def spine(t):
            run = length*reach*(.12*t+.88*t*t)
            return (x+ca*run, y+sa*run+length*.07*t*t,
                    z+length*(1.2*t-.14*t*t-sag*t**3))

        rows = []
        sections = 8 if close else 5
        for i in range(sections):
            t = i/sections
            run = reach*(.12+1.76*t)
            rise = 1.2-.28*t-3.*sag*t*t
            norm = sqrt(run*run+rise*rise)
            # The cross section rolls about the local tangent. Bending a
            # horizontal blade and a vertical one uses the same width.
            nx, ny, nz = -ca*rise/norm, -sa*rise/norm, run/norm
            c, s = cos(twist*t), sin(twist*t)
            w = width*(.61+.58*sin(pi*t))*(1.-t**4)
            cx, cy, cz = spine(t)
            def edge(sign):
                dx = w*sign*c
                dy = w*(sign*s-fold)
                return cx-sa*dx+nx*dy, cy+ca*dx+ny*dy, cz+nz*dy
            rows.append((t, (cx, cy, cz), edge(-1), edge(1), .28+1.09*t**.72))
        _ribbon(g, point, rows, spine(1.), tint)


def _rush(g, point, rng, u, d, height):
    """A continuous stalk with a narrow collar, velvet head and pale awn."""
    a, b = height*rng.uniform(-.23, .19), height*rng.uniform(-.03, .19)
    def at(t):
        return point(u+a*t*t, d+b*t, 138.+height*t)
    scale = min(1., height/87.)
    g.tube([at(t) for t in (0., .27, .52, .71, .795)],
           [.92, .78, .66, .58, .5], '788749', 'Leaf', 5)
    head = [at(t) for t in (.793, .809, .832, .94, .969, .983)]
    g.tube(head, [r*scale for r in (.47, 1.29, 1.61, 1.55, 1.34, .49)],
           rng.choice(('946036', 'AD7543', '81512F')), 'Wood', 7)
    g.tube([at(.979), at(1.)], [.42*scale, .16*scale], 'D3AA66', 'Wood', 5)


def _leaflet(g, point, rng, root, side, length, fern):
    """Cupped heart leaves and much narrower, recurved fern pinnae."""
    x, y, z = root
    angle = rng.uniform(-.08, .52) if fern else rng.uniform(.59, 1.36)
    ca, sa = cos(angle), sin(angle)
    reach = rng.uniform(.28, .58)
    turn = rng.uniform(-.26, .23)
    if fern:
        sections = ((0., .05), (.36, .16), (.73, .11))
        tint = _dye(rng.choice(('6B8A40', '889B52', '618341', '76913B')))
    else:
        sections = ((0., .038), (.22, .34), (.43, .41), (.7, .245), (.87, .09))
        tint = _dye(rng.choice(('5E8140', '708733', '6F9147', '81994A', '708641')))

    def spine(t):
        sag = t*t*(.16 if fern else .09)
        return (x+length*(side*ca*t+turn*t*t), y+length*(reach*t+.09*sin(pi*t)),
                z-length*(t*sa+sag))

    rows = []
    for t, w in sections:
        cx, cy, cz = spine(t)
        def edge(sign):
            # Pull the two basal lobes back towards the petiole. The curled
            # margins never meet at a diamond-shaped, perfectly flat rim.
            notch = .127 if not fern and t == .22 else 0.
            spread = w*sign*(1.+sign*turn*.51)
            return (cx-length*(spread*sa+notch*ca*side),
                    cy+length*w*(turn*sign-.19),
                    cz+length*(notch*sa-spread*ca*side))
        gain = .42+.7*t+.33*sin(pi*t)
        rows.append((t, (cx, cy, cz), edge(-1), edge(1), gain))
    _ribbon(g, point, rows, spine(1.), tint)


def _trail(g, point, rng, start, drop, lean, fern):
    """Arch over the stone, with petioles rooted on actual stem segments."""
    draw = rng.uniform
    count = 7 if fern else 10
    phase = draw(0., 2.*pi)
    sweep = lean*draw(-.33, .52)
    reach = draw(.36, .69) if fern else draw(.06, .18)
    path = []
    for i in range(count+1):
        t = i/count
        path.append((start+drop*(sweep*t+.035*sin(phase+5.*t)),
                     31.+(20.+reach*drop)*(1.-(1.-t)**5)+3.2*sin(phase+6.*t),
                     142.+drop*((.98*t-1.57*t*t) if fern else .31*t-1.25*t*t)))
    g.tube([point(*p) for p in path], [.84-.55*i/count for i in range(count+1)],
           '556532' if fern else '52552F', 'Leaf', 4)
    for i in range(1, count+1):
        for side in ((-1, 1) if fern else ((-1)**i,)):
            t = .27 if side < 0 else .82
            a = tuple(p*(1.-t)+q*t for p, q in zip(path[i-1], path[i]))
            length = (drop*.23 if fern else min(18., 8.+drop*.067))
            length *= (.45+.62*sin(pi*(i-t)/count))*draw(.79, 1.24)
            if not fern:
                x, y, z = a
                b = (x+side*.19*length, y+.21*length, z-.057*length)
                g.tube([point(*a), point(*b)], [.31, .23], '69713A', 'Leaf', 3)
                a = b
            _leaflet(g, point, rng, a, side, length, fern)


def _outcrop(g, side, u, size, lean):
    point = coping._frame(side)
    rng = Random(7351+side*7000+u)
    close = side == 3 and u < 0
    for x in (-113, -45, 12, 47, 131, 202):
        station = u+lean*size*(x+rng.uniform(-14, 14))
        h = size*rng.uniform(58, 107)*(1.15 if abs(x) < 60 else .81)
        d = rng.uniform(-32, -11)
        _fan(g, point, rng, station, d, 139., h, lean, rng.randint(11, 16), close)
        if h > 74:
            for _ in range(rng.randint(1, 3)):
                _rush(g, point, rng, station+rng.uniform(-9, 9), d, h*rng.uniform(1.1, 1.65))
    for i in range(6 if size > .75 else 4):
        station = u+size*lean*(rng.choice((-165, 121, 229))+rng.uniform(-19., 19.))
        _trail(g, point, rng, station, size*rng.uniform(53., 103.), lean, True)
    for i in range(4 if size > .75 else 3):
        station = u+size*lean*(rng.choice((-134, 102))+rng.uniform(-35., 35.))
        _trail(g, point, rng, station, size*rng.uniform(108., 228.), lean, False)


def _pocket(g, side, u, size, lean, ears):
    point = coping._frame(side)
    rng = Random(7381+u+side*1791)
    # Keep the old moss cushions as the sockets for the three fans.
    for j in range(4):
        w = (46-j*8)*size
        x = u+lean*size*(18*j-22)
        g.ell(point(x, 36., 144.4-1.9*j), (w, 10, 9) if side % 2 else (10, w, 9),
              rng.choice(('636947', '515E39', '6D7342', '525C3A')), 'Leaf', 9, 4)
    for x, scale in ((0, 1.), (28, .73), (-17, .56)):
        _fan(g, point, rng, u+lean*x*size, 34., 138., scale*size*83., lean, 15, side == 3)
    for i in range(ears):
        _rush(g, point, rng, u+rng.uniform(-8., 8.), 33., (118.-11*i)*size)
    for j in range(3):
        _trail(g, point, rng, u+(34*j-27)*size*lean, rng.uniform(69., 179.)*size, lean, False)


def build(g):
    for side in range(4):
        for sign in (-1, 1):
            coping._wall(g, side, sign)
    rocks.build(_StonePass(g))
    for patch in rocks._PATCHES:
        _outcrop(g, *patch)
    for patch in coping._PATCHES:
        _pocket(g, *patch)
