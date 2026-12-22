"""Flat, scale-bearing sprays for the two cypresses at the north eave.

Input is the tip of each woody fork, its outward azimuth in radians, and
a size multiplier. Dimensions are in court centimetres. Spray is two-sided.
"""
from math import cos, sin
from random import Random
from mathutils import Vector
import pilgrim_shapes as geo

UP = Vector((0, 0, 1))
uv={}


def _direction(az, pitch):
    return Vector((cos(az)*cos(pitch), sin(az)*cos(pitch), sin(pitch)))


def _spray(r, p, az, pitch, length, shade, sun, shape=None):
    # Erect sprays on the upper side of the bough alternate with low, wide
    # sprays. Actual gaps in their contour carry through to the cast shadow.
    axis = _direction(az, pitch)
    flat = Vector((-sin(az), cos(az), 0))
    roll = r.uniform(-1.46, 1.46)
    wing = flat*cos(roll) + axis.cross(flat)*sin(roll)
    face = axis.cross(wing)
    fan = r.uniform(.68, 1.14)
    bend = UP*r.uniform(.065, .23) + wing*r.uniform(-.16, .16)
    if shape is not None:
        return shape(p,axis,wing,face,length,fan,bend,shade,sun)
    # A bent, folded surface carries one scale-bearing twig. The alpha mask
    # only cuts out the finest divisions. Give each spray a continuous UV
    # so that the stem in T_Spray follows the bend instead of crossing it.
    points, colors, faces, coords = [], {}, [], []
    for row,t in enumerate((0.,.46,1.)):
        for col,s in enumerate((-.5,0.,.5)):
            w=s*fan*(.82+.18*sin(3.14*t))
            v=p+length*(axis*t + wing*w + bend*(t*t)+face*(.11*abs(s)+.055*t*t))
            a=min(1., t*.86+abs(s)*.58)
            gain=(.68+.42*t)*(.91 if col==1 else 1.)
            colors[tuple(v)]=tuple((d+(light-d)*a)*gain for d,light in zip(shade,sun))
            coords.append((s+.5,t))
            if row and col:
                i=len(points)
                faces.append((i-4,i-1,i,i-3))
                uv[len(geo.faces)+len(faces)-1]=[coords[j] for j in faces[-1]]
            points.append(v)
    geo.add(points,faces,lambda i:lambda x,y,z:colors[x,y,z],'Spray')


def build(g, tips, shape=None):
    uv.clear()
    r = Random(293153)
    for p, az, scale in tips:
        # Unequal lengths and changing pitch open windows through the crown.
        # A favoured outward direction breaks up any radial rosette pattern.
        shoots = r.randint(5, 7)
        height = min(1., max(0., (p.z-510)/1170))
        wash = r.uniform(.85, 1.25) * (1.12+.23*height)
        old = geo.colour(r.choice(('314C3B','395742','375945','425C3F')))
        new = geo.colour(r.choice(('899A4D','93A964','739761','849B61','92A753')))
        for i in range(shoots):
            a = az + i*2.39996323 + r.uniform(-.26,.26)
            lift = r.uniform(.03,.43) if i%2 else r.uniform(.48,1.22)
            forward = _direction(a, lift)
            drift = Vector((-sin(a), cos(a), 0))*r.uniform(-.15,.15)
            length = r.uniform(69, 107)*scale*(.91+.14*cos(a-az))
            knee = p + (forward*.51 + drift - UP*r.uniform(.055,.15))*length
            end = p + forward*length
            g.tube((p, knee, end), tuple(w*scale for w in (2.1,1.15,.39)),
                   r.choice(('645139','644731','705139')), 'Twig', 3)
            gain = wash*(.78+.28*lift)*r.uniform(.91,1.17)
            count = r.randint(5, 6)
            side = r.choice((-1,1))
            for j in range(count):
                leader = j==count-1
                t = 1. if leader else (j+r.uniform(.72,1.22))/count
                # Attach at the exact arc of the bent, tapering twig.
                root = p.lerp(knee,2*t) if t<.5 else knee.lerp(end,2*t-1)
                yaw = a + side*r.uniform(.65,1.44) if not leader else a + r.uniform(-.21,.21)
                pitch = min(1.5, lift*.52+r.uniform(-.15,1.04))
                span = r.uniform(65,109)*scale*(1 if leader else 1.09-.19*t)
                light = gain*(.78+.29*t)
                _spray(r,root,yaw,pitch,span,geo.value(old,light),geo.value(new,light),shape)
                side = -side
