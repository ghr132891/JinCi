"""A bowed, jointed wooden thorax and hanging dragon-carved fall weight.

Coordinates in UE centimetres. Both origins are intentionally kept in their
assembly frames. The outer shoulder axles and the iron eyes take animated
arms and cords supplied by the gallery.
"""
from math import sin, cos, pi, tau, sqrt
from mathutils import Vector as V
from random import Random
from pilgrim_shapes import (joint, solid, loom, tube, smooth, ell, braid,
                            circ, parts, colour, value)

black,coal,oak,cedar,burl,stain,blood,ash,iron,brass,gold,lip,oxide,green,clay,amber=map(colour,
    '191311 2E2420 503224 764631 9E6642 422522 7B3126 827360 443B30 8B6644 B48C5C D4B785 455341 47665C 904934 BE703C'.split())
wood='Carving'
metal='Bronze'
paint='Lacquer'
cloth='Silk'

def bead(pt,r,c=gold,m=metal,n=8):
    ell(pt,(r,r,r),c,m,n,5)

def rod(a,b,r,c,m=metal,n=12):
    tube([a,b],r,c,m,n)

def loop(path,r,c,m=metal,n=6):
    tube(path+[path[0]],r,c,m,n,True)

def tip(path,width,c,m=metal,n=6,k=3):
    smooth(path,width,c,m,n,k)

