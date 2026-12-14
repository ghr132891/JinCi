"""Gilded apparition, panel 23 of the JinCi FigJam.

Closed eyes, parted hair and a tall branching diadem follow the silhouette
in the board. Cast seed pods, scrolls and cabochons are new embellishments.
All dimensions are in unscaled centimetres, facing +X. Keep the head a
single mesh on the existing animated neck axis.
"""
from functools import lru_cache
from math import sin, cos, sqrt, pi, tau, radians
import pilgrim_shapes as geo
from pilgrim_shapes import joint, colour, solid, loom, ell, tube, smooth, circ, braid
from yijiang_head import (metal, ink, skin, light, gold, gild, bronze, shadow,
                          skin_gold, cheek, deep, black, locks, crest, jade,
                          wine, mix, bell, surface, tresses)


def spline(rows,z):
    i=0
    while i+2<len(rows) and z>rows[i+1][0]:
        i+=1
    a,b,c,d=rows[max(0,i-1)],rows[i],rows[i+1],rows[min(len(rows)-1,i+2)]
    dz=c[0]-b[0]
    t=min(1.,max(0.,(z-b[0])/dz))
    return [b[k]+(c[k]-b[k])*t*t*(3.-2.*t)+dz*t*(1.-t)*
            ((1.-t)*(c[k]-a[k])/(c[0]-a[0])-t*(d[k]-b[k])/(d[0]-b[0]))
            for k in range(1,len(a))]


@lru_cache(maxsize=2048)
def outline(z):
    # Height, front edge, rear edge, half width. Extend the ramus beneath
    # the earlobe, sweeping the chin back towards the throat.
    return spline([(471.,23.75,22.2,1.7),(471.6,25.85,17.7,5.3),
                   (472.9,27.56,12.1,8.71),(474.6,28.41,5.52,11.42),
                   (476.9,28.67,-3.1,13.27),(480.,28.94,-11.87,15.53),
                   (484.7,29.42,-16.5,18.51),(490.5,29.97,-20.3,21.55),
                   (496.,30.24,-22.88,23.47),(501.,30.27,-24.71,24.95),
                   (506.8,30.05,-25.9,25.3),(514.,30.29,-26.13,25.47),
                   (521.,30.12,-25.3,25.31),(528.,28.13,-25.,24.91),
                   (534.,25.5,-24.,23.3),(541.,18.1,-18.1,17.5),
                   (546.,7.4,-9.4,8.),(547.,2.,-4.,3.)],z)


@lru_cache(maxsize=2048)
def dorsum(z):
    # Roll the nasal tip into the spine without pinching the alae.
    return spline([(489.,.1,2.3),(490.3,2.54,2.11),(491.7,6.75,2.99),
                   (493.4,8.01,3.08),(494.5,8.45,3.08),(496.3,7.89,2.96),
                   (500.,6.56,2.92),(505.,4.17,3.47),(509.4,2.45,4.26),
                   (513.9,1.26,5.36),(520.,0.,6.)],z)


