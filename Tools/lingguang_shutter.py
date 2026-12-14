"""One 440 cm bay of the upper theatre, including the outboard balustrade.

Origin at P(Mid,0,0). The paper faces the well (-Y). The bay is stretched
along X only. The columns, floor, lamps and collision stay in the gallery.
"""
from math import hypot

from pilgrim_shapes import add, colour, joint, solid, value

WOOD, PAINT, METAL, LIGHT = 'Carving', 'Lacquer', 'Bronze', 'Sky'
elm, shadow, chestnut, cinnabar, umber, jade, pine, bronze, brass = map(
    colour, '644430 302525 713F2B 853E2E 512E25 446761 2E4B4C 947140 B58F56'.split())


def _bar(a, b, y, depth, width, tint, slot=WOOD, bevel=0.):
    """Extrude a rectangular or chamfered billet in the elevation plane."""
    x, z = a
    u, v = b[0]-x, b[1]-z
    length = hypot(u, v)
    u, v = u/length, v/length
    r, t = depth*.5, width*.5
    c = min(bevel, r*.75, t*.75)
    # Cross-section basis (+Y, -v X + u Z) points down the billet.
    section = [(-r,-t), (r,-t), (r,t), (-r,t)] if not c else [
        (-r+c,-t), (r-c,-t), (r,-t+c), (r,t-c),
        (r-c,t), (-r+c,t), (-r,t-c), (-r,-t+c)]
    rings = [[(i-v*h, y+d, j+u*h) for d,h in section] for i,j in (a,b)]
    # Keep the cast underside and the worn arris separate in distant views.
    tones = (.69,.83,1.11,1.) if not c else (.69,.75,.83,.93,1.11,1.19,1.,.78)
    solid(rings, lambda i:value(tint,tones[i] if i<len(tones) else .84), slot)


def _rail(x,y,z,w,d,h,tint,slot=WOOD,bevel=0.):
    _bar((x-w/2,z),(x+w/2,z),y,d,h,tint,slot,bevel)


def _paper():
    # Darken the reveal and the underside of the head beam. Sparse vertices
    # preserve a soft uninterrupted field behind the moving fingers.
    xs = (-194,-183,-163,-126,-66,0,66,126,163,183,194)
    levels = ((141,'526677'), (153,'586E7B'), (180,'6B858C'),
              (232,'7B979B'), (323,'869EA2'), (387,'7D969D'),
              (421,'697F89'), (439,'566979'), (450,'526677'))
    colours = {z:colour(hexcode) for z,hexcode in levels}
    def wash(x,y,z):
        falloff = 1.-.36*(abs(x)/194)**8
        return value(colours[z],falloff)
    n = len(xs)
    vertices = [(x,y,z) for y in (78,81) for z,_ in levels for x in xs]
    quads = []
    for j in range(len(levels)-1):
        for i in range(n-1):
            k = j*n+i
            quads.append((k,k+1,k+n+1,k+n))
    m = len(vertices)//2
    faces = quads + [tuple(k+m for k in reversed(q)) for q in quads]
    rim = (list(range(n-1))+list(range(n-1,m-1,n))+
           list(range(m-1,m-n,-1))+list(range(m-n,0,-n)))
    faces.extend((b,a,a+m,b+m) for a,b in zip(rim,rim[1:]+rim[:1]))
    add(vertices,faces,lambda _:wash,LIGHT)


