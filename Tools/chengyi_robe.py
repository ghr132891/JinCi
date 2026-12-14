"""Yi Jiang · Chengyi. Recut silk around relaxed shoulders, front-facing
palms and a gathered waist. Coordinates in cm, +X faces the hall.
"""
from math import pi, tau, sin, cos, exp
from mathutils import Vector as V
from pilgrim_shapes import joint, value, colour, solid, tube, smooth
from yijiang_robe import robe, panel, spline, samples, closed, bead, skin, cloth, enamel, metal
from lotus_robe import leaf, satin, brass, gilt, honey, umber, teal, rust, pearl
from xuanbo_robe import silhouette, bodice

fold, shade, weave, lining, fleck = map(colour, '866046 493135 A88159 472C27 DAB478'.split())


def jacket():
    # The shallow crossed plies continue the V on the chest below the pendant.
    # Keep the central seam behind the little hanging seeds.
    for s in (-1,1):
        def wrap(t,u):
            a=s*(1.61-1.59*t+.09*u)
            z=399-36*t-16*u+6*sin(1.8*pi*t)+2*s
            h=3.1+1.55*sin(3*pi*u+.83*t)+2.1*sin(pi*u)-4*(1-t)**6
            return robe(a,z,h)
        panel(wrap,26,9,fold,cloth,.51)
        for u,r,c in [(0,.71,honey),(.13,.43,gilt),(.97,.77,brass)]:
            tube([wrap(t,u) for t in samples(28)],r,c,metal,6)
        # A small curling brocade motif sits in the open centre of the sash.
        for j in range(4):
            def stem(t):
                a=.048+j*.204+.186*t
                return robe(s*a,354.6+5.82*j+4.3*t+2*sin(tau*t),6.2+.4*j)
            tube([stem(t) for t in samples(13)],.45,honey,cloth,5)
    # soften the upright neckline and deepen the waist across all the layers
    from pilgrim_shapes import verts
    for i,(x,y,z) in enumerate(verts):
        waist=exp(-((z-346)/34)**2)
        neck=exp(-((z-448)/10)**2-(y/29)**2)*min(1.,max(0.,x/17))
        verts[i]=(x*(1-.046*waist)+2.6*neck,y*(1-.073*waist),z-6*neck)


