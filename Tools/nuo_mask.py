"""Hanging apsara mask, FigJam 23. All measurements are in centimetres.
The chips, chased metalwork and chime assembly interpret the aged surfaces
in the illustration. The mounting pivot is neutral, gaze towards local +X.
"""
from math import sin, cos, pi, tau, sqrt
from random import Random

from pilgrim_shapes import joint, colour, value, add, solid, ell, tube, smooth, braid, circ
from muling_mask import section, relief as carved, bell, panel, blend


bone, dust, gesso, wood, bark, ink, red, bronze, edge, gold, oxide, jade = map(
    colour,'D6CEBE 97836F C5BBA7 62402B 372319 140F0B 76382E 765334 99714A B89868 403E32 435648'.split())


def relief(y,z):
    # Ease the old bulbous tip and wings, hollow just below the cheekbone.
    a=abs(y)
    return (carved(y,z)-1.64*bell(a,5.5)*bell(z+6.2,12)
            -2.44*bell(a-6.1,3.7)*bell(z+14.,3.8)
            -1.41*bell(a-4.5,2.4)*bell(z+11.4,4.7)
            -1.8*bell(a-25.,6.5)*bell(z+22,7.5)
            +1.4*bell(a-19.,7.1)*bell(z+9.,5.4)
            +.9*bell(a,8.)*bell(z+41.,5.))


def face(y,z,lift=0):
    rx,ry,dx=section(z)
    return dx+rx*sqrt(max(0,1-(y/ry)**2))+relief(y,z)+lift,y,z


def face_shell():
    # Closely spaced loops only on the visible half. Darkened timber wraps
    # around the back of the head and meets the sockets in the arched spine.
    angles=[-1.15+2.30*i/96 for i in range(96)]
    angles.extend(1.15+(tau-2.30)*i/28 for i in range(28))
    levels=[-50,-49.61,-48]+[-46.+78.*i/83 for i in range(84)]+[38,45,51,56,62,68]
    rings=[]
    for z in levels:
        rx,ry,dx=section(z)
        rings.append([(dx+rx*cos(a)+(relief(ry*sin(a),z) if cos(a)>0 else 0),ry*sin(a),z)
                      for a in angles])

    def pigment(x,y,z):
        a=abs(y)
        worn=sin(y*.23+cos(z*.36))*cos(z*.31+.45*sin(y))+sin(1.33*z+.7*sin(y))*sin(y*.83)
        eroded=.46*sin(.91*y+.2*z)+.41*cos(.28*y-1.3*z)+.38*sin(1.8*y-1.1*z)
        soot=.54*bell(a-18.3,11.7)*bell(z-2.7-.22*(a-17.),6.9)
        soot+=.63*bell(a-5.3,4.8)*bell(z+16.8,2.9)
        soot+=.38*bell(a-15.9,6.6)*bell(z+22.6,4.7)+.32*bell(a,12)*bell(z+34.,2.8)
        soot+=.32*bell(a-17.,12.)*bell(z-13.5,4.1)
        c=blend(bone,red,.27*bell(a-23.,8)*bell(z+10,6.2))
        c=blend(c,dust,min(.91,.57*bell(z-24,7)+.72*bell(a-34,5.3)))
        c=blend(c,ink,min(.93,soot))
        c=blend(value(c,.96+.087*worn),wood,min(1.,max(0.,(17-x)/21)))
        loss=(.84*bell(y+23+.32*(z+10),6)*bell(z+11,7)
              +.89*bell(y-29,5)*bell(z+7,6)
              +.95*bell(y+.32*(z-13),4)*bell(z-16,6)
              +.77*bell(y-12,8)*bell(z+38,4)
              +.62*bell(y+18,9)*bell(z-21,6))
        return blend(c,wood,min(.95,max(0.,(eroded*.47+.15*worn+loss-.52)*2.1)))

    solid(rings,lambda i:pigment,'Lacquer')


