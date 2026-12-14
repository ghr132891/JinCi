"""Shen Ting's swept black hair. Controls are in the pilgrim bind pose (cm)."""
from math import sin, cos, exp, tau, pi
from mathutils import Vector as V
from pilgrim_shapes import colour, value, solid, smooth, ell, loom, braid, tube
from shenting_hair import _curve, jade, brass, gold, pearl

ink = colour('1B2430')


def _tress(path, axis, light=1., depth=.26, twist=0., steps=4, sides=10):
    """An elliptical ribbon with a cambered outer face and a feathered tip."""
    spine = list(_curve(path, steps))
    across = V(axis)
    rings = []
    for i, p in enumerate(spine):
        t = i / (len(spine)-1)
        along = (spine[min(i+1,len(spine)-1)].xyz-spine[max(0,i-1)].xyz).normalized()
        normal = along.cross(across).normalized()
        across = normal.cross(along)
        v = twist*t
        wide = across*cos(v)+normal*sin(v)
        thin = normal*cos(v)-across*sin(v)
        width = max(.013,p.w)
        ring = []
        for j in range(sides):
            a = tau*j/sides
            u = cos(a)
            h = depth*(sin(a)*(1+.08*cos(5*a+t))+.39*u*u)
            ring.append(p.xyz + (wide*u+thin*h)*width)
        rings.append(ring)

    def tone(i):
        t = i//sides/(len(spine)-1)
        a = tau*(i%sides)/sides
        # Cool reflected light on the convex sweep, warmer black in the part.
        ribs = .95+.23*sin(5*a+.23*t)+.117*cos(7*a-1.3*t)
        return value(ink,light*ribs*(.49+.6*max(0.,sin(pi*t))**.68))
    solid(rings,tone,'Lacquer')


def _crown():
    """Comb in arcs from the temple and nape towards the back of the knot."""
    n = 160
    profiles = []
    for i in range(n):
        a = i*tau/n
        ca,sa = cos(a),sin(a)
        angle = abs((a+pi)%tau-pi)
        # A shallow, soft off-centre part. The first ring is under the skin.
        z = (75.73+.23*sa-.54*exp(-((sa-.065)/.34)**2)-1.72*min(angle,1.)**2
             -3.94/(1+exp(-11*(angle-1.047)))-9.7/(1+exp(-6.5*(angle-2.05))))
        z += .074*sin(17*a)+.038*cos(29*a)
        back = max(0.,-ca)**1.52
        z += 1.3*back
        def arc(x,rx,ry,h,t):
            # Part at y=1.2. Make the comb lines fan towards both ears.
            theta = a-.44*sin(a-.14)*sin(pi*t)+.092*sin(pi*t)
            r = (.058*cos(23*a-1.26*t)+.05*sin(11*a+1.77*t)+
                 .048*cos(51*a+.64*t))*sin(pi*t)**.27
            return (x+(rx+r)*cos(theta),(ry+r)*sin(theta),h)
        profiles.append(list(_curve([
            (.08+(8.27-4.11*back)*ca,(7.19-2.48*back)*sa,z+.38),
            arc(.09,9.49-3.61*back,8.22-1.35*back,z,.036),
            arc(-.03,10.02-1.73*back,8.58-.56*back,z+.69+.61*(1-ca),.122),
            arc(-.53,10.15,8.84,74.51+3.66*ca,.34),
            arc(-1.06,9.84,8.42,79.24+2.29*ca,.55),
            arc(-1.93,7.4,6.78,82.12+.89*ca,.76),
            arc(-2.87,4.47,4.02,84.22,.91),
            arc(-3.61,2.76,2.76,85.42,1.)],3)))
    def tone(i):
        a = tau*(i%n)/n
        t = i//n/21
        grain = .24*sin(23*a-1.26*t)+.105*cos(51*a+.64*t)+.154*sin(11*a+1.77*t)
        return value(ink,(.87+grain)*(.48+.73*sin(pi*t)))
    solid(list(zip(*profiles)),tone,'Lacquer',False)


