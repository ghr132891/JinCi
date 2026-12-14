"""The fallen flying apsara, viewed from the rafters below.

The break lines, raised brow ornament and little chimes are original. Keep
the older carved profile and its pivot. In local centimetres +X faces out.
"""
from math import sin, cos, pi, tau, sqrt
from random import Random

from pilgrim_shapes import joint, colour, value, add, solid, ell, tube, smooth, braid, circ
from muling_mask import section, relief, bell, face, panel, blend


bone, dust, gesso, wood, bark, ink, red, rust, bronze, edge, gold, oxide, jade = map(
    colour,'D9CFB5 907E66 C1B292 573324 2A1D15 110F0C 782F25 633626 92673B B78A56 D4B67B 35413D 4F7761'.split())


def face_shell():
    # Closely spaced loops only on the visible half. Darkened timber wraps
    # around the back of the head and meets the sockets in the arched spine.
    angles=[-1.15+2.30*i/80 for i in range(80)]
    angles.extend(1.15+(tau-2.30)*i/28 for i in range(28))
    levels=[-50,-49.61,-48]+[-46.+78.*i/74 for i in range(75)]+[38,45,51,56,62,68]
    rings=[]
    for z in levels:
        rx,ry,dx=section(z)
        rings.append([(dx+rx*cos(a)+(relief(ry*sin(a),z) if cos(a)>0 else 0),ry*sin(a),z)
                      for a in angles])

    def pigment(x,y,z):
        a=abs(y)
        worn=sin(y*.23+cos(z*.36))*cos(z*.31+.45*sin(y))+sin(1.33*z+.7*sin(y))*sin(y*.83)
        eroded=.46*sin(.91*y+.2*z)+.41*cos(.28*y-1.3*z)+.38*sin(1.8*y-1.1*z)
        soot=.84*bell(a-18.3,11.7)*bell(z-2.7-.22*(a-17.),6.9)
        soot+=.63*bell(a-5.3,4.8)*bell(z+16.8,2.9)
        soot+=.57*bell(a-15.9,6.6)*bell(z+22.6,4.7)+.32*bell(a,12)*bell(z+34.,2.8)
        soot+=.32*bell(a-17.,12.)*bell(z-13.5,4.1)
        c=blend(bone,red,.38*bell(a-23.,8)*bell(z+10,6.2))
        c=blend(c,dust,min(.91,.57*bell(z-24,7)+.72*bell(a-34,5.3)))
        c=blend(c,ink,min(.93,soot))
        c=blend(value(c,.96+.087*worn),wood,min(1.,max(0.,(17-x)/21)))
        return blend(c,bark,min(.76,max(0.,(eroded+.28*worn-.79)*1.4)))

    solid(rings,lambda i:pigment,'Lacquer')


