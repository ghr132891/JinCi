"""Carved jade lotus and paired bronze cups for the game's inner court.

This is an original water motif, not a reconstruction of the hall's statuary.
UE centimetres, built on the original 360 x 560 cm block at z=195.
"""
from math import cos, hypot, pi, sin, tau
import pilgrim_shapes as geo


X = 4750


def _glaze(verts,faces,tones,material):
    # Share pigment across adjacent cuts of one petal. Keep the keel and the
    # gilt wire geometrically distinct while letting the colour grade to ivory.
    wet=[[] for _ in verts]
    for f,tone in zip(faces,tones,strict=True):
        rgb=geo.colour(tone)
        for i in f:
            wet[i].append(rgb)
    dry={p:tuple(sum(channel)/len(channel) for channel in zip(*paints))
         for p,paints in zip(verts,wet)}
    geo.add(verts,faces,lambda i:lambda x,y,z:dry[(x,y,z)],material)


def _turned(g, x, y, profile, tones, n=32, material='Metal', phase=0, glaze=False):
    """One continuous turned surface, including the return lip inside a cup."""
    assert len(tones) == len(profile)-1
    verts = [(x+r*cos(phase+tau*i/n), y+r*sin(phase+tau*i/n), z)
             for z, r in profile for i in range(n)]
    faces = []
    for k in range(0, len(verts)-n, n):
        for i in range(n):
            a, b = k+i, k+(i+1) % n
            faces.append((a, b, b+n, a+n))
    faces.extend((tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))))
    colors = [c for c in tones for _ in range(n)] + [tones[0], tones[-1]]
    if glaze:
        _glaze(verts,faces,colors,material)
    else:
        g.add(verts,faces,colors.__getitem__,material)


def _stand(g):
    # The pale stone skirt and patinated brass neck sit in separate rebates.
    g.box((X, 0, 198), (350, 548, 10), '706F60', 'Stone', 2)
    g.box((X, 0, 206), (354, 552, 9), 'C5BDA4', 'Stone', 2)
    _turned(g, X, 0, [(210, 145), (216, 150), (223, 150), (227, 139),
                       (231, 137), (239, 122), (243, 121)],
            ['8C9489', 'DAD1B7', 'B1B6A9', '727F76', 'A9AA93', '615C50'],
            8, 'Stone', pi/8)
    _turned(g, X, 0, [(242, 126), (247, 128), (251, 124), (253, 109), (259, 103),
                       (266, 90), (274, 87), (288, 87), (293, 93), (299, 96),
                       (304, 96), (306, 112), (310, 118), (316, 118), (320, 108)],
            ['7C5834', 'DBAC60', '916339', 'E8C67F', '66492E', '3B6E60', '244D4A',
             'AA783E', 'E2AE60', '8A5936', '3E6352', '698E74', 'EDBE68', 'AE7737'])
    _turned(g, X, 0, [(317, 76), (336, 83), (354, 75), (369, 44)],
            ['72502D', '996432', 'DBAD60'])
    for j in range(24):
        a = tau*j/24
        g.ell((X+88*cos(a), 88*sin(a), 280), (6, 6, 8),
              'E7BB6D' if j % 2 else '79BAA3', 'Metal', 8, 4)


def _petal(g, a, path, palette):
    # Each jewelled petal is a closed volume, with a convex keel below and
    # raised edges above. V is transverse, N points into the bowl. V x N
    # follows the root-to-tip tangent, even where the tip bends back out.
    ca, sa = cos(a), sin(a)
    section = [(-1, .21), (-.87, .035), (-.52, -.134), (-.13, -.20),
               (0, -.26), (.13, -.20), (.52, -.134), (.87, .035),
               (1, .21), (.93, .29), (.58, .175), (.17, .105),
               (0, .14), (-.17, .105), (-.58, .175), (-.93, .29)]
    stride = len(section)
    verts, faces, tones, wire = [], [], [], []
    for i, (r, z, width) in enumerate(path):
        before, after = path[max(0, i-1)], path[min(i+1, len(path)-1)]
        dr, dz = after[0]-before[0], after[1]-before[1]
        scale = width / hypot(dr, dz)
        for span, h in section:
            u, v = r-h*dz*scale, span*width
            verts.append((X+u*ca-v*sa, u*sa+v*ca, z+h*dr*scale))
        wire.append(verts[-stride+4])
        if i:
            for j in range(stride):
                k = (i-1)*stride
                p, q = k+j, k+(j+1) % stride
                faces.append((p, q, q+stride, p+stride))
                # The carved rim and the upper face catch more of the skylight.
                tint = (0, 0, 1, 2, 2, 3, 3, 4)[i-1]
                tones.append(palette[min(4, tint+(j >= 8 or j in (0, 7)))])
    faces.extend((tuple(reversed(range(stride))), tuple(range(len(verts)-stride, len(verts)))))
    tones.extend((palette[0], palette[-1]))
    _glaze(verts,faces,tones,'Jade')
    g.tube(wire[1:], [1.4, 1.8, 1.6, 1.4, 1.2, 1.05, .8, .45],
           'D3A454', 'Metal', 5)


