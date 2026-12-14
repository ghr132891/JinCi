"""Fish Pond bridge substructure. Original game axes, units in centimetres.

The count and octagonal shafts follow the JinCi survey recorded in
Art/README.md. The spread of the timber arms, lotus relief and watermarks
are sculpted for the deeper playable bed, not a measured restoration.
"""
from math import cos, sin, pi

SPINE = (255, 743, 1160, 1800, 2280, 2740)
NORTH = (570, 1040, 1560, 2040, 2510)


def _loft(g, rings, colors, material):
    """Each section has positive winding when seen from the far end."""
    n = len(rings[0])
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            a = k*n + i
            b = k*n + (i+1) % n
            faces.append((a,b,b+n,a+n))
    last = (len(rings)-1)*n
    # Both cap fans start on the inner edge of each ridged petal.
    faces.extend((tuple(-i % n for i in range(n)), tuple(range(last,last+n))))
    assert len(colors) == len(rings)-1
    g.add([p for ring in rings for p in ring], faces,
          lambda i: colors[i//n] if i < last else colors[0 if i == last else -1], material)


def _stone(g,x,y,index):
    # Eight dressed faces. Dark grooves stay inset from the roll mouldings.
    def plinth(profile):
        rings = [[(x+r*cos((j+.5)*pi/4), y+r*sin((j+.5)*pi/4), z)
                  for j in range(8)] for z,r,_ in profile]
        _loft(g,rings,[c for _,_,c in profile[:-1]],'Stone')

    plinth([(-700,84,'556059'),(-681,84,'7D8276'),(-677,80,'969580'),
            (-677,74,'6D7768'),(-672,68,'485348'),(-668,68,'858874'),
            (-665,73,'AAA78D'),(-658,73,'797F6E'),(-654,70,'707C6E'),
            (-621,43,'999886'),(-617,43,'A29E89'),(-614,39,None)])

    # Each downturned leaf grows out of a facet of the octagonal bed.
    # The raised midrib catches grazing light above the stained lower roll.
    for j in range(8):
        a = j*pi/4
        ca,sa = cos(a),sin(a)
        petals = []
        for z,r,w,t in [(-657,66,2,3),(-651,63,12,6),(-639,55,18,9),
                        (-630,48,15,8),(-622,41,12,6),(-619,39,8,3)]:
            ring = []
            for along,across in [(-1,0),(.1,-1),(.48,-.83),(.63,-.41),
                                 (1,0),(.63,.41),(.48,.83),(.1,1)]:
                u,v = r+t*along,w*across
                ring.append((x+ca*u-sa*v, y+sa*u+ca*v, z))
            petals.append(ring)
        _loft(g,petals,['8D8974','A8A286','B4AE96','B9B49C','B3AD92'],'Stone')
        # Shorter leaves tuck behind the front row on the eight arrises.
        # The centre ridge projects slightly beyond each corner.
        ca,sa = cos(a+pi/8),sin(a+pi/8)
        petals = []
        for z,r,w in [(-651,67,2),(-643,61,9),(-632,51,9),(-624,45,4)]:
            ring = []
            for u,v in [(r+4,0),(r,w),(r-6,w*.5),(r-6,-w*.5),(r,-w)]:
                ring.append((x+ca*u-sa*v,y+sa*u+ca*v,z))
            petals.append(ring)
        _loft(g,petals,['85816B','A29F86','AAA58C'],'Stone')

    # Narrow chamfers leave eight legible, flat planes. The mineral stain
    # meanders continuously between faces but keeps a consistent pool level.
    dry = ('B4B3A3','AAA997','B3AEA0','ACAC9C','B0AF9F')[index % 5]
    levels = [(-616,37,0,'818876'),(-609,37,0,'7C8878'),
              (-582,36.7,8,'66796B'),(-568,36.5,9,'748671'),
              (-561,36.5,8,'8B9680'),(-553,36.5,6,'AFAD93'),
              (-548,36.5,5,'9CA28E'),(-517,36,5,dry),
              (-362,34,1,dry),(-345,33.7,0,'A5A392'),
              (-325,33.5,0,'959688'),(-319,34,0,None)]
    shaft = []
    for z,r,w,_ in levels:
        row = []
        for j in range(8):
            for edge in (-.036,.036):
                a = (j+.5)*pi/4+edge
                stain = .65*sin(3*a+.94*index)+.29*cos(2*a-.4*index)
                row.append((x+r*cos(a), y+r*sin(a), z+w*stain))
        shaft.append(row)
    _loft(g,shaft,[c for _,_,_,c in levels[:-1]],'Stone')
    plinth([(-321,35,'7C8172'),(-317,40,'A7A595'),(-310,40,'B5AF98'),
            (-297,52,'949383'),(-293,53,'868775'),(-290,49,'BDB5A0'),
            (-287,57,'ABA58D'),(-279,57,'9B9785'),(-276,53,None)])


def _bracket(g,x,y,north):
    # Positive local u follows the longitudinal stringer on either wing.
    def p(u,v,z):
        return (x-v,y+u,z) if north else (x+u,y+v,z)

    def block(u,v,profile,colors):
        rings = [[p(u+a*w*.5,v+b*d*.5,z) for a,b in
                  [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,w,d in profile]
        _loft(g,rings,colors,'Wood')

    # Broad splayed bearing block and the two crossed arms above it.
    block(0,0,[(-277,50,50),(-270,53,53),(-256,79,79),
               (-252,79,79),(-249,84,84),(-235,84,84)],
          ['573D31','874C34','683727','B56E45','83412C'])

    def gong(cross):
        reach,half = (71,17) if cross else (117,19)
        bottom,top = (-254,-218) if cross else (-241,-205)
        sections = []
        for q,rise in [(-1,27),(-.92,20),(-.78,11),(-.64,6),(-.46,0),
                       (.46,0),(.64,6),(.78,11),(.92,20),(1,27)]:
            station = q*reach
            section = []
            for t,z in [(-half,bottom+rise),(half,bottom+rise),
                        (half,top),(-half,top)]:
                section.append(p(-t,station,z) if cross else p(station,t,z))
            sections.append(section)
        _loft(g,sections,['9B5032','A25435','964832','92432F','84412E',
                          '92432F','964832','A25435','9B5032'],'Wood')
    gong(True)
    gong(False)
    # Secondary transverse blocks support a binding tie. A clear space is
    # left on both sides of each arm so the silhouettes read at bed height.
    for sign in (-1,1):
        v = 53*sign
        block(0,v,[(-219,27,26),(-212,29,27),(-206,42,34),(-197,42,34)],
              ['58352A','B86A40','88442F'])
        end = 95*sign
        block(end,0,[(-206,31,35),(-201,31,35),(-194,41,54),(-192,41,54),
                     (-189,46,60),(-181,46,60)],
              ['48302A','8D5437','4A655E','BC9158','733D2B'])
        # Hand-painted ochre borders and inset blue-green fields at the
        # two visible ends of the long arm. Each board is seated in wood.
        g.beam(p(42*sign,-19,-213),p(104*sign,-19,-213),2.4,7,'467168','Paint')
        g.beam(p(42*sign,19,-213),p(104*sign,19,-213),2.4,7,'467168','Paint')
    block(0,0,[(-207,43,41),(-201,46,43),(-196,52,52),(-182,52,52)],
          ['653423','A25C3E','7F422C'])
    block(0,0,[(-198,35,146),(-194,38,151),(-183,38,151),(-181,35,146)],
          ['613C2F','6D4838','8D593E'])


def build(g):
    """Rebuild only the 34 visible supports and the wood beneath the slab."""
    piers = [(s*d,y,False) for d in SPINE for s in (-1,1) for y in (-218,218)]
    piers.extend((x,y,True) for y in NORTH for x in (-212,212))
    assert len(set(piers)) == 34
    for i,(x,y,north) in enumerate(piers):
        _stone(g,x,y,i)
        _bracket(g,x,y,north)

    # The original bridge slab is 130 cm thick. Seat the stringers just
    # inside its underside, with transverse joists between the two rows.
    for s in (-1,1):
        g.box((0,s*218,-155.5),(6000,64,53),'694031','Wood',bevel=2)
        g.box((s*212,1625,-155.5),(64,2750,53),'694031','Wood',bevel=2)
        for z,h,c in [(-171,4,'AC6748'),(-144,6,'8F583B')]:
            g.box((0,s*250,z),(5998,3,h),c,'Wood')
            g.box((s*244,1625,z),(3,2748,h),c,'Wood')
    for d in SPINE:
        for s in (-1,1):
            g.box((s*d,0,-151),(45,374,42),'82513B','Wood')
    for y in NORTH:
        g.box((0,y,-151),(362,45,42),'82513B','Wood')
