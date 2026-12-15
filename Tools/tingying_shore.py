"""Tingying · hand-set grey coping, water stains and small planting pockets.

Decorative facing in court cm. The walkable edge and four stairways belong
to the map. Keep all attachments buried in its existing retaining wall.
"""
from math import cos, sin, pi
from random import Random
import yuzhao_shore


def _frame(side):
    # Positive d points into the pool. Use a proper rotation at every wall.
    a,b = ((1,0),(0,1),(-1,0),(0,-1))[side]

    def point(u,d,z):
        return a*(3000-d)-b*u, b*(3000-d)+a*u, z
    return point


def _ashlar(g, point, rng, lo, hi, floor, roof, depth, course):
    """Bond with the original masonry. Only the cap has a full rolled edge."""
    draw = rng.uniform
    cap = course == 0
    width = hi-lo
    bevel = draw(2.1,4.6) if cap else draw(2.6,6.2)
    skew = draw(-1.24,1.24)
    crown = rng.choice(('A09F91','969682','B1AD99','9E9D8C','898E80'))
    face = rng.choice(('82867B','777A71','8A897F','777C79','939082'))
    ash = rng.choice(('72776C','696C62','666D67','818176','767770','777B6B'))
    damp = rng.choice(('50554A','4A524A','565C4A','53584D'))
    dark = rng.choice(('393F38','495143','434A45'))
    rim = rng.choice(('8F9382','A2977D','8D8A6B'))
    verts, faces, colours = [],[],[]

    def face_at(indices,tone):
        faces.append(indices)
        colours.append(tone)

    if cap:
        # A broken dark toe, a pale mineral line and a shallow chip in the lip.
        notch = draw(.12,.87)
        chip = draw(2.,7.) if rng.random()<.67 else 0.
        stations = (0.,notch-.09,notch,notch+.09,1.)
        sections = ((floor,-4,depth-4,3.),(floor+4,-5,depth-.4,.1),
                    (127,-6,depth+.5,0.),(131,-6,depth+.9,0.),
                    (roof-bevel,-7,depth,.4),(roof,-5,depth-bevel,bevel))
        tones = (dark,damp,rim,face,crown)
    else:
        stations = (0.,1.)
        sections = ((floor,-4,depth-bevel,bevel),(floor+bevel,-6,depth,.2),
                    (roof-bevel,-5,depth,.2),(roof,-4,depth-bevel,bevel))
        tones = (dark,ash,face if course<4 else ash)
    # Build the front in reverse station order, so the outside faces the pool.
    count = 2+len(stations)
    wash = [draw(-1.6,1.6) for _ in stations]
    for j,(z,back,d,inset) in enumerate(sections):
        first = len(verts)
        left = lo+inset
        right = hi-inset
        verts.extend([point(left,back,z),point(right,back,z)])
        for k,t in enumerate(stations):
            loss = chip if cap and k==2 else 0.
            recess = loss*(.91 if j==5 else .34 if j==4 else 0.)
            rise = .24*wash[k]+skew*(.5-t)
            if cap and j in (2,3):
                rise += wash[k]+.9*sin(t*9+lo)
            if cap and j==5:
                rise -= .47*loss
            verts.append(point(right-t*(right-left),d+.34*wash[k]-recess,z+rise))
        if j:
            for i in range(count):
                a = first+i
                b = first+(i+1)%count
                tone = tones[j-1] if 2<=i<count-1 else dark
                face_at((a-count,b-count,b,a),tone)
    # Join the chipped lip to both rear corners so a deep notch cannot
    # turn a top triangle upside down. The underside has no recess.
    for i in range(1,count-1):
        face_at((0,i+1,i),dark)
    roof_faces = ((0,1,4),(1,2,3),(1,3,4),(0,4,5),(0,5,6)) if cap else ((0,1,2),(0,2,3))
    for tri in roof_faces:
        face_at(tuple(first+n for n in tri),crown if cap else ash)
    g.add(verts,faces,colours.__getitem__,'Stone')


def _wall(g,side,sign):
    point = _frame(side)
    rng = Random(73021+side*1183+sign*17)
    levels = (151.,96.,27.,-56.,-142.,-248.,-358.,-466.,-579.,-708.)
    for j,(top,bottom) in enumerate(zip(levels,levels[1:])):
        a = 842.
        # Independent beds, staggered joints, and closed returns in the corners.
        while a<2952.:
            b = a+rng.uniform(134.,237.) if j<4 else a+rng.uniform(186.,319.)
            if b>2850.:
                b=2952.
            lo,hi = (a,b) if sign>0 else (-b,-a)
            depth = (43.7 if j==0 else 36.1 if j==1 else 32.8)+rng.uniform(-1.,2.3)
            _ashlar(g,point,rng,lo+1.04,hi-1.04,bottom+.75,top-.61,depth,j)
            a=b


# Station, width multiplier, lean, and seed heads. Leave isolated runs of
# open masonry, including the long window reflection either side of the gate.
_PATCHES = (
    (3,-2291,1.03, 1,3),(3,-2195,.43,-1,0),(3,-2057,.34,1,0),
    (3,-1758,.78,-1,2),(3,-1657,.51,1,0),(3,-1514,.29,-1,0),
    (3,1948,.76,-1,1),(3,2079,.39,1,0),
    (1,1922,.63,1,2),(1,-2412,.73,-1,0),
    (2,1393,.8,-1,1),(2,-2309,.64,1,2),
    (0,2111,.78,-1,2),(0,-1401,.71,1,1),(0,1959,.39,1,0),
)


