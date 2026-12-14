"""One 200 cm return of the fictional theatre well, -Y facing the opening.

The upper lip meets the board ends at Y=48. The relief is kept away from
both ends so that the same piece works along either span and at the corners.
Cloud scrolls, split leaves and the fittings are drawn for this stage.
"""
from math import cos, hypot, sin, tau

from pilgrim_shapes import colour, joint, solid, value

WOOD, PAINT, METAL = 'Carving', 'Lacquer', 'Bronze'
pitch, elm, worn, red, wine, clay, ink, blue, jade, mist, leaf, copper, gilt = map(
    colour, '2A1E19 66412D 95653A 974733 65291D BC6641 1C3838 2D5862 '
            '427D74 89AC91 5B9781 996735 C89C55'.split())


def _course(front, back, bottom, top, paint, slot=PAINT, cut=.72, reach=100.):
    """Sweep a bevel along the grain. The far edge lies under the floor."""
    k=min(cut,(back-front)*.35,(top-bottom)*.35)
    outline=((front+k,bottom),(back-k,bottom),(back,bottom+k),(back,top-k),
             (back-k,top),(front+k,top),(front,top-k),(front,bottom+k))
    rings=[[(x,y,z) for y,z in outline] for x in (-reach,reach)]
    shade=(.48,.58,.71,.86,1.04,1.32,1.,.66,.69,.68)
    solid(rings,lambda i:value(paint,shade[i]),slot)


def _point(x,h,d,top):
    # Local drawing coordinates. Positive depth goes out of the substrate.
    return (x,20.5+h,d) if top else (x,-d,-40.+h)


def _stroke(path,depth,relief,tint,top=False,slot=PAINT):
    # Each cross section forms a shallow ridge with two sloping shoulders.
    # Varying the half width at each station gives an actual tapered tip.
    # A quadratic refinement softens the turns in the two facing scrolls.
    # Retain tips and constant relief so horizontal and vertical inlays meet.
    refined=[path[0]]
    for a,b in zip(path,path[1:]):
        for t in (.22,.78):
            refined.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
    path=refined+[path[-1]]
    rings=[]
    for i,(x,h,w) in enumerate(path):
        a,b=path[max(i-1,0)],path[min(i+1,len(path)-1)]
        dx,dh=b[0]-a[0],b[1]-a[1]
        k=w/hypot(dx,dh)
        rings.append([_point(x-u*k*dh,h+u*k*dx,depth+v*relief,top)
                      for u,v in ((-1,-.6),(1,-.6),(.91,.37),(0,1),(-.91,.37))])
    tones=(.63,.75,1.19,1.,.79)
    solid(rings,lambda i:value(tint,tones[i%5]),slot)


