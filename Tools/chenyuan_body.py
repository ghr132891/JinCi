"""Directional, overlapping pockets of loose skin on the cistern guardian.

Match the low projecting snout and continuous nape in the FigJam painting.
Fold placement and the growth on each shoulder are close-view interpretations.
"""
from math import cos, sin, pi, exp
from random import Random
from mathutils import Vector as V
import deep_body


def folds(x,t,sy):
    base=deep_body.folds(x,t,sy)
    # Wrinkles open like a fan around the leg socket, shallow across the crown.
    phase=x*.345+sin(x*.101+1.57*sy)+sy*2.7-4.83*t
    front=exp(-((x-76.)/48.)**2-((t-.39)/.41)**2)
    return base*.75+front*(.67*sin(phase)-1.54*(.5+.5*cos(phase*1.52))**5)


def profile(g,part,index,x,y,z):
    x,y,z=deep_body.profile(g,part,index,x,y,z)
    if part=='NewtTail' or (part=='NewtDetail' and
            (index>=g.rig.bronze_start or any(a<=index<b for a,b in g.rig.limbs.values()))):
        return x,y,z
    # Compress both lips together, never alter the tip of a hanging filament.
    nose=g.ease(x,121.,187.)
    y*=1.+.092*nose
    z-=nose*(3.09*g.ease(z,13.,34.)+4.02*g.ease(z,47.,78.))
    # Tuck the waist, then raise the nape under the chains. Leave the seal fixed.
    flank=g.ease(abs(y),29.,62.)
    y*=1.+flank*(.062*exp(-((x-76.)/34.)**2)-.072*exp(-((x+9.)/41.)**2))
    z+=6.36*exp(-((x-94.)/49.)**2)*g.ease(z,52.,96.)*(1.-.31*flank)
    return x,y,z


def shoals(g):
    loam,tar,clay,reed=map(g.colour,'422D25 1B171B 774838 464632'.split())
    sludge=Random(5389)
    for side in (-1,1):
        def at(q,a,lift=0.):
            p=V(g.position(g.curve(g.trunk,q),a if side>0 else pi-a))
            return p+V((0.,side*cos(a),sin(a)))*lift
        # q follows the trunk from tail to muzzle. Upper rolls fork near the
        # shoulder, the lower one hangs under gravity between the bent legs.
        for i,(start,end,back,front,sag,width,height) in enumerate((
                (2.97,6.92,.21,-.29,.21,.112,4.15),
                (4.34,8.28,-.036,-.099,.237,.186,6.73),
                (3.34,7.87,.48,-.01,.134,.145,5.24),
                (5.32,10.78,.45,.12,.319,.118,6.12),
                (6.61,11.19,.89,.08,.127,.172,6.07),
                (7.82,13.74,1.12,.28,.16,.119,4.93),
                (9.31,13.36,1.34,.57,.073,.134,3.43))):
            rows=[]; colours=[]
            start+=.21*sin(i*3.74+side)
            end+=.36*cos(i*2.12-.81*side)
            for j in range(49):
                u=j/48.
                q=start+(end-start)*u
                x=g.curve(g.trunk,q)[0]
                spread=(.04+.96*sin(pi*u)**.71)*(.93+.117*sin(x*.187+side*2+i))
                v=back+(front-back)*u-sag*sin(pi*u)**1.35
                v+=.032*sin(.129*x+side+i*.58)+.061*cos(q*3.07+i*.98+side)
                v+=.071*side*sin(i+u*pi*1.62)
                row=[]; dye=[]
                for k in range(12):
                    a=k*pi/6.
                    angle=v+spread*width*(cos(a)-.53*sin(a))
                    ripple=g.fbm(x,angle*44.,4.3*side,.19)
                    lift=spread*height*(.55+.87*sin(a)+.34*ripple)-1.73
                    p=at(q,angle,lift)
                    row.append(p)
                    c=g.mix(g.skin(p,sin(angle)),loam,.22)
                    c=g.mix(c,tar,.69*g.ease(cos(a),-.05,-.87))
                    dye.append(g.mix(c,clay,.125*g.ease(sin(a),.33,1.)))
                if side>0:
                    row.reverse(); dye.reverse()
                rows.append(row); colours.append(dye)
            g.flesh(rows,colours)
        deep_body.debris(g,sludge,side,at,loam,tar,clay,reed)
