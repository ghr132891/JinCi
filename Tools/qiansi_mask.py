"""Qiansi, FigJam 23. Local +X looks out over the well, units in cm.
The leaning, open lotus drum, fracture routes and age marks interpret the
close-up. Keep Nuo's suspension centre and its pair of clapper bells.
"""
from math import sin, cos, pi, tau, sqrt
from random import Random

from pilgrim_shapes import joint, colour, value, add, solid, ell, tube, smooth
from muling_mask import section as skull, bell, panel, blend
from nuo_mask import chimes

bone,dust,gesso,wood,bark,ink,red,bronze,edge,gold,oxide,jade = map(
    colour,'CCC6B6 948574 B8AF9B 5B3927 30231E 110F0C 6B2923 78573A A88153 C19C68 413D33 435448'.split())


def section(z):
    rx,ry,x=skull(z)
    return rx,ry*(1.-.084*bell(z+26.,16.)-.042*bell(z,16.)),x+.83*bell(z+37,11)


def relief(y,z):
    # Longer bridge, pinched alar fold and concave philtrum. Two different
    # lid angles and cheek planes pull the near corner of the lip up.
    a=abs(y)
    tip=10.6*bell(a,4.7+2.2*bell(z-8,12))*bell(z+6.,17.)
    tip+=6.6*bell(a,4.5)*bell(z+13.,4.)+4.6*bell(a-5.4,2.7)*bell(z+14.4,2.9)
    tip-=1.8*bell(a-8.,1.95)*bell(z+13.,4.)+2.25*bell(a-4,2.2)*bell(z+16.7,1.4)
    tip+=1.04*bell(a-1.95,1.33)*bell(z+20.,3.7)
    lid=z-.29*(a-16.)-.041*y
    orbit=-6.4*bell(a-16.,10.9)*bell(lid-2.,7.5)
    orbit+=3.8*bell(a-16.,8.7)*bell(lid-.42,3.4)
    orbit+=3.6*bell(a-15.,11.4)*bell(lid-9.3,3.9)
    cheek=5.4*bell(a-20.3,10.3)*bell(z+9.4+.04*y,7.9)-3.3*bell(a-23.,6.5)*bell(z+22,7.5)
    cheek-=1.53*bell(a-10.5+.49*(z+19.),1.8)*bell(z+19,5.6)
    mouth=4.4*bell(a,13.6)*bell(z+26,6.1)-2.35*bell(a-12.4,2.9)*bell(z+23.+.07*y,3.2)
    chin=4.6*bell(a,11.5)*bell(z+41,6.4)-1.48*bell(a,10.1)*bell(z+33.7,2.5)
    return tip+orbit+cheek+mouth+chin


def face(y,z,lift=0):
    rx,ry,dx=section(z)
    return dx+rx*sqrt(max(0,1-(y/ry)**2))+relief(y,z)+lift,y,z


def face_shell():
    angles=[-1.16+2.32*i/110 for i in range(110)]
    angles.extend(1.16+(tau-2.32)*i/24 for i in range(24))
    levels=[-50,-49.61,-48]+[-46.+77.*i/87 for i in range(88)]+[38,45,51,56,62,68]
    rings=[]
    for z in levels:
        rx,ry,dx=section(z)
        rings.append([(dx+rx*cos(a)+(relief(ry*sin(a),z) if cos(a)>0 else 0),ry*sin(a),z)
                      for a in angles])

    def pigment(x,y,z):
        # The white ground ends at the headband. Exposed scalp between
        # the ten leaves belongs to the dark wooden drum.
        if z >= 26:
            return blend(bark,ink,.54+.27*cos(.43*y+.27*sin(.2*z)))
        a=abs(y)
        worn=sin(y*.23+cos(z*.36))*cos(z*.31+.45*sin(y))+sin(1.33*z+.7*sin(y))*sin(y*.83)
        eroded=.46*sin(.91*y+.2*z)+.41*cos(.28*y-1.3*z)+.38*sin(1.8*y-1.1*z)
        soot=.85*bell(a-17.,12.8)*bell(z-1.3-.25*(a-16.)-.04*y,6.9)
        soot+=.69*bell(a-5.3,4.8)*bell(z+16.8,2.9)
        soot+=.44*bell(a-13.,5.6)*bell(z+22.6,4.2)+.31*bell(a,11)*bell(z+34.,2.8)
        soot+=.36*bell(a-16.,12.)*bell(z-13.5,4.1)+.4*bell(a-22.,6.3)*bell(z+21.,6.8)
        c=blend(bone,red,.21*bell(a-22.,8)*bell(z+10,6.2))
        c=blend(c,dust,min(.91,.66*bell(z-24,7)+.78*bell(a-32,6.3)))
        c=blend(c,ink,min(.94,soot))
        c=blend(value(c,.94+.104*worn),wood,min(1.,max(0.,(17-x)/20)))
        loss=(.91*bell(y+25+.44*(z+10),6)*bell(z+12,9)
              +.89*bell(y-28,6)*bell(z+8,10)
              +.96*bell(y+1.15*(z-13),4)*bell(z-16,7)
              +.79*bell(y-12,7)*bell(z+37,5)
              +.6*bell(y+18,9)*bell(z-21,6))
        return blend(c,wood,min(.95,max(0.,(eroded*.51+.16*worn+loss-.43)*2.05)))
    solid(rings,lambda i:pigment,'Lacquer')


