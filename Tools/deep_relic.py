"""A sunken bronze casting, still carrying the round landing seal.

In FigJam the legs lean back and the body's silhouette merges into the
rotting flank. The slipped plates, silt crust and root paths are original
details. Work in the same pre-profile rig centimetres as the Abyss mesh.
"""
from math import sin, cos, hypot, pi
from random import Random

import abyss_relic


def build(g):
    first = len(g.points)
    _, _, pts, faces, paint = g.parts['NewtDetail']
    assert pts is g.points
    face_start = len(faces)
    # Preserve the cast's courses, hollow legs, recessed seal and chains.
    # The relief is eroded along with its supporting wall below.
    abyss_relic.build(g)
    rng = Random(27376)
    bronze = 'Carving'
    dark, peat, vine, green, tin, crust, umber, pitch = map(g.colour,
        '201E20 372B26 4D3930 344D43 81816A 547563 664332 18171A'.split())

    def surface(z):
        # Follow the cast's wider string courses and bridge over the seams.
        sill = g.ease(z, 80, 86)*g.ease(z, 103, 96)
        rim = g.ease(z, 120, 124)*g.ease(z, 133, 130)
        return 45-.142*(z-92)+3.1*sill+3.36*rim

    def shell(sign, x, z, w, h, lift):
        """Thin exfoliating oxide, split and curled up at one end."""
        phase = rng.uniform(-pi, pi)
        rows = []
        for i in range(7):
            t = i/6
            a = x + w*(.28*sin(phase+6*t)+.43*t)
            b = z + h*(t-.5)
            breadth = w*(.14+.88*sin(t*pi)**.65)*rng.uniform(.62, 1.12)
            inner = surface(b)-.84
            outer = inner+.41+lift*(.16+.85*t**.68)
            ring = [(a+u*breadth, sign*y, b+dz) for u, y, dz in (
                (-1., inner, 0.), (.90, inner, 0.),
                (1., outer-.29, .12), (.06, outer+.29, .4), (-.8, outer, -.23))]
            rows.append(ring if sign > 0 else ring[::-1])
        start = len(g.points)
        g.solid(rows, peat, bronze)
        verdant = rng.choice((crust, umber, green, peat))
        for k in range(start, len(g.points)):
            row, col = divmod(k-start, 5)
            if sign < 0:
                col = 4-col
            c = dark if col < 2 else verdant
            g.pigments[k] = g.mix(c, tin, .34 if row == 6 and col >= 2 else .015)

    for s in (-1, 1):
        # Corrosion grows in patches from the broken central seam and
        # collects in the lower corners of the old thunder pattern.
        for x, z, scale in [(-47, 102, .84), (-8, 119, 1.17),
                            (14, 100, 1.24), (44, 120, .88)]:
            if s < 0:
                x = -x
                z += 3.*sin(x)
            for j in range(4):
                a = x+rng.uniform(-5., 5.)
                b = z+rng.uniform(-5., 4.)
                shell(s, a, b, rng.uniform(1.1, 4.4)*scale,
                      rng.uniform(5., 14.)*scale, rng.uniform(2.3, 4.1))
            for j in range(9):
                a = x+rng.uniform(-7., 7.)
                b = z+rng.uniform(-9., 5.)
                d = rng.uniform(.37, 1.54)
                g.oval((a, s*(surface(b)+.53), b), (0, s, .2),
                       (d*.92, d*1.47, d), rng.choice((pitch, green, crust, peat)),
                       bronze, 6, 3)

        # Two wide root systems undercut the bronze, with smaller capillaries
        # crossing the strands. The end of each root burrows into the flank.
        for x, direction, top in ((-36., 1., 134.), (39., -1., 122.), (4., 1., 116.)):
            x += s*rng.uniform(-5., 5.)
            phase = rng.uniform(-pi, pi)
            bed = rng.uniform(45., 59.)

            def strand(t, delta=0.):
                u = x+direction*t*(15+3.*sin(phase))
                u += 5*sin(8*t+phase)+2.5*sin(12*t)+delta
                z = top+(bed-top)*t
                y = surface(z)+2.28+1.6*sin(17*t+phase)
                y += 11.2*g.ease(z, 94., 65.)-13.*g.ease(z, bed+8., bed)
                y -= 6.4*g.ease(t, .11, 0.)
                return (u, s*y, z)

            spine = [strand(i/22) for i in range(23)]
            g.sweep(spine, [.18+3.55*sin(pi*i/22)**.55*(1+.2*sin(i*1.6))
                            for i in range(23)], peat, g.wet, 8)
            for j in (-1, 1):
                path = []
                for i in range(20):
                    t = i/19
                    q = j*3.3*cos(t*13+phase)+j*7.*sin(t*pi)**4
                    u, y, z = strand(t, q)
                    path.append((u, y+s*(1.6+j*2.25*sin(t*13+phase)), z))
                g.sweep(path, [.10+1.29*sin(pi*i/19)**.64 for i in range(20)],
                        vine if j == 1 else green, g.wet, 5)
            # Torn black pennants of waterweed, narrow edge facing the water.
            for i in (7, 10, 14):
                u, v, z = spine[i]
                h = rng.uniform(12., 31.)
                d = rng.uniform(1.1, 2.68)
                drift = rng.uniform(-7., 7.)
                rows = []
                for k in range(9):
                    t = k/8
                    a = u+t*drift+2.4*sin(8*t)
                    b = v+s*(2.5+6*t+1.34*sin(6*t))
                    w = d*(.055+sin(pi*t)**.69)
                    theta = phase+t*3
                    rows.append([(a+w*dx*cos(theta)-dy*sin(theta),
                                  b+w*dx*sin(theta)+dy*cos(theta), z-t*h)
                                 for dx, dy in ((-1, 0), (0, .27), (1, 0), (0, -.23))])
                g.solid(rows, rng.choice((pitch, peat, green)), g.wet)

    # Smooth, deterministic displacement across the cast, its ornament,
    # joints and attached silt. Freeze the round insert and its three marks.
    fixed = set()
    for f, (color, material) in zip(faces[face_start:], paint[face_start:]):
        if material in ('Inlay', 'Radiance'):
            fixed.update(f)
        elif material == bronze:
            for i in f:
                g.pigments.setdefault(i, color)
    for i in range(first, len(pts)):
        x, y, z = pts[i]
        r = hypot(x, y)
        if i in fixed or (r <= 31.61 and z >= 128.9):
            continue
        # The split opens towards the lip. Rear legs are taller and embedded
        # at a steeper angle, while the forward broken stub lists sideways.
        flank = g.ease(z, 45., 88.)
        edge = g.ease(r, 31.61, 40.)
        shank = max(z-132., 0.)
        neck = g.ease(z, 131., 159.)
        a = g.fbm(x-31, y+19, z, .117)
        b = g.fbm(x+y*.04, y+17., z+6., .29)
        scar = (.67*a+.31*b)*edge*flank
        slip = g.ease(z, 88, 129)*g.ease(abs(x), 22., 6.)
        u = x + .229*(130.-z)*flank - .093*shank
        u += (1 if x >= 0 else -1)*1.68*slip+scar
        v = y + .075*(z-133.)*flank + .072*shank + .69*scar
        h = z + flank*(-.097*x+.062*y-3.12)*edge + scar*.91
        if x > 0 and y > 0:
            h -= 7.3*neck
            v += 5.7*neck
        if x < 0 and y < 0:
            h += 4.2*neck
            u -= 3.4*neck
        pts[i] = (u, v, h)
        if i in g.pigments:
            # Only the exposed flakes retain warm bare metal. Recesses
            # retain cold verdigris and the lower casting is silt-black.
            ox = g.fbm(x, y, z, .051)
            c = g.mix(g.pigments[i], green, .25+.41*g.ease(ox+.33*b, .11, .61))
            c = g.mix(c, dark, .39*g.ease(z, 123., 88.)+.31*g.ease(-a, .04, .52))
            g.pigments[i] = g.value(c, .81+.31*b+.21*a)
