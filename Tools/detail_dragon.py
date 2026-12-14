"""Turned columns and freestanding carved dragons for the eight east bays.

The larger forms use continuous sweeps. The smaller reliefs use separate scales,
twisting tendrils and undercut tufts to keep their shadows at oblique angles.
All dimensions are in courtyard centimetres, all colours use the shared palette.
"""
from math import sin, cos, pi, sqrt
from random import Random

import jinci_art as j
from jinci_art import V, add, tube, tint

_original_pillar = j.pillar
up = V((0, 0, 1))


def _smooth(path, radii, color, sides=6, steps=3):
    """Taper a strand along an interpolating spline, through each carved control."""
    knots = list(map(V, path))
    line, widths = [], []
    for i in range(len(knots)-1):
        a, b = knots[i:i+2]
        ta = .5*(b-knots[max(0, i-1)])
        tb = .5*(knots[min(i+2, len(knots)-1)]-a)
        for k in range(steps):
            t = k/steps
            line.append(a+(b-a)*(t*t*(3-2*t))+(ta*(1-t)-tb*t)*(t*(1-t)))
            widths.append(radii[i]+(radii[i+1]-radii[i])*t)
    tube(line+[knots[-1]], widths+[radii[-1]], color, sides)


def _turned(x, y, bottom, top, r):
    def turn(profile, color, count=32):
        tube([(x, y, z) for z, a in profile], [r*a for z, a in profile], color, count)
    # Plinth, compressed lotus, torus and collar. A gently tapered shaft.
    z = bottom
    turn([(z, 1.54), (z+4, 1.57), (z+20, 1.57), (z+25, 1.48)], j.ash, 12)
    turn([(z+25, 1.41), (z+29, 1.46), (z+34, 1.4), (z+45, 1.21),
          (z+52, 1.08)], j.sand)
    turn([(z+51, 1.11), (z+55, 1.22), (z+60, 1.21), (z+63, 1.13)], j.ivory)
    turn([(z+63, 1.12), (z+74, 1.12), (z+79, 1.04)], j.ink)
    turn([(z+78, 1.04), (z+80, 1.08), (z+83, 1.07), (z+85, 1.0)], j.bronze)
    turn([(z+83, 1), (z+.52*(top-z), .983), (top-72, .919), (top, .90)], j.red, 40)
    turn([(top-66, .95), (top-63, 1.02), (top-45, 1.02), (top-41, .96)], j.blue)
    turn([(top-24, .94), (top-19, 1.045), (top-8, 1.05), (top-6, .98)], j.ochre)