def _part():
    # Air between these two swept pieces reveals a shallow part just left
    # of the midline. The tips turn out beyond the tails of the eyebrows.
    for side in (-1,1):
        s = side
        for i in range(5):
            t = i/4
            w = 1-.49*t
            sweep = (1-s)*.5
            _tress([(-1.35,.41+s*1.32*t,84.07,.22),
                    (4.55-.59*t,1.36+s*(.33+1.58*t),83.41,.81*w),
                    (8.93-1.72*t,1.18+s*(.5+2.22*t),81.65+.57*t,1.32*w),
                    (10.68-1.69*t,1.19+s*(1.02+2.71*t),78.31+1.55*t,1.3*w),
                    (9.84-2.21*t-.31*s,1.08+s*(3.5+1.88*t),75.48+1.84*t-.98*sweep,1.01*w),
                    (8.19-2.68*t-.42*s,.35+s*(5.87+1.38*t),73.71+1.27*t-1.15*sweep,.58*w),
                    (6.84-2.99*t-.37*s,s*(6.72+1.33*t),71.65+1.11*t-1.42*sweep,.23*w),
                    (5.43-2.41*t-.38*s,s*(6.85+1.43*t),68.72+1.96*t-1.15*sweep+.5*sin(3.94*i),.021)],
                   (0,1,0),.92+.25*cos(i*2.9)+.085*i,.245,.35*s,4,10)
        # Swept-back locks above the temples interrupt the outline of the cap.
        for i in range(3):
            u = i/2
            _tress([(-3.,s*.61,85.04,.34),(1.45-2.52*u,s*4.83,83.1,.84),
                    (5.51-3.85*u,s*(6.76+1.11*u),79.64,.98),
                    (6.61-4.11*u,s*(7.11+1.41*u),76.21,1.17),
                    (5.19-3.36*u,s*(7.48+1.28*u),73.8,.86),
                    (3.89-2.62*u,s*(7.69+.79*u),70.25+1.14*u,.22),
                    (3.47-2.12*u,s*(7.68+.43*u),68.49+1.66*u,.022)],
                   (1,0,0),.79+.26*i,.28,-s*.47,4,10)
    # One long, split comma over the right temple. The detached lower curl
    # remains above the eyebrow and traces a broken line in silhouette.
    for i in range(5):
        t = i/4
        w = (.19,.67,.43,.194,.071)[i]
        _tress([(4.19,1.81+.73*t,82.77,.25),
                (9.62,.39+1.81*t,80.84+.21*t,.57*w),
                (10.77,-1.11+2.52*t,78.68-.88*t,.96*w),
                (10.97-.18*t,-2.71+3.77*t,76.44-1.24*t,w),
                (10.27+.12*t,-4.8+3.68*t,74.49-1.46*t,.81*w),
                (9.2+.15*t,-6.28+2.92*t,72.71-.93*t,.62*w),
                (8.41+.23*t,-6.79+2.08*t,70.26+1.58*t,.21*w),
                (7.28+1.24*t,-6.97+2.35*t,68.11+3.54*t+.33*sin(3.21*i),.014)],
               (0,1,0),1.02+.13*i,.28,.45,4,8)
    # Fine hair over the part; a soft edge instead of a solid curved cap.
    for j in range(4):
        u = j/3
        _tress([(8.69,.92+u,81.43,.048),
                (10.63,.89+u,78.65,.167),
                (10.62+.17*u,.68+u,76.31-.36*u,.19-.087*u),
                (10.11+.31*u,-.16+u,74.55-.52*u,.134-.067*u),
                (9.68+.38*u,-1.69+.91*u,73.27-.68*u,.074-.038*u),
                (9.24+.67*u,-3.34+u,72.42-.83*u,.014)],
               (0,1,0),1.11+.17*j,.31,.66,4,6)
    # Flyaways on the other side stop short to keep the brow open.
    for i in range(3):
        _tress([(8.63,2.13+.36*i,81.59,.091),
                (10.38,2.39+.78*i,78.7+.26*i,.15),
                (10.21,3.22+.85*i,75.83+.58*i,.16),
                (9.56,5.03+.78*i,73.72+.49*i,.11),
                (8.11,6.34+.54*i,72.04+.63*i,.064),
                (7.19,6.68+.54*i,71.29-1.14*i,.014)],
               (0,1,0),1.29+.25*i,.46,.17,4,6)


