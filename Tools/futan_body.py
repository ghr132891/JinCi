"""Futan: prone lower jaw, saddle under the casting, open axillae.

The three water-level studies show a long slope from the heavy nape,
outspread arms and a dark, low chin. The paired sensory folds and fine
lateral gland rows are our interpretation. Bind coordinates are in cm.
"""
from math import sin, cos, exp, pi, tau
from random import Random
from mathutils import Vector
import chenyuan_body


def folds(x, t, sy):
    # Smaller folds ride the taut scapular surface, and bunch up behind it.
    load = exp(-((x-77.)/40.)**2 - ((t-.32)/.48)**2)
    phase = x*.16 - t*7.8 + sy*3.61 + .3*cos(x*.17)
    return .56*chenyuan_body.folds(x,t,sy) + load*(.37-1.47*(.5+.5*cos(phase))**6)


def profile(g, part, index, x, y, z):
    x, y, z = chenyuan_body.profile(g,part,index,x,y,z)
    if part == 'NewtTail':
        return x,y,z
    if part == 'NewtDetail':
        if any(a<=index<b for a,b in g.rig.limbs.values()):
            return x,y,z
        if index >= g.rig.bronze_start:
            # Seat the casting and its roots deeper over the new saddle.
            # Taper the change to zero BELOW the circular lip and seal.
            z -= (12.+6.*g.ease(x,0.,66.))*g.ease(z,154.,107.)*g.ease(z,19.,69.)
            return x,y,z

    # Gather the skin above the bent elbow; press the dorsum down at the
    # withers, not the floor, in order to keep the soles stationary.
    saddle = g.ease(x,-134.,-32.)*g.ease(x,167.,70.)
    shoulder = exp(-((x-79.)/44.)**2)
    y *= 1.-(.069*saddle+.093*shoulder)*g.ease(abs(y),30.,61.)*g.ease(z,13.,52.)
    z -= (12.6*saddle+11.7*shoulder)*g.ease(z,21.,92.)
    # Both halves of the face share a low plane. The chin tapers back to
    # its original underside so the mouth can still open on the dry floor.
    muzzle = g.ease(x,104.,188.)
    y *= 1.+.123*muzzle*g.ease(x,246.,227.)
    z -= muzzle*5.35*g.ease(z,6.,28.)
    z -= 3.9*exp(-((x-123.)/32.)**2)*g.ease(z,37.,92.)
    return x,y,z


def shoals(g):
    """Pleats stream back from the angle of the jaw, opening at the elbow."""
    rng = Random(49518)
    pearl, tar, jade = map(g.colour, ('73604C','14151B','474638'))
    for side in (-1,1):
        def site(q, a, lift):
            p = Vector(g.position(g.curve(g.trunk,q),a if side>0 else pi-a))
            return p + Vector((.0, side*cos(a), sin(a)))*lift

        # The front two pleats follow the high shoulder and fade above the
        # orbit. Lower folds stop behind the arm; leave the armpit open.
        for i,(back,front,rear,head,sag,spread,depth) in enumerate((
                (3.14,6.38,-.19,-.25,.12,.084,2.7),
                (3.65,7.14,.06,-.10,.22,.142,4.7),
                (4.08,8.93,.36,.23,.29,.117,4.1),
                (5.44,10.96,.52,.26,.166,.103,3.1),
                (6.38,12.61,.8,.21,.104,.162,3.8),
                (8.01,13.27,.96,.41,.127,.095,2.91),
                (9.17,13.43,1.14,.72,.084,.069,1.87))):
            rows, tints = [],[]
            phase = rng.uniform(0.,tau)
            for j in range(55):
                u = j/54.
                q = back + u*(front-back) + .128*sin(phase)
                mid = rear+(head-rear)*u-sag*sin(pi*u)**1.47
                mid += .034*sin(2.26*q+side)+.021*sin(q*4.1+phase)
                scale = (.042+.958*sin(pi*u)**.59)*(.97+.12*sin(5.17*q+phase))
                row, tint = [],[]
                for k in range(12):
                    a = tau*k/12
                    v = mid+spread*scale*(cos(a)-.49*sin(a))
                    ripple = .1*sin(7.*q+v*23.+phase)
                    p = site(q,v,depth*scale*(.48+.88*sin(a)+ripple)-1.13)
                    c = g.mix(g.skin(p,sin(v)),tar,.62*g.ease(cos(a),.06,-.88))
                    row.append(p)
                    tint.append(g.mix(c,jade,.24*g.ease(sin(a),.59,1.)))
                if side>0:
                    row.reverse()
                    tint.reverse()
                rows.append(row)
                tints.append(tint)
            g.flesh(rows,tints)
        # A short, interrupted line of sensory bumps. Sit each broad base
        # in the skin. The tiny ochre crests follow the bend of the flank.
        for j in range(41):
            q = 4.+j*.227+rng.uniform(-.078,.078)
            a = .15+.43*g.ease(q,6.,10.)-.31*g.ease(q,10.,14.)
            a += .038*sin(4.*q+side)+rng.uniform(-.041,.041)
            if rng.random()<.24:
                continue
            h = rng.uniform(.51,1.43)
            p = site(q,a,-.13*h)
            tone = g.mix(g.skin(p,sin(a)),pearl,rng.uniform(.11,.49))
            g.oval(p,(.0,side*cos(a),sin(a)),(1.54*h,h,h*.63),tone,g.wet,8,5)
