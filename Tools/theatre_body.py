"""Bowed timber carapace for the suspended Muling, in court cm.

The slotted covers, cloud carving and remnants of the old harness are an
interpretation of the dark, articulated back on the FigJam 25 sheet.
"""
from math import cos, sin, pi, tau
from random import Random
from pilgrim_shapes import (add, colour, value, joint, solid, ell, tube,
                            smooth, circ)
from muling_body import weather


pitch, elm, redwood, ash, brass, verdigris, gilt, bronze, rust, stain, jade = map(
    colour, '231713 543425 76452C 906446 956937 30534D C3985D 594334 762D21 42211C 55766A'.split())
WOOD, METAL, SILK, PAINT = 'Carving', 'Bronze', 'Silk', 'Lacquer'

# X, Z, shell depth, half width, angle of section. The arc changes from
# nearly vertical below the rope eyes to a forward reach at the neck.
_profile = (
    (-57,440,15,15,.00), (-61,422,21,21,.01), (-67,405,31,27,.02),
    (-72,380,45,38,.09), (-69,357,56,44,.22), (-54,333,64,50,.40),
    (-30,311,69,55,.57), (0,287,65,57,.72), (29,264,54,53,.79),
    (53,239,42,44,.80), (74,216,31,34,.78), (98,190,18,19,.74))


def _section(u):
    j = max(0,min(len(_profile)-2, int(u)))
    t = u-j
    rows = (_profile[max(0,j-1)], _profile[j], _profile[j+1],
            _profile[min(j+2,len(_profile)-1)])
    return tuple(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
                 for a,b,c,d in zip(*rows))


def _at(u,angle,height=0):
    x,z,deep,w,tilt = _section(u)
    v = cos(angle)*(deep+height)
    return (x+v*cos(tilt),-sin(angle)*(w+height),z+v*sin(tilt))


def _trace(path,r,c,m=METAL,n=6):
    tube(path+[path[0]],r,c,m,n,True)


def _stud(p,r,c=brass):
    ell(p,(r,r,r),c,METAL,8,4)


def _shell(rng):
    # The core shows in the reveals. Split planks follow the changing
    # curvature of the neck and the billow above the arm pivots.
    solid([[_at(i/4,tau*j/36,-1) for j in range(36)] for i in range(45)],pitch,WOOD)
    for j in range(20):
        phase = j*tau/20
        a = rng.uniform(.12,.42)
        b = rng.uniform(10.62,10.93)
        def plank(t,k,z):
            return _at(a+(b-a)*t, phase+.308*k+.11*sin(t*9),z)
        rows = [[plank(i/26,k,z) for k,z in
                 ((-.5,-1.8),(-.5,.6),(-.38,1.5),(.31,1.9),(.5,.8),(.5,-1.8))]
                for i in range(27)]
        # Increasing angle crossed with the descending spine points outwards.
        solid(rows,value(rng.choice((elm,redwood,elm,stain)),rng.uniform(.86,1.12)),WOOD)
        for t in (.13,.84):
            tube([plank(t+k,q,2) for k,q in
                  [(-.075,.23),(-.05,.14),(-.013,.21),(.021,.01),(.065,.14)]],
                 [.12,.34,.67,.38,.06],pitch,WOOD,5)
    # The top tenon is the actual contact surface at Z=446.
    solid([[(-57+d*cos(j*tau/20),d*sin(j*tau/20),z) for j in range(20)]
           for z,d in ((427,15),(431,22),(437,22),(441,19),(445,18),(446,15))],bronze,METAL)
    for z,r in ((433,22),(442,19)):
        _trace([(-57+r*cos(j*tau/24),r*sin(j*tau/24),z) for j in range(24)],1.6,brass)
    ell((98,0,190),(21,21,21),elm,WOOD,20,11)


