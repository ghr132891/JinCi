"""Profiles for the JinCi structural pass, in cm. The underlying gameplay grid is retained."""
from math import cos, sin, pi
import jinci_art as j

_base_roof = j.roof


def _loft(rings, color, reverse=False):
    """Closed sweep through matching convex sections, in perimeter order."""
    n = len(rings[0])
    end = n * (len(rings) - 1)
    faces = [tuple(reversed(range(n))), tuple(range(end, end + n))]
    for start in range(0, end, n):
        for i in range(n):
            q, r = start + i, start + (i+1) % n
            faces.append((q, r, r+n, q+n))
    if reverse:
        faces = [face[::-1] for face in faces]
    j.add([v for ring in rings for v in ring], faces, color)


def bracket(x, y, z, s=1, side=-1, swap=False):
    """Column sets and lighter intercolumn sets with Song-style projecting arms."""
    def p(a, b, h):
        return (x + s*(b if swap else a*side), y + s*(a*side if swap else b), z + s*h)

    def block(a, b, h, length, width, height, color):
        j.box(*p(a, b, h), s*(width if swap else length), s*(length if swap else width), s*height, color)

    flip = (side < 0) != swap
    small = s < .65 or z < 0
    upper = 1540 <= z <= 1555 and x > 2000
    between = (s == .83 or (upper and s == .70))
    steps = 3 if upper else 2
    # Actual feet of the lower and upper eave purlins differ in elevation.
    head = 144 if upper else 135
    if z < 0:
        head = 117
    interval = (head - 28)/steps
    arm = (160 if upper else 137)/steps
    quad = [(-1, -1), (1, -1), (1, 1), (-1, 1)]

    def dou(a, b, base, width, height, color):
        # Bearing foot, sloping shoulder and squared cap.
        sections = [(0, .31), (.58, .5), (1, .5)]
        if not small:
            sections.insert(1, (.15, .31))
        _loft([[p(a+u*width*r, b+v*width*r, base+height*t) for u, v in quad]
               for t, r in sections], color, flip)
        if not small:
            block(a, b, base+height*.6, width+1, width+1, 2.2, j.tea)

    def transverse(a, base, half, color, thickness):
        # Hollowed bow profile. Build the whole arm as a single sweep through
        # the upward-stepping ends rather than intersecting inclined boxes.
        points = [(-1, 16), (-.84, 16), (-.65, 8), (-.32, 0),
                  (.32, 0), (.65, 8), (.84, 16), (1, 16)]
        if small:
            points = [points[i] for i in (0, 3, 4, 7)]
        _loft([[p(a+u*thickness*.5, half*t, base+h+v*9) for u, v in quad]
               for t, h in points], color, not flip)
        if not small:
            for k in (-1, 1):
                block(a, half*k, base+16, thickness+1, 3.2, 15.4, j.wood)
                block(a, half*k, base+23, thickness+1.1, 3.5, 2.5, j.ochre)

    dou(0, 0, -14, 72, 35, j.wood)
    block(0, 0, 18, 74, 74, 4, j.red)
    for i in range(steps):
        a, base = arm*i, 24+interval*i
        half = 68 + 11*i
        transverse(a, base, half, j.blue if i % 2 == 0 else j.red, 29)
        # Stacked pads at the tips of the transverse arms pick up a straight tie.
        for k in [-1, 1]:
            dou(a, k*(half-12), base+24, 28, 15, j.red)
        block(a, 0, base+42, 26, 2*half+13, 10, j.wood)
        # Flat-ended false ang at lower column heads. The intercolumn and upper
        # sets mix horizontal reaches with a sloping, split-bamboo-shaped tip.
        is_ang = (i == steps-1 or (upper and between and i == 1)
                  or (not upper and not between))
        inclined = is_ang and (between or upper)
        drop = 13 if inclined else 3
        tip = arm + (33 if is_ang else 12)
        sections = [(-40, drop, 14, 11), (arm-9, 0, 14, 11)]
        if inclined:
            sections.extend([(tip-13, -drop*.7, 12, 9), (tip, -drop-5, 7, 2.5)])
        elif is_ang:
            sections.extend([(tip-15, 0, 15, 10), (tip-5, 4, 14, 8), (tip, 9, 13, 4)])
        else:
            sections.extend([(tip-10, 5, 14, 9), (tip, 8, 14, 7)])
        _loft([[p(a+t, u*w, base+v*h+dz+6) for u, v in quad]
               for t, dz, w, h in sections], j.rust if i == 0 else j.wood, flip)
        _, dz, w, h = sections[-1]
        block(a+tip+.9, 0, base+dz+6, 2, 2*w, 2*h, j.ochre if is_ang else j.blue)
        dou(a+arm, 0, base+14, 35, max(10, interval-14), j.tea if i == 0 else j.red)
    transverse(arm*steps, head-5, 102, j.blue, 32)
    block(arm*steps, 0, head+23, 35, 213, 11, j.red)
    if not small:
        block(arm*steps, 0, head+29, 38, 216, 3, j.ochre)
        for k in (-1, 1):
            dou(arm*steps, k*84, head+16, 27, 10, j.wood)


