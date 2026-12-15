"""Futan · flattened swimmer's hands for the 25-bone Mire rig (cm).

The spreading forelimbs are visible in the three water studies. The tendon
fan, finger counts, colour of the webs and glands are sculptural choices.
"""
from math import cos, sin, pi, tau, exp, sqrt
from random import Random


# Distance from spine, longitudinal offset, half width, sole and crest.
# Preserve the original shoulder, elbow and wrist stations for the skinning.
_ARM = (
    (21,  1, 14, 26, 56),
    (32,  2, 22, 20, 61),
    (39,  0, 25, 15, 61),
    (47, -6, 26, 12, 59),
    (54,-12, 25,  9, 55),
    (61,-17, 23,  7, 49),
    (66,-21, 21,  5, 45),
    (70,-23, 20,  4, 42),
    (74,-24, 19,  3, 40),
    (79,-23, 19,  2, 38),
    (85,-20, 20,  1, 36),
    (90,-16, 20,  1, 33),
    (96, -9, 18,  1, 29),
    (101,-2, 15, .9, 24),
    (105, 3, 14, .4, 20),
    (110, 8, 18,  0, 18),
    (114,10, 21,  0, 16),
    (118,12, 21, .2, 14),
    (121,14, 19,  1, 11),
    (124,15, 14,  2,  8),
    (126,16,  7,  4,  6),
)


