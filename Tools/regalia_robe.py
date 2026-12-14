"""Yi Jiang on the black-water lotus. Rest pose is in cm, facing +X.
All three meshes share the original origin. Shoulder ribbons and the
delicate extensions of the sleeves move with their respective arm.
"""
from math import pi, tau, sin, cos, exp
from mathutils import Vector as V
from pilgrim_shapes import joint, add, value, colour, ell, solid, tube, smooth
from yijiang_robe import robe, panel, spline, samples, closed, bead, skin, cloth, enamel, metal

satin, brass, light, gilt, honey, umber, brown, ink, deep, reed, teal, rust, pearl = map(colour,
    'D9AA71 AC773D F9DC9A E4B563 CB9047 68402A 402822 10191F 203039 455047 35726D 914428 EBCC8D'.split())


def leaf(f,shade=brass,edge=gilt,r=.44):
    """Repoussé leaf. Frame coordinates are length, half-width and relief."""
    rings=[]
    for t in samples(8):
        h=.034+sin(t*pi)**.76*(1.35-.87*t)
        rings.append([f(t,h*cos(a),h*sin(a)) for a in (j*tau/8 for j in range(8))])
    # The local frame may be reflected about the plane of the centre jewel.
    o=V(f(.5,0,0))
    if (V(f(.5,1,0))-o).cross(V(f(.5,0,1))-o).dot(V(f(1,0,0))-o)<0:
        rings=[r[::-1] for r in rings]
    solid(rings,shade,metal)
    tube([f(t,0,.064+sin(t*pi)**.76*(1.35-.87*t)) for t in samples(9)],r,edge,metal,5)
    for s in (-1,1):
        tube([f(t,s*(.034+sin(t*pi)**.76*(1.35-.87*t)),.12) for t in samples(8)],r*.72,honey,metal,5)


def seat(a,z,h=0):
    p=robe(a,z,h)
    # A pair of bent knees carry the fabric at either side of the central
    # pleat. The cloth gathers under each one before falling into the pool.
    k=exp(-((z-277)/29)**2)*max(0,cos(a))**3
    p.x+=k*(5.3-6.9*cos(6*a))
    p.z+=k*(5.8-6*cos(6*a))
    return p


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
    # Tension folds bow over the two knees. They share the waist's centre
    # rather than stretching across the front of the votive marker.
    for j in range(3):
        def pleat(t,u):
            a=(t-.5)*3.85
            z=332+j*9-u*(29-2*j)-13*cos(a)+3.77*sin(3*a+.86*j)
            return seat(a,z,(6.9+j*3.4+2.3*sin(pi*u)+1.07*sin(9*a)-12.7*(1.-u)**2.6)*min(1.,(1.97-abs(a))*3))
        panel(pleat,55,6,(brown,umber,umber)[j],cloth,.92)
        for u,r,c in [(1,1.39,brass),(.92,.57,gilt),(.06,1.04,honey)]:
            tube([pleat(t,u) for t in samples(55)],r,c,metal,6)
        if j==2:
            for i in range(-5,6):
                def petal(v,w,h):
                    return pleat(.5+i*.078+.023*w,.36+.57*v)+V((1.84+h,.44*i,0))
                leaf(petal,honey,gilt,.51)