def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def body():
    joint('MulingBody',(0,0,0))
    rand=Random(2502)
    # The successive knots on the curved keel are also stations for the
    # stave frames. Each hoop stays square to its own segment of the spine.
    knots=[
        (-58,441,20,22),(-57,420,27,30),(-58,397,33,35),
        (-57,368,39,43),(-45,344,43,48),(-28,321,49,54),
        (-8,301,53,58),(9,277,53,61),(27,258,50,59),
        (43,239,43,53),(59,225,34,41),(73,213,25,29),(98,190,23,24)]
    def station(u):
        j=min(len(knots)-2,max(0,int(u)))
        f=u-j
        x,z,d,w=mix(knots[j],knots[j+1],f)
        a=knots[max(0,j-1)]
        b=knots[j]
        c=knots[j+1]
        e=knots[min(len(knots)-1,j+2)]
        dx,dz=mix((c[0]-a[0],c[1]-a[1]),(e[0]-b[0],e[1]-b[1]),f)
        v=sqrt(dx*dx+dz*dz)
        return x,z,d,w,-dz/v,dx/v
    def p(u,a,h=0):
        x,z,d,w,fx,fz=station(u)
        k=cos(a)*(d+h)
        # Leave clearance for the rope inside the two forged eyes.
        recess=max(0.,1.-((u-1.)/1.49)**2)**2
        return (x+k*fx,-sin(a)*(w+h)*(1.-.158*recess),z+k*fz)
    def plate(rows,c,m=metal,n=36):
        solid([[p(u,i*tau/n,h) for i in range(n)] for u,h in rows],c,m)
    def border(u,h,r,c):
        loop([p(u,i*tau/40,h) for i in range(40)],r,c)
    # Recessed central lacquered spine and four overlapping shells.
    plate([(j,-3) for j in range(13)],black,wood)
    for i,(a,b) in enumerate([(.21,2.63),(2.65,4.81),(4.84,7.0),(7.03,9.7),(9.73,11.3),(11.33,12.)]):
        rows=[(a,-1.8),(a+.13,0),((a+b)*.5,1.3),(b-.12,.8),(b,-1.7)]
        plate(rows,oak,wood)
        # Faceted ironwood panels. Port and starboard change slightly in
        # colour and chipping rather than sharing mirrored texture islands.
        count=14 if i in (1,2,3) else 10
        for j in range(count):
            d=tau/count
            mid=j*d
            sections=[]
            for u,h in rows:
                sections.append([p(u,mid+d*t,h+dh) for t,dh in
                                 [(-.49,-.94),(-.483,.61),(-.36,2.04),(0,2.54),(.36,2.04),(.483,.61),(.49,-.94)]])
            solid(sections,value(rand.choice((cedar,oak,oak,stain)),rand.uniform(.83,1.24)),wood)
            if j%2==0 and i<5:
                v=(b-a)
                def detail(t,angle,r):
                    return p(a+t*v,mid+angle*d,r+2*sin(pi*t))
                if i in (1,2,3):
                    offset=rand.uniform(-.18,.18)
                    for branch in (-1,1):
                        fissure=[detail(t,offset+dx*branch,h) for t,dx,h in
                                 [(.15,.02,2.5),(.33,-.07,2.1),(.52,.12,2),(.81,.22,2.3)]]
                        tube(fissure,[.11,.68,.43,.09],black,wood,5)
                for s in (-1,1):
                    line=[detail(t,offset*s,r) for t,offset,r in
                          [(.84,0,2.14),(.66,.25,2.42),(.42,.37,2.54),(.28,.26,2.74),
                           (.26,.08,2.83),(.38,.07,2.68),(.405,.2,2.38)]]
                    tip(line,[.19,1.14,1.65,1.86,1.49,.93,.15],brass if j%4 else gold,n=5,k=2)
                bead(detail(.61,0,2.6),1.72,oxide)
            if i in (2,3):
                chip=rand.uniform(-.35,.35)
                tube([p(a+(b-a)*t,mid+d*(chip+delta),h) for t,delta,h in
                      [(.18,.15,2.95),(.35,.05,3.55),(.44,.12,3.98),(.71,-.05,3.21)]],
                     [.1,.57,.41,.1],coal,wood,5)
        # Ridged cast rims; inlaid buttons along the lips.
        plate([(a-.06,.2),(a,4),(a+.12,5.8),(a+.34,5.15),(a+.42,.47)],iron if i%2 else brass)
        border(a+.055,5,1.1,gold)
        border(a+.28,5.53,1.32,brass if i%2 else oxide)
        for j in range(16):
            bead(p(a+.18,j*tau/16,5.6),1.49 if i else 1.1,lip if j%2 else green)
        if i in (2,3):
            # Raised ribs cross the grain and bridge opposing axles.
            for s in (-1,1):
                path=[p(a+(b-a)*t,s*g,r) for t,g,r in
                      [(.2,1.38,4),(.42,1.13,5.1),(.65,.77,5.3),(.71,.39,6),(.57,.14,5),(.41,.28,5)]]
                tip(path,[1.3,3.5,4.4,3.6,2.3,.47],brass,n=8,k=4)
                tip([V(q)+V((1.3,0,1.78)) for q in path],[.2,.93,1.23,1.4,.87,.11],lip,n=5)
            bead(p(a+(b-a)*.4,0,5),4.8,clay,paint,12)
    # Copper yokes over the ends of the hinge pins; axle centres must match
    # the corresponding FK chains exactly.
    axles=((-57,42,368),(-28,56,321),(9,63,277),(43,54,239))
    for j,(x,y,z) in enumerate(axles):
        r=(14.4,16.9,18.4,16.2)[j]
        for s in (-1,1):
            def at(d):return (x,s*(y+d),z)
            rod(at(-21),at(-4),r+4,coal,wood,20)
            tube([at(d) for d in (-11,-9,-4,0,2)],[r+2,r+5,r+5,r+2,r-2],oxide,metal,22)
            rod(at(-6),at(-3),r+5.4,gold,metal,22)
            ell(at(0),(r,r*.51,r),oak,wood,16,9)
            for k in range(8):
                a=tau*k/8
                bead((x+(r+1)*cos(a),s*y,z+(r+1)*sin(a)),1.55,gold)
            # Locks extend towards the chest; small ring of corrosion.
            rod((x+7,s*(y-8),z),(x+r+7,s*(y-8),z),5.74,iron,metal)
            circ(x+r+7,s*(y-8),z,5.46,5.46,.86,brass,n=14)
            bead((x+r+7,s*(y-8),z),2.73,green)
    # Twin suspension eyes, exact cord attachment coordinates lie in bores.
    for s in (-1,1):
        rod((-53,s*17,406),(-48,s*35,410),7.18,oak,wood)
        rod((-48,s*35,403),(-48,s*35,412),6,iron)
        circ(-48,35*s,420,7.5,9.75,3.22,brass,n=26)
        circ(-45.5,35*s,420,7.5,9.75,.69,gold,n=24)
        # Worn strips of the festival sash are still knotted to the yoke.
        tube([(-63,s*36,380),(-81,s*44,361),(-83,s*54,330),
              (-98,s*51,303),(-94,s*61,282),(-87,s*65,262)],
              [4,5,5.2,3.46,2.7,.32],blood,cloth,6)
        tube([(-61,s*35,378),(-72,s*49,362),(-80,s*55,331),
              (-94,s*53,321),(-85,s*63,296)],[2.7,3.4,2.4,1.1,.08],stain,cloth,6)
        # Dark sinews over the back; staggered height and end thickness.
        for k in range(4):
            path=[p(1.4+j*.46,s*(2.05+k*.22+.22*sin(j*.53+k)),5+2*sin(j*.61+k)) for j in range(20)]
            tube(path,[.8+1.58*sin(pi*i/19) for i in range(20)],rand.choice([coal,oak,iron]),wood,7)
    plate([(-.18,-6),(-.12,-2),(.17,4),(.33,4)],brass)
    border(.11,4.1,1.58,gold)
    for j in range(7):
        bead(p(-.085,j*tau/7,-5),2.28,green)
    assert max(abs(v[1]) for v in parts['MulingBody'][2])<=75

