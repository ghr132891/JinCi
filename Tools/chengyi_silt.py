"""澄漪 · A polished leading fall and a bed of heavier sediment, sculpt cm.

In the board's three-quarter view the brightest S turns twice before the
pool. It needs a broad, uninterrupted surface, unlike the fine broken wakes
behind it. The existing three pivot points and lamp envelope are retained.
"""
from math import sin, cos, pi, tau
from random import Random
from pilgrim_shapes import parts, joint, tube, solid, colour, value
from yijiang_silt import pool, trace, bead, liquid, spray
from regalia_silt import _current, _low, slate
from xuanbo_silt import hook, ease

blue = colour('27343F')
mist = colour('526571')


def fall(rows, phase):
    """Rotate a slightly flattened section through the turns. Reserve the
    blue channel for the polished flow. A raised lip meets each trailing film.
    """
    frames = list(trace(rows, 7))
    n = 26
    def point(i, a):
        p, r, u, v, d, s = frames[i]
        w = phase + .017*s + .37*sin(.042*s)
        flute = .048*cos(3*a-w) + .032*sin(.083*s+4*a) + .022*sin(6*a+w)\
                + .014*cos(.193*s+3*a+.86*sin(5*a-w))
        return p + (u*cos(a) + v*(.91*sin(a))) * (r*(1.+flute))
    def pigment(i):
        p, r, u, v, _, s = frames[min(i//n,len(frames)-1)]
        def coat(x,y,z):
            axis=(u*cos(.013*s+phase)+v*sin(.013*s+phase))
            facing=((x-p.x)*axis.x+(y-p.y)*axis.y+(z-p.z)*axis.z)/max(r,1.)
            return value(blue, .78+.21*sin(.033*s+.8*facing)+.1*cos(3*facing))
        return coat
    solid([[point(i,j*tau/n) for j in range(n)] for i in range(len(frames))],pigment,liquid)
    for j,(start,end) in enumerate(((.05,.33),(.21,.49),(.31,.65),(.54,.82),(.67,.97))):
        span = int((end-start)*len(frames))
        line, radii = [], []
        for k in range(span):
            i = int(start*len(frames))+k
            p,r,_,_,d,s = frames[i]
            a = phase+j*2.52+.015*s+.21*sin(.051*s)
            curve = sin(pi*k/(span-1))
            out = point(i,a)-p
            lift = .184 if j%2 else .124
            line.append(p+out*(.918+lift*curve))
            radii.append(max(.1,r*curve*(.039+.031*cos(.037*s)**2)))
            if k%8==4 and curve>.48 and r>6.:
                bead(p+out*1.135-d*1.7,(.44,.51,1.06),mist,4)
        tube(line,radii,slate if j%2 else mist,liquid,7)


def skirt():
    joint('YiSpate',(0,0,0))
    rng=Random(26145)
    pool(rng)
    # The far knee rolls inward. The near one turns towards the viewer
    # then thins to a shallow crescent just above the ink pool.
    fall([(19,43,267,14),(51,28,271,24),(78,-3,261,29),
          (84,-36,252,26),(101,-64,227,25),(125,-80,208,24),
          (138,-79,188,22),(149,-61,165,20),(162,-26,147,20),
          (169,17,131,19),(175,42,111,17),(180,40,90,15),
          (179,15,73,14),(172,-32,59,13),(167,-59,42,11),
          (166,-70,22,9),(178,-55,12,7),(188,-31,14,5),
          (191,-24,23,3),(189,-29,29,1.9),(187,-39,30,.45)],1.9)
    _current(rng,[(12,-31,252,19),(55,-18,261,22),(75,12,256,26),
          (92,52,245,28),(103,72,226,26),(111,81,199,24),
          (118,84,184,22),(124,64,161,20),(121,28,137,19),
          (139,-12,118,16),(147,-45,102,15),(152,-82,89,13),
          (144,-98,65,11),(140,-115,31,9),(151,-118,17,6),
          (161,-98,18,4),(165,-96,29,2),(160,-103,33,.43)],2)
    # A narrow strand peels off the outer curve before the bend under
    # the lamp and folds back into the leading stream.
    _current(rng,[(124,-72,214,8),(147,-85,194,7),(155,-67,169,6),
          (165,-41,154,5),(182,-28,145,3),(191,-23,130,2),
          (184,-14,121,1.1),(171,-10,117,.48)],1)
    _current(rng,[(79,42,220,15),(105,59,201,18),(132,79,168,15),
          (132,98,144,15),(140,94,119,13),(146,72,100,12),
          (150,82,73,10),(139,111,53,7),(129,104,38,3),(135,89,41,.41)],1)
    _current(rng,[(161,-38,150,6),(177,-17,144,5),(190,12,131,4),
          (193,30,117,3),(191,32,105,1.9),(185,26,96,.65)],0)
    # Leave dark spaces between the polished fall and the lateral hooks.
    # The rear bed catches warm silt, seen through those spaces.
    for path in (
        [(12,12,281,13),(49,17,279,20),(80,-11,270,16),(88,-39,259,10),
         (98,-52,235,6),(90,-49,223,1)],
        [(30,59,239,23),(62,90,210,33),(75,125,189,27),(87,141,155,19),
         (97,134,125,14),(106,117,99,10),(108,124,76,7),(114,153,62,4),(127,156,73,.5)],
        [(10,-48,253,19),(58,-77,226,28),(81,-105,193,26),(92,-99,171,23),
         (118,-84,142,18),(136,-97,119,16),(127,-125,101,14),(104,-142,76,12),
         (108,-141,52,9),(128,-121,42,7),(141,-111,51,3),(143,-121,59,.41)],
        [(18,23,255,26),(52,17,236,34),(71,-12,200,28),(84,7,167,26),
         (94,39,142,18),(126,55,117,14),(139,77,93,11),(128,99,84,6),(122,105,93,.47)],
        [(49,39,257,19),(81,51,230,17),(91,31,201,15),(103,6,185,14),
         (126,-22,150,12),(130,-55,128,8),(120,-81,113,4),(112,-91,122,.5)],
        [(43,-79,214,12),(82,-98,235,13),(95,-121,231,10),(106,-124,214,7),
         (115,-114,196,4),(112,-101,195,.5)]):
        _current(rng,path,1)
    spray([(124,101,175,3,15,18,25),(173,42,51,6,11,18,24),
           (144,-93,50,4,22,-10,28),(182,-58,92,4,11,-16,22)])


def build():
    skirt()
    _low(Random(26136))
    hook(Random(23026))
    for name in ('YiSpate','YiEddyL','YiEddyR'):
        points = parts[name][2]
        for i,(x,y,z) in enumerate(points):
            if name=='YiSpate':
                z-=24*ease((z-177.)/59.)*ease((abs(y)-49.)/39.)
                # Lip of the lamp recess, rolled under the entering stream.
                front=83.+max(0.,abs(y)-21.)**2*.014+4.*sin(.067*y-.023*z)
                front+=112.*ease((205.-z+.10*y)/66.)
                if x>front:
                    x=front+22.*(x-front)/(22.+x-front)
            elif name=='YiEddyR':
                t=ease((z-188.)/99.)
                x-=10.*t
                y-=17.*t
                # Round the hook and open the window over the fingers.
                z-=12.*ease((z-312.)/58.)
                y+=8.*ease((z-326.)/40.)*ease((y+205.)/28.)
            else:
                t=ease((z-99.)/151.)
                x-=39.*t
                y+=16.*t
                z-=42.*t
            radius=(x*x+y*y)**.5
            limit=195.+max(0.,z-144.)*.087
            if radius>limit:
                k=(limit+13.*(radius-limit)/(13.+radius-limit))/radius
                x,y=x*k,y*k
            if z<5.:
                z=5.-4.*(5.-z)/(9.-z)
            points[i]=(x,y,z)