def bodice():
    # Shallow radial flutes in the front of the jacket.
    for s in (-1,1):
        for i in range(5):
            def gather(t,u):
                z=409-54*t+4.2*sin(4*t)*u+10.7*i*.25
                a=.195*i+.29*u+.212*sin(t*pi)+.14*(1-t)
                return robe(s*a,z,.74+2.4*sin(pi*u)*sin(pi*t)-3.5*(1.-t)**4)
            panel(gather,14,5,brass if i%2 else honey,cloth,.61)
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
        for i in range(7):
            def petal(t,w,d):
                a=s*(.04+.173*i+.142*t-.054*w)
                z=402.+5.55*i+12.95*t+4.9*w
                return robe(a,z,7.42+1.74*d+.31*i)
            leaf(petal,brass if i%2 else honey,light,.53)
            if i<5:
                def lower(t,w,d):
                    a=s*(.076+.195*i+.036*t+.093*w)
                    z=401.+4.29*i-15.8*t-.6*w
                    return robe(a,z,7.12+1.43*d-.31*i)
                leaf(lower,umber,gilt,.49)
                p=lower(.88,0,.37)
                q=lower(1.32,0,.66)
                tube([p,q],.45,brass,metal,6)
                bead(q,1.63,pearl)
        # Two layers of the trailing end of the embroidered girdle.
        for j in range(2):
            def sash(t,u):
                a=.019+t*(1.51+.17*j)+.05*u
                z=351+13*j-17*t+8.71*sin(pi*t)-14*u+8.2*t
                return robe(a*s,z,3.2+1.19*j+1.48*sin(pi*u)-4.64*(1.-t)**7-6.*u**4)
            panel(sash,19,6,umber if j else brown,cloth,.76)
            tube([sash(t,.99) for t in samples(24)],.89,honey,metal,5)
    for z,h,d in [(347,19.8,5.8),(452,6.,1.68)]:
        def turn(a,t):
            return robe(a,z+h*(t-.5)+2.2*sin(a),d+1.2*sin(3*pi*t))
        solid([[turn(i*tau/52,t) for i in range(52)] for t in samples(8)],brown,metal)
        for t,c,r in [(0,brass,1.31),(.165,gilt,.89),(.83,brass,.78),(1,honey,1.22)]:
            closed([turn(i*tau/64,t) for i in range(64)],r,c)
    for i in range(-5,6):
        a=i*.303
        z=347+2.2*sin(a)
        p=[robe(a+u,z+h,7.5) for u,h in [(0,-7),(.139,0),(0,7),(-.139,0)]]
        closed(p,.83,gilt,5)
        bead(robe(a,z,6.25),2.69,honey if i%2 else teal,metal if i%2 else enamel)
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
    for z,h,r in [(397,9.73,1.23),(346,10.28,1.07)]:
        centre=robe(0,z,h)
        for i in range(10):
            a=i*tau/10
            def point(t,w,d):
                y=3.8+t*(10.6 if i%2==0 else 8.2)
                return centre+V((d*1.32-2*t,y*sin(a)+3.1*w*cos(a),y*cos(a)-3.1*w*sin(a)))*r
            leaf(point,honey if i%2 else brass,gilt,.39)
        ell(centre,(3*r,5.9*r,6.9*r),umber,metal,14,7)
        closed([centre+V((1.9,5.7*sin(i*tau/22),6.7*cos(i*tau/22)))*r for i in range(22)],.99*r,gilt,6)
        ell(centre+V((3*r,0,0)),(2.82*r,4.01*r,5.29*r),teal,enamel,14,7)
    p=V((54,0,382))
    tube([p,V((51.4,0,357)),V((45.48,0,354))],.71,brass,metal,6)
    for i in range(4):
        bead((54-i*.5,0,379-i*4.73),2.43 if i==3 else 1.73,pearl if i%2 else honey)