def _window():
    # Stop the lower and upper boards behind the sill and lintel. Side
    # returns join the next bay outside the centerline of the column.
    _rail(0,76,56,440,24,168,shadow)
    _rail(0,76,507,440,24,124,shadow)
    for side in (-1,1):
        _rail(side*205,76,292,30,24,312,umber)
    _paper()
    for i in range(-6,7):
        _rail(i*33.6,63,43,32.9,10,142,
              value(chestnut,.84+.037*((i*7)%6)),WOOD,1.5)
    for z,y,d,h,c,slot in (
            (108,58,30,13,umber,WOOD),(117,54,28,6,jade,PAINT),
            (131,56,40,22,cinnabar,PAINT),(144,55,34,6,elm,WOOD),
            (447,55,34,8,elm,WOOD),(461,56,40,20,cinnabar,PAINT),
            (475,54,32,8,pine,PAINT),(550,54,38,24,umber,WOOD)):
        _rail(0,y,z,440,d,h,c,slot,1.7)
    for z in (125,467):
        _rail(0,36,z,440,3.6,2.7,bronze,METAL,.51)
    for side in (-1,1):
        _bar((side*197,117),(side*197,542),55,33,21,cinnabar,PAINT,2.4)
        _bar((side*185,144),(side*185,446),60,22,5.6,elm,WOOD,.9)
        _bar((side*66,145),(side*66,444),59,22,9.4,umber,WOOD,1.4)

    # Three leaves have a single broad light in the middle and narrow
    # mortised strips either side. The shoulders flare into the transoms.
    for x in (-154,-125,-96,-22,22,96,125,154):
        _bar((x,145),(x,445),67,13,4.3,elm,WOOD,.91)
        for z,sign in ((146,1),(444,-1)):
            shape = [(-4.55,-8),(4.55,-8),(4.55,8),(-4.55,8)]
            rings = [[(x+d*scale,67+e*(.72+.28*scale),z+sign*h) for d,e in shape]
                     for h,scale in ((0,1),(6,1),(9,.78),(13,.72),(17,.43))]
            solid(rings if sign==1 else rings[::-1],chestnut,WOOD)
    for z in (176,396):
        _rail(0,61,z,373,15,4.8,elm,WOOD,.87)
    # Restrict the pierced decoration to the upper transom. The broad
    # center fields read as light, without bright ornaments at eye height.
    for x in (-125,0,125):
        for side in (-1,1):
            for direction in (-1,1):
                _bar((x,419+20*direction),(x+side*19,419),55,9,3.9,
                     jade,PAINT,.66)
            _rail(x+side*33,57,419,31,9,3.7,elm)
            _bar((x+side*48,419),(x+side*48,444),57,9,3.7,elm)
        _bar((x,399),(x,439),56,5,2.8,pine,PAINT)
        _bar((x-4,415),(x+4,423),54,9,11.3,bronze,METAL,1)

    # Recessed painted boards with cropped corners above the light.
    for x in (-126,0,126):
        _rail(x,60,509,119,12,60,umber,WOOD,2)
        _rail(x,53,509,112,8,48,pine,PAINT,1.5)
        for side in (-1,1):
            _rail(x,47,509+side*20,83,5,2.6,jade,PAINT)
            _bar((x+side*53,502),(x+side*53,516),47,5,2.6,jade,PAINT)
            for direction in (-1,1):
                _bar((x+side*41,509+direction*20),(x+side*53,509+direction*7),
                     47,5,2.6,jade,PAINT)


def _balustrade():
    # Keep the original 35 cm sill footprint and 108 cm high guardrail.
    # The neutral plinth uses the matte painted slot, sharing the bay's
    # four draws and avoiding the directionality of the wood shader.
    ash, slate, warm = map(colour,'77756D 565655 989188'.split())
    _rail(0,-48,18,440,28,32,slate,PAINT,2.1)
    for j in range(5):
        x = (j-2)*88
        _rail(x,-48,18,87.25,30,27,value(ash,1+.037*((j*3)%5-2)),PAINT,2.3)
        _rail(x,-48,35,87.45,35,8,warm,PAINT,1.65)
    _rail(0,-48,43,440,17,9,umber,WOOD,1.3)
    _rail(0,-48,85,440,15,8,jade,PAINT,1.4)
    _rail(0,-48,93,440,17,11,cinnabar,PAINT,1.5)
    _rail(0,-48,102,440,21,12,chestnut,WOOD,3.8)
    _rail(0,-57,93,440,2.4,1.9,bronze,METAL,.4)
    for j in range(-3,4):
        x = j*47
        _bar((x,46),(x,83),-48,12,8.7,cinnabar,PAINT,1.3)
        for sign in (-1,1):
            z = 64+sign*14
            _rail(x,-48,z,15,15,6,pine,PAINT,1.2)
            _rail(x,-48,z-sign*4,11,13,2,bronze,METAL,.4)
    for x in (-164.5,-70.5,70.5,164.5):
        for s in (-1,1):
            for step in (-1,1):
                _bar((x,64+step*17),(x+s*17,64),-48,9,5.2,jade,PAINT,.73)
        _bar((x,47),(x,81),-47,6,3.4,pine,PAINT)
        _bar((x-4,60),(x+4,68),-48,10,11.2,brass,METAL,1.)


def build():
    joint('LingguangShutter',(0,0,0))
    _window()
    _balustrade()
