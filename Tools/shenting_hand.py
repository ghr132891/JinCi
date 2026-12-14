"""Bare fingertips and half gloves in the envoy's relaxed hand pose."""
from math import sin, cos, tau
from pilgrim_shapes import colour, solid, ell, tube, loom, braid


def hand(s):
    peach,rose,nail,hide,edge,wire,jade=map(colour,
        'F1C4A7 EEB196 F3CEB7 522F28 2C2529 DCAF6F 409882'.split())
    # Turn the palm slightly forward. The hand opens away from the coat,
    # and the fingers curl towards the palm with increasing flexion.
    def at(x,y,z):
        return (.854*x-.52*y,s*(22+.52*x+.854*y+.246*max(0,-5-z)),z)

    def loft(rows,n,paint,mat='Skin'):
        rings=[]
        for x,y,z,rx,ry in reversed(rows):
            rings.append([at(x+rx*cos(a*tau/n),y+s*ry*sin(a*tau/n),z)
                          for a in range(n)])
        solid(rings,paint,mat)

    # Broad metacarpal plane with a hollow at the heel of the palm.
    loft([(0,0,-4.68,2.95,1.98),(0,.05,-6.7,3.12,1.94),
          (-.19,.02,-8.65,3.78,1.87),(-.14,.05,-10.67,4.05,1.64),
          (-.06,.03,-12.31,4.04,1.49),(.18,.07,-13.21,3.43,1.16),
          (.32,.06,-13.57,2.22,.69)],18,peach)
    # The thumb pad turns in towards the index at the distal joint.
    loft([(1.18,-.43,-6.31,1.12,.9),(1.58,-.88,-7.48,1.93,1.24),
          (2.15,-1.28,-9.17,2.06,1.36),(2.92,-1.54,-10.63,1.83,1.1),
          (3.89,-1.86,-11.42,1.16,.99),(4.16,-2.12,-12.68,1.02,.95),
          (4.13,-2.34,-13.22,1.09,.99),(4.07,-2.57,-13.81,.98,.93),
          (3.87,-2.87,-14.78,.88,.86),(3.73,-3,-15.27,.67,.62),
          (3.66,-3.07,-15.48,.28,.26)],12,peach)
    ell(at(4.75,-2.59,-14.24),(.25,.55,.71),nail,'Skin',9,5)
    # One continuous loft per finger. Small swells mark the proximal
    # and distal joints and the nail follows the final sloped pad.
    for i,(base,length,rad) in enumerate(((2.9,7.53,.96),(.94,8.19,1.01),
                                          (-1.05,7.61,.94),(-2.86,6.29,.8))):
        z0=-12.43+(.14,.0,.16,.76)[i]
        def phalanx(t):
            return (base*(1+.217*t)-.25*t*t,
                    .16-.06*i-.2*t-(1.37+.22*i)*t*t,
                    z0-length*t)
        profile=[(-.12,.94),(0,1.02),(.12,.95),(.33,.825),(.417,.862),
                 (.48,.894),(.54,.805),(.671,.73),(.739,.776),(.806,.713),
                 (.902,.704),(.962,.564),(1,.26)]
        def flush(x,y,z,start=z0,depth=length):
            t=(start-z)/depth
            mix=.49*max(0,1-abs(t-.48)*6,1-abs(t-.739)*8)
            return tuple(c+mix*(r-c) for c,r in zip(peach,rose))
        loft([(*phalanx(t),rad*w,rad*w*1.04) for t,w in profile],10,lambda _:flush)
        def pad(t,w):
            x,y,z=phalanx(t)
            return (x,y+.633*rad,z,.45*rad*w,.111*rad*w)
        loft([pad(t,w) for t,w in ((.789,.41),(.815,.91),(.907,1.),(.94,.81),(.945,.41))],
             8,nail)

    # Taper the wrist extension over the end of the original sleeve.
    # The leather wraps onto the back only, clear of the thumb web.
    y=22*s
    loom([(-7.12,3.61,2.85,0,y+.44*s),(-6.6,3.77,3.08,0,y+.36*s),
          (-5.19,4.34,3.58,0,y),(-4.02,4.48,3.86,0,y)],edge,'Lacquer',20)
    braid(0,y+.38*s,-6.7,3.83,3.13,.135,wire,'Bronze',n=20)
    def guard(a,t,h=0):
        return at((3.42+.87*t)*sin(a),(2.39-.56*t+h)*cos(a),
                  -5.66-t*(5.9-1.43*sin(a)**2))
    # Fold each end into the palm. Ascending section angle points
    # towards the thumb, and the other coordinate towards the fingertips.
    rings=[]
    for t in (0,.35,.64,.92,1):
        row=[guard(s*j*1.46/7,t) for j in range(-7,8)]
        rings.append(row+[guard(-s*j*1.46/7,t,-.62) for j in range(-7,8)])
    solid(rings,hide,'Lacquer')
    tube([guard(j*1.435/10,.948,.02) for j in range(-10,11)],.108,wire,'Bronze',5)
    for t in (.51,.66):
        tube([guard(j*.065,t+.052*sin(.63*j),.06) for j in range(-10,11)],
             .088,jade,'Silk',5)
