"""Three moving groups of silt for Yi Jiang. +Y appears on the viewer's left.

The high outer spear curls inward. Two distinct streams start behind the
knees and bend around the seal. The lower curls meet a shallow crescent pool.
Paths in sculpt cm, before the common .86 scale and the animation envelopes.
"""
from math import sin,cos,pi
from random import Random
from pilgrim_shapes import joint,parts,tube
from yijiang_silt import pool,spray,trace,bead,liquid
from regalia_silt import _current,_low,slate,pitch,coal,kelp


def tongue(rng,rows,phase):
    """A main spiral, narrow raised seams and short beads of suspended mud."""
    _current(rng,rows,2)
    frames=list(trace(rows,6))
    for j in range(3):
        rail=[]
        radii=[]
        for p,r,u,v,d,s in frames:
            t=s/frames[-1][-1]
            a=phase+j*2.09+s*.019+.56*sin(.038*s+phase)
            h=sin(pi*t)**.58
            offset=u*cos(a)+v*sin(a)
            seam=p+offset*r*(.62+h*(.29+.23*sin(s*.029+j)))
            rail.append(seam)
            radii.append(max(.092,r*h*(.11+.046*cos(.066*s))))
            if r>8 and rng.random()<.082:
                for k in range(3):
                    scale=.038*r*(1.2-.31*k)
                    center=seam+offset*(r*.139+k*.4)-d*(scale*k*2.9)
                    bead(center,(scale,.77*scale,scale*1.6),slate,4)
        tube(rail,radii,[coal,kelp,pitch][j],liquid,8)


def knees(rng):
    joint('YiSpate',(0,0,0))
    pool(rng)
    # Leave both knees and the curving gold hem visible. Instead of a cap
    # across the lap the near fall rolls into a wide S below the right knee.
    tongue(rng,[
        (8,-21,267,14),(47,-42,263,24),(86,-69,251,26),
        (117,-95,233,24),(138,-102,210,22),(139,-92,189,20),
        (132,-75,166,21),(140,-79,141,20),(149,-107,121,18),
        (143,-132,100,15),(122,-145,76,13),(114,-131,54,11),
        (135,-102,34,9),(164,-91,26,6),(175,-92,37,4),
        (170,-103,46,2),(162,-111,47,.4)],.42)
    tongue(rng,[
        (-14,35,267,21),(26,64,250,29),(64,92,236,28),
        (103,116,214,22),(128,111,184,22),(142,98,153,17),
        (146,115,131,16),(122,143,113,16),(95,158,87,14),
        (89,151,56,11),(106,130,27,8),(139,109,17,5),
        (155,113,26,2),(153,124,34,.48)],3.21)

    # A thin ribbon emerges above the fold, disappears into the near
    # cascade and returns under it. The low arc is behind the spring.
    _current(rng,[(22,4,242,13),(61,16,233,21),(87,31,208,20),
        (97,7,188,19),(94,-23,166,23),(84,-13,140,23),
        (78,18,119,17),(68,37,99,14),(55,36,81,4),(43,24,70,.45)],2)
    _current(rng,[(50,-57,226,13),(89,-66,229,19),(93,-47,208,20),
        (90,-13,202,16),(95,17,181,15),(98,42,158,16),
        (101,60,153,10),(111,65,163,5),(113,56,172,2),(104,46,174,.4)])
    _current(rng,[(6,58,253,18),(55,48,233,25),(90,71,212,21),
        (109,88,183,19),(112,104,159,13),(93,122,142,8),
        (69,114,131,6),(61,95,133,3),(63,86,147,.4)])
    _current(rng,[(9,-51,240,23),(29,-86,213,29),(65,-123,194,26),
        (78,-142,168,22),(85,-143,136,17),(108,-160,112,18),
        (126,-156,85,12),(119,-140,63,7),(98,-132,59,4),(81,-139,68,.48)])
    _current(rng,[(17,-38,241,15),(49,-63,256,17),(74,-59,271,11),
        (92,-42,267,8),(101,-33,250,6),(104,-43,241,4),
        (99,-54,247,2),(94,-53,255,.4)])
    _current(rng,[(35,59,242,14),(68,67,256,16),(89,53,254,13),
        (97,41,239,11),(98,40,215,10),(103,59,195,8),(121,71,183,5),
        (125,84,192,3),(122,86,207,.4)])
    _current(rng,[(87,87,223,9),(121,107,235,12),(137,121,233,9),
        (145,129,211,6),(141,124,195,4),(132,121,187,.45)])
    _current(rng,[(112,-101,223,11),(139,-106,240,8),(155,-119,237,6),
        (157,-125,219,4),(143,-126,207,2),(136,-116,214,.41)])
    _current(rng,[(87,114,178,16),(72,144,166,23),(70,159,138,18),
        (92,163,122,13),(114,157,126,10),(122,156,142,7),(119,143,156,3),
        (105,131,157,.5)])
    spray([(133,125,219,4,16,12,23),(132,-132,106,4,32,6,29),
           (96,145,108,5,12,34,37),(88,-95,241,3,28,-9,19),
           (111,68,192,3,12,-2,20),(126,-86,195,4,6,13,25)])


