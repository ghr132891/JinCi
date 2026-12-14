"""Rear shrine of the game hall, in centimetres, facing the -X aisle.

The wood niche and clear centre refer to the hall at Jinci. The reed panels,
painted braces and drawn textile wings are original, not a measured survey.
The rear landing, four lamps and central step are separate gameplay scenery.
"""
from math import pi, tau, cos, sin, exp
from pilgrim_shapes import joint, add, solid, loom, tube, ell, colour, value

wood,cloth,metal,paint='Lacquer','Silk','Bronze','Skin'
soot,bark,elm,red,lacquer,oxide,ink,jade,green,brass,clay,honey,plum,wine,berry=map(colour,
    '251D1A 492921 68382C 823729 9B4430 643129 1C2C2B 32504B 476963 9A6B38 785139 C09552 391F21 65292A 89362B'.split())


def block(x,y,z,d,w,h,c,m=wood):
    # A rubbed bevel on the long timbers and shutter frames.
    t=min(d*.18,w*.12,h*.11,1.45)
    a,b=d/2,w/2
    outline=((-a,-b+t),(-a+t,-b),(a-t,-b),(a,-b+t),
             (a,b-t),(a-t,b),(-a+t,b),(-a,b-t))
    solid([[(x+u,y+v,z+e*h*.5) for u,v in outline] for e in (-1,1)],
          lambda i:value(c,1.16 if i<8 and i%2==0 else 1.),m)


