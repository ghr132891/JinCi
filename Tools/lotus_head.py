"""The lotus crown, panel 23 of the JinCi FigJam.

Closed eyes, parted hair and a tall branching diadem follow the silhouette
in the board. Layered flames, calyx drops and a rolled aureole are game-specific details.
All dimensions are in unscaled centimetres, facing +X. Keep the head a
single mesh on the existing animated neck axis.
"""
from regalia_head import spline
from functools import lru_cache
from math import sin, cos, sqrt, pi, tau, radians
import pilgrim_shapes as geo
from pilgrim_shapes import joint, colour, solid, ell, tube, smooth, circ, braid
from yijiang_head import (metal, ink, skin, light, gold, gild, bronze, shadow,
                          skin_gold, cheek, deep, black, locks, crest,
                          wine, mix, bell, surface, tresses)


@lru_cache(maxsize=2048)
def outline(z):
    # Height, front edge, rear edge, half width. Extend the ramus beneath
    # the earlobe, sweeping the chin back towards the throat.
    return spline([(471.,23.75,22.2,1.7),(471.6,25.85,17.7,5.3),
                   (472.9,27.56,12.1,8.71),(474.6,28.41,5.52,11.12),
                   (476.9,28.67,-3.1,13.74),(480.,28.94,-11.87,16.34),
                   (484.7,29.42,-16.5,19.28),(490.5,29.97,-20.3,22.03),
                   (496.,30.24,-22.88,23.47),(501.,30.27,-24.71,24.95),
                   (506.8,30.05,-25.9,25.3),(514.,30.29,-26.13,25.47),
                   (521.,30.12,-25.3,25.31),(528.,28.13,-25.,24.91),
                   (534.,25.5,-24.,23.3),(541.,18.1,-18.1,17.5),
                   (546.,7.4,-9.4,8.),(547.,2.,-4.,3.)],z)


