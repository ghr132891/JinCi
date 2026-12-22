"""Staggered branch tips on the ridge behind the hall."""
from math import cos, sin
from random import Random

from mathutils import Vector as V
import grove_source as g


def spray(mesh, face, distant, upper, terrace=False):
    start = g.starts[face]
    ids = g.loops[start:start+8]
    a, b, c, d = (V(g.points[ids[i]]) for i in (0,3,5,6))
    root = (b+d)*.5
    axis = (a+c)*.5-root
    span = min((d-b).length, axis.length*1.24)
    f = axis.normalized()
    w = (d-b).normalized()
    n = f.cross(w).normalized()
    if n.z < 0:
        n.negate()
    w = n.cross(f)
    rand = Random(75379+int(face)).uniform
    base = V(g.colors[start,:3])
    tint = V((rand(.88,1.06),rand(.93,1.07),rand(.95,1.16)))
    rgb = V([s*t for s,t in zip(base,tint)])
    roll_offset = 0.
    if terrace:
        # Coherent shadow pockets within a bough, with a few yellow-green
        # outer shoots. Keep the parent joint and wind weights fixed.
        turn = Random(8039+int(face)).uniform
        light = .5+.5*cos(.006*root.x-.011*root.y+.009*root.z)
        value = (.46+.32*light)*turn(.90,1.08)
        rgb = V((rgb.x*value*(.61+.23*light), rgb.y*value,
                 rgb.z*value*(1.59-.27*light)))
        span *= turn(.67,.87)
        roll_offset = turn(-.64,.64)
    verts, uv, colors, faces = [], [], [], []

    def point(pos, st, gain, weight):
        verts.append(pos)
        uv.append(st)
        colors.append((*(rgb*gain),weight))
        return len(verts)-1

    def fold(origin, weight, chord, width, lateral, roll, gain, short=False):
        along = chord.normalized()
        up = along.cross(lateral).normalized()
        side = up.cross(along)
        assert side.length > .999
        first = point(origin, (.5,.014), .67*gain, weight)
        ribs = []
        bend = rand(.054,.15)*chord.length
        curl = rand(-.19,.19)*width
        drop = rand(.135,.231)*width
        if terrace:
            drop *= 1.32
            curl *= 1.27
            bend *= 1.19
        rows = ((.44,.49),) if distant or short else ((.34,.46),(.67,.40))
        for t, half in rows:
            center = origin+chord*t+up*(bend*sin(t*3.14159))+side*(curl*t*t)
            arm = side*cos(t*roll)+up*sin(t*roll)
            row = []
            for sign in (-1,0,1):
                pos = center+arm*(sign*width*half)-up*(abs(sign)*drop)
                row.append(point(pos, (.5+sign*half if sign else .5-.04*t,t),
                                 gain*(.68+.46*t+.053*sign), weight+(1.-weight)*t*t))
            if ribs:
                lo, mid, hi = ribs[-1]
                faces.extend([(lo,mid,row[1],row[0]),(mid,hi,row[2],row[1])])
            else:
                faces.extend([(first,row[1],row[0]),(first,row[2],row[1])])
            ribs.append(row)
        tip = point(origin+chord+side*curl,(.46,.99),1.14*gain,1.)
        lo, mid, hi = ribs[-1]
        faces.extend([(lo,mid,tip),(mid,hi,tip)])
        volume = abs((verts[lo]-origin).dot((verts[hi]-origin).cross(verts[tip]-origin)))
        assert volume > 1.e-5, face
        return [row[1] for row in ribs]

    # Match the original wooden fork. All side shoots start exactly on the
    # bent spine and inherit the movement weight at that point.
    joints = fold(root,0.,axis,span*rand(.47,.64),w,rand(-.77,.77)+roll_offset,1.)
    handed = 1 if rand(-1,1)>0 else -1
    sparse = distant and not upper
    for i in range(1 if sparse else 2):
        sign = handed if not i else -handed
        anchor = joints[min(i,len(joints)-1)]
        branch = (f*rand(.46,.92)+w*(sign*rand(.46,.95))+n*rand(-.51,.61)).normalized()
        if terrace:
            branch = (branch+n*sign*turn(.18,.53)).normalized()
        length = axis.length*(rand(.61,.84) if not i or distant else rand(.42,.63))
        lateral = (w*.61+n*sign*rand(.45,.98)).normalized()
        width = min(length*.93,span*rand(.35,.49))
        buds = fold(verts[anchor],colors[anchor][3],branch*length,
                    width,lateral,sign*rand(.18,.85),rand(.87,1.13),short=i==1)
        if not distant and i == 0:
            bud = buds[0]
            offset = (branch*.4+f*.54-sign*.55*w+n*rand(.07,.58)).normalized()
            fold(verts[bud],colors[bud][3],offset*(length*rand(.43,.68)),
                 width*.71,n+sign*w*.33,rand(-.69,.69),1.08,short=True)

    assert sum(len(poly)-2 for poly in faces) == (8 if sparse else 12 if distant else 24)
    mesh.add(verts,faces,uv,colors)
