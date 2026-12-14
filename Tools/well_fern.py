"""Rock ferns, moss pillows and a few rushes for the lower walls.

Centimetres in a single bay's wall frame. The pool is towards -Y.
The four walls have different damp joints and independent random streams.
"""
from math import sin, cos, pi, hypot
from random import Random
from pilgrim_shapes import add, tube, value, colour

MAT='Carving'
pine, moss, leaf, celadon, new, grass, tip, stem, earth = map(colour,
    '40513A 6D7946 648454 749876 9EAE68 819050 BBA567 7A8241 39453A'.split())

# Relative to the visible width inside the corners. Gaps between colonies
# admit reflections of the stone beneath the lanterns.
JOINTS=(
    ((-.88,.55),(-.61,.98),(-.34,.58),(.11,1.12),(.21,.44),(.64,.98),(.90,.60)),
    ((-.86,.60),(-.58,.97),(-.16,.54),(.16,1.07),(.75,.67)),
    ((-.82,.64),(-.52,1.19),(-.43,.58),(-.08,.76),(.35,.94),(.42,.53),(.82,1.05)),
    ((-.78,1.16),(-.63,.49),(-.28,.70),(.09,.57),(.44,1.18),(.83,.81)),
)


def _blade(p,a,b,r,dye):
    # A pointed folded blade. The raised midrib catches grazing light.
    # Its four triangles face the pool for either side of the rachis.
    dx,dz=b[0]-a[0],b[2]-a[2]
    length=hypot(dx,dz)
    u,v=-dz*r/length,dx*r/length
    x,y,z=(.60*m+.40*n for m,n in zip(a,b))
    verts=(a,(x+u,y,z+v),(x,y-r*.54,z),(x-u,y,z-v),b)
    faces=((0,3,2),(0,2,1),(2,3,4),(2,4,1))
    add([p(*q) for q in verts],faces,lambda k:value(dye,(.86,.68,1.14,.93)[k]),MAT)


def _tuft(p,x,y,z,scale,random):
    # A ragged scalloped edge, tapering to either end of the crack.
    for j in range(-3,4):
        t=j/3.
        dx=x+(j+random.uniform(-.3,.3))*11*scale
        f=scale*random.uniform(.7,1.22)*(1-.45*abs(t))
        dy=y+random.uniform(-1,2)
        dz=z+random.uniform(-2,2)
        pts=[p(dx+f*15*cos(k*pi/3),dy+f*9*sin(k*pi/3),dz+f*sin(k*2.6)) for k in range(6)]
        pts.extend((p(dx+f,dy-f,dz-7*f),p(dx-f*2,dy,dz+7*f)))
        dye=random.choice((moss,pine,leaf,grass))
        faces=[(k,(k+1)%6,7) for k in range(6)]+[((k+1)%6,k,6) for k in range(6)]
        add(pts,faces,lambda k:value(dye,.58 if k>=6 else 1.12),MAT)


def _fern(p,rng,x,wall,z,scale,ledge):
    _tuft(p,x,wall-(218 if ledge else 183),z,scale,rng)
    count=5 if scale>.85 else 4
    for j in range(count):
        side=(j/(count-1)-.5)*2
        size=scale*rng.uniform(.82,1.12)
        spread=(side*78+rng.uniform(-8,8))*size
        lift=rng.uniform(21,45)*size
        depth=rng.uniform(92,157)*size*(1.-.48*side*side)
        reach=rng.uniform(32,48)*min(size,1.06)
        phase=rng.uniform(0,6.28)
        # A short arch carries the first pinnae past the capstone. Below
        # the ledge the stem turns back towards the wall under gravity.
        def point(t):
            d=(190+38*min(1.,t*6)) if ledge else 180+13*min(1.,t*7)
            return (x+side*8+spread*t+size*7*sin(5*t+phase)*t,
                    wall-d-reach*sin(2.65*t),z+lift*sin(t*pi*1.06)-depth*t**1.85)
        pairs=8 if size>.71 else 6
        base=[point(k/9) for k in range(10)]
        tube([p(*q) for q in base],[size*(1.4-1.02*k/9) for k in range(10)],stem,MAT,3)
        bronze=rng.random()<.12
        c=rng.choice((leaf,celadon,leaf,new,grass))
        for k in range(pairs):
            for s in (-1,1):
                t=.18+.75*(k+.22*s)/pairs
                u,v,w=point(t)
                l=size*(14+12*sin(pi*t))*(1-.58*t*t)*rng.uniform(.82,1.15)
                dt=point(t+.06)
                end=(u+s*l+.49*(dt[0]-u),v-l*rng.uniform(.21,.52),
                     w+.65*(dt[2]-w)+l*(.55-t*.84))
                dye=tip if bronze and t>.59 else c
                _blade(p,(u,v,w),end,l*rng.uniform(.16,.25),
                       value(dye,(.72+.58*t)*rng.uniform(.85,1.19)))
        u,v,w=base[-1]
        _blade(p,base[-2],(u+side*7,v-3,w-8*size),size*3.8,tip if bronze else new)


def grow(p,quarter,extent,wall):
    rng=Random(12593+quarter*829)
    reach=extent-313
    for pos,scale in JOINTS[quarter]:
        x=reach*pos
        _fern(p,rng,x,wall,-536,scale,True)
        if scale>.85:
            _fern(p,rng,x+rng.uniform(-66,66),wall,rng.choice((-702,-752)),scale*.52,False)
        for i in range(2):
            _tuft(p,x+rng.uniform(-85,85),wall-183,rng.choice((-752,-802,-852)),
                  rng.uniform(.42,.97),rng)
    for pos in ((-.73,.22),(-.42,),(-.23,.53),(.32,.8))[quarter]:
        x=pos*reach
        _tuft(p,x,wall-185,-853,1.32,rng)
        for i in range(24):
            u=x+rng.uniform(-37,37)
            y=wall-rng.uniform(188,213)
            rise=rng.uniform(24,68)
            _blade(p,(u,y,-866),(u+rng.uniform(-30,30),y-rng.uniform(4,27),-866+rise),
                   rng.uniform(1.8,3.8),rng.choice((moss,leaf,tip,grass)))
