"""B3 platforms in centimetres relative to Palace::Third.

The octagonal shafts borrow the profile of the Fish Pond supports. The
vault, stair runs and bearing locations follow the game's collision boxes.
Stone joints are recessed into the platform, never raised across the walk.
"""
from math import cos, pi, sin
from random import Random
from pilgrim_shapes import joint, solid, colour, value

STONE, BRONZE, WOOD = 'Stone', 'Carving', 'Lacquer'
rock = tuple(map(colour, '828882 808584 767F7C 83857C 827F75 8A8A80 777E79'.split()))
mortar, patina, brass, heart, end, ash, silt = map(
    colour, '363E3C 517466 D0A567 603E30 824D34 A39F8D 535F4E'.split())


def _slab(x, y, z, w, d, h, col, mat=STONE, bevel=1.35, cut=3., lean=0.):
    """Chamfered prism. z is the walking surface at the centre."""
    a, b = w*.5, d*.5
    e = min(bevel, h*.32, a*.19, b*.19)
    c = min(cut, a*.45, b*.45)
    assert a>0 and b>0 and h>0
    def ring(level, inset):
        u,v = a-inset, b-inset
        pts = [(-u,-v),(u,-v),(u,v),(-u,v)] if not c else [
            (-u+c,-v),(u-c,-v),(u,-v+c),(u,v-c),
            (u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c)]
        return [(x+i,y+j,z+level+lean*j) for i,j in pts]
    rows = [ring(-h,e), ring(-h+e,0), ring(-e,0), ring(0,e)] if e else [
        ring(-h,0), ring(0,0)]
    n=len(rows[0])
    def shade(i):
        layer=i//n
        if i==(len(rows)-1)*n: return value(col,.39)
        if i>(len(rows)-1)*n: return col
        strength=(.57,.84,1.12)[layer] if e else .85
        return value(col,strength*(1.+.05*cos(x*.114+y*.02+i*1.17)))
    solid(rows,shade,mat)


def _bonds(rng, left, right, count, shift):
    # Stagger head joints on successive courses. Avoid narrow slivers at the ends.
    pitch=(right-left)/count
    cuts=[left]+[left+pitch*(i+shift+rng.uniform(-.078,.078))
                 for i in range(1,count)]+[right]
    for a,b in zip(cuts,cuts[1:]):
        yield (a+b)*.5,b-a


def _rim(rng,x,y,z,w):
    # Warm chamfer and a pair of square bronze keys break up the leading line.
    _slab(x,y,z+.41,w-5,4.7,.4 if z==0 else 1.25,value(brass,rng.uniform(.78,1.08)),
          BRONZE,.39,0)
    for side in (-1,1):
        u=x+side*(w*.5-8.5)
        _slab(u,y,z+.69,4.5,6.3,.67 if z==0 else 1.24,patina,BRONZE,.31,0)


def _landing(rng,x,lo,hi,w,z,nx,ny,east=False):
    # Leave the 890 cm joint against the high terrace clear of double faces.
    y=(lo+hi)*.5
    depth=hi-lo
    crown=z-23
    _slab(x,y,crown+1,w-16,depth-16,crown,mortar,STONE,0,0)
    _slab(x,y,z-3.1,w-5,depth-5,21,mortar,STONE,0,0)
    courses=4 if z==270 else 2
    rise=crown/courses
    for k in range(courses):
        top=(k+1)*rise-.52
        def tint():
            return value(rng.choice(rock),(.65+.17*k/courses)*rng.uniform(.86,1.06))
        for s in (-1,1):
            for u,width in _bonds(rng,x-w/2+5,x+w/2-5,nx,(-1)**k*.21):
                _slab(u,y+s*(depth/2-11),top,width-.92,15,rise-1.08,tint(),
                      STONE,rng.uniform(.8,2.1),rng.uniform(1.4,3.8))
            for v,width in _bonds(rng,lo+19,hi-19,ny-1,(-1)**k*.21):
                _slab(x+s*(w/2-11),v,top,15,width-.94,rise-1.08,tint(),
                      STONE,rng.uniform(.9,1.65),2)
    # A recessed fillet runs below the cantilevered coping.
    for s in (-1,1):
        _slab(x,y+s*(depth/2-7),crown-1,w-10,10,6,ash,STONE,.83,2)
        _slab(x+s*(w/2-7),y,crown-1,10,depth-25,6,ash,STONE,.86,2)
    # The final 150 cm tread of the east flight is flush with its dais.
    bounds=[lo+depth*j/ny for j in range(ny+1)]
    if east:
        bounds=[325,399,473,547,621,690,740,815,889.8]
    for row,(a,b) in enumerate(zip(bounds,bounds[1:])):
        for u,width in _bonds(rng,x-w/2,x+w/2,nx,.219*(-1)**row):
            finish=value(rng.choice(rock),rng.uniform(.85,1.115))
            _slab(u,(a+b)/2,z,width-.87,b-a-.83,23,finish,
                  STONE,rng.uniform(1.03,1.88),rng.uniform(1.9,5.1))
            if row==0 and x==0:
                _rim(rng,u,915,z,width)
    if east: _rim(rng,x,733,150,296)


