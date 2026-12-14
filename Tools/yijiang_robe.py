"""Gilded seated figure, collar jewellery, robe and released palms.

The body, palms and trailing brocade are modelled in the same rest frame as
the crown. The shoulder centres remain fixed during the arm revolutions.
"""
from math import sin, cos, pi, tau, exp
from mathutils import Vector as V
from pilgrim_shapes import colour, value, solid, joint, tube, smooth, ell

brass, satin, gilt, edge, shade, dark, burn, ink, indigo, teal, pearl, amber = map(
    colour,'AD773F D9AA71 E1B46D F1CC8F 674028 36251F 86522A 121A20 24333B 356765 E7CE9F B45831'.split())
metal='Bronze'
cloth='Silk'
skin='Skin'
enamel='Lacquer'


def samples(n):
    return [k/n for k in range(n+1)]


def spline(rows,t):
    n=len(rows)-1
    u=max(0.,min(float(n),t))
    i=min(int(u),n-1)
    a,b,c,d=rows[max(0,i-1)],rows[i],rows[i+1],rows[min(n,i+2)]
    r=u-i
    return tuple(y+r*.5*((z-x)+r*(2*x-5*y+4*z-w+r*(3*(y-z)+w-x))) for x,y,z,w in zip(a,b,c,d))


def closed(path,r,c=gilt,n=6):
    path=list(path)
    tube(path+[path[0]],r,c,metal,n,True)


def bead(p,r,c=gilt,m=metal):
    ell(p,(r*.9,r,r),c,m,8,5)


def scroll(point,scale=1.,tone=gilt):
    # Raised wire set with a polished cabochon at the root.
    path=[(0,0),(4,1),(9,2),(13,5.5),(13,9),(11,11),(8,10.5),(7,8),(8,6.8),(9,7.4)]
    smooth([point(x*scale,y*scale) for x,y in path],
           [r*scale for r in [.24,.88,1,1.06,1,.94,.77,.65,.51,.17]],tone,metal,6,2)
    smooth([point(x*scale,y*scale) for x,y in [(4,1),(8,3),(10,6)]],
           [.7*scale,.84*scale,.09],edge,metal,5,2)


def lozenge(frame,r=1):
    def pt(u,v,h=0):
        return V(frame)+V((h,u,v))*r
    ell(pt(0,0),(2.7*r,6.1*r,7.8*r),burn,metal,12,6)
    closed([pt(5.1*sin(a),7.7*cos(a),1.43) for a in (i*tau/16 for i in range(16))],r,gilt,6)
    ell(pt(0,0,2),(2.6*r,3.7*r,5.8*r),teal,enamel,12,7)
    for j in [-1,1]:
        for k in [-1,1]:
            smooth([pt(j*x,k*y,z) for x,y,z in [(0,8,0),(4,5,1),(7,4,1),(9,0,0)]],
                   [.31*r,1.25*r,1.07*r,.22*r],brass,metal,6,2)
        bead(pt(0,j*8,0),1.55*r,edge)


# Cloth cut in the round. At the lap the centreline bends towards the knees.
# The taper immediately below it leaves the front of the pedestal visible.
bodice=[
    (108,68,82,0),(116,75,87,2),(137,73,85,5),(161,71,82,7),
    (187,66,79,9),(216,66,80,13),(240,69,83,22),(256,70,85,26),
    (271,67,82,24),(282,60,75,17),(293,50,65,8),(309,42,58,2),
    (329,37,49,0),(345,35,45,0),(360,36,46,0),(378,39,50,1),
    (392,41,53,1),(408,39,55,1),(423,35,57,-1),(436,29,57,-2),
    (445,25,49,-1),(452,21,33,0),(459,17,20,0),(465,16,17,0),
    (481,17.5,18,1),(495,17,17,1)]