def makeup():
    for s in (-1,1):
        # Walnut sockets and a hairline of dull gilt on the upper eyelid.
        def eye(u,v):
            a=6.15+23.75*u
            h=max(.005,sin(pi*u))**.70
            z=.27+3.83*u-2.76*h+.41*s*u
            return face(a*s,z+(v-.46)*4.12*h,.73+.32*h)
        panel(eye,30,5,ink,'Carving',flip=s<0)
        for top in (0,1):
            def lid(u,v):
                _,y,z=eye(u,top)
                h=max(.004,sin(pi*u))**.65
                z+=h*v*(5.29 if top else -3.18)
                return face(y,z,.30+(1-v)*(.69+.29*h)+sin(pi*v)*h*(2.54 if top else 1.2))
            panel(lid,30,6,lambda i:blend(bark,gesso,((i//30+.2)/6)**1.34),flip=(s<0)==bool(top))
            tube([lid(i/26,0) for i in range(27)],
                 [.12+(.88 if top else .34)*sin(pi*i/26) for i in range(27)],ink,'Carving',6)
            if top:
                tube([lid(i/26,.39) for i in range(4,24)],
                     [.08+.24*sin(pi*i/19) for i in range(20)],bronze,'Bronze',5)
        # High ochre arcs. The tapered ends extend past the eye sockets.
        def arch(u,v):
            a=6.7+25.4*u
            z=8.1+4.81*u+3.05*sin(pi*u)+s*.94*u
            h=max(.004,sin(pi*u))**.57
            return face(s*a,z+h*(v-.5)*(5.58-3.55*u),.46+.55*h*sin(pi*v))
        panel(arch,26,4,bark,'Carving',flip=s<0)
        tube([arch(i/24,.78) for i in range(25)],
             [.09+.29*sin(pi*i/24) for i in range(25)],bronze,'Bronze',5)
        for start,end,h,d in [(27.,33.,3.4,6.7),(25.4,31.7,-4.8,2.),(24.,29.,-7.,3.8)]:
            path=[face(s*(start+(end-start)*j/14),h+d*(j/14)**1.6,.38) for j in range(15)]
            tube(path,[.08+.41*sin(pi*j/14) for j in range(15)],red,'Lacquer',5)
        tube([face(s*(2.5+5.35*j/14),-16.33+.31*sin(pi*j/14)+.77*j/14,.56) for j in range(15)],
             [.18+.75*sin(pi*j/14) for j in range(15)],bark,'Carving',6)

    def grin(u,v):
        t=2*u-1
        y=17.9*t
        z=-27.+7.5*t*t-.81*t+.55*bell(abs(t)-.2,.11)
        return face(y,z+(v-.5)*(5.08-4.92*t*t),.55+.57*(1.-t*t))
    panel(grin,44,5,ink,'Carving')
    for top in (0,1):
        def vermilion(u,v):
            _,y,z=grin(u,top)
            h=max(.008,sin(pi*u))**.69
            z+=v*h*((2.36+.83*bell(abs(y)-3.7,2.6)) if top else -3.27)
            return face(y,z,.38+(1-v)*(.41+1.41*h)+h*sin(pi*v)*(1.14 if top else 1.83))
        panel(vermilion,46,6,lambda i:blend(bark,red,.25+.53*sin(pi*(i//46)/6)),flip=not top)
        tube([vermilion(i/40,0) for i in range(41)],.23,ink,'Carving',5)
    for side in (-1,1):
        _,y,z=grin(1 if side>0 else 0,.5)
        tube([face(y+side*3.6*t,z+3.6*t+1.75*t*t,.39) for t in (0,.2,.4,.6,.8,1)],
             [.65,.52,.54,.44,.31,.07],bark,'Carving',5)


def shards():
    # Use ribbons cut across the convex surface instead of round black wire.
    # Each side has its own chipped edge, slant and exposed undercoat.
    paths=[
        (1.,[(-15,28),(-11,24),(-13,20),(-8,18),(-10,14),(-8,10),(-13,7),(-16,4)]),
        (.43,[(-13,20),(-18,20),(-22,16),(-24,18),(-28,15)]),
        (.58,[(-8,10),(-6,7),(-3,9),(-2,7)]),
        (.76,[(26,21),(24,17),(25,14),(21,10),(23,8),(20,4)]),
        (.38,[(21,10),(17,13),(12,12),(11,16)]),
        (1.47,[(32,9),(31,3),(28,1),(29,-3),(25,-6),(23,-5),(19,-9),(20,-15),(16,-17),(15,-22)]),
        (.51,[(19,-9),(14,-11),(12,-8),(9,-9)]),
        (.62,[(20,-15),(24,-18),(23,-22),(27,-26)]),
        (1.11,[(-30,2),(-28,-5),(-23,-10),(-19,-9),(-14,-13),(-16,-18),(-12,-21),(-13,-23)]),
        (.59,[(-23,-10),(-25,-15),(-29,-16),(-29,-19),(-32,-22)]),
        (.77,[(-13,-23),(-16,-28),(-13,-31),(-17,-33),(-19,-38)]),
        (.4,[(-13,-31),(-10,-31),(-5,-36),(3,-36)]),
        (1.04,[(9,-30),(6,-34),(7,-36),(3,-36),(1,-40),(3,-44),(1,-49)]),
        (.64,[(7,-36),(12,-38),(14,-35),(17,-37),(21,-34)]),
        (.42,[(24,-28),(22,-32),(24,-34),(21,-38)]),
        (.47,[(-3,-47),(-7,-44),(-8,-39),(-12,-38)])]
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


def diadem():
    # A close domed copper cap. Lobes grow out of a shallow scalloped rim.
    # The silhouette stays close to the skull to expose the arched spine.
    def mount(a,h,k=0):
        z=12.5+10.3*cos(a)+2.4*cos(4*a)+h
        radius=43.6-.0097*max(0.,z-24.)**2+k
        return (-4.2+radius*cos(a),radius*sin(a),z)
    def station(i):
        return tau*i/64
    rings=[]
    for h,k in ((0,-2.5),(0,.6),(3,.91),(5,.2),(10,.23),(13,1.58),(15,.82),(21,.33)):
        rings.append([mount(station(i),h,k) for i in range(64)])
    # The upper rings level out at the top of the cupola.
    for z,r in ((48,39.6),(53,38),(59,35),(63,30),(68,24),(71,19),(74,9),(75,5)):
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
            k=2.3+h*(4-3.4*abs(u))
            return mount(theta,z-z0+11,k)
        panel(lambda u,t:petal(u*2-1,t),6,10,bronze if i%3 else oxide,'Bronze')
        for side in (-1,1):
            tube([petal(side,j/12) for j in range(13)],.73,edge,'Bronze',5)
            smooth([petal(u*side,t) for u,t in
                    ((.1,.11),(.47,.24),(.72,.48),(.46,.71),(.21,.57),(.42,.42),(.46,.50))],
                   [.19,.91,1.16,.84,.77,.56,.1],gold,'Bronze',5,2)
        tube([petal(0,j/12) for j in range(13)],
             [.45+.64*sin(pi*j/12) for j in range(13)],edge,'Bronze',6)
        ell(petal(0,.23),(2.31,2.31,2.81),jade,'Bronze',9,4)
    # A long, pointed ornament folds onto the brow ridge. Its two side
    # scrolls turn over the upper lids without covering the black apertures.
    def point(u,v):
        z=2.2+31.5*v
        span=.09+4.05*max(.0001,sin(pi*v))**.74+.74*bell(z-12,2)
        return face(u*span,z,1.6+2.2*v+1.9*(1-abs(u)))
    panel(lambda u,v:point(2*u-1,v),8,21,oxide,'Bronze')
    for s in (-1,1):
        tube([point(s,j/23) for j in range(24)],[.2+.61*sin(pi*j/23) for j in range(24)],edge,'Bronze',6)
        smooth([face(s*y,z,x) for y,z,x in ((1,4,2.7),(4,11,2.2),(8,16,2.1),(12,17,2.2),
                (15,19,2.8),(14,21,2.7),(12,21,2.2),(11,19,2.3))],
               [.3,.72,1.3,1.2,1.3,.89,.53,.14],edge,'Bronze',6,3)
    for z,r in ((27,4.33),(16,2.73),(9,1.54)):
        x=face(0,z,5.6)[0]
        ell((x,0,z),(r*.68,r,r*1.22),edge,'Bronze',12,6)
        ell((x+r*.63,0,z),(r*.36,r*.7,r*.85),jade,'Bronze',12,6)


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
        for j in range(5):
            a=j*tau/5
            ell((9,42*s+4.55*cos(a),-35+5.2*sin(a)),(1.9,1.94,2.31),edge,'Bronze',7,4)
        ell((10,42*s,-35),(2.3,3.31,3.42),jade,'Bronze',9,5)
        # Return the rim inward for an open cavity and a visible clapper.
        x,y=8,42*s
        shape=[(-48,1.5),(-51,3),(-56,4.45),(-59,5.89),(-59.2,7.2),
               (-57.8,7.1),(-55.2,5.63),(-50.1,4.42),(-48,3.61),(-46.8,1.4)]
        rings=[[(x+r*cos(tau*j/16),y+r*sin(tau*j/16),z) for j in range(16)] for z,r in shape]
        solid(rings,lambda i:bark if i<48 else bronze if i<96 else oxide,'Bronze')
        for z,r,c in ((-58,7.2,edge),(-55,5.86,edge),(-50,4.73,bronze)):
            braid(x,y,z,r,r,.64,c,'Bronze',n=16)
        tube([(x,y,-42),(x,y,-62)],.8,edge,'Bronze',6)
        ell((x,y,-61.9),(1.88,1.88,2.3),gold,'Bronze',9,5)


def build():
    joint('TheatreMask',(0,0,0))
    face_shell()
    makeup()
    shards()
    diadem()
    chimes()
