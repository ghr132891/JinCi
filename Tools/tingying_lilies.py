"""Tingying, floating Nymphaea. All horizontal positions in UE cm.
The root is the moving top surface (local z = 0). The same deterministic
layout is available to the water material without importing Blender.
"""
from math import cos, sin, pi, sqrt, tau
from random import Random


# UE X, Y, drift angle, long and short radii, pad count, flower and bud sizes.
# Two tapered drifts enter the foreground under the south arcade. Open water
# between and behind them leaves room for the reflections of the columns.
DRIFTS = (
    (-2380, -2545,  .42, 126,  76, 13, 1.18, .95),
    (-2155, -2680, -.71, 107,  61,  8,  .83,  0.),
    (-2440, -2770,  .27, 127,  68, 11,   0., .86),
    (-2045, -2560, -.53, 103,  55,  7,   0., .72),
    (-1100, -1550,  .58, 183, 103, 18, 1.03,  0.),
    (-1095,  -814, -.22, 129,  65, 10,  .77, .69),
    ( 1520, -2310, 1.38, 197,  91, 17,  .95, .76),
    ( 2380,  1420, -.76, 106,  67,  9,   0., .79),
    ( 1170,  2480, -.27, 178,  88, 16,  .88, .82),
    (-2070,  1640, 1.03, 156, 103, 13,   0.,  0.),
)


def _place():
    pads, flowers, buds, occupied = [], [], [], []

    def plant(group, x, y, radius):
        extent = radius*1.1
        if not all(700+extent < abs(v) < 2870-extent for v in (x,y)):
            return False
        if any((x-a)**2+(y-b)**2 < (extent+r+1.)**2 for a,b,r in occupied):
            return False
        occupied.append((x,y,extent))
        group.append((x,y,radius))
        return True

    for cx,cy,angle,length,width,count,bloom,bud in DRIFTS:
        rng = Random(4771 + cx*7901 + cy)
        if bloom and not plant(flowers,cx,cy,bloom*17):
            raise ValueError('Flower outside drift')
        if bud and not plant(buds,cx+42*cos(angle),cy+42*sin(angle),bud*7):
            raise ValueError('Bud outside drift')
        for i in range(count):
            # Largest pads have first choice. Use the tapered ends of the
            # drift for small leaves when the centre is already occupied.
            target = rng.uniform(16,23) if i<count*.49 else rng.uniform(8,16)
            for attempt in range(320):
                a,d = rng.uniform(0,tau),sqrt(rng.random())
                u,v = length*d*cos(a),width*d*sin(a)
                x,y = cx+u*cos(angle)-v*sin(angle),cy+v*cos(angle)+u*sin(angle)
                if plant(pads,x,y,max(7.,target-.05*max(0,attempt-87))):
                    break
            else:
                raise ValueError('Full lily patch at %s, %s' % (cx,cy))
    return tuple(pads),tuple(flowers),tuple(buds)


PADS, FLOWERS, BUDS = _place()


def _colour(h):
    return tuple((int(h[i:i+2],16)/255.)**2.2 for i in (0,2,4))


def _mix(a,b,t):
    return tuple(x*(1.-t)+y*t for x,y in zip(a,b))


