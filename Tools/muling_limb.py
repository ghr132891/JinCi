"""Common-origin, instanced components of the suspended timber marionette.

The rod's two pivot centres lie on Z at 0 and 100 cm. The hand opens toward
+X with the thumb on the negative Y side. The wrist is centred at the origin.
"""
from math import sin, cos, tau
from mathutils import Vector
from pilgrim_shapes import joint, colour, value, tube, loom, solid, ell

# Old heartwood exposed by wear, iron-dark end grain and surviving bronze leaf.
wood, dark, worn, brass, bright, bronze, patina, shadow = map(colour,
    '593B29 2E201D 886045 A3784D D4A875 684732 48665A 1E1918'.split())
M = 'Bronze'
W = 'Carving'


def streak(c, n):
    # Keep the fibres continuous down a shaft or across a knuckle.
    return lambda i: value(c, .92+.29*sin(7.407*(i%n))+.155*cos(i//n*1.68))


def socket(z,scale):
    # Turn an unbroken bronze ferrule on each side of the wooden joint.
    # Sharing profile rings keeps the twelve pairs of pivots inexpensive.
    ell((0,0,z),tuple(scale*r for r in (10.8,11.65,11.65)),streak(dark,10),W,10,5)
    profile=[(4.4,10.59,bronze),(7.,11.5,bronze),(9.76,10.26,bronze),
             (10.95,8.93,brass),(11.24,8.12,bright),(11.89,7.48,patina),
             (11.97,6.72,shadow),(11.84,4.4,patina),(13.74,3.94,bronze),
             (13.91,2.64,bright)]
    n=10
    def finish(i):
        band=i//n
        if band>=len(profile)-1:return brass
        c=profile[band][2]
        if band in (1,2,4,5) and (i*13+band)%17<3:return patina
        return value(c,.91+.13*sin(i*3.73))
    for s in (-1,1):
        rings=[[(scale*s*x,scale*r*cos(j*tau/n),z+scale*s*r*sin(j*tau/n))
                for j in range(n)] for x,r,c in profile]
        solid(rings,finish,M)


def link():
    joint('MulingLink',(0,0,0))
    for z,d in [(0,1),(100,-1)]:
        # The slightly smaller distal hub nests in the next proximal one.
        socket(z,1. if z==0 else .84)
        heights=[(6,7.3),(10.5,10.1),(14.4,10.75),(17,9.04),(22.4,8.32)]
        tube([(0,0,z+d*h) for h,_ in heights],[r for _,r in heights],
             streak(wood,12),W,12)
        for k,a,b,c in [(13.6,11.58,4.,bronze),(15.9,11.37,1.24,bright),(20,9.27,1.67,brass)]:
            tube([(0,0,z+d*(k+h)) for h in (-b*.5,b*.5)],a,c,M,10)

    # A pierced mortise between two ridged wooden rails. Small bronze strips
    # follow the openings. There is no opaque backing across these windows.
    rail=[(16.4,3.72,5.61,4.97),(23,4.21,6.53,4.72),
          (32,6.78,6.36,3.88),(43,6.15,5.21,3.24),
          (50,4.17,5.76,4.29),(57,6.11,5.28,3.21),
          (68,6.76,6.34,3.82),(77,4.19,6.46,4.75),(83.6,3.7,5.62,4.92)]
    for s in (-1,1):
        loom([(z,rx,ry,0,s*y) for z,y,rx,ry in rail],streak(wood,10),W,10)
        for face in (-1,1):
            tube([(face*rx*.965,s*y,z) for z,y,rx,ry in rail],
                 [.65,1.17,1.,.7,1.4,.7,1.,1.17,.65],streak(worn,6),W,6)
            tube([(face*rx*.71,s*(y+ry*.66),z) for z,y,rx,ry in rail],
                 [.3,.66,.57,.37,.74,.37,.57,.66,.3],brass,M,5)
    for z in (25.8,74.2):
        tube([(0,-6,z),(0,6,z)],2.25,bronze,M,7)
    tube([(-7.47,0,50),(7.47,0,50)],3.82,bronze,M,8)
    for s in (-1,1):
        tube([(s*7.2,0,50),(s*8.22,0,50)],2.76,bright,M,6)


def pivot(p,r):
    # Hinges turn around the local palmar tangent. The exposed ends of
    # the transverse through-pin are oxidised, with a bright central boss.
    ell(p,(r,r*.93,r),dark,W,8,4)
    tube([p+Vector((0,r*s,0)) for s in (-1.,-.83,.83,1.)],
         [r*.49,r*.77,r*.77,r*.49],brass,M,8)
    for sign in (-1,1):
        tube([p+Vector((0,r*sign*t,0)) for t in (.94,1.085)],r*.32,patina,M,5)


def digit(points,radius):
    pts=list(map(Vector,points))
    for p,r in zip(pts,radius):
        pivot(p,r)
    for i,(p,q,r) in enumerate(zip(pts,pts[1:],radius)):
        # Slightly angular, tapered longitudinal flutes between pin seats.
        direction=q-p
        last=i==len(pts)-2
        heights=[.094,.24,.59,.82,1.] if last else [.094,.24,.73,.916]
        widths=[.79,.94,.72,.48,.095] if last else [.82,.91,.71,.64]
        outward=direction.normalized().cross(Vector((0,1,0))).normalized()
        bend=[0.,.12,.26,.11,-.31] if last else [0.,0.,0.,0.]
        spine=[p+direction*a+outward*r*b for a,b in zip(heights,bend)]
        tube(spine,[r*w for w in widths],streak(wood,8),W,8)
        tube([p+direction*a for a in (.20,.30)],r*.97,bronze if i else brass,M,8)
        # Separate narrow convex ridge running toward each nail.
        tube([sample+outward*r*w for sample,w in zip(spine,widths)],
             [r*.16,r*.21,r*.18,r*.08,.06] if last else [r*.13,r*.22,r*.19,r*.11],
             worn if not last else brass,M if last else W,5)


def hand(make_digit=digit):
    joint('MulingHand',(0,0,0))
    ell((0,0,0),(9.35,9.57,9.32),streak(dark,12),W,12,6)
    loom([(2,8,8),(5,9.5,10),(10,7.1,8.4),(14,6.2,9.7),(19,6.7,12.2)],
         streak(wood,12),W,12)
    for z,h,k,c in [(7,3.6,10.6,bronze),(9.32,1.24,10.3,bright),(12.72,2.43,10.3,patina)]:
        loom([(z-h*.5,k*.92,k),(z+h*.5,k*.93,k)],c,M,12)
    # A cupped fan of four carved metacarpals. The thumb opposes the
    # fingertips and joins at the heel of the fan, below the index knuckle.
    fingers=[
        [(1,-11.25,34.3),(4.6,-14.4,52.1),(11.6,-16.6,64.7),(20.4,-16.1,72.4)],
        [(0,-3.7,36.),(3.2,-4.6,55.9),(10.5,-5.65,69.9),(20.2,-5.25,78.5)],
        [(.3,3.84,34.7),(5.1,5.8,53.1),(14.8,7.5,65.3),(24.2,7.,70.8)],
        [(2.5,11.2,31.1),(8.5,15.4,46.4),(16.6,18.7,54.8),(24.3,18.4,57.1)]]
    for i,path in enumerate(fingers):
        x,y,z=path[0]
        shaft=[(.08,y*.49,12.),(-.32,y*.72,17.4),(x*.46-.66,y*.94,24.1),(x,y,z)]
        tube(shaft,[4.23,5.14,4.25,3.21],streak(wood,9),W,9)
        for sign in (-1,1):
            tube([(px+sign*off,py,pz) for (px,py,pz),off in zip(shaft,[4.,5.,4.,3.])],
                 [.55,1.28,.94,.34],worn if sign<0 else bronze,M if sign>0 else W,6)
        k=[1.,1.01,.96,.88][i]
        make_digit(path,[3.72*k,3.14*k,2.53*k])
    make_digit([(3.,-9.45,16.),(8.42,-18.1,22.52),(17.82,-23.25,33.71),(28.75,-19.82,40.33)],
          [4.88,4.07,3.14])
    # Four raised copper petals splay across the palm around the axle.
    for side in (-1,1):
        for s in (-1,1):
            edge=[(5.3,3.3,23.),(5.6,7.84,24.7),(5.,10.12,24.3),
                  (4.82,11.48,22.6),(5.,10.78,21.),(5.2,9.35,21.48)]
            tube([(x*side,y*s,z) for x,y,z in edge],
                 [.82,.88,.74,.66,.53,.17],brass,M,6)
            tube([(side*4.64,s*4.2,22.),(side*4.9,s*3.82,25.6),
                  (side*3.93,s*3.61,27.85), (side*3.34,s*4.91,30.)],
                 [1.02,1.23,.75,.14],streak(brass,5),M,5)
    # The central bronze rivet fastens the strap to the metacarpals.
    for side in (-1,1):
        tube([(0,0,19.6),(side*5.7,0,19.6)],6.31,bronze,M,10)
        tube([(side*5.45,0,19.6),(side*6.57,0,19.6)],5.14,brass,M,10)
        tube([(side*6.41,0,19.6),(side*6.97,0,19.6)],4.06,patina,M,8)
        tube([(side*6.88,0,19.6),(side*7.72,0,19.6)],1.95,bright,M,6)


def build():
    link()
    hand()
