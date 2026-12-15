"""Futan's broken vessel. Dimensions in centimetres before the nape lift.

The three FigJam water levels show an open round seat and short projecting
feet. The radial score marks and cast flanges are details for the game.
"""
from math import cos, sin, tau
import chenyuan_relic


class Foundry:
    """Record each cast foot, including its relief and subsequent chips."""
    def __init__(self, g):
        self.g = g
        self.feet = {}
        self.chips = []
        self.current = None

    def __getattr__(self, key):
        return getattr(self.g, key)

    def solid(self, rows, colour, material, close=True):
        start = len(self.points)
        self.g.solid(rows, colour, material, close)
        if material != 'Carving':
            return
        shape = len(rows), len(rows[0])
        if shape == (5, 8):
            assert self.current is None
            x, y, _ = rows[0][0]
            self.current = (1 if x > 0 else -1, 1 if y > 0 else -1)
            self.feet[self.current] = [start]
        elif shape in ((6, 8), (8, 8)) and self.current:
            self.feet[self.current].append(len(self.points)-32)
        elif shape == (6, 6) and self.current:
            self.feet[self.current].append(len(self.points))
            if len(self.feet[self.current]) == 4:
                self.current = None
        elif shape == (7, 6):
            x, y, _ = rows[0][0]
            self.chips.append(((1 if x > 0 else -1, 1 if y > 0 else -1),
                               range(start, len(self.points))))


def stubs(work):
    """Shorten the cast along each socket's own axis, keeping its bore."""
    pts = work.points

    def centre(i):
        return tuple(sum(axis)/8 for axis in zip(*pts[i:i+8]))

    # The rear left break rises higher, the forward right is nearly flush.
    heights = {(-1, -1): 153., (-1, 1): 145., (1, -1): 149., (1, 1): 138.}
    assert work.feet.keys() == heights.keys() and work.current is None
    for key, (begin, lip, _, end) in work.feet.items():
        sx, sy = key
        a, b, bottom = centre(begin+8)
        c, d, top = centre(lip)
        assert top > bottom
        ranges = [range(begin, end)] + [indices for foot, indices in work.chips if foot == key]
        for indices in ranges:
            for i in indices:
                x, y, z = pts[i]
                t = (z-bottom)/(top-bottom)
                # Include the extra backward tilt in the final body profile.
                u = 46*sx+.76*(x-a-t*(c-a)) + (4.5*sx+2.)*t
                v = 26*sy+.79*(y-b-t*(d-b)) + 2.6*sy*t
                h = 127.+t*(heights[key]-127.)
                pts[i] = u, v, h


def dish(g):
    """A shallow cast basin. Keep the original recessed seat and glyph."""
    dark, oxide, bronze, salt, worn, gleam = map(g.colour,
        '251E18 4F6B54 947345 86A587 C7A469 E4C48A'.split())
    # The two rising rails surround a thin recessed runnel. The inner
    # bevel tucks under the broken lip and is dark in the missing sectors.
    section = ((30.9, 126., dark), (30.9, 133.3, dark), (31.8, 133.9, worn),
               (33.4, 133.6, bronze), (34.2, 133.1, oxide), (35., 133., dark),
               (36., 133.8, salt), (39.9, 134.6, bronze), (41., 135.5, worn),
               (42., 135.8, gleam), (43.2, 134.8, bronze), (43., 131.7, oxide),
               (41.1, 129.3, dark), (39.8, 126., dark))
    for unit in range(12):
        rows = []
        tones = []
        for j in range(9):
            row = []
            for radius, z, dye in section:
                f = (radius-31)/12
                # Stagger the fracture lines while keeping the same break
                # on both edges of every adjacent pair of fragments.
                a = (unit+(j+.036)/8.072)*tau/12
                a += .017*sin(6*a+f*4.7)+.023*f
                x = radius*cos(a)*(1+.105*f)
                y = radius*sin(a)*(1-.022*f)
                wear = g.fbm(x-7, y+9, z, .095)
                fleck = g.fbm(x+3, y, z-11, .34)
                z += f*(.83*sin(3*a)+.39*wear+.23*fleck)
                if unit in (2, 7, 9) and j < 2:
                    z -= (2-j)*.97*f
                row.append((x, y, z))
                patina = .77*g.ease(wear+.42*fleck, .08, .63)
                tones.append(g.value(g.mix(dye, oxide, patina), .93+.3*fleck+.21*wear))
            rows.append(row)
        first = len(g.points)
        g.solid(rows, bronze, 'Carving')
        g.pigments.update(enumerate(tones, first))


def build(g):
    start = len(g.points)
    _, _, pts, faces, colors = g.parts['NewtDetail']
    first = len(faces)
    work = Foundry(g)
    chenyuan_relic.build(work)
    stubs(work)
    # Gather the dangling roots under the casting. Draw the anterior
    # shoots in most strongly, leaving the shoulder free to move.
    roots = {i for f, (_, m) in zip(faces[first:], colors[first:]) if m == g.wet for i in f}
    for i in roots:
        x, y, z = pts[i]
        front = g.ease(x, 7., 53.)
        free = g.ease(z, 105., 62.)
        pts[i] = (x-free*front*10.3, y*(1-free*(.11+.09*front)),
                  z+free*(.12*(85.-z)-3.5*front))
    assert roots and min(roots) >= start
    dish(g)