def open_palm(s,root):
    # Palm held away from the ribs with the fingers pointing towards the
    # water. Bend around the metacarpals, keeping the thumb on the outside.
    down=V((.24+s*.063,s*(.58+s*.036),-.86)).normalized()
    across=V((0,-s*down.z,abs(down.y))).normalized()
    normal=across.cross(down).normalized()*(-s)
    def at(u,v,w):
        return root+down*u+across*v+normal*w
    form=[(-4,7.1,5.2,0,0),(.4,7.87,5.26,0,.34),(5.2,9.14,5.48,0,.78),
          (9.9,10.58,4.89,.34,1.32),(15.5,10.64,3.66,-.14,1.61),
          (19.61,10.48,2.92,-.45,1.44),(21.8,9.51,1.79,-.22,1.22)]
    rings=[]
    for t in samples(19):
        u,w,h,k,o=spline(form,t*(len(form)-1))
        row=[]
        for i in range(24):
            a=tau*i/24
            relief=.91*cos(2*a)*sin(pi*t)+.75*cos(3*a-.4)*sin(pi*t)
            row.append(at(u,k+w*cos(a),o-s*h*sin(a)+relief))
        rings.append(row)
    solid(rings,satin,skin)
    for j,(y,spread,length,rad,curl) in enumerate([
            (-7.67,-2.99,17.79,1.99,6.16),(-3.02,-1.16,21.69,2.17,4.63),
            (2.08,.76,23.46,2.28,3.51),(6.95,3.68,21.55,2.11,2.72)]):
        pts=[]
        radii=[]
        for t,r,d in [(0,1.16,.3),(.11,1.11,.25),(.28,.93,-.09),(.43,.96,-.1),
                      (.53,.88,.13),(.68,.79,.2),(.76,.84,.43),(.88,.78,.46),
                      (.95,.72,.37),(.992,.56,.3),(1.02,.16,.32)]:
            q=t**1.32
            bend=curl*(1+.17*s)*q*t+.94+d+.33*cos(pi*t*1.45)
            pts.append(at(18.84+t*length,y+spread*q+.59*sin(pi*t),bend))
            radii.append(r*rad)
        smooth(pts,radii,satin,skin,12,2)
        # The flattened nail beds curve over the dorsal side of each tip.
        def nail(t,w):
            p=pts[6].lerp(pts[-2],t)
            r=rad*(.73-.071*t)
            return p+across*(r*.71*(2*w-1)*(.79+.21*sin(pi*t)))-normal*r*(1.-.18*(2*w-1)**2)
        panel(nail,5,4,pearl,skin,.126)
        if j==1:
            p=pts[1].lerp(pts[2],.53)
            axis=(pts[2]-pts[1]).normalized()
            u=normal.cross(axis).normalized()
            v=axis.cross(u)
            for dx in (-.66,.66):
                closed([p+axis*dx+2.49*(cos(a)*u+sin(a)*v) for a in (i*tau/16 for i in range(16))],
                       .44,gilt,6)
            bead(p+normal*2.42,1.32,teal,enamel)
    pad=[(4.2,4.2,1),(7.6,7.18,2.72),(12.47,10.66,3.53),(14.47,13.81,4.38),
         (17.93,15.39,5.49),(21.37,16.3,7.46),(25.41,16.89,10.62),
         (26.48,16.99,12.24),(26.98,16.99,12.85)]
    smooth([at(*q) for q in pad],[3.47,4.46,3.97,3.28,2.76,2.54,2.27,1.28,.3],satin,skin,12,3)


