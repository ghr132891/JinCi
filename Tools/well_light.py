"""A freestanding bronze lantern for the fictional lower water gallery.

Origin at the underside of the stone foot. The four paper panes surround
(0,0,65) in centimetres, with the principal face looking along UE -Y.
"""
from math import sin, cos, pi
from pilgrim_shapes import add, colour, joint, parts, solid, tube, value

slate, shadow, edge, damp, teal, oxide, brass, gold, dark, rust = map(colour,
    '746F61 393F3E B9AE92 58625B 32665D 558A73 AB7942 D4AB65 41342D 78583A'.split())
orange, amber, rice = map(colour, 'C24C14 FF8D27 FFF0C7'.split())
STONE, CAST, LIGHT = 'Stone','Bronze','Glow'


def _turn(i,x,y,z):
    return ((x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z))[i]


def _plinth(rows,material):
    # Square mouldings, with the chiselled flats of the clipped corners.
    rings = [[_turn(i,x,-r,z) for i in range(4) for x in (b-r,r-b)] for z,r,b,c in rows]
    def pigment(i):
        if i>=8*(len(rows)-1):
            return rows[-1][3]
        c = rows[i//8][3]
        return value(c,(1.15 if i%2 else .96)+.1*sin(i*4.734))
    solid(rings,pigment,material)


def _pane(i):
    # Warm light fades towards the edges of the opaque silk diffuser.
    xs = (-18,-14,-8,0,8,14,18)
    zs = (44,49,56,65,74,81,86)
    pts = [_turn(i,x,-17.6,z) for z in zs for x in xs]
    quads = []
    for row in range(len(zs)-1):
        for col in range(len(xs)-1):
            a = row*len(xs)+col
            quads.append((a,a+1,a+1+len(xs),a+len(xs)))
    def tint(x,y,z):
        u = x if i%2==0 else y
        warmth = max(0.,(1-(u/19)**2)*(1-((z-64)/23)**2))
        a,b,f = (orange,amber,warmth*2.5) if warmth<.4 else (amber,rice,(warmth-.4)/.6)
        return tuple(v+(w-v)*f for v,w in zip(a,b))
    add(pts,quads,lambda _:tint,LIGHT)


def _grille(i):
    def rail(points,r,c):
        tube([_turn(i,x,-18.28,z) for x,z in points],r,c,CAST,4)
    # One fine crest of water and a lozenge hung from the upper transom.
    for z in (51,79):
        rail([(-18,z),(18,z)],.91,rust)
    rail([(0,79),(0,74)],.85,brass)
    for s in (-1,1):
        rail([(s*17,73),(s*11,73),(s*11,85)],.92,brass)
        rail([(s*17,57),(s*11,57),(s*11,45)],.92,brass)
        rail([(0,74),(s*5.1,68),(0,62)],.85,brass)
    rail([(-17,60),(-12,60),(-6,57),(0,60),(6,57),(12,60),(17,60)],1.,dark)
    rail([(-11,55),(-6,53.7),(0,56),(6,53.7),(11,55)],.74,teal)


def _roof(i):
    # The ridges sweep past the concave roofline into a high curled tip.
    ridge = [(3,105),(7,100.4),(13,97),(19,95),(24,94.4),(28,95),
             (31.8,98.1),(32.3,101.7),(30.8,103.8),(29,102.8)]
    tube([_turn(i,r,-r,z) for r,z in ridge],
         [1.37,1.85,2.05,2.,1.93,2.,1.95,1.72,1.26,.37],
         lambda k: (gold,brass,teal,teal,rust,brass)[k%6],CAST,6)
    for q in (-.5,0,.5):
        dye = oxide if q==0 else (teal if i%2 else rust)
        tube([_turn(i,r*q,-r,z+lift*abs(q)**2) for r,z,lift in CAP],
             [.54,.6,.72,.85,.99,1.],dye,CAST,4)


def _weather():
    # Position-based mineral streaks across the mouldings. Keep all four
    # paper windows independent of the mottling on the metal and stone.
    dyes=parts['WellLamp'][4]
    def weathered(c,mat):
        def tint(x,y,z):
            mark=sin(.67*x+.41*y+.18*z)*cos(.39*y-.83*x+.11*z)
            pit=cos(.72*x+1.13*y+1.49*z)
            f=min(.8,max(0.,mark+.3*pit-.32)) if mat==CAST else 0.
            aged=tuple(a+(b-a)*f for a,b in zip(c,oxide))
            return value(aged,.94+.15*mark+.08*pit)
        return tint
    for i,(c,mat) in enumerate(dyes):
        if mat!=LIGHT:
            dyes[i]=(weathered(c,mat),mat)


# Horizontal reach, height at the middle of the eave, rise of the corner.
CAP = ((4,103.8,.3),(8,99.3,.72),(14,95.1,1.2),(21,92,2.),(26,90.5,3.1),(31,90.4,5.7))


def build():
    joint('WellLamp',(0,0,0))
    _plinth([(0,24,3,shadow),(1,25,3,damp),(5,25,3,edge),(6.4,23.9,3,slate),
             (7,22.1,3,shadow),(8.7,21.9,3,damp),(12,18.2,3,slate),(14,16.8,3,shadow),
             (16,16.8,3.5,damp),(17,15.1,3.7,slate),(27,15.1,3.7,shadow),
             (28,16.7,3.4,edge),(30,17.2,3.4,slate),(34.8,22.9,3,shadow),
             (36,23.3,3,slate),(38.5,23.3,3,edge),(40,22.4,3,slate)],STONE)
    _plinth([(39,19,3,dark),(41,22,3,brass),(42,22,3,teal),(44.3,21,3,gold),
             (45.4,20,3,rust),(46.5,18.2,2,brass)],CAST)
    _plinth([(83,18.4,2,rust),(84.4,21,3,gold),(85.4,21.7,3,teal),
             (87.3,22,3,brass),(88,21,3,teal)],CAST)
    for i in range(4):
        # Raised brass-edged collars above and below each corner upright.
        tube([_turn(i,17.6,-17.6,z) for z in (44,47,49,51,79,81,83,85)],
             [3.2,3.2,2.7,2.2,2.2,2.7,3.2,3.2],
             lambda n:(rust,gold,oxide,teal,rust,brass,gold,dark)[min(7,n//6)],CAST,6)
        _pane(i)
        _grille(i)
        _roof(i)
    # Build a single continuous folded shell. Its underside is visible
    # across the well, the roof itself from the high walkway.
    rows = [(17,86,.2),(31,87.4,5.7)]+list(reversed(CAP))
    hues = (dark,gold,brass,teal,oxide,teal,teal,brass)
    n = 8
    rings = [[_turn(i,r*q,-r,z+lift*q*q) for i in range(4)
              for q in (2*j/n-1 for j in range(n))] for r,z,lift in rows]
    solid(rings,lambda k:value(hues[min(7,k//(4*n))],.88+.15*cos(1.57*k)+.09*sin(k*3.7)),CAST)
    crown = [(102,6,teal),(104,7,brass),(105,7,gold),(106,4.5,dark),(107,3.2,teal),
             (109,4.8,brass),(111,5.1,gold),(114,4,brass),(117,1.78,oxide),(120,.63,gold)]
    solid([[(r*cos(k*pi/5),r*sin(k*pi/5),z) for k in range(10)] for z,r,c in crown],
          lambda k:crown[min(9,k//10)][2],CAST)
    _weather()
