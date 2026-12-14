"""Gilded face, swept hair and pierced crown from the JinCi FigJam 26 silhouette.

+X looks at the player. The whole head pivots at the base of the neck in UE.
All dimensions are assembly coordinates in cm, before the slight downward nod.
"""
from math import sin, cos, exp, sqrt, pi, tau
from pilgrim_shapes import joint, colour, solid, loom, ell, tube, smooth, add, circ, braid

metal='Bronze'
ink='Lacquer'
skin='Skin'
light, gold, gild, bronze, shadow, skin_gold, cheek, lips, deep, black, locks, crest, jade, wine = map(
    colour, 'F4CF87 E1B46D BC8846 896034 674028 D9AA71 C5864B A3633C 603A28 1D1514 32241C 63452A 41716A 8C3626'.split())


def mix(a,b,t):
    return tuple(u+(v-u)*t for u,v in zip(a,b))


def bell(a,s):
    return exp(-(a/s)**2)


# X symmetry-plane outline, rounded mandible flowing into the nape.
# Columns are height, half depth, half breadth, centre X.
skull=[(472,2.8,3.8,20.9),(472.65,6.8,6.6,19.2),(474,10.8,9.3,16.6),
       (477,15.7,12.6,12.5),(481,20.2,16.4,8.4),(489,24.2,21.8,5.6),
       (497,26.4,24.6,4),(503,27.6,25.8,3.2),(509,28.2,25.9,2.3),
       (518,28.2,25.5,2),(526,27.1,25.4,1.5),(533,25.1,23.3,.7),
       (541,18.1,17.5,0),(546,8.4,8,-1),(547,2.9,3,-1)]


def row(z):
    j=0
    while j<len(skull)-2 and skull[j+1][0]<z:
        j+=1
    a,b,c,d=skull[max(0,j-1)],skull[j],skull[j+1],skull[min(len(skull)-1,j+2)]
    dz=c[0]-b[0]
    t=max(0.,min(1.,(z-b[0])/dz))
    q=t*t*(3-2*t)
    return tuple(b[k]*(1-q)+c[k]*q+t*(1-t)*dz*
                 ((1-t)*(c[k]-a[k])/(c[0]-a[0])-t*(d[k]-b[k])/(d[0]-b[0]))
                 for k in [1,2,3])


def sculpt(a,z):
    # Keep bridge, columella and both nostril wings in a continuous surface.
    bridge=(5.8*bell(z-500,10.2)+1.7*bell(z-507,9))*bell(a,3.25+2.6*bell(z-508,5.9))
    tip=4.78*bell(a,3.68)*bell(z-494.3,3.03)+2.42*bell(a,1.68)*bell(z-492.4,2.48)
    ala=4.09*bell(a-4.21,2.28)*bell(z-493.21,2.34)-1.23*bell(a-6.65,1.12)*bell(z-493.5,3.3)
    orbit=-4.16*bell(a-10.35,7.89)*bell(z-507.7,5.4)
    rim=1.84*bell(a-10,7.8)*bell(z-512.4-.16*(a-10),2.73)
    lid=2.11*bell(a-11.3,6.59)*bell(z-505-.14*(a-10),2.88)
    lid-=.72*bell(a-10.4,6.92)*bell(z-508-.11*(a-10),.8)
    apple=3.13*bell(a-15.7,9.57)*bell(z-498.8,7.1)-.77*bell(a-17.8,5.3)*bell(z-490.3,5.12)
    mouth=2.28*bell(a,9.7)*bell(z-485.4,4.95)-1.12*bell(a-8.8,2.2)*bell(z-485.45,2.56)
    philtrum=.67*bell(a-1.24,.98)*bell(z-489,2.17)
    jaw=1.83*bell(a,7.1)*bell(z-477.2,3.6)-1.12*bell(a,6.5)*bell(z-480.37,1.32)
    return bridge+tip+ala+orbit+rim+lid+apple+mouth+philtrum+jaw


def face(y,z,raise_by=0):
    rx,ry,cx=row(z)
    return cx+rx*sqrt(max(0,1-(y/ry)**2))+sculpt(abs(y),z)+raise_by,y,z


def surface(fn,u,v,c,m,reverse=False):
    pts=[fn(i/u,j/v) for j in range(v+1) for i in range(u+1)]
    quads=[]
    for j in range(v):
        for i in range(u):
            a=j*(u+1)+i
            q=(a,a+1,a+u+2,a+u+1)
            quads.append(q[::-1] if reverse else q)
    add(pts,quads,c,m)


