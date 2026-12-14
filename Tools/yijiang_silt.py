"""Black spring rising through the lotus beneath the gilded apparition.

Each eddy is a separate current around the same vertical axis. Positive Y
appears on the viewer's left. The gap in front is for the spring seal.
"""
from math import cos, sin, tau, pi
from random import Random
from mathutils import Vector as V
from pilgrim_shapes import (add, colour, joint, parts, solid, tube, value)

ink,deep,bruise,slate,foam,brass,ochre=map(colour,
    '11171F 19232F 272432 24313C 455963 E1B46D A26E39'.split())
liquid='Torrent'


def blend(a,b,u):
    return tuple(x*(1.-u)+y*u for x,y in zip(a,b))


def trace(rows,steps):
    """Transport a section along a spline with a slowly twisting current."""
    knots=[V(p) for p in rows]
    samples=[]
    for j in range(len(knots)-1):
        a,p,q,b=knots[max(j-1,0)],knots[j],knots[j+1],knots[min(j+2,len(knots)-1)]
        for k in range(steps):
            t=k/steps
            samples.append((2*p+(q-a)*t+(2*a-5*p+4*q-b)*t*t+(-a+3*p-3*q+b)*t**3)*.5)
    samples.append(knots[-1])
    distance=0.
    for i,s in enumerate(samples):
        p=s.xyz
        d=(samples[min(i+1,len(samples)-1)].xyz-samples[max(0,i-1)].xyz).normalized()
        if i==0:
            east=d.orthogonal().normalized()
        else:
            distance+=(p-samples[i-1].xyz).length
            east=last.rotation_difference(d) @ east
        north=d.cross(east).normalized()
        east=north.cross(d)
        yield (p,max(.13,s.w),east,north,d,distance)
        last=d


def bead(p,r,c,steps):
    # Singular poles avoid submillimetre cap triangles on the smallest drops.
    x,y,z=p
    rx,ry,rz=r
    n=7
    pts=[(x,y,z-rz)]
    for j in range(1,steps):
        lat=pi*(j/steps-.5)
        pts.extend((x+rx*cos(lat)*cos(i*tau/n),y+ry*cos(lat)*sin(i*tau/n),z+rz*sin(lat))
                   for i in range(n))
    top=len(pts)
    pts.append((x,y,z+rz))
    faces=[]
    for i in range(n):
        k=(i+1)%n
        faces.extend([(0,k+1,i+1),(top,top-n+i,top-n+k)])
        for j in range(steps-2):
            a=1+j*n
            faces.append((a+i,a+k,a+k+n,a+i+n))
    add(pts,faces,c,liquid)


def mote(p,r,rng,gilded=False):
    if gilded:
        # Tiny tarnished fragments of the gilding carried by the current.
        x,y,z=p
        dr=r*rng.uniform(.3,.8)
        add([(x-.45*r,y,z),(x+.4*r,y,z),(x,y-dr,z),(x,y+dr,z),
             (x,y+.35*dr,z-1.5*r),(x,y-.35*dr,z+r)],
            [(0,2,5),(0,5,3),(0,3,4),(0,4,2),(1,5,2),(1,3,5),(1,4,3),(1,2,4)],
            rng.choice((brass,ochre)),'Bronze')
    else:
        bead(p,(r,r*.94,r*rng.uniform(1.1,1.75)),rng.choice((slate,deep,ink)),4)


