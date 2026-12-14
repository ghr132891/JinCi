"""Lakeside column for the fictional listening cistern. Measurements in cm.

The octagonal stone shaft follows the Fish Pond bridge. Double lotus, stepped
water stains, lacquer palette and a folded splash motif are designed for B3.
The face looks towards -Y, the wall is at +55 and the roof begins at 1110.
"""
from math import cos, sin, pi, tau, hypot
from pilgrim_shapes import add, colour, joint, solid, tube, value

STONE, PAINT, FERN = 'Stone', 'Lacquer', 'Moss'
ash, dark, rust, red, tea, copper, teal, pine, jade, cream = map(
    colour, '827A68 352C28 69392D 923E30 AE6040 B58951 336563 24413E 639084 C9B783'.split())


def _shaft(rows, slot=STONE, shift=-4.8):
    # Chamfered arrises and a chipped rim break up the old water marks.
    rings=[]
    colors=[]
    for z,r,run,token in rows:
        colors.append(colour(token))
        row=[]
        for j in range(8):
            for k in (-1,1):
                a=(j+.5)*pi/4+k*.039
                dz=run*(.48*sin(3.2*a+.5)+.24*cos(5*a)+.16*k*sin(7*a+.2))
                radius=r+min(.65,run*.17)*sin(7*a+.13*z)
                row.append((radius*cos(a),shift+radius*sin(a),z+dz))
        rings.append(row)
    def dye(i):
        if i>=16*(len(rows)-1):
            return colors[-1] if i%2 else colors[0]
        return value(colors[i//16],(.95 if i%2 else 1.10)+.09*cos(.67*i+4.1*(i//16)))
    solid(rings,dye,slot)


def _petals(rows,offset):
    # Buried backs meet the base while the raised veins catch grazing light.
    for j in range(8):
        a=pi*.25*(j+offset)
        ca,sa=cos(a),sin(a)
        rings=[]
        for z,r,w,h in rows:
            ring=[]
            for d,l in ((-1.2,0),(.0,-1),(.68,-.73),(.53,-.29),
                        (1,0),(.53,.29),(.68,.73),(.0,1)):
                u,v=r+h*d,l*w
                ring.append((ca*u-sa*v,sa*u+ca*v-4.8,z))
            rings.append(ring)
        base=colour(('AFA68C','ACA792','ABA68F')[j%3])
        solid(rings,lambda i:value(base,(.43,.74,.91,1.13,1.03,.84,.7,.39)[i%8]),STONE)


def _lotus():
    _shaft(((0,62,0,'465047'),(8,63,1,'53594F'),(15,63,1,'837F6B'),
            (18,60,0,'524D44'),(20,54,0,'AAA485'),(25,60,1,'7B816D'),
            (28,57,0,'6E7161'),(60,39,0,'5C6058'),(64,39,0,'999989'),
            (66,44,0,'A8A790'),(72,44,0,'858D7D'),(75,41,0,'605E53'),
            (76,40,0,'777667')))
    _petals(((26,55,1.7,3),(32,53,12,5),(42,47,17.8,8),
             (53,40,15,9),(61,38,9,5),(64,37,3,3)),0)
    _shaft(((74,42,0,'666E61'),(88,43,3,'756D57'),(102,42.5,5,'697057'),
            (109,42.3,5,'5C6848'),(113,42.3,4,'8F957E'),(120,42.3,4,'8E8C78'),
            (139,42.0,3,'A09E8C'),(196,41.5,6,'969086'),(225,41.4,8,'767B62'),
            (236,41.2,5,'707964'),(242,41.2,5,'9E9F89'),(249,41,3,'9B9885'),
            (256,41,0,'686A59'),(259,44,0,'B5AF8F'),(265,44,0,'545249'),
            (267,40,0,'79776A'),(295,53,1,'877F68'),(299,57,0,'9A917B'),
            (303,57,0,'474736'),(305,52,0,'908068'),(308,58,0,'AFAF95'),
            (314,58,0,'787669'),(317,53,0,'676758'),(319,47,0,'615951')))
    _petals(((266,37,4,3),(273,39,12,5),(284,43,15.4,7),
             (293,47,12,8),(298,50,2,5)),.5)
    # Faint worn relief on the three exposed dressed faces. A split wave
    # and seed head are carved into the same stone as the bearing column.
    for j in (-1,0,1):
        a=pi*j/4
        def local(u,r,z):
            return (sin(a)*r+cos(a)*u,-cos(a)*r+sin(a)*u-4.8,z)
        for side in (-1,1):
            path=[local(x*side,38.6,z) for x,z in
                  ((.4,145),(7,154),(10,167),(9,179),(6,185),(4,181),(5.5,176))]
            tube(path,[.74,1.34,1.78,1.96,1.39,1.21,.58],colour('B4AF95'),STONE,4)
        solid([[local(u,r,z) for u,r in ((-w,37.5),(0,41.1),(w,37.5),(0,36.6))]
               for z,w in ((159,.6),(171,4.6),(185,2.7),(200,.46))],
              lambda i:value(ash,(1.55,1.9,.7,.8)[i%4]),STONE)


def _dou(x,y,z,w,d,h):
    course=((0,.6,dark),(.20,.6,rust),(.63,.91,tea),(.73,.91,pine),
            (.80,1,red),(1,1,dark))
    rings=[[(x+u*w*k*.5,y+v*d*k*.5,z+h*t) for u,v in
            ((-.88,-1),(.88,-1),(1,-.88),(1,.88),(.88,1),(-.88,1),(-1,.88),(-1,-.88))]
           for t,k,_ in course]
    solid(rings,lambda i:value(course[min(i//8,5)][2],1.10 if i%2 else 1.),PAINT)


def _arm(x,y,z,reach,width,h,tone,cross=False):
    def point(u,v,w):
        return (x-v,y+u,z+w) if cross else (x+u,y+v,z+w)
    rings=[]
    for station,rise in ((-1,.68),(-.88,.32),(-.68,.12),(-.41,0),
                          (.41,0),(.68,.12),(.88,.32),(1,.68)):
        rings.append([point(reach*station,width*.5*v,h*(rise+(1-rise)*w))
                      for v,w in ((-.85,0),(.85,0),(1,.21),(1,.87),
                                  (.85,1),(-.85,1),(-1,.87),(-1,.21))])
    side=(dark,rust,tone,copper,red,tea,tone,pine)
    solid(rings,lambda i:side[i%8] if i<56 else tea,PAINT)


def _bracket():
    # The upper beam seats intersect the existing wall rail at 513 cm.
    _dou(0,-5,421,105,95,39)
    _arm(0,-15,447,86,25,31,teal)
    _arm(0,-25,445,73,29,33,red,True)
    for x in (-69,69):
        _dou(x,-15,475,36,32,21)
        _arm(x,-23,496,74,26,30,teal,True)
    _dou(0,-78,474,42,35,24)
    _arm(0,-78,495,103,34,32,teal)
    _arm(0,-16,494,117,28,31,pine)
    for x in (-80,0,80):
        _dou(x,-77,525,36,32,21)
        _arm(x,-29,542,76,29,32,red,True)
    _arm(0,-78,572,110,35,18,pine)
    for s in (-1,1):
        # Small curling copper-yellow brushstroke on the painted fascia.
        path=[(s*x,-95.12,z) for x,z in
              ((8,517),(17,510),(29,505),(45,506),(56,512),(61,518),
               (54,521),(46,519),(45,515),(49,514))]
        tube(path,[.32,1.42,1.8,1.78,1.84,1.68,1.44,1.27,.83,.27],copper,PAINT,5)
    # Diamond-shaped painted inlay, projecting towards the water.
    rings=[[(r*cos(j*pi/2),y,512+.87*r*sin(j*pi/2)) for j in range(4)]
           for y,r in ((-94.,13),(-96.,13),(-97.,10),(-97.8,7),(-98.6,4))]
    solid(rings,lambda i:(pine,copper,pine,jade,cream)[min(i//4,4)],PAINT)


def _wood():
    _shaft(((317,44,0,'3E291D'),(321,48,0,'BB9050'),(324,48,0,'456257'),
            (334,48,0,'B58A4D'),(337,49,0,'643728'),(341,46,0,'652E23'),
            (356,45,2,'853C2B'),(392,44,3,'9D432A'),(408,44,0,'89412C'),
            (413,45,0,'384B44'),(419,46,0,'B5915D'),(421,46,0,'512C22'),
            (441,43,0,'662D22'),(484,40,0,'753022'),(575,40,0,'6D3327'),
            (601,41,0,'82412A'),(631,41,4,'903F29'),(758,40,8,'893D27'),
            (964,39,0,'773322'),(984,42,0,'33584F'),(998,44,0,'A28450'),
            (1002,46,0,'6F3528'),(1025,49,0,'4C3129'),(1110,49,0,'39261C')),
           PAINT,-2.0)
    _bracket()


def _pinna(a,b,width,tone):
    # Six vertices make a closed, pointed blade with a raised midrib.
    dx,dz=b[0]-a[0],b[2]-a[2]
    u=width/hypot(dx,dz)
    x,y,z=(.58*s+.42*t for s,t in zip(a,b))
    pts=(a,(x-dz*u,y,z+dx*u),(x,y-.51*width,z),
         (x+dz*u,y,z-dx*u),b,(x,y+.22*width,z))
    add(pts,((0,2,1),(0,3,2),(2,4,1),(2,3,4),
             (0,1,5),(0,5,3),(5,1,4),(5,4,3)),
        lambda i:value(tone,(.9,.64,1.2,1.04,.7,.55,.82,.68)[i]),FERN)


def _growth():
    moss,fern,green,olive,tip=map(colour,'55613D 66804E 80925D 827845 A1AA69'.split())
    # Lichen emerges from a horizontal seam above the high water mark.
    for i in range(13):
        x=20*sin(.93*i)
        y=-54.8-2.1*cos(2.6*i)
        z=304.4+2.6*sin(2.7*i)
        r=2.6+1.9*(1+sin(4.7*i))
        pts=[(x+r*cos(a*pi/3),y+r*.64*sin(a*pi/3),z) for a in range(6)]
        pts.extend(((x,y,z+r*.69),(x,y,z-r*.75)))
        add(pts,[(k,(k+1)%6,6) for k in range(6)]+[((k+1)%6,k,7) for k in range(6)],
            lambda k:value((moss,fern,olive)[i%3],1.16 if k<6 else .52),FERN)
    for j,(spread,hang,base) in enumerate(((-17.,31.,fern),(6.,51.,green),(21.,30.,olive))):
        def stem(t):
            return (spread*(.42+.53*t)+2.4*sin(4*t+j),
                    -54.-8.8*sin(t*2.29),305+7*sin(t*3.72)-hang*t*t)
        tube([stem(k/8) for k in range(9)],[.82-.55*k/8 for k in range(9)],moss,FERN,3)
        for k in range(7):
            for side in (-1,1):
                t=.23+.69*(k+side*.21)/7
                x,y,z=stem(t)
                size=(4.5+3.6*sin(pi*t))*(1.-.31*t)
                end=(x+side*size+spread*.041,y-.67,
                     z+size*(.84-t*1.61)+sin(2.*k+j))
                _pinna((x,y,z),end,size*.225,value(base,.8+.39*t))
        x,y,z=stem(1)
        _pinna(stem(.92),(x+.08*spread,y-1,z-4),1.44,tip)


def build():
    joint('TarnPier',(0,0,0))
    _lotus()
    _wood()
    _growth()
