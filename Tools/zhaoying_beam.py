"""One sanctuary bay, cm. The ornament faces +Y into the room.

Deep red timber and worn mineral colour recall the beams at Jinci.
The open lotus, split scrolls and their proportions are game designs.
"""
from math import cos, hypot, sin
from pilgrim_shapes import colour, joint, solid, value

WOOD, PAINT, GOLD = 'Lacquer', 'Skin', 'Bronze'
umber, grain, oxide, rust, shade, azurite, verdigris, pine, reed, straw, gilt = map(
    colour, '48281C 694132 893C25 9B5235 29231D 22454D 477C72 335D59 87A887 B08D54 B68748'.split())


def _flake(c, wear, phase):
    # An irregular band exposes the underlying warm ground at the edges.
    def pigment(x, y, z):
        vein = sin(x*.137+z*.29+phase)+.53*cos(.29*x-z*.103)
        scar = max(0., min(1., (.6*vein+.31*sin(z*.7-x*.41)-.27)*wear))
        fade = .90+.145*sin(.42*x+.58*z)+.104*cos(.083*x-.31*y)-.24*scar
        return value(tuple(a+(b-a)*scar for a, b in zip(c, grain)), fade)
    return pigment


def _timber():
    # A chamfered timber behind a flat recessed cheek. The two ledges
    # project beyond the paint so the thin highlights read from below.
    profile = [(-10,-24),(8,-24),(10,-22),(10,-20),(9,-19),
               (7,-19),(7,-16),(6,-15),(6,15),(7,16),(7,19),
               (11,19),(12,20),(12,22),(10,24),(-10,24),(-12,22),(-12,-22)]
    corners = [umber,grain,oxide,rust,shade,grain,straw,umber,shade,
               grain,umber,rust,oxide,rust,grain,umber,umber,grain]
    dye = [_flake(c,.35,i*.73) for i,c in enumerate(corners)]
    rings = [[(x,y,z) for y,z in profile] for x in (-170,-143,-107,-61,-23,17,54,102,141,170)]
    solid(rings,lambda i:dye[i%len(profile)] if i<(len(rings)-1)*len(profile) else grain,WOOD)

    # An indigo inner field between the muted green and ochre rules.
    face = [(4,-18.5),(7.4,-18.5),(8.4,-17.5),(8.4,-16.7),
            (8.4,-15),(7.9,-14.3),(7.9,-10),(7.9,-2),
            (7.9,5),(7.9,11),(7.9,14.3),(8.4,15),(8.4,16.7),
            (8.4,17.5),(7.4,18.5),(4,18.5)]
    tones = [shade,pine,straw,verdigris,shade]+[azurite]*5+[shade,verdigris,straw,pine,shade,oxide]
    colors = [_flake(c, 1.15 if c==azurite else 1.35,.39 if c==azurite else i*.71)
              for i,c in enumerate(tones)]
    stations = (-166,-141,-119,-113,-104,-89,-76,-60,-45,-39,-12,
                22,39,53,63,79,93,98,112,122,129,153,166)
    rings = [[(x,y,z) for y,z in face] for x in stations]
    solid(rings,lambda i:colors[i%len(face)] if i<(len(rings)-1)*len(face) else shade,PAINT)