def _bloom(g):
    # Offset whorls. An open face towards the entrance (-X) allows the centre
    # to be read against the rear petals even from the foot of the steps.
    rows = [
        (10, .0, 319, 42, 163, 78, 39, ['32655A', '468977', '75AF98', '9BD1B7', 'CDE6C7']),
        (8, .46, 335, 37, 125, 106, 40, ['4E8777', '7EB5A0', 'B6D7C3', 'D9E6CB', 'FCF1CF']),
        (6, .07, 351, 31, 78, 116, 33, ['8DAE94', 'BBCEB0', 'E6E4BF', 'F8EAC8', 'FFF7DA']),
    ]
    for layer, (count, offset, z, start, end, rise, width, palette) in enumerate(rows):
        for j in range(count):
            a = tau*(j+offset)/count
            high = rise+(13+9*layer)*cos(a)+3*sin(3*a+.4)
            path = []
            for t, spread in ((0, .32), (.14, .62), (.29, .88), (.44, 1.0),
                              (.61, .96), (.76, .77), (.88, .49), (.96, .22), (1, .045)):
                radial = t + (.125-.025*layer)*sin(pi*t) - .052*sin(2*pi*t)
                lift = t - (.17-.044*layer)*sin(pi*t) + .04*sin(2*pi*t)
                path.append((start+(end-start)*radial, z+high*lift, spread*width))
            _petal(g, a, path, palette)


def _heart(g):
    # A single gilt drop rises from the pod. Fine ribs die away at the tip.
    profile = [(362, 28), (388, 39), (409, 43), (425, 37), (431, 34),
               (436, 37), (446, 45), (460, 47), (475, 44), (491, 36),
               (506, 25), (520, 14), (534, 5), (544, 1.1)]
    _turned(g, X, 0, profile, ['684521', 'B27D43', '82A987', '336557', 'F1C776',
                               '985B24', 'CE8936', 'EBAF4A', 'F3BF60', 'FFD682',
                               'E8A749', 'F6C169', 'FFDE8F'], n=48, glaze=True)
    for j in range(12):
        a = tau*j/12
        g.tube([(X+r*cos(a), r*sin(a), z) for z, r in profile[5:-1]],
               [1.8, 2.1, 2.2, 2.1, 1.9, 1.6, 1.2, .5], 'FFE498', 'Metal', 5)
        g.ell((X+41*cos(a), 41*sin(a), 420), (4, 4, 6), 'FFD176', 'Metal', 8, 4)


def _cup(g, x, y):
    # Open bronze dou, with a tall stem, paired scroll ears and a deep bowl.
    _turned(g, x, y, [(210, 35), (214, 37), (218, 36), (223, 26), (229, 20),
                      (240, 12), (250, 10), (253, 14), (259, 14), (264, 10),
                      (297, 8), (302, 12), (309, 12), (313, 17), (316, 26),
                      (323, 34), (335, 40), (338, 43), (342, 43), (343, 38),
                      (336, 36), (326, 29), (321, 23), (319, 14)],
            ['716040', 'CAA061', '548274', '40685F', '284A45', 'BC8642',
             '704E2D', 'DEA95B', '865C31', '4F7F6A', '9F793F', 'CF9D58',
             '5A4733', '335953', '426A60', '69907A', '5E4A32', 'DCA45B',
             'F5CF7D', '92602F', '725331', '523E2B', '392C1E'], n=32)
    for s in (-1, 1):
        g.tube([(x, y+s*u, z) for u, z in [(36, 328), (46, 333), (54, 343),
                                            (54, 352), (49, 355), (45, 352), (46, 348)]],
               [4, 3.4, 3.2, 2.8, 2.6, 2.4, 2.1], 'CF9954', 'Metal', 7)
    for i in range(16):
        a = tau*i/16
        g.tube([(x+r*cos(a), y+r*sin(a), z) for r, z in [(26, 316), (34, 323), (40, 335)]],
               [.8, 1.8, .8], 'A98C51', 'Metal', 5)


def build(g):
    _stand(g)
    _bloom(g)
    _heart(g)
    for y in (-218, 218):
        _cup(g, X-69, y)