def weight():
    joint('MulingWeight',(0,0,0))
    rand=Random(2523)
    def point(a,z,r):
        return V((r*cos(a),r*sin(a),z))
    def hoop(z,r,k,c,n=48):
        braid(0,0,z,r,r,k,c,metal,n=n)
    def cast(z,h,r,c):
        k=min(2,h*.28)
        loom([(z,r-k,r-k),(z+k,r,r),(z+h-k,r,r),(z+h,r-k,r-k)],c,metal,48)
    # The core is a bound vertical timber rather than a bell. A low base
    # projects past the shaft, leaving space for the interior dragon head.
    loom([(4,77,77),(11,82,82),(25,79,79),(36,71,71),(48,68,68),(153,68,68),
          (174,72,72),(191,61,61),(197,37,37)],coal,wood,48)
    for k in range(24):
        a=tau*k/24
        rows=[]
        for z,r in [(19,74),(32,75),(56,69),(148,69),(167,72),(184,68)]:
            rows.append([point(a+u,z,r+off) for u,off in
                         [(-.129,-4),(-.129,.71),(-.103,3.3),(.103,3.3),(.129,.71),(.129,-4)]])
        solid(rows,value(rand.choice((cedar,oak,oak,stain,burl)),rand.uniform(.8,1.1)),wood)
        for j in range(3):
            z=rand.uniform(49,122)
            ang=a+rand.uniform(-.084,.074)
            n=rand.uniform(9,27)
            tube([point(ang+d,z+n*t,72.36) for d,t in
                  [(.014,0),(.002,.42),(.009,.49),(-.02,1)]],[.12,.89,.53,.12],coal,wood,4)
        if k%4==0:
            for z in (43,147):
                path=[point(a+shift,z+t*(1 if z<60 else -1),r) for shift,t,r in
                      [(-.16,0,77),(-.13,12,75),(0,32,73),(.13,12,75),(.16,0,77)]]
                tip(path,[2,3.4,1.8,3.4,2],oxide,n=7)
    for z,r,h,c in [(1,88,10,iron),(10,84,20,brass),(29,82,6,iron),(34,79,11,oxide),
                    (151,78,9,brass),(159,79,17,iron),(175,81,6,brass),(181,72,8,oxide)]:
        cast(z,h,r,c)
    for z,r,k,c in [(2.7,88,1.8,brass),(8,87,2.61,gold),(12,84,1.7,iron),(29,84,1.92,lip),
                    (36,79,1.61,brass),(43,79,1.55,gold),(152,78,1.4,gold),(158,78,2.1,oxide),
                    (162,79,1.8,brass),(176,82,1.76,gold),(184,72,1.47,brass)]:
        hoop(z,r,k,c)
    for k in range(20):
        a=tau*k/20
        # Broken thunder key pattern round the base and upper band.
        path=[point(a+u,z,84.3) for u,z in [(-.149,14),(-.149,26),(.089,26),
             (.089,17.6),(-.066,17.6),(-.066,22),(.024,22)]]
        tube(path,1.17,gold if k%3 else oxide,metal,5)
        bead(point(a,168,79.6),3.28,gold if k%4 else green)
        bead(point(a+.15,38,79.2),1.55,lip)
        tip([point(a-v,170-d,79.5) for v,d in [(.134,1),(.066,-3),(0,-4),(-.084,-2),(-.13,3)]],
            [.21,1.27,1.5,1.19,.22],brass,n=5,k=2)

    # A relief dragon coils once around the stave shaft. Scales turn with
    # the helix; undercut whiskers and a forked crest read in silhouette.
    def coil(t):
        # tail emerges from the upper binding behind the face
        return -tau*1.08*(1-t),148-79*t+8*sin(9*t)
    path=[point(*coil(i/90),73.1) for i in range(91)]
    tube(path,[2+13.4*min(1,(i/90)*1.7) for i in range(91)],brass,metal,14)
    for j in range(32):
        t=(j+1)/33.
        a,z=coil(t)
        k=.28+.72*min(1,t*1.7)
        for direction in (-1,1):
            arc=[point(a+k*u,z+direction*v*k,73+k*r) for u,v,r in
                 [(-.095,14,2),(-.097,8,13),(-.033,3,15.4),(.052,0,16.2)]]
            tip(arc,[.28,1.42*k,1.68*k,.47],gold if j%3 else iron,n=5,k=2)
        if j%2:
            tip([point(a,z,73+14*k),point(a-.064,z+4*k,73+18*k),
                 point(a-.15,z+6*k,73+19*k)],[3.65*k,2.15*k,.14],gold,n=6,k=2)
    def scale_head(point3,k,down=False):
        def bulge(u,v,d,w,h,r,c,m=metal):
            center=point3(u,v,d)
            rad=(w*k,h*k,r*k) if down else (r*k,w*k,h*k)
            ell(center,rad,c,m,14,8)
        def line(knots,rs,c,n=7):
            tip([point3(*q) for q in knots],[k*r for r in rs],c,n=n,k=3)
        bulge(0,0,1,23,24,9,iron)
        bulge(0,2,7,21,21,8,brass)
        bulge(0,-7,13,10,12,6,gold)
        bulge(0,-16,11,16,8,6,brass)
        bulge(0,-20,14,10,3,1.8,black,paint)
        bulge(0,-13,17,14,6,4,lip)
        for s in (-1,1):
            def trace(seq,widths,c):
                line([(u*s,v,d) for u,v,d in seq],widths,c)
            # Brow, orb, nostril, lips and sweeping pair of antlers.
            bulge(s*10,3,11,8.54,7,3.68,coal,paint)
            bulge(s*10,3,14.5,4.3,4.4,3.27,oxide)
            bulge(s*10,3,17,1.9,2.5,1.4,amber,paint)
            bulge(s*8,-12,20,3.4,2.03,1.25,iron,paint)
            trace([(1,6,15),(6,9,15),(14,13,11),(25,17,5),(33,25,2)],[1,3.1,4.3,3.3,.25],lip)
            trace([(10,16,8),(18,25,6),(27,28,4),(29,39,8),(24,46,8)],[4.4,3.59,3.11,1.9,.15],gold)
            trace([(23,28,5),(36,34,4),(43,31,5)],[2.18,1.26,.11],brass)
            trace([(7,-14,18),(14,-13,16),(27,-5,9),(37,-8,1),
                   (41,-17,.8),(34,-19,4),(33,-14,4)],[1.4,2.1,1.94,1.42,1.25,.83,.15],lip)
            trace([(17,-2,10),(24,5,6),(34,6,3),(40,15,2)],[3.8,3.6,2.43,.21],brass)
            trace([(13,-19,11),(20,-25,7),(21,-33,5),(28,-37,4)],[3.2,2.8,2.01,.17],gold)
            trace([(7,-23,13),(8,-31,7),(5,-37,7),(2,-44,5)],[2.85,2.46,1.89,.16],brass)
            trace([(6,-18,18),(8,-20,18),(7,-23,17)],[1.59,1.03,.16],lip)
        line([(0,9,15),(0,18,11),(-5,24,6),(0,32,4),(1,39,4)],[1,3.7,3.2,2.95,.17],gold)
    scale_head(lambda u,v,d:point(u/76,84+v,73+d),1.)
    # The bottom medallion faces the player. Set its relief *inside* a
    # heavy outer rim with an overhanging bole so the lowest point is z=0.
    for r,h,k,c in [(82,1.4,1.4,gold),(77,2,1.4,oxide),(58,1.4,1.33,brass)]:
        hoop(h,r,k,c)
    for j in range(24):
        a=tau*j/24
        bead(point(a,3.24,68),2.78,gold)
    # Shift all of the shaft geometry upwards to accommodate the dragon.
    # The final normalized height is shared by the shaft and its eye.
    vertices=parts['MulingWeight'][2]
    vertices[:]=[(x,y,z*.89+22) for x,y,z in vertices]
    # Eight carved clouds surrounding the central mask.
    for j in range(8):
        a=tau*j/8
        line=[point(a+d,z,r) for d,r,z in
              [(-.32,58,23),(-.24,69,19),(-.03,75,17),(.15,67,16),
               (.09,57,16),(-.075,58,16),(-.05,66,18),(.028,65,18)]]
        tip(line,[.41,3.5,4.1,3.2,2.8,2.2,1.94,.27],brass)
    scale_head(lambda u,v,d:(v,u,22-d),1.,True)
    cast(196,4,32,brass)
    cast(192,7,48,iron)
    cast(189,5,59,oxide)
    # Forged bail and the neck that anchors it into the cap.
    rod((0,0,189),(0,0,203),19,iron)
    circ(0,0,217,20,18,5,brass,n=36)
    for side in (-1,1):
        circ(4.35*side,0,217,20,18,.87,gold,n=32)
        rod((0,17*side,191),(0,16*side,205),5,oxide)
    low=min(z for x,y,z in vertices)
    high=max(z for x,y,z in vertices)
    assert 0<=low<2 and 239<high<241,(low,high)
    vertices[:]=[(x,y,z-low if z<4 else 240*z/high if z>232 else z) for x,y,z in vertices]

def weather(name):
    # Slow weathering at contact edges and irregular scabs of blue-grey
    # oxidation. The shader adds the smaller pores in local space.
    _,_,vertices,faces,pigments=parts[name]
    for i,(face,(dye,slot)) in enumerate(zip(faces,pigments)):
        if slot not in (metal,wood):
            continue
        pt=sum((V(vertices[v]) for v in face),V((0,0,0)))/len(face)
        x,y,z=pt
        cloud=sin(.163*x+.178*y+sin(.12*z))*cos(.21*y+.087*z)+.36*sin(.33*x-.23*y+.42*z)
        chip=.7*sin(.501*x+cos(.604*y))*cos(.314*z+.026*y)
        if slot==metal:
            gain=min(.88,max(0,cloud+.58*chip-.46))
            dye=mix(dye,green,gain)
        pigments[i]=(value(dye,.93+.12*cloud+.16*chip),slot)

def build():
    body()
    weight()
    weather('MulingBody')
    weather('MulingWeight')
