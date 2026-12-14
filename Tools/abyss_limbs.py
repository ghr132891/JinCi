"""Blind cavern newt. Compressed forelimbs, broad webbed feet and horn pads.
UE centimetres. The four digits in front and five behind keep the Mire tips
and bind axes, including the reach sampled by the offline stroke tests.
"""
from math import cos, sin, pi, tau, exp, sqrt
from random import Random


# Lateral distance, offset along the spine, half breadth, lower and upper Z.
# Rows span the shoulder, elbow, carpus and palm in the 25-bone rest pose.
_ARM = (
    (21,  1, 14, 26, 56),
    (32,  2, 23, 20, 63),
    (39,  0, 26, 15, 64),
    (47, -6, 27, 12, 63),
    (54,-12, 27,  9, 58),
    (61,-17, 26,  6, 53),
    (66,-21, 24,  4, 48),
    (70,-24, 22,  3, 46),
    (74,-24, 21,  2, 44),
    (79,-23, 22,  1, 43),
    (85,-20, 23, .7, 40),
    (90,-16, 23, .8, 37),
    (96, -9, 21,  1, 32),
    (101,-2, 18,  1, 26),
    (105, 3, 17, .5, 22),
    (110, 8, 20,  0, 20),
    (114,10, 22,  0, 18),
    (118,12, 22, .2, 16),
    (121,14, 20,  1, 13),
    (124,15, 15,  2, 10),
    (126,16,  8,  4,  6),
)