def _tablet(outline,depth,colors):
    # Plane of the relief is XZ. Orient the sections toward -Y for both ends.
    area = sum(u*b-a*v for (u,v),(a,b) in zip(outline,outline[1:]+outline[:1]))
    if area<0:
        outline = outline[::-1]
    mid = .5*(min(x for x,z in outline)+max(x for x,z in outline))
    rings = [[(mid+(x-mid)*sx,y,z*sz) for x,z in outline] for y,sx,sz in depth]
    n = len(outline)
    def shade(i):
        if i>=n*(len(rings)-1):
            return _flake(colors[-1],.63,mid)
        return _flake(colors[i//n],.87,mid+.19*i)
    solid(rings,shade,PAINT)


def _stroke(path,side,base,crest,low=7.4,high=9.45,slot=PAINT):
    # The keel on the front of the stroke splits light and dark edges.
    # The bottom is sunk into the field all along the run of the brush.
    rings = []
    for i,(x,z,r) in enumerate(path):
        x0,z0,_ = path[max(0,i-1)]
        x1,z1,_ = path[min(i+1,len(path)-1)]
        dx,dz = (x1-x0)*side,z1-z0
        k = r/hypot(dx,dz)
        depth = low+(high-low)*(.61+.39*min(1.,r))
        rings.append([(side*x-k*dz*a,y,z+k*dx*a) for a,y in
                      ((-.72,low),(-1,depth-.45),(0,depth),(1,depth-.45),(.72,low))])
    colors = [_flake(c,.83,.79*i+side) for i,c in enumerate((base,base,crest,base,shade))]
    solid(rings,lambda i:colors[i%5],slot)


def _lotus():
    # A dark rim frames the upward opening bud. The two lowest leaves
    # taper away from it to leave slivers of the blue field showing.
    _tablet([(-36,0),(-24,-6),(-18,-12),(0,-14.6),(18,-12),(24,-6),
             (36,0),(24,6),(18,12),(0,14.6),(-18,12),(-24,6)],
            [(9.2,.88,.88),(9.,.92,.93),(8.5,1,1),(7.3,1,1)],
            (shade,straw,pine,oxide))
    for k in (-1,1):
        _stroke([(1,-8,.39),(7,-5,3.1),(12,1,3.6),(16,6,.34)],k,pine,reed,8.55,10.9)
        _stroke([(1,-8,.28),(9,-8,1.43),(17,-4,2.04),(24,0,.25)],k,verdigris,straw,8.6,10.8)
        _stroke([(2,5,.3),(5,8,1.13),(9,9,.21)],k,straw,gilt,8.68,10.6,GOLD)
    _stroke([(0,-9,.4),(0,-4,3.6),(0,2,4.6),(0,6,2.8),(0,11,.27)],
            1,straw,gilt,8.45,11.55,GOLD)


def _scroll(k):
    # A single vine turns back toward the blossom, with small leaves
    # arranged outside the turn. The field between the two sprays stays bare.
    _stroke([(29,0,.38),(35,-1,1.02),(39,-3,1.2),(48,-7,1.44),(53,-8.45,1.53),
             (58,-9,1.55),(64,-8.61,1.6),(70,-7,1.69),(78,-3,1.7),
             (81.6,.1,1.72),(82.5,3,1.69),(82,5.5,1.6),(80,8,1.43),
             (77.1,9.53,1.4),(74,10,1.3),(70.5,9.1,1.2),(68,7,1.14),
             (67.4,5,1.12),(68,3,1.18),(70,1.9,1.24),(72,2,1.38),(74,4,.45)],
            k,verdigris,reed)
    _stroke([(42,-4,.39),(47,1,1.84),(51,3.2,2.73),(54,4,3.28),(60,5,2.5),(65,8,.16)],
            k,pine,verdigris)
    _stroke([(34,1,.29),(39,5,1.2),(46,8,1.65),(51,10,.17)],
            k,verdigris,straw)
    _stroke([(54,-8,.4),(57,-4,1.),(62,-1,1.3),(64,2,.28)],
            k,straw,gilt,7.51,9.68,GOLD)
    _stroke([(69,-7,.48),(76,-8.6,1.4),(82,-9,1.6),(89,-8,1.33),(96,-4,1.21),
             (104,3,1.55),(111,5,2.0),(117,3,.28)],k,pine,reed)
    _stroke([(96,-4,.18),(101,-5,1.55),(107,-9,2.12),(115,-10,.24)],
            k,verdigris,straw)
    _stroke([(90,-7,.25),(90,-2,1.5),(94,5,2.51),(101,10,.34)],
            k,pine,verdigris)

    # Layered painted end pieces stop short of the end grain.
    _tablet([(k*x,z) for x,z in ((110,0),(119,-6),(122,-14),(165,-14),
                                (165,14),(122,14),(119,6))],
            [(9.35,.88,.82),(9.08,.92,.93),(8.6,1,1),(7.31,1,1)],
            (straw,verdigris,shade,pine))
    for s in (-1,1):
        _stroke([(116,0,.32),(124,4*s,1.15),(132,7*s,2.35),(139,6*s,1.72),
                 (144,2*s,.19)],k,verdigris,reed,8.8,11.1)
    _stroke([(122,0,.28),(130,0,2.51),(139,0,.52)],k,straw,gilt,8.8,11.43,GOLD)
    for x,w,col in ((146,1.2,oxide),(150,.84,straw),(156,2.4,oxide)):
        _stroke([(x,-13,w),(x,13,w)],k,col,col,8.8,10.3)


def build():
    joint('ZhaoyingBeam',(0,0,0))
    _timber()
    _lotus()
    for k in (-1,1):
        _scroll(k)
