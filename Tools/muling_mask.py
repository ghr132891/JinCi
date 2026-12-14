"""Carved face of the suspended Muling. Local +X is the gaze, units are cm.

The mask, its inlaid headdress and pendant fittings move as a single head.
Outer parts of the relic are bare wood where the ivory finish has come off.
"""
from math import sin, cos, sqrt, pi, tau, exp
from random import Random

from pilgrim_shapes import (joint, colour, value, solid, tube, smooth, add,
                            ell, loom, braid, circ)


glaze, dark, ash, dirt, rouge, lip, pitch, timber, copper, brass, gold, green, patina, iron = map(
    colour, 'C3B290 62513F 8F7F69 665039 7A392B 52251F 171310 39271C 795330 A17A46 C6A46B 3B6556 314D43 43362B'.split())


def blend(a,b,x):
    return tuple(p+(q-p)*x for p,q in zip(a,b))


def bell(x,s):
    return exp(-x*x/(s*s))


# Z, half depth, half width, X axis. The mandible tapers towards a raised chin.
outline=[(-50,3.5,4.1,22),(-49.61,7,8,21),(-48,13,13,16),(-45,20,18,10),(-41,27,23,4),
         (-34,31,29,1),(-28,34,33,0),(-21,36,36,0),(-11,38,39,0),
         (0,39,41,-1),(10,40,40,-2),(21,40,39,-3),(31,40,39,-4),
         (43,37,36,-5),(54,31,32,-5),(62,22,24,-5),(68,5,5,-6)]


def section(z):
    row=0
    while row<len(outline)-2 and outline[row+1][0]<z:
        row+=1
    a,b,c,d=outline[max(0,row-1)],outline[row],outline[row+1],outline[min(len(outline)-1,row+2)]
    gap=c[0]-b[0]
    t=min(1.,max(0.,(z-b[0])/gap))
    w=t*t*(3.-2.*t)
    return tuple((1-w)*b[i]+w*c[i]+gap*t*(1-t)*(
        (1-t)*(c[i]-a[i])/(c[0]-a[0])-t*(d[i]-b[i])/(d[0]-b[0])) for i in (1,2,3))


def relief(y,z):
    a=abs(y)
    # Continuous raised bridge, tip, alae, philtral groove and soft cheeks.
    nose=10.2*bell(a,5.8+2*bell(z-6,8))*bell(z+5,16)
    nose+=7.4*bell(a,5.3)*bell(z+12.6,4.1)+6.6*bell(a-6,3.3)*bell(z+14.1,3)
    nose-=2.3*bell(a-9.6,1.9)*bell(z+13,4.6)
    philtrum=1.35*bell(a-2.25,1.55)*bell(z+19.7,3.5)
    cheek=4.2*bell(a-22.2,12)*bell(z+8,10.6)-1.5*bell(a-24,6)*bell(z+21,6)
    smile=-1.8*bell(a-11.6+.39*(z+19),1.6)*bell(z+20.6,6.1)
    mouth=3.4*bell(a,14.6)*bell(z+25.5,6.6)-3.4*bell(a-14.5,3.1)*bell(z+22.5,3.5)
    chin=4.3*bell(a,11.8)*bell(z+41,6.2)-1.5*bell(a,11.6)*bell(z+33.6,2.2)
    # High carved arch over a recessed, closed eye.
    orbit=-4.8*bell(a-16.2,10.3)*bell(z-3.3,7.3)
    orbital_rim=2.4*bell(a-16.,11.1)*bell(z-10.9-.21*(a-13),3.3)
    lids=3.3*bell(a-17,8.7)*bell(z-.4-.22*(a-15.),3.3)
    return nose+philtrum+cheek+smile+mouth+chin+orbit+orbital_rim+lids


def face(y,z,lift=0):
    rx,ry,dx=section(z)
    return dx+rx*sqrt(max(0,1-(y/ry)**2))+relief(y,z)+lift,y,z