def _shaft(x,y,head):
    # Octagonal stem, water-worn plinth, flared capital. Each arris is clipped.
    levels=[(.25,32,silt),(15,32,silt),(19,29,ash),(22,28,rock[3]),
            (26,31,rock[4]),(35,26,rock[0]),(44,19,rock[2]),(48,22,ash),
            (53,21,rock[4]),(55,18,rock[0]),(head-32,16.5,rock[3]),
            (head-29,19.5,rock[3]),(head-25,19.5,mortar),(head-23,18,rock[1]),
            (head-9,27,rock[4]),(head-6,29,ash),(head,29,rock[3])]
    rings=[]
    for z,r,_ in levels:
        angles=[(i+.5)*pi/4+t for i in range(8) for t in (-.046,.046)]
        rings.append([(x+r*cos(a),y+r*sin(a),z) for a in angles])
    solid(rings,lambda i:value(levels[i//16][2],1.08 if i%2==0 else .93),STONE)
    # Alternating narrow and broad leaves on the carved lower shoulder.
    for k in range(8):
        a=pi*k/4
        rows=[]
        for z,r,w,h in [(24,27,1.3,1.6),(29,28,8.8,3.8),(36,24,6.3,3.7),
                        (42,20,4.9,3.5),(45,19,1.,2.)]:
            rows.append([(x+(r+h*cos(t))*cos(a)-w*sin(t)*sin(a),
                          y+(r+h*cos(t))*sin(a)+w*sin(t)*cos(a),z)
                         for t in (j*pi/3 for j in range(6))])
        solid(rows,lambda i:value(ash,(.8,.68,.49,.53,.77,.95)[i%6]),STONE)


def _overlook(rng):
    # Two pairs of short stone piers under a raked timber flight. Keep the
    # centre of the approach open and stay within the width of the treads.
    slope=-200./490.
    def underside(y):
        return 470+slope*(y-400)-84
    for y in (488,774):
        t=underside(y)
        for side in (-1,1):
            x=135*side
            _shaft(x,y,t-54)
            _slab(x,y,t-36,58,57,19,heart,WOOD,2,4)
            _slab(x,y,t-21,48,108,17,end,WOOD,2,4)
            _slab(x,y,t-19,56,65,19,heart,WOOD,2.3,2)
        _slab(0,y,t+2,341,33,25,heart,WOOD,2,3,slope)
        _slab(0,y-16,t-5,309,4,4,brass,BRONZE,.53,.63,slope)
    for s in (-1,1):
        _slab(135*s,645,underside(645)+52,42,486,53,heart,WOOD,2.2,3,slope)
        _slab(155*s,645,underside(645)+13,4,478,5,end,WOOD,.92,1,slope)
    tread=490./6
    for i in range(6):
        top=270+200*(i+1)/6
        centre=890-(i+.5)*tread
        _slab(0,centre,top-4,337,tread-.3,65,mortar,STONE,1.52,2)
        for x,w in _bonds(rng,-172,172,3,(-1)**i*.14):
            _slab(x,centre,top,w-.86,tread-.73,36,rng.choice(rock),STONE,1.8,3.2)
            _rim(rng,x,centre+tread*.5-8,top,w)
            _slab(x,centre,top-35.96,w-1.3,tread-1.34,34,rock[2],STONE,1.5,2.52)


def _stairs(rng,centre,east):
    # Backing blocks under the two long runs, stepped cheeks visible at low tide.
    width=300 if east else 350
    tread=50 if east else 62
    base=150 if east else 0
    for k in range(3 if east else 8):
        top=240-k*30
        y=890-tread*(k+.5)
        if top>base+30:
            _slab(centre,y,top-22,width-21,tread-.34,top-23-base,mortar,STONE,0,0)
            for side in (-1,1):
                _slab(centre+side*(width*.5-10),y,top-26,16,tread-.78,
                      top-base-26,rock[(k+2)%7],STONE,1.27,2.)
        _slab(centre,y,top-4,width-4,tread-.22,25,mortar,STONE,0,0)
        for x,w in _bonds(rng,centre-width/2,centre+width/2,3,(-1)**k*.22):
            _slab(x,y,top,w-.84,tread-.75,29.85,rng.choice(rock),
                  STONE,rng.uniform(1.3,2.28),rng.uniform(1.65,4.6))
            _rim(rng,x,y-tread*.5+7.8,top,w)
    if not east:
        # Last collision tread is exactly level with the chamber floor.
        _rim(rng,centre,386,0,344)


def build():
    joint('TarnSteps',(0,0,0))
    rng=Random(31827)
    _landing(rng,0,890,1570,2980,270,21,8)
    for s in (-1,1):
        _landing(rng,1240*s,325,889.8,515,270 if s==1 else 150,4,7,s<0)
        _stairs(rng,680*s,False)
    _stairs(rng,-1240,True)
    _overlook(rng)