def build(g, side, front):
    direction = 1 if front else -1
    root = 80 if front else -69
    rng = Random(951 + side*3 + direction)
    wet = g.wet
    order = -direction*side
    # Individual finger spread, reach, and lateral sweep at mid-phalanx.
    # Short outer fingers curl away from the axis of the two leading fingers.
    rays = ((-17,137,-1.5), (1,150,-.4), (16,147,1.), (30,132,2.)) if front else (
            (-15,132,-1.1), (-6,143,-.7), (6,148,.2), (17,145,.96), (26,135,1.35))
    spread = [2*i/(len(rays)-1)-1 for i in range(len(rays))]

    def point(x, y, z):
        return root+direction*x, side*y, max(0., z)

    def pigment(p, height, crease=0., glint=0.):
        x, y, z = p
        spot = g.fbm(x+9, y-5, z+12, .153)
        tint = g.mix(g.skin(p, height), g.honey, .18*g.ease(spot, .19, .53))
        tint = g.mix(tint, g.jade, glint)
        return g.value(tint, 1.27-.39*crease)

    def surface(t, a):
        y, x, width, low, high = g.curve(_ARM, t)
        u, v = cos(a), sin(a)
        above = g.ease(v, -.38, .59)
        thigh = exp(-((y-55)/15)**2)
        arm = exp(-((y-88)/11)**2)
        if not front:
            width += 3.2*thigh + 1.35*arm
            high += 4.2*thigh
        palm = g.ease(y, 100, 112)*g.ease(y, 125, 117)
        line = .22*sin(.106*y-.6)
        split = exp(-((u-line)/.23)**2)
        swell = (thigh*2.4 + arm*2.6)*(.73-1.08*split)
        # Short oblique folds fade before the extended extensor surface.
        bend = y+4.67*u+1.22*sin(3*a+side*.48)+.37*cos(.31*y-6*a)
        cut = roll = 0.
        for i, start in enumerate((62., 69., 75.5, 82., 97.7, 103.)):
            d = bend-start
            taper = g.ease(u, -.97, -.21) if i%2 else g.ease(u,.92,.11)
            cut += taper*exp(-(d/1.5)**2)
            roll += taper*exp(-((d-2.47)/2.3)**2)
        relief = 1.09*roll - 1.28*cut + .29*cos(9*a+.133*y)*arm
        # Tendons are raised in the arm loft. No accessory tubes crossing
        # the wrist when it flexes during the returning stroke.
        fan = g.ease(y, 93., 118.)
        tendon = sum(exp(-((u-r*(.24+.53*fan)-line*(1-fan))/.122)**2)
                     for r in spread)
        tendon *= g.ease(y, 91, 104)*g.ease(y, 125, 118)
        skin = g.fbm(x+width*u, side*y, high*v, .17)
        lift = swell+relief+1.45*tendon+.49*skin
        z = max(0.,low)+(high-low)*(.5+.5*v)
        z += above*lift-.97*palm*g.ease(-v,.31,.84)
        p = point(x+(width+.64*relief)*u, y, z)
        return p, pigment(p, .83*v-.12, cut*above, (.11*roll+.19*tendon)*above)

    rings, colours = [], []
    for j in range((len(_ARM)-1)*4+1):
        row = [surface(j/4, order*tau*i/48) for i in range(48)]
        rings.append([p for p,c in row])
        colours.append([c for p,c in row])
    g.flesh(rings, colours, wet)

    # Low patches of glands on the folded skin. Follow the local extensor
    # direction along the arm, with the denser patches behind the elbow.
    for i in range(23):
        t = rng.uniform(5.3, 13.1)
        a = rng.uniform(.29, 2.82)
        p, shade = surface(t,a)
        r = rng.uniform(.77, 1.83)*(1. if t<10 else .77)
        stain = rng.choice((g.kelp,g.reef,g.jade))
        n = (direction*cos(a), side*.25, sin(a))
        axis = ((-.48 if t<8 else .54)*direction, side,-.42)
        g.oval(p,n,(r*1.51,r,.39*r),g.mix(shade,stain,.26),
               wet,8,4,axis=axis)

    def digit(i, t):
        w = spread[i]
        dx, reach, bow = rays[i]
        dy = reach-113
        bow += .32*side
        x = 11+15*w+dx*t+bow*sin(pi*t)
        y = 113+dy*t
        tangent = dx+pi*bow*cos(pi*t)
        scale = sqrt(tangent*tangent+dy*dy)
        # Raised first joint, low distal cushion and a continuous cap.
        # Keep the distal pad on the floor across the full fan in rest pose.
        joint = exp(-((t-.445)/.128)**2)
        pad = exp(-((t-.827)/.121)**2)
        fold = exp(-((t-.611)/.042)**2)+.62*exp(-((t-.356)/.044)**2)
        cap = sqrt(max(.003, 1.-max(0.,(t-.895)/.105)**2))
        r = (5.91-3.05*t+.36*joint+.43*pad-.24*fold)*cap*(1.-.056*abs(w))
        h = r*(.93-.13*pad)
        z = 8.39-5.95*g.ease(t,-.02,.816)+.69*joint+.22*w*sin(pi*t)
        return x,y,z,r,h,dy/scale,-tangent/scale,fold,joint,pad

    for i in range(len(rays)):
        rings, colours = [], []
        for j in range(28):
            t = j/27
            x,y,z,r,h,ux,uy,fold,joint,pad = digit(i,t)
            pts, dyes = [], []
            for k in range(16):
                a = order*tau*k/16
                u,v = cos(a),sin(a)
                cord = exp(-(u/.31)**2)*g.ease(v,.32,.91)*g.ease(t,.7,.24)
                p = point(x+r*u*ux,y+r*u*uy,z+v*h+.43*cord)
                edge = .14*cord+.12*joint*g.ease(v,.17,.9)+.21*pad
                pts.append(p)
                dyes.append(pigment(p,.68*v-.23,fold,edge))
            rings.append(pts)
            colours.append(dyes)
        g.flesh(rings,colours,wet)

    # The membrane has two surfaces, a pinched free rim and shallow radial
    # furrows. Keep the tips separate and the roots inside the palm.
    for i in range(len(rays)-1):
        rings, colours = [], []
        for j in range(13):
            f = j/12
            pts, dyes = [], []
            for k in range(24):
                a = order*tau*k/24
                u = .5+.5*cos(a)
                arch = sin(pi*u)
                t = .09+f*(.673-.211*arch)
                left, right = digit(i,t), digit(i+1,t)
                x,y,z = (left[n]+(right[n]-left[n])*u for n in range(3))
                margin = g.ease(f,.74,1.)
                thick = (1.55-.69*f)*(1.-.85*margin)
                ripple = .26*cos(5*pi*u+.37*f+i)*f
                pts.append(point(x,y,z+thick*sin(a)+arch*(ripple-.85+.32*margin)))
                c = g.mix(g.reef,g.umber,.44*arch)
                dyes.append(g.mix(c,g.jade,.17+.31*margin+.24*ripple))
            rings.append(pts)
            colours.append(dyes)
        g.flesh(rings,colours,wet)
