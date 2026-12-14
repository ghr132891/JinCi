"""Qiansi • pierced elm staves, bronze clasps and hollow-backed hands.

The ends register on the same pair of axes as the first puppet (0 and
100 cm). The modest waist exposes an open mortise from either side.
"""
from math import cos, sin, tau
from pilgrim_shapes import joint, colour, value, tube, loom, ell, solid
from muling_limb import streak

wood, iron, salt, shell, bright, axle, patina, shadow, dark = map(colour,
    '78573F 34221B BF9467 A87849 DBAB72 6B4830 47574A 211817 493027'.split())
M, W = 'Bronze','Carving'


def hinge(z,d):
    # A worn cap sits proud of a recessed sea-green washer. Four short
    # raised studs on its face catch grazing light as the arm rotates.
    scale = 1. if d==1 else .86
    ell((0,0,z),tuple(scale*v for v in (9.4,11.7,11.7)),streak(iron,12),W,12,6)
    profile=[(3.8,10.6,axle),(6.7,11.8,axle),(8.6,11.5,shell),
             (9.76,10.4,bright),(10.12,9.76,axle),(10.5,8.1,patina),
             (10.24,7.04,shadow),(10.17,5.5,shell),(11.25,5.,shell),
             (12.95,3.14,bright),(13.06,1.79,iron)]
    n=14
    def tint(i):
        j=min(i//n,len(profile)-1)
        c=profile[j][2]
        if j in (2,4,7) and (i*3+j*d)%17<=2: c=patina
        return value(c,.97+.14*sin(i*1.44))
    for s in (-1,1):
        rings=[[(s*scale*x,scale*r*cos(j*tau/n),z+s*scale*r*sin(j*tau/n))
                for j in range(n)] for x,r,_ in profile]
        solid(rings,tint,M)
        for j in range(4):
            a=tau*(j+.5)/4
            tube([(s*x*scale,7.3*scale*cos(a),z+scale*7.3*sin(a)) for x in (9.9,11.1)],
                 [1.02,.67],shell,M,5)
    # A dark wooden neck exposed between the binding and the pin.
    def lathe(rows,c,m):
        loom(sorted((z+h*d,r,r) for h,r in rows),c,m,12)
    lathe([(6,7.8),(10,9.5),(12,9.8),(21,8.8)],streak(dark,12),W)
    lathe([(10.8,9.8),(11.8,11.27),(12.9,11.23),(13.8,10.75),
           (16.7,10.28),(17.4,10.72),(18.2,10.38),(18.76,9.13)],
          lambda i:[axle,bright,axle,shell,axle,patina,bright,iron][min(7,i//12)],M)
    lathe([(19,9.72),(20.6,9.61)],axle,M)


def link():
    joint('QiansiLink',(0,0,0))
    hinge(0,1)
    hinge(100,-1)
    # The rails flare at the tenons, then pull sharply in to a narrow
    # waist. Raised heartwood edges catch the light in place of pale stripes.
    profile=[(16.,3.48,5.98,5.08),(21,4.32,6.53,4.91),(26,4.12,6.62,4.72),
             (33,4.52,5.42,3.48),(39,5.,4.71,2.85),(52,4.73,4.25,2.78),
             (63,4.2,4.93,2.99),(69,4.27,5.55,3.52),(75,4.16,5.79,4.17),
             (80,3.72,6.45,4.66),(84,3.4,5.77,4.62)]
    for side in (-1,1):
        def tint(i):
            j=i%14
            c=(wood,dark,wood,wood,wood,dark,wood,wood,dark,wood,wood,iron,wood,dark)[j]
            if (j+side*3)%7==1 and i//14 in (2,3,4,6): c=salt
            return value(c,.98+.24*cos(1.4*i)+.09*sin(i//14))
        loom([(z,rx,ry,0,side*y) for z,y,rx,ry in profile],tint,W,14)
        for s in (-1,1):
            tube([(s*rx*.948,side*(y+.43*sin(.2*z)),z) for z,y,rx,ry in profile],
                 [.24,1.21,1.12,.69,.42,.37,.55,.84,1.,.86,.33],streak(wood,6),W,6)
            # Broken gilding on the inner edge of the slot.
            tube([(s*rx*.82,side*(y-.52*ry),z) for z,y,rx,ry in profile],
                 [.21,.77,.79,.57,.32,.31,.38,.55,.86,.65,.21],
                 lambda i: shell if i//5 in (1,2,7,8) else axle,M,5)
            for a in (-1,1):
                tube([(s*x,side*y,50+a*q) for x,y,q in
                      [(6.,4.7,29),(6.9,5.08,26),(6.,6.74,24),(5.03,7.57,25),(5.,7.8,27)]],
                     [.88,1.16,.88,.58,.16],shell,M,5)
    # Two bronze bindings carry the load at either end of the mortise.
    # Narrow metal lips return into the wood, with an exposed pin on both sides.
    for z,d in ((31.,1),(69.,-1)):
        loom(sorted((z+d*h,x,y) for h,x,y in
            [(-2.,5.22,8.26),(-1.7,6.22,9.28),(-1.28,6.46,9.4),
             (-.86,6.32,9.),(.83,6.,8.82),(1.19,6.24,8.9),(1.62,5.2,7.7)]),
             lambda i: (axle,bright,axle,patina,shell,bright,iron)[i//14],M,14)
        for s in (-1,1):
            tube([(s*x,0,z) for x in (5.9,6.5,6.8)],[1.38,1.21,.71],shell,M,7)
    # A taut dark cord visible through the window and a small stopper knot.
    tube([(0,0,31),(0,.25,52),(0,0,69)],.65,dark,W,6)
    for z,c in [(47,axle),(49.6,patina),(52,shell)]:
        ell((0,.23,z),(1.45,1.45,1.55),c,M,7,4)


def hand(make_digit):
    """Four separate palm rails and an opposing thumb. Keep the five
    attachment points in sync with TheatrePose.h via the caller's check."""
    joint('QiansiHand',(0,0,0))
    ell((0,0,0),(9.35,9.57,9.32),streak(dark,12),W,12,6)
    loom([(2,8,8),(6,8.68,9.4),(11,5.94,7.42),(16,5.11,8.58),(19,4.61,10.4)],
         streak(wood,12),W,12)
    loom([(5,8.48,9.4),(6,9.71,10.29),(7,9.22,10.23),(8,8.3,9.3),
          (10,7.72,8.7),(11,7.9,9.32),(11.68,6.4,8.28)],
         lambda i:(axle,bright,shell,patina,axle,shell,dark)[i//14],M,14)
    for i,p in enumerate(((1,-11.25,34.3),(0,-3.7,36),(.3,3.84,34.7),(2.5,11.2,31.1))):
        x,y,z=p
        k=(1.,1.02,.95,.85)[i]
        shaft=[(-.72,y*.48,11.),(-.65,y*.66,16.2),(x*.25-1.21,y*.91,22.),
               (x*.6-.98,y*.98,z-6.),(x-.57,y,z-3.6),p]
        tube(shaft,[v*k for v in (3.45,4.21,3.68,2.58,3.14,2.68)],streak(wood,9),W,9)
        for sign in (-1,1):
            tube([(px+sign*k*off,py,pz) for (px,py,pz),off in
                  zip(shaft,[3.18,4.,3.64,2.35,2.86,2.45])],
                 [.44,1.03,.78,.61,.76,.21],streak(salt,5) if sign<0 else axle,M if sign>0 else W,5)
        tube(shaft[3:5],[2.93*k,3.31*k],streak(shell,9),M,9)
        make_digit([p],[3.72*k])
    # The thumb forks out of its own sloping tenon in the heel.
    tube([(0,-4,10),(1,-6,12.8),(3,-9.45,16)],[3.6,4.2,3.91],streak(wood,10),W,10)
    make_digit([(3.,-9.45,16.)],[4.88])
    for s in (-1,1):
        # Short flared leaves at the palm heel leave the distal slots clear.
        for k in (-1,1):
            tube([(x*s,y*k,z) for x,y,z in [(4.,3.,14.),(4.8,6.,16.),
                  (4.57,9.13,19.4),(3.62,11.32,21.7),(2.93,10.6,23.2),
                  (3.14,8.93,23.),(3.23,8.47,22.)]],
                 [.53,1.1,.99,.82,.69,.47,.12],streak(shell,6),M,6)
            tube([(s*x,k*y,z) for x,y,z in [(4.23,1.1,22.),(3.95,2.7,24.6),
                  (3.56,4.16,26.9),(2.81,3.8,29.)]],[.9,1.01,.71,.19],shell,M,5)
        # A pierced-looking bronze boss nested inside the strap.
        tube([(s*x,0,18.8) for x in (3.,5.05,5.34,5.62,5.79,6.35,6.8,7.02)],
             [5.68,5.88,5.31,4.15,3.61,3.05,2.46,1.18],
             lambda i:(axle,bright,shell,patina,shadow,axle,bright,iron)[i//12],M,12)


def phalanx(tip):
    """Long concave flutes. The distal section bows out before turning
    inward toward +X. The centreline ends at the original beam contact."""
    joint('QiansiNail' if tip else 'QiansiPin',(0,0,0))
    # A chamfered block has flat cheeks for the pin and a rounded back.
    # Avoid tiny pole triangles on all 186 knuckles and hanger supports.
    loom([(-1.25,.39,.43),(-.68,.92,.87),(.36,1.01,.93),(1.4,.75,.66)],
         streak(dark,8),W,8)
    tube([(0,y,0) for y in (-1.26,-1.01,1.01,1.26)],
         [.31,.63,.63,.31],lambda i:(shell,patina,bright,shadow)[i//7],M,7)
    rows=[(0,.71,0),(1.9,.91,0),(3.42,.75,-.27),(5.1,.58,-.42),
          (6.6,.43,-.36),(8.18,.32,.17),(9.23,.18,.77),(10,.046,1.36)] if tip else [
          (0,.72,0),(1.9,.86,0),(3.21,.72,-.065),(6.3,.51,-.19),(8.29,.61,-.13),(10,.53,0)]
    def stripe(i):
        j,k=divmod(i,8)
        c=(wood,dark,salt,wood,wood,dark,wood,wood)[k]
        if j==0 or j==len(rows)-2: c=dark
        return value(c,.96+.19*sin(3.31*i))
    loom([(z,w,w*.89,x,0) for z,w,x in rows],stripe,W,8)
    loom([(1.49,.87,.81),(1.72,.96,.87),(2.29,.85,.78)],
         lambda i:(bright,axle,iron)[i//8],M,8)
    if tip:
        tube([(x-w*.88,0,z) for z,w,x in rows[2:]],
             [.18,.24,.21,.15,.103,.032],streak(shell,5),M,5)
