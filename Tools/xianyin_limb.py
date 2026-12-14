"""Xianyin • forked elm spars, pin-jointed hands and curved wooden hooks.

The silhouette follows the climbing puppet on JinCi board 23. The split
tenons, wedge keys and cord lashings are our interpretation of its joinery.
Each mesh retains the TheatrePose axes and local lengths.
"""
from math import cos, sin, tau
from pilgrim_shapes import joint, colour, value, tube, loom, solid, ell
from muling_limb import streak

W, M = 'Carving', 'Bronze'
elm, heart, sap, chip, bark, cord, iron, brass, green, black = map(colour,
    '91694A 62422E B1865C D1A573 412B22 702C20 59402D A17D50 42574A 241D19'.split())


def end(z, direction):
    """Two dark bronze washers on a broad turned wooden drum."""
    k = 1. if direction > 0 else .86
    # The ring normals face outwards on both ends of the axle.
    def turn(rows, paint, material, n=14):
        solid([[(x*k, r*k*cos(tau*i/n), z+r*k*sin(tau*i/n))
                for i in range(n)] for x, r in rows], paint, material)

    turn([(-9.7,8.2),(-8.7,10.3),(-6,11.6),(-3,11.68),
          (0,11.32),(3,11.68),(6,11.6),(8.7,10.3),(9.7,8.2)],
         lambda i: streak(heart if i//14 in (3,4) else elm,14)(i),W)
    profile=[(8.6,8.8,iron),(9.2,10.2,brass),(9.97,9.72,iron),
             (10.25,8.51,green),(10.01,7.63,black),(9.91,5.9,green),
             (10.9,5.45,iron),(11.1,4.58,brass),(11.98,4.19,iron),
             (12.47,3.1,black),(12.19,1.84,black)]
    for sign in (-1,1):
        rows=profile[::sign]
        def finish(i):
            j,lane=divmod(i,14)
            if j>=len(rows)-1:
                return black
            c=rows[j+(sign<0)][2]
            if c==brass and (lane+2*j)%5==0:
                c=green
            return value(c,.94+.18*cos(3.3*lane+j))
        turn([(sign*x,r) for x,r,_ in rows],finish,M)
        # Square locking key crossing the dark, recessed end of the axle.
        tube([(sign*k*x,0,z) for x in (12.,12.67,13.)],
             [k*2.58,k*2.33,k*1.91],streak(iron,4),M,4)
        for side in (-1,1):
            tube([(sign*x*k,side*7.47*k,z) for x in (9.82,10.58,10.96)],
                 [1.24*k,1.04*k,.64*k],iron,M,6)

    def neck(rows,c,m):
        loom(sorted((z+direction*h,x,y) for h,x,y in rows),c,m,14)
    neck([(6,7.4,7.7),(11,9.1,9.7),(14,9.3,9.8),
          (18,8.3,9.69),(23,6.7,9.52)],streak(heart,14),W)
    neck([(10.4,9.,9.64),(11.34,10.42,10.82),(12.,10.52,10.86),
          (14.22,10.04,10.58),(14.78,9.,9.47)],
         lambda i:(iron,brass,green,iron,black)[i//14],M)
    # Old lacquered linen grips the split socket below the ferrule.
    for h in (16.2,18.03,19.86):
        r=9.95-(h-16.2)*.26
        neck([(h-.83,r-.67,9.64),(h,r,10.2),(h+.82,r-.67,9.66)],
             streak(cord,14),W)


def link():
    joint('XianyinLink',(0,0,0))
    end(0,1)
    end(100,-1)
    # The two flattened staves are separated by a real slot. The rails
    # flare at the ends and carry a deep flute along each cut face.
    profile=[(18,4.11,6.63,5.14),(23,4.44,6.5,4.98),
             (28,4.67,6.25,4.26),(33,4.69,5.46,3.81),
             (41,5.07,4.81,3.08),(51,5.19,4.48,2.9),
             (64,4.86,5.02,3.32),(71,4.62,5.67,3.76),
             (77,4.21,6.37,4.76),(82,3.96,6.23,4.98)]
    section=[(.8,-.86),(1.,-.52),(.96,-.16),(.8,.04),(1.,.22),
             (.95,.65),(.58,.95),(-.22,1.),(-.8,.86),(-1.,.52),
             (-.94,.16),(-.8,-.04),(-1.,-.22),(-.95,-.65),(-.58,-.95),(.22,-1.)]
    for side in (-1,1):
        rings=[]
        for z,y,w,r in profile:
            rings.append([(u*w,side*y+v*r+.21*sin(.16*z+u),z) for u,v in section])
        def grain(i):
            band,lane=divmod(i,16)
            if band>=len(rings)-1:
                return bark
            c=(sap,elm,bark,heart,sap,elm,elm,heart)[lane%8]
            if (lane-2*side)%8==2 and band in (1,2,6):
                c=chip
            return value(c,.95+.16*sin(lane*2.63+band*.81))
        solid(rings,grain,W)
        # Scars taper back into the wood rather than crossing the entire stave.
        for s in (-1,1):
            for a in (1,5):
                span=profile[a:a+4]
                tube([(s*.965*w,side*y+s*r*v,z) for (z,y,w,r),v in
                      zip(span,(.47,.37,.31,.28))],
                     [.08,.46,.29,.057],streak(sap,5),W,5)
    for z in (28.5,71.5):
        loom([(z+h,w,r) for h,w,r in [(-1.96,5.72,8.61),(-1.4,6.52,9.6),
              (-1.07,6.66,9.75),(1.18,6.49,9.55),(1.7,5.65,8.52)]],
             lambda i:(iron,brass,green,iron,black)[i//14],M,14)
        for side in (-1,1):
            tube([(side*x,0,z) for x in (5.98,6.89,7.22)],
                 [1.63,1.41,.83],streak(iron,6),M,6)
    tube([(0,0,28),(0,.28,51),(0,0,72)],.49,cord,W,6)
    loom([(46,.58,.58),(48,1.38,1.43),(51,1.27,1.22),(54,.64,.68)],
         streak(heart,8),W,8)


def hand(make_digit):
    joint('XianyinHand',(0,0,0))
    ell((0,0,0),(9.35,9.57,9.32),streak(heart,12),W,12,6)
    loom([(2,8,8),(6,8.68,9.4),(10,6.41,7.62),(14,5.45,8.24),
          (16,4.63,9.48),(18,3.21,9.94)],streak(elm,12),W,12)
    loom([(5,8.48,9.4),(6,9.71,10.29),(7,9.22,10.23),(8,8.3,9.3),
          (10,7.72,8.7),(11,7.9,9.32),(11.68,6.4,8.28)],
         lambda i:(iron,brass,iron,green,iron,brass,black)[i//14],M,14)
    # The four metacarpals splay from a common heel then separate well
    # before the knuckle. Dark side faces keep the openings legible.
    for i,p in enumerate(((1,-11.25,34.3),(0,-3.7,36),(.3,3.84,34.7),(2.5,11.2,31.1))):
        x,y,z=p
        k=(1.,1.02,.95,.85)[i]
        rows=[(12,-.5,.48,3.63,3.82),(16,-.8,.71,4.08,3.81),
              (20,-1.17,.94,3.78,3.1),(24,-1.23,1.04,3.23,2.42),
              (z-5.,-.89,1.02,2.81,2.22),(z-2.46,-.56,1.,3.12,2.96),
              (z,0,1.,2.48,2.57)]
        loom([(h,w*k,r*k,a+x*(h-12)/(z-12),y*b) for h,a,b,w,r in rows],
             lambda j:streak((sap,elm,heart,bark,elm,elm,sap,elm,heart,bark,elm,elm)[j%12],12)(j),W,12)
        for side in (-1,1):
            tube([(x*(h-12)/(z-12)+a+side*.94*w*k,b*y,h)
                  for h,a,b,w,r in rows],[.4,.96,.85,.58,.49,.71,.18],
                 streak(sap,5),W,5)
        loom([(z+h,w*k,r*k,x+a,y) for h,w,r,a in
              [(-4.76,2.83,2.32,-1.03),(-4.29,3.23,2.79,-.96),
               (-3.06,3.36,3.,-.79),(-2.62,3.,2.74,-.68)]],
             lambda j:(iron,green,brass,iron)[j//10],M,10)
        make_digit([p],[3.72*k])
    tube([(0,-4,10),(1,-6,12.8),(3,-9.45,16)],[3.6,4.2,3.91],streak(elm,10),W,10)
    make_digit([(3.,-9.45,16.)],[4.88])
    # A transverse pin through the heel leaves the distal slots open.
    for side in (-1,1):
        tube([(side*x,0,15.6) for x in (3.,5.42,5.74,5.89,6.,6.27,6.96)],
             [4.91,5.24,4.74,4.17,3.41,2.87,1.35],
             lambda i:(iron,brass,green,black,iron,brass,black)[i//12],M,12)
        for s in (-1,1):
            tube([(side*x,s*y,z) for x,y,z in
                  [(4.4,1.,12),(5.12,4.4,14),(4.33,7.14,16.6),(3.63,9.85,19.7)]],
                 [.44,1.08,.93,.36],streak(cord,6),W,6)


def phalanx(tip):
    """All 186 knuckles share two meshes. The terminal tangent hooks
    toward +X. Ease the last curve back 0.10 units to clear the rail."""
    joint('XianyinNail' if tip else 'XianyinPin',(0,0,0))
    loom([(-1.25,.39,.43),(-.68,.95,.89),(.43,1.03,.96),(1.29,.69,.67)],
         streak(heart,8),W,8)
    tube([(0,y,0) for y in (-1.26,-1.04,-.86,.86,1.04,1.26)],
         [.31,.59,.68,.68,.59,.31],
         lambda i:(brass,green,iron,green,brass,black)[i//7],M,7)
    rows=[(0,.71,0),(1.9,.89,0),(3.42,.68,-.36),(5.1,.51,-.62),
          (6.6,.39,-.57),(8.11,.29,-.13),(9.19,.17,.51),(10,.046,1.26)] if tip else [
          (0,.72,0),(1.9,.86,0),(3.21,.74,-.08),(6.3,.49,-.22),(8.3,.63,-.15),(10,.58,0)]
    def stripe(i):
        j,k=divmod(i,8)
        c=(sap,elm,heart,elm,sap,heart,elm,elm)[k]
        if j==0 or j>=len(rows)-2:
            c=bark
        return value(c,.98+.15*sin(3.31*i))
    loom([(z,w,w*.88,x,0) for z,w,x in rows],stripe,W,8)
    loom([(1.34,.86,.81),(1.62,.965,.87),(2.18,.86,.78)],
         lambda i:(iron,green,black)[i//8],M,8)
    if tip:
        tube([(x-w*.89,0,z) for z,w,x in rows[2:]],
             [.14,.17,.14,.11,.074,.028],streak(sap,5),W,5)
