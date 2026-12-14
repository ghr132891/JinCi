"""Xianyin, FigJam 23. The gaze follows local +X. Dimensions are cm.

The low bronze cap, raised brows, broken ivory glaze and empty eyes follow
the poster and face study. Lotus reliefs, inlay and fracture paths are new.
Keep the original pivot, roll from the nod animation and free-hanging bells.
"""
from math import sin, cos, pi, tau, sqrt
from random import Random

from pilgrim_shapes import joint, colour, value, add, solid, ell, tube, smooth
from muling_mask import section as skull, bell, panel, blend
from nuo_mask import chimes

bone,dust,gesso,wood,bark,ink,red,bronze,edge,gold,oxide,jade = map(
    colour,'D7CEB9 A39276 C6BAA3 74442A 3C251B 090809 8B3025 785335 AE834C CDAB70 3D4134 396B5C'.split())


def section(z):
    rx,ry,x=skull(z)
    return rx,ry*(1.-.105*bell(z+27.,16.)-.036*bell(z,16.)),x+.83*bell(z+37,11)


def smile(t):
    return -27.45+4.72*t*t-2.43*t+.43*bell(abs(t)-.25,.17)


def gaze(t,s):
    return -2.43+8.8*t-2.6*max(0.,sin(pi*t))**.78+s*(1.1*t+.27)


def relief(y,z):
    # Longer bridge, pinched alar fold and concave philtrum. Two different
    # lid angles and cheek planes pull the near corner of the lip up.
    a=abs(y)
    tip=10.6*bell(a,4.7+2.2*bell(z-8,12))*bell(z+6.,17.)
    tip+=6.6*bell(a,4.5)*bell(z+13.,4.)+4.6*bell(a-5.4,2.7)*bell(z+14.4,2.9)
    tip-=1.8*bell(a-8.,1.95)*bell(z+13.,4.)+2.25*bell(a-4,2.2)*bell(z+16.7,1.4)
    tip+=1.04*bell(a-1.95,1.33)*bell(z+20.,3.7)
    lid=z-gaze((a-6.4)/22.9,1 if y>0 else -1)
    orbit=-5.6*bell(a-16.,10.9)*bell(lid-2.,7.5)
    orbit-=3.1*bell(a-17.,9.7)*bell(lid,2.5)
    orbit+=4.05*bell(a-15.,11.4)*bell(lid-11.2,4.15)
    cheek=5.9*bell(a-20.3,10.3)*bell(z+9.4+.04*y,7.9)-3.3*bell(a-23.,6.5)*bell(z+22,7.5)
    cheek-=1.53*bell(a-10.5+.49*(z+19.),1.8)*bell(z+19,5.6)
    # Cut a recess between the lips. Gesso is also lost deep into the
    # carved wood under the near cheek, leaving a stepped broken edge.
    d=z-smile(y/13.9)
    mouth=4.8*bell(a,13.8)*bell(d,7.)-4.1*bell(a,11.8)*bell(d,2.78)
    mouth-=2.42*bell(a-13.,2.9)*bell(d,3.51)
    cheek-=4.1*bell(y+25+.46*(z+12),4.9)*bell(z+13,8)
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
        # The white ground ends under the lower rim of the drum.
        if z >= 26:
            return blend(bark,ink,.54+.27*cos(.43*y+.27*sin(.2*z)))
        a=abs(y)
        worn=sin(y*.23+cos(z*.36))*cos(z*.31+.45*sin(y))+sin(1.33*z+.7*sin(y))*sin(y*.83)
        eroded=.46*sin(.91*y+.2*z)+.41*cos(.28*y-1.3*z)+.38*sin(1.8*y-1.1*z)
        soot=.94*bell(a-17.,13.4)*bell(z-1.3-.32*(a-16.)-.047*y,7.45)
        soot+=.69*bell(a-5.3,4.8)*bell(z+16.8,2.9)
        soot+=.44*bell(a-13.,5.6)*bell(z+22.6,4.2)+.31*bell(a,11)*bell(z+34.,2.8)
        soot+=.36*bell(a-16.,12.)*bell(z-13.5,4.1)+.4*bell(a-22.,6.3)*bell(z+21.,6.8)
        c=blend(bone,red,.34*bell(a-22.,8)*bell(z+10,6.2))
        c=blend(c,dust,min(.91,.66*bell(z-24,7)+.78*bell(a-32,6.3)))
        c=blend(c,ink,min(.94,soot))
        c=blend(value(c,.94+.104*worn),wood,min(1.,max(0.,(17-x)/20)))
        loss=(1.56*bell(y+25+.46*(z+12),5.9)*bell(z+13,10)
              +.89*bell(y-28,6)*bell(z+8,10)
              +.68*bell(y+10+1.15*(z-13),4)*bell(z-16,7)
              +.79*bell(y-12,7)*bell(z+37,5)
              +.6*bell(y+18,9)*bell(z-21,6))
        return blend(c,wood,min(.95,max(0.,(eroded*.51+.16*worn+loss-.43)*2.05)))
    solid(rings,lambda i:pigment,'Lacquer')