def shawl(s):
    # One narrow strip descends from behind the shoulder, pools in a catenary
    # across the upper arm and turns on edge before dropping past the elbow.
    # Width and fold amplitude vary independently down the length.
    rows=[(-9,30,449,7,1.1),(11,33,449,8,1.25),(24,40,433,8,1.49),
          (26,47,411,9,2.1),(30,58,393,10,2.37),(36,73,386,11,2.45),
          (34,89,383,11,2.91),(19,97,371,12,3.22),(-5,96,345,15,3.24),
          (-15,97,299,17,3.81),(-29,90,258,19,4.14),(-36,98,200,18,4.55),
          (-43,92,165,13,4.41),(-43,80,146,9,2.21)]
    def silk(t,u,d=0):
        x,y,z,w,r=spline(rows,t*(len(rows)-1))
        a=2*u-1
        back=1/(1+exp(32*(.553-t)))
        turn=.12+1.44*exp(-((t-.411)/.147)**2)-.51*back
        k=sin(pi*u)
        wave=sin(4*pi*u+3.6*t)+.33*cos(8*pi*u-4*t)
        h=r*(wave+.7*k)+d
        return V((x+h+w*a*back*.79,s*(y+w*a*cos(turn)+1.88*s*sin(9*t)+.31*h*back),
                  z+w*a*sin(turn)+6.3*back*cos(pi*u)+2.33*s*sin(t*7)))
    def dyer(i):
        # panel emits 2*(m+1) faces per ring, front followed by reversed lining
        j=i%36
        u=(min(j,35-j)+.5)/17
        t=i//36/60
        return value(fold if j<18 else lining,
                     .89+.29*sin(4*pi*u+3.6*t)+.26*sin(pi*u)+.14*cos(t*14))
    panel(silk,60,17,dyer,cloth,.52)
    for u,r,c in [(0,.84,brass),(.073,.45,gilt),(.86,.39,honey),(.95,.54,gilt),(1,.84,brass)]:
        tube([silk(t,u,.52) for t in samples(58)],r,c,metal,6)
    # Gathered inner lining. The low edge hangs below the embroidered band.
    def return_fold(t,u):
        k=.082+.52*t
        a=sin(pi*t)
        return silk(k,.09+.42*u)+V((-2.7+1.3*a*sin(3*pi*u),s*a*(2.1-1.2*cos(t*pi)),
                                 -a*(8.24+1.94*sin(3*pi*u))+.34))
    panel(return_fold,32,9,lining,cloth,.54)
    for u,c in [(.01,honey),(.25,brass)]:
        tube([return_fold(t,u) for t in samples(32)],.57,c,metal,6)
    # Paired embroidered leaves and tapering tendrils follow the bias.
    for j in range(6):
        t0=.174+j*.109
        def vine(v,w=0):
            return silk(t0+.108*v,.46+.176*sin(tau*v)+w,.67)
        tube([vine(t) for t in samples(15)],.39,weave,cloth,5)
        for k in (-1,1):
            tube([vine(t*.36+(.12 if k==1 else .47),-.19*k*sin(pi*t)) for t in samples(6)],
                 [.09,.55,.88,1.08,.81,.43,.09],fleck,cloth,5)
        bead(vine(.03),.77,pearl)
    rear=[(-11,40,442,9),(-18,57,427,12),(-17,69,391,17),
          (-20,78,356,18),(-23,82,304,22),(-34,76,252,32),
          (-43,87,210,27),(-39,81,167,17),(-24,75,122,9)]
    def tail(t,u):
        x,y,z,w=spline(rear,t*8)
        a=2*u-1
        dr=4.1*sin(5*pi*u-5.3*t)+1.32*sin(9*pi*u+.42*t)
        return (x+w*a+.54*dr,s*(y+dr+.51*a*w),z+11*a+2.71*cos(pi*u))
    panel(tail,31,13,shade,cloth,.87)
    for u,r,c in [(.009,1.13,brass),(.842,.68,honey),(.99,1.16,brass)]:
        tube([tail(t,u) for t in samples(36)],r,c,metal,6)
    # Fastener sits between the open shoulder and the gold collar.
    p=silk(.163,.55,2.33)
    for i in range(6):
        a=tau*i/6
        smooth([p+V((h,r*sin(a),r*cos(a))) for h,r in [(1,0),(2,3.2),(1.7,5),(-1,7.7)]],
               [1.41,2.41,1.71,.12],honey if i%2 else gilt,metal,7,3)
    bead(p+V((3.24,0,0)),3.11,teal,enamel)
    for j in (-1,0,1):
        q=p+V((1.33,3.55*j,-19+4*abs(j)))
        tube([p+V((0,3.58*j,-4)),q],.47,gilt,metal,5)
        bead(q,1.44,pearl)