def makeup():
    for s in (-1,1):
        # The paint line follows the downcast gaze. The lid itself retains
        # gesso on its convex centre and a narrow strip of faded rouge.
        def eye(u,v):
            a=5.81+24.65*u
            h=max(.006,sin(pi*u))**.82
            z=-.11+3.93*u-3.69*h+s*(.6*u-.24*h)
            return face(a*s,z+(v-.49)*1.94*h,.55+.47*h)
        panel(eye,32,4,ink,'Carving',flip=s<0)
        for top in (0,1):
            def lid(u,v):
                _,y,z=eye(u,top)
                h=max(.004,sin(pi*u))**.67
                z+=h*v*(6.35 if top else -3.12)
                return face(y,z,.22+(1-v)*(.58+.28*h)+sin(pi*v)*h*(1.72 if top else .87))
            def pigment(i):
                v=(i//32+.5)/7
                c=blend(gesso,bone,sin(pi*v))
                return blend(c,red,(.51 if top else .31)*(1.-v)**2+.11*v**3)
            panel(lid,32,7,pigment,flip=(s<0)==bool(top))
            tube([lid(i/28,0) for i in range(29)],
                 [.07+(.49 if top else .19)*sin(pi*i/28) for i in range(29)],ink,'Carving',6)
            if top:
                tube([lid(i/28,.87) for i in range(4,27)],
                     [.06+.16*sin(pi*i/22) for i in range(23)],wood,'Carving',5)
        def arch(u,v):
            a=6.4+26.2*u
            z=7.89+3.11*u+4.06*sin(pi*u)+s*.56*u
            h=max(.006,sin(pi*u))**.54
            return face(s*a,z+h*(v-.5)*(3.84-2.77*u),.38+.26*h*sin(pi*v))
        panel(arch,32,4,lambda i:blend(bark,wood,.37+.31*sin(i%32*1.2)),'Carving',flip=s<0)
        tube([arch(i/28,.15) for i in range(29)],
             [.06+.19*sin(pi*i/28) for i in range(29)],ink,'Carving',5)
        tube([face(s*(28.3+5.5*j/16),1.93+6.9*(j/16)**1.2,.44) for j in range(17)],
             [.07+.38*sin(pi*j/16) for j in range(17)],bark,'Carving',5)
        tube([face(s*(2.14+4.85*j/14),-16.33+.31*sin(pi*j/14)+.77*j/14,.56) for j in range(15)],
             [.11+.57*sin(pi*j/14) for j in range(15)],bark,'Carving',6)

    def grin(u,v):
        t=2*u-1
        y=16.97*t
        z=-27.+6.43*t*t-1.25*t+.55*bell(abs(t)-.2,.11)
        return face(y,z+(v-.5)*(3.53-3.37*t*t),.55+.57*(1.-t*t))
    panel(grin,44,5,ink,'Carving')
    for top in (0,1):
        def vermilion(u,v):
            _,y,z=grin(u,top)
            h=max(.008,sin(pi*u))**.69
            z+=v*h*((1.81+1.23*bell(abs(y)-3.7,2.6)) if top else -2.58)
            return face(y,z,.38+(1-v)*(.41+1.41*h)+h*sin(pi*v)*(.89 if top else 1.39))
        panel(vermilion,46,6,lambda i:blend(wood,red,.81-.37*abs((i%46)/23-1)+.14*sin(i%46*1.4)),flip=not top)
        tube([vermilion(i/40,0) for i in range(41)],.23,ink,'Carving',5)
    for side in (-1,1):
        _,y,z=grin(1 if side>0 else 0,.5)
        tube([face(y+side*3.6*t,z+3.6*t+1.75*t*t,.39) for t in (0,.2,.4,.6,.8,1)],
             [.65,.52,.54,.44,.31,.07],bark,'Carving',5)


def shards():
    # Use ribbons cut across the convex surface instead of round black wire.
    # Each side has its own chipped edge, slant and exposed undercoat.
    paths=[
        (1.42,[(-15,-21),(-18,-19),(-20,-15),(-23,-14),(-24,-10),(-28,-9),(-29,-6),(-32,-3),(-32,2),(-35,7)]),
        (.42,[(-24,-10),(-20,-9),(-22,-6),(-18,-4)]),
        (.65,[(-20,-15),(-24,-19),(-25,-24),(-28,-26)]),
        (.71,[(-18,-19),(-17,-24),(-13,-29),(-14,-31),(-9,-35)]),
        (1.05,[(15,-23),(20,-20),(22,-17),(25,-16),(28,-11),(27,-8),(31,-6)]),
        (.55,[(22,-17),(22,-13),(19,-11),(23,-7)]),
        (.42,[(28,-11),(31,-12),(32,-17),(34,-19)]),
        (.86,[(3,27),(4,23),(-2,17),(-1,12),(-4,9),(-3,4)]),
        (.48,[(-2,17),(-6,18),(-10,14),(-13,15),(-14,12)]),
        (.64,[(25,24),(24,19),(21,17),(22,14),(19,12),(20,8)]),
        (.89,[(9,-29),(6,-35),(9,-36),(6,-41),(2,-43),(4,-48)]),
        (.51,[(6,-41),(12,-39),(14,-35),(18,-35),(20,-31)])]
    rng=Random(563)
    for width,path in paths:
        coords=[]
        for (a,z),(b,w) in zip(path,path[1:]):
            n=max(1,round(sqrt((b-a)**2+(w-z)**2)/.91))
            for j in range(n):
                coords.append((a+(b-a)*j/n+rng.uniform(-.19,.19),z+(w-z)*j/n))
        coords.append(path[-1])
        vs,fs,colors=[],[],[]
        for i,(a,z) in enumerate(coords):
            p,q=coords[max(0,i-1)],coords[min(len(coords)-1,i+1)]
            dy,dz=q[0]-p[0],q[1]-p[1]
            angle=sqrt(dy*dy+dz*dz)
            scale=width*(.23+.77*max(0.,sin(pi*i/(len(coords)-1)))**.56)*rng.uniform(.53,1.3)
            for offset,x in ((-1.3,.34),(-.68,.52),(.38,.57),(1.05,.67)):
                k=offset*scale/max(.1,angle)
                vs.append(face(a-dz*k,z+dy*k,x))
            if i:
                k=4*i-4
                for j,c in enumerate((wood,ink,rng.choice((dust,dust,bark,wood)))):
                    fs.append((k+j,k+j+4,k+j+5,k+j+1))
                    colors.append(c)
            if i%4==1 and width>.6:
                # Irregular ivory flakes curled up along the torn edge.
                d=scale*rng.uniform(.66,1.9)
                chip=[face(a+d*y,z+d*h,x) for y,h,x in
                      ((-1.,-.31,.42),(-.6,-1.,.34),(.62,-.76,.36),(1.1,.1,.74),
                       (.43,1.27,.29),(-.51,.85,.45))]
                add(chip,[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],rng.choice((dust,wood,bark)),'Carving')
        add(vs,fs,colors.__getitem__,'Carving')


def flaking():
    # Broken fields of exposed elm and powdery ground. The long axis of
    # each nick follows the grain, with separate scuffs at each temple.
    rng=Random(294)
    for y,z,w,h,n in [(-1,15,2.5,3,11),(-5,13,1.9,1.7,6),(3,13,2,2.1,6),
                      (-25,-11,3.7,4,19),(28,-8,2.9,3.4,17),(12,-37,4,2,9),
                      (21,16,3,2,9),(-19,18,3,2,9),(-11,-34,2,3,7)]:
        for j in range(n):
            a=y+rng.uniform(-w,w)
            b=z+rng.uniform(-h,h)
            r=rng.uniform(.22,1.02)*(1.6 if j%5==0 else 1.)
            colouration=rng.choice((bark,wood,wood,dust,dust))
            pts=[face(a,b,.34)]
            fs=[]
            for i in range(8):
                t=i*pi/4
                along=r*sin(t)*rng.uniform(.7,1.7)
                across=r*cos(t)*rng.uniform(.39,.93)
                pts.append(face(a+across-.17*along,b+along,.28+rng.random()*.18))
                fs.append((0,i+1,(i+1)%8+1))
            add(pts,fs,lambda i:blend(colouration,gesso,.37 if i==1 else .05),'Carving')


def diadem():
    # A close domed copper cap. Lobes grow out of a shallow scalloped rim.
    # The silhouette stays close to the skull to expose the arched spine.
    dome=((48,39.6),(53,38),(59,35),(63,30),(68,24),(71,19),(74,9),(75,5))
    def mount(a,h,k=0):
        z=12.5+10.3*cos(a)+2.4*cos(4*a)+h
        radius=43.6-.0069*max(0.,z-24.)**2+k
        for (z0,r0),(z1,r1) in zip(dome,dome[1:]):
            if z0<=z<=z1:
                radius=r0+(r1-r0)*(z-z0)/(z1-z0)+k
                break
        return (-4.2+radius*cos(a),radius*sin(a),z)
    def station(i):
        return tau*i/64
    rings=[]
    for h,k in ((0,-2.5),(0,.6),(3,.91),(5,.2),(10,.23),(13,1.58),(15,.82),(21,.33)):
        rings.append([mount(station(i),h,k) for i in range(64)])
    # The upper rings level out at the top of the cupola.
    for z,r in dome:
        rings.append([(-4.2+r*cos(station(i)),r*sin(station(i)),z) for i in range(64)])
    solid(rings,lambda i:blend(bark,oxide,.48+.28*sin(i*.32)),'Bronze')
    for h,k,w,c in ((0,.6,1.28,edge),(2.75,1,.62,gold),(9,.92,1.21,bronze),
                    (12.2,1.45,.59,gold),(15,1.29,.99,bronze)):
        tube([mount(station(i),h,k) for i in range(65)],w,c,'Bronze',6,True)
    for z,r,c in ((49,39.7,edge),(55,37.6,bronze),(61,33,edge),(67,25.5,bronze),(71,19,edge)):
        braid(-4.2,0,z,r,r,1.17,c,'Bronze',n=40)
    for i in range(24):
        a=(i+.5)*tau/24
        ell(mount(a,5.87,1.29),(2.1,2.1,2.33),edge if i%3 else jade,'Bronze',7,4)
    for i in range(10):
        a=tau*i/10
        def petal(u,t):
            h=(sin(pi*t)**.68+.003)
            theta=a+.27*u*h
            z0=mount(theta,11)[2]
            z=z0+(67-(i%2)*5-z0)*t
            k=1.86+h*(3.26-3.1*abs(u))
            return mount(theta,z-z0+11,k)
        panel(lambda u,t:petal(u*2-1,t),6,10,bronze if i%3 else oxide,'Bronze')
        for side in (-1,1):
            tube([petal(side,j/12) for j in range(13)],.73,edge,'Bronze',5)
            tube([petal(.79*side,t/14) for t in range(2,13)],
                 [.13+.25*sin(pi*t/10) for t in range(11)],bark,'Bronze',5)
            smooth([petal(u*side,t) for u,t in
                    ((.1,.11),(.47,.24),(.72,.48),(.46,.71),(.21,.57),(.42,.42),(.46,.50))],
                   [.19,.91,1.16,.84,.77,.56,.1],gold,'Bronze',5,2)
        tube([petal(0,j/12) for j in range(13)],
             [.45+.64*sin(pi*j/12) for j in range(13)],edge,'Bronze',6)
        ell(petal(0,.23),(2.31,2.31,2.81),jade,'Bronze',9,4)
    # Low punched band and little chased rosettes. Follow the fluting
    # of the copper shell, leaving most of the age-worn forehead exposed.
    for j in range(-8,9):
        a=j*tau/24
        for s in (-1,1):
            path=[mount(a+s*.091*sin(pi*t/10),3.15+5.5*t/10,1.1) for t in range(11)]
            tube(path,.43,gold,'Bronze',5)
        ell(mount(a,5.81,1.36),(1.1,1.11,1.39),gold,'Bronze',7,4)
    for j in range(-9,10):
        a=j*.134
        ell(mount(a,-.72,.57),(.87,.89,1.46),edge,'Bronze',7,4)
    for z,r in ((24.9,3.11),(20.1,1.57)):
        x=face(0,z,4.9)[0]
        ell((x,0,z),(r*.91,r,r*1.16),edge,'Bronze',12,6)
        ell((x+r*.64,0,z),(r*.45,r*.69,r*.84),jade,'Bronze',12,6)


def chimes():
    for s in (-1,1):
        def side(path):
            return [(x,s*y,z) for x,y,z in path]
        for j in range(3):
            path=[(22-j*6,24+j*4,28),(20-j*6,33+j*3,15),(19-j*8,35+j*3,8),
                  (14-j*9,39+j*1.6,1),(9-j*10,38-j*2.8,-13),(-7-j*8,31-j*4,-28)]
            smooth(side(path),[4.6,5.1,5.5,5.1,4.3,1.4],bark,'Carving',7,3)
            smooth(side([(x+2.3,y+4.6,z) for x,y,z in path]),[.35,.68,.82,.71,.48,.09],bronze,'Bronze',5,2)
        ell((5,s*39,-7),(8,7.4,15.8),gesso,'Lacquer',12,7)
        ell((10,s*42,-6),(3.4,4.4,9.37),dust,'Carving',12,6)
        smooth(side([(10,40,-18),(12,43,-11),(11,46,-1),(9,43,5),(13,39,1),
                     (13,39,-7),(12,42,-9),(13,42,-6),(13,41,-4)]),
               [.71,1.64,1.94,2.3,1.5,1.12,1.2,.82,.18],gesso,'Lacquer',7,3)
        smooth(side([(18,35,23),(17,41,20),(14,48,12),(11,50,5),(14,47,4),(15,46,8),(13,48,9)]),
               [2.13,2.97,2.1,1.52,1.07,.91,.22],edge,'Bronze',7,3)
        smooth(side([(10,40,10),(4,47,16),(-7,49,25),(-13,46,34),(-21,41,39)]),
               [2.3,3.7,2.94,1.87,.19],bronze,'Bronze',7,3)
        ell((12,41*s,-18),(4.4,5.2,5.8),bronze,'Bronze',10,6)
        ell((15,41*s,-18),(2.2,3.8,4.3),jade,'Bronze',10,5)
        circ(9,42*s,-25,3.34,5.4,.94,edge,n=15)
        circ(9,42*s,-35,6.6,8.1,1.21,bronze,n=18)
        for j in range(7):
            loop=[]
            for k in range(13):
                t=k*tau/12
                a=j*tau/7+.28*sin(t)
                loop.append((10.4+.42*sin(t),42*s+(4.3+2.1*cos(t))*cos(a),
                             -35+(5.4+2.6*cos(t))*sin(a)))
            tube(loop,.51,edge,'Bronze',5,True)
        ell((10,42*s,-35),(2.3,3.31,3.42),jade,'Bronze',9,5)
        # Return the rim inward for an open cavity and a visible clapper.
        x,y=8,42*s
        shape=[(-48,1.5),(-51,3),(-56,4.45),(-59,5.89),(-59.2,7.2),
               (-57.8,7.1),(-55.2,5.63),(-50.1,4.42),(-48,3.61),(-46.8,1.4)]
        rings=[[(x+r*cos(tau*j/16),y+r*sin(tau*j/16),z) for j in range(16)] for z,r in shape]
        solid(rings,lambda i:bark if i<48 else bronze if i<96 else oxide,'Bronze')
        for z,r,c in ((-58,7.2,edge),(-55,5.86,edge),(-50,4.73,bronze)):
            braid(x,y,z,r,r,.64,c,'Bronze',n=16)
        for j in range(8):
            path=[]
            for k in range(9):
                t=tau*j/8+.23*sin(k*tau/8)
                r=4.41+1.33*sin(k*pi/8)
                path.append((x+r*cos(t),y+r*sin(t),-50.2-4.7*sin(k*pi/8)))
            tube(path,.32,gold,'Bronze',5,True)
        tube([(x,y,-42),(x,y,-62)],.8,edge,'Bronze',6)
        ell((x,y,-61.9),(1.88,1.88,2.3),gold,'Bronze',9,5)


def build():
    joint('NuoMask',(0,0,0))
    face_shell()
    makeup()
    shards()
    flaking()
    diadem()
    chimes()