def _carapace():
    # Pairs of overlapping curved wing cases. Thin turned edges and lifted
    # tips reveal a darker second surface rather than a solid painted decal.
    nu,nv = 18,8
    for side in (-1,1):
        for front in (True,False):
            for band,(start,length) in enumerate(((1.84,2.73),(3.66,2.83),(5.64,2.97),(7.81,2.36))):
                def panel(u,v,h=0):
                    a = .034+u*(1.518-.24*v**3)+.049*sin(pi*v)
                    angle = side*(a if front else pi-a)
                    tip = (.39-.81*u)*sin(v*pi*.5)+.39*sin(pi*u)
                    t = start+length*v + tip + .37*(1-u)**3
                    crown = sin(pi*u)*sin(pi*v)
                    extent = 2.6+4.7*crown+3.1*v*v+.98*cos(5*pi*u)*sin(pi*v)
                    return _at(t,angle,extent+h)
                points = [panel(i/nu,j/nv,h) for h in (0,-2.6)
                          for j in range(nv+1) for i in range(nu+1)]
                skip = (nu+1)*(nv+1)
                quads = []
                for j in range(nv):
                    for i in range(nu):
                        p = j*(nu+1)+i
                        quads.append((p,p+1,p+nu+2,p+nu+1))
                faces = quads+[tuple(p+skip for p in reversed(q)) for q in quads]
                edge = (list(range(nu))+[j*(nu+1)+nu for j in range(nv)]+
                        list(range(skip-1,skip-1-nu,-1))+[j*(nu+1) for j in range(nv,0,-1)])
                for a,b in zip(edge,edge[1:]+edge[:1]):
                    faces.append((b,a,a+skip,b+skip))
                if (side<0) == front:
                    faces = [f[::-1] for f in faces]
                pigment = (elm,bronze,redwood,bronze)[band]
                def dye(i):
                    if i>=len(quads):
                        return pitch
                    u,v = i%nu,i//nu
                    burn = (u in (0,nu-1) or v in (0,nv-1))
                    return value(pigment,.64 if burn else 1+.08*cos(u+v*.7))
                add(points,faces,dye,WOOD if band%2==0 else METAL)
                tube([panel(i/nu,.96) for i in range(nu+1)],1.41,
                     brass if band<3 else verdigris,METAL,6)
                if not front:
                    continue
                tube([panel(i/nu,.85) for i in range(nu+1)],.59,gilt,METAL,5)
                for i in (.15,.46,.79):
                    _stud(panel(i,.91,.65),1.6,gilt)
                # Carved broken clouds, with a dark cut at the lower edge.
                for path in (((.061,.84),(.15,.69),(.38,.54),(.41,.39),(.31,.28),
                              (.17,.30),(.14,.45),(.24,.47),(.28,.4)),
                             ((.24,.79),(.52,.66),(.71,.63),(.78,.46),(.68,.31),
                              (.57,.33),(.56,.46),(.65,.5),(.66,.43))):
                    for shift,h,c in ((.036,.12,pitch),(0,1.24,brass if band%2 else ash)):
                        smooth([panel(u,v+shift,h) for u,v in path],
                               [.3,1.48,2.03,2.31,2.05,1.44,1.32,.89,.13],
                               c,METAL if shift==0 else WOOD,6,2)
        # The carved central ridge stands above the overlapping plates.
        for i in range(5):
            u = 2.32+i*1.48
            path = [_at(u+t,side*a,h) for t,a,h in
                    ((.1,.027,4),(.31,.18,6),(.67,.23,8),
                     (1.08,.18,8.6),(1.51,.04,7.3),(1.73,0,5.8))]
            smooth(path,[1.1,4.1,4.9,4.2,2.8,.81],bronze,METAL,7,3)
            tube([_at(u+t,side*a,h) for t,a,h in
                  ((.19,.09,7),(.31,.18,9.3),(.67,.23,12.3),(1.08,.18,12.2),
                   (1.51,.04,9.84),(1.71,0,6.4))],[.17,1.35,1.78,1.4,.93,.09],gilt,METAL,6)
    for i in range(5):
        u = 3.14+i*1.48
        _stud(_at(u,0,6),5.18,brass)
        ell(_at(u,0,9.4),(3.62,3.62,3.62),jade,PAINT,10,5)
    # The collar is open at the underside where the wooden ball turns.
    for u,w,h,c in ((9.85,2.65,3,verdigris),(10,3.32,4,bronze),(10.19,1.38,3.8,gilt)):
        _trace([_at(u,j*tau/32,h) for j in range(32)],w,c)