def _eave_end(at, offset, r, side, detailed):
    """Raised ceramic outer rim with dished centre, and pendant drip tile."""
    n = 10 if detailed else 7
    rings = [(-11.0, 1.0), (-14.65, 1.0), (-14.65, .74), (-13.25, .59)]
    # The plane normal is outward at decreasing u, so the front face and the
    # exterior band need opposite winding on alternating roof slopes.
    rev = side in (1, 2)
    _loft([[at(offset+r*radius*cos(i*2*pi/n), u, 1+r*radius*sin(i*2*pi/n))
            for i in range(n)] for u, radius in rings], j.jade, rev)
    if detailed:
        flower = [at(offset, -14.25, 1)]
        for i in range(10):
            t = 2*pi*i/10
            radius = r*(.30 if i % 2 else .63)
            flower.append(at(offset+radius*sin(t), -13.59, 1+radius*cos(t)))
        faces = [(0, i+1, (i+1)%10+1) for i in range(10)]
        j.add(flower, [f if rev else f[::-1] for f in faces], j.green)


def roof(x, y, z, d, w, rise, stop, cap=True, pitch=24):
    """Retain the existing tiled fields, with continuous soffit and ridge detailing."""
    # The old gable-edge sweep could receive only the hip endpoint.
    # A full independent gable sweep below supersedes that single-point stub.
    tube = j.tube
    def edge_tube(points, *args, **kwargs):
        if len(points) > 1:
            tube(points, *args, **kwargs)
    try:
        j.tube = edge_tube
        _base_roof(x, y, z, d, w, rise, stop, cap, pitch, hip_crest if d >= 1000 else None)
    finally:
        j.tube = tube
    detailed = d >= 1000
    for side in range(4):
        along = side % 2 == 0
        sign = 1 if side < 2 else -1
        across, depth = (w, d) if along else (d, w)
        span = d if along and cap else stop

        def at(v, u, h=0):
            t = u / (d if cap else stop)
            foot = min(d, w)
            lift = foot*.089 * max(0, 1-(across-abs(v))/(foot*.42))**2.35
            level = z+rise*(.55*t+.45*t*t)+lift*(1-u/span)
            a = sign*(depth-u)
            return (x+a if along else x+v, y+v if along else y+a, level+h)

        count = int((across-8)/pitch)
        for k in range(-count, count+1):
            v = k*pitch
            _eave_end(at, v, pitch*.336, side, detailed)
            if k != count:
                mid = v + pitch/2
                outline = [(-.48, 1), (.48, 1), (.36, -6), (0, -12), (-.36, -6)]
                _loft([[at(mid+pitch*a, u, h) for a, h in outline]
                       for u in (-4, -12.4)], j.green, side in (0, 3))
            if k % 2:
                continue
            # Rounded common rafters continue past the short flying rafters
            # and spread out in plan as they approach the wing corners.
            end = min(350 if detailed else 231, span*.9)
            tip = min(55, end*.3)
            inward = min(end-2, max(0, abs(v)-across+end+5))
            root = v-inward*(1 if v>0 else -1)
            outer = at(v-(v-root)*tip/end, tip, -54)
            inner = at(root, end, -51)
            j.tube([outer, inner], [9, 11], j.wood, 8 if detailed else 6)
            if detailed:
                j.tube([at(v-(v-root)*(tip-5)/end, tip-5, -54), outer],
                       8.4, j.sand, 8)

        # Continuous purlins and painted fascia below the thin tiled edge.
        reach = 222 if not cap else (211 if d > 1200 else 110)
        for u, delta, width, height, color in [
            (31, -42, 18, 17, j.tea), (32, -53, 21, 5, j.ochre),
            (reach, -74, 43, 35, j.wood), (reach, -97, 36, 16, j.red),
            (reach, -106, 37, 4, j.ochre)
        ]:
            n = 28 if detailed else 16
            line = [at((across-u)*(2*k/n-1), u, delta) for k in range(n+1)]
            for a, b in zip(line, line[1:]):
                j.beam(a, b, width, height, color)
        if not along:
            continue
        for k in (-1, 1):
            # Swept diagonal corner beam and raised ceramic hip cover.
            run = min(372, stop)
            for i in range(7):
                u, v = run*i/7, run*(i+1)/7
                j.beam(at(k*(w-u), u, -64), at(k*(w-v), v, -64), 32, 38, j.wood)
            hip = [at(k*(w-u), u, 17) for u in [stop*i/14 for i in range(15)]]
            j.tube(hip, 16, j.jade, 10)
            for i in range(1, 10):
                u = i*stop/10
                j.tube([at(k*(w-u+2), u-2, 18), at(k*(w-u-2), u+2, 18)],
                       17, j.green, 10)
            X, Y, Z = at(k*w, 0, -35)
            # Bronze wind bells: turned lip, shoulder and clapper.
            for a, b, ra, rb in [(44, 50, 7, 10), (70, 74, 17, 19), (74, 77, 19, 18)]:
                j.col(X, Y, Z-b, Z-a, [rb, ra], j.bronze, 16)
            j.col(X, Y, Z-110, Z-84, [1.6, 2.3], j.tea, 6)

    if not cap:
        return
    for end in (y-w+stop, y+w-stop):
        for sx in (-1, 1):
            def slope(i):
                u = stop+(d-stop)*i/12
                t = u/d
                return (x+sx*(d-u), end, z+rise*(.55*t+.45*t*t)+15)
            j.tube([slope(i) for i in range(13)], 23, j.jade, 12)
            for i in range(1, 12):
                j.tube([slope(i-.065), slope(i+.065)], 25, j.green, 10)
    # Pair of curled fins beside the existing central tips.
    scale = min(1, d/900)
    for k in (-1, 1):
        end = y+k*(w-stop)
        for sx in (-1, 1):
            for i in range(5):
                curve = [(x+sx*a*scale, end+k*b*scale, z+rise+h*scale) for a,b,h in
                         [(28,-56+i*12,44+i*12),(44,-13+i*9,68+i*18),
                          (33,12+i*8,95+i*15),(16,23+i*6,109+i*15)]]
                j.tube(curve, [10*scale, 8*scale, 5*scale, 2*scale], j.green, 8)

