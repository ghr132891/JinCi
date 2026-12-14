"""A south-leaning cypress pair, old rock beds and a lower storey of foliage.

Geometry is in UE centimetres. All colours belong to surface_mesh's vertex palette.
"""
from math import cos, sin, tau
from random import Random

import jinci_art as j

V = j.V
UP = V((0, 0, 1))


def _radial(a):
    return V((cos(a), sin(a), 0))


def _spline(points, radii, steps=4):
    """Sample an irregular taper without corners in its silhouette."""
    p = [V(pt) for pt in points]
    values = []
    widths = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i-1)], p[i], p[i+1], p[min(len(p)-1, i+2)]
        for k in range(steps):
            t = k / steps
            values.append(b + .5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(3*(b-c)+d-a))))
            widths.append(radii[i]*(1-t) + radii[i+1]*t)
    return values+[p[-1]], widths+[radii[-1]]


def _zhou(leaf, bark, r):
    # The prostrate tree faces south from the north side of the hall. The
    # younger upright tree meets its trunk just beyond the low elbow.
    def timber(knots, widths, sides=8, gain=1, ribs=False):
        axis, radii = _spline(knots, widths, 4 if ribs else 2)
        j.tube(axis, radii, j.tint(bark, gain*.82), sides)
        if ribs:
            # Split, corkscrewing fibres are actual buttresses set into the trunk.
            # Carry each ring's frame along the trunk to avoid sudden twists.
            frames = []
            normal = V((1, 0, 0))
            for i, p in enumerate(axis):
                tangent = (axis[min(i+1, len(axis)-1)] - axis[max(0, i-1)]).normalized()
                other = tangent.cross(normal).normalized()
                normal = other.cross(tangent).normalized()
                frames.append((normal, other))
            for k in range(13):
                offset = k*tau/13 + r.uniform(-.05, .05)
                path, thickness = [], []
                for i, (p, rad, (u, v)) in enumerate(zip(axis, radii, frames)):
                    a = offset + .044*i + .115*sin(.54*i + offset)
                    path.append(p+(u*cos(a)+v*sin(a))*(rad*.918))
                    thickness.append(rad*(.155 + .056*sin(.6*i + 4*k)))
                j.tube(path, thickness, j.tint(bark, gain*r.uniform(.63, 1.49)), 6)
        return axis

    trunk = timber([(4670,4350,102),(4640,4290,310),(4530,4060,481),
                    (4580,3720,598),(4640,3410,706),(4590,3140,948),
                    (4460,2970,1210),(4500,2830,1480),(4410,2770,1690)],
                   [162,128,112,95,84,69,52,33,11], 22, 1.06, True)
    support = timber([(4640,3280,118),(4650,3290,361),(4675,3330,572),
                      (4695,3380,698),(4780,3460,956),(4850,3390,1270),
                      (4810,3370,1560)], [84,69,55,46,38,26,9], 16, .86, True)
    for centre, scale in [(V((4670,4350,194)),1),(V((4640,3280,177)),.67)]:
        for k in range(11):
            a = k*tau/11
            d = _radial(a)*scale
            s = _radial(a+tau/4)*scale
            end = centre+d*r.uniform(230,375)+s*r.uniform(-95,95)
            end.z = 139
            half = centre + d*156 + s*r.uniform(-33,36)
            half.z = r.uniform(162,193)
            timber([centre+d*54+UP*84*scale, half, end, end+d*45-UP*13],
                   [65*scale,41*scale,13*scale,1.4],8,r.uniform(.68,1.05))

    for tree, start, n in [(trunk,8,24),(support,11,15)]:
        for i in range(n):
            t = i/n
            p = tree[start+int((len(tree)-start)*t)]
            a = i*2.39996+r.uniform(-.37,.37)
            # Branches above the low elbow fan out horizontally. Keep all
            # limbs north of the eave and east of the upper route's edge.
            d = _radial(a)
            span = r.uniform(275,620)*(1-.42*t)
            end = p+d*span+UP*r.uniform(62,214)
            end.y = max(2470, min(4560,end.y))
            end.x = max(4160, min(5500,end.x))
            knee = p.lerp(end,.4)+_radial(a+tau/4)*r.uniform(-81,85)+UP*r.uniform(-58,92)
            last = p.lerp(end,.78)+UP*r.uniform(-32,28)
            thick = (1-.75*t)*r.uniform(23,41)
            timber([p,knee,last,end],[thick,.72*thick,.39*thick,4],8)
            if i in (0,4,7):  # Weathered bare ends, with broken side twigs.
                j.tube([last,last+_radial(a+1)*52+UP*49,last+_radial(a+.7)*72+UP*79],
                       [9,5,1.8],bark,6)
                continue
            for q in range(5):
                h = (q+1)/5
                root = knee.lerp(last,h*2) if h<.5 else last.lerp(end,h*2-1)
                az = a + (q%2*2-1)*r.uniform(.25,1.3)
                tip = root+_radial(az)*r.uniform(58,152)+UP*r.uniform(27,144)
                j.tube([root,root.lerp(tip,.46)-UP*22,tip], [9,5,1.8],bark,5)
                for m in range(9):
                    leaf(tip if m else root, az+2.4*m, r.uniform(111,223),
                         r.uniform(95,184), r.uniform(-.26,1.16),r.uniform(.52,1.39))
    for i in (20,27,32):
        tip = trunk[i]+V((-39,-42,147))
        for m in range(14):
            leaf(tip if m else trunk[i],2.4*m,r.uniform(147,231),167,
                 r.uniform(.47,1.21),r.uniform(.87,1.43))


