"""Yi Jiang 1.36. Black water braids below the knees and mixes with mud.

Sculpt coordinates are cm before the shared 0.86 scale. +Y is image left.
Three pivots are retained so the low curl and hook can recoil independently.
"""
from math import cos, pi, sin, tau
from random import Random
from pilgrim_shapes import joint, parts, tube
from yijiang_silt import pool, spray, trace, bead, liquid
from regalia_silt import _current, _low, slate, pitch, clay
from lotus_silt import tongue


def apron(rng):
    joint('YiSpate',(0,0,0))
    pool(rng)
    # A single S runs forward from the far knee, under the spring and
    # around the nearest petal. The last turn points back to the floor.
    plunge=[
        (19,43,267,14),(51,28,271,24),(78,-3,261,29),
        (84,-36,252,26),(101,-64,227,24),(122,-77,205,22),
        (134,-73,186,21),(136,-57,166,21),(149,-25,151,21),
        (162,9,139,20),(166,35,127,18),(171,42,108,15),
        (165,27,86,13),(159,41,62,12),(156,61,46,10),
        (166,78,30,9),(177,70,17,7),(187,54,14,5),
        (191,40,22,3),(191,38,32,1.6),(190,44,34,.39)]
    tongue(rng,plunge,2.38)
    # An arched secondary stream passes under the S on the other side
    # of the bright drop, leaving a narrow wedge of the dark skirt above.
    tongue(rng,[
        (12,-31,252,19),(55,-18,261,22),(75,12,256,26),
        (92,52,245,28),(103,72,226,26),(111,81,199,24),
        (118,84,184,22),(122,64,161,19),(120,28,137,18),
        (139,-12,118,17),(154,-43,101,15),(152,-70,71,14),
        (135,-92,46,11),(140,-115,31,9),(151,-118,17,6),
        (161,-98,18,4),(165,-96,29,2),(160,-103,33,.43)],.91)
    # Tilted lip across the top of the lap. The fine thread is caught
    # between the two large volumes, not a second contour for the lamp.
    _current(rng,[(18,13,278,10),(54,22,284,15),(76,17,281,14),
        (90,-10,275,10),(94,-36,269,9),(98,-54,257,6),
        (95,-59,241,4),(89,-54,233,.5)],1)
    _current(rng,[(40,-55,237,18),(73,-77,232,23),(97,-104,208,23),
        (102,-132,173,22),(93,-141,149,17),(119,-137,119,16),
        (138,-121,103,11),(146,-115,79,8),(128,-132,49,6),
        (120,-141,55,3),(123,-139,69,.35)],2)
    _current(rng,[(18,54,233,23),(53,95,221,28),(71,123,185,26),
        (85,143,151,22),(106,144,117,20),(116,133,99,16),
        (110,124,74,13),(108,148,50,9),(129,156,37,5),
        (141,139,39,3),(132,128,46,.54)],1)
    _current(rng,[(80,43,226,13),(104,62,239,12),(116,79,241,9),
        (127,86,222,7),(121,80,205,5),(113,67,203,2),(110,62,212,.4)],1)
    _current(rng,[(51,-65,232,12),(79,-90,240,12),(104,-103,235,11),
        (119,-112,214,7),(118,-104,198,5),(108,-99,190,1)],1)
    _current(rng,[(128,-75,198,11),(140,-70,171,10),(151,-42,147,10),
        (173,-9,138,8),(180,18,126,6),(178,24,112,4),(166,19,110,.35)])
    _current(rng,[(92,118,155,19),(76,152,145,20),(85,171,123,15),
        (105,165,107,10),(121,152,113,7),(122,147,131,4),(111,147,136,.5)])
    # Runnels of mud separate at the lower bends. Travel along the
    # transported cross section so they narrow into the current at both ends.
    path=list(trace(plunge,5))
    for i,(a,b,turn) in enumerate(((26,48,.38),(35,65,3.06),(54,81,1.19),(68,91,4.75))):
        line=[]
        widths=[]
        for j,(p,r,u,v,d,s) in enumerate(path[a:b]):
            t=j/(b-a-1)
            w=sin(t*pi)
            angle=turn+.012*s+.26*sin(tau*t)
            ray=u*cos(angle)+v*sin(angle)
            line.append(p+ray*(r*(.73+.34*w)))
            widths.append(.19+w*(r*.129))
            if j%4==2 and w>.42:
                drop=line[-1]+ray*(r*.19)-d*.9
                bead(drop,(.53,.61,1.32),clay if i%2 else slate,4)
        tube(line,widths,pitch if i<2 else clay,liquid,7)
    # Mud hangs behind the near fall. Cross the skirt below the bright
    # socket, then turn back under the lip before the base of the petals.
    bed=Random(3612)
    _current(bed,[(37,52,267,18),(68,47,243,26),(85,27,221,27),
        (84,-5,201,24),(94,-31,181,21),(108,-36,153,20),
        (125,-14,126,19),(123,14,111,15),(122,22,94,11),
        (108,41,79,5),(94,58,71,.32)],2)
    _current(bed,[(51,-22,258,14),(82,-20,241,19),(89,9,221,22),
        (94,38,200,22),(105,52,179,18),(120,50,155,14),
        (143,64,135,11),(154,84,111,9),(145,97,91,6),
        (140,93,83,3),(131,82,86,.46)])
    _current(bed,[(77,42,244,9),(93,57,238,12),(103,66,216,10),
        (109,55,203,8),(113,39,195,7),(117,23,178,6),
        (125,19,164,4),(135,23,155,.43)])
    _current(bed,[(68,-38,240,8),(94,-34,214,12),(99,-13,204,10),
        (106,11,199,9),(112,34,180,7),(113,37,168,5),
        (108,32,155,.56)])

    spray([(147,-64,187,4,9,-19,20),(119,97,158,4,17,15,31),
           (149,81,41,6,39,19,31),(145,-92,57,4,22,-10,26),
           (160,38,124,4,12,-5,21),(103,-78,199,4,14,-13,28)])


def ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)


def hook(rng):
    joint('YiEddyR',(0,0,0))
    # The inward tip stays high behind the outer shoulder. Keep a window
    # between the hand and this crest even with the statue looking down.
    tongue(rng,[(-28,-56,215,26),(-52,-99,158,36),(-47,-137,150,32),
        (-16,-171,173,27),(5,-193,208,25),(-2,-207,247,19),
        (-24,-204,276,16),(-42,-193,300,14),(-49,-184,326,12),
        (-52,-200,351,11),(-44,-214,369,10),(-32,-202,386,9),
        (-24,-177,388,7),(-23,-150,374,5),(-29,-148,355,3.7),
        (-35,-154,348,2.5),(-39,-158,346,1.25),(-40,-163,347,.41)],2.02)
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
    apron(Random(23136))
    _low(Random(26136))
    hook(Random(23026))
    for name in ('YiSpate','YiEddyL','YiEddyR'):
        vertices=parts[name][2]
        for i,(x,y,z) in enumerate(vertices):
            if name=='YiSpate':
                # The new braid comes forward below the spring. Above it,
                # let the lit socket and both sleeves keep their full sweep.
                z-=24.*ease((z-177.)/59.)*ease((abs(y)-49.)/39.)
                # Sweep around an oval recess with a diagonal, rolled lip.
                # Vary the depth across the braid to avoid a horizontal shelf.
                shoulder=sin(.076*y-.031*z)+.36*sin(.128*z+.089*y)
                front=86.+max(0.,abs(y)-22.)**2*.014+6.*shoulder
                front+=103.*ease((203.-z+.11*y)/65.)
                if x>front:
                    x=front+22.*(x-front)/(22.+x-front)
            elif name=='YiEddyR':
                t=ease((z-189.)/98.)
                x-=9.*t
                y-=14.*t
            else:
                # Splay the low arc, flatten the tip towards the surface.
                t=ease((z-102.)/149.)
                x-=32.*t
                y+=16.*t
                z-=35.*t
            radius=(x*x+y*y)**.5
            limit=195.+max(0.,z-144.)*.087
            if radius>limit:
                k=(limit+13.*(radius-limit)/(13.+radius-limit))/radius
                x,y=x*k,y*k
            if z<5.:z=5.-4.*(5.-z)/(9.-z)
            vertices[i]=(x,y,z)
