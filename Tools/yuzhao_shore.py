"""Fish-pond marginal planting, in court-space cm. All roots stay on fixed masonry."""
from math import cos, pi, sin
from random import Random


# (quarter turn from east, position along the bank, size, direction of spread)
# Keep the steps, shrine approach, west wind marker and both tower entries open.
# Denser patches at the returns frame the long clear stretches of dressed stone.
_PATCHES = (
    (0, -2725, 1.22,  1), (0, -2095, .65, -1), (0, -1140, .70,  1),
    (0,  1580,  .85, -1), (0,  2580, 1.15, -1),
    (1, -2775,  .83,  1), (1, -1690, .61,  1),
    (1,  1340,  .68,  1), (1,  2440, 1.05, 1),
    (2, -2755,  .95,  1), (2, -1640, .74, -1),
    (2,  1850,  .88,  1), (2,  2720, .58, -1),
    (3, -2580, 1.12,  1), (3, -1240, .60, -1),
    (3,  1490,  .85,  1), (3,  2410, .68, -1),
)


def build(g):
    for side, station, scale, direction in _PATCHES:
        _patch(g, side, station, scale, direction)


def _patch(g, side, station, scale, direction):
    # Local u follows the coping, d runs into the pool. The transform is a
    # rotation so the winding of the stone rings stays the same at all edges.
    rng = Random(7351 + side * 7000 + station)
    draw, pick = rng.uniform, rng.choice
    dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[side]

    def point(u, d, z):
        r, t = 3000 - d, station + u
        return dx*r - dy*t, dy*r + dx*t, z

    def stone(u, d, z, length, depth, height, damp=False):
        # Tilted bedding planes, an undercut foot and a broken shoulder.
        # Every block extends into the bank (d < 0), even at low water.
        n = rng.randint(7, 9)
        corners = [(i + draw(-.24, .24))*2*pi/n for i in range(n)]
        tilt, lean = draw(-.13, .13), draw(-.18, .18)
        verts, faces, colors = [], [], []
        base = pick(('505858', '47524F', '565D57'))
        face = pick(('797C70', '797C74', '787568', '686F6D'))
        crown = pick(('777F57', '677859', '84856B', '888A79'))
        profile = ((-.65, .63), (-.36, .98), (.21, 1), (.46, .70))
        for j, (level, radius) in enumerate(profile):
            for a in corners:
                f = radius * draw(.86, 1.10)
                x = cos(a)*f + level*lean
                y = sin(a)*f
                verts.append(point(u+length*x, d+depth*y,
                                   z+height*(level + tilt*x - .06*y + draw(-.05, .05))))
            if j:
                for i in range(n):
                    a, b = (j-1)*n+i, (j-1)*n+(i+1)%n
                    faces.extend(((a, b, b+n), (a, b+n, a+n)))
                    tone = (base, base if damp else face, face if damp else crown)[j-1]
                    colors.extend([tone]*2)
        for i in range(1, n-1):
            faces.extend(((0, i+1, i), (3*n, 3*n+i, 3*n+i+1)))
            colors.extend((base, face if damp else crown))
        g.add(verts, faces, colors.__getitem__, 'Stone')

    def iris(u, d, z, h):
        # Two narrow surfaces per blade meet at a bright central fold.
        # Upright hearts give way to arching, sometimes straw-coloured leaves.
        phase = draw(0, 2*pi)
        for k in range(rng.randint(17, 23)):
            a = phase + k*2.40 + draw(-.20, .20)
            dx1, dy1 = cos(a), sin(a)
            reach = draw(.11, .96)
            size = h*draw(.74, 1.22)
            width = size*draw(.018, .036)
            twist = draw(-1, 1)
            lean = draw(.05, .23)
            verts = []
            for t, w in ((0, .29), (.38, 1), (.73, .8), (1, 0)):
                run = size*(.04 + reach*(.42*t+.57*t*t))
                x = u+run*dx1
                y = d+run*dy1+lean*size*t*t
                top = z+size*(1.19*t-(.15+reach**2)*t*t*t)
                if w:
                    angle = a+twist*t
                    for side_offset in (-1, 0, 1):
                        offset = width*w*side_offset
                        verts.append(point(x-sin(angle)*offset, y+cos(angle)*offset,
                                           top+(.43*width*w if not side_offset else 0)))
                else:
                    verts.append(point(x, y, top))
            colors = ('384D31', pick(('556A35', '657739', '516D40', '476544')),
                      pick(('7C9345', '899B56', '829447', '748C55')))
            if reach > .68 and rng.random() < .27:
                colors = ('554F31', '948445', 'B5A065')
            g.add(verts, blade, lambda i: colors[i//4], 'Leaf')

    blade = ((0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2),
             (3, 6, 7), (3, 7, 4), (4, 7, 8), (4, 8, 5),
             (6, 9, 7), (7, 9, 8))

    def rush(u, d, z, h):
        # Fine reed spikes above the fans, with a cinnamon coloured seed head.
        a, b = h*draw(-.23, .23), h*draw(-.03, .28)
        p = [point(u+a*t*t, d+b*t, z+h*t) for t in (0, .52, .86, .88, .98, 1)]
        g.tube(p[:3], [1.0, .78, .63], '819152', 'Leaf', n=4)
        g.tube(p[2:], [.76, 1.66, 1.48, .45], pick(('875338', 'A97340')), 'Wood', n=5)

    def trailing(u, h, fern):
        # Root in the seam just under the coping. The rachis arches past the
        # coping before dropping down the retaining wall in the drained view.
        run, sweep = draw(.37, .76), draw(-.64, .64)
        count = 8 if fern else 11
        f = draw(2, 5)
        def path(t):
            return (u+h*(sweep*t + .045*sin(f*t)),
                    -6 + (46+run*h*.41)*(1-(1-t)**4),
                    141+h*(.83*t-1.37*t*t if fern else .29*t-1.28*t*t))

        spine = [path(i/count) for i in range(count+1)]
        verts, faces, colors = [], [], []
        for i, (x, y, z) in enumerate(spine):
            verts.extend((point(x-.81, y, z), point(x+.81, y, z)))
            if i:
                j = (i-1)*2
                faces.extend(((j, j+1, j+3), (j, j+3, j+2)))
                colors.extend(('50623A', '50623A'))
        for i in range(1, count+1):
            for s in ((-1, 1) if fern else ((-1)**i,)):
                inset = .39 if s < 0 else .06
                t = (i-inset)/count
                # Use the actual straight mesh segment so even long, curved
                # tendrils have attached leaves when seen from the bed.
                x, y, z = (b+(a-b)*inset for a, b in zip(spine[i-1], spine[i]))
                size = (.22*h if fern else 16)*(.44+.63*sin(t*pi))*draw(.76, 1.28)
                width = (.17 if fern else .48)*size
                mid = x+s*.48*size
                end = z-(.38 if fern else .88)*size
                j = len(verts)
                verts.extend((point(x, y, z), point(mid, y+width*.14, z+width),
                              point(x+s*size, y+.39*size, end),
                              point(mid, y+width*.65, end-width*.55),
                              point(mid, y+.42*size, .5*(z+end))))
                faces.extend(((j, j+1, j+4), (j+1, j+2, j+4),
                              (j+2, j+3, j+4), (j+3, j, j+4)))
                colors.extend([pick(('617D42', '759249', '839956', '587942'))]*2
                              + [pick(('485E39', '3C603D', '54733C'))]*2)
        g.add(verts, faces, colors.__getitem__, 'Leaf')

    # Short stacks are keyed into the wall rather than resting on the dynamic
    # water plane. Smaller outliers leave exposed joints between the patches.
    for x, d, z, w, r, h in ((0, 8, 114, 117, 87, 110), (-86, 10, 127, 67, 65, 69),
                             (83, 15, 98, 88, 68, 97), (158, 10, 127, 53, 46, 54),
                             (-160, 4, 105, 47, 55, 73)):
        stone(x*scale*direction, d, z, w*scale, r*scale, h*scale)
    # Sparse toe rubble sits in the silt, only visible after draining.
    if scale > .8:
        for i in range(6):
            stone(draw(-184, 158), 11, -696, draw(36, 92), draw(50, 109), draw(48, 150), True)

    for x in (-113, -45, 12, 47, 131, 202):
        height = scale*draw(58, 107) * (1.15 if abs(x) < 60 else .81)
        off = direction*scale*(x+draw(-14, 14))
        d = draw(-32, -11)
        iris(off, d, 139, height)
        if height > 74:
            for i in range(rng.randint(1, 3)):
                rush(off+draw(-9, 9), d, 138, height*draw(1.1, 1.65))
    for i in range(8 if scale > .75 else 5):
        off = scale*direction*(pick((-165, 121, 229))+draw(-19, 19))
        trailing(off, scale*draw(53, 103), True)
    for i in range(5 if scale > .75 else 3):
        off = scale*direction*(pick((-134, 102))+draw(-35, 35))
        trailing(off, scale*draw(108, 228), False)