def _pad(g, rng, x, y, radius):
    # Centre, vein, sunlit edge, curled lip. Small pads include copper tones
    # and old leaves have one or two amber arcs at the water line.
    palette = (
        ('496337','90A749','7B9941','485D32'),
        ('385F42','87A75A','629146','445F32'),
        ('55642B','A1AF50','89973E','66582E'),
        ('3E6842','99AF62','598D4A','406749'),
        ('535C37','A59753','866D3C','773E2E'),
    )
    heart,vein,edge,lip = map(_colour,rng.choice(palette[:5 if radius<13 else 4]))
    turn = rng.uniform(0,tau)
    notch = rng.uniform(.105,.32)
    phase = rng.uniform(0,tau)
    aspect = rng.uniform(.82,.985)
    curl = rng.uniform(.044,.113)*radius
    length = rng.uniform(.67,.94)
    ribs = 13 if radius>=17 else 10 if radius>=12 else 7
    layers = (.087,.36,.69,.9,.988,1.) if ribs==13 else (.12,.57,.875,.985,1.)
    # Narrow bands flank each rib on the same triangulated lamina, with no
    # extra intersecting geometry. Dye is continuous across adjoining faces.
    verts = [(x,y,.29)]
    colors = [vein]
    faces = []
    # Put extra arcs between the narrow veins on the two near drifts.
    near = (x+2330)**2+(y+2550)**2 < 245**2
    arcs = (0.,.065,.34,.66,.935) if near else (0.,.065,.935)
    for k in range(ribs*len(arcs)+1):
        strip = k%len(arcs)
        t = (k//len(arcs) + arcs[strip])/ribs
        a = notch+(tau-2*notch)*t
        ripple = .024*sin(5*a+phase)+.016*cos(7*a+phase)
        cleft = max(0.,1.-min(t,1-t)*ribs*1.02)**2
        width = (.993+.025*sin(3*a)+ripple)*(1.-.28*cleft)
        wear = max(0.,cos(a+phase))**12
        for j,f in enumerate(layers):
            # Curve the vein from the petiole to the edge, lifting its crest.
            b = a + .13*sin(pi*f)*sin(2*a+phase)
            u = radius*f*(width*cos(b)-.042)
            v = radius*f*width*aspect*sin(b)
            wave = .24*sin(3*b+phase)+.14*cos(5*b+phase)
            roll = (.56+.41*cos(b+phase)+.38*wave+.46*cleft)
            z = .29+wave*f**2+.21*f*cos(b-phase)
            z += curl*roll*max(0.,(f-.66)/.34)**2
            if f==1.:
                z -= .16*radius/16.
            rib = (1.-f**3) if not strip else 0.
            z += .104*rib+.08*f*f*cos(13*b+phase)
            if near:
                z += .636*wave*f**4
            verts.append((x+u*cos(turn)-v*sin(turn),y+u*sin(turn)+v*cos(turn),z))
            dye = _mix(heart,edge,f*length)
            dye = _mix(dye,vein,.46*rib+.19*(1.-f)**4)
            # Small ochre flecks and an irregular green margin.
            mottling = (.97+.057*cos(11*b+phase+f*4)+.052*cos(7*b-f*5))
            dye = tuple(vv*mottling for vv in dye)
            dye = _mix(dye,lip,.8 if f==1 else .27*wear*f*f)
            colors.append(dye)
            if k:
                idx = len(verts)-1
                prev = idx-len(layers)
                faces.append((0,prev,idx) if not j else (prev-1,prev,idx,idx-1))
    g.leaf(verts,faces,colors)
    g.tube([(x-1.7,y+.89,-4.),(x,y,.29)],[.42,.62],heart,'Leaf',n=4)


def _corolla(g, rng, x, y, scale, bud):
    # A slanting pedicel meets the receptacle inside the first whorl.
    phase = rng.uniform(0,tau)
    base = (7.4 if bud else 1.77)*scale
    g.tube([(x-3.*scale,y+1.,-4.),(x-1.4*scale,y,.18),
            (x,y,base+1.2*scale)],[.88*scale,.95*scale,1.31*scale],'67773A','Leaf',n=7)
    g.ell((x,y,base+.41*scale),(2.4*scale,2.4*scale,1.31*scale),
          '777E3E','Leaf',n=10,rings=5)
    # The sepals of the unopened bud cup the central petals. Successive
    # whorls of an open blossom reach higher and spread less widely.
    whorls = ((5,4.68,12.7,2.81),(6,3.52,15.1,2.17)) if bud else (
        (6,14.9,5.2,4.06),(11,15.6,8.14,4.09),(9,12.56,11.53,3.62),
        (7,8.74,13.18,2.87),(6,5.12,11.23,1.9))
    tint = rng.choice(('DF5978','FF93AB','F376AA'))
    for layer,(count,reach,high,span) in enumerate(whorls):
        phase += 2.397
        for j in range(count):
            a = phase + tau*j/count + rng.uniform(-.034,.034)
            length = reach*rng.uniform(.935,1.056)
            height = high*rng.uniform(.944,1.058)
            twist = rng.uniform(-.28,.28)
            lean = rng.uniform(-.1,.135)
            verts,faces,colors = [],[],[]
            # Asymmetric longitudinal fold, a pale centre rib and a rolled
            # edge. Every sheet tapers to one point rather than a zero-area
            # row of collapsed quads.
            for i,(t,w) in enumerate(((.0,.283),(.18,.722),(.36,.962),(.52,.998),
                                      (.69,.837),(.81,.558),(.92,.265),(1.,0.))):
                along = 1.11+(length-1.11)*(sin(t*pi*.94) if bud else t+.021*sin(t*pi))
                lift = height*(t if bud else .26*t+.74*t*t-.053*max(0.,(t-.78)/.22)**2)
                if not layer:
                    low,mid,tip = '495E31','809343',('C88178' if bud else 'B6775F')
                else:
                    low,mid,tip = 'E3955E','FFF5DE',tint
                shade = _mix(_colour(low),_colour(mid),min(1.,t*2.84))
                shade = _mix(shade,_colour(tip),max(0.,(t-.63)/.37)**1.48)
                for s in ((-1.,-.73,-.33,0.,.33,.73,1.) if w else (0.,)):
                    v = span*w*s+lean*sin(pi*t)
                    h = lift+twist*v+w*(s*s*.87+.096*(s==0))
                    r = along-.31*w*s*s
                    verts.append((x+scale*(r*cos(a)-v*sin(a)),
                                  y+scale*(r*sin(a)+v*cos(a)),
                                  base+scale*(h+.41*layer)))
                    colors.append(tuple(vv*(1.-.18*abs(s)) for vv in shade))
                if i:
                    k = (i-1)*7
                    for col in range(6):
                        u = k+col
                        faces.append((u,u+7,u+8,u+1) if w else (u,k+7,u+1))
            g.leaf(verts,faces,colors)
    if bud:
        return
    g.ell((x,y,base+2.88*scale),(3.66*scale,3.66*scale,3.8*scale),
          'EBA829','Leaf',n=12,rings=6)
    for j in range(19):
        a = phase+tau*j/19
        h = rng.uniform(7.2,9.1)
        path = [(x+scale*r*cos(a),y+scale*r*sin(a),base+scale*z)
                for r,z in ((1.72,3.6),(3.29,h-1.57),(3.67,h-.57),(3.62,h))]
        g.tube(path,[.27*scale,.18*scale,.49*scale,.24*scale],
               'FFCF48' if j%2 else 'FFF091','Leaf',n=4)


def build(g):
    rng = Random(847219)
    for x,y,r in PADS:
        _pad(g,rng,x,y,r)
    for x,y,r in FLOWERS:
        _corolla(g,rng,x,y,r/17.,False)
    for x,y,r in BUDS:
        _corolla(g,rng,x,y,r/7.,True)