def _temples():
    for s in (-1,1):
        # Airy sideburn with a split tip. Keep ears and angles of jaw visible.
        for i in range(4):
            t = i/3
            w = (1.,.62,.36,.21)[i]
            _tress([(4.09,s*6.69,77.45,.61*w),
                    (3.96+1.61*t,s*7.54,73.76,1.03*w),
                    (2.99+2.33*t,s*(7.89+.33*t),70.08,.87*w),
                    (2.51+2.11*t,s*(7.82+.24*t),67.24,.66*w),
                    (2.78+1.41*t,s*(7.64+.55*t),64.91,.41*w),
                    (3.88+.82*t,s*(7.44+.92*t),62.56+.39*s,.25*w),
                    (4.32+.95*t,s*(7.22+1.17*t),60.19+.91*s-1.12*t,.086*w),
                    (3.63+2.32*t,s*(7.71+1.3*t),58.34+.66*s-2.16*t+.93*sin(4*i),.015)],
                   (1,0,0),.86+.21*i,.29,.61*s,4,8)
        # Nape boundary is tapered towards the neck and scalloped at the edge.
        for j in range(5):
            u = j/4
            _tress([(-5.24,s*1.96*u,84.4,.51),(-9.4+2.62*u*u,s*(.96+5.53*u),77.8,.82),
                    (-10.54+3.67*u*u,s*(.91+5.68*u),71.93,.98),
                    (-9.51+3.12*u*u,s*(.75+6.15*u),66.21+.95*u,.89),
                    (-7.69+2.81*u*u,s*(.42+5.72*u),62.72+1.12*u,.43),
                    (-6.61+3.28*u*u,s*(.16+5.53*u),61.02+1.13*u+.65*sin(j*4.71),.13),
                    (-5.47+2.97*u*u,s*(.21+5.31*u),60.05+1.36*u+.81*sin(j*4.23+s),.018)],
                   (0,1,0),.75+.19*sin(j*3.62),.35,.61*s,3,8)
        # A much finer, separate lock behind the ear brushes the collar.
        for j in range(3):
            w = (1.,.37,.17)[j]
            _tress([(-4.41,s*6.29,76.,.55*w),(-4.54,s*7.96,71.5,.81*w),
                    (-4.21-j*.35,s*(8.19+.51*j),66.19,.68*w),
                    (-3.77+.53*j,s*(8.79+.74*j),62.16,.47*w),
                    (-2.46+1.03*j,s*(10.8+.59*j),58.53,.28*w),
                    (-1.33+2.11*j,s*(13.04+.57*j),55.87+.72*j,.14*w),
                    (-.62+2.69*j,s*(16.12+.3*j),52.76+.92*j,.018)],
                   (1,0,0),.84+.22*j,.33,.74*s,4,8)


def _ponytail():
    # Broad hair ribbons turn over the clasp and fan out near the shoulders.
    # Retain the swept silhouette on the side opposite the trailing scarf.
    for j in range(12):
        a = 2.4*j
        f,g = sin(a),cos(a)
        m = 1.-j*.045
        end = 37.41+3.78*f+3.02*sin(4.58*j)
        path = [(-4.65+1.47*g,1.69*f,89.41,1.37*m),
                (-6.98+1.62*g,1.79*f,93.64+.61*g,1.68*m),
                (-11.96+1.89*g,.86+2.18*f,92.74+1.44*g,2.11*m),
                (-15.58+2.26*g,2.36+2.58*f,86.56+g,2.07*m),
                (-17.31+1.91*g,2.37+2.88*f,78.85,1.94*m),
                (-16.98+1.69*g,4.29+3.31*f,71.47+f,1.69*m),
                (-17.98+1.56*g,8.61+3.78*f,63.67+1.57*g,1.54*m),
                (-22.84+2.23*g,12.47+4.11*f,55.86+2*f,1.03*m),
                (-24.97+3.17*g,13.46+4.1*f,49.77+3.27*f,.68*m),
                (-24.83+4.12*g,12.24+4.45*f,44.07+2.84*f,.31*m),
                (-21.76+3.19*g,10.78+5.31*f,end,.021)]
        _tress(path,(0,1,0),.91+.39*cos(j*1.74),.47,.96*g,4,10)
        if j%2:
            fine = [(x+1.22*g,y+1.35*f,z+.31*g,.11*r) for x,y,z,r in path]
            _tress(fine,(0,1,0),1.41+.36*m,.45,-.68*f,3,6)
    for s in (-1,1):
        for j in range(2):
            _tress([(-12.1,1.2+1.58*s,91.62,.19),(-16.52,2.28+2.78*s,87.02,.34),
                    (-17.76-j*.57,2.08+(3.69+j*.72)*s,77.24,.31),
                    (-17.29-j*.71,4.34+(4.31+.49*j)*s,69.17,.23),
                    (-20.48-.91*j,9.41+4.28*s,61.15-j,.19),
                    (-25.11-.57*j,13.53+5.44*s,54.16-j,.13),
                    (-25.68-.74*j,14.72+5.43*s,47.52+1.32*s-j,.071),
                    (-21.98-j,11.44+4.93*s,40.78+1.59*s-j,.015)],
                   (0,1,0),1.34+.33*j,.42,-.58*s,4,6)