def makeup():
    for s in (-1,1):
        def eye(u,v):
            a=6.25+22.62*u
            h=max(.007,sin(pi*u))**.77
            z=-1.69+6.77*u-2.41*h+s*(.93*u+.17*h)
            return face(a*s,z+(v-.49)*(3.92-.52*s)*h,.46+.48*h)
        panel(eye,32,5,ink,'Carving',flip=s<0)
        for top in (0,1):
            def lid(u,v):
                _,y,z=eye(u,top)
                h=max(.006,sin(pi*u))**.77
                z+=h*v*(5.68 if top else -3.07)
                return face(y,z,.21+(1-v)*(.58+.6*h)+sin(pi*v)*h*(1.41 if top else .69))
            def pigment(i):
                v=(i//32+.5)/7
                c=blend(dust,gesso,.61*sin(pi*v))
                return blend(c,bark,(.94 if top else .86)*(1.-v)**1.6+.55*v**3)
            panel(lid,32,7,pigment,flip=(s<0)==bool(top))
            tube([lid(i/28,0) for i in range(29)],
                 [.065+(.43 if top else .17)*sin(pi*i/28) for i in range(29)],ink,'Carving',6)
            if top:
                tube([lid(i/28,.93) for i in range(4,27)],
                     [.06+.23*sin(pi*i/22) for i in range(23)],bark,'Carving',5)
        def arch(u,v):
            a=5.05+26.53*u
            z=6.48+7.8*u+2.28*sin(pi*u)+s*.74*u
            h=max(.006,sin(pi*u))**.58
            return face(s*a,z+h*(v-.5)*(4.2-3.15*u),.35+.31*h*sin(pi*v))
        panel(arch,32,4,lambda i:blend(ink,wood,.33+.25*sin(i%32*1.2)),'Carving',flip=s<0)
        tube([arch(i/28,.15) for i in range(29)],
             [.06+.21*sin(pi*i/28) for i in range(29)],ink,'Carving',5)
        tube([face(s*(26.5+5.3*j/14),3.+s*.84+6.4*(j/14)**1.2,.47) for j in range(15)],
             [.07+.36*sin(pi*j/14) for j in range(15)],bark,'Carving',5)
        tube([face(s*(1.88+4.54*j/14),-16.54+.58*sin(pi*j/14)+.58*j/14,.56) for j in range(15)],
             [.11+.57*sin(pi*j/14) for j in range(15)],bark,'Carving',6)

    def grin(u,v):
        t=2*u-1
        y=12.69*t
        z=-26.71+3.37*t*t-1.14*t+.37*bell(abs(t)-.23,.15)
        return face(y,z+(v-.5)*(2.85-2.69*t*t),.49+.38*(1.-t*t))
    panel(grin,44,5,ink,'Carving')
    for top in (0,1):
        def vermilion(u,v):
            _,y,z=grin(u,top)
            h=max(.008,sin(pi*u))**.77
            z+=v*h*((1.92+1.46*bell(abs(y)-3.1,2.3)) if top else -2.95)
            return face(y,z,.3+(1-v)*(.42+1.25*h)+h*sin(pi*v)*(.74 if top else 1.37))
        panel(vermilion,46,6,lambda i:blend(bark,red,.78-.61*abs((i%46)/23-1)+.14*sin(i%46*1.4)),flip=not top)
        tube([vermilion(i/40,0) for i in range(41)],.19,ink,'Carving',5)
    for side in (-1,1):
        _,y,z=grin(1 if side>0 else 0,.5)
        tube([face(y+side*2.54*t,z+2.1*t+1.12*t*t,.42) for t in (0,.2,.4,.6,.8,1)],
             [.55,.44,.31,.19,.11,.06],bark,'Carving',5)


def shards():
    # Broken white ground with exposed high and low edges. The longest split
    # travels diagonally through the brow, stopping short of the other eye.
    paths=[
        (1.76,[(-25,22),(-21,17),(-17,17),(-14,14),(-11,15),(-10,12),
               (-6,11),(-5,9),(-1,9),(1,5),(4,4),(4,1),(7,-1)]),
        (.69,[(-14,14),(-13,17),(-10,19),(-9,24)]),
        (.63,[(-5,9),(-6,6),(-10,5),(-12,1)]),
        (.58,[(-1,9),(2,11),(1,13),(5,15),(6,18)]),
        (.58,[(-21,17),(-25,13),(-27,12),(-28,9),(-31,8)]),
        (1.16,[(22,23),(21,16),(19,14),(22,9),(20,6),(24,3)]),
        (.49,[(21,16),(24,18),(30,16)]),
        (1.53,[(-35,3),(-31,-3),(-27,-4),(-26,-9),(-22,-10),(-23,-13),(-18,-13),(-16,-17),(-15,-22)]),
        (.64,[(-31,-3),(-29,-9),(-30,-11),(-26,-14),(-28,-20)]),
        (.54,[(-23,-13),(-25,-19),(-22,-23),(-22,-26),(-19,-27)]),
        (.53,[(-22,-10),(-18,-7),(-14,-8),(-13,-6)]),
        (1.44,[(34,8),(31,5),(30,-2),(27,-5),(28,-10),(24,-12),(26,-16),
               (24,-21),(20,-23),(18,-29),(12,-32),(13,-35),(8,-40),(9,-44),(4,-47)]),
        (.68,[(28,-10),(24,-10),(22,-7),(19,-8),(14,-5)]),
        (.58,[(24,-21),(19,-19),(18,-15),(16,-11)]),
        (.66,[(12,-32),(9,-32),(8,-30),(5,-30)]),
        (.92,[(-15,-22),(-11,-24),(-13,-28),(-9,-30),(-11,-35),(-7,-38),(-6,-44)]),
        (.42,[(-11,-35),(-16,-34),(-16,-31),(-19,-31)])]
    rng=Random(563)
    for width,path in paths:
        coords=[]
        for (a,z),(b,w) in zip(path,path[1:]):
            n=max(2,round(sqrt((b-a)**2+(w-z)**2)/.83))
            for j in range(n):
                coords.append((a+(b-a)*j/n+rng.uniform(-.16,.16),z+(w-z)*j/n))
        coords.append(path[-1])
        vs,fs,colors=[],[],[]
        for i,(a,z) in enumerate(coords):
            p,q=coords[max(0,i-1)],coords[min(len(coords)-1,i+1)]
            dy,dz=q[0]-p[0],q[1]-p[1]
            angle=sqrt(dy*dy+dz*dz)
            scale=width*(.19+.81*max(0.,sin(pi*i/(len(coords)-1)))**.56)*rng.uniform(.58,1.21)
            raised=.5+.53*scale
            for offset,x in ((-1.3,.22),(-.82,raised),(-.5,.43),(.39,.42),(.74,raised*.87),(1.36,.21)):
                k=offset*scale/max(.1,angle)
                vs.append(face(a-dz*k,z+dy*k,x))
            if i:
                k=6*i-6
                for j,c in enumerate((rng.choice((dust,wood,bark)),bark,ink,bark,rng.choice((dust,gesso,wood)))):
                    fs.append((k+j,k+j+6,k+j+7,k+j+1))
                    colors.append(c)
            if i%5==1 and width>.6:
                d=scale*rng.uniform(.62,1.62)
                chip=[face(a+d*y,z+d*h,x) for y,h,x in
                      ((-1.,-.31,.42),(-.6,-1.,.34),(.62,-.76,.36),(1.1,.1,.74),
                       (.43,1.27,.29),(-.51,.85,.45))]
                add(chip,[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],rng.choice((dust,wood,bark)),'Carving')
        add(vs,fs,colors.__getitem__,'Carving')


def flaking():
    rng=Random(294)
    for y,z,w,h,n in [(-13,15,5.,3.,18),(-5,11,3.,2.7,13),(3,6,2,2.1,7),
                      (-25,-11,3.7,4,21),(27,-8,2.9,3.4,17),(11,-37,4,2,9),
                      (21,16,4,2,9),(-19,18,3,2,9),(-11,-34,2,3,7),(25,-19,2,4,9)]:
        for j in range(n):
            a=y+rng.uniform(-w,w)
            b=z+rng.uniform(-h,h)
            r=rng.uniform(.22,1.02)*(1.6 if j%5==0 else 1.)
            tint=rng.choice((bark,wood,wood,dust,dust))
            pts=[face(a,b,.34)]
            fs=[]
            for i in range(8):
                t=i*pi/4
                along=r*sin(t)*rng.uniform(.7,1.7)
                across=r*cos(t)*rng.uniform(.39,.93)
                pts.append(face(a+across-.17*along,b+along,.28+rng.random()*.18))
                fs.append((0,i+1,(i+1)%8+1))
            add(pts,fs,lambda i:blend(tint,gesso,.37 if i==1 else .05),'Carving')


def diadem():
    # Recess the wooden core behind a tapering, open bronze drum. The upper
    # bearing leans towards the spine while the lower band cups the brow.
    def brow(a):
        return 13.1+10.3*cos(a)+1.88*cos(4*a)-1.5*sin(2*a)
    def crown(a,z,k=0):
        h=max(0.,z-26.)
        radius=42.64-.133*h-.00084*h*h+k
        return (-4.2-.129*h+radius*cos(a),radius*sin(a),z)
    def mount(a,h,k=0):
        return crown(a,brow(a)+h,k)
    def row(fn):
        return [fn(tau*i/52) for i in range(52)]
    def border(fn,w,c):
        path=row(fn)
        tube(path+[path[0]],w,c,'Bronze',6,True)
    rings=[]
    for h,k in ((0,-2.5),(0,.53),(3,.94),(5,-.25),(9,-.2),(10,.69),(12,.37),(14,-2.18)):
        rings.append(row(lambda a:mount(a,h,k)))
    for z,k in ((42,-3.12),(48,-4.),(59,-6.1),(72,-7.2),(76,-6.8),(78,-.78),(81,-.55),(85,-4.),(87,-15.)):
        rings.append(row(lambda a:crown(a,z,k)))
    solid(rings,lambda i:blend(bark,oxide,.49+.29*sin(i*.32)) if i<364 or i>=572 else blend(ink,bark,.63+.17*sin(.34*i)),'Bronze')
    for h,k,w,c in ((0,.63,1.32,edge),(2.76,1,.52,gold),(9,.92,1.31,bronze),(11.43,.91,.62,edge)):
        border(lambda a:mount(a,h,k),w,c)
    # Paired seams, interrupted by corrosion, reinforce the upper socket.
    for z,r,w,c in ((60,-.15,1.58,bronze),(62,.33,.61,edge),(78,-.61,2.26,bronze),
                    (81,-.74,1.03,edge),(85,-4.,1.51,oxide)):
        border(lambda a:crown(a,z,r),w,c)
    for i in range(28):
        a=i*tau/28
        for s in (-1,1):
            tube([mount(a+s*.1*t,3.+5.69*t,1.24) for t in (0,.25,.5,.75,1.)],
                 [.52,.76,.91,.72,.49],bronze if i%5 else oxide,'Bronze',5)
        ell(mount(a,3.5,1.53),(.84,.84,1.14),gold,'Bronze',6,3)

    # Open leaf ribs meet at the upper ferrule. The broad bases carry the
    # strapwork so an observer looking up sees through the silhouette.
    for i in range(10):
        a=tau*i/10
        def leaf(u,t,k=0.):
            theta=a+.295*u*(.13+.87*sin(pi*t)**.71)
            z0=brow(theta)+10.4
            z=z0+(79.-z0)*t
            return crown(theta,z,.58+1.38*sin(pi*t)+k)
        for s in (-1,1):
            tube([leaf(s,j/14) for j in range(15)],
                 [1.21+.71*sin(pi*j/14) for j in range(15)],bronze if i%4 else oxide,'Bronze',7)
            tube([leaf(s,j/14,1.65) for j in range(15)],
                 [.26+.26*sin(pi*j/14) for j in range(15)],edge,'Bronze',5)
            smooth([leaf(s*u,t,.28) for u,t in
                    ((0,.17),(.7,.34),(.81,.5),(.61,.61),(.31,.53),(.51,.44),(.57,.48))],
                   [.63,1.42,1.25,1.09,1.18,.8,.26],edge,'Bronze',5,3)
            smooth([leaf(s*u,t,-.12) for u,t in
                    ((.14,.97),(.62,.81),(.62,.66),(.12,.54))],
                   [1.4,1.22,1.03,.79],bronze,'Bronze',5,3)
        tube([leaf(0,j/14,.62) for j in range(15)],
             [1.5-.68*sin(pi*j/14) for j in range(15)],edge,'Bronze',7)
        ell(leaf(0,.18,1.),(2.68,2.68,4.23),bronze,'Bronze',10,5)
        ell(leaf(0,.18,2.19),(1.94,1.94,3.33),jade,'Bronze',10,5)
    # Damaged central setting follows the curve of the forehead.
    for s in (-1,1):
        smooth([mount(s*a,h,k) for a,h,k in
                ((0,-4,1.6),(.096,1,2.4),(.127,6,2.5),(.083,12,2.1),(0,16,1.2))],
               [.64,1.41,1.48,1.23,.67],edge,'Bronze',7,4)
    ell(mount(0,6.,2.),(2.41,3.1,5.7),jade,'Bronze',12,7)


def build():
    joint('QiansiMask',(0,0,0))
    face_shell()
    makeup()
    shards()
    flaking()
    diadem()
    chimes()