def open_palm(s,root):
    # Palm held away from the ribs with the fingers pointing towards the
    # water. Bend around the metacarpals, keeping the thumb on the outside.
    down=V((.245+s*.048,s*(.443+s*.052),-.914)).normalized()
    across=V((0,-s*down.z,abs(down.y))).normalized()
    normal=across.cross(down).normalized()*(-s)
    # The wrists are not mirrors. The hand near the high curl rotates a
    # little further inward, leaving the outer thumb in silhouette.
    twist=.09-.112*s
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
            pad=1.75*exp(-((t-.39)/.23)**2-((side-.61)/.34)**2)
            hollow=1.23*exp(-((t-.56)/.26)**2-(side/.32)**2)
            warp=2.34*(side-.22)**2*t**3
            row.append(at(u-warp,k+w*side,o+s*h*sin(a)+relief+(pad-hollow)*max(0,s*sin(a))))
        rings.append(row)
    def palm_tone(i):
        a=tau*(i%32)/32
        t=min(i//32,22)/22
        return value(satin,.90+.095*sin(pi*t)-.13*exp(-((t-.53)/.17)**2)*max(0,s*sin(a))**8)
    solid(rings,palm_tone,skin)
    # Shallow palm creases follow the cupped surface. Sample the actual ring
    # grid so each crease remains a sliver of warm shadow, not a raised cord.
    def crease(t,side):
        from math import acos
        j=t*22
        m=int(j)
        i=acos(side)*s*32/tau % 32
        k=int(i)
        def lerp(row):
            return row[k].lerp(row[(k+1)%32],i-k)
        return lerp(rings[m]).lerp(lerp(rings[m+1]),j-m)
    for i in range(3):
        def foldline(t):
            if i==0:
                return crease(.616-.107*t+.045*sin(t*pi),-.86+1.31*t)
            if i==1:
                return crease(.504-.101*t-.045*sin(t*pi),-.53+1.39*t)
            return crease(.44-.29*t,.49-.26*sin(t*pi))
        tube([foldline(t) for t in samples(20)],
             [.04+.166*sin(t*pi)**.54 for t in samples(20)],brass,skin,5)
    # Phalanges turn successively at the base, middle and tip. Curl the
    # small finger first, while the index and middle fingertips hang low.
    for j,(y,spread,length,rad,curl) in enumerate([
            (-7.42,-3.36,17.68,1.76,.78),(-3.07,-1.18,21.23,2.01,.61),
            (1.91,.81,23.46,2.14,.44),(6.72,3.36,21.32,2.,.31)]):
        start=18.67-(1.76,.4,0,.63)[j]
        turn=curl*(.825-.053*s)
        def reach(t):
            # Blend the two hinge angles into the basal inclination.
            angle=-.14+.27*turn+.047*j+.86*turn/(1+exp(30*(.415-t)))
            angle+=.46*turn/(1+exp(36*(.73-t)))
            return V((cos(angle),0,sin(angle)))
        pts=[]
        radii=[]
        for t,r,d in [(0,1.19,.3),(.11,1.11,.25),(.28,.93,-.09),(.43,1.012,-.1),
                      (.53,.88,.13),(.68,.79,.2),(.76,.89,.43),(.88,.78,.46),
                      (.95,.72,.37),(.992,.51,.3),(1.02,.16,.32)]:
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


def grace(s):
    joint('YiGraceL' if s>0 else 'YiGraceR',(0,0,0))
    # Shoulder socket is (0,55*s,436). The forearms taper on a softer
    # radius below the elbow, with a slight lift on the high-current side.
    path=[(-1,48,450,2.8,2.8),(-1,48.1,448,9,10.9),(0,49.5,443,15.2,17.2),
          (0,53,435,18.33,19.25),(0,56,426,18.76,18.52),(1,60,415,16.47,16.62),
          (2,64,401,15.86,14.71),(3,69,388,14.2,13.13),(7,73,373,12.9,11.8),
          (13,77,365,12.8,12.11),(21,83,358,13.44,12.97),(31,91,350,12.74,11.78),
          (42,100,341,10.74,10.31),(53,108,331+s,9.01,9.26),
          (63+s,114+s,322+1.28*s,7.39,8.14),(66+s,118+s,316+1.87*s,6.23,7.42)]
    def pos(t):
        x,y,z=spline(path,t)[:3]
        return V((x,s*y,z))
    def limb(t,a,h=0):
        d=(pos(t+.028)-pos(t-.028)).normalized()
        d=d.lerp(V((0,0,-1)),max(0.,1.-t/4)**.9).normalized()
        v=d.cross(V((1,0,0))).normalized()
        u=v.cross(d)
        p,q=spline(path,t)[3:]
        return pos(t)+u*((p+h)*cos(a))+v*((q+h)*sin(a))
    arcs=[i*tau/26 for i in range(26)]
    solid([[limb(t*15,a) for a in arcs] for t in samples(56)],
          lambda i:value(satin,.84+.107*cos(arcs[i%26])+.057*sin(i//26*.19)
                         -.13*exp(-((i//26-32)/3.8)**2)),skin)
    # Fine armlet and three bracelets, with skin visible between bands.
    for lo,hi,dye in [(4.84,5.07,brass),(5.12,5.51,umber),(5.57,5.76,brass),
                      (11.98,12.23,honey),(12.44,13.05,brass),
                      (13.31,13.53,honey),(14.39,14.82,brass)]:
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
    def strand(t):
        return limb(1.45+3.34*t,(.32+.57*sin(3.51*t))*s,.62)
    tube([strand(t) for t in samples(20)],.52,honey,metal,6)
    for t in (.28,.58,.86):
        bead(strand(t),1.14,gilt)
    open_palm(s,pos(14.96))
    shawl(s)


def build():
    joint('YiVesture',(0,0,0))
    silhouette()
    bodice()
    jacket()
    grace(1)
    grace(-1)