def pillar(x, y, z, Z, r, dragon=False):
    if not dragon:
        return _original_pillar(x, y, z, Z, r, False)
    _turned(x, y, z, Z, r)
    side = -1 if y < 0 else 1
    rank = min(range(4), key=lambda i: abs(abs(y)-(341,805,1280,1770)[i]))
    random = Random(7943+round(y))
    weather = random.uniform(.89, 1.08)
    mid = tint(j.bronze, .93*weather)
    deep = tint(j.wood, 1.16*weather)
    light = tint(j.ochre, .81*weather)
    crest = tint(j.ochre, 1.02*weather)
    tip = tint(j.gold, .83)
    horn = tint(j.bronze, 1.46*weather)
    dark = tint(j.tea, .69)
    jaw = tint(j.wood, 1.64*weather)
    H = Z-240+random.uniform(-14, 12)
    winding = side*(1.91+.071*rank+random.uniform(-.055, .055))*2*pi
    y_tilt = side*(.05+rank*.024)
    root_z = z+112

    # Frame the scales with the true local helix normal rather than a fixed up axis.
    def helix(t):
        angle = pi+y_tilt+(t-1)*winding+.093*sin(3*pi*t)
        R = V((cos(angle), sin(angle), 0))
        radius = 2.8+17.2*sqrt(t)
        ring = r-2+radius*.94+2.1*sin(13*t)+11*t**14
        C = V((x, y, root_z+(H-root_z)*t))+R*ring
        return C, R, radius

    def frame(t):
        center, normal, radius = helix(t)
        direction = (helix(min(1,t+.001))[0]-helix(max(0,t-.001))[0]).normalized()
        S = direction.cross(normal).normalized()
        return center, S.cross(direction), radius, direction, S

    body = [helix(i/112) for i in range(113)]
    tube([C for C, N, R in body], [R for C, N, R in body], deep, 16)
    # Offset rows of overlapping, convex shield scales on the exposed three quarters.
    for i in range(76):
        t = .036+.943*i/76
        C, N, radius, F, S = frame(t)
        span = (helix(t+.006)[0]-helix(t-.006)[0]).length
        for k in range(-5, 6):
            angle = .425*(k+(.5 if i%2 else 0))
            n = N*cos(angle)+S*sin(angle)
            lateral = F.cross(n)
            base = C+n*(radius*.986)
            pts = [base+F*(span*f)+lateral*(radius*a)+n*(radius*h)
                   for f,a,h in ((.6,0,-.075),(.27,.248,-.055),(-.3,.253,-.02),
                                 (-.62,.152,.024),(-.86,0,.04),(-.62,-.152,.024),
                                 (-.3,-.253,-.02),(.27,-.248,-.055),(-.19,0,.179))]
            shade = (1-.043*abs(k))*random.uniform(.88,1.23)
            add(pts, [(8,m,(m+1)%8) for m in range(8)], tint(mid, shade), False)

    # Tail fans and the narrow comb picked out in worn ochre.
    C,N,R,F,S = frame(.045)
    for k in (-2,-1,0,1,2):
        _smooth([C,C-F*19+S*(k*3)+N*6,C-F*36+S*(k*7)+N*14,
                 C-F*48+S*(k*9)+N*(8+4*cos(k))], [2.6,4.4,2.6,.33], mid if k%2 else light, 5, 2)
    for i in range(35):
        t = .14+.837*i/35
        C,N,R,F,S = frame(t)
        length = R*random.uniform(.61,.97)
        root = C+N*R*.94
        _smooth([root+F*4,root+N*(length*.52)-F*2,root+N*length-F*12],
                [R*.32,R*.195,.32],light, 5, 2)

    # Paired elbows, tendons, knuckles, curled toes and terminal claw hooks.
    for k,t in enumerate((.282,.437,.719,.882)):
        C,N,R,F,S = frame(t+random.uniform(-.018,.018))
        S *= 1 if k%2 else -1
        fore = 1 if k>1 else -1
        elbow = C+S*(R+8)+N*23-F*(15*fore)
        wrist = C+S*(R+29)+N*8+F*(10*fore)
        palm = wrist+S*6+F*(9*fore)
        _smooth([C, C+S*12+N*8, elbow, wrist, palm], [10,9,7.6,5.2,8.1], mid, 8)
        _smooth([C+N*9,elbow+N*6,wrist+N*5,palm+N*7], [1.1,2.6,1.75,.48], light, 5)
        for f in range(4):
            spread = (f-1.5)*.57
            v = (S*cos(spread)+F*sin(spread)).normalized()
            knuckle = palm+v*12+N*(7+f%2)
            pad = palm+v*(18+f%2)+N*3
            _smooth([palm,knuckle,pad],[4.4,3.7,2.3],horn,6,2)
            _smooth([pad,pad+v*4-N*6,pad+v-N*12],[2.6,1.58,.29],tip,5,2)

    # Model the head as a set of lofts. Local X points through the nose.
    origin = body[-1][0]
    yaw = pi+side*(.28+.104*rank+random.uniform(-.11,.08))
    pitch = random.uniform(.02,.14)
    fwd = V((cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)))
    across = V((-sin(yaw),cos(yaw),0))
    vertical = fwd.cross(across)
    def p(f,a,h):
        return origin+fwd*f+across*a+vertical*h
    def strand(path,radii,color,n=6,res=3):
        _smooth([p(*a) for a in path],radii,color,n,res)
    def loft(sections,color,count=14):
        verts = [p(f,a+w*cos(k*2*pi/count),h+d*sin(k*2*pi/count))
                 for f,a,h,w,d in sections for k in range(count)]
        end = len(verts)-count
        faces = [tuple(reversed(range(count))),tuple(range(end,end+count))]
        for i in range(0,end,count):
            for k in range(count):
                a = i+k
                b = i+(k+1)%count
                faces.append((a,b,b+count,a+count))
        add(verts,faces,color,False)

    # Skull and long cheekbones. The mouth is open between the two carved lips.
    loft([(-28,0,0,8,14),(-19,0,3,23,25),(-5,0,4,31,30),
          (9,0,4,32,29),(21,0,1,26,22),(34,0,-3,19,15),
          (45,0,-3,17,12),(55,0,0,19,13),(63,0,2,17,11),(68,0,1,10,7)], mid,20)
    loft([(-1,0,-8,21,9),(16,0,-18,23,11),(38,0,-27,17,7),
          (54,0,-29,14,6),(62,0,-27,11,5),(65,0,-25,6,4)], jaw,16)
    loft([(12,0,-13,18,11),(26,0,-17,17,9),(41,0,-22,13,3)], dark)
    loft([(26,0,-21,13,4),(46,0,-24,12,4),(58,0,-23,7,3),(61,0,-21,3,2)], j.red)
    for i in range(4):
        strand([(7+i*9,-11,20-i*2.4),(12+i*9,0,24-i*2.6),(7+i*9,11,20-i*2.4)],
               [1.4,4.1,1.4],horn,7)
    for s in (-1,1):
        def sweep(path,radii,color,n=6,res=3):
            strand([(f,s*a,h) for f,a,h in path],radii,color,n,res)
        def lobe(path,color,n=12):
            loft([(f,s*a,h,w,d) for f,a,h,w,d in path],color,n)
        # Backward-branching antlers on inner pairs, hornless outer pair.
        if rank<3:
            reach = 75-10*rank+random.uniform(-4,4)
            sweep([(-5,15,18),(2,21,39),(-5,27,53),(-22,34,reach-7),
                   (-25,43,reach+5),(-19,46,reach+15)], [8.6,7.1,5,4,2,.24],horn,8)
            sweep([(-8,28,54),(-5,39,reach-11),(7,43,reach-5),(11,45,reach+5)],
                  [4.3,3.1,2,.24],light,7)
            if rank==0:
                sweep([(-21,36,reach-8),(-30,49,reach-6),(-39,56,reach+2)],
                      [3.7,2.6,.21],light)
        sweep([(-15,19,11),(-17,36,19),(-22,49,27),(-23,57,42)],
              [8,8,5,.64],mid,8)
        sweep([(-8,22,13),(-11,35,17),(-17,49,26),(-23,57,42)],
              [2,4,2,.54],deep)
        # Dark almond rims with a recessed pupil under the raised brow.
        lobe([(9,22,14,6,10),(17,24,13,9,10),(24,23,12,7,8),(29,19,11,3,4)], dark)
        lobe([(15,24,12,4,5),(20,26,13,7,6.5),(25,24,12,6,5),(29,21,11,2,2)], light)
        lobe([(20,28,12,2,3),(25,27,13,4.1,4.6),(28,25,13,3,3.7),(29,24,13,1,1)], j.ink)
        sweep([(32,10,10),(25,16,17),(17,24,23),(8,31,26),(-9,39,23),(-13,46,31)],
              [2.6,6,7.1,5,3.3,.24],light,8)
        sweep([(31,14,7),(22,24,6),(13,30,8),(4,37,13)], [1.3,3,2.4,.3],horn)
        # Sculpted nostrils, lips and tusks.
        lobe([(48,11,2,6,6),(56,15,5,8,8),(62,16,6,7,7),(67,15,5,5,5)],horn)
        lobe([(63,17,6,4,4),(66,17,7,4,4.5),(68,16,7,3,3)],dark,10)
        sweep([(8,28,1),(22,25,-5),(34,19,-11),(50,16,-11),(62,14,-9),(68,3,-7)],
              [2,5,4.6,4.2,4,2.8],light)
        sweep([(11,25,-6),(24,21,-19),(42,16,-26),(55,14,-26),(64,7,-24)],
              [3.5,4,3.3,3.3,2],horn)
        for i in range(5):
            f = 31+6*i
            length = 12 if i==4 else 5+i%2
            a = 17-i*.94
            sweep([(f,a,-11),(f+1,a,-14),(f-2,a-.8,-12-length)],
                  [3 if i==4 else 2.2,1.8,.22],tip,6,2)
        sweep([(48,14,-26),(52,17,-21),(51,18,-14)],[3.6,2.4,.26],tip)
        # Main moustache, flowing temple locks, jaw fringe and pointed beard.
        curl = random.uniform(0,13)
        sweep([(52,12,0),(53,28,-3),(61,47,-19),(63,68,-18),
               (54,83,2),(50,79,16+curl),(58,68,22+curl),(67,67,13+curl)],
              [5,4.6,3.1,2.8,2.1,1.7,1.15,.25],light,7)
        for i in range(8):
            h = 20-i*6
            extent = random.uniform(51,68)
            sweep([(9,21,h),(6,36,h-3),(-6,45,h-9),(-14,extent,h-3),
                   (-10,extent+9,h+8-i*2)], [4,6,4.3,2.4,.34],mid if i%2 else horn,6)
        for i in range(4):
            sweep([(24-i*5,18+i*2,-14),(24-i*5,24+i*3,-28),
                   (18-i*4,24+i*4,-43),(8-i*5,31+i*4,-51-i*3)],
                  [4.1,5.3,3,.36],horn if i%2 else mid)
        for i in range(4):
            a = 2+i*3
            sweep([(54,a,-28),(57-i*2,a+3,-40),(49-i*4,a+2,-53),
                   (46-i*5,a+9,-68+i*3),(52-i*5,a+11,-76+i*4)],
                  [3.2,4.1,3.2,1.8,.25],light if i%2 else mid,5)