@lru_cache(maxsize=50000)
def relief(a,z):
    nose=0.
    if 489.<z<520.:
        h,w=dorsum(z)
        nose=h*bell(a,w)*min(1.,(z-489.)*.74,(520.-z)*.48)
    ala=3.03*bell(a-4.28,1.88)*bell(z-492.55,2.1)
    ala+=.71*bell(a-3.45,1.13)*bell(z-494.42,1.96)
    ala-=.51*bell(a-6.31,.85)*bell(z-492.88,2.82)
    ala-=.46*bell(a-3.41,1.59)*bell(z-491.19,.67)
    nose+=.49*bell(a,1.19)*bell(z-491.05,1.36)
    orbit=-3.17*bell(a-10.21,7.12)*bell(z-507.05,5.35)
    orbit+=1.39*bell(a-10.24,7.41)*bell(z-512.13-.17*(a-10),3.08)
    orbit+=2.32*bell(a-11.08,5.98)*bell(z-505.37-.125*(a-10),3.04)
    orbit+=.31*bell(a-10.49,5.13)*bell(z-501.53-.175*(a-10),1.74)
    orbit-=.58*bell(a-20.,4.51)*bell(z-508.,5.91)
    malar=1.87*bell(a-14.68,8.04)*bell(z-499.24,6.52)
    malar-=.58*bell(a-15.82,5.24)*bell(z-489.23,5.51)
    mouth=2.19*bell(a,8.22)*bell(z-485.45,4.83)
    mouth+=.35*bell(a-1.38,.87)*bell(z-488.81,1.81)
    mouth-=.18*bell(a,.94)*bell(z-488.67,1.69)
    mouth-=.63*bell(a-8.68,1.54)*bell(z-485.13,1.62)
    chin=.79*bell(a,6.74)*bell(z-476.47,3.67)
    chin-=.65*bell(a,5.68)*bell(z-480.69,1.69)
    return nose+ala+orbit+malar+mouth+chin


def point(y,z,d=0.):
    x,r,w=outline(z)
    return x+.5*(x-r)*(sqrt(max(.0,1.-(y/w)**2))-1.)+relief(abs(y),z)+d,y,z