def _rock(x, y, z, size, r):
    """Flat-bedded, chipped limestone, with a patchy cap of moss."""
    rings = []
    ratio = r.uniform(.52,.97)
    height = r.uniform(.43,1.16)
    phase = r.random()*tau
    for level, radius, shift in [(-.18,.78,0),(.17,1,.09),(.61,.80,.18),(.78,.47,.11)]:
        for k in range(9):
            angle = k*tau/9+phase+shift
            width = radius*r.uniform(.78,1.11)
            rings.append((x+size*(cos(angle)*width+level*.12),
                          y+size*sin(angle)*ratio*width,
                          z+size*height*(level+r.uniform(-.054,.054)+.09*sin(angle))))
    faces = []
    for i in range(3):
        for k in range(9):
            a = i*9+k
            b = i*9+(k+1)%9
            faces.append((a,b,b+9,a+9))
    faces.append(tuple(range(27,36)))
    start = len(j.cs)
    j.add(rings,faces,j.ash,shade=False)
    for i in range(27):
        j.cs[start+i] = j.tint(j.ash,(.51+.135*(i//9))*r.uniform(.94,1.05))
    j.cs[-1] = j.tint(j.moss,r.uniform(.56,.99))
    for k in range(r.randint(2,6)):
        j.cs[start+18+k] = j.tint(j.moss,r.uniform(.56,1))


def _blade(at, d, side, lift, color):
    mid = at+d*.52+UP*lift
    j.add([at,mid-side,mid+UP*side.length*.3,mid+side,at+d],
          [(0,1,2),(0,2,3),(2,1,4),(3,2,4)],color)


def _fern(p, r, grass):
    scale = r.uniform(.72,1.34)
    for k in range(7):
        d = _radial(k*2.4+r.random()*.2)
        side = UP.cross(d)
        length = r.uniform(27,60)*scale
        height = r.uniform(25,62)*scale
        color = j.tint(grass,r.uniform(.55,1.42))
        def at(t):
            return p+d*length*t**1.25+UP*height*(2*t-1.52*t*t)
        points = [at(i/8) for i in range(9)]
        j.tube(points,[.62-.052*i for i in range(9)],color,3)
        for m in range(1,8):
            root = points[m]
            span = scale*(1-m*.112)*17
            for sign in (-1,1):
                tip = root+side*sign*span+d*(span*.49)+UP*r.uniform(-3,2)
                j.add([root,root.lerp(tip,.4)-d*1.8,tip,root.lerp(tip,.48)+d*2.2],
                      [(0,1,2,3)],color)


def _shrub(foot, scale, bark, grass, r, flower):
    for k in range(12):
        a = k*2.4+.2*r.random()
        d = _radial(a)
        top = foot + d*r.uniform(25,88)*scale + UP*r.uniform(87,161)*scale
        mid = foot.lerp(top,.45)+_radial(a+.84)*r.uniform(4,24)
        j.tube([foot,mid,top],[2.8*scale,1.7*scale,.65*scale],bark,5)
        for l in range(5):
            root = mid.lerp(top, .2*l)
            az = a + (1 if l%2 else -1)*r.uniform(.43,1.63)
            tip = root + (_radial(az)*r.uniform(14,33)+UP*r.uniform(16,35))*scale
            j.tube([root,tip],[.97*scale,.27*scale],bark,3)
            for m in range(6):
                q = _radial(az+2.4*m)
                base = root.lerp(tip,(m+1)/6)
                axis = (q*r.uniform(12,23)+UP*r.uniform(-5,14))*scale
                color = grass if l>=3 and m>=4 else j.leaf
                _blade(base,axis,UP.cross(q)*4.6*scale,3*scale,j.tint(color,r.uniform(.78,1.63)))
            if flower and l>2 and r.random()<.39:
                for m in range(4):
                    q = _radial(az+m*tau/4)
                    _blade(tip, q*4.5+UP*3, UP.cross(q)*2.3, 1, j.ivory)
                j.bead(*tip,1.68,j.ochre,5,1.5)


def _bed(x, y, z, radius, r):
    # Radial slopes bury the perimeter below the courtyard paving.
    verts = [(x,y,z+11)]
    faces = []
    for k in range(17):
        a = tau*k/17
        width = r.uniform(.79,1.07)*radius
        verts.append((x+width*cos(a),y+width*sin(a)*.79,z-1.8))
        faces.append((0,1+k,1+(k+1)%17))
    j.add(verts,faces,j.tint(j.moss,.42))
    for i in range(r.randint(3,6)):
        a = r.random()*tau
        dx,dy = cos(a)*radius,sin(a)*radius*.71
        _rock(x+dx*.71,y+dy*.76,z,r.uniform(23,54),r)


def enrich(plants, leaf, bark, sprig, grass):
    """Extend the dense tree belt while preserving the pond and traversal axes."""
    r = Random(520119)
    j.group('SM_Garden_Zhou')
    _zhou(leaf,bark,r)
    j.group('SM_Garden_Layers')
    # Selected interior planting pockets. The west launch pad needs a clear apron.
    pockets = [(x,y,z) for x,y,z,h in plants
               if 3050 < max(abs(x),abs(y)) < 5750 and abs(y)>2090
               and not (-4000<x<-2360 and -4090<y<-1640)
               and not (abs(x)<1300 and abs(y)<4210)]
    r.shuffle(pockets)
    pockets = [(4670,4320,150),(4640,3280,150),(3620,-2220,150),
               (3350,-2760,150),(-4160,-1650,150),(-3940,1420,150),
               (-3850,2130,150),(3920,3790,150)] + pockets[:39]
    for index,(x,y,z) in enumerate(pockets):
        z = max(150,z)
        size = r.uniform(117,217)
        _bed(x,y,z,size,r)
        p = V((x,y,z+1))
        for i in range(1+(index%3==0)):
            a = r.random()*tau
            site = p+_radial(a)*size*.61
            scale = r.uniform(.51,1.22)
            if i==0:
                _shrub(site,scale,bark,grass,r,index%4==0)
            else:
                # Low cypress-like sprays interleave the deciduous shrubs.
                for n in range(25):
                    leaf(site, a+n*2.4, r.uniform(76,189)*scale, r.uniform(66,126)*scale,
                         r.uniform(.24,1.54),r.uniform(.41,1.27))
        for m in range(2 if index<17 or index%3 else 1):
            _fern(p+_radial(r.random()*tau)*size*r.uniform(.58,.94),r,grass)