def portrait():
    # Place the finest loops across the front where the light breaks at the
    # nostrils and inner eye corners. Most of the occiput is behind the hair.
    angles=[-1.19+2.38*i/90 for i in range(90)]
    angles.extend(1.19+(tau-2.38)*i/30 for i in range(30))
    levels=[472,472.65,473.36,474.3,475.3,476.35,477.2]+[478+i*.57 for i in range(69)]
    levels.extend([518,520,523,526,530,533,537,541,545,547])
    rings=[]
    for z in levels:
        rx,ry,cx=row(z)
        rings.append([(cx+rx*cos(a)+sculpt(abs(ry*sin(a)),z)*max(0.,min(1.,cos(a)*4)),
                       ry*sin(a),z) for a in angles])
    def shade(i):
        if i>=(len(rings)-1)*len(angles):
            return cheek
        x,y,z=rings[i//len(angles)][i%len(angles)]
        a=abs(y)
        k=.52*bell(a-11,8.75)*bell(z-506.4,4.08)+.33*bell(a-4,3.5)*bell(z-491.7,1.43)
        k+=.29*bell(a,7.)*bell(z-480.7,1.46)+.24*bell(a-9,2.56)*bell(z-485.6,2.4)
        k+=.21*bell(z-528,5)+.07*bell(z-472,4)
        c=mix(skin_gold,cheek,.33*bell(a-15,6.5)*bell(z-497.55,6.6))
        return mix(c,shadow,min(.65,k+.025*(1+sin(.34*y+.17*z)*sin(.32*z))))
    solid(rings,shade,skin)
    for s in (-1,1):
        # A thin crescent at the meeting of the lids, not an open eyeball.
        def edge(u):
            f=sin(pi*u)
            return s*(4.42+14.82*u),504.61+1.49*u-1.36*f
        for upper in (False,True):
            def lid(u,v):
                y,z=edge(u)
                f=max(.005,sin(pi*u))**.72
                z+=v*f*(4.36 if upper else -2.73)
                return face(y,z,.04+f*((1-v)*.91+sin(v*pi)*(1.14 if upper else .08)))
            def lid_colour(i):
                f=sin(pi*((i%30)+.5)/30)
                v=(i//30)/6
                if upper:
                    brightness=.56+.18*f*sin(v*pi)
                else:
                    brightness=.64+.26*v+.10*(1-f)
                return mix(crest,skin_gold,brightness)
            surface(lid,30,7,lid_colour,skin,upper==(s<0))
            if upper:
                tube([lid(i/25,.91) for i in range(26)],
                     [.025+.136*sin(pi*i/25) for i in range(26)],shadow,metal,5)
        tube([face(*edge(i/29),.12+.93*sin(pi*i/29)**.72) for i in range(30)],
             [.06+.52*sin(pi*i/29)**.78 for i in range(30)],black,ink,7)
        def brow(u,v):
            a=4.24+16.45*u
            f=max(.004,sin(pi*u))**.65
            z=511.48+1.72*u+3.54*sin(pi*u)+(v-.5)*f*(2.8-1.48*u)
            return face(a*s,z,.13+.47*f*sin(pi*v))
        surface(brow,26,5,deep,metal,s<0)
        tube([brow(i/24,.3) for i in range(25)],[.05+.27*sin(pi*i/24) for i in range(25)],locks,ink,6)
        tube([face(s*(1.6+3.85*i/16),491.77+.65*sin(pi*i/16)+.28*i/16,.22)
              for i in range(17)],[.08+.36*sin(pi*i/16) for i in range(17)],deep,ink,6)
    def seam(t):
        return 485.12+.64*t*t+.21*bell(abs(t)-.27,.16)-.14*bell(t,.16)
    for upper in (False,True):
        def lip(u,v):
            t=2*u-1
            f=max(.004,1-t*t)**1.25
            z=seam(t)+v*f*(1.8+.85*bell(abs(t)-.27,.18) if upper else -2.62)
            return face(8.59*t,z,.08+f*((1-v)*.98+(.92 if upper else 1.15)*sin(pi*v)))
        surface(lip,38,6,lambda i:mix(lips,cheek,.1 if upper else .39),skin,not upper)
    tube([face(8.59*t,seam(t),.18+1.05*max(.004,1-t*t)**1.25) for t in [i/18 for i in range(-18,19)]],
         [.055+.23*sin(pi*i/36) for i in range(37)],deep,ink,6)
    # A small cast jewel at the root of the central hair part.
    ell(face(0,519,.06),(.75,1.36,2.21),bronze,metal,9,6)
    ell(face(0,519,.55),(.56,.86,1.65),wine,ink,9,5)


def tresses():
    # Tapered waterfall of dark lacquer. The inner mass sits behind the shoulders.
    loom([(344,3,11,-49,4),(361,9,34,-50,1),(392,12,41,-50),(426,15,36,-46),
          (451,17,29,-37),(471,18,26,-25),(496,18,27,-16),(515,20,30,-13),
          (528,25,31,-6),(539,29,31,1),(553,26,28,0),(565,15,23,-4),(569,5,7,-5)],
         locks,ink,41,.033)
    for s in (-1,1):
        def side(path):
            return [(x,s*y,z) for x,y,z in path]
        for i in range(5):
            p=[(28-i*2,.45,528+i*4.25),(28.7-i*1.81,9,526.9+i*3.76),
               (24-i*1.82,18.6,522+i*3.5),(17-i*2,24.4+i*.89,518+i*2.7),
               (9-i*3,27.75+i,513+i*2.36),(3-i*4.4,27.2+i,507+i*2.37),
               (-7-i*4,25+i,491+i*2.33),(-18-i*3,22+i,472)]
            smooth(side(p),[2.1,3.5,3.8,3.52,3.49,3.2,3.7,2.3],mix(locks,crest,.08*i),ink,9,3)
            offset=[.51,1,1,1,1,.76,.67,.19]
            smooth(side([(x+2.76*u,y+1.93*u,z+.52) for (x,y,z),u in zip(p,offset)]),[.1,.55,.74,.72,.76,.51,.42,.12],crest,metal,5,3)
        for i in range(5):
            p=[(-6-2*i,22-i,531),(-14-3*i,24+i,513),(-19-3*i,26-i,486),
               (-28-3*i,30-i*2,464),(-36-i*4,39-i,443),
               (-48-i*2,45-i*.7,419),(-43-i*3,48+i*1.6,392),
               (-42-i*3,41+i*1.8,367),(-49-i,36+i*2,342+i*3)]
            smooth(side(p),[1.7,4,5.7,6.3,6.6,6.5,6.3,3.8,.2],locks,ink,8,3)
            offset=[0,.73,1,1,1,1,1,.63,0]
            smooth(side([(x+2.2*u,y+4.5*u,z) for (x,y,z),u in zip(p,offset)]),[.09,.2,.62,.91,1,1.2,.74,.44,.05],crest,metal,5,3)
        # Front ridges wrap behind the neck, and narrow chiseled channels
        # down the back catch light when the player circles the pedestal.
        for i in range(5):
            a=i/4
            p=[(-3,13*a,558),(-18,25*a,542),(-32+a*9,28*a,518),
               (-35+a*7,27*a,485),(-49+a*9,31*a,463),(-59+a*7,32*a,440),
               (-63+a*6,39*a,419),(-62+a*9,45*a,398),(-59+a*9,42*a,375),
               (-53+a*8,38*a,360),(-51+a*8,29*a,343)]
            if i or s==1:
                smooth(side(p),[2,5,5.72,6.4,6.8,7.5,8.5,7.9,6.2,3.15,.13],mix(locks,black,.43*a),ink,8,2)
                offset=[.08,.76,.94,1,1,1,1,1,.9,.54,0]
                smooth(side([(x-5.62*u,y+1.74*u,z) for (x,y,z),u in zip(p,offset)]),
                       [.1,.61,.89,1.06,1.2,1.38,1.5,1.3,1.09,.75,.06],crest,metal,5,2)
        for i in range(4):
            d=1.33*i
            p=[(-25,19+d,486),(-26,25+d,474),(-28,31+d,458),(-32,38+d,448),
               (-39,42+d,431),(-37,46+d,414),(-38,43+d,399),(-38,41+d,381)]
            smooth(side(p),[.12,.28,.66,.76,1.21,.98,.65,.14],crest if i%2 else locks,metal,6,2)
        p=[(16,24,516),(14,25.2,510),(12,25.75,502),(9,25,497),(9.1,23.6,492),(9,22.5,489)]
        smooth(side(p),[2.4,2.45,1.71,1.2,.7,.09],locks,ink,7,3)
        # Sculpted ear and three-part drop earring.
        ell((5,s*25.5,498),(4.2,4.64,9.38),skin_gold,skin,13,8)
        ell((8,s*27.84,498.1),(1.46,2.28,6.28),bronze,skin,10,7)
        p=[(8,25.6,492),(9,29,497),(7.4,30.8,504),(6.8,29.2,508),
           (8.3,25.28,506),(10.1,25.47,501),(9.1,27.8,498),(9.1,27.3,502)]
        smooth(side(p),[.65,1.11,1.36,1.4,1.6,1.13,.81,.09],skin_gold,skin,7,3)
        y=28*s
        ell((9.1,y,490.5),(2.2,3.22,3.25),gold,metal,11,6)
        ell((11.17,y,490.5),(1.51,1.76,1.96),jade,ink,9,6)
        circ(10,y,485,1.5,3.41,.64,gold,n=12)
        tube([(10,y,483),(11,y,464)],.74,gild,metal,6)
        for z,r,c in [(481,.92,bronze),(479.1,1.9,gold),(476,1.26,light),(473.6,.95,gold),
                      (470.9,1.93,jade),(468.1,1.42,gild)]:
            ell((10+(483-z)/19,y,z),(r,r,r),c,metal,8,5)
        loom([(453,.41,.41,11,y),(454.7,2,2,11,y),(458,3.6,3.6,11,y),(463,2.84,2.84,11,y),
              (466,.93,.93,11,y)],gold,metal,11)
        braid(11,y,458.6,3.72,3.72,.58,bronze,metal,n=13)
        ell((11,y,452.76),(1.38,1.38,1.74),jade,ink,8,5)


def crown():
    # The centre peak, two narrower satellite peaks and splayed side sprigs
    # leave the sky visible through the crest, as on the board.
    def seat(a,h,dr=0):
        r=31.3+dr+.12*h
        return 1.8+r*cos(a),r*sin(a),531+4.3*cos(a)+h-1.8*cos(a*4)
    solid([[seat(i*tau/54,h,dr) for i in range(54)] for h,dr in
           [(0,-1),(1,.21),(5,.66),(10,.9),(12,.14),(14,-1)]],bronze,metal)
    for h,dr,w,c in [(.2,.12,1.15,gold),(3,1,.46,light),(9.6,1.22,.63,light),(13,.36,1.37,gild)]:
        tube([seat(i*tau/48,h,dr) for i in range(49)],w,c,metal,6,True)
    for i in range(30):
        a=tau*i/30
        ell(seat(a,6.3,1.13),(1.47,1.47,1.63),gild if i%3 else jade,metal,8,4)

    # Pin each rear comb into the coronet with a returning twisted braid.
    for j in range(9):
        a=pi+(j-4)*.346
        p=[seat(a-.12,11,0),seat(a-.15,15,1.6),seat(a-.09,21,2.1),seat(a,27.6,3.5),
           seat(a+.09,21,2.1),seat(a+.15,15,1.6),seat(a+.12,11,0)]
        smooth(p,[.8,1.48,1.55,1.33,1.55,1.48,.8],gild,metal,6,2)
        tube([seat(a,12.7,1.1),seat(a,17.2,2.78)],1.05,bronze,metal,6)
        ell(seat(a,17,2.93),(2,2,3.39),gold,metal,8,4)
        ell(seat(a,28.2,3.54),(1.56,1.56,1.88),gold,metal,7,4)

    for j in range(-2,3):
        a=j*.685
        h=(74,66,55)[abs(j)]
        scale=(1.,.89,.76)[abs(j)]
        reach=(2.8,12,25.3)[abs(j)]
        def loc(u,v,lift=0):
            # A slightly dished plane prevents the side peaks appearing flat.
            t=v/74.
            r=33.5+reach*t+lift+4.3*sin(t*pi)-u*u*.015
            return 1.8+r*cos(a)-u*scale*sin(a),r*sin(a)+u*scale*cos(a),540+h*t
        def flourish(path,rad,c,d=0,n=7,k=3):
            smooth([loc(u,v,d) for u,v in path],rad,c,metal,n,k)
        def feather(x,z,dx,dz,width,d,c):
            def leaf(u,v,rise=2.1):
                t=2*u-1
                k=max(.02,sin(pi*v))**.76
                length=sqrt(dx*dx+dz*dz)
                return loc(x+v*dx+t*k*width*dz/length,z+v*dz-t*k*width*dx/length,
                           d+(1-t*t)*k*rise)
            surface(leaf,5,8,c,metal)
            # Reverse side of each embossed leaf is seen from the rear stairs.
            surface(lambda u,v:leaf(u,v,-.6),4,8,bronze,metal,True)
            for edge in (0,1):
                tube([leaf(edge,i/10) for i in range(11)],.48,gold,metal,5)
            tube([leaf(.5,i/10) for i in range(11)],[.11+.58*sin(pi*i/10) for i in range(11)],light,metal,5)
        # Two chasing scrolls, each with an open counter-curl and raised leaves.
        for s in (-1,1):
            def side(pts):
                return [(s*u,v) for u,v in pts]
            p=side([(1,1),(11,10),(13.2,21),(9,28),(2,28),(3.8,21.3),(7.5,21.7),(8.2,24.5)])
            flourish(p,[3.21,2.7,2.4,2.1,1.88,1.55,1.05,.09],gild,0,8)
            flourish(p,[.68,.78,.83,.72,.62,.62,.38,.08],light,1.84,5)
            p=side([(0,6),(1,19.4),(7.6,32),(10,43),(7,52),(1.6,59),(1.3,66)])
            flourish(p,[3.18,2.68,2.34,2.29,2,1.49,1.24],bronze,-1)
            flourish(p,[1.41,1.13,1.12,1.08,1.13,.8,.71],gold,.76,6)
            p=side([(9,33),(13.9,38.9),(16.55,51.62),(14.7,59.6),(12.25,61.74)])
            flourish(p,[1.46,1.42,1.17,.88,.31],gold,.47,6)
            flourish(side([(6.65,49),(4.7,43),(1,43.4),(.92,47),(3.2,48.46),(4.1,47.44)]),
                     [1.45,1.19,1.1,1.04,.78,.11],gold,1,6)
            feather(3*s,10,14*s,10,3.81,1.65,bronze)
            feather(8.4*s,29,7.8*s,12.27,3.94,1.84,gild)
            feather(14.65*s,45,3.48*s,12.41,2.87,1.61,bronze)
            feather(2.7*s,55,8.41*s,12,3.3,.79,bronze)
            ell(loc(s*12.32,61.83,.24),(1.68,1.68,2.07),gold,metal,8,5)
            ell(loc(s*16.82,23.3,.11),(1.8,1.8,1.68),gold,metal,8,4)
            flourish(side([(13,16),(17.66,19),(16.8,23.3)]),[1.18,.94,.88],gild,.3,5)
        feather(0,21,0,18.2,4.13,2.89,bronze)
        feather(0,54,0,20,3.62,1.33,gild)
        ell(loc(0,74,1.81),(2.39,2.39,2.88),light,metal,9,6)
        for v,d,r,c in [(6,3.9,5.85,gild),(6,7,3.72,wine if j==0 else jade),(40,3.42,1.81,gold)]:
            ell(loc(0,v,d),(r,r,r*1.14),c,metal,11,6)
        for i in range(10):
            phi=tau*i/10
            ell(loc(5.24*cos(phi),6+6*sin(phi),7.5),(1.26,1.26,1.39),light,metal,7,4)

    # Two pierced temple combs descending towards the ear.
    for s in (-1,1):
        def side(pts):
            return [(x,s*y,z) for x,y,z in pts]
        p=side([(24,22,536),(23,28,530),(17,34,526),(10,36,528),
                (11,35,533),(16,35,533),(17,35,530)])
        smooth(p,[2.86,2.36,2.1,1.86,1.8,1.3,.21],gild,metal,7,3)
        smooth([(x+1.4,y,z+.34) for x,y,z in p],[1.04,1.1,1,.87,.75,.4,.17],light,metal,6,3)
        for j in range(3):
            p=side([(4-j*5,28,531),(-2-j*4,34,533),(-4-j*6,39+j,540+j*3.74),
                    (-8-j*7,40,549+6*j),(-17-j*9,37+j*3,553+7*j)])
            smooth(p,[2,2.7,2.81,2.19,.14],bronze,metal,7,3)
            smooth([(x+2,y,z) for x,y,z in p],[.74,.95,1.01,.88,.13],gold,metal,6,3)
            ell(p[-1],(1.42,1.42,1.82),light,metal,7,5)
        circ(15,35*s,520.9,4.06,4.88,1.1,gold,n=16)
        ell((15.32,35*s,520.7),(2.64,3.22,3.86),wine,ink,10,5)
        for z,r,c in [(515.5,1.18,gild),(513.25,1.46,light),(509.64,2.58,gold),(506.55,.89,light)]:
            ell((15,35*s,z),(r,r,r*1.23),c,metal,8,5)
    # The little inverted spearhead overlaps the central part of the hair.
    smooth([(35,0,548),(36,0,539),(33.21,0,531),(31.24,0,526),(30.58,0,523.1)],
           [1.7,1.89,2.41,1.36,.08],gold,metal,8,3)
    ell((35,0,531),(1.57,2.03,2.37),wine,ink,9,6)


def build():
    joint('YiVisage',(0,0,0))
    portrait()
    tresses()
    crown()