def robe(a,z,lift=0):
    i=0
    while i<len(bodice)-2 and z>bodice[i+1][0]:
        i+=1
    t=(z-bodice[i][0])/(bodice[i+1][0]-bodice[i][0])
    _,rx,ry,px=spline(bodice,i+t)
    # Deep, oblique folds over the lap and fine gathered ridges at the waist.
    k=1/(1+exp((z-300)*.12))
    lap=exp(-((z-267)/33.)**2)
    chest=exp(-((z-398)/23.)**2)
    r=a+.0017*(263-z)+.088*sin(2*a+.021*z)
    crease=k*(3.4*sin(12*r)+1.93*cos(19*r+.03*z)+1.24*sin(31*r-.016*z))
    crease+=.57*sin(10*a+z*.09)*exp(-((z-345)/51)**2)
    crease+=lap*max(0,cos(a))*(7.3-15*cos(5*a))
    crease+=chest*max(0,cos(a))*(2.4-3.4*cos(6*a))
    return V((px+cos(a)*(rx+crease+lift),sin(a)*(ry+crease+lift),z))


def panel(point,n,m,c,material=cloth,depth=1.0):
    # A solid fabric ribbon. Each row follows the left edge through to the
    # right edge; normals are derived from the parameter tangents.
    ts=samples(n)
    us=samples(m)
    rings=[]
    for t in ts:
        mids=[V(point(t,u)) for u in us]
        front=[]
        back=[]
        for i,p in enumerate(mids):
            tangent=mids[min(m,i+1)]-mids[max(0,i-1)]
            down=V(point(min(t+.01,1),us[i]))-V(point(max(0,t-.01),us[i]))
            normal=tangent.cross(down).normalized()*depth
            front.append(p+normal)
            back.append(p-normal)
        rings.append(front+back[::-1])
    solid(rings,c,material)


