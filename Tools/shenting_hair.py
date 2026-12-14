"""Shen Ting's swept fringe, high knot and a lotus clasp. All lengths in cm."""
from math import sin,cos,tau,pi,exp
from mathutils import Vector as V
from pilgrim_shapes import colour, value, solid, smooth, ell, loom, braid


def _curve(controls,steps):
    knots=[V(p) for p in controls]
    for k in range(len(knots)-1):
        a,b,c,d=knots[max(0,k-1)],knots[k],knots[k+1],knots[min(k+2,len(knots)-1)]
        for j in range(steps):
            t=j/steps
            yield b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    yield knots[-1]


night,brass,gold,jade,pearl=map(colour,
    '1B1C2C AA6334 F1C885 28756B 9DDFBF'.split())


def _lock(path,axis,tint=1.,thin=.34,steps=4,roll=0.,n=12):
    # Run the vein and both lips of each flattened lock along the same sweep.
    # The transported section avoids abrupt twists at the top of the tail.
    knots=list(_curve(path,steps))
    spread=V(axis)
    rings=[]
    for i,p in enumerate(knots):
        t=i/(len(knots)-1)
        along=(knots[min(i+1,len(knots)-1)].xyz-knots[max(0,i-1)].xyz).normalized()
        normal=along.cross(spread).normalized()
        spread=normal.cross(along)
        w=max(.022,p.w)
        ring=[]
        for j in range(n):
            a=tau*j/n
            y=w*cos(a)
            z=w*thin*sin(a)*(1+.072*cos(6*a+t*2))
            twist=t*roll
            ring.append(p.xyz+spread*(y*cos(twist)-z*sin(twist))+normal*(z*cos(twist)+y*sin(twist)))
        rings.append(ring)
    def dye(i):
        t=(i//n)/(len(knots)-1)
        a=(i%n)*tau/n
        sheen=.96+.18*sin(7*a)+.105*cos(a*3+4*t)
        return value(night,tint*sheen*(.57+.47*max(0.,sin(pi*t))**.7))
    solid(rings,dye,'Lacquer')


def _cap():
    # Start inside the skin at the hairline, above both ears. Sweep the
    # surface towards the knot in long, curved comb marks instead of tubes.
    n=144
    profiles=[]
    for i in range(n):
        a=i*tau/n
        r=abs((a+pi) % tau-pi)
        z=(76.32-1.14*exp(-((sin(a)-.19)/.21)**2)-2.4*min(1.,r)**2
           -4.26/(1+exp(-10*(r-.99)))-8.73/(1+exp(-6.7*(r-1.99))))
        ca,sa=cos(a),sin(a)
        def p(dx,rx,ry,h,delay,t):
            angle=a+delay*sin(a+.44)+.094*sin(pi*t)
            furrow=.072*sin(29*a+2*t)+.056*sin(13*a+t)+.032*sin(62*a+3*t)
            return (dx+(rx+furrow)*cos(angle),(ry+furrow)*sin(angle),h)
        # Taper the nape towards the neck. Bury the first edge inside
        # the head, since its non-planar cap would span the ear openings.
        back=max(0.,-ca)**1.65
        z+=1.45*back+.17*sin(a*18)
        profiles.append(list(_curve([
            (.36+(7.64-3.37*back)*ca,(6.68-1.85*back)*sa,z+.61),
            p(.14,9.6-3.58*back,8.32-1.44*back,z,.008,.06),
            p(-.03,10.24-1.68*back,8.77-.36*back,z+.87+.84*(1-ca),.055,.16),
            p(-.64,10.94,9.25,74.69+4.02*ca,.17,.33),
            p(-1.21,10.31,8.79,79.11+2.6*ca,.16,.55),
            p(-1.92,7.66,7.16,82.48+.96*ca,.099,.76),
            p(-2.95,4.47,4.17,84.71,.015,.91),
            p(-3.56,2.76,2.74,85.9,0,1)],3)))
    def dye(i):
        a=tau*(i%n)/n
        t=(i//n)/21
        grain=.19*sin(29*a+2*t)+.23*sin(71*a)+.135*sin(17*a-t)
        return value(night,(.77+grain)*(.63+.43*sin(t*pi)))
    solid(list(zip(*profiles)),dye,'Lacquer',False)


def _temples():
    # The part sits left of centre. The larger sweep and thin inner wisps
    # frame the brow on one side, with a shorter break on the ear side.
    for j in range(5):
        # The major forelock passes diagonally over the hairline. Free tips
        # finish above the brow, leaving the inner corner of the eye open.
        u=j/4
        _lock([(1.61,2.08,84.1,.23),(6.62,2.57-u,82.98,.59),
               (10.16,2.69-1.1*u,80.23,1.03-.66*u),
               (11.14,1.33-1.24*u,77.56+.58*u,1.05-.72*u),
               (10.64,-.87-1.64*u,75.79+.26*u,.81-.56*u),
               (9.56,-2.98-1.72*u,74.08+.12*u,.51-.35*u),
               (8.48,-4.42-1.13*u,72.16+.51*u,.24-.11*u),
               (7.66,-4.64-1.09*u,70.96+.85*u,.023)],
              (0,1,0),1.05+.28*u,.36,5,.17,10)
    # Two finer strands separate from the part and cross the temple.
    # Leave negative space between the outer tip and the far eyebrow.
    for j in range(3):
        _lock([(6.71,2.35,83.01,.13),(10.96,1.34+.41*j,79.87,.21),
               (11.29-j*.036,-.25+.28*j,76.71,.28-.069*j),
               (10.81-j*.06,-2.02+.25*j,74.72-.16*j,.224-.054*j),
               (9.78,-3.66+.39*j,73.26-.22*j,.163-.043*j),
               (8.74,-4.86+.35*j,71.68+.35*j,.091-.021*j),
               (8.43,-5.35+.37*j,70.41+.63*j,.019)],
              (0,1,0),1.68+.19*j,.49,4,.48,7)
    for s in [-1,1]:
        for j in range(4):
            u=j/3
            _lock([(-9.98+2.5*u,s*(1.35+4.6*u),72,.31),
                   (-9.76+2.7*u,s*(1.87+4.81*u),67,.42),
                   (-7.89+3.42*u,s*(2.08+4.74*u),63.94,.26),
                   (-5.68+2.93*u,s*(2.13+3.69*u),60.16+.85*u+.63*sin(7*j),.022)],
                  (0,1,0),.98+.14*j,.43,4,.28*s,7)
        for k in range(3):
            t=k/2
            q=.81+.14*k
            _lock([(-2,.8,84.46,.62),(4.83,1.25+s*(1.21+1.25*t),83.05,.91),
                   (9.47-1.47*t,1.35+s*(1.62+1.62*t),79.81+.82*t,1.43),
                   (9.69-2.01*t,1.21+s*(2.49+1.94*t),76.71+1.43*t,1.39),
                   (8.33-2.47*t,s*(5.34+1.33*t),74.26+1.49*t+.66*s,.86),
                   (6.47-2.71*t,s*(6.7+1.31*t),71.32+1.43*t+.36*s,.32),
                   (5.49-3.02*t,s*(6.81+1.74*t),68.81+1.82*t+1.54*s,.025)],
                  (0,1,0),q,.38,5,-s*.44)
        for i in range(3):
            k=i*.39
            _lock([(6.87,1.64+s*2.1,81.,.14),(10.34-k,s*(2.25+k)+1.04,78.04,.23),
                   (9.61-k,s*(4.1+k)+.81,75.25+.72*s,.21),
                   (7.92-.71*k,s*(5.55+k),72.96+1.31*s,.143),
                   (6.38-.64*k,s*(6.43+k),70.09+1.74*s+k,.025)],
                  (0,1,0),1+.36*i,.36,5,.32*s,8)
        # Curled sideburn and a much thinner loose filament along the jaw.
        for k in range(3):
            t=k/2
            _lock([(3.89,s*6.83,77.,.87),(3.95-t,s*7.61,73.21,1.24),
                   (2.58-.69*t,s*(8.01+.41*t),69.47,1.09-.26*t),
                   (2.17+.96*t,s*(7.46+1.28*t),66.54,.67),
                   (3.41+2.32*t,s*(6.92+1.08*t),63.91+.91*t,.41),
                   (4.62+1.79*t,s*(6.75+1.08*t),61.68+1.12*s-t,.22),
                   (5.69+.72*t,s*(7.27+.97*t),59.29+1.53*s-1.43*t,.023)],
                  (1,0,0),.82+.23*k,.41,5,.86*s)
        _lock([(4.83,s*7.04,75.,.22),(4.39,s*7.61,71.1,.19),
               (3.89,s*7.6,67.51,.139),(6.78,s*7.81,62.7,.103),
               (7.46,s*8.49,59.47+1.07*s,.025)],(1,0,0),1.56,.51,n=8)
        # Short strands at the nape break the smooth edge under the ponytail.
        for j in range(6):
            u=j/5
            _lock([(-5.41,2.61*u*s,83.36,.55),(-10.+3.41*u*u,s*(1.58+5.24*u),78.,1.07),
                   (-11.59+4.33*u*u,s*(1.14+6.08*u),71.66,1.23),
                   (-9.85+3.3*u*u,s*(.96+5.86*u),65.63+1.49*u,1.03),
                   (-7.51+2.89*u*u,s*(.56+5.57*u),62.39+1.71*u,.51),
                   (-5.37+2.72*u*u,s*(.3+5.53*u),60.11+1.58*u+.51*sin(j*4.1),.025)],
                  (0,1,0),.78+.18*sin(3.42*j),.39,3,.62*s,8)
        # A loose lock from behind the ear drapes outside the collar.
        for k in range(2):
            _lock([(-4.4,s*6,76.,1.44),(-4.09,s*7.92,71.1,1.32),
                   (-3.52,s*8.72,64.12,1.23),(-1.28,s*(10.49+k),59.2,.91),
                   (1.84,s*(14.1+.6*k),55.8+.9*k,.43),
                   (3.9,s*(16.33+.89*k),51.53+1.85*k,.025)],
                  (1,0,0),.83+.33*k,.49,4,.47*s)


def _clasp():
    loom([(83.53,4.42,4.65,-3.53),(85.12,4.04,4.33,-3.78),
          (88.93,3.08,3.39,-4.31),(91.05,3.32,3.61,-4.56)],
         colour('24353D'),'Lacquer',32,flutes=.034)
    for z,x,rx,ry,r in [(84.,-3.61,4.49,4.73,.21),(84.61,-3.69,4.34,4.59,.12),
                       (85.17,-3.76,4.16,4.45,.16),(90.51,-4.49,3.41,3.62,.11),
                       (91.11,-4.56,3.51,3.74,.18)]:
        braid(x,0,z,rx,ry,r,brass if r>.17 else gold,'Bronze')
    # Folded lotus leaves and a river jade in the shape of a spring drop.
    for s in [-1,1]:
        for j in range(3):
            y=s*j*1.02
            x=-.91*j
            z=-1.29*j
            path=[(1.06+x,.51*s+y,84.68),(.85+x,1.98*s+y,87.01+.48*z),
                  (-.04+x,2.14*s+y,89.23+z),(-.62+x,1.09*s+y,91.41+z),
                  (-1.21+x,2.49*s+y,94.51+z)]
            smooth(path,[.22,.29,.24,.155,.045],gold if j!=1 else brass,'Bronze',7)
            smooth([path[-1],(-.99+x,3.09*s+y,91.32+z),(-.63+x,3.34*s+y,88.71+z),path[1]],
                   [.04,.17,.21,.12],brass if j!=1 else gold,'Bronze',6)
        smooth([(-4.12,2.73*s,87.87),(-4.12,5.41*s,88.18),
                (-4.28,7.93*s,89.94),(-4.71,9.33*s,91.37)],
               [.38,.23,.21,.036],brass,'Bronze')
        smooth([(-4.12,4.45*s,88.),(-4.23,6.31*s,89.86),
                (-4.35,7.32*s,89.89),(-4.71,9.33*s,91.37)],
               [.23,.18,.22,.036],gold,'Bronze')
        smooth([(-3.74,4.34*s,85.26),(-5.42,3.73*s,86.11),
                (-6.54,2.83*s,88.03),(-6.13,2.96*s,89.62),
                (-4.78,3.68*s,89.67),(-4.24,3.75*s,88.37)],
               [.09,.15,.16,.12,.1,.09],gold,'Bronze',6)
        ell((-4.12,5.04*s,88.66),(.69,.82,.74),jade,'Lacquer',14,7)
        ell((-4.01,7.41*s,89.63),(.34,.41,.34),pearl,'Lacquer',10,6)
        smooth([(1.24,0,84.78),(1.11,1.32*s,86.74),(.81,1.33*s,88.16),(-.51,0,92.7)],
               [.19,.24,.17,.072],gold,'Bronze')
    loom([(85.07,.17,.12,1.25),(86.23,.43,.94,1.08),(87.52,.46,1.21,.94),
          (88.47,.42,1.03,.62),(92.41,.09,.074,-.48)],jade,'Lacquer',20)
    ell((1.48,-.33,87.72),(.087,.177,.31),pearl,'Lacquer',10,6)


def _tail():
    # The taper begins high. Keep the turns on the opposite side to the scarf.
    for j in range(13):
        a=j*2.4
        f=sin(a)
        g=cos(a)
        t=j/12
        m=.91-.37*t
        end=41.31+5.48*f+2.89*sin(4.58*j)
        path=[(-4.65+1.47*g,1.69*f,89.38,1.47*m),
              (-6.91+1.61*g,1.98*f,93.52+.91*g,1.73*m),
              (-11.94+2.26*g,.88+2.4*f,92.54+1.86*g,1.89*m),
              (-15.71+2.33*g,2.34+2.41*f,86.28+g,1.81*m),
              (-17.03+2.01*g,2.51+2.68*f,78.41,1.76*m),
              (-16.63+1.76*g,4.03+2.89*f,71.18+f,1.63*m),
              (-17.86+1.58*g,7.95+3.21*f,63.22+1.64*g,1.41*m),
              (-22.71+1.86*g,11.34+3.53*f,55.87+2*f,1.04*m),
              (-24.41+2.16*g,12.81+3.45*f,50.11+3.26*f,.66*m),
              (-24.42+3.86*g,11.01+3.31*f,end,.03)]
        _lock(path,(0,1,0),.83+.62*t,.51,4,.57*g,10)
        if j%2:
            fine=[(x+1.21*g,y+1.11*f,z+.52*g,.12*r) for x,y,z,r in path]
            _lock(fine,(0,1,0),1.52+.51*t,.53,3,-.56*f,6)


    for s in [-1,1]:
        # Delicate locks stray from the main sweep near the shoulder.
        for j in range(3):
            _lock([(-13.3,1.56+2*s,90.89,.39),(-16.79,2.44+2.43*s,85.81,.41),
                   (-16.73,3.01+(3.31+j*.21)*s,75.71,.34),
                   (-17.13-j*.52,4.14+3.79*s,69.03,.28),
                   (-20.78-.88*j,9.41+4.16*s,61.03-j,.21),
                   (-24.74-.54*j,12.77+4.53*s,54.11-j,.16),
                   (-24.51-.76*j,13.71+4.11*s,48.43+1.39*s-j,.097),
                   (-22.41-j,11.51+3.87*s,41.56+1.65*s-j,.026)],
                  (0,1,0),1.28+.31*j,.52,4,-.44*s,8)


def hairstyle():
    _cap()
    _temples()
    _clasp()
    _tail()