def panel(fn,nu,nv,col,mat='Lacquer',flip=False):
    # Parametric bands on the carved surface. Front winding follows +Y cross +Z.
    vs=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    fs=[]
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i
            f=(a,a+1,a+nu+2,a+nu+1)
            fs.append(f[::-1] if flip else f)
    add(vs,fs,col,mat)


def features():
    angles=[-1.04+2.08*i/88 for i in range(88)]
    # Concentrate loops at the lacquer / timber transition in profile.
    angles.extend(1.04+.61*i/16 for i in range(16))
    angles.extend(1.65+(tau-3.3)*i/20 for i in range(20))
    angles.extend(tau-1.65+.61*i/16 for i in range(16))
    n=len(angles)
    levels=[-50,-49.61]+[-48.8+82.8*i/85 for i in range(86)]+[38,43,49,54,62,68]
    rows=[]
    for z in levels:
        rx,ry,dx=section(z)
        rows.append([(dx+rx*cos(t)+(relief(ry*sin(t),z) if cos(t)>0 else 0.),ry*sin(t),z) for t in angles])

    def paint(i):
        if i>=n*(len(levels)-1):
            return value(glaze,.57)
        x,y,z=rows[i//n][i%n]
        a=abs(y)
        worn=sin(y*.23+cos(z*.36))*cos(z*.31+.45*sin(y))+sin(1.33*z+.7*sin(y))*sin(y*.83)
        chips=.62*sin(.91*y+.2*z)+.5*cos(.28*y-1.3*z)+.3*sin(1.8*y-1.1*z)
        if x<-11:
            return value(timber,.78+.19*worn)
        shadow=.29*bell(a-18.,10.)*bell(z-4,7.1)+.41*bell(a-6,5.)*bell(z+16.2,2.6)
        shadow+=.38*bell(a-14,5)*bell(z+23,3.4)+.4*bell(a,13)*bell(z+33.,3.)
        c=blend(glaze,rouge,.33*bell(a-24,8)*bell(z+9,7))
        c=blend(c,dirt,min(.85,.46*bell(z-29,6)+.28*bell(a-33,5)+shadow))
        c=blend(c,dark,min(.15,max(0.,(chips-.96)*.2)))
        return blend(value(c,.96+.034*worn),timber,min(1.,max(0.,(16-x)/27)))
    solid(rows,paint,'Lacquer')

    for s in (-1,1):
        def slit(u,v):
            y=6.6+22.7*u
            f=max(.001,sin(pi*u))**.76
            z=-.14+3.18*u-2.64*f
            return face(s*y,z+f*(2.86*v-1.24),.48+f*.61)
        panel(slit,32,5,pitch,flip=s<0)
        for top in (0,1):
            def lid(u,v):
                f=max(.001,sin(pi*u))**.79
                x,y,z=slit(u,top)
                z+=v*f*(5.75 if top else -3.24)
                return face(y,z,.23+(1-v)*(.46+f*.93)+f*sin(pi*v)*(2.45 if top else 1.31))
            panel(lid,33,6,lambda i:blend(ash,glaze,(i//33)/6),flip=(s<0)==bool(top))
            tube([lid(i/28,0) for i in range(29)],
                 [.10+(.65 if top else .31)*sin(pi*i/28) for i in range(29)],pitch,'Carving',6)
        def eyebrow(u,v):
            y=5.9+27.1*u
            f=max(.001,sin(pi*u))**.72
            z=9.7+3.3*u+4.16*sin(pi*u)+f*(v-.5)*(4.7-2.4*u)
            return face(s*y,z,.51+.5*f*sin(pi*v))
        panel(eyebrow,28,4,dark,flip=s<0)
        tube([eyebrow(i/24,.88) for i in range(25)],[.12+.23*sin(pi*i/24) for i in range(25)],
             copper,'Bronze',6)
        # Nostril in the undercut of the wing.
        path=[face(s*(2.58+5.3*i/14),-16.04+.48*sin(pi*i/14)+.46*i/14,.42) for i in range(15)]
        tube(path,[.18+.68*sin(pi*i/14) for i in range(15)],pitch,'Carving',7)
    def grin(u,v):
        t=2*u-1
        y=15.1*t
        z=-27.5+5.2*t*t+.41*exp(-((abs(t)-.19)/.11)**2)
        return face(y,z+(v-.5)*3.1*(1-.96*t*t),.45+.72*(1-t*t))
    panel(grin,42,5,pitch,'Carving')
    for top in (0,1):
        def lip_edge(u,v):
            x,y,z=grin(u,top)
            f=max(.005,sin(pi*u))**.85
            z+=v*f*(2.45+bell(abs(y)-3.8,2.7) if top else -3.15)
            return face(y,z,.23+(1-v)*(.43+1.56*f)+sin(pi*v)*f*(1.4 if top else 1.94))
        panel(lip_edge,44,6,lambda i:blend(lip,dark,(i%11)*.039),flip=not top)
        tube([lip_edge(i/40,0) for i in range(41)],.19,pitch,'Carving',5)
    # Deliberately unequal branching breaks in the ivory layer.
    seams=[
        [(-9,35),(-11,26),(-7,20),(-10,18),(-9,15),(-13,12),(-14,9),(-17,6),(-16,3)],
        [(-7,20),(-3,19),(-1,13),(2,10),(1,7)],
        [(25,32),(22,25),(18,23),(20,19),(17,16),(20,10)],
        [(35,16),(30,9),(32,3),(27,-1),(26,-5),(19,-10),(18,-16),(14,-17),(13,-21),(7,-25)],
        [(19,-10),(17,-8),(14,-9),(12,-7),(9,-9)],
        [(13,-21),(16,-21),(17,-25),(22,-29),(20,-36)],
        [(-33,3),(-28,-6),(-27,-12),(-22,-13),(-23,-15),(-18,-19),(-13,-24)],
        [(-27,-12),(-31,-17),(-30,-20)],
        [(-13,-24),(-16,-28),(-13,-30),(-16,-36),(-12,-39),(-12,-44)],
        [(-13,-30),(-9,-31),(-6,-36),(1,-37)],
        [(3,-48),(4,-43),(1,-39),(6,-36),(4,-31)]]
    rng=Random(2325)
    for q,path in enumerate(seams):
        coords=[]
        for (a,z),(b,w) in zip(path,path[1:]):
            count=max(1,int(sqrt((b-a)**2+(w-z)**2)))
            for j in range(count):
                d=j/count
                coords.append((a+(b-a)*d+rng.uniform(-.21,.21),z+(w-z)*d))
        coords.append(path[-1])
        k=.31 if q in (1,4,5,7,9) else .72
        widths=[k*rng.uniform(.47,1.28)*(.23+.77*sin(pi*j/(len(coords)-1))**.53) for j in range(len(coords))]
        tube([face(y,z,.37) for y,z in coords],widths,pitch,'Carving',5)
        tube([face(y+.82*r,z,.42) for (y,z),r in zip(coords,widths)],[.41*r for r in widths],ash,'Lacquer',5)
        for i in range(1,len(coords)-2,4):
            y,z=coords[i]
            h=rng.uniform(.72,1.69)*k
            ps=[face(y-h,z-.27*h,.21),face(y-.62*h,z-h,.3),face(y+.75*h,z-.83*h,.33),
                face(y+h,z,.38),face(y+.35*h,z+1.5*h,.24),face(y-.41*h,z+.68*h,.28)]
            add(ps,[(0,1,2,3,4,5)],rng.choice([dark,dirt,timber]),'Carving')


def headdress():
    # Bell-shaped cap. A scalloped border continues behind the auricles.
    def mount(angle,z,offset=0):
        k=max(0,z-39.)/46.
        radius=43.5-10*k*k+offset
        return -4.+radius*cos(angle),radius*sin(angle),z
    def foot(a):
        return 16.+11.8*cos(a)+1.2*cos(6*a)
    rng=Random(2319)
    def tarnish(i):
        return value(blend(iron,patina,.22*max(0.,sin(.47*i+cos(i*.66)))),.9+rng.random()*.09)
    rings=[]
    for level,delta in [(0,-3),(0,0),(.13,1),(.21,1),(.26,0),(.35,-.5),(.52,1.4),(.76,.6),(.85,-.5),(1,-.7)]:
        rings.append([mount(a,foot(a)*(1-level)+level*76,delta) for a in (tau*i/64 for i in range(64))])
    solid(rings,tarnish,'Bronze')
    for dz,width,offset,col in [(0,1.24,.2,brass),(2.3,.67,.8,gold),(8.8,1.2,1.3,brass),(11.6,.65,.99,iron)]:
        tube([mount(a,foot(a)+dz,offset) for a in (tau*i/64 for i in range(65))],width,col,'Bronze',6,True)
    for i in range(40):
        a=tau*i/40
        ell(mount(a,foot(a)+5.64,1.36),(1.59,1.59,1.59),brass if i%2 else green,'Bronze',7,4)
    loom([(69,36,36,-4),(78,33.6,33.6,-4),(82,30,30,-4),(85,23,23,-4),(87,20,20,-4),
          (88,9,9,-4),(91,7,7,-4),(94,3,3,-4)],iron,'Bronze',36,.032)
    for z,r,w,c in [(67,40,.81,copper),(70,39,1.25,brass),(75,37,1.25,gold),
                    (78,34,1.5,brass),(82,30,1.47,copper),(86,21,.87,brass)]:
        braid(-4,0,z,r,r,w,c,'Bronze',n=40)
    # Repousse leaves, each rising to a keel, with volutes at the overlap.
    for i in range(12):
        a=i*tau/12
        base=foot(a)+11.4
        high=(80 if i%2 else 89)-rng.uniform(.1,1.67)
        def leaf(u,t):
            span=.229*max(.002,sin(pi*t))**.68
            z=base+(high-base)*t
            d=(4.-2.45*abs(u))*sin(pi*t)+.64+1.42*t
            return mount(a+span*u,z,d)
        panel(lambda u,t:leaf(u*2-1,t),6,12,blend(copper,patina,.67 if i%2 else .87),'Bronze')
        for s in (-1,1):
            tube([leaf(s,j/16) for j in range(17)],.73,brass,'Bronze',6)
            scroll=[(.41,.24),(.69,.33),(.81,.55),(.39,.69),(.24,.58),(.47,.5),(.67,.58)]
            smooth([leaf(s*u,t) for u,t in scroll],[.18,.73,1.14,.82,.72,.62,.11],gold,'Bronze',5,2)
        tube([leaf(0,j/14) for j in range(15)],[.5+.76*sin(pi*j/14) for j in range(15)],copper,'Bronze',6)
        ell(leaf(0,.28),(2.91,2.91,3.42),brass,'Bronze',9,5)
        ell(mount(a,base+(high-base)*.28,6.14),(1.98,1.98,2.4),green,'Bronze',9,5)
    # Worn gilt scallops below the overlapping leaves.
    for i in range(12):
        a=tau*(i+.5)/12
        def curl(u,h):
            return mount(a+u,foot(a+u)+h,1.43)
        for side in (-1,1):
            pts=[curl(side*u,h) for u,h in [(0,14),(.045,19),(.11,20),(.119,17.3),(.086,16.9)]]
            smooth(pts,[.71,.75,.81,.45,.09],brass,'Bronze',5,2)
    # Hanging centre petal and a suspended bead set above the brows.
    smooth([(43,0,53),(46,0,47),(46,0,42),(42,0,37),(41,0,30),(39,0,24)],
           [.08,1.1,2.4,1.46,1.7,.3],gold,'Bronze',7,3)
    circ(40.7,0,28.5,4.4,5.3,.95,brass,n=18)
    ell((41.8,0,28.5),(1.93,3.22,4.35),green,'Bronze',12,6)
    ell((38.7,0,21.8),(1.4,1.7,1.85),gold,'Bronze',9,5)


def pendants():
    # Dark coiled hair and long carved ears under the edge of the crown.
    for s in (-1,1):
        def side(path):
            return [(x,s*y,z) for x,y,z in path]
        for j in range(4):
            path=[(24-j*4,23+j*3.3,32),(25-j*5,33+j*2.7,18),
                  (22-j*7,35+j*2.15,12-j),(14-j*8,38+j*1.44,4-j*1.5),
                  (11-j*9,38-j*2.6,-12),(-7-j*7,32-j*3,-31)]
            smooth(side(path),[3.75,4.83,4.64,5.18,3.94,1.28],timber,'Carving',8,3)
            smooth(side([(x+2,y+3.75,z) for x,y,z in path]),[.32,.79,.84,.66,.54,.1],iron,'Bronze',5,2)
        ear=(4,s*40,-6)
        ell(ear,(7.7,7.42,15.4),ash,'Lacquer',15,9)
        ell((8.92,s*43,-5.4),(3.3,4.41,9.37),dirt,'Carving',12,7)
        smooth(side([(9,40,-17),(11,44,-10),(10,47,1),(9,43,6),(13,39,2),(12,39,-6),
                     (12,42,-9),(13,42,-6),(12,41,-3)]),
               [.66,1.62,1.91,2.6,1.54,1.18,1.33,.89,.19],glaze,'Lacquer',7,3)
        # Temple scrolls and filigree projecting past the ear.
        path=[(20,34,27),(14,45,20),(12,49,13),(12,48,8),(13,45,9),(14,44,13),(14,46,14)]
        smooth(side(path),[2.3,3.,1.9,1.28,1.27,.92,.26],brass,'Bronze',7,4)
        smooth(side([(9,37,21),(0,48,20),(-4,52,30),(-6,49,38),(-6,48,46)]),
               [3.63,3.22,3.08,1.8,.11],copper,'Bronze',8,4)
        smooth(side([(3,42,21),(-8,45,13),(-16,46,-3),(-20,38,-16),(-22,35,-19)]),
               [.92,1.73,2.31,1.41,.2],gold,'Bronze',6,3)
        # A rigid swaying eardrop, joined to the carved lobe by two rings.
        ell((7.6,40*s,-18.5),(4.6,5.6,5.1),brass,'Bronze',12,7)
        ell((11.7,40*s,-18.5),(1.65,2.92,3.17),patina,'Bronze',11,6)
        circ(6,41*s,-25.4,4.4,7.14,1.38,copper,n=20)
        circ(6,42*s,-35.6,7.23,9,1.19,brass,n=22)
        for j in range(7):
            a=j*tau/7
            ell((6,42*s+4.15*cos(a),-35.6+4.4*sin(a)),(2.,2.14,2.14),brass,'Bronze',8,4)
        ell((7,42*s,-35.6),(2.47,3.28,3.8),green,'Bronze',12,6)
        tube([(6,42*s,-44),(6,42*s,-49),(5,42*s,-55),(4,42*s,-57.1),(4,42*s,-58)],
             [1.32,3.1,5.4,6.24,6.1],patina,'Bronze',14)
        braid(4,42*s,-57.5,6.3,6.3,.87,brass,'Bronze',n=18)
        tube([(4,42*s,-58),(4,42*s,-63)],.61,copper,'Bronze',7)
        ell((4,42*s,-63),(1.69,1.69,2.1),brass,'Bronze',9,5)


def build():
    joint('MulingMask',(0,0,0))
    features()
    headdress()
    pendants()