def build(g, side, front):
    direction = 1 if front else -1
    root = 80 if front else -69
    rng = Random(152 + side*3 + direction)
    wet = g.wet
    order = -direction*side

    def point(x, y, z):
        return root+direction*x, side*y, max(0., z)

    def pigment(p, height, crease=0., glint=0.):
        x, y, z = p
        spot = g.fbm(x+9, y-5, z+12, .153)
        tint = g.mix(g.skin(p, height), g.honey, .29*g.ease(spot, .19, .53))
        tint = g.mix(tint, g.jade, glint)
        return g.value(tint, 1.18-.53*crease)

    def surface(t, a):
        y, x, width, low, high = g.curve(_ARM, t)
        u, v = cos(a), sin(a)
        above = g.ease(v, -.38, .59)
        thigh = exp(-((y-55)/15)**2)
        forearm = exp(-((y-88)/11)**2)
        if not front:
            width += 2.9*thigh + 1.1*forearm
            high += 3.3*thigh
        palm = g.ease(y, 99, 113)*g.ease(y, 125, 115)
        # Oblique flexor bundles straddle a furrow turning across the wrist.
        split = exp(-((u-.23*sin(.105*y-.6))/.168)**2)
        swell = (thigh*3.5 + forearm*2.9)*(.76-1.33*split)
        # Broken accordion folds at the elbow and wrist. Embed the troughs
        # in the loft so their highlights follow deformation, even from below.
        bend = y + 4.38*u + 1.63*sin(3*a + side*.46) + .44*cos(.31*y-6*a)
        cut = 0.
        roll = 0.
        for start in (63., 69.5, 75., 81.5, 89.7, 97.2, 102.7, 107.5):
            d = bend-start
            cut += exp(-(d/1.41)**2)
            roll += exp(-((d-2.23)/1.94)**2)
        relief = 1.32*roll - 1.65*cut + .41*cos(9*a+.133*y)*forearm
        tendon = palm*(1.43*cos(12*u-.155*y)+.41*sin(19*u+.17*y))
        lift = swell + tendon + relief
        low = max(0., low)
        z = low + (high-low)*(.5+.5*v)
        z += above*lift - 1.14*palm*g.ease(-v, .31, .84)
        p = point(x+(width+.89*relief)*u, y, z)
        return p, pigment(p, .83*v-.12, cut*above, (.104*roll+.096*max(0.,tendon))*above)

    rings, colours = [], []
    for j in range((len(_ARM)-1)*4+1):
        row = [surface(j/4, order*tau*i/32) for i in range(32)]
        rings.append([p for p,c in row])
        colours.append([c for p,c in row])
    g.flesh(rings, colours, wet)

    # Flattened gland clusters, with a few rusty nodules at the upper arm.
    for i in range(34):
        t = rng.uniform(5.55, 16.7)
        a = rng.uniform(.25, 2.93)
        p, shade = surface(t, a)
        r = rng.uniform(1.05, 2.31)*(1. if t < 12 else .8)
        stain = rng.choice((g.kelp, g.reef, g.honey, g.jade))
        n = (direction*cos(a), side*.25, sin(a))
        g.oval(p, n, (r*1.29, r, .72*r), g.mix(shade, stain, .48),
               wet, 7, 4, axis=(0,1,0))

    # Narrow algae strands run down one side of the heavy joint. Their
    # roots and tips are embedded in the same weighted skin as the arm.
    for i in range(3):
        path = []
        for j in range(17):
            t = j/16
            a = (.51+i*.347)*(1.-t)+.22+.21*sin(6*t+i)
            if not front:
                a = pi-a
            p, _ = surface(4.65+i*.34+(4.82-.68*i)*t, a)
            path.append(p)
        g.sweep(path, g.taper(len(path), .83+.27*i),
                g.mix(g.clay, g.deep, .57+.11*i), wet, 6)
        for j in (5, 8, 11):
            g.oval(path[j], (1,side,.74), (1.59,1.22,1.43),
                   g.mix(g.lip, g.clay, rng.random()), wet, 6, 3)

    # Compression ridges do not run full circles around the limb.
    for i, t in enumerate((6.4, 7.67, 9.61, 11.57, 13.37, 14.49)):
        arc = []
        for j in range(17):
            a = .15 + .19*(i%3) + (2.38-.16*(i%2))*j/16
            q = t-.79*cos(a)-.19*sin(3*a+side*.46)
            arc.append(surface(q,a)[0])
        dye = g.mix(g.reef, g.jade, .32+.11*sin(i))
        g.sweep(arc, g.taper(len(arc), 1.14 if t<10 else .87), dye, wet, 6)

    lengths = (132,144,141,129) if front else (129,140,145,142,132)
    count = len(lengths)

    def digit(i, t):
        v = i*2/(count-1)-1
        dx = 7+16.6*v
        dy = lengths[i]-113
        x = 11+16*v + dx*t + 1.31*sin(pi*t)*(v+side*.36)
        y = 113 + dy*t
        # Broader and flatter towards the end. The joints pinch just behind
        # each pad. A short rounded end preserves the original stroke reach.
        joint = exp(-((t-.455)/.125)**2)
        fold = exp(-((t-.625)/.048)**2) + .7*exp(-((t-.358)/.041)**2)
        pad = exp(-((t-.821)/.129)**2)
        r = 7.28 - 2.68*t + .74*joint + .61*pad - .36*fold
        r *= (1-.93*g.ease(t,.872,1))*(1-.07*abs(v))
        h = r*(.944-.177*pad)
        z = 8.19 - 4.87*g.ease(t,-.092,.838) + .76*joint
        length = sqrt(dx*dx+dy*dy)
        return x,y,z,r,h,dy/length,-dx/length,fold,joint

    for i in range(count):
        rings, colours = [], []
        for j in range(22):
            t = j/21
            x,y,z,r,h,ux,uy,fold,joint = digit(i,t)
            pts, dyes = [], []
            for k in range(14):
                a = order*tau*k/14
                u,v = cos(a),sin(a)
                p = point(x+r*u*ux, y+r*u*uy, z+v*h)
                pts.append(p)
                dyes.append(pigment(p, .68*v-.23, fold, .32*joint*g.ease(v,.21,.98)))
            rings.append(pts)
            colours.append(dyes)
        g.flesh(rings,colours,wet)

        # A worn, shallow horn plate wraps the top of each terminal pad.
        # Keep its leading edge inside the soft toe, with a chipped margin.
        rings, colours = [], []
        tone = g.colour(('8A7961','877464','706252','807160','786754')[i])
        for j in range(8):
            s = j/7
            pts, dyes = [], []
            for k in range(12):
                a = order*tau*k/12
                u,v = cos(a),sin(a)
                t = .665+.265*s-.028*u*u*(2*s-1)+.007*cos(7*u+i)
                x,y,z,r,h,ux,uy,_,_ = digit(i,t)
                q = u*(.681+.136*sin(pi*s))
                top = z+h*sqrt(1.-q*q)
                lift = -.478+1.138*v+.49*sin(pi*s)+.144*cos(14*q+i)
                pts.append(point(x+r*q*ux, y+r*q*uy, top+lift))
                dye = g.mix(g.reef, tone, g.ease(s,.092,.84))
                dyes.append(g.value(dye, .84+.21*cos(14*q+i)+.19*v))
            rings.append(pts)
            colours.append(dyes)
        g.flesh(rings, colours, wet)

    # Flatten the membrane between adjacent toes, leaving a broad crescent
    # between their free tips. The free edge darkens on the underside.
    for i in range(count-1):
        rings, colours = [], []
        for j in range(9):
            f = j/8
            pts, dyes = [], []
            for k in range(14):
                a = order*tau*k/14
                u = .5+.5*cos(a)
                arch = sin(pi*u)
                t = .09+f*(.687-.176*arch)
                p = digit(i,t)
                b = digit(i+1,t)
                x,y,z = (p[n]+(b[n]-p[n])*u for n in range(3))
                # Roll both surfaces together as the web meets the water.
                margin = g.ease(f,.66,1.)
                thick = (1.67-.61*f)*(1.-.88*margin)
                pts.append(point(x,y,z+thick*sin(a)-(1.35+.64*margin)*arch))
                c = g.mix(g.reef,g.umber,.51*arch)
                dyes.append(g.mix(c,g.jade,.13+.49*margin))
            rings.append(pts)
            colours.append(dyes)
        g.flesh(rings,colours,wet)
