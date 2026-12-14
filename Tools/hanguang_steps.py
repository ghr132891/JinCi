"""Listening pool, cm in the local frame of Palace::Third.

The short octagonal supports follow the Fish Pond proportions. The cut
stone drip edges, copper ties and joinery are inventions for the cistern.
"""
from math import cos, pi, sin
from random import Random

from pilgrim_shapes import colour, joint, solid, value
from tarn_steps import (STONE, BRONZE, WOOD, _landing, _stairs, _shaft, _rim,
                        _slab, _bonds, rock, mortar, ash, patina)

elm, lacquer, pine, teal, soot, iron, copper, gilt, chalk = map(colour,
    '4B2923 86412F 98603F 436763 282322 514536 966940 C99B59 A5A595'.split())


def _lamp(x, y, z):
    # A low, clipped stone pad wraps the 54 cm metal foot without
    # extending the lamp into the adjacent blue interaction ring.
    _slab(x,y,z+1.26,82,82,4.2,mortar,STONE,.61,11.)
    _slab(x,y,z+2.13,77,77,1.8,patina,BRONZE,.38,9.7)
    _slab(x,y,z+2.85,71,71,1.6,ash,STONE,.55,7.)
    for side in (-1,1):
        for a in (-19,0,19):
            _slab(x+a,y+side*33,z+3.16,13,2.9,1.8,iron,BRONZE,.34,0)
            _slab(x+side*33,y+a,z+3.16,2.9,13,1.8,iron,BRONZE,.34,0)


def _bank(sign):
    # Narrow sill and lower return. The original course behind is set
    # back 3.5 cm. Dark undercut visible only as the water recedes.
    x = 1240*sign
    z = 270 if sign>0 else 150
    edge = x-sign*257.5
    for j in range(7):
        y=325+(j+.5)*80.67
        c=rock[(j+3)%7]
        _slab(edge,y,z-12.6,7.2,79.8,7.8,value(c,.66),STONE,1.,1.52)
        _slab(edge-sign*1.65,y,z-16.1,7.9,79.6,6.4,ash,STONE,.92,2.)
        _slab(edge,y,z-22.2,9.8,79.6,6.3,mortar,STONE,.8,1.5)
        _slab(edge+sign*1.95,y,z-27.9,10,79.9,7.7,c,STONE,.86,1.7)
    # Oxidised metal cramps set across the joints of the top course,
    # at both ends and either side of the pagoda lantern.
    for y in (367,486,596,834):
        _slab(edge+sign*4,y,z+.68,14.5,10,1.9,iron,BRONZE,.48,1.)
        _slab(edge-sign*1.48,y,z+.17,3.46,9.8,17,patina,BRONZE,.55,.88)
        _slab(edge-sign*3.22,y,z-5,1.54,5.3,5.3,copper,BRONZE,.31,.79)
    # Cast corner stops on the inward face. A bevel catches the lamp.
    for y in (350,864):
        _slab(edge+sign*3,y,z-34,10,26,z-34.57,rock[1],STONE,1.38,2.)
        for top in (23,z-35):
            _slab(edge+sign*3,y,top,14,34,10,ash,STONE,1.17,2.)
    _lamp(1050*sign,538,z)
    _lamp(825*sign,1520,270)


def _lip(x,y,z,width,front):
    # Raised by less than one centimetre. The broad dark strip is set
    # INTO the riser, leaving a thin line of warm stone above it.
    _slab(x,y,z-4.25,width-5,4.1,6.8,value(mortar,.78),STONE,.81,1.)
    _slab(x,y+front*1.22,z-1.95,width-7,4.83,5.15,rock[5],STONE,1.,1.4)
    for side in (-1,1):
        u=x+side*(width*.5-18)
        _slab(u,y+front*1.56,z-1.21,16,4.76,11,patina,BRONZE,.74,1.2)
        _slab(u,y+front*3.65,z-3.44,6,2,6,gilt,BRONZE,.47,.91)
        _slab(u,y-front*9.,z+.59,16,20,1.4,copper,BRONZE,.3,2.7)
        _slab(u,y-front*11.,z+.82,9,10,1.48,iron,BRONZE,.23,1.79)