def hip_crest(x,y,z,sx,sy,order):
    """Hand-shaped glazed crouching beasts in the slots of the original hip ornaments."""
    f=j.V((sx,sy,0)).normalized()
    cross=j.V((-f.y,f.x,0))
    up=j.V((0,0,1))
    foot=j.V((x,y,z-22))
    scale=[1.18,.95,1.05,.91][order]
    def pt(a,b,h):return foot+(f*a+cross*b+up*h)*scale
    def bead(a,b,h,r,c,k=1):
        j.bead(*pt(a,b,h),r*scale,c,10,k)
    def strip(path,rs,c,sides=7):
        j.tube([pt(*q) for q in path],[v*scale for v in rs],c,sides)
    strip([(-15,0,7),(0,0,7),(14,0,7)],[7,10,7],j.jade)
    strip([(-9,0,14),(-6,0,19),(2,0,22),(7,0,35),(7,0,39)],[7,11,10,7,7],j.jade,10)
    bead(8,0,39,9.2,j.green)
    strip([(9,0,41),(16,0,39),(20,0,40)],[7,6,3.5],j.jade)
    strip([(-10,0,17),(-18,0,22),(-19,0,33),(-15,0,40),(-10,0,39),(-9,0,34)],[6,4.5,3.6,3.4,3,1.5],j.green)
    for side in (-1,1):
        strip([(-3,side*5,21),(5,side*7,18),(8,side*7,12),(13,side*7,12)],[4,3,2.4,2.7],j.green)
        strip([(8,side*5,41),(4,side*8,49),(-1-order,side*11,52+order*2)],[4.1,2.6,.59],j.ochre)
        bead(12,side*7,41,2.44,j.ochre)
        bead(13,side*8.4,41,1.32,j.ink)
        for k in range(3):
            strip([(3,side*6,28-k*3),(-6,side*10,30-k*3),(-12,side*8,36-k*4)],[3,2.6,.66],j.green)
    strip([(1,0,39),(-5,0,45),(-10,0,50),(-11,0,54)],[3,3.2,2,.66],j.green)