@lru_cache(maxsize=2048)
def dorsum(z):
    # Roll the nasal tip into the spine without pinching the alae.
    return spline([(489.,.1,2.3),(490.3,2.54,2.11),(491.7,6.75,2.99),
                   (493.4,7.41,3.14),(494.5,7.62,3.36),(496.3,7.09,3.19),
                   (500.,5.77,3.08),(505.,3.88,3.64),(509.4,2.45,4.26),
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
    orbit=-2.31*bell(a-10.21,7.12)*bell(z-507.05,5.35)
    orbit+=1.08*bell(a-10.24,7.41)*bell(z-512.13-.17*(a-10),3.08)
    orbit+=1.81*bell(a-11.08,5.98)*bell(z-505.37-.125*(a-10),3.04)
    orbit+=.65*bell(a-10.49,5.13)*bell(z-501.53-.175*(a-10),1.74)
    orbit-=.58*bell(a-20.,4.51)*bell(z-508.,5.91)
    malar=2.24*bell(a-14.68,8.04)*bell(z-499.24,6.52)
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
        socket=.26*bell(a-11.,7.62)*bell(z-506.6,4.8)
        hollow=.22*bell(a-4.,3.77)*bell(z-491.16,1.47)
        hollow+=.23*bell(a,7.02)*bell(z-480.58,1.63)+.13*bell(a-8.67,2.81)*bell(z-485.,2.1)
        hollow+=.16*bell(a,.94)*bell(z-488.26,1.42)
        k=.21*bell(z-527.,6.)+.13*bell(z-472.,2.81)+.12*bell(z-489.,5.97)*bell(a-14.,5.01)
        return mix(mix(skin_gold,cheek,.24*bell(z-498.,5.6)*bell(a-15.,6.61)),
                   shadow,k+(socket+hollow)*min(1.,max(0.,.064*x)))
    solid(rings,lambda i:complexion,skin)

    for s in (-1,1):
        def edge(u):
            return s*(4.61+14.09*u),504.32+1.29*u-1.58*sin(pi*u)
        for upper in (True,False):
            def lid(u,v):
                y,z=edge(u)
                f=max(.009,sin(pi*u))**.71
                z+=f*v*(4.87 if upper else -3.16)
                d=.025+f*(.81*(1.-v)**1.65+(.68 if upper else .072)*sin(v*pi)*(1-v))
                return point(y,z,d)
            def dye(i):
                f=sin(pi*((i%36)+.5)/36)
                v=(i//36)/8
                return mix(shadow,skin_gold,.68+(.23*f*sin(v*pi)+.095*v if upper else .28*v))
            surface(lid,36,9,dye,skin,upper==(s<0))
            if upper:
                tube([lid(i/32,.813) for i in range(33)],
                     [.021+.052*sin(pi*i/32) for i in range(33)],bronze,skin,5)
        tube([point(*edge(i/38),.078+.83*sin(pi*i/38)**.71) for i in range(39)],
             [.026+.255*sin(pi*i/38)**.76 for i in range(39)],deep,metal,6)
        def brow(u,v):
            a=4.38+15.82*u
            f=max(.006,sin(pi*u))**.68
            z=512.12+.53*u+2.63*sin(2.81*u)+(v-.5)*f*(2.52-1.68*u)
            return point(s*a,z,.054+.19*f*sin(pi*v))
        surface(brow,32,6,lambda i:mix(deep,bronze,.14+.59*(1.-sin(pi*((i%32)+.5)/32))),metal,s<0)
        tube([brow(i/28,.31) for i in range(29)],
             [.023+.066*sin(pi*i/28) for i in range(29)],deep,metal,5)
        def nostril(u,v):
            y=1.62+3.38*u
            z=490.94+.48*sin(pi*u)+.33*u+v*(.051+.49*sin(pi*u))
            return point(s*y,z,.13)
        surface(nostril,20,4,lambda i:mix(shadow,deep,(i//20)/3),skin,s<0)
    def seam(t):
        return 484.89+.21*t*t+.17*bell(abs(t)-.293,.22)-.078*bell(t,.19)
    for upper in (True,False):
        def lip(u,v):
            t=u*2.-1.
            k=max(.003,1.-t*t)**1.44
            z=seam(t)+v*k*(1.7+.5*bell(abs(t)-.33,.227) if upper else -2.42)
            return point(8.14*t,z,.061+k*(1.11*(1.-v)**1.24+(.82 if upper else .97)*sin(pi*v)))
        def tone(i):
            return mix(colour('995734'),skin_gold,(.12 if upper else .26)+.25*(i//52)/9)
        surface(lip,52,10,tone,skin,not upper)
    tube([point(8.14*t,seam(t),.12+1.12*max(.003,1.-t*t)**1.44) for t in [i/24 for i in range(-24,25)]],
         [.037+.173*sin(pi*i/48) for i in range(49)],deep,metal,6)

    # An open halo below the hair part. Let the brow show through the cut.
    circ(31.51,0,521.76,2.63,3.18,.55,gold,n=24)
    tube([(31.39,0,524.8),(31.39,0,522.5)],.36,gold,metal,6)
    ell((31.39,0,521.76),(.84,1.39,1.89),gild,metal,12,7)
    ell(point(0,517.84,.43),(.51,.65,.79),light,metal,10,6)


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
        # Gilt calyx drop. Folds wrap the old pendant and lift off the
        # dome at different heights to leave a thin scalloped shadow.
        for j in range(7):
            a=j*tau/7
            def petal(u,v):
                t=(u-.5)*.91*max(.013,sin(pi*v))**.62
                z=453.4+11.5*v
                r=spline([(453.4,1.03),(455.,2.66),(458.,4.06),(461.,3.65),(464.9,1.88)],z)[0]
                r+=.55*sin(pi*v)*sin(pi*u)
                return 11+r*cos(a+t),s*28+r*sin(a+t),z
            surface(petal,5,7,lambda i: gold if i%5 in (1,2,3) else bronze,metal)
            tube([petal(.5,i/8) for i in range(9)],[.044+.15*sin(pi*i/8) for i in range(9)],light,metal,5)
        braid(11,s*28,464.8,2.12,2.12,.49,gild,metal,n=16)
        for sign in (-1,1):
            p=side([(10,28,484.),(10,28+sign*2.31,481.),(10,28+sign*2.75,475.4),
                    (10.76,28+sign*2.23,469.1),(11,28,464.)])
            smooth(p,[.17,.26,.31,.24,.16],gold,metal,5,3)
            for i,r in [(1,.52),(2,.89),(3,.7)]:
                ell(p[i],(r,r,1.72*r),light if i!=2 else gold,metal,8,5)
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
        ell(band(a,6.1,1.98),(1.35,1.35,1.53),gild if i%4 else bronze,metal,7,4)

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

    # The centre is an overlapping flame. Two subsidiary standards lean
    # into narrow stalks and the outermost sprigs bend away from the face.
    # Hollow spans separate the three different silhouettes at play scale.
    def flame(loc,knots,shade,steps=15):
        rows=[]
        for i in range(steps+1):
            z=knots[0][0]+(knots[-1][0]-knots[0][0])*i/steps
            x,w,d=spline(knots,z)
            w=max(.062,w)
            rows.append([loc(x+u*w,z,d+v*w) for u,v in
                         [(0,.61),(.45,.32),(.84,.11),(1,.16),(.89,-.12),
                          (0,-.34),(-.89,-.12),(-1,.16),(-.84,.11),(-.45,.32)]])
        solid(rows,lambda i: (shade,gild,gold,bronze,bronze,bronze,bronze,gold,gild,shade)[i%10],metal)
        tube([p[0] for p in rows],[.05+.33*sin(pi*i/steps) for i in range(steps+1)],light,metal,5)

    for j in range(-2,3):
        k=abs(j)
        a=j*(.718 if k==1 else .686)
        width=(1.,.72,.59)[k]
        sign=1 if j>0 else -1

        def loc(x,z,d=0.):
            u=z/80.
            r=33.5+d+(1.,10.,31.)[k]*u+3.74*sin(pi*u)-.009*x*x
            l=x*width+sign*(0.,6.9,12.)[k]*u**1.47
            return 1.81+r*cos(a)-l*sin(a),r*sin(a)+l*cos(a),538.+z

        for side in (-1,1):
            def arc(path,r,c,d=0.,n=6,steps=3):
                smooth([loc(side*x,z,d) for x,z in path],[v*width for v in r],c,metal,n,steps)
            # Lower S-scroll and folded lip, pressed over a shadow undercut.
            path=[(0,2),(8,7.1),(13.9,14.8),(14.96,23.11),(11.21,28.67),
                  (5.6,28.25),(3.3,23.57),(6.51,21.02),(9.05,22.78),(8.1,24.87)]
            arc(path,[3.25,3.12,2.69,2.17,1.96,1.68,1.4,1.07,.84,.25],gild,.61,8)
            arc(path,[.64,.77,.71,.56,.49,.39,.34,.27,.14,.041],light,2.31,5)
            blade(loc,2.4*side,9.,13.51*side,8.74,3.05*width,2.57,bronze)
            arc([(10.,10.),(17.,15.),(19.,21.),(17.9,26.1),(20.,31.1)],
                [1.14,1.53,1.12,.94,.41],gold,-.89)
            ell(loc(side*20,31.1,-.89),(.91,.91,1.18),light,metal,7,4)
            if k==0:
                # Three contours frame each twist, catching light on
                # different edges as the statue bows below the pillar.
                p=[(.1,13.),(2.5,24.),(9.6,32.3),(14.1,44.),(10.6,55.),
                   (6.7,62.),(7.2,69.7)]
                arc(p,[2.71,2.06,2.21,2.07,1.81,.97,.34],bronze,-1.96,7)
                arc(p,[1.13,.92,.96,.91,.73,.51,.24],gold,-.55)
                flame(loc,[(20.,.11*side,.21,2.13),(31.,4.82*side,2.4,2.74),
                           (40.,10.4*side,3.24,3.6),(48.,10.51*side,1.83,3.7),
                           (55.,6.76*side,.09,3.81)],gold)
                arc([(10.2,30.),(16.,34.),(18.44,40.),(17.41,46.),(15.11,47.8)],
                    [1.79,1.92,1.34,.95,.36],gold)
                blade(loc,13.1*side,32.,7.86*side,14.22,2.25,1.16,bronze)
                blade(loc,4.46*side,50.,5.54*side,11.17,2.66,2.,gild)
                ell(loc(7.2*side,69.7,-.81),(1.13,1.13,1.56),gold,metal,9,4)
            else:
                # Forked sun sprays. Narrower inner branch ends lower,
                # allowing the dark gap to show from a low viewing angle.
                out=side==sign
                tip=(59. if k==1 else 49.) if out else (50. if k==1 else 38.)
                reach=(17. if k==1 else 21.) if out else (7. if k==1 else 12.)
                p=[(0,12.),(4.34,24.),(11.5,31.),(12.,tip*.85),(reach,tip)]
                arc(p,[2.42,1.92,2.11,1.39,.39],gild,-.63)
                arc(p,[.95,.77,.91,.54,.22],light,.37,5)
                blade(loc,reach*side,tip-2.,-3.1*side,7.1,1.71,.01,gold)
                ell(loc(reach*side,tip,-.29),(1.57,1.57,1.91),gold,metal,9,5)
                if out:
                    arc([(11.,25.),(18.,30.),(21.,36.),(19.,39.),(16.,37.),(17.,35.)],
                        [1.62,1.93,1.56,1.22,1.04,.27],gold,.88)
                    blade(loc,19.*side,31.,8.04*side,13.64,2.44,1.41,gild)
                else:
                    blade(loc,6.*side,26.,7.1*side,10.,2.38,1.41,gild)
        if k==0:
            flame(loc,[(6.,0.,.5,3.),(17.,-.21,4.9,4.),(27.,-1.2,3.4,3.56),
                       (36.,1.6,4.89,3.57),(44.,.3,3.2,3.),(51.,-3.,.21,2.7)],bronze,22)
            flame(loc,[(42.,-.8,.23,1.),(50.,.3,3.9,1.64),(59.,-1.9,3.42,1.7),
                       (68.,.3,2.7,1.74),(78.,0.,.12,1.8)],gold,22)
            ell(loc(0.,78.6,1.8),(1.57,1.57,1.92),gold,metal,10,6)
            circ(39.18,0,558.46,4.62,5.52,.62,gold,n=22)
        else:
            h=61.3 if k==1 else 47.7
            flame(loc,[(9.,0.,.14,2.),(19.,2.*sign,3.92,2.31),(30.,-2.*sign,2.96,1.06),
                       (h*.79,2.*sign,3.64,1.19),(h,-2.26*sign,.06,1.1)],gild,20)
        # Recessed boss, fluted rim and one small dark enamel inlay.
        r=4.82*width
        ell(loc(0.,6.3,4.72),(r,r,r*1.24),gold,metal,12,7)
        ell(loc(0.,6.3,4.72+.85*r),(.32*r,.48*r,.62*r),wine if not k else bronze,metal,10,6)
        tube([loc(4.67*cos(i*tau/24),6.3+4.62*width*sin(i*tau/24),5.38)
              for i in range(25)],.61,gild,metal,6,True)
        for i in range(9):
            t=i*tau/9
            ell(loc(4.65*cos(t),6.3+4.61*width*sin(t),5.62),(.82,.82,.95),light,metal,7,4)

    # Return the flared combs above the temples into a short back crown.
    for i in range(-3,4):
        a=pi+i*.419
        h=19.+6.*(i%2)+3.*cos(a*3.)
        for s in (-1,1):
            def loc(x,z,d=0.):
                return band(a+x/35.,12.+z*h/35.,1.47+.13*z+d)
            p=[loc(x*s,z) for x,z in [(0,0),(6,7.4),(7.7,14.8),(5.76,22.),(2.1,27.),(.31,34.76)]]
            smooth(p,[1.74,1.71,1.37,1.16,1.08,.26],gild,metal,6,3)
            blade(loc,0,1.32,5.19*s,9.,1.98,1.23,bronze,6)
        smooth([loc(0.,z,d) for z,d in [(0.,0.),(8.,.37),(17.,1.1),(26.,1.1),(34.9,.71)]],
               [1.24,.92,.76,.82,.94],bronze,metal,6,3)
        blade(loc,0.,12.,0.,19.6,2.66,1.71,gild,8)
        ell(loc(0.,34.91,.71),(1.61,1.61,1.95),gold,metal,8,4)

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
        tube([(17.88,s*35.7,523.46),(17.88,s*35.7,520.16)],.42,gold,metal,6)
        ell((17.88,s*35.7,519.),(1.76,2.19,2.78),gild,metal,10,6)
        for z,r,c in [(514.21,.94,gild),(512.56,1.12,light),(510.66,.81,gold)]:
            ell((17.71,35.7*s,z),(r,r,r*1.17),c,metal,8,5)
        p=side([(34.21,.0,544.),(34.21,7.4,538.9),(32.41,14.34,534.81),
                (29.12,19.65,533.31),(27.6,21.14,536.)])
        smooth(p,[1.14,1.38,1.19,.74,.12],gold,metal,6,3)
    smooth([(35.,0.,546.),(35.,0.,537.),(33.18,0.,531.),(31.16,0.,526.),(30.51,0.,523.11)],
           [1.45,1.96,2.05,1.26,.081],gold,metal,8,3)
    ell((34.89,0.,531.),(1.29,1.68,2.16),gold,metal,9,6)

def incline():
    # Keep the root of the nape seated when the gameplay nod is added.
    for i,(x,y,z) in enumerate(geo.verts):
        # Keep the tip inside the original low-angle full portrait. Taper
        # the spires together above the fillet so their bases still meet.
        z-=.135*max(0.,z-546.)
        y*=1.-.00072*max(0.,z-540.)
        a=radians(3.45)*min(1.,max(0.,(z-446.)/24.))
        geo.verts[i]=(x*cos(a)+(z-465.)*sin(a),y,465.+(z-465.)*cos(a)-x*sin(a))


def build():
    joint('YiVisage',(0,0,0))
    portrait()
    hair()
    crown()
    incline()