def _petals(x,y,head):
    # The outward fold follows the flare of the existing stone capital.
    # A slightly proud centre rib divides the two facets of each leaf.
    for i in range(8):
        a=i*pi/4
        rings=[]
        for dz,r,w,h in [(-23,16,1,.87),(-19,19,4,2.15),(-13,23,7.6,3.12),
                         (-10,25,6.1,2.74),(-8,26,1.2,1.49)]:
            rings.append([(x+(r+k*h)*cos(a)-m*w*sin(a),
                           y+(r+k*h)*sin(a)+m*w*cos(a),head+dz)
                          for k,m in ((1.23,0),(.63,.56),(.16,1),
                                      (-1,0),(.16,-1),(.63,-.56))])
        solid(rings,lambda q:value(chalk,(.97,.78,.51,.43,.63,.82)[q%6]),STONE)


def _frame(y,z,slope):
    # The underside has a broad cross beam, paired projecting brackets,
    # timber tenons and iron hoops. Keep the stone shaft bare at z=94.
    for s in (-1,1):
        x=135*s
        _shaft(x,y,z-54)
        _petals(x,y,z-54)
        _slab(x,y,z-50,60,60,5,soot,WOOD,.87,4)
        _slab(x,y,z-36,53,54,15,elm,WOOD,1.8,4)
        _slab(x,y,z-32,61,63,6,teal,WOOD,.97,3)
        _slab(x,y,z-22,49,106,11,lacquer,WOOD,1.7,4)
        _slab(x,y,z-17,60,64,8,elm,WOOD,1.25,3.)
        for k in (-1,1):
            _slab(x,y+42*k,z-22.1,51,8,12.45,iron,BRONZE,.86,2.)
            _slab(x,y+53*k,z-24.25,28,4,6,pine,WOOD,.85,1.)
            _slab(x,y+55*k,z-25.7,11,2,3.2,copper,BRONZE,.49,0)
        # Stepped splayed arm, deeply shaded below the lower moulding.
        rings=[]
        for h,span,d in [(-42,23,11),(-36,30,14),(-32,44,14),(-27,49,14),(-21,50,15)]:
            rings.append([(x-s*19+u*span,y+v*d,z+h+slope*v*d*.33)
                          for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
        solid(rings,lambda q:(elm,lacquer,teal,lacquer,pine)[q//4],WOOD)
    _slab(0,y,z+2,341,33,25,lacquer,WOOD,2,3,slope)
    _slab(0,y,z-14,331,38,7,elm,WOOD,1.,2.,slope)
    _slab(0,y,z-16,324,39,3,teal,WOOD,.54,.76,slope)
    for face in (-1,1):
        _slab(0,y+16*face,z-5,310,4.2,3,copper,BRONZE,.46,.59,slope)
    for x in (-145,-85,85,145):
        _slab(x,y,z+3,12,38,25,iron,BRONZE,.89,1.,slope)
        for face in (-1,1):
            _slab(x,y+19*face,z-6,6,2.35,6,gilt,BRONZE,.41,.85,slope)


def _overlook(rng):
    slope=-200./490.
    for y in (488,774):
        _frame(y,386+slope*(y-400),slope)
    for s in (-1,1):
        _slab(135*s,645,338,42,486,53,elm,WOOD,2.2,3,slope)
        for h,w,c in ((294,6,lacquer),(301,4,teal),(315,8,pine)):
            _slab(155*s,645,h,5,478,w,c,WOOD,.85,1,slope)
    tread=490./6
    for i in range(6):
        top=270+200*(i+1)/6
        centre=890-(i+.5)*tread
        _slab(0,centre,top-4,337,tread-.3,65,mortar,STONE,1.52,2)
        for x,w in _bonds(rng,-172,172,3,(-1)**i*.14):
            _slab(x,centre,top,w-.86,tread-.73,36,rng.choice(rock),STONE,1.8,3.2)
            _rim(rng,x,centre+tread*.5-8,top,w)
            _slab(x,centre,top-35.96,w-1.3,tread-1.34,34,rock[2],STONE,1.5,2.52)
        _lip(0,centre+tread*.5,top,344,1)


def build():
    joint('HanguangSteps',(0,0,0))
    rng=Random(31827)
    # Reuse the walked surfaces including their original staggered coursing.
    _landing(rng,0,890,1570,2980,270,21,8)
    for s in (-1,1):
        _landing(rng,1240*s,325,889.8,515,270 if s==1 else 150,4,7,s<0)
        _stairs(rng,680*s,False)
        for k in range(8):
            _lip(680*s,890-62*(k+1),240-k*30,350,-1)
        _bank(s)
    _stairs(rng,-1240,True)
    for k in range(3):
        _lip(-1240,890-50*(k+1),240-k*30,300,-1)
    _overlook(rng)
