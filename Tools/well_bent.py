"""One well support. Units are centimetres from the walk at deck level.

-Y faces the well. The pier borrows the eight-sided silhouette of the
Fish Pond piers. The specific lotus, paired arms and colour scheme are
a design for the fictional elevated hall.
"""
from math import cos, sin, pi, tau
from pilgrim_shapes import colour, joint, solid, tube, value

WOOD, PAINT, STONE = 'Carving', 'Lacquer', 'Stone'
umber, elm, red, earth, soot, copper, jade, turquoise, lapis, ink, ochre = map(
    colour, '4D3129 70412F 9D5133 7D392A 342620 C49758 437869 63978C 355A64 263E42 AB7B4B'.split())


def _octagon(levels):
    """Each edge has a fine bevel. The waterlines wander across it."""
    rings = []
    for z,r,stain,_ in levels:
        row = []
        for j in range(8):
            for bevel in (-.047,.047):
                a = (j+.5)*pi/4+bevel
                rise = stain*(.6*sin(3*a-.47)+.32*cos(5*a+.3)+.1*sin(7*a))
                row.append((r*cos(a),r*sin(a),z+rise))
        rings.append(row)
    colors = [colour(level[-1]) for level in levels]
    def dye(i):
        band = min(i//16,len(levels)-1)
        r = 1.08 if i%2==0 else .985
        if i==16*(len(levels)-1):
            return colors[0]
        return value(colors[band],r+.055*cos(4.2*(i%16)+.55*band))
    solid(rings,dye,STONE)


def _lotus():
    # Carved ridges climb from a broad lower foot to the waist, and
    # open again in the other direction to meet the neck moulding.
    for upper in (False,True):
        profile = [(-785,40,8,4),(-778,43,14,6),(-768,48,17,8),
                   (-759,51,11,6),(-754,51,1.2,2)] if upper else [
                   (-832,61,1.3,2),(-825,58,14,6),(-817,51,19,9),
                   (-806,44,15,8),(-799,40,9,4)]
        for j in range(8):
            a = (j+.5*upper)*pi/4
            ca,sa = cos(a),sin(a)
            rings = []
            for z,r,w,h in profile:
                ring = []
                for d,l in [(-1.6,0),(-.3,-1),(.5,-.76),(1,0),(.5,.76),(-.3,1)]:
                    u,v = r+h*d,w*l
                    ring.append((ca*u-sa*v,sa*u+ca*v,z))
                rings.append(ring)
            c = colour('A1A696' if upper else '81948A')
            solid(rings,lambda i:value(c,(.59,.82,1.03,1.1,.74,.63)[i%6]),STONE)


def _pier():
    _octagon([(-910,75,0,'354D45'),(-864,75,0,'374E44'),(-857,75,3,'41635D'),
              (-848,75,5,'537368'),(-845,75,0,'768B79'),(-843,72,0,'748577'),
              (-842,65,0,'42544F'),(-838,65,0,'9AA594'),(-835,69,0,'7F9484'),
              (-831,69,0,'66786F'),(-829,63,0,'667B6D'),(-801,42,0,'495F55'),
              (-799,42,0,'A3AA99'),(-796,49,0,'879487'),(-790,49,0,'B9B8A3'),
              (-787,46,0,'707F76'),(-786,41,0,'787F77'),(-760,52,0,'818F80'),
              (-753,57,0,'A0AC9F'),(-746,57,0,'B1B6A4'),(-743,53,0,'89988C'),
              (-742,39,0,'788581')])
    _lotus()
    _octagon([(-745,36,0,'6F7F74'),(-730,36,4,'6D8276'),(-703,35.7,15,'798D80'),
              (-686,35.5,11,'839587'),(-678,35.5,10,'9FA492'),(-671,35.4,9,'A9A99A'),
              (-644,35,8,'A7ACA3'),(-508,33,5,'A6ABA2'),(-402,31.5,3,'999E92'),
              (-381,31,0,'80877D'),(-372,31,0,'676A63'),(-367,31,0,'575853')])
    _octagon([(-373,32,0,'666F6A'),(-369,38,0,'979785'),(-362,38,0,'656D67'),
              (-359,36,0,'868D83'),(-351,49,0,'9FA294'),(-345,49,0,'757768'),
              (-342,45,0,'62665C'),(-339,54,0,'9AA194'),(-331,54,0,'A8AD9B'),
              (-328,50,0,'858B82')])


def _seat(x,y,z0,z1,w,d,tone):
    # A splayed dou with a vertical lip, dark socket and rubbed shoulder.
    steps = ((0,.61,umber),(.21,.61,tone),(.59,.92,soot),(.66,.92,ochre),
             (.72,1,tone),(1,1,elm))
    rings = [[(x+w*u*s*.5,y+d*v*s*.5,z0+f*(z1-z0)) for u,v in
              ((-.88,-1),(.88,-1),(1,-.88),(1,.88),(.88,1),(-.88,1),(-1,.88),(-1,-.88))]
             for f,s,c in steps]
    solid(rings,lambda i:value(steps[min(i//8,5)][2],1.1 if i%2 else 1),WOOD)


def _arm(x,y,z,r,w,h,tone,cross=False):
    # Shaped underside, level bearing face, with a dark line beside the
    # turquoise cheek. Rotate around Z to cut the matching transverse arms.
    def point(u,v,a):
        return (x-v,y+u,z+a) if cross else (x+u,y+v,z+a)
    rows = []
    for station,rise in ((-1,.71),(-.89,.36),(-.72,.13),(-.4,0),
                         (.4,0),(.72,.13),(.89,.36),(1,.71)):
        base = rise*h
        rows.append([point(station*r,b*w*.5,base+c*(h-base)) for b,c in
                     ((-.86,0),(.86,0),(1,.14),(1,.88),(.86,1),(-.86,1),(-1,.88),(-1,.14))])
    side = (umber,earth,tone,jade,elm,ochre,tone,earth)
    solid(rows,lambda i:side[i%8] if i<(len(rows)-1)*8 else red,PAINT)


def _joinery():
    _seat(0,0,-331,-291,86,83,earth)
    _arm(0,0,-295,92,32,32,jade)
    _arm(0,-9,-301,76,34,37,lapis,True)
    for x in (-70,0,70):
        _seat(x,0,-265,-242,44,46,red)
    for y in (-65,52):
        _seat(0,y,-265,-242,41,46,red)
    # Three rearward arms carry the second row forward over the void.
    for x in (-70,0,70):
        _arm(x,-9,-243,94,29,34,jade,True)
    _arm(0,0,-244,121,34,34,lapis)
    _arm(0,-72,-244,99,34,34,lapis)
    for x in (-75,0,75):
        for y in (-66,0):
            _seat(x,y,-212,-191,42,40,red)
    _arm(0,-75,-194,155,36,33,jade)
    _arm(0,0,-194,152,34,33,lapis)
    for x in (-124,0,124):
        _arm(x,-10,-187,99,30,27,lapis,True)
        for y,d in ((-91,38),(0,42)):
            _seat(x,y,-163,-119,48,d,earth)
    # Raised paired scrolls and a lozenge on the last outward arm.
    for s in (-1,1):
        path = [(x*s,-93,z) for x,z in
                ((17,-169),(31,-174),(40,-180),(57,-183),(70,-180),(77,-174),
                 (83,-170),(93,-169),(99,-172),(97,-176),(90,-177),(89,-174))]
        tube(path,[.39,1.16,1.58,1.58,1.67,1.6,1.56,1.41,1.4,1.24,.94,.26],copper,PAINT,5)
        tube([(x*s,-93,z) for x,z in ((42,-180),(53,-175),(55,-170),(51,-168),(47,-170))],
             [1.65,1.74,1.42,1.02,.23],turquoise,PAINT,5)
        tube([(x*s,-89,z) for x,z in ((18,-224),(38,-227),(56,-227),(67,-222),
                                      (65,-219),(60,-219))],
             [.32,1.22,1.52,1.49,1.12,.4],ochre,PAINT,5)
    for y,z,h in ((-93,-177,11),(-89,-226,8)):
        rings = [[(r*cos(j*pi*.5),y-off,z+.77*r*sin(j*pi*.5)) for j in range(4)]
                 for off,r in ((-1,h),(1,h),(2.7,h*.67),(3.3,h*.47))]
        solid(rings,lambda i:(ink,copper,ink,turquoise)[min(i//4,3)],PAINT)


def build():
    joint('WellBent',(0,0,0))
    _pier()
    _joinery()
