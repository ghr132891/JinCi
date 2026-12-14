"""Langying, raised gallery. The column axis sits at (0,0) and the floor at z=0.

The Fish Pond bridge bases suggest a lotus motif. Its carving, worn corners
and bronze strap are details for this fictional hall.
Keep the Lingguang shaft, bracket arms and roof on their old bearing points.
Units are cm. The edge facing the well is -Y.
"""
from math import cos, sin, tau

import lingguang_bent as bent
from pilgrim_shapes import colour, joint, solid, value

STONE, METAL = 'Stone', 'Bronze'
wet, lichen, shadow, ash, sand, chalk, seam, oxide, brass, rubbed = map(
    colour, '414745 626D5C 5E625C 999889 AEA997 C4BDA8 31261D 444E40 8B6341 C49258'.split())


def _bed():
    # Each edge has two small bevels. Recess one of the corners further
    # where a flake has broken away across the upper lip of the stone.
    corners = ((-47.1,-47.1),(-42.,-49.42),(-18.,-49.91),
               (8.,-50.),(31.,-49.79),(43.,-49.53))
    levels = ((0,.946,wet),(1.65,.983,shadow),(3.4,1.,lichen),
              (6.3,1.,ash),(12.2,1.,sand),(14.2,.983,chalk),
              (15.6,.944,shadow),(17.,.938,ash))
    rings = []
    for level,(z,scale,_) in enumerate(levels):
        row = []
        for side in range(4):
            for j,(x,y) in enumerate(corners):
                x,y = ((x,y),(-y,x),(-x,-y),(y,-x))[side]
                k = side*6+j
                dz = 0.
                if level == 3:
                    dz = 1.7*sin(k*2.1)+.63*cos(k*3.41)
                cut = {5:.24,6:1.,7:.16,17:.19,18:.54}.get(k,0.)
                loss = cut*(0,0,0,.52,3.2,4.2,3.6,2.8)[level]
                row.append((x*scale-loss*(1 if x>0 else -1),
                            y*scale-loss*(1 if y>0 else -1),z+dz))
        rings.append(row)

    def dye(i):
        layer,edge = divmod(i,24)
        if layer == len(levels)-1:
            return ash if edge else wet
        tint = levels[layer][2]
        if edge in (5,6) and layer in (4,5):
            tint = shadow if edge==5 else ash
        return value(tint,.95+.098*cos(edge*2.6)+.06*sin(layer+.61*edge))
    solid(rings,dye,STONE)


def _drum():
    # A fillet separates the square bearing stone and the turned drum.
    # Dark reveals on either side of the carved field keep the ledges legible.
    bent._turn(((16.5,43.,wet),(17.9,45.,shadow),(18.8,47.2,sand),
                (20.,48.,chalk),(21.3,48.,ash),(22.3,47.,shadow),
                (23.7,43.,wet),(24.8,43.,sand),(26.,44.,ash),
                (29.,42.,shadow),(35.,38.,shadow),(40.,35.,wet),
                (41.,35.,ash),(42.6,39.4,sand),(44.,40.,chalk),
                (45.3,39.4,ash),(46.2,36.,shadow),(48.,35.,sand),
                (50.6,33.5,ash)),STONE,32)


def _lotus():
    # Each leaf curls over a central ridge, then folds back into the drum.
    # Recesses between lobes have an actual concave cross section.
    levels = ((25.,42.,1.6,2.),(27.4,42.1,6.5,4.7),
              (30.4,40.5,9.1,6.9),(34.,38.7,9.7,6.3),
              (37.8,36.,7.3,4.7),(40.8,34.1,2.,2.7))
    # Half rings follow the changing crest radius. The front vein is
    # narrow at the base and falls back into the carved stone above.
    full=[]
    for i,(b,c) in enumerate(zip(levels,levels[1:])):
        a=levels[max(0,i-1)]
        d=levels[min(len(levels)-1,i+2)]
        full.extend([b,tuple((9*v+9*w-u-t)/16 for u,v,w,t in zip(a,b,c,d))])
    levels=full+[levels[-1]]
    section = ((-.86,0),(-.35,-1),(.49,-.92),(.81,-.62),(.57,-.29),
               (1,0),(.57,.29),(.81,.62),(.49,.92),(-.35,1))
    tones = (wet,shadow,sand,ash,chalk,sand,ash,ash,shadow,wet)
    for j in range(12):
        angle = j*tau/12
        ca,sa = cos(angle),sin(angle)
        rings = []
        for z,r,w,h in levels:
            ring = []
            for k,(d,l) in enumerate(section):
                wear = .61 if j in (2,8) and k==3 else 1.
                u = r+h*d*wear
                v = w*l+.55*sin(.3*z+j)
                ring.append((ca*u-sa*v,sa*u+ca*v,z))
            rings.append(ring)
        def dye(i):
            layer,k = divmod(i,10)
            return value(tones[k],(.61,.94,1.06,1.,.84,.69)[layer//2]*(.98+.11*cos(j*4.3)))
        solid(rings,dye,STONE)


def _strap():
    # A dark joint and a turned bronze lip meet the 29 cm shaft at z=49.
    bent._turn(((50.,31.,seam),(51.,32.6,oxide),(52.,33.,brass),
                (53.1,33.,rubbed),(54.,31.6,oxide),(55.2,30.5,seam)),METAL)
    # Two leaves of the clasp fill the space between the old hoops. Keep
    # the joint on the open side, clear of the stone sill and timber rails.
    def local(x,r,z):
        a=x/32.+.27
        return r*sin(a),-r*cos(a),z
    for side in (-1,1):
        rings = []
        for z,half,r in ((62.2,4.3,32.),(63.,5.6,32.5),(67.,4.7,32.2),
                         (71.,4.7,32.2),(75.,5.6,32.5),(76.,4.3,32.)):
            ring = [local(side*(.39+x*half),depth,z) for x,depth in
                    ((0,30.45),(0,r-.56),(.12,r),(1.,r-.28),(1.,30.45))]
            rings.append(ring if side>0 else ring[::-1])
        solid(rings,lambda i:(oxide,rubbed,brass,oxide,seam)[i%5 if side>0 else (3-i)%5],METAL)
        for z in (65.7,72.3):
            rings = [[local(side*3.+w*cos(k*tau/6),r,z+w*sin(k*tau/6)) for k in range(6)]
                     for r,w in ((31.75,1.06),(32.85,1.19),(33.46,.77))]
            solid(rings,lambda i:(oxide,brass,rubbed)[i//6],METAL)


def build():
    joint('LangyingBent',(0,0,0))
    _bed()
    _drum()
    _lotus()
    _strap()
    bent._post()
    bent._brackets()
    bent._roof()