def portrait():
    # Concentrate cross sections in the transition from nose to mouth.
    angles=[1.18*i/62 for i in range(-62,62)]
    angles.extend(1.18+(tau-2.36)*i/26 for i in range(26))
    levels=[471.,471.6,472.3,472.94,473.7,474.6,475.6,476.7,477.8,479.,480.]
    levels.extend(480.4+i*.359 for i in range(47))
    levels.extend(497.15+i*.521 for i in range(35))
    levels.extend([515.53,516.7,518.2,520.,522.,524.,526.,529.,532.,536.,541.,545.,547.])
    rings=[]
    for z in levels:
        x,r,w=outline(z)
        rings.append([(.5*(x+r+(x-r)*cos(a))+min(1.,max(0.,cos(a)*3.))*
                       relief(abs(w*sin(a)),z),w*sin(a),z) for a in angles])
    def complexion(x,y,z):
        a=abs(y)
        socket=.34*bell(a-11.,7.62)*bell(z-506.6,4.8)
        hollow=.22*bell(a-4.,3.77)*bell(z-491.16,1.47)
        hollow+=.23*bell(a,7.02)*bell(z-480.58,1.63)+.13*bell(a-8.67,2.81)*bell(z-485.,2.1)
        hollow+=.16*bell(a,.94)*bell(z-488.26,1.42)
        k=.21*bell(z-527.,6.)+.13*bell(z-472.,2.81)+.12*bell(z-489.,5.97)*bell(a-14.,5.01)
        return mix(mix(skin_gold,cheek,.24*bell(z-498.,5.6)*bell(a-15.,6.61)),
                   shadow,k+(socket+hollow)*min(1.,max(0.,.064*x)))
    solid(rings,lambda i:complexion,skin)

    for s in (-1,1):
        def edge(u):
            return s*(4.78+13.61*u),504.16+1.7*u-1.92*sin(pi*u)
        for upper in (True,False):
            def lid(u,v):
                y,z=edge(u)
                f=max(.009,sin(pi*u))**.71
                z+=f*v*(4.48 if upper else -2.15)
                d=.061+f*(1.06*(1.-v)**1.41+(.745 if upper else .016)*sin(v*pi))
                return point(y,z,d)
            def dye(i):
                f=sin(pi*((i%36)+.5)/36)
                v=(i//36)/8
                return mix(shadow,skin_gold,.59+(.14*f*sin(v*pi) if upper else .25*v))
            surface(lid,36,9,dye,skin,upper==(s<0))
            if upper:
                tube([lid(i/32,.922) for i in range(33)],
                     [.023+.084*sin(pi*i/32) for i in range(33)],bronze,skin,5)
        tube([point(*edge(i/38),.094+1.09*sin(pi*i/38)**.71) for i in range(39)],
             [.034+.235*sin(pi*i/38)**.72 for i in range(39)],deep,metal,6)
        def brow(u,v):
            a=4.12+15.78*u
            f=max(.006,sin(pi*u))**.68
            z=511.37+1.58*u+2.82*sin(2.96*u)+(v-.5)*f*(2.14-1.32*u)
            return point(s*a,z,.09+.24*f*sin(pi*v))
        surface(brow,32,6,lambda i:mix(deep,bronze,.14+.59*(1.-sin(pi*((i%32)+.5)/32))),metal,s<0)
        tube([brow(i/28,.31) for i in range(29)],
             [.032+.112*sin(pi*i/28) for i in range(29)],deep,metal,5)
        def nostril(u,v):
            y=1.62+3.38*u
            z=490.94+.48*sin(pi*u)+.33*u+v*(.051+.49*sin(pi*u))
            return point(s*y,z,.13)
        surface(nostril,20,4,lambda i:mix(shadow,deep,(i//20)/3),skin,s<0)
    def seam(t):
        return 484.86+.59*t*t+.23*bell(abs(t)-.293,.21)-.14*bell(t,.174)
    for upper in (True,False):
        def lip(u,v):
            t=u*2.-1.
            k=max(.003,1.-t*t)**1.44
            z=seam(t)+v*k*(1.84+.72*bell(abs(t)-.291,.212) if upper else -2.53)
            return point(8.74*t,z,.061+k*(1.11*(1.-v)**1.24+(.82 if upper else .97)*sin(pi*v)))
        def tone(i):
            return mix(colour('995734'),skin_gold,(.17 if upper else .32)+.25*(i//52)/9)
        surface(lip,52,10,tone,skin,not upper)
    tube([point(8.74*t,seam(t),.12+1.12*max(.003,1.-t*t)**1.44) for t in [i/24 for i in range(-24,25)]],
         [.037+.173*sin(pi*i/48) for i in range(49)],deep,metal,6)
    ell(point(0,518.6,.11),(.67,1.26,1.75),gold,metal,10,7)
    ell(point(0,518.6,.61),(.49,.89,1.27),wine,ink,10,6)

def hair():
    tresses()
    for s in (-1,1):
        # Thin cuts track the parted locks around the temples. Avoid the
        # floating hairs of a live model on this cast bronze statue.
        def side(p):
            return [(x,s*y,z) for x,y,z in p]
        for j in range(6):
            u=j/5
            path=[(29.-u,1.4,525.9+6.*u),(29.+u,8.33,524.2+6.31*u),
                  (26.11,16.8,520.14+6.78*u),(20.4,23.5+u,516.65+6.8*u),
                  (15.9,26.4+u,512.12+7.84*u),(12.7,27.21+u,509.67+8.16*u),
                  (11.,26.6+u,507.+9.65*u)]
            smooth(side(path),[.09,.38,.45,.49,.45,.32,.04],mix(black,crest,.2+.12*j),ink,5,3)
        for i in range(4):
            k=i/3
            p=[(15.26+k,25.7,514.7),(14.16+k,26.3,509.5),
               (13.73+.3*k,26.35-k,504.21),(11.07+1.54*k,25.86-k,499.21),
               (9.21+2.8*k,24.66-k*2.5,493.6),(10.+1.56*k,21.67-k*.84,486.61+3.11*k)]
            smooth(side(p),[.19,.43,.58,.52,.34,.036],locks if i%2 else crest,ink,6,3)
        # A hanging bow and seed beads either side of each earring.
        for sign in (-1,1):
            p=side([(10,28,485.4),(10,28+sign*3.1,481.),(10,28+sign*3.67,474.4),
                    (10.76,28+sign*2.97,469.3),(11,28,464.)])
            smooth(p,[.18,.31,.33,.32,.19],gold,metal,5,3)
            for i,r in [(1,.71),(2,1.24),(3,.84)]:
                ell(p[i],(r,r,1.31*r),light if i!=2 else gold,metal,8,5)
            p=side([(11,28,465.),(11.6,28+sign*2.95,462.6),(12,28+sign*4.23,458.7),
                    (12,28+sign*2.75,455.3),(11,28,452.76)])
            smooth(p,[.21,.52,.46,.35,.18],light,metal,5,2)
        for j in range(3):
            path=side([(-9,25+j*1.65,499.),(-16-j,27+j*1.5,488.),(-23-j*2,30+j,465.),
                       (-23-j*3,39+j*2,438.),(-32-j*3,48+j*3,416.),(-37-j*3,51+j*3,388.),
                       (-37-j*3,49+j*2,374.),(-42-j*4,40+j*2,350.-3*j)])
            smooth(path,[1.,2.,2.75,2.37,1.87,1.11,.59,.044],locks,ink,7,3)
            smooth([(x+.67,y+s*1.35,z) for x,y,z in path[:6]],
                   [.08,.36,.5,.53,.37,.044],crest,metal,5,3)


def crown():
    # A compressed circlet supports open, individually angled blades.
    def band(a,h,d=0.):
        r=30.68+d+.132*h
        return 1.84+r*cos(a),r*sin(a),528.61+4.77*cos(a)+h-1.66*cos(4*a)
    solid([[band(i*tau/60,h,d) for i in range(60)] for h,d in
           [(.0,-1.2),(.74,.47),(3.1,1.),(5.3,.85),(8.4,1.02),(11.4,.95),(13.4,-.4)]],bronze,metal)
    for h,d,r,c in [(.32,.24,1.2,gold),(2.66,1.27,.49,gild),(9.96,1.24,.61,light),(12.49,.76,1.22,gild)]:
        tube([band(i*tau/56,h,d) for i in range(57)],r,c,metal,7,True)
    for i in range(32):
        a=i*tau/32
        p=[band(a+t*.089,6.1+2.86*sin(t*pi),1.63) for t in [-1.,-.5,0.,.5,1.]]
        smooth(p,.53,gold,metal,5,2)
        ell(band(a,6.1,1.98),(1.35,1.35,1.53),gild if i%4 else jade,metal,7,4)

    # Gadrooned spine, convex on the outer face and darker on the back.
    # The rolled edge catches a separate line of light in a grazing view.
    def blade(loc,x,z,dx,dz,w,d,tone,L=9):
        length=sqrt(dx*dx+dz*dz)
        rings=[]
        for i in range(L+1):
            t=i/L
            k=max(.029,sin(pi*t))**.79*(1.25-.49*t)
            cx=x+dx*t
            cz=z+dz*t
            ring=[]
            for u,v in [(0.,.6),(-.59,.22),(-1.,.06),(-.7,-.14),
                        (0.,-.19),(.7,-.14),(1.,.06),(.59,.22)]:
                f=-u*w*k/length
                ring.append(loc(cx+dz*f,cz-dx*f,d+w*k*v))
            rings.append(ring)
        solid(rings,lambda i:gold if i%8 in (1,6) else tone if i%8 in (0,7) else bronze,metal)
        tube([p[0] for p in rings],[.032+w*.098*sin(pi*i/L) for i in range(L+1)],light,metal,5)

    for j in range(-2,3):
        k=abs(j)
        a=j*(.746 if k==1 else .672)
        height=(79.,56.,46.)[k]
        width=(1.,.873,.661)[k]
        lean=(0,7.28,9.73)[k]*(1 if j>0 else -1)
        depth=(.42,9.73,21.74)[k]
        def loc(x,z,d=0.):
            u=z/80.
            r=33.5+d+depth*u+4.81*sin(pi*u)-.0105*x*x
            l=x*width+lean*u**1.72
            return 1.81+r*cos(a)-l*sin(a),r*sin(a)+l*cos(a),538.+height*u
        for side in (-1,1):
            def arc(path,r,c,d=0.,n=6,steps=3):
                smooth([loc(side*x,z,d) for x,z in path],[v*width for v in r],c,metal,n,steps)
            # Scrolls unfurl away from the centre. Leave a full opening
            # between the upper leaf cluster and the lower cabochon.
            path=[(0,2),(8,7.1),(13.2,14.8),(14.8,24.67),(10.9,30.27),
                  (4.6,29.12),(3.11,23.57),(7.14,21.63),(9.05,25.38),(7.08,25.51)]
            arc(path,[3.55,3.32,2.67,2.27,2.06,1.78,1.63,1.14,.77,.11],gild,.61,8,3)
            arc(path,[.79,.91,.77,.65,.54,.43,.39,.26,.16,.059],light,2.27,5,3)
            path=[(.13,12.),(1.39,25.),(5.3,34.87),(10.29,45.),(9.,55.16),
                  (4.11,62.12),(1.26,67.71),(.57,73.)]
            arc(path,[2.68,2.26,2.48,2.29,1.91,1.71,1.22,.61],bronze,-.35,7,3)
            arc(path,[1.01,.89,.81,.71,.79,.66,.48,.34],gold,1.23,6,3)
            # Each wing differs from the centre crest in curl and spread.
            bend=3.6*k
            path=[(7.,37.),(14.77,41.26),(18.1+bend*.55,49.8),(17.41+bend,58.),
                  (13.9+bend,61.44),(10.79+bend,59.61),(12.12+bend,56.63)]
            arc(path,[1.64,1.91,1.61,1.27,1.04,.88,.28],gold,.22)
            arc([(9,49),(6.6,44.74),(2.83,43.6),(.91,47.73),(3.1,49.97),(5.14,48.91),(4.62,47.34)],
                [1.14,1.29,1.11,.97,.84,.69,.27],gild,.68,6)
            # Branch down to the seed from the curling upper frond.
            arc([(.81,34.8),(1.8,38.11),(2.39,41.22),(3.36,43.96)],
                [.62,.78,.71,.69],gold,1.62)
            blade(loc,2.4*side,10.,13.51*side,8.74,3.56*width,2.57,bronze)
            blade(loc,8.83*side,29.,6.73*side,12.1,3.72*width,2.71,gild)
            blade(loc,(14.67+bend*.5)*side,42.,(5.22+bend*.29)*side,11.48,3.36*width,1.41,bronze)
            blade(loc,1.72*side,54.,(8.93+bend*.34)*side,13.88,3.11*width,1.26,gild)
            arc([(13.,13.),(18.96,18.2),(20.82,24.7),(18.19,30.4)],
                [1.29,1.24,.94,.26],gild)
            for x,z in [(18.19,30.4),(14.52+bend,61.53)]:
                ell(loc(x*side,z,.25),(1.44,1.44,1.63),light,metal,8,5)
            if k<2:
                # The flanking sprays rise at slightly different angles.
                path=[(10.8,18.5),(12.6,32.27),(16.3,47.64),
                      (14.48,59.4),(8.69,68.26),(5.73,72.18)]
                arc(path,[1.46,1.32,1.19,1.34,1.01,.38],bronze,-3.8)
                blade(loc,8.11*side,66.47,4.88*side,7.96,2.18*width,-3.39,bronze)
        blade(loc,0.,13.39,0.,26.02,4.72*width,2.36,bronze,12)
        blade(loc,0.,55.44,0.,24.56,4.12*width,1.83,gild,12)
        for z,d,r,c in [(6.3,4.21,5.92*width,gild),(6.3,7.,3.69*width,wine if j==0 else jade),
                        (40.6,2.,2.01*width,light),(79.68,2.14,1.86*width,gold)]:
            ell(loc(0.,z,d),(r,r,r*1.18),c,metal,11,6)
        for i in range(9):
            t=i*tau/9
            ell(loc(5.67*cos(t),6.3+5.97*sin(t),7.19),(1.12,1.12,1.42),light,metal,7,4)

    # Return the flared combs above the temples into a short back crown.
    for i in range(-3,4):
        a=pi+i*.419
        h=26.+9.*(i%2)+5.*cos(a*3.)
        for s in (-1,1):
            def loc(x,z,d=0.):
                return band(a+x/35.,12.+z*h/35.,1.47+.13*z+d)
            p=[loc(x*s,z) for x,z in [(0,0),(6,7.4),(7.7,14.8),(5.76,22.),(2.1,27.),(.31,34.76)]]
            smooth(p,[1.74,1.71,1.37,1.16,1.08,.26],gild,metal,6,3)
            blade(loc,0,1.32,5.19*s,9.,1.98,1.23,bronze,6)
        blade(loc,0.,12.,0.,19.6,2.66,1.71,gild,8)
        ell(loc(.0,34.91,.71),(1.61,1.61,1.95),gold,metal,8,4)

    for s in (-1,1):
        def side(pts):
            return [(x,s*y,z) for x,y,z in pts]
        path=[(27,21,537.),(26,26,531.),(21.61,32,525.),
              (14.,36.,523.4),(9.,37.,526.),(9.,36.44,530.7),(13.,36.,532.),
              (15.,35.,530.),(13.33,36.,528.12)]
        smooth(side(path),[2.78,2.63,2.18,2.17,1.78,1.33,1.14,.89,.14],gild,metal,7,3)
        smooth([(x+1.46,y,z+.13) for x,y,z in side(path)],
               [.86,.81,.86,.81,.74,.54,.32,.22,.041],gold,metal,6,3)
        for j in range(3):
            p=side([(11.-j*8,26,533),(.5-j*4,36.,536.),(-3.1-j*5,41+j,539.+j*3.1),
                    (-8-j*6,43,546.7+j*4.7),(-17.-j*8,37.4+j*3,549.7+j*5.7)])
            smooth(p,[1.51,2.82,3.12,2.67,.12],bronze,metal,7,3)
            smooth([(x+1.8,y,z+.81) for x,y,z in p],[.67,1.05,1.28,.82,.081],gold,metal,6,3)
            ell(p[-1],(1.61,1.61,2.31),light,metal,7,5)
        circ(17.7,s*35.7,519.,3.59,4.34,.94,gold,n=16)
        ell((17.88,s*35.7,519.),(2.26,2.77,3.34),wine,ink,10,6)
        for z,r,c in [(514.21,1.37,gild),(511.77,1.35,light),(508.17,2.4,gold),(505.4,.81,light)]:
            ell((17.71,35.7*s,z),(r,r,r*1.17),c,metal,8,5)
        p=side([(34.21,.0,544.),(34.21,7.4,538.9),(32.41,14.34,534.81),
                (29.12,19.65,533.31),(27.6,21.14,536.)])
        smooth(p,[1.14,1.38,1.19,.74,.12],gold,metal,6,3)
    smooth([(35.,0.,546.),(35.,0.,537.),(33.18,0.,531.),(31.16,0.,526.),(30.51,0.,523.11)],
           [1.45,1.96,2.05,1.26,.081],gold,metal,8,3)
    ell((34.89,0.,531.),(1.29,1.68,2.16),wine,ink,9,6)

def incline():
    # Keep the root of the nape seated when the gameplay nod is added.
    for i,(x,y,z) in enumerate(geo.verts):
        a=radians(3.45)*min(1.,max(0.,(z-446.)/24.))
        geo.verts[i]=(x*cos(a)+(z-465.)*sin(a),y,465.+(z-465.)*cos(a)-x*sin(a))


def build():
    joint('YiVisage',(0,0,0))
    portrait()
    hair()
    crown()
    incline()