def makeup():
    for s in (-1,1):
        def eye(u,v):
            a=6.4+22.9*u
            h=max(.007,sin(pi*u))**.77
            z=gaze(u,s)
            return face(a*s,z+(v-.49)*(6.9-.95*s)*h,.67+.29*h)
        panel(eye,32,5,ink,'Carving',flip=s<0)
        for top in (0,1):
            def lid(u,v):
                _,y,z=eye(u,top)
                h=max(.006,sin(pi*u))**.77
                z+=h*v*(4.91 if top else -2.47)
                return face(y,z,.21+(1-v)*(.78+.95*h)+sin(pi*v)*h*(1.62 if top else .78))
            def pigment(i):
                v=(i//32+.5)/7
                c=blend(dust,gesso,.61*sin(pi*v))
                return blend(c,bark,(.94 if top else .86)*(1.-v)**1.6+.55*v**3)
            panel(lid,32,7,pigment,flip=(s<0)==bool(top))
            tube([lid(i/28,0) for i in range(29)],
                 [.065+(.63 if top else .24)*sin(pi*i/28) for i in range(29)],ink,'Carving',6)
            if top:
                tube([lid(i/28,.93) for i in range(4,27)],
                     [.06+.23*sin(pi*i/22) for i in range(23)],bark,'Carving',5)
        def arch(u,v):
            a=5.68+25.42*u
            z=7.65+8.48*u+5.72*sin(pi*u)+s*(.81*u+.35)
            h=max(.006,sin(pi*u))**.58
            return face(s*a,z+h*(v-.5)*(5.76-4.53*u),.35+.31*h*sin(pi*v))
        panel(arch,32,4,lambda i:blend(ink,wood,.16+.11*sin(i%32*1.2)),'Carving',flip=s<0)
        tube([arch(i/28,.15) for i in range(29)],
             [.06+.21*sin(pi*i/28) for i in range(29)],ink,'Carving',5)
        tube([face(s*(26.5+5.3*j/14),4.65+s*1.19+6.6*(j/14)**1.2,.47) for j in range(15)],
             [.07+.36*sin(pi*j/14) for j in range(15)],bark,'Carving',5)
        tube([face(s*(1.88+4.54*j/14),-16.54+.58*sin(pi*j/14)+.58*j/14,.56) for j in range(15)],
             [.11+.57*sin(pi*j/14) for j in range(15)],bark,'Carving',6)

    # The kohl centre and reflected bronze give the forehead a third
    # focal point without putting visible eyeballs into the empty orbits.
    ell(face(0,14.55,.17),(.84,1.59,2.45),ink,'Carving',10,5)
    for s in (-1,1):
        for i in range(3):
            r=.79-.16*i
            ell(face(s*(2.95+i*2.24),15.14+1.13*i,.23),(r,r,r),bark,'Carving',6,3)
        # Remnants of a vermilion curl along the cheekbone.
        scroll=[(10,-6),(14,-8.2),(18,-9.3),(22,-8.7),(23,-6.5),(21,-5.9),(20,-7)]
        smooth([face(s*a,z,.36) for a,z in scroll],
               [.09,.37,.56,.64,.73,.48,.11],red,'Lacquer',5,3)

    def grin(u,v):
        t=2*u-1
        y=13.9*t
        z=smile(t)
        return face(y,z+(v-.5)*(5.67-5.48*t*t),.65+.43*(1.-t*t))
    panel(grin,44,5,ink,'Carving')
    for top in (0,1):
        def vermilion(u,v):
            _,y,z=grin(u,top)
            h=max(.008,sin(pi*u))**.77
            z+=v*h*((1.48+1.32*bell(abs(y)-3.1,2.3)) if top else -2.46)
            return face(y,z,.3+(1-v)*(.58+1.85*h)+h*sin(pi*v)*(.74 if top else 1.37))
        panel(vermilion,46,6,lambda i:blend(bark,red,.85-.68*abs((i%46)/23-1)+.14*sin(i%46*1.4)),flip=not top)
        tube([vermilion(i/40,0) for i in range(41)],.19,ink,'Carving',5)
    for side in (-1,1):
        _,y,z=grin(1 if side>0 else 0,.5)
        tube([face(y+side*2.54*t,z+2.1*t+1.12*t*t,.42) for t in (0,.2,.4,.6,.8,1)],
             [.55,.44,.31,.19,.11,.06],bark,'Carving',5)


def shards():
    # Broken white ground with exposed high and low edges. The longest split
    # travels diagonally through the brow, stopping short of the other eye.
    paths=[
        (1.02,[(-25,22),(-21,17),(-17,17),(-14,14),(-11,15),(-10,12),
               (-6,11),(-5,9),(-1,9),(1,5),(4,4),(4,1),(7,-1)]),
        (.69,[(-14,14),(-13,17),(-10,19),(-9,24)]),
        (.63,[(-5,9),(-6,6),(-10,5),(-12,1)]),
        (.58,[(-1,9),(2,11),(1,13),(5,15),(6,18)]),
        (.58,[(-21,17),(-25,13),(-27,12),(-28,9),(-31,8)]),
        (1.16,[(22,23),(21,16),(19,14),(22,9),(20,6),(24,3)]),
        (.49,[(21,16),(24,18),(30,16)]),
        (2.24,[(-35,3),(-31,-3),(-27,-4),(-26,-9),(-22,-10),(-23,-13),(-18,-13),(-16,-17),(-15,-22)]),
        (.64,[(-31,-3),(-29,-9),(-30,-11),(-26,-14),(-28,-20)]),
        (.54,[(-23,-13),(-25,-19),(-22,-23),(-22,-26),(-19,-27)]),
        (.53,[(-22,-10),(-18,-7),(-14,-8),(-13,-6)]),
        (1.12,[(34,8),(31,5),(30,-2),(27,-5),(28,-10),(24,-12),(26,-16),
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
    for y,z,w,h,n in [(-13,15,4.,3.,11),(-5,11,3.,2.7,6),(3,6,2,2.1,5),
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
    """Tight cylindrical ferrule. All repoussé follows the continuous cap."""
    def brow(a):
        return 14.8+9.4*cos(a)-1.65*cos(5*a)-.9*sin(2*a)

    def crown(a,z,k=0):
        # The hidden rear of the crown retreats towards the bearing as it
        # rises. Keep its back inside the previous clearance envelope.
        h=max(0.,z-26.)
        radius=42.64-.133*h-.00084*h*h+k
        return (-4.2-.129*h+radius*cos(a),radius*sin(a),z)

    def mount(a,h,k=0):
        return crown(a,brow(a)+h,k)

    def row(fn):
        return [fn(tau*i/64) for i in range(64)]

    def border(fn,w,c):
        path=row(fn)
        tube(path+[path[0]],w,c,'Bronze',6,True)

    rings=[]
    for h,k in ((0,-3.1),(0,.41),(1.7,.63),(3.3,.34),(4.2,-.35),(9,-.41),
                (10,.43),(11.8,.48),(12.2,-.42)):
        rings.append(row(lambda a:mount(a,h,k)))
    for z,k in ((41,-.25),(48,-.31),(51,-.27),(52,.63),(53,.71),(54,-.8),
                (57,-.8),(58,.24),(59,.16),(60,-1.5),(61,-4.5),(62,-6.8),
                (64,-10.1),(66,-15.),(67,-19.),(70,-22.),(71,-23.)):
        rings.append(row(lambda a:crown(a,z,k)))

    def tarnish(i):
        level,j=divmod(i,64)
        t=j*tau/64
        grain=.24*sin(22*t+cos(level))+.21*sin(4*level+17*t)
        if level in (1,2,6,12,16):
            return blend(bronze,edge,.51+grain)
        if level>=19:
            return blend(bark,ink,.56+grain)
        dark=blend(oxide,bark,.45+.25*cos(7*t))
        return blend(dark,bronze,.27+.44*grain)
    solid(rings,tarnish,'Bronze')
    for h,k,w,c in ((0,.63,1.,edge),(2.61,.88,.48,gold),(9.91,.7,.91,bronze),
                    (11.45,.73,.45,edge)):
        border(lambda a:mount(a,h,k),w,c)
    for z,k,w,c in ((51.6,.45,.87,edge),(53.6,.61,.47,gold),(58.7,.28,1.14,bronze),
                    (60.1,-.41,.65,edge),(63.,-7.35,.85,oxide),(67.,-18.,1.13,bronze)):
        border(lambda a:crown(a,z,k),w,c)

    # Curled copper wire and tiny rivets laid into the sunken lower channel.
    for i in range(24):
        a=i*tau/24
        for s in (-1,1):
            tube([mount(a+s*.127*t,4.15+4.32*(1-cos(t*pi))*.5,.38)
                  for t in (0,.25,.5,.75,1.)],
                 [.49,.7,.86,.58,.38],bronze if i%5 else oxide,'Bronze',5)
        ell(mount(a,7.44,.66),(.75,.75,1.03),edge,'Bronze',6,3)

    # Shallow chased palmettes, confined to the middle register. The central
    # ridges are burnished. Outer edges fade into the dark cast background.
    for i in range(12):
        a=tau*i/12
        def field(u,v,k):
            t=a+.255*u
            base=brow(t)+11.7
            return crown(t,base+(51.9-base)*v,k)

        def petal(u,v):
            q=2*u-1
            w=.29*(.025+sin(pi*v)**.87)*(1.2-.49*v)
            return field(q*w,.01+.96*v,.19+2.43*(1-abs(q)**.8)*sin(pi*v))

        def chased(j):
            v,u=divmod(j,6)
            c=(oxide,bronze,edge,bronze,bark,bronze)[u]
            return blend(c,edge,.16+.14*cos(.57*v+i))
        panel(petal,6,10,chased,'Bronze')
        for s in (-1,1):
            curl=[(.04,.12),(.45,.17),(.82,.36),(.79,.59),(.47,.59),(.46,.43),(.59,.44)]
            smooth([field(s*u,v,.61) for u,v in curl],
                   [.42,1.07,1.2,1.,.91,.71,.19],edge if i%4 else bronze,'Bronze',6,3)
            tip=[(.12,.55),(.34,.77),(.85,.84),(1.,1.)]
            smooth([field(s*u,v,.41) for u,v in tip],[.32,1.06,.94,.18],bronze,'Bronze',5,3)
        tube([field(0,t,.44+2.42*sin(pi*t)) for t in (.05,.21,.35,.5,.65,.79,.95)],
             [.14,.29,.45,.57,.49,.34,.11],gold,'Bronze',5)

    # A single hanging lotus setting over the brow. The lower bead stops
    # short of the painted forehead, leaving the black urna clearly visible.
    for s in (-1,1):
        smooth([mount(s*a,h,k) for a,h,k in
                ((0,-4.,1.38),(.107,1.,2.01),(.151,6.3,2.43),(.103,11.4,2.04),
                 (0,16.8,1.68))],[.63,1.12,1.34,1.22,.49],edge,'Bronze',7,4)
        smooth([mount(s*a,h,k) for a,h,k in
                ((.123,1.3,1.2),(.226,4.8,1.41),(.261,8.5,1.2),(.194,11.,1.01))],
               [.18,.87,.84,.23],bronze,'Bronze',6,3)
        for j in range(1,4):
            a=s*j*tau/12
            ell(mount(a,5.9,1.),(1.83,1.83,2.71),edge,'Bronze',8,4)
            ell(mount(a,5.9,1.98),(1.43,1.43,2.14),jade,'Lacquer',8,4)
    ell(mount(0,6.1,1.91),(2.4,4.52,7.09),bronze,'Bronze',14,7)
    ell(mount(0,6.1,3.04),(2.32,3.7,6.15),jade,'Lacquer',14,8)
    ell(mount(0,-3.27,1.76),(1.15,1.41,1.68),gold,'Bronze',8,5)


def build():
    joint('XianyinMask',(0,0,0))
    face_shell()
    makeup()
    shards()
    flaking()
    diadem()
    chimes()