def _clasp():
    """Folded enamel petals frame a spring jade and the horizontal hairpin."""
    body, enamel = map(colour, ('253642','1A514F'))
    loom([(83.54,4.43,4.61,-3.52),(85.11,4.08,4.34,-3.79),
          (88.92,3.08,3.4,-4.32),(91.05,3.29,3.61,-4.56)],
         body,'Lacquer',32,flutes=.021)
    for z,x,rx,ry,r in [(84.,-3.61,4.49,4.73,.18),(84.48,-3.69,4.38,4.59,.094),
                       (85.11,-3.76,4.19,4.48,.132),(90.53,-4.49,3.45,3.64,.10),
                       (91.09,-4.56,3.51,3.74,.15)]:
        braid(x,0,z,rx,ry,r,brass if r>.17 else gold,'Bronze')
    tube([(-4.19,-7.61,88.52),(-4.19,7.61,88.52)],.24,gold,'Bronze',10)
    for s in (-1,1):
        for j in range(3):
            # Each leaf starts below the one before it and curls back out.
            spine = list(_curve([
                (1.07-.66*j,.41+1.13*j,84.41,.11),
                (.93-.99*j,1.97+.98*j,86.84-.4*j,.51),
                (.13-1.07*j,2.51+.79*j,89.06-.89*j,.97),
                (-.56-1.11*j,2.08+1.24*j,91.11-1.21*j,.75),
                (-1.21-1.25*j,2.73+1.57*j,94.14-1.54*j,.036)
            ],3))
            def point(p,u,d=0.):
                x,y,z,w = p
                return (x-.36*u*w+.22*w*(1.-abs(u))+d,
                        s*(y+u*w),z)
            rings=[]
            for p in spine:
                a=[point(p,u) for u in [-1,0,1]]
                a+=[point(p,u,-.14) for u in [1,0,-1]]
                rings.append(a if s==1 else a[::-1])
            solid(rings,enamel if j!=1 else brass,'Lacquer' if j!=1 else 'Bronze')
            for u in [-1,1]:
                tube([point(p,u) for p in spine],
                     [.05+.11*p.w for p in spine],gold,'Bronze',6)
            if j==0:
                tube([point(p,0,.045) for p in spine],.055,brass,'Bronze',5)
        smooth([(-4.14,3.69*s,88.47),(-4.23,5.12*s,89.47),
                (-4.4,6.72*s,89.04),(-4.47,8.92*s,89.83)],
               [.21,.14,.175,.033],gold,'Bronze',6)
        smooth([(-4.14,3.77*s,85.59),(-5.41,3.73*s,86.32),
                (-6.64,2.88*s,88.14),(-6.13,3.12*s,89.62),
                (-4.78,3.68*s,89.67),(-4.24,3.75*s,88.37)],
               [.14,.21,.19,.14,.1,.08],gold,'Bronze',6)
        ell((-4.19,s*5.08,88.52),(.73,.77,.81),jade,'Lacquer',12,7)
        ell((-4.19,s*7.56,88.52),(.37,.46,.37),pearl,'Lacquer',10,6)
        smooth([(1.29,0,84.59),(1.34,1.36*s,86.92),
                (.88,1.29*s,88.44),(-.47,0,92.82)],
               [.14,.21,.16,.065],gold,'Bronze',7)
    loom([(84.86,.19,.12,1.29),(86.21,.49,1.05,1.19),(87.54,.57,1.28,.96),
          (88.51,.43,1.04,.64),(92.5,.082,.068,-.46)],jade,'Lacquer',20)
    ell((1.52,-.32,87.56),(.085,.17,.29),pearl,'Lacquer',10,6)


def hairstyle():
    _crown()
    _part()
    _temples()
    _clasp()
    _ponytail()