def silhouette():
    # Seated underrobe, fitted tunic and throat share a continuous surface.
    n=96
    heights=[108+i*3 for i in range(130)]
    def dye(i):
        z=heights[min(i//n,len(heights)-1)]
        a=i%n*tau/n
        if z<300:
            return value(indigo if z<276 else dark,.80+.18*sin(12*a+.09*z)+.13*cos(23*a-.01*z))
        return value(brass,.90+.10*cos(a*10+.04*z)+.12*sin(7*a-.02*z))
    for bottom,top,mat in [(0,64,cloth),(64,105,metal),(105,len(heights)-1,skin)]:
        rows=[[robe(j*tau/n,z) for j in range(n)] for z in heights[bottom:top+1]]
        solid(rows,lambda i: dye(i+bottom*n) if mat!=skin else satin,mat)
    # Drapes are raised from the robe along their individual sewing lines.
    for s in [-1,1]:
        for j in range(8):
            def fold(t,u):
                z=305-194*t
                a=.14+j*.315+.07*sin(2*j+t*3)+.1*t
                a+=.148*(2*u-1)
                return robe(s*a,z,(2+6*t)*sin(pi*u)**1.9+1.4)
            panel(fold,24,7,ink if j%3 else indigo,cloth,1.11)

        # Brocade strips fall from the waist and curve out over each knee.
        def drape(t,u):
            z=336-212*t + (3*cos(t*3)+12*t)*u
            a=.19+.68*t+.22*sin(t*3.9)+(.24+.34*t)*u
            return robe(s*a,z,7.7+5*t+3*sin(pi*u)+1.4*cos(4*pi*u))
        panel(drape,32,9,shade,cloth,.77)
        for u,r,c in [(.01,1.42,brass),(.1,.53,gilt),(.9,.59,edge),(.99,1.36,brass)]:
            tube([drape(t,u)+V((.47,.48*s,0)) for t in samples(32)],r,c,metal,6)
        for j in range(4):
            t0=.22+j*.19
            scroll(lambda x,y: drape(t0+x*.008,.27+.032*y)+V((.91,s*.92,0)),1.14,brass)
        # High diagonal collar over the fitted tunic.
        def crossover(t,u):
            a=1.23-1.74*t + (.08-.02*t)*sin(t*pi)
            z=445-103*t-15*u*sin(pi*.7*t)-1.8*u
            return robe(s*a,z,1.4+u*.7+1.7*sin(u*pi)+(2.7 if s==1 else 0))
        panel(crossover,26,5,brass,cloth,.65)
        for u,r,c in [(0,1.12,edge),(.73,.68,burn),(1,1.36,gilt)]:
            tube([crossover(t,u) for t in samples(27)],r,c,metal,6)
        for j in range(3):
            scroll(lambda x,y: robe(s*(.1+.29*j+.021*x),364+8*j+y,2),1.02,edge)
    # Paired upturned hems framing the knees.
    for i in range(2):
        def valance(t,u):
            a=(t-.5)*3.58
            z=339+i*9-20*u+7*sin(2*a+.7*i)-23*cos(a)
            return robe(a,z,min(1.,1.8-abs(a))*(8.1+5.4*i+1.7*sin(pi*u)+1.5*cos(a*11)))
        panel(valance,50,6,shade if i==0 else burn,cloth,.72)
        for u,r,c in [(1,1.46,gilt),(.83,.71,edge),(.04,1.27,gilt)]:
            tube([valance(t,u) for t in samples(50)],r,c,metal,6)
        if i:
            for j in range(-5,6):
                p=valance(.5+j*.081,.45)
                scroll(lambda x,y:valance(.5+j*.081+(x-6)*.0046,.71-y*.051)+V((.9,.13*j,0)),.9,brass)
                bead(p+V((1.6,0,0)),1.68 if j%2 else 2.35,gilt)


def jewellery():
    for i in range(2):
        def pleat(t,u):
            a=t*tau
            low=301-3*i+7*sin(a+.75*i)
            return robe(a,low+30*u,2.4+1.7*sin(6*a+u*4)*sin(pi*u)+i+1.1*cos(a*4))
        panel(pleat,52,6,shade if i==0 else burn,cloth,1.4)
    for z,h,r,c in [(346,19,3,shade),(451,5.5,1.5,brass)]:
        rows=[[robe(a,z+h*(t-.5)+1.5*sin(a),r+.3*sin(t*pi)) for a in (j*tau/64 for j in range(64))]
              for t in samples(5)]
        solid(rows,c,metal)
    for z,d,r,c in [(337,2.6,2.4,burn),(342,3,1.22,gilt),(350,3.2,2.2,edge),
                    (356,2.7,1.13,brass),(449,1.7,1.84,burn),(453,1.5,1.18,gilt)]:
        closed([robe(tau*i/64,z+1.5*sin(i*tau/64),d) for i in range(64)],r,c)
    for s in (-1,1):
        for j in range(4):
            a=.36+j*.37
            bead(robe(s*a,346,3.6),2.81,edge if j%2 else amber)
            scroll(lambda x,y:robe(s*(a-.2+x*.025),334+y,4.3),.92,gilt)
    lozenge((42,0,345),1.44)
    # Three nested strings of garnets and old gold above a suspended jewel.
    for i,h in enumerate((437,424,402)):
        def strand(t):
            a=t*(2.01-.155*i)
            z=h+(452-h)*sin(t*pi*.5)**2
            return robe(a,z,4.2+i*.85)
        tube([strand(j/30) for j in range(-30,31)],1.25 if i==0 else .91,brass,metal,7)
        n=13+i
        for j in range(-n,n+1):
            p=strand(j/n)
            bead(p,2.28 if j%3==0 else 1.62,
                 (amber if i==1 else teal) if j%3==0 else (edge if j%2 else gilt),
                 enamel if j%3==0 else metal)
    for s in (-1,1):
        scroll(lambda x,y: robe(s*(.1+.015*x),407+y,5.5),1.3,gilt)
        for j in range(3):
            a=s*(.153+j*.19)
            start=robe(a,401+j*3,6)
            stop=robe(a,387+6*j,5)
            tube([start,stop],.59,gilt,metal,5)
            bead(stop,2,pearl)
    lozenge((43.5,0,399),1.2)
    lozenge((38,0,427),.72)
    for j in range(3):
        a=381-j*6
        bead(robe(0,a,4.5),1.72 if j<2 else 2.9,gilt if j<2 else teal)


def grace(side):
    joint('YiGraceL' if side>0 else 'YiGraceR',(0,0,0))
    s=side
    tilt=side*.5
    # The cross-sections follow the changing tangent from deltoid to wrist.
    # The inner elbow is slightly concave and the wrist is flattened.
    guide=[
        (-2,52,452,4,4),(-1,52,450,12,11),(0,54,444,16,16),
        (0,55,435,18.5,18.5),(0,57,426,18.1,17),(1,61,415,16.7,16),
        (2,65,401,15.4,14.6),(4,70,388,14.1,13.4),(8,75,373,12.5,12),
        (14,79,365,12.5,11.8),(21,85,359,14.1,13.6),
        (32,92,350,13.4,12.7),(44,102+tilt,339+tilt,11.9,11.5),
        (55,113+tilt,327+tilt,9.4,9.8),(62+2*tilt,121+2*tilt,319+2*tilt,7.8,9.1),
        (67+3*tilt,127+2*tilt,313+3*tilt,6.3,8.2)]
    last=len(guide)-1
    def pos(t):
        x,y,z,p,q=spline(guide,t)
        return V((x,s*y,z))
    def frame(t):
        d=(pos(t+.024)-pos(t-.024)).normalized()
        ex=V((1,0,0))
        ey=d.cross(ex).normalized()
        ex=ey.cross(d)
        return ex,ey
    def limb(t,a,lift=0):
        ex,ey=frame(t)
        p,q=spline(guide,t)[3:]
        return pos(t)+ex*((p+lift)*cos(a))+ey*((q+lift)*sin(a))
    arcs=[tau*i/28 for i in range(28)]
    solid([[limb(t*last,a) for a in arcs] for t in samples(48)],
          lambda i:value(satin,.89+.10*cos(arcs[i%28])),skin)
    for low,high,c,trim in [(5.59,6.18,shade,brass),(6.19,6.88,brass,gilt),
                            (11.27,11.96,brass,gilt),(12.06,13.42,shade,brass),
                            (13.48,13.94,brass,edge),(14.14,14.39,burn,gilt)]:
        solid([[limb(low+(high-low)*t,a,h) for a in arcs]
               for t,h in [(0,.56),(.04,1.28),(.5,1.73),(.96,1.28),(1,.56)]],c,metal)
        for t in (low,high):
            closed([limb(t,a,1.52) for a in arcs],.78,trim)
    for i in range(9):
        a=(i-4)*.58
        bead(limb(6.45,a,1.94),1.98,teal if i%2 else edge)
        pattern=[(12.13,0),(12.67,.31),(13.28,0),(12.67,-.31)]
        closed([limb(t,a+b,1.84) for t,b in pattern],.72,gilt,5)
        bead(limb(12.68,a,2.13),1.53,amber if i%2 else edge)
    lozenge(limb(6.35,0,2.82),.77)

    def veil(t,u):
        # The mantle is broad across the shoulder, rolled over the elbow,
        # then falls in deep bronze folds behind the forearm.
        rows=[(-4,29,446,6,8),(-3,41,445,8,11),(-4,55,443,14,14),
              (-6,64,430,11,13),(-7,73,410,12,15),(-11,81,389,17,16),
              (-13,88,373,22,15),(-19,94,348,22,13),(-26,99,308,24,12),
              (-31,91,271,25,12),(-32,101,234,23,16),(-39,96,205,18,16),
              (-41,81,156,12,7)]
        x,y,z,w,h=spline(rows,t*(len(rows)-1))
        v=(2*u-1)
        twist=1/(1+exp((t-.51)*19))
        dr=2.87*sin(4*pi*u-2*t)+1.42*sin(8*pi*u+2*t)
        return (x+v*w*1.1+(1-twist)*dr,
                s*(y+(1-v*v)*h*.81+dr*twist-v*h*(1-twist)),
                z+(1-v*v)*h*.67*twist-6.5*v+9*(1-twist)*cos(2.9*u))
    panel(veil,36,13,shade,cloth,.75)
    for u,r,c in [(0,1.91,brass),(.17,1.01,burn),(.82,1.0,brass),(.94,.81,edge),(1,1.86,brass)]:
        tube([veil(t,u) for t in samples(36)],r,c,metal,6)

    # The front loop is separate so its edge sits proud of the upper arm.
    def fall(t,u):
        rows=[(6,23,451,4),(21,36,425,5),(27,49,397,7),
              (29,59,375,8),(32,68,347,9),(30,83,327,9),
              (15,103,315,6),(1,110,310,8),(-2,111,288,10),
              (-4,100,240,13),(-13,109,205,7),(-34,88,168,3)]
        x,y,z,w=spline(rows,t*(len(rows)-1))
        v=u*2-1
        k=1/(1+exp((t-.48)*18))
        return V((x+2.1*cos(5.8*u+.5*t)+.92*sin(14*u)-w*v*(1-k),
                  s*(y+w*v*k+w*.4*v*(1-k)),z+w*v*.86*k+7*v*(1-k)))
    panel(fall,44,9,burn,cloth,.79)
    for u,c,r in [(.01,gilt,1.28),(.16,edge,.63),(.82,brass,.93),(.99,gilt,1.31)]:
        tube([fall(t,u) for t in samples(44)],r,c,metal,6)
    for k in range(4):
        def sprig(x,y):
            return fall(.026+.117*k+x*.0069,.31+y*.041)+V((.98,0,0))
        scroll(sprig,.92,gilt)
        bead(sprig(2,1),1.39,edge)

    # A fluted shoulder clasp anchors the suspended front loop.
    el=V((28,37*s,423))
    for i in range(8):
        a=tau*i/8
        pts=[el+V((h,s*j*cos(a),j*sin(a))) for h,j in [(0,0),(2,3),(1.8,6),(0,10)]]
        smooth(pts,[1.13,2.71,1.9,.19],brass if i%2 else gilt,metal,7,2)
    bead(el+V((3,0,0)),3.69,amber,enamel)

    # Palm axes face the audience. v increases from the little finger to
    # the thumb, so each hand receives a proper mirror rather than a twist.
    across=V((0,s*.83,.56)).normalized()
    d=V((.21+.07*s,s*.56,-.83)).normalized()
    normal=across.cross(d).normalized()*(-s)
    root=pos(14.91)
    def palm(u,v,w):
        return root+u*d+v*across+normal*w
    shapes=[(-4,7.2,5.6,0,0),(1,8.7,5.54,0,.58),(8,10.8,5.87,-.06,1.81),
            (14,11.8,4.36,-.38,2.4),(19,11.2,3.26,-.89,2.27),(22,9.9,1.93,-1.07,1.71)]
    loops=[]
    for x in samples(16):
        u,w,h,v,j=spline(shapes,x*5)
        loops.append([palm(u,v+w*cos(a),j-s*h*sin(a)+1.16*cos(2*a)*sin(pi*x)+.82*sin(3*a)*sin(pi*x))
                      for a in arcs])
    solid(loops,satin,skin)
    for offset,spread,length,r0,angle in [(-8.41,-6.4,17.4,2.11,4),(-4.09,-2.99,21.8,2.47,6.4),
                                           (1.64,.77,24.6,2.62,5.5),(7.23,5.96,21.84,2.45,2.82)]:
        path=[]
        radii=[]
        for u,w,r in [(0,1,1.23),(.16,1.34,1.06),(.35,1.67,.93),(.45,1.83,.97),
                      (.54,2,.85),(.69,2.2,.77),(.76,2.2,.82),(.91,2.12,.73),(1,2.18,.55),(1.05,2.29,.07)]:
            y=offset+spread*u**1.08
            flex=w+u*u*angle*(1+.12*side)
            path.append(palm(18.26+u*length,y,flex))
            radii.append(r0*r)
        smooth(path,radii,satin,skin,10,2)
        # A slim chased ring sits at the base of the second digit.
        if offset==-4.09:
            middle=path[1].lerp(path[2],.38)
            axis=(path[2]-path[1]).normalized()
            ex=normal.cross(axis).normalized()
            ey=axis.cross(ex)
            closed([middle+2.56*(cos(a)*ex+sin(a)*ey) for a in arcs[::2]],.65,edge)
            bead(middle+normal*2.52,1.17,teal)
    smooth([palm(*v) for v in [(4,4.2,1),(9,8,2),(14,13,3.1),(16,16,3.8),
                                (19,19.6,5.65),(22,22.34,8.6),(22.7,22.77,9.1)]],
           [3.1,4.85,3.32,3.17,2.48,1.84,.62],satin,skin,11,3)


def build():
    joint('YiVesture',(0,0,0))
    silhouette()
    jewellery()
    grace(1)
    grace(-1)