def hook(rng):
    joint('YiEddyR',(0,0,0))
    # The inward tip stays high behind the outer shoulder. Keep a window
    # between the hand and this crest even with the statue looking down.
    tongue(rng,[(-24,-41,207,21),(-48,-92,171,37),(-31,-141,175,31),
        (1,-172,198,26),(14,-193,228,24),(1,-204,264,20),
        (-14,-188,302,17),(-35,-183,328,15),(-49,-194,351,14),
        (-53,-199,370,12),(-49,-189,388,10),(-42,-166,392,7),
        (-34,-150,379,5),(-27,-151,363,3.7),(-26,-164,355,2),
        (-28,-174,357,.44)],2.12)
    _current(rng,[(9,-66,224,22),(24,-100,204,29),(51,-124,175,26),
        (58,-152,150,22),(47,-179,137,19),(21,-194,145,14),
        (0,-196,166,9),(-6,-180,180,4),(-1,-161,172,.4)],2)
    _current(rng,[(-3,-42,251,14),(-58,-54,247,32),(-94,-94,210,30),
        (-151,-91,182,27),(-166,-91,141,23),(-137,-121,106,19),
        (-104,-139,74,12),(-103,-155,53,8),(-125,-144,33,6),
        (-151,-119,44,4),(-156,-92,64,.5)])
    _current(rng,[(-13,-174,14,15),(38,-179,33,18),(65,-181,59,23),
        (76,-170,91,19),(61,-173,124,15),(47,-182,152,11),
        (55,-195,166,9),(77,-195,168,6),(89,-181,151,3),(81,-164,147,.42)])
    _current(rng,[(-4,-102,176,15),(-36,-135,197,16),(-38,-173,217,13),
        (-33,-181,248,11),(-34,-158,268,9),(-59,-141,299,5),
        (-67,-158,323,3),(-50,-175,327,.53)])
    _current(rng,[(33,-142,172,12),(21,-170,212,14),(27,-187,247,8),
        (17,-211,268,7),(-5,-203,294,4),(-6,-187,317,.5)])
    spray([(-37,-182,309,3,-11,-19,32),(8,-198,248,4,18,-13,38),
           (-67,-160,299,3,21,23,27),(61,-185,143,5,19,-14,39)])


def build():
    rng=Random(2302627)
    knees(rng)
    _low(Random(23127))
    hook(rng)
    for name in ('YiSpate','YiEddyL','YiEddyR'):
        vertices=parts[name][2]
        for i,(x,y,z) in enumerate(vertices):
            if name=='YiSpate':
                # Let the fingers sweep through both extremes of the gesture,
                # lowering the outside of each knee without flattening its tip.
                h=max(0.,min(1.,(z-182.)/62.))
                t=max(0.,min(1.,(abs(y)-51.)/42.))
                z-=13.*h*h*(3.-2.*h)*t*t*(3.-2.*t)
            if name=='YiEddyR':
                # Swing the high crest clear of the palm in three-quarter view.
                t=max(0.,min(1.,(z-190.)/92.))
                u=t*t*(3.-2.*t)
                x+=u*14.
                y-=u*9.
            if name=='YiEddyL':
                # The short receding flow flares to the outside then falls
                # away from the finger tips. Anchor the rear arc at floor level.
                t=max(0.,min(1.,(z-133.)/125.))
                x-=24.*t
                y+=10.*t
                z-=24.*t
            front=99.+max(0.,abs(y)-44.)**2*.016
            if x>front:
                x=front+12.*(x-front)/(12.+x-front)
            radius=(x*x+y*y)**.5
            limit=193.+max(0.,z-135.)*.104
            if radius>limit:
                k=(limit+14.*(radius-limit)/(14.+radius-limit))/radius
                x,y=x*k,y*k
            if z<5.:z=5.-4.*(5.-z)/(9.-z)
            vertices[i]=(x,y,z)
