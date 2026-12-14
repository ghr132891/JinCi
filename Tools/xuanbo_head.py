"""Xuanbo. A gilded seated figure with closed eyes and a pierced, branching crown.

The outline, attitude and hanging ornaments are from the lower panel of
JinCi FigJam section 23. The leaf stalks, drop settings and stamped petals
are original casting details. Coordinates in cm, front +X.
"""
from regalia_head import spline
from functools import lru_cache
from math import sin, cos, sqrt, pi, tau, radians
import pilgrim_shapes as geo
from pilgrim_shapes import joint, colour, solid, ell, tube, smooth, circ, braid
from yijiang_head import (metal, ink, skin, light, gold, gild, bronze, shadow,
                          skin_gold, cheek, deep, black, locks, crest, jade,
                          wine, mix, bell, surface, tresses)


@lru_cache(maxsize=2048)
def outline(z):
    # Height, front edge, rear edge, half width. Extend the ramus beneath
    # the earlobe, sweeping the chin back towards the throat.
    return spline([(471.,23.75,22.2,1.7),(471.6,25.85,17.7,5.3),
                   (472.9,27.56,12.1,8.71),(474.6,28.36,5.52,10.75),
                   (476.9,28.58,-3.1,13.02),(480.,28.91,-11.87,15.85),
                   (484.7,29.46,-16.5,19.01),(490.5,29.98,-20.3,22.31),
                   (496.,30.26,-22.88,24.09),(501.,30.37,-24.71,25.26),
                   (506.8,30.05,-25.9,25.3),(514.,30.29,-26.13,25.47),
                   (521.,30.12,-25.3,25.31),(528.,28.13,-25.,24.91),
                   (534.,25.5,-24.,23.3),(541.,18.1,-18.1,17.5),
                   (546.,7.4,-9.4,8.),(547.,2.,-4.,3.)],z)


@lru_cache(maxsize=2048)
def dorsum(z):
    # Roll the nasal tip into the spine without pinching the alae.
    return spline([(489.,.1,2.3),(490.6,1.86,2.12),(491.84,5.38,2.86),
                   (493.65,6.81,3.36),(494.6,6.93,3.37),(496.4,6.42,3.25),
                   (500.,5.29,3.17),(505.,3.68,3.95),(509.4,2.21,4.67),
                   (513.9,1.13,5.48),(520.,0.,6.)],z)