def shawl(s):
    # The folded upper sleeve drapes across the upper arm. It is hollow at
    # the bottom and decorated along the rolled hem, without a rigid plate.
    def cape(t,u):
        knots=[(-9,22,446,8,9),(1,35,447,14,12),(2,51,441,20,18.33),
               (3,59,428,22,18.67),(4,64,414,21,17.62),(4,67,403,20,17.11)]
        x,y,z,w,r=spline(knots,t*5)
        a=-2.84+4.53*u
        pleat=.69*sin(t*5+u*12)+1.28*cos(26*u-t)+.61*sin(t*6+u*35)
        return V((x+(w+pleat)*cos(a),s*(y+(r+pleat)*sin(a)),z+5.33*sin(a)+5.3*t*cos(a+.84)+7.11*exp(-((t-.36)/.23)**2)*(.97-.52*sin(a))+1.1*cos(16*u)))
    panel(cape,23,25,brass,cloth,.92)
    for t,r,c in [(1,1.48,umber),(.94,1.34,gilt),(.871,.76,honey)]:
        tube([cape(t,u) for u in samples(42)],r,c,metal,6)
    for j in range(5):
        def pleat(t,w,d):
            u=.64+.072*j+.031*w-.04*sin(pi*t)
            a=-2.84+4.53*u
            return cape(.262+(.536+.061*sin(.84*j))*t,u)+V((cos(a),s*sin(a),.65-.45*t))*(1.53+1.33*d)
        leaf(pleat,umber,gilt,.43)
        bead(pleat(.93,.0,.68),1.12,gilt)
    # One continuous long ribbon runs over the front of the shoulder,
    # round the elbow, then curls under the figure. The inner and outer
    # edges exchange depth where it twists away from the wrist.
    guide=[(-7,26,450,7,1.1),(17,32,445,9,1.5),(29,42,427,10,1.81),
           (31,49,403,11,2.6),(29,65,388,11,2.5),(37,81,384,11.5,2.86),
           (36,103,376,12,3.44),(8,103,348,16,3.9),(-9,105,316,21,4.28),
           (-26,108,281,23,4.79),(-34,95,239,23,5.12),
           (-40,102,195,18,4.88),(-46,94,164,13,4.03),(-44,81,146,9,2.29)]
    def silk(t,u,lift=0):
        x,y,z,w,r=spline(guide,t*13)
        a=u*2-1
        angle=.24+.98*exp(-((t-.398)/.129)**2)-.68/(1+exp(23*(.566-t)))
        back=1/(1+exp(24*(.51-t)))
        ridge=(.59*sin(5*pi*u-3.6*t)+.34*sin(9*pi*u+t))*r+lift
        p=w*a
        return V((x+ridge+p*back*.85,
                  s*(y+p*cos(angle)+back*ridge*.21+(1.17*s)*sin(12*t)),
                  z+p*sin(angle)+6.68*back*cos(pi*u)))
    panel(silk,57,17,umber,cloth,.69)
    for u,r,c in [(0,1.25,brass),(.051,.68,gilt),(.129,.51,honey),
                  (.81,.58,honey),(.93,.77,gilt),(1,1.11,brass)]:
        tube([silk(t,u,.47) for t in samples(63)],r,c,metal,6)
    for i in range(7):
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
    p=V((32.59,39.81*s,422))
    for i in range(7):
        a=tau*i/7
        smooth([p+V((h,r*sin(a),r*cos(a))) for h,r in [(1,0),(2,4),(1.6,7),(-1,10.63)]],
               [1.41,2.7,1.9,.12],honey if i%2 else gilt,metal,7,3)
    bead(p+V((3.24,0,0)),3.47,teal,enamel)
    for j in range(-1,2):
        q=p+V((-.39,4.16*j,-18+3*abs(j)))
        tube([p+V((0,3.58*j,-4)),q],.57,gilt,metal,5)
        bead(q,1.34,pearl)


def grace(s):
    joint('YiGraceL' if s>0 else 'YiGraceR',(0,0,0))
    path=[(-2,52,449,4,4),(-1,52,447,9,9),(0,54,443,15,15),
          (0,55,435,18.14,18.37),(0,57,426,17.74,16.86),(1,61,415,16.41,15.89),
          (2,65,401,15.41,14.14),(4,70,388,13.96,13.28),(8,75,373,12.1,11.67),
          (14,79,365,12.17,11.42),(21,85,359,13.55,13.06),(32,92,350,12.74,12.15),
          (43,101,339,11.25,10.92),(53,110+s,326+s,9.04,9.28),
          (61+s,119+s,318+2*s,7.65,8.63),(66+2*s,125+s,312+2.3*s,6.17,7.78)]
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
    for lo,hi,dye in [(6.83,7.32,umber),(7.43,7.76,brass),(11.54,11.89,brass),
                      (12.1,13.28,umber),(13.4,13.71,honey),(14.08,14.39,brass)]:
        solid([[limb(lo+(hi-lo)*t,a,h) for a in arcs]
               for t,h in [(0,.37),(.09,1.2),(.5,1.58),(.91,1.29),(1,.31)]],dye,metal)
        for t in (lo,hi):
            closed([limb(t,a,1.38) for a in arcs],.65,gilt,6)
    for j in range(8):
        a=tau*j/8
        bead(limb(7.1,a,1.76),1.49,honey if j%2 else teal,metal if j%2 else enamel)
        closed([limb(t,a+d,1.76) for t,d in [(12.14,0),(12.72,.35),(13.26,0),(12.66,-.35)]],
               .74,honey,6)
        bead(limb(12.69,a,2.12),1.54,gilt if j%2 else rust)
    open_palm(s,pos(14.96))
    shawl(s)


def build():
    joint('YiVesture',(0,0,0))
    silhouette()
    bodice()
    grace(1)
    grace(-1)