def _mounts():
    # Four hinge yokes per side. The lowest two also receive the rear
    # reach and the short inner reach on the same pair of transverse pins.
    for x,y,z,r in ((-57,42,368,13),(-28,56,321,16),(9,63,277,16.4),(43,54,239,14)):
        for side in (-1,1):
            def at(axial,rad=0,a=0):
                return (x+rad*cos(a),side*(y+axial),z+rad*sin(a))
            tube([at(d) for d in (-39,-14,-10,0)],[r*.77,r+5,r+3,r],elm,WOOD,16)
            tube([at(d) for d in (-12,-9,-5,-3,0,3)],
                 [r+1,r+5,r+5,r+1,r+2,r-1],bronze,METAL,20)
            tube([at(-7.4),at(-4.5)],r+5.5,brass,METAL,20)
            ell(at(0),(r*.91,r*.56,r*.91),redwood,WOOD,14,6)
            for j in range(7):
                _stud(at(2,r,j*tau/7),1.68,verdigris if j%3==0 else gilt)
            for s in (-1,1):
                tube([at(-7,r+3,s*.22),at(-9,r+8,s*.4),at(-15,r+10,s*.66),
                      at(-21,r+13,s*.92)],[2.8,3.25,3.7,.55],brass,METAL,7)
    for side in (-1,1):
        # Keep exactly the two cord anchors consumed by RafterGallery.
        tube([(-61,side*16,398),(-48,side*35,406),(-48,side*35,411)],
             [7.4,7.6,6.4],bronze,METAL,14)
        circ(-48,35*side,420,7.5,9.75,3.22,brass,METAL,26)
        circ(-45.5,35*side,420,7.5,9.75,.75,gilt,METAL,24)


def _tattered(rng):
    for side in (-1,1):
        for j in range(5):
            a = side*(2.17+.16*j)
            roots = [_at(1.41+.32*i,a+.07*sin(.55*i+j),4.5+3.*sin(.41*i+j)) for i in range(25)]
            tube(roots,[.9+1.6*sin(i*pi/24) for i in range(25)],rng.choice([pitch,elm,stain]),WOOD,6)
        # Interrupted loops of cord tied through the shoulder bosses.
        for x,y,z,d in ((-59,47,368,48),(-30,61,321,56),(9,67.5,277,52)):
            for j in range(2):
                path = [(x,side*y,z),(x-11,side*(y+4),z-15),
                        (x+2,side*(y+6),z-d+4-7*j),(x+19,side*y,z-d-6-6*j),
                        (x+38,side*(y-5),z-d+8)]
                smooth(path,[1,1.2,1,.9,.5],stain if j else rust,SILK,5,3)
        for i in range(3):
            origin = (-71+27*i,side*(44+7*i),365-45*i)
            length = (99,137,108)[i]+rng.uniform(-11,11)
            phase = rng.uniform(-.9,.9)
            def silk(t,v):
                s = sin(t*8+phase)
                return (origin[0]-17*t+9*s+v*(6-4*t)*cos(t*4),
                        origin[1]+side*(6*s+9.5*t+v*(6-3*t)*sin(t*4)),
                        origin[2]-length*t+(10*sin(17*v+i)+6*v)*t**8)
            pts = [silk(j/18,k/4-.5) for j in range(19) for k in range(5)]
            fs=[]
            for j in range(18):
                for k in range(4):
                    a=j*5+k
                    fs.append((a,a+1,a+6,a+5))
            add(pts,fs,lambda n:value(rust if i==1 else stain,1.03-.53*n/72),SILK)
            tube([silk(j/18,-.48) for j in range(19)],.32,ash,SILK,5)


def build():
    joint('TheatreBody',(0,0,0))
    rng=Random(20261214)
    _shell(rng)
    _carapace()
    _mounts()
    _tattered(rng)
    weather('TheatreBody')