def _fan(g,point,rng,u,d,z,h,lean):
    """Two-ranked blades. The inner leaves stand high, the older ones sag."""
    draw = rng.uniform
    base = draw(-.5,.55)
    for k in range(15):
        outer = k/14
        side = 1 if k%2 else -1
        angle = base+draw(-.32,.36)
        reach = side*(.08+.88*outer)*draw(.72,1.09)
        length = h*draw(.82,1.21)
        twist = draw(-.98,.86)
        fold = draw(.8,1.54)
        width = draw(1.36,2.34)
        dry = outer>.64 and rng.random()<.18
        ribs = (('534F2E','997537','C0A064') if dry else
                rng.choice((('283A20','69803A','9DA957'),('273C2B','4F743D','8FA551'),
                            ('37432A','5F772C','92A545'),('283F30','4C7243','749445'))))
        verts,faces,colors=[],[],[]
        for j,t in enumerate((0.,.24,.49,.73,.9,1.)):
            sweep = length*reach*(.11*t+.86*t*t)
            x = u+side*outer*6+sweep*cos(angle)+length*t*t*.17*lean
            y = d+outer*2+sweep*sin(angle)+length*outer*(.19+.15*lean)*t*t
            top = z+length*(1.33*t-.31*t*t-(.03+outer**2*.98)*t**3)
            a = angle+twist*t
            w = width*(.51+.66*sin(pi*t))*(1.-t**6)
            n = len(verts)
            if j<5:
                for edge in (-1,0,1):
                    verts.append(point(x-sin(a)*w*edge,y+cos(a)*w*edge,
                                       top+(fold*w*.51 if not edge else 0)))
            else:
                verts.append(point(x,y,top))
            if j:
                if j<5:
                    faces.extend(((n-3,n,n+1,n-2),(n-2,n+1,n+2,n-1)))
                else:
                    faces.extend(((n-3,n,n-2),(n-2,n,n-1)))
                colors.extend((ribs[0 if j==1 else 1],ribs[2 if j>=3 else 1]))
        g.add(verts,faces,colors.__getitem__,'Leaf')


def _pocket(g,side,u,size,lean,ears):
    point = _frame(side)
    rng = Random(7381+u+side*1791)
    draw = rng.uniform
    # Small roots emerge through the top lip. Irregular cushions continue
    # down the wall, interrupted by the mineral line and the bedding joints.
    for j in range(4):
        w = (46-j*8)*size
        x = u+lean*size*(18*j-22)
        g.ell(point(x,36.,144.4-1.9*j),(w,10,9) if side%2 else (10,w,9),
              rng.choice(('636947','515E39','6D7342','525C3A')),'Leaf',9,4)
    for x,h in ((0,1.),(28,.73),(-17,.56)):
        _fan(g,point,rng,u+lean*x*size,34.,138.,h*size*83.,lean)
    for i in range(ears):
        x = u+draw(-8.,8.)
        height = (118.-i*11)*size
        tilt = draw(-.21,.21)
        shift = draw(-.04,.14)
        stem = [point(x+height*tilt*t*t,33.+shift*height*t,137.+height*t)
                for t in (0.,.32,.63,.8,.82,.96,.98,1.)]
        g.tube(stem[:4],(1.,.85,.73,.6),'7F8647','Leaf',5)
        g.tube(stem[3:],(.71,2.,1.84,1.28,.37),rng.choice(('9B7137','A9814D','91623A')),'Wood',6)
    # Alternating, heart-shaped trailing leaves. The top of each spine is
    # inside the coping; roots never follow the transient water surface.
    for i in range(3):
        length = draw(69,179)*size
        sweep = lean*draw(-.29,.49)
        x = u+(34*i-27)*size*lean
        path=[]
        for j in range(10):
            t=j/9
            path.append((x+length*sweep*t+4*sin(t*7+i),32.+17*(1-(1-t)**5)+5*sin(4*t+i),
                         142.+41*t-length*t**1.54))
        g.tube([point(*p) for p in path],(.91,)*10,'48522D','Leaf',4)
        for j,(a,b,c) in enumerate(path[1:]):
            s = (-1)**j
            l = draw(9.,19.)*(.31+.69*size)
            w = .44*l
            g.add([point(a,b,c),point(a+s*.31*l,b+w*.62,c-.16*l+w*.66),
                   point(a+s*.52*l,b+w*.7,c-l*.55+w*.54),point(a+s*.57*l,b+l*.56,c-l),
                   point(a+s*.28*l,b+l*.55,c-l*.61-w*.48),point(a-s*.13*l,b+l*.44,c-l*.44),
                   point(a+s*.23*l,b+l*.48,c-l*.45)],
                  [(k,(k+1)%6,6) for k in range(6)],
                  lambda k: '788F42' if k<3 else '526438','Leaf')


def build(g):
    for side in range(4):
        for sign in (-1,1):
            _wall(g,side,sign)
    yuzhao_shore.build(g)
    for patch in _PATCHES:
        _pocket(g,*patch)
