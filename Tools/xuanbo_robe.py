"""Yi Jiang · Xuanbo. Loose hands, rounded shoulders and a double silk stole.

Rest coordinates use +X toward the viewer and +Y on screen left. The arm
parts rotate with the existing shoulders. Keep the central lamp independent.
"""
from math import pi, tau, sin, cos, exp
from mathutils import Vector as V
from pilgrim_shapes import joint, value, ell, solid, tube, smooth
from yijiang_robe import robe, panel, spline, samples, closed, bead, skin, cloth, enamel, metal
from lotus_robe import (leaf, seat, satin, brass, light, gilt, honey, umber, brown,
                        ink, deep, reed, teal, rust, pearl)


def silhouette():
    n=96
    arcs=[i*tau/n for i in range(n)]
    for start,end,num,mat in [(108,298,53,cloth),(298,386,24,metal),(386,495,36,skin)]:
        def dye(i):
            z=start+(end-start)*min(i//n,num)/num
            a=arcs[i%n]
            if mat==skin:
                return value(satin,(.78+.16*cos(a)+.06*sin(.3*z))*(.63+.37*min(1.,max(0.,(z-378)/47))))
            if mat==cloth:
                k=sin(12*a+.018*(263-z))
                return value(deep,.97+.36*k+.2*sin(26*a+.016*z))
            return value(brass,.72+.13*sin(a*12-.09*z)+.16*cos(8*a+.036*z))
        solid([[seat(a,start+(end-start)*t) for a in arcs] for t in samples(num)],dye,mat)
    # Satin brought across the lap in broad oblique folds, then parted.
    for s in (-1,1):
        for j in range(6):
            def fold(t,u):
                z=307-194*t+(3.8+3*j)*sin(t*pi)*u
                a=.009+.309*j+.098*sin(2*j+t*4)+.125*t+.37*u
                crease=(3.8+4.*t)*sin(pi*u)**1.76+.77*cos(u*5*pi+t*8)
                return seat(s*a,z,crease+.39)
            panel(fold,24,6,deep if j%3 else ink,cloth,.86)
            tube([fold(t,.51)+V((.9,s*.3,0)) for t in samples(26)],
                 [.12+.51*sin(pi*t) for t in samples(26)],reed,cloth,5)
        def edging(t,u):
            z=331-223*t+12*t*u+4*sin(6*t+u)
            a=.239+.64*t+.12*sin(t*6)+(.35+.12*t)*u
            return seat(s*a,z,8.4+3*t+1.8*sin(u*3*pi)+1.19*cos(8*u)-15*t**8-14.4*exp(-(t/.103)**2))
        panel(edging,36,10,brown,cloth,.87)
        for u,r,c in [(0,1.1,honey),(.099,.54,gilt),(.15,.46,brass),(.9,.51,honey),(1,1.1,brass)]:
            tube([edging(t,u)+V((.7,s*.49,0)) for t in samples(36)],r,c,metal,6)
        def stitched(t,u):
            return edging(t,u)+V((1.06,s*.71,0))
        tube([stitched(t,.51+.217*sin(23*t)) for t in samples(59)],.63,honey,cloth,5)
        for j in range(7):
            k=.13+.119*j
            sign=(-1)**j
            ps=[stitched(k+t*.079,.51+.217*sin(23*k)+sign*.22*sin(pi*t)) for t in samples(7)]
            tube(ps,[.23+1.2*sin(pi*t)**.7 for t in samples(7)],gilt,cloth,5)
    # Bias-cut layers drop toward the knot on the left hip. Let the gold
    # lining appear at the high points, mostly receding into shadow.
    for j in range(3):
        def pleat(t,u):
            a=(t-.5)*3.94
            z=327+j*8.5-u*(23-2*j)-8.1*cos(a)-8.7*sin(2.31*a+j*.7)+2.2*sin(6*a-j*.83)
            wave=.91*sin(3*pi*u+.8*sin(5*a))+.47*cos(7*pi*u+3*a)
            lift=6.2+j*2.36+wave+3.5*sin(pi*u)+.87*sin(9*a)-11.7*(1.-u)**2.6
            return seat(a,z,lift*min(1.,(2.03-abs(a))*4))
        panel(pleat,62,9,(brown,umber,brass)[j],cloth,.72)
        for u,r,c in [(1,1.06,honey),(.91,.43,gilt),(.06,.83,brass)]:
            tube([pleat(t,u) for t in samples(62)],r,c,metal,6)
        if j==2:
            for side in (-1,1):
                # Gilt sprigs curve along the hem in opposing directions.
                for i in range(6):
                    def petal(v,w,h):
                        t=.5+side*(.016+.068*i+.064*v)
                        return pleat(t,.53+.137*w+.18*cos(pi*v))+V((.84+h,side*i*.31,0))
                    leaf(petal,brass,honey,.32)


def bodice():
    # Shallow radial flutes in the front of the jacket.
    for s in (-1,1):
        for i in range(5):
            def gather(t,u):
                z=409-68*t+4.2*sin(4*t)*u+10.7*i*.25
                a=.188*i+.282*u+.212*sin(t*pi)+.14*(1-t)+.17*t*t
                return robe(s*a,z,1.3+3.26*sin(pi*u)*sin(pi*t)-4.5*(1.-t)**4)
            panel(gather,19,7,brass if i%2 else umber,cloth,.79)
        # The upper band is worn over the clavicle, curving into a soft Y.
        def border(t,u):
            z=450.-60*t-(6.+11*sin(pi*t))*u+3.7*sin(t*pi)
            a=1.64*(1-t)**1.41+.02*u
            return robe(s*a,z,3.74+1.7*sin(pi*u)+.8*cos(4*u*pi))
        panel(border,32,9,umber,cloth,.88)
        for u,r,c in [(0,1.4,brass),(.12,.63,gilt),(.88,.57,honey),(1,1.44,brass)]:
            tube([border(t,u) for t in samples(32)],r,c,metal,6)
        # Water chestnut leaves overlap the fabric. Each vein runs along
        # the curved embossed front, including around the shoulder bend.
        for i in range(5):
            def petal(t,w,d):
                a=s*(.04+.173*i+.206*t-.063*w)
                z=398.+5.55*i+16.9*t+4.41*w
                return robe(a,z,7.42+2.23*d+.31*i)
            leaf(petal,brass if i%2 else honey,gilt,.44)
            def lower(t,w,d):
                a=s*(.076+.195*i+.036*t+.093*w)
                z=400.+4.29*i-16.8*t-.6*w
                return robe(a,z,7.12+1.43*d-.31*i)
            leaf(lower,brass,gilt,.49)
            p=lower(.88,0,.37)
            q=lower(1.32,0,.66)
            tube([p,q],.45,brass,metal,6)
            bead(q,1.63,pearl)
        # Scalloped gold brocade tucks below the paired leaf collar.
        for i in range(5):
            def rib(t,w,d):
                a=.015+.148*i+.354*t+.065*w+.128*sin(pi*t)
                return robe(s*a,349+4.38*i+29*t-1.8*w,6.61+.54*i+2.5*d)
            leaf(rib,brass,honey,.39)
        for j in range(2):
            def scallop(t):
                a=1.34*t
                return robe(s*a,367+5.27*j+22*t-8.11*sin(t*pi),6.29+2.53*sin(t*pi))
            tube([scallop(t) for t in samples(28)],.57 if j else .93,honey,metal,6)
        # Two layers of the trailing end of the embroidered girdle.
        for j in range(2):
            def sash(t,u):
                a=.019+t*(1.51+.17*j)+.05*u
                z=351+13*j-17*t+8.71*sin(pi*t)-14*u+8.2*t
                return robe(a*s,z,3.2+1.19*j+1.48*sin(pi*u)-4.64*(1.-t)**7-6.*u**4)
            panel(sash,19,6,umber if j else brown,cloth,.76)
            tube([sash(t,.99) for t in samples(24)],.89,honey,metal,5)
    # The narrow sash rides obliquely above the hip bones. Two knotted
    # ropes and strands of hanging seeds replace a wide, rigid gold belt.
    def girdle(a,t):
        z=347+12.6*(t-.5)+4.9*sin(1.7*a)*cos(.5*a)**2-4*cos(a)
        return robe(a,z,7.8+1.78*sin(3*pi*t+.59*sin(a*6)))
    solid([[girdle(i*tau/72,t) for i in range(72)] for t in samples(10)],umber,cloth)
    for t,c,r in [(0,brass,1.06),(.156,gilt,.57),(.84,honey,.64),(1,honey,.92)]:
        closed([girdle(i*tau/72,t) for i in range(72)],r,c)
    for i in range(-4,4):
        def arc(t,h):
            a=(i+t)*.39
            return girdle(a,.82-.41*sin(pi*t))+V((cos(a),sin(a),0))*(h+2*sin(pi*t))
        tube([arc(t,1.39) for t in samples(12)],.72,honey,metal,6)
        bead(arc(.5,1.65),1.77,teal,enamel)
        bead(arc(.03,1.71),1.32,pearl)
    for a0 in (0,pi):
        def collar(t,u):
            return robe(a0+(t-.5)*pi,455-11*u-3.6*sin(pi*t),1.13+sin(u*pi))
        panel(collar,24,5,umber,cloth,.47)
        for u,r in [(.06,.71),(.27,.37),(.96,.89)]:
            tube([collar(t,u) for t in samples(25)],r,honey,metal,6)
    for j in range(2):
        def chain(t):
            h=432-13*j
            return robe(t*(1.55-.098*j),h+(453-h)*sin(t*pi/2)**2,5.38+1.03*j)
        tube([chain(i/32) for i in range(-32,33)],.89,honey,metal,6)
        for i in range(-13,14):
            bead(chain(i/13),1.59 if i%3 else 2.27,pearl if i%3 else (teal if j else rust),
                 metal if i%3 else enamel)
    # Chased medallions. The upper one binds the breast chains, the lower
    # one sits in front of the layered waist. Beads hang clear of the fold.
    for z,h,r in [(397,11.3,.91),(343,12.12,.88)]:
        centre=robe(0,z,h)
        for i in range(10):
            a=i*tau/10
            def point(t,w,d):
                y=3.8+t*(10.6 if i%2==0 else 8.2)
                return centre+V((d*1.32-2*t,y*sin(a)+3.1*w*cos(a),y*cos(a)-3.1*w*sin(a)))*r
            leaf(point,honey if i%2 else brass,gilt,.39)
        ell(centre,(3*r,5.9*r,6.9*r),umber,metal,14,7)
        closed([centre+V((1.9,5.7*sin(i*tau/22),6.7*cos(i*tau/22)))*r for i in range(22)],.99*r,gilt,6)
        ell(centre+V((3*r,0,0)),(2.82*r,4.74*r,5.83*r),honey,metal,14,7)
        for sign in (-1,1):
            def lotus(t,w,d):
                return centre+V((4.73+1.18*d,sign*(2.06*sin(t*pi)+1.51*w),9.72*t-4.86))*r
            leaf(lotus,brass,light,.32)
        bead(centre+V((5.74*r,0,0)),1.38,pearl)
    p=V((54,0,382))
    tube([p,V((51.4,0,357)),V((45.48,0,354))],.71,brass,metal,6)
    for i in range(4):
        bead((54-i*.5,0,379-i*4.73),2.43 if i==3 else 1.73,pearl if i%2 else honey)


def open_palm(s,root):
    # Palm held away from the ribs with the fingers pointing towards the
    # water. Bend around the metacarpals, keeping the thumb on the outside.
    down=V((.18+s*.057,s*(.44+s*.09),-.93)).normalized()
    across=V((0,-s*down.z,abs(down.y))).normalized()
    normal=across.cross(down).normalized()*(-s)
    # The wrists are not mirrors. The hand near the high curl rotates a
    # little further inward, leaving the outer thumb in silhouette.
    twist=.22-.061*s
    across,normal=(across*cos(twist)-normal*sin(twist),
                   normal*cos(twist)+across*sin(twist))
    def at(u,v,w):
        return root+down*u+across*v+normal*w
    form=[(-6,5.65,4.32,0,-1.46),(-.7,7.43,5.86,0,-.05),(5.2,8.49,5.26,0,.54),
          (9.9,9.74,4.69,.34,.89),(15.5,10.16,3.64,-.14,.85),
          (18.94,10.15,2.92,-.45,1.05),(21.14,9.44,1.71,-.22,1.25),(22.52,7.64,.48,-.45,1.16)]
    rings=[]
    for t in samples(22):
        u,w,h,k,o=spline(form,t*(len(form)-1))
        row=[]
        for i in range(32):
            a=tau*i/32
            side=cos(a)
            # The thumb pad, cupped centre and soft metacarpal knuckles
            # share the same surface, with the smallest digit set back.
            relief=sin(pi*t)*(-1.03*cos(5*side)+.61*side)
            relief+=.47*exp(-((t-.68)/.18)**2)*cos(12.9*(side-.17))
            pad=1.51*exp(-((t-.39)/.23)**2-((side-.61)/.34)**2)
            hollow=.76*exp(-((t-.56)/.26)**2-(side/.32)**2)
            warp=2.34*(side-.22)**2*t**3
            row.append(at(u-warp,k+w*side,o+s*h*sin(a)+relief+(pad-hollow)*max(0,s*sin(a))))
        rings.append(row)
    def palm_tone(i):
        a=tau*(i%32)/32
        t=min(i//32,22)/22
        return value(satin,.90+.095*sin(pi*t)-.13*exp(-((t-.53)/.17)**2)*max(0,s*sin(a))**8)
    solid(rings,palm_tone,skin)
    # Phalanges turn successively at the base, middle and tip. Curl the
    # small finger first, while the index and middle fingertips hang low.
    for j,(y,spread,length,rad,curl) in enumerate([
            (-7.42,-2.66,17.91,1.78,.91),(-3.07,-.8,21.69,2.06,.71),
            (1.91,.43,23.73,2.15,.53),(6.72,3.17,21.67,2.02,.33)]):
        start=18.67-(1.76,.4,0,.63)[j]
        turn=curl*(.825-.053*s)
        def reach(t):
            # Blend the two hinge angles into the basal inclination.
            angle=-.164+.32*turn+.10*j+.86*turn/(1+exp(30*(.415-t)))
            angle+=.46*turn/(1+exp(36*(.73-t)))
            return V((cos(angle),0,sin(angle)))
        pts=[]
        radii=[]
        for t,r,d in [(0,1.19,.3),(.11,1.11,.25),(.28,.93,-.09),(.43,1.012,-.1),
                      (.53,.88,.13),(.68,.79,.2),(.76,.89,.43),(.88,.78,.46),
                      (.95,.72,.37),(.992,.56,.3),(1.02,.16,.32)]:
            delta=sum((reach(t*(i+.5)/24) for i in range(24)),V())*(t*length/24)
            pts.append(at(start+delta.x,y+spread*sin(1.56*t)+.17*sin(t*pi),
                          delta.z+.99+d+.38*cos(pi*t*1.45)))
            radii.append(r*rad)
        smooth(pts,radii,satin,skin,12,2)
        # Local dorsal normal follows the last joint, even on curled tips.
        axis=(pts[-2]-pts[6]).normalized()
        side=(across-axis*across.dot(axis)).normalized()
        palm=side.cross(axis).normalized()*(-s)
        def nail(t,w):
            p=pts[6].lerp(pts[-2],t)
            r=rad*(.83-.219*t*t)
            return p+side*(r*.73*(2*w-1)*(.72+.28*sin(pi*t)))-palm*r*(1.-.19*(2*w-1)**2)
        panel(nail,6,5,pearl,skin,.111)
        # A narrow crease on the inside of the middle joint.
        for k in (3,6):
            axis=(pts[k+1]-pts[k-1]).normalized()
            side=(across-axis*across.dot(axis)).normalized()
            pad=side.cross(axis).normalized()*(-s)
            tube([pts[k]+radii[k]*(cos(a)*pad+sin(a)*side) for a in
                  (-.97,-.54,-.21,.1,.38,.71,.97)],.073,honey,skin,5)
        if j==1:
            p=pts[1].lerp(pts[2],.79)
            axis=(pts[2]-pts[1]).normalized()
            u=normal.cross(axis).normalized()
            v=axis.cross(u)
            for dx in (-.66,.66):
                closed([p+axis*dx+2.49*(cos(a)*u+sin(a)*v) for a in (i*tau/16 for i in range(16))],
                       .44,gilt,6)
            bead(p+normal*2.42,1.32,teal,enamel)
    pad=[(3.9,4.15,1),(7.41,7.04,2.65),(11.39,10.79,3.53),(13.89,13.57,4.43),
         (16.9,15.11,5.69),(19.82,16.46,7.21),(22.83,17.11,10.71),
         (23.86,17.1,12.12),(24.28,17.05,12.79)]
    smooth([at(*q) for q in pad],[3.47,4.32,3.79,3.11,2.74,2.44,2.19,1.28,.3],satin,skin,12,3)
    def thumb_nail(t,u):
        k=5+t*1.53
        a=(u-.5)*2
        pos=at(*spline(pad,k))
        return pos+across*(2.46-.58*t*t-.4*a*a)+(.53*down-.85*normal)*(1.52*a*(.72+.27*sin(pi*t)))
    panel(thumb_nail,6,4,pearl,skin,.12)


def shawl(s):
    # A loose loop descends from the clavicle around the elbow before
    # turning away behind the forearm. Keep the rounded shoulder bare.
    guide=[(-7,26,450,7,1.1),(17,32,445,8,1.4),(29,42,427,8.5,1.71),
           (31,47,406,10,2.63),(32,56,388,11,2.94),(33,69,382,12.3,3.14),
           (25,86,379,12.8,2.72),(13,94,367,15,3.48),(-6,98,330,18,3.93),
           (-18,102,280,21,4.39),(-34,95,239,21,4.73),
           (-40,102,195,18,4.88),(-46,94,164,13,4.03),(-44,81,146,9,2.29)]
    def silk(t,u,lift=0):
        x,y,z,w,r=spline(guide,t*13)
        a=u*2-1
        angle=.16+1.33*exp(-((t-.406)/.126)**2)-.62/(1+exp(25*(.56-t)))
        back=1/(1+exp(24*(.51-t)))
        ridge=(.86*sin(5*pi*u-3.6*t)+.49*sin(9*pi*u+t))*r+lift
        p=w*a
        return V((x+ridge+p*back*.85-1.86*sin(2*pi*u),
                  s*(y+p*cos(angle)+back*ridge*.21+(1.17*s)*sin(12*t)),
                  z+p*sin(angle)+6.68*back*cos(pi*u)+(1.91*s)*sin(6*t)))
    panel(silk,65,19,brass,cloth,.69)
    for u,r,c in [(0,.98,brass),(.051,.57,gilt),(.129,.36,honey),
                  (.81,.46,honey),(.93,.64,gilt),(1,.97,brass)]:
        tube([silk(t,u,.98) for t in samples(63)],r,c,metal,6)
    # Receding second ply runs round the elbow. The gathered tip tucks
    # into the long back train rather than ending on the forearm.
    def return_fold(t,u):
        k=.143+.444*t
        a=sin(t*pi)
        p=silk(k,.009+.39*u)
        return p+V((-2.1+a*(2.74+1.12*sin(pi*u))-2.7*u,s*a*(2.1-1.6*cos(t*pi)),
                    -a*(5.28+1.21*sin(3.31*pi*u))+.15))
    panel(return_fold,35,9,umber,cloth,.52)
    tube([return_fold(t,.02) for t in samples(40)],.77,gilt,metal,6)
    tube([return_fold(t,.23) for t in samples(40)],.39,honey,metal,6)
    for i in range(3,7):
        t0=.079+i*.126
        def stem(v,w=0):
            return silk(t0+.12*v,.492+.195*cos(v*tau)+w,.98)
        tube([stem(t) for t in samples(16)],.47,honey,cloth,5)
        for side in [-1,1]:
            tube([stem(t*.37+.36,.139*side*sin(t*pi)) for t in samples(6)],
                 [.07,.49,.87,1.1,1.03,.67,.09],gilt,cloth,5)
        bead(stem(.04),1.06,gilt)
    # Rear train catches the light between the fingers and the outer eddy.
    rear=[(-13,39,444,9),(-19,61,429,13),(-17,78,393,17),
          (-19,85,357,22),(-23,89,304,28),(-36,76,252,34),
          (-43,87,210,27),(-39,81,167,17),(-24,75,122,9)]
    def tail(t,u):
        x,y,z,w=spline(rear,t*8)
        a=2*u-1
        dr=3.1*sin(5*pi*u-5.3*t)+1.32*sin(9*pi*u+.42*t)
        return (x+w*a+.54*dr,s*(y+dr+.51*a*w),z+11*a+2.71*cos(pi*u))
    panel(tail,31,13,brown,cloth,.87)
    for u,r,c in [(.009,1.13,brass),(.842,.68,honey),(.99,1.16,brass)]:
        tube([tail(t,u) for t in samples(36)],r,c,metal,6)
    # Gilt fastening with a suspended seed and two smaller dewdrops.
    p=silk(.166,.52,1.85)
    for i in range(7):
        a=tau*i/7
        smooth([p+V((h,r*sin(a),r*cos(a))) for h,r in [(1,0),(2,3.6),(1.6,6),(-1,8.7)]],
               [1.41,2.7,1.9,.12],honey if i%2 else gilt,metal,7,3)
    bead(p+V((3.24,0,0)),3.47,teal,enamel)
    for j in range(-1,2):
        q=p+V((-.39,4.16*j,-18+3*abs(j)))
        tube([p+V((0,3.58*j,-4)),q],.57,gilt,metal,5)
        bead(q,1.34,pearl)


def grace(s):
    joint('YiGraceL' if s>0 else 'YiGraceR',(0,0,0))
    # Shoulder socket is (0,55*s,436). The forearms taper on a softer
    # radius below the elbow, with a slight lift on the high-current side.
    path=[(-1,51,450,2.5,2.5),(-1,51.1,448.4,9,9.3),(0,52.5,444,14.7,15.6),
          (0,54,436,18.47,18.82),(0,57,426,17.92,17.37),(1,61,415,16.3,15.6),
          (1,64,401,15.67,14.41),(3,69,388,14.2,13.13),(7,73,373,12.9,11.8),
          (13,77,365,12.2,11.61),(21,83,358,13.44,12.97),(31,91,350,12.74,11.78),
          (42,100,341,10.74,10.31),(54,108,331+s,8.96,9.27),
          (62+s,114+s,322+1.28*s,7.43,8.09),(66+2*s,118+s,316+1.87*s,6.18,7.36)]
    def pos(t):
        x,y,z=spline(path,t)[:3]
        return V((x,s*y,z))
    def limb(t,a,h=0):
        d=(pos(t+.028)-pos(t-.028)).normalized()
        v=d.cross(V((1,0,0))).normalized()
        u=v.cross(d)
        p,q=spline(path,t)[3:]
        return pos(t)+u*((p+h)*cos(a))+v*((q+h)*sin(a))
    arcs=[i*tau/26 for i in range(26)]
    solid([[limb(t*15,a) for a in arcs] for t in samples(56)],
          lambda i:value(satin,.87+.11*cos(arcs[i%26])),skin)
    # Fine armlet and three bracelets, with skin visible between bands.
    for lo,hi,dye in [(4.91,5.05,brass),(5.12,5.49,umber),(5.57,5.71,brass),
                      (11.98,12.23,honey),(12.44,13.05,brass),
                      (13.31,13.53,honey),(14.39,14.65,brass),(14.77,14.92,honey)]:
        solid([[limb(lo+(hi-lo)*t,a,h) for a in arcs]
               for t,h in [(0,.18),(.09,.9),(.5,1.37),(.91,1.07),(1,.17)]],dye,metal)
        for t in (lo,hi):
            closed([limb(t,a,1.16) for a in arcs],.5,gilt,6)
    for j in range(10):
        a=tau*j/10
        bead(limb(5.31,a,1.66),1.51,honey if j%2 else teal,metal if j%2 else enamel)
        def petal(t,w,d):
            return limb(12.44+.61*t,a+.183*w,1.5+.88*d)
        leaf(petal,brass,gilt,.22)
        bead(limb(12.72,a+.314,1.61),.94,rust if j%2 else honey)
    # Hanging chain scallops meet at pointed drops below the armlet.
    for j in range(6):
        def wire(t):
            return limb(5.49+.51*sin(t*pi),tau*(j+t)/6,1.19)
        tube([wire(t) for t in samples(14)],.47,honey,metal,6)
        bead(wire(.5),1.11,pearl)
    # Narrow gold strands loop down over the shoulder without a pauldron.
    for j in range(2):
        def strand(t):
            return limb(1.61+2.94*t,(.25+.51*j+.28*sin(3.9*t))*s,.63)
        tube([strand(t) for t in samples(20)],.51,honey,metal,6)
        for t in (.28,.58,.86):
            bead(strand(t),.93,gilt)
    open_palm(s,pos(14.96))
    shawl(s)


def build():
    joint('YiVesture',(0,0,0))
    silhouette()
    bodice()
    grace(1)
    grace(-1)