def post(y):
    x=1421
    rings=[(82,33,soot),(95,33,bark),(99,31,clay),(106,31,oxide),
           (109,28,red),(121,24,red),(126,27,elm),(131,27,bark),
           (134,24,brass),(145,18,red),(162,18.6,red),(333,18,lacquer),
           (479,17.6,red),(528,17,oxide),(536,18,clay),(539,18,jade),
           (561,18,jade),(563,19,brass),(567,20,elm),(571,21,bark)]
    def dye(i):
        q=rings[min(len(rings)-1,i//20)][2]
        return value(q,.93+.112*sin(4.82*(i%20)+y*.6))
    loom([(z,r,r,x,y) for z,r,c in rings],dye,wood,20)
    for z,r,w,c in [(103,32,2.2,clay),(131,27.4,2.,brass),(160,19,1.4,clay),
                    (535,19,2.,brass),(562,20,1.7,brass)]:
        loom([(z-w,r-1,r-1,x,y),(z,r,r,x,y),(z+w,r-1,r-1,x,y)],c,metal,20)
    # Relief petals rise from the plinth on the aisle side only.
    for j in range(-3,4):
        a=pi+j*tau/11
        rows=[]
        for z,r,w in ((108,29,1),(112,28,5),(117,27,7),(122,25,4),(126,24,.8)):
            rows.append([(x+(r+d)*cos(a)-w*u*sin(a),y+(r+d)*sin(a)+w*u*cos(a),z)
                         for d,u in [(-3,-.7),(1,-1),(3,0),(1,1),(-3,.7)]])
        solid(rows,lambda i:[elm,clay,brass,elm,oxide][i%5],paint)
    for z,d,w,h,c in [(573,53,54,12,elm),(581,59,67,7,brass),(591,66,71,15,jade)]:
        block(x,y,z,d,w,h,c)
    for v,c in ((-11,clay),(0,green),(11,clay)):
        a=v*.052
        ell((x-18*cos(a),y+18*sin(a),549),(2.6,3.7,6.1),c,paint,8,5)


def brace(y,width):
    # Splayed bracket arm with a broad seat. +U points along the lintel.
    x=1403
    for height,span,c in ((593,width*.74,jade),(619,width,red)):
        rows=[]
        for u,h in ((-1,.66),(-.9,.31),(-.69,.085),(-.37,0),
                    (.37,0),(.69,.085),(.9,.31),(1,.66)):
            rows.append([(x-13*v,y+span*u,height+19*(h+(1-h)*w))
                         for v,w in ((-.91,0),(.91,0),(1,.14),(1,.87),(.87,1),
                                     (-.87,1),(-1,.87),(-1,.14))])
        solid(rows,lambda i:value(c,[.61,.83,1.,1.18,.76,.89,.69,.77][i%8]),paint)
        for sign in (-1,1):
            at=y+sign*span*.76
            block(x,at,height+22,29,19,10,elm)
            block(x,at,height+25,31,23,4,clay,paint)
            trail=[(1389.5,y+sign*span*a,height+b) for a,b in
                   ((.12,6),(.29,5),(.44,7),(.52,12),(.63,14),(.71,10),(.68,6),(.61,7))]
            tube(trail,[.44,1.3,1.6,1.47,1.45,1.3,1.15,.45],green if c==red else brass,paint,5)
        block(1400,y,height+10,61,24,22,elm)
        block(1368,y,height+10,5,27,19,green,paint)
        block(1365,y,height+10,2,20,13,jade,paint)
        ell((1363.5,y,height+10),(1.95,4.1,4.1),brass,metal,8,4)


def wing(side,mid):
    y=mid*side
    block(1472,y,349,24,268,534,bark)
    for z,w,d,c in ((106,47,65,elm),(137,16,74,oxide),(150,7,70,clay),
                    (248,21,56,red),(263,7,59,brass),(544,23,53,elm),(564,22,67,oxide)):
        block(1446,y,z,d,256,w,c)
    for off in (-94,0,94):
        block(1445,y+off,313,40,13,462,elm)
    for off in (-49,49):
        center=y+off
        block(1440,center,199,17,80,74,oxide)
        block(1428,center,199,11,68,61,bark)
        block(1421,center,199,5,60,54,red)
        block(1456,center,395,18,92,270,ink,paint)
        # Thin backing slats and an open, doubled fret on the upper screen.
        for j in range(-3,4):
            block(1442,center+11*j,365,12,3.9,200,oxide)
        for k in (-41,41):
            block(1430,center+k,401,19,7,277,lacquer)
        for z in (278,461,523):
            block(1430,center,z,21,85,9,red)
            block(1419,center,z+3,3,83,1.8,clay,paint)
        for k in (-31,31):
            block(1431,center+k,366,15,3.8,184,clay)
        for s in (-1,1):
            tube([(1430,center+s*a,492+h) for a,h in
                  ((0,-28),(19,-12),(35,-11),(35,11),(18,13),(0,28))],
                 3.1,green,paint,6)
        ell((1431,center,492),(6,11,11),clay,paint,9,5)
        ell((1426,center,492),(5,7,7),oxide,wood,9,5)
        for z in (310,427):
            block(1432,center,z,11,70,3.1,jade,paint)
            for h in (-1,1):
                tube([(1433,center+a,z+h*b) for a,b in
                      ((-30,0),(-30,17),(-16,17),(-12,10),(12,10),(16,17),(30,17),(30,0))],
                     1.94,elm,wood,5)


def fabric(f,nu,nv,c,depth):
    # Closed skins, including the backs and hems. The front is wound
    # towards -X. u runs across the bay, v runs down towards the floor.
    row=nu+1
    pts=[f(i/nu,j/nv) for j in range(nv+1) for i in range(row)]
    n=len(pts)
    faces=[]
    for j in range(nv):
        for i in range(nu):
            a=i+j*row
            faces.append((a,a+1,a+1+row,a+row))
    faces+=[tuple(n+i for i in face[::-1]) for face in faces]
    boundary=([i for i in range(row)]+[nu+j*row for j in range(1,nv+1)]+
              [nv*row+i for i in range(nu-1,-1,-1)]+[j*row for j in range(nv-1,0,-1)])
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):
        faces.append((a,a+n,b+n,b))
    pts.extend([(x+depth,y,z) for x,y,z in pts])
    add(pts,faces,lambda _:c,cloth)


def curtains():
    # Recess the centre of the altar. Several uneven long creases run the
    # full height but the contrast is kept below the gold of the figure.
    def back(u,v):
        y=(2*u-1)*541
        a=y*.071+.31*sin(y*.028)+.53*v*sin(.017*y)
        x=1461+7.4*sin(a)+2.2*cos(a*2+.38)+2.34*sin(y*.017+v*2.1)
        return x,y,620-536*v
    def shade(x,y,z):
        k=exp(-((z-395.)/205.)**2)
        return value(plum,.75+.65*k+.13*cos(y*.029)-.031*(x-1461.))
    fabric(back,152,14,shade,2.4)
    # The valance falls slightly below the beam near the centre.
    def swag(u,v):
        a=tau*u
        return (1424-19*sin(v*pi*.95)+5*cos(20*a-.7*v)+3*sin(3*a+v),
                (2*u-1)*527,643-v*(64+46*sin(a*.5)**2)+4*cos(20*a)*v)
    fabric(swag,152,9,lambda x,y,z:value(wine,.82+.013*(1420-x)),2.2)
    for v,c,r in ((.8,clay,1.3),(.955,brass,2.4)):
        tube([(x-1.4,y,z) for x,y,z in (swag(i/152,v) for i in range(153))],r,c,metal,6)
    for side in (-1,1):
        def gather(u,v):
            # A small waist at the tie, below the mid-height of the niche.
            u=u if side>0 else 1.-u
            t=(v-.616)
            openness=t*t*(3.-2.7*abs(t))
            a=tau*(5.*u+.26*v)+.35*cos(4.*pi*u-.8*v)
            x=1402-23*sin(v*pi)+11*openness+(6+14*openness)*sin(a)+2*cos(2*a)
            y=side*(474-129*openness+(44+182*openness)*(u-.5))
            z=618-v*469+v**8*(11*cos(.94*pi*u)+2*cos(a))
            return x,y,z
        fabric(gather,49,22,lambda x,y,z:value(berry,.74+.19*sin(.011*z)+.21*sin(.11*y)),2.1)
        for u,c,w in ((.02,brass,2.5),(.061,clay,1.24),(.965,clay,2.3)):
            tube([(x-1.3,y,z) for x,y,z in (gather(u if side>0 else 1-u,i/43)
                  for i in range(44))],w,c,metal,6)
        for v in (.60,.613,.627):
            seam=[(1369-3*sin(i*.1*pi),side*(445+i*5.7),616-v*469+4*cos(i*.1*pi)) for i in range(11)]
            tube([(1401,side*450,seam[0][2])]+seam+[(1401,side*498,seam[-1][2])],
                 3.66,brass if v!=.613 else clay,metal,7)
        path=[(1366,side*476,327),(1361,side*470,314),(1363,side*473,305),
              (1371,side*480,284),(1373,side*489,252)]
        tube(path,[3.,4.,4.4,3.1,2.7],brass,metal,8)
        ell(path[2],(8.3,9.2,11),honey,metal,10,6)
        loom([(z,w,w,1373,side*489) for z,w in
              [(197,12),(204,11),(230,7.8),(241,6.1),(244,9.4),(250,9.1),(256,4.1)]],
             lambda i:brass if i%2 else clay,cloth,16)


def build():
    joint('AltarShrine',(0,0,0))
    for side in (-1,1):
        for y in (664,919):
            wing(side,y)
        for y,w in [(539,123),(786,117),(1050,36)]:
            post(side*y)
            brace(side*y,w)
    block(1440,0,102,41,1070,40,bark)
    block(1436,0,128,44,1070,13,red)
    block(1434,0,137,46,1070,6,clay,paint)
    # Set the backing rail behind the dougong rather than over it.
    block(1461,0,606,42,2176,73,bark)
    for z,d,h,c in ((637,105,9,elm),(646,109,13,oxide),(655,123,7,bark)):
        block(1416,0,z,d,2176,h,c)
    for z,x,w,c in ((638,1360,5,clay),(648,1358,3,value(brass,.67))):
        block(x,0,z,9,2178,w,c,metal)
    curtains()