def surge(rng,rows,grade=1):
    """Tapered folds with submerged ridges, bubbles and narrow streamers."""
    phase=rng.random()*tau
    steps=(3,4,5)[grade]
    n=(9,14,19)[grade]
    path=list(trace(rows,steps))
    base=rng.choice((deep,ink,ink,deep,bruise))

    def surface(i,a):
        p,r,u,v,_,s=path[i]
        q=phase+s*.023
        # A rolling fold changes its pitch around the bend.
        c=a-.38*q-.45*sin(q*.59)
        amp=1+.086*sin(3*c+.66*sin(q))+.04*cos(5*c+1.2*q)+.031*sin(q*2.7+c*2)
        return p+(u*cos(a)*.925+v*sin(a))*(amp*r)

    def dye(f):
        i,j=divmod(f,n)
        _,_,_,_,_,s=path[min(i,len(path)-1)]
        q=phase+s*.023
        a=(j+.5)*tau/n-.38*q
        b=.54+.29*sin(a*2+.49*sin(q))+.14*cos(6*a+2*q)
        return value(blend(base,slate,b),.94+.17*cos(a*3-s*.082))
    solid([[surface(i,j*tau/n) for j in range(n)] for i in range(len(path))],dye,liquid)

    # Incomplete ridges leave smooth areas for broad highlights on the wet body.
    for j in range((0,2,4)[grade]):
        span=rng.randint(len(path)//4,2*len(path)//3)
        start=rng.randrange(len(path)-span)
        theta=phase+j*2.32
        points,radii=[],[]
        for k in range(span):
            i=start+k
            p,r,_,_,_,s=path[i]
            h=sin(pi*k/(span-1))
            a=theta+.009*s+.53*sin(s*.032+phase)
            points.append(p+(surface(i,a)-p)*.975)
            radii.append(max(.075,r*(.058 if j%2 else .105)*h))
        tube(points,radii,rng.choice((ink,deep,slate,slate)),liquid,6)
    # A second thinner current briefly separates from the main one.
    for j in range(grade):
        span=rng.randint(len(path)//3,3*len(path)//4)
        begin=rng.randrange(len(path)-span)
        r0=path[begin][1]
        points,radii=[],[]
        for k in range(span):
            ix=begin+k
            p,r,_,_,_,s=path[ix]
            h=sin(pi*k/(span-1))
            theta=phase+pi*j+.013*s+.45*sin(s*.018)
            points.append(p+(surface(ix,theta)-p)*(.7+.52*h))
            radii.append(max(.12,(r*.23+.08*r0)*h))
        tube(points,radii,ink if j else deep,liquid,8)
    for _ in range(grade*8):
        i=rng.randint(3,len(path)-5)
        p,r,_,_,_,_=path[i]
        if r<4: continue
        q=surface(i,tau*rng.random())
        mote(q,.18+r*rng.uniform(.024,.075),rng,rng.random()<.44)


def spray(rows):
    """Short rills break into elongated drops near the crest of a wave."""
    for x,y,z,r,dx,dy,dz in rows:
        p=V((x,y,z))
        d=V((dx,dy,dz))
        orbits=[p+d*t+V((0,0,-.21*dz*t*t)) for t in (0,.21,.39,.57,.72)]
        tube(orbits,[r,r*.87,r*.66,r*.34,.1],deep,liquid,7)
        for t,size in [(.86,.25),(1.09,.43),(1.32,.14)]:
            q=p+d*t+V((0,0,-.21*dz*t*t))
            bead(q,(r*size,r*size,r*size*1.6),slate,5)


def pool(rng):
    # The flood covers most of the pool during combat. Keep the actual
    # shoreline as a shallow open crescent, even in the dry state.
    n=112
    slices=[]
    for i in range(n+1):
        t=i/n
        a=.67+(tau-1.34)*t
        taper=min(1.,sin(t*pi)*7+.035)
        r=174+sin(7*a)*5+cos(10*a)*3
        row=[]
        for j in range(18):
            b=j*tau/18
            rr=r+taper*(31+sin(a*6+2*b)*5)*cos(b)
            height=8.8+6.5*taper*sin(b)*(1+.19*sin(a*17+.67*b))
            row.append((rr*cos(a),rr*sin(a),height))
        slices.append(row)
    solid(slices,lambda f:value(ink,1+.14*cos(f*.311)),liquid)
    for k in range(13):
        # Broken laminar rings, interrupted by the roots of the eddies.
        start=.59+k*.392
        a0=min(start,5.20)
        length=min(5.75-a0,rng.uniform(.39,1.06))
        rr=rng.uniform(156,194)
        points,radii=[],[]
        for m in range(19):
            t=m/18.
            a=a0+length*t
            r=rr+8*sin(a*7+1.8*k)-6*t
            points.append((r*cos(a),r*sin(a),12+1.65*cos(a*11)))
            radii.append(.18+sin(pi*t)*rng.uniform(3.7,5.3))
        tube(points,radii,slate if k%3==0 else deep,liquid,7)
    # Low waves toss drops up above the edge of the lotus.
    for k in range(17):
        a=rng.uniform(.73,tau-.73)
        b=rng.choice((-1,1))
        h=rng.uniform(9,48)
        def ray(rad,d,z):
            return (rad*cos(a)-d*b*sin(a),rad*sin(a)+d*b*cos(a),z)
        p=[ray(rad,d,z*h+9.) for rad,d,z in
           [(151,-32,0),(176,-18,.27),(186,-6,.56),(190,9,.9),(189,21,1.)]]
        surge(rng,[(*q,r) for q,r in zip(p,(7,10,6,3,.32))],0)
        for j in range(3):
            mote(ray(189+rng.uniform(-5,9),25+j*4,13+h+rng.uniform(-4,9)),
                 rng.uniform(.8,2.1),rng,j==2)


def build():
    rng=Random(260128)
    joint('YiSpate',(0,0,0))
    pool(rng)
    # A tapering crest rolls across the knees, then dives down either side
    # of the pale spring. The two falling waves have different rhythms.
    surge(rng,[(12,-58,286,20),(53,-56,280,27),(89,-32,273,24),(94,10,279,19),
               (89,45,293,17),(98,73,283,19),(121,84,262,20),(143,98,240,18),
               (145,123,202,17),(115,135,172,18),(91,144,138,12),(103,152,105,8),
               (130,147,91,5),(143,125,96,3),(140,112,110,.28)],2)
    surge(rng,[(5,6,289,19),(47,-42,276,21),(71,-77,255,23),(89,-109,237,21),
               (121,-119,206,24),(133,-96,176,16),(143,-93,141,18),
               (123,-124,114,16),(87,-150,93,12),(80,-171,65,9),
               (103,-159,37,8),(125,-132,25,4),(143,-125,46,.3)],2)
    surge(rng,[(4,64,276,22),(22,93,257,19),(45,126,248,15),(97,123,228,13),
               (124,97,203,12),(137,90,174,11),(132,112,148,10),(90,146,114,8),
               (58,159,76,4),(67,168,27,2),(83,162,12,.6)])
    surge(rng,[(26,-73,252,23),(74,-96,227,18),(96,-113,206,14),
               (82,-144,173,17),(93,-165,140,11),(130,-147,131,7),
               (145,-127,139,5),(138,-114,146,.7)])
    # A small off-centre pool stirs between the lap and the seal.
    surge(rng,[(52,4,276,14),(73,13,268,13),(95,30,261,9),
               (102,48,268,6),(108,36,278,3),(107,28,273,.5)])

    # Braids of dark foam spill out of the broad collar across the knees.
    surge(rng,[(34,9,295,8),(68,11,291,9),(103,32,285,10),(111,64,267,8),
               (122,87,246,7),(128,103,243,5),(137,109,258,3.1),
               (127,100,278,.22)],1)
    surge(rng,[(34,-39,298,11),(68,-73,282,13),(78,-81,263,11),(95,-69,249,7),
               (109,-75,233,5),(126,-89,226,3),(132,-109,229,.26)])
    surge(rng,[(28,51,261,17),(61,82,245,15),(85,88,215,14),(71,104,184,12),
               (41,92,153,7),(29,86,129,4),(21,62,116,.3)])
    surge(rng,[(92,37,277,5),(104,9,290,4),(98,-19,296,3),
               (102,-32,304,2),(96,-45,308,.28)],0)
    spray([(135,96,239,4,4,-7,29),(98,-120,224,5,26,-13,26),
           (38,-152,185,3.7,12,-20,30),(51,167,56,6.2,23,5,53),
           (78,-159,83,5.2,25,-7,32),(69,101,232,5,-6,5,34)])

    joint('YiEddyL',(0,0,0))
    # A receding spiral curls behind the golden arm; the forward current
    # spills out of the waist and back underneath the rear spiral.
    surge(rng,[(-28,35,241,31),(-32,76,218,37),(-42,123,205,30),
               (-62,166,213,27),(-85,182,249,22),(-99,160,264,17),
               (-111,120,301,15),(-108,125,326,11),(-75,150,340,8),
               (-63,174,330,5),(-66,177,312,3),(-68,165,300,.3)],2)
    surge(rng,[(22,68,238,26),(44,97,211,28),(66,138,189,25),
               (50,165,154,19),(22,182,124,17),(-23,179,121,13),
               (-62,162,163,10),(-65,172,192,7),(-57,183,201,4),
               (-46,187,196,2.2),(-40,186,184,.24)],2)
    surge(rng,[(-29,31,263,26),(-89,79,238,25),(-113,101,199,22),(-145,87,168,24),
               (-170,68,120,22),(-169,39,84,16),(-180,7,52,13),(-182,-40,34,9),
               (-164,-67,42,6),(-145,-79,71,.45)])
    surge(rng,[(-12,155,22,20),(29,172,27,15),(59,173,58,19),(55,164,98,13),
               (20,173,124,11),(-16,187,151,9),(-16,193,182,4),(-3,190,194,.5)])
    surge(rng,[(-69,79,221,11),(-104,136,242,10),(-115,150,277,8),
               (-119,143,315,6),(-97,114,339,4),(-79,104,344,.35)],0)

    surge(rng,[(46,132,70,14),(25,170,95,12),(6,182,146,14),
               (-12,166,179,11),(-46,154,201,11),(-72,155,235,7),
               (-58,169,261,4),(-42,176,273,.5)])
    surge(rng,[(-67,91,232,11),(-39,133,219,10),(-55,157,191,8),
               (-65,143,160,7),(-74,120,149,5),(-97,119,156,2),
               (-101,128,175,.24)],0)
    spray([(-89,133,324,4.2,15,24,28),(-40,163,224,7,12,18,36),
           (18,175,145,6,17,19,25),(28,172,121,4,4,18,18),
           (-22,180,81,5,18,26,22),(-87,148,150,4,17,31,14)])

    joint('YiEddyR',(0,0,0))
    # Tallest hook, behind the hand and separated from the nearer falls
    # by an open interval. A low fork breaks against the water below.
    surge(rng,[(-22,-53,236,33),(-23,-104,198,31),(-49,-153,193,27),
               (-82,-179,227,24),(-92,-174,263,17),(-77,-145,292,16),
               (-69,-141,330,14),(-64,-166,366,12),(-48,-167,391,10),
               (-41,-144,403,8),(-45,-121,398,6),(-57,-111,383,4),
               (-65,-114,366,2.1),(-66,-122,362,.25)],2)
    surge(rng,[(10,-64,272,22),(-6,-93,236,29),(14,-123,193,28),
               (40,-163,172,24),(28,-185,144,21),(-9,-183,123,17),
               (-40,-170,87,14),(-43,-184,51,8),(-32,-189,23,5),(-14,-173,14,.6)],2)
    surge(rng,[(-33,-16,281,21),(-85,-44,251,31),(-113,-84,207,25),
               (-132,-101,167,22),(-115,-136,138,18),(-92,-154,114,12),
               (-93,-169,87,9),(-112,-141,58,6),(-153,-107,67,3),(-156,-96,87,.42)])
    surge(rng,[(4,-168,22,24),(57,-172,42,17),(42,-176,99,13),
               (13,-185,142,13),(6,-174,195,11),(-16,-179,226,9),
               (-28,-193,243,6),(-42,-197,268,4),(-49,-178,280,.22)])
    surge(rng,[(-49,-153,193,14),(-74,-131,226,12),(-94,-118,261,10),(-109,-111,287,10),(-116,-145,301,8),
               (-94,-174,318,6),(-79,-177,343,3),(-68,-160,355,.4)],0)

    surge(rng,[(-23,-91,244,11),(-61,-102,187,15),(-82,-143,171,15),
               (-60,-164,145,12),(-26,-174,153,10),(-14,-166,181,7),
               (-22,-164,207,4),(-38,-174,212,.4)])
    surge(rng,[(-19,-163,220,13),(-60,-167,246,11),(-62,-157,289,8),
               (-78,-129,313,6),(-88,-124,339,4),(-82,-132,351,.3)],0)
    spray([(-87,-178,245,4,-6,-8,35),(-68,-146,353,3,9,-29,38),
           (-43,-160,390,3,2,-5,26),(16,-183,121,6,16,-8,41),
           (-4,-180,63,4,14,-15,24),(-27,-171,124,5,14,-21,34)])

    # Ease the lowest waves into the width of the pedestal, without
    # flattening droplets against a hard radial limit.
    for name in ('YiSpate','YiEddyL','YiEddyR'):
        vertices=parts[name][2]
        for j,(x,y,z) in enumerate(vertices):
            r=(x*x+y*y)**.5
            if r>200:
                bound=200+max(0.,z-160)*.6
                over=r-bound
                if over>0:
                    k=(bound+14.*over/(14.+over))/r
                    vertices[j]=(x*k,y*k,z)