def _nail(x,h,depth,r,top):
    # Inset octagonal washer with a brighter, slightly convex rivet head.
    rings=[]
    for w,z in ((1.,-.17),(1.,.11),(.62,.16),(.52,.35),(.32,.38)):
        rings.append([_point(x+w*r*cos(i*tau/8),h+w*r*sin(i*tau/8),depth+z*r,top)
                      for i in range(8)])
    solid(rings,lambda i:(elm,copper,gilt,copper,gilt)[i//8],METAL)


def _cap():
    # The top of the rail is almost level with the board ends. Against the
    # open well, narrow brass strips and spaced pins pick up the light.
    _course(.03,48,-13.5,.02,elm,WOOD,1.3)
    _course(0,3.65,-9.3,.84,worn,WOOD,1.)
    _course(3.21,5.3,-.32,.92,gilt,METAL)
    _course(7.3,33.7,-.6,.87,blue)
    _course(9.44,31.56,.48,.99,ink)
    _course(34.76,36.4,-.42,.83,copper,METAL)
    for side in (-1,1):
        _nail(side*89.,0.,.91,2.47,True)
        for sign in (-1,1):
            _stroke([(side*x,sign*v,r) for x,v,r in
                     ((4,.8,.39),(14,4.3,1.36),(26,5.4,1.98),(42,2.7,1.52),
                      (59,1.74,1.13),(74,4.22,.23))],
                    .96,.53,leaf,True)
        _stroke([(side*x,h,r) for x,h,r in
                 ((7,0,.48),(15,0,1.68),(21,0,1.37),(30,0,.17))],
                1.,.61,gilt,True,METAL)
    _nail(0,0,.96,3.,True)


def _scrolls():
    _course(.41,9,-91,-12.7,red,PAINT,1.6)
    _course(.03,8,-19.2,-13.3,wine)
    _course(.01,6.1,-17.8,-15.8,clay)
    # Complete framed cartouche, with a red reveal at each board joint.
    _course(-.88,4.6,-60.8,-19.5,ink,PAINT,1.34,92.)
    for z in (-58.8,-21.2):
        _course(-1.84,1.2,z-1.,z+1.,copper,METAL,.44,88.8)
    for side in (-1,1):
        def curl(path,d,r,c):
            _stroke([(side*x,h,w) for x,h,w in path],d,r,c)

        # The long stroke opens below the central bud and coils over the
        # smaller one at the end. Narrow ridges catch the lantern light.
        curl(((2,-12,.6),(12,-10,2.4),(25,1,3.6),(34,7,4.6),
              (45,8,5.2),(55,3,4.3),(67,-6,4.2),(75,-9,3.2),
              (83,-5,3.1),(85,3,2.8),(79,9,2.5),(72,8,2.1),
              (70,3,1.72),(74,1,1.38),(77,4,.32)),.86,1.62,leaf)
        curl(((9,-11,.24),(22,-2,1.04),(33,6,1.31),(45,8,1.37),
              (56,2,1.06),(69,-7,.82),(77,-8,.16)),2.19,.7,gilt)
        curl(((20,-12,.36),(35,-5,3.2),(47,-5,4.3),(56,-10,2.53),
              (64,-13,.28)),.92,1.5,jade)
        curl(((6,-4,.49),(13,2,3.06),(19,10,3.2),(27,14,.39)),.94,1.6,mist)
        curl(((57,10,.38),(62,8,2.39),(65,10,2.18),(73,14,.33)),.95,1.38,jade)
        _nail(side*95.6,0,-.33,3.12,False)
    _stroke([(0,-12,.4),(0,-3,4.8),(0,6,6.1),(0,14,.65)],1.,2.71,jade)
    _stroke([(0,-10,.34),(0,1,1.8),(0,8,.37)],3.07,1.14,gilt)


def _bearing():
    # A low swept bearer steps out of the red beam, under the painted panel.
    # Its two ends are left clear so neither corner touches a return.
    _course(.09,15,-67.8,-62.,wine)
    _course(.12,16,-88.5,-83.1,clay)
    _course(.21,21,-102,-88.,blue,PAINT,1.56)
    _course(.11,23,-106,-101.4,copper,METAL,.6)
    half=((12,-86),(26,-85.6),(40,-82.8),(57,-77.5),(69,-70.2),(74,-66.2))
    rings=[]
    for x,z in [(-x,z) for x,z in reversed(half)]+list(half):
        rings.append([(x,y,h) for y,h in
                      ((-2.6,z),(8,z),(8,-62.6),(-2.6,-62.6),
                       (-3.71,-63.8),(-3.71,z+1.23))])
    solid(rings,lambda i:(pitch,elm,ink,copper,jade,mist)[i%6],PAINT)
    for side in (-1,1):
        _stroke([(side*x,h,r) for x,h,r in
                 ((13,-39,.37),(22,-35,1.85),(35,-34,2.08),
                  (48,-32,1.63),(62,-28,.36))],3.66,.85,mist)
    # A stack of chamfered blocks bridges the paint band and the lower fillet.
    for reach,front,lo,hi,col in ((11,-4.7,-103,-96,elm),(14,-5.,-96.6,-87,red),
                                  (17.5,-5.84,-88,-82,copper),(10,-5.4,-82.6,-66,wine),
                                  (15,-5.8,-68,-61.2,clay)):
        _course(front,7,lo,hi,col,PAINT,1.1,reach)


def build():
    joint('LangyingFascia',(0,0,0))
    _cap()
    _scrolls()
    _bearing()
