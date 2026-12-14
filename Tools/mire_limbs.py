"""Giant salamander limbs in the pool's reference pose, in UE centimetres."""
from math import cos, sin, pi, tau, exp, sqrt
from random import Random


# Distance from the spine, fore/aft bend, half breadth, sole, crown.
# Keep every section in the same Y plane for the shoulder and wrist weights.
_ARM = (
    (21,  1, 14, 26, 56),
    (32,  2, 21, 21, 62),
    (39,  0, 24, 18, 62),
    (47, -6, 25, 15, 60),
    (54,-12, 25, 12, 56),
    (61,-17, 23,  9, 49),
    (66,-21, 20,  7, 44),
    (70,-24, 18,  6, 42),
    (74,-24, 17,  5, 41),
    (79,-23, 17,  4, 38),
    (85,-20, 18,  3, 36),
    (90,-16, 19,  2, 33),
    (96, -9, 17,  2, 27),
    (101,-2, 14,  2, 22),
    (105, 3, 13,  1, 19),
    (110, 8, 17,  0, 18),
    (114,10, 19,  0, 17),
    (118,12, 19, .2, 14),
    (121,14, 17,  1, 11),
    (124,15, 14,  2,  8),
    (126,16,  8,  4,  6),
)


def build(g, side, front):
    """Append one complete limb to the current newt mesh."""
    direction = 1 if front else -1
    root = 80 if front else -69
    rng = Random(152 + side*3 + direction)
    wet = g.wet
    order = -direction*side

    def point(x, y, z):
        return (root + direction*x, side*y, max(0., z))

    def colour(p, height, crease=0., highlight=0.):
        base = g.skin(p, height)
        # Copper freckles break into an olive edge at the wrist.
        x, y, z = p
        spot = g.fbm(x+9, y-5, z+12, .14)
        tint = g.mix(base, g.honey, .31*g.ease(spot,.18,.56))
        tint = g.mix(tint, g.jade, highlight)
        return g.value(tint, 1.18 - .35*crease)

    def section(t, a):
        y, x, width, low, high = g.curve(_ARM, t)
        u, v = cos(a), sin(a)
        above = g.ease(v, -.38, .64)
        # A fuller pushing haunch, and paired muscle bellies divided by
        # a shallow furrow. The inner fold is pulled toward the bent joint.
        thigh = exp(-((y-55)/15)**2)
        shank = exp(-((y-89)/11)**2)
        if not front:
            width += 2.5*thigh + 1.3*shank
            high += 3*thigh
        split = exp(-((u-.14*cos(y*.14))/.18)**2)
        lift = (thigh*2.6 + shank*2.2)*(.77-1.25*split)
        bend = y + 3.7*u + 1.2*sin(3*a + side*.51)
        palm = g.ease(y,101,110)*g.ease(y,125,115)
        cut = sum(exp(-((bend-s)/1.36)**2) for s in (67,72,78,101,105))
        lift += .78*palm*cos(10*u - y*.17) - 1.58*cut
        # More of the palm bears on the ground than the near-circular elbow.
        low = max(0.,low)
        z = low + (high-low)*(.5+.5*v)
        z += above*lift - .86*palm*g.ease(-v,.34,.96)
        p = point(x + (width-.74*cut)*u, y, z)
        return p, colour(p, .86*v-.1, cut*above, .13*(1-split)*above)

    rings, colours = [], []
    for j in range((len(_ARM)-1)*4+1):
        row = [section(j/4, order*tau*i/32) for i in range(32)]
        rings.append([p for p,c in row])
        colours.append([c for p,c in row])
    g.flesh(rings, colours, wet)

    # Elliptic glands sit partly below the skin, clustered around the joints.
    for _ in range(31):
        t = rng.uniform(4.3 if front else 3.6, 15.2)
        a = rng.uniform(.39, 2.98)
        p, shade = section(t, a)
        r = rng.uniform(.62, 1.98) * (1. if t<12 else .76)
        normal = (direction*cos(a), side*.25, sin(a))
        stain = rng.choice((g.kelp,g.reef,g.honey,g.jade))
        g.oval(p,normal,(r*1.43,r,.59*r),g.mix(shade,stain,.46),
               wet,8,4,axis=(0,1,0))

    # Crests wrap the compressed elbow and cuffs. A fine pair of tendons
    # flattens out before the toe roots, following the actual loft surface.
    for t in (6.7, 8.12, 13.38):
        path = [section(t-.56*cos(a)+.12*sin(3*a),a)[0]
                for a in (.43+2.23*k/16 for k in range(17))]
        g.sweep(path,g.taper(len(path),1.16 if t<10 else .86),
                g.mix(g.reef,g.jade,.37),wet,7)
    for flank in (-1,1):
        path = [section(t,pi/2+flank*(.28+.084*cos(t*1.48)))[0]
                for t in (9.8+j*.32 for j in range(22))]
        g.sweep(path,g.taper(len(path),.87),g.mix(g.reef,g.kelp,.7),wet,7)

    # The opposing margins are shorter and turn away from the centre digits.
    lengths = (132,144,141,129) if front else (129,140,145,142,132)
    count = len(lengths)

    def digit(i, t):
        v = i*2/(count-1)-1
        reach = lengths[i]
        dx = 7+18.6*v
        dy = reach-113
        x = 11+14*v + dx*t + .97*sin(pi*t)*(v+side*.5)
        y = 113 + dy*t
        # Rounded knuckles and flattened sensory pads, without claws.
        knuckle = exp(-((t-.48)/.11)**2)
        pad = exp(-((t-.87)/.115)**2)
        r = 5.52 - 2.75*t + .95*knuckle + 1.28*pad
        r *= (1-.83*g.ease(t,.93,1))*(1-.055*abs(v))
        z = 8.32 - 5.2*g.ease(t,-.13,.85) + .72*knuckle
        return x,y,z,r,dx,dy,knuckle,pad

    for i in range(count):
        rings, colours = [], []
        for j in range(24):
            t = j/23
            x,y,z,r,dx,dy,k,pad = digit(i,t)
            length = sqrt(dx*dx+dy*dy)
            pts, dyes = [], []
            for sp in range(14):
                a = order*tau*sp/14
                u,v = cos(a),sin(a)
                h = r*(.94-.13*pad)
                p = point(x+r*u*dy/length,y-r*u*dx/length,z+v*h)
                edge = (.23*k+.51*pad)*g.ease(v,-.7,.15)
                pts.append(p)
                dyes.append(colour(p, v*.57-.31, highlight=edge))
            rings.append(pts)
            colours.append(dyes)
        g.flesh(rings,colours,wet)

    # Each shallow web is closed on both sides. The free margin forms an
    # inward arc, leaving each soft fingertip separate in silhouette.
    for i in range(count-1):
        rings, colours = [], []
        for j in range(12):
            f = j/11
            pts, dyes = [], []
            for k in range(20):
                q = order*tau*k/20
                u = .5+.5*cos(q)
                arch = sin(pi*u)
                t = .09+f*(.61-.22*arch)
                a = digit(i,t)
                b = digit(i+1,t)
                x,y,z = (a[n]+(b[n]-a[n])*u for n in range(3))
                p = point(x,y,z+(1.26-.57*f)*sin(q)-1.32*arch)
                c = g.mix(g.reef,g.umber,.5*arch)
                pts.append(p)
                dyes.append(g.mix(c,g.jade,.28+.42*g.ease(f,.7,1)))
            rings.append(pts)
            colours.append(dyes)
        g.flesh(rings,colours,wet)