@lru_cache(maxsize=50000)
def relief(a,z):
    nose=0.
    if 489.<z<520.:
        h,w=dorsum(z)
        nose=h*bell(a,w)*min(1.,(z-489.)*.74,(520.-z)*.48)
    ala=2.64*bell(a-4.1,1.79)*bell(z-492.89,2.04)
    ala+=.59*bell(a-3.24,1.23)*bell(z-494.51,1.84)
    ala-=.39*bell(a-6.0,.99)*bell(z-493.01,2.56)
    ala-=.33*bell(a-3.12,1.43)*bell(z-491.55,.69)
    nose+=.39*bell(a,1.19)*bell(z-491.51,1.36)
    # Keep a low ridge at the brow. Carry the highlight round the upper
    # lid and into the temple without a hard plane at the outer canthus.
    orbit=-2.07*bell(a-10.42,7.35)*bell(z-507.32,5.48)
    orbit+=.93*bell(a-10.47,7.48)*bell(z-511.68-.18*(a-10),3.44)
    orbit+=1.84*bell(a-11.06,6.32)*bell(z-505.49-.093*(a-10),3.21)
    orbit+=.56*bell(a-10.61,5.37)*bell(z-501.42-.115*(a-10),1.86)
    orbit-=.48*bell(a-20.,4.51)*bell(z-508.,5.91)
    malar=2.11*bell(a-14.32,8.24)*bell(z-499.,7.52)
    malar-=.36*bell(a-15.4,5.8)*bell(z-488.71,5.97)
    mouth=2.03*bell(a,8.42)*bell(z-485.37,5.21)
    mouth+=.26*bell(a-1.27,.92)*bell(z-488.94,1.84)
    mouth-=.13*bell(a,.91)*bell(z-488.71,1.64)
    mouth-=.31*bell(a-7.85,1.65)*bell(z-485.11,1.5)
    chin=.63*bell(a,6.83)*bell(z-476.72,3.92)
    chin-=.47*bell(a,5.83)*bell(z-480.44,1.74)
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
        hollow=.175*bell(a-4.,3.77)*bell(z-491.16,1.47)
        hollow+=.155*bell(a,7.02)*bell(z-480.58,1.63)+.09*bell(a-7.94,2.71)*bell(z-485.,2.1)
        hollow+=.102*bell(a,.94)*bell(z-488.26,1.42)
        k=.21*bell(z-527.,6.)+.13*bell(z-472.,2.81)+.12*bell(z-489.,5.97)*bell(a-14.,5.01)
        return mix(mix(skin_gold,cheek,.24*bell(z-498.,5.6)*bell(a-15.,6.61)),
                   shadow,k+(socket+hollow)*min(1.,max(0.,.064*x)))
    solid(rings,lambda i:complexion,skin)

    for s in (-1,1):
        def edge(u):
            return s*(4.84+13.64*u),504.12+.93*u-(1.42+.15*u)*sin(pi*u)
        for upper in (True,False):
            def lid(u,v):
                y,z=edge(u)
                f=max(.009,sin(pi*u))**.71
                z+=f*v*(5.32 if upper else -3.22)
                d=.025+f*(.79*(1.-v)**1.55+(.72 if upper else .081)*sin(v*pi)*(1.-.41*v))
                return point(y,z,d)
            def dye(i):
                f=sin(pi*((i%36)+.5)/36)
                v=(i//36)/8
                return mix(shadow,skin_gold,.68+(.23*f*sin(v*pi)+.095*v if upper else .28*v))
            surface(lid,36,9,dye,skin,upper==(s<0))
            if upper:
                tube([lid(i/32,.853) for i in range(33)],
                     [.021+.043*sin(pi*i/32) for i in range(33)],mix(bronze,skin_gold,.36),skin,5)
        tube([point(*edge(i/38),.078+.81*sin(pi*i/38)**.71) for i in range(39)],
             [.034+(.19+.105*i/38)*sin(pi*i/38)**.76 for i in range(39)],deep,metal,6)
        def brow(u,v):
            a=4.69+15.39*u
            f=max(.006,sin(pi*u))**.68
            z=511.86+.73*u+2.12*sin(2.88*u)+(v-.5)*f*(2.82-1.85*u)
            return point(s*a,z,.046+.17*f*sin(pi*v))
        surface(brow,32,6,lambda i:mix(deep,bronze,.14+.59*(1.-sin(pi*((i%32)+.5)/32))),metal,s<0)
        tube([brow(i/28,.31) for i in range(29)],
             [.023+.066*sin(pi*i/28) for i in range(29)],deep,metal,5)
        def nostril(u,v):
            y=1.64+3.06*u
            z=491.31+.36*sin(pi*u)+.25*u+v*(.046+.44*sin(pi*u))
            return point(s*y,z,.13)
        surface(nostril,20,4,lambda i:mix(shadow,deep,(i//20)/3),skin,s<0)
    def seam(t):
        return 484.82-.074*t*t+.086*bell(abs(t)-.28,.24)-.067*bell(t,.24)
    for upper in (True,False):
        def lip(u,v):
            t=u*2.-1.
            k=max(.003,1.-t*t)**1.44
            z=seam(t)+v*k*(1.65+.42*bell(abs(t)-.31,.263) if upper else -2.47)
            return point(7.64*t,z,.061+k*(.99*(1.-v)**1.24+(.75 if upper else .87)*sin(pi*v)))
        def tone(i):
            return mix(colour('A95F36'),skin_gold,(.12 if upper else .26)+.25*(i//52)/9)
        surface(lip,52,10,tone,skin,not upper)
    tube([point(7.64*t,seam(t),.12+1.*max(.003,1.-t*t)**1.44) for t in [i/24 for i in range(-24,25)]],
         [.027+.154*sin(pi*i/48) for i in range(49)],deep,metal,6)

    # A pendant in a pierced leaf setting. Its two rolled edges meet at the
    # bridge. Set the inlay slightly forward to keep its rim in shadow.
    edge=[(0.,526.),(1.38,524.),(2.43,522.53),(2.47,520.71),
          (1.36,519.19),(0.,518.54)]
    for sign in (-1,1):
        smooth([(31.32,sign*y,z) for y,z in edge],
               [.29,.48,.47,.41,.35,.29],gold,metal,7,3)
        smooth([(31.66,sign*y,z) for y,z in edge],.14,light,metal,5,3)
    tube([(31.31,0,519.),(31.36,0,524.92)],.34,bronze,metal,6)
    ell((31.41,0,521.62),(.73,1.41,1.99),bronze,metal,12,8)
    ell((31.86,0,521.5),(.52,1.08,1.48),wine,ink,12,7)
    ell((31.69,0,518.43),(.47,.62,.58),light,metal,9,6)
    ell(point(0,517.1,.21),(.48,.41,.71),gild,metal,9,6)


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
        # Cut the side hair into a longer S shaped lock that turns
        # behind the jaw. Fine ridges sit on top of the wider base.
        def side_lock(u):
            return side([(18.33,22.8,518.4),(15.3+u,24.91,511.24),
                         (13.8+u,25.4-u*.41,505.1),(12.4+u,25.15-u*.38,498.4),
                         (11.93+u,23.37-u*.61,491.71),(10.44+u*.75,21.63-.56*u,488.64),
                         (8.21+.75*u,20.14-.82*u,485.3+s+u*1.1)])
        smooth(side_lock(0),[.51,1.44,1.14,.93,.62,.49,.04],black,ink,8,4)
        smooth(side_lock(.85),[.07,.4,.41,.31,.17,.088,.029],mix(crest,locks,.61),ink,6,4)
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
        # The stem, beads and calyx form one drop. Draw its lower
        # third in and up slightly so that the neck ring remains visible.
        circ(10.84,28*s,490.44,2.61,2.59,.47,light,n=19)
        for j in range(8):
            a=tau*j/8
            ell((11.14,28*s+2.65*cos(a),490.44+2.65*sin(a)),
                (.42,.48,.48),gild if j%2 else light,metal,7,4)
        for sign in (-1,1):
            p=side([(11.4,28.,466.),(11.1,28.+3.55*sign,462.34),
                    (11.07,28.+4.87*sign,457.59),(11.05,28.+3.61*sign,453.76),
                    (11.,28.,451.91)])
            smooth(p,[.15,.29,.38,.22,.12],gold,metal,6,3)
            ell(p[2],(.47,.57,.87),gild,metal,7,4)
        ell((11.,28*s,451.89),(1.31,1.21,2.24),jade,ink,9,5)
        ell((11.,28*s,449.51),(.7,.68,.82),light,metal,7,5)
        for j in range(3):
            path=side([(-9,25+j*1.65,499.),(-16-j,27+j*1.5,488.),(-23-j*2,30+j,465.),
                       (-23-j*3,39+j*2,438.),(-32-j*3,48+j*3,416.),(-37-j*3,51+j*3,388.),
                       (-37-j*3,49+j*2,374.),(-42-j*4,40+j*2,350.-3*j)])
            smooth(path,[1.,2.,2.75,2.37,1.87,1.11,.59,.044],locks,ink,7,3)
            smooth([(x+.67,y+s*1.35,z) for x,y,z in path[:6]],
                   [.08,.36,.5,.53,.37,.044],crest,metal,5,3)


    # Work only on the pendant, away from the gold ear and the hair.
    # The small offset below the stud tips the drop away from the neck.
    for i,(x,y,z) in enumerate(geo.verts):
        if 5.5 < x < 17. and abs(y)>22. and 448.<z<484.:
            t=(484.-z)/36.
            geo.verts[i]=(x+1.42*t, y*(1.+.039*t), z+7.36*t)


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

    # Hollow flame at the centre and a spray of bent stems at each side.
    # Wrapped ridges on the branches provide a fine glint when the head bows.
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
        a=j*(.735 if k==1 else .68)
        width=(1.,.65,.54)[k]
        sign=1 if j>0 else -1

        def loc(x,z,d=0.):
            u=z/80.
            r=33.5+d+(.6,10.,29.8)[k]*u+3.21*sin(pi*u)-.009*x*x
            l=x*width+sign*(0.,7.86,11.3)[k]*u**1.47
            if k:
                # Offset the tips, sharing a continuous curve at each root.
                z+=sign*(3.8 if k==1 else -3.6)*u**1.5
                l+=2.3*sin(3.4*u)*u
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
                # An open leaf above the brow. The upper forks have
                # unequal extension but share a common foot and midrib.
                p=[(0.,12.),(2.55,22.),(9.6,28.),(14.23,38.8),
                   (12.52,46.),(7.4,52.),(1.48,55.64)]
                arc(p,[2.43,1.85,1.97,1.84,1.66,1.25,.98],bronze,-1.41,7)
                arc(p,[1.13,.91,.96,.91,.73,.69,.49],gold,-.41)
                flame(loc,[(17.,.25*side,.19,2.05),(28.,5.34*side,1.85,2.47),
                           (35.,10.2*side,2.26,2.59),(41.,11.52*side,1.84,2.66),
                           (50.,7.61*side,.11,2.72)],gold)
                arc([(10.3,30.),(17.78,34.),(20.66,41.),(19.33,48.),
                     (15.29,49.23),(14.9,46.13),(16.44,45.27)],
                    [1.46,1.73,1.5,1.26,1.01,.82,.17],gold)
                blade(loc,13.48*side,31.,10.64*side,9.22,1.95,1.16,bronze)
                h=65.3+2.66*side
                p=[(8.2,50.),(13.3,54.1),(14.2,59.3),(10.66,h)]
                arc(p,[1.65,1.19,.83,.42],gild,-.38)
                ell(loc(10.66*side,h,-.38),(1.34,1.27,1.82),gold,metal,9,5)
                blade(loc,13.84*side,56.,5.28*side,5.38+side,1.55,-.71,gold)
            else:
                # Fewer cast vanes at the tips free up the gap between
                # the banner and the rear comb at the temple.
                out=side==sign
                tip=(57. if k==1 else 47.) if out else (47. if k==1 else 36.)
                reach=(20. if k==1 else 23.) if out else (6. if k==1 else 11.)
                p=[(0,12.),(4.34,24.),(11.5,31.),(15.,tip*.85),(reach,tip)]
                arc(p,[2.42,1.86,1.77,1.39,.61],gild,-.63)
                arc(p,[.93,.79,.87,.53,.22],light,.29,5)
                blade(loc,reach*side,tip-1.,-2.3*side,5.88,1.46,.01,gold)
                ell(loc(reach*side,tip,-.29),(1.75,1.72,1.95),gold,metal,9,5)
                if out:
                    arc([(11.,27.),(19.,31.),(23.,37.),(21.,42.),
                         (17.,41.),(17.,38.),(19.,38.)],
                        [1.52,1.68,1.33,1.16,1.,.69,.12],gold,.88)
                    blade(loc,20.*side,31.,9.11*side,12.1,1.94,1.41,gild)
                    blade(loc,14.77*side,tip*.84,8.14*side,5.89,1.6,.11,gold)
                else:
                    blade(loc,6.*side,26.,7.1*side,10.,2.38,1.41,gild)
        if k==0:
            # Stem and bud rise from the old enamel boss. The central disk
            # floats in the openwork with a small dark stone at the join.
            flame(loc,[(6.,0.,.5,3.),(18.,-.11,4.14,3.1),(25.7,-.41,2.66,2.95),
                       (31.,1.42,3.61,2.86),(36.,.32,2.23,2.8),
                       (39.,0.,.22,2.61)],bronze,17)
            flame(loc,[(44.,0.,.31,1.),(51.,.4,2.29,1.33),(56.,-.9,3.64,1.76),
                       (64.,.32,2.69,1.79),(75.6,0.,.14,1.76)],gold,18)
            ell(loc(0.,76.4,1.75),(1.49,1.48,1.81),gold,metal,10,6)
            x,y,z=loc(0.,41.6,2.31)
            circ(x,y,z,3.54,4.08,.77,gold,n=21)
            ell((x,y,z),(1.46,1.98,2.28),gild,metal,11,6)
            tube([(x,y,z-3.66),(x,y,z+3.66)],.54,bronze,metal,6)
            for s in (-1,1):
                blade(loc,1.6*s,60.36,5.28*s,11.+s,1.72,.94,gild)
        else:
            h=57.7 if k==1 else 45.4
            flame(loc,[(9.,0.,.14,2.),(19.,2.*sign,3.03,2.31),
                       (30.,-2.36*sign,2.33,1.16),(h*.81,2.3*sign,2.7,1.15),
                       (h,-4.66*sign,.08,1.1)],gild,16)
        # Recessed boss, fluted rim and one small dark enamel inlay.
        r=4.82*width
        if k==2:
            # A rear arch braces the thin outer rosette above the band.
            tube([loc(0.,6.3,d) for d in (0.,5.31)],1.56,bronze,metal,8)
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
