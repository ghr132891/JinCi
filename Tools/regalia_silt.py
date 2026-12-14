"""Eddies of the enthroned Yi Jiang, following the three currents of the rig.

The two principal falls exchange sides just below the belt, part around the
lotus lamp and rejoin the foaming shoreline. Coordinates in sculpt centimetres,
+X pointing out of the hall and +Y to the viewer's left. Bronze flotsam is
deliberately scarce so it cannot be mistaken for the luminous spring.
"""
from math import sin, cos, pi, tau
from random import Random
from pilgrim_shapes import colour, value, solid, tube, joint, parts
from yijiang_silt import trace, blend, pool, bead, mote, spray, liquid

pitch, coal, kelp, clay, slate, foam = map(colour,
    '0B1016 131B22 202B2E 2C2624 2D3B42 526370'.split())


def _current(rng, rows, grade=1):
    """Advect a creased, flattened section along a transported frame.

    The wider tongues stretch on the outsides of curves. On the insides,
    the clay buckles into asymmetric transverse ripples. A second narrower
    flow peels away from selected edges and gets pulled under again.
    """
    steps, n = [(3,10),(4,15),(5,22)][grade]
    frames=list(trace(rows,steps))
    phase=rng.random()*tau
    sign=rng.choice((-1.,1.))
    length=frames[-1][-1]
    body=rng.choice([coal,kelp,pitch,coal])
    dust=rng.choice([clay,slate,kelp])
    arc=[]
    for i,(p,r,x,y,d,s) in enumerate(frames):
        # Project bend onto local section. Suppress distortion near the tips.
        k=min(1.,r/12.)
        turn=frames[min(i+1,len(frames)-1)][4]-frames[max(i-1,0)][4]
        phi=phase+sign*(.012*s+.55*sin(.034*s+phase))
        u=x*cos(phi)+y*sin(phi)
        v=y*cos(phi)-x*sin(phi)
        width=1.+k*(.083+.091*cos(.051*s+phase))
        depth=1.-k*(.232+.089*sin(.039*s))
        arc.append((p,r,s,u,v,width,depth,k,turn.dot(u),turn.dot(v)))

    def skin(i,a):
        p,r,s,u,v,w,h,k,du,dv=arc[i]
        c,b=cos(a),sin(a)
        bend=max(-.6,min(.6,c*du+b*dv))
        lip=cos(a*3+sin(.052*s)+phase)
        rim=cos(a*5+.071*s-1.26*sin(a*3-.018*s))
        grain=sin(.285*s+sin(.073*s)*1.5+2*a+phase)
        # Compress ridges close to a turn to avoid inverting the section.
        radius=r*(1.+k*(.089*lip+.045*rim+.05*grain
                 +.034*sin(2*a+.124*s)-.43*max(0.,bend)))
        return p+u*(radius*w*c)+v*(radius*h*b)

    def wet(x,y,z):
        drift=.024*z+.017*x+.034*y+phase
        band=.37+.19*sin(drift)+.149*cos(.043*z+sin(.06*x+.023*y))
        strata=.89+.18*sin(.161*z+sin(.1*x)+cos(.05*y))
        return value(blend(body,dust,band),strata)
    solid([[skin(i,tau*j/n) for j in range(n)] for i in range(len(arc))],
          lambda _:wet,liquid)
    if not grade:return

    # Rills can merge seamlessly with the host. Use attached narrow ridges
    # and a separate current with a short opening under its arched centre.
    for j in range(grade*2+1):
        start=rng.randint(0,len(arc)//3)
        span=rng.randint(len(arc)//3,2*len(arc)//3)
        theta=phase+2.4*j
        points=[]
        widths=[]
        loose=(j==0 or (j==1 and grade==2))
        rise=rng.uniform(.47,.73) if loose else .052
        size=rng.uniform(.132,.232) if loose else rng.uniform(.048,.096)
        for k in range(span):
            i=start+k
            p,r,s=arc[i][:3]
            h=max(0.,sin(pi*k/(span-1)))
            a=theta+(.79 if loose else .37)*sin(.023*s+phase)+.29*sign*s/length
            q=skin(i,a)
            points.append(p+(q-p)*((.78+rise*h) if loose else (.87+.15*h)))
            widths.append(max(.128,r*size*h**.65))
        tube(points,widths,rng.choice((pitch,coal,slate,dust)),liquid,7 if loose else 6)

    # Short folds and scattered beads concentrate along the bends. These
    # are compressed half-crescents, with an open smooth side to the fold.
    for j in range(grade):
        begin=round(len(arc)*(.28+.33*j))
        theta=phase+j*3.2
        for k in range(3):
            i=begin+k*2
            p,r,s=arc[i][:3]
            if r<7.:continue
            ridge=[]
            for m in range(10):
                h=sin(pi*m/9.)
                q=skin(i,theta+(m-4.5)*.24)
                ridge.append(p+(q-p)*(.86+.157*h)+frames[i][4]*(.154*r*h))
            tube(ridge,[max(.13,.083*r*sin(pi*m/9)) for m in range(10)],
                 dust if k!=1 else coal,liquid,5)

    for j in range(grade*4):
        i=rng.randrange(2,len(arc)-3)
        p,r,s=arc[i][:3]
        a=rng.random()*tau
        if r<5:continue
        scale=rng.uniform(.035,.082)*r
        q=skin(i,a)
        col=rng.choice((slate,dust,clay,coal))
        bead(q,(scale*1.3,scale,scale*1.37),col,4)
        for t in (1,2):
            v=scale*(1.-.245*t)
            pos=skin(i,a+.194*t)+frames[i][4]*(.96*t*scale)
            bead(pos,(v,v,v*1.22),foam if (j+t)%7==0 else col,3)
        if j==2:mote(q+frames[i][4]*scale*1.5,scale*.84,rng,True)


def _falls(rng):
    joint('YiSpate',(0,0,0))
    pool(rng)
    # The near fall bends over the left knee before sweeping across the
    # front of the apron. Its crest makes a broad S with one narrow rim.
    _current(rng,[
        (-7,-41,273,18),(32,-52,284,31),(68,-23,286,29),
        (83,24,284,28),(92,57,266,25),(108,63,233,26),
        (125,83,203,21),(147,118,177,19),(143,126,146,18),
        (126,151,114,18),(105,168,84,16),(91,163,51,13),
        (102,156,29,11),(126,142,13,5),(143,122,9,.5)],2)
    _current(rng,[
        (-6,39,252,20),(33,38,278,31),(66,22,295,23),
        (79,-17,281,23),(82,-62,254,29),(107,-102,237,27),
        (133,-117,206,23),(148,-104,175,22),(160,-91,138,19),
        (148,-118,104,17),(113,-147,93,14),(95,-166,69,12),
        (108,-163,38,10),(137,-140,19,7),(138,-120,14,3),
        (120,-111,18,.42)],2)
    # Several uneven smaller runnels thread the silhouette of the seat.
    _current(rng,[
        (-9,49,244,28),(32,80,250,32),(70,108,227,31),
        (89,130,205,24),(119,136,191,20),(133,124,159,17),
        (139,96,132,14),(150,85,113,10),(169,91,101,7),
        (174,108,111,4),(168,119,130,2),(153,112,139,.44)])
    _current(rng,[
        (0,-46,242,21),(31,-78,248,30),(53,-110,225,34),
        (88,-121,193,28),(113,-123,163,19),(130,-142,148,15),
        (114,-165,125,10),(86,-175,135,5),(75,-172,164,.45)])
    _current(rng,[
        (4,27,232,19),(54,41,219,25),(88,39,193,22),
        (109,60,174,21),(120,91,153,16),(101,118,139,9),
        (85,139,139,5),(85,146,158,.37)])
    _current(rng,[
        (8,-21,249,27),(51,-33,223,25),(91,-44,200,29),
        (117,-65,169,22),(131,-99,152,16),(129,-128,166,9),
        (112,-146,174,4),(106,-148,192,.54)])
    # Damp hairline jets ride across the knees. The ends fold inward
    # under the larger tongues. Nothing projects over the spring lamp.
    _current(rng,[
        (29,17,278,9),(40,41,296,11),(62,48,298,10),
        (85,22,301,7),(92,-17,301,6),(87,-38,314,4),(80,-51,308,.36)])
    _current(rng,[
        (43,69,241,16),(66,82,270,15),(88,73,280,12),
        (108,85,263,10),(111,104,237,8),(130,114,226,6),
        (153,108,225,5),(162,96,238,2.4),(154,87,246,.36)])
    _current(rng,[
        (50,-37,245,13),(79,-54,269,12),(89,-72,274,10),
        (99,-101,249,9),(111,-121,230,7),(129,-141,235,5),
        (137,-144,249,3),(133,-134,254,.35)],0)
    _current(rng,[
        (70,-35,273,10),(84,-24,297,9),(92,13,289,9),
        (98,38,263,7),(107,52,231,5),(96,48,217,3),(85,37,231,.45)],0)
    # Dark undertow behind the lamp rolls diagonally over the skirt.
    # It dives into the pedestal before reaching the moving petal tips.
    apron=Random(2611)
    _current(apron,[
        (28,59,278,18),(61,58,259,28),(79,29,232,28),
        (85,-10,211,23),(95,-43,197,22),(100,-54,177,23),
        (101,-34,156,22),(89,2,146,18),(84,19,118,9),
        (70,20,98,4),(48,9,90,.5)],2)
    _current(apron,[
        (59,-56,252,16),(83,-33,244,16),(90,-8,231,15),
        (94,33,209,13),(105,67,193,12),(106,74,170,10),
        (99,56,142,9),(88,33,129,7),(83,26,121,2),
        (69,32,118,.5)],1)
    spray([(143,123,195,4,15,13,24),(123,-128,194,5,25,-19,28),
           (76,58,284,3,12,-13,26),(84,-100,246,4,15,3,24),
           (142,-127,114,5,22,12,37),(101,137,79,7,37,11,34)])


def _low(rng):
    joint('YiEddyL',(0,0,0))
    # An opening under the broken low curl remains visible at high tide.
    _current(rng,[
        (-25,35,224,24),(-63,81,198,39),(-68,119,162,31),
        (-50,151,167,28),(17,172,179,20),(24,195,216,17),
        (19,212,241,14),(14,199,266,10),(22,174,266,7),
        (36,159,249,4),(43,163,235,2.5),(47,177,232,.38)],2)
    _current(rng,[
        (9,60,231,27),(34,97,210,36),(45,123,167,34),
        (60,153,152,27),(67,178,124,19),(50,189,109,17),
        (15,193,130,13),(-4,190,153,11),(-14,199,182,8),
        (-6,210,201,6),(8,213,204,4),(20,204,195,.5)],2)
    _current(rng,[
        (-23,45,265,16),(-84,70,237,33),(-115,102,190,29),
        (-147,91,151,22),(-165,52,111,21),(-169,12,93,17),
        (-183,-18,62,13),(-187,-39,42,9),(-169,-67,32,6),
        (-149,-89,38,4),(-143,-74,56,.38)])
    _current(rng,[
        (-48,164,11,12),(13,185,18,24),(50,183,48,22),
        (46,172,87,18),(9,174,113,16),(-13,181,153,14),
        (4,189,193,10),(22,191,218,7),(47,178,224,3),
        (54,174,213,.46)])
    _current(rng,[
        (81,109,136,15),(83,152,171,17),(72,168,203,14),
        (51,179,215,11),(19,167,204,9),(2,155,174,6),
        (24,136,161,3),(41,135,177,.38)])
    _current(rng,[
        (-42,139,172,16),(-18,162,194,12),(4,175,231,9),
        (3,197,253,5),(14,188,272,3),(24,175,262,.36)],0)
    _current(rng,[
        (-95,89,130,13),(-109,134,153,11),(-96,166,142,9),
        (-81,184,108,6),(-110,164,65,4),(-117,153,71,.4)],0)
    spray([(15,193,214,4,-6,25,36),(17,191,254,4,-16,-9,23),
           (63,167,170,5,32,-10,24),(31,180,82,6,18,25,22),
           (-112,139,107,6,-22,17,31)])


def _hook(rng):
    joint('YiEddyR',(0,0,0))
    # This distant hook turns back towards the temple. Its high point
    # remains below the full sink distance after the second-tide stretch.
    _current(rng,[
        (-21,-43,199,25),(-43,-88,167,38),(-50,-128,173,33),
        (-47,-166,211,28),(-27,-184,248,22),(-21,-186,278,20),
        (-32,-169,312,18),(-52,-166,337,16),(-70,-190,358,14),
        (-77,-193,372,11),(-74,-175,389,8),(-69,-149,389,6),
        (-57,-132,372,4),(-44,-137,358,2.6),(-36,-151,354,.42)],2)
    _current(rng,[
        (3,-53,260,25),(5,-94,235,34),(18,-137,209,29),
        (39,-169,176,27),(54,-177,134,20),(37,-188,107,19),
        (3,-193,92,14),(-31,-180,81,12),(-44,-173,46,10),
        (-16,-178,27,8),(12,-182,17,3),(35,-176,11,.4)],2)
    _current(rng,[
        (-13,-36,254,21),(-65,-59,251,34),(-103,-82,213,26),
        (-143,-93,184,25),(-153,-103,131,19),(-130,-122,105,21),
        (-97,-133,78,12),(-91,-159,51,9),(-118,-146,38,8),
        (-169,-107,52,4),(-174,-89,74,.55)])
    _current(rng,[
        (-27,-173,13,13),(26,-178,20,17),(68,-174,51,22),
        (82,-169,96,17),(55,-177,136,14),(53,-172,181,12),
        (61,-180,200,8),(55,-194,211,5),(35,-201,207,2),
        (21,-191,197,.41)])
    _current(rng,[
        (-12,-102,199,18),(-13,-122,239,16),(-24,-144,265,13),
        (-42,-151,293,10),(-67,-125,313,6),(-78,-129,337,4),
        (-67,-143,347,.46)])
    _current(rng,[
        (-45,-153,221,15),(-38,-181,251,14),(-41,-195,282,11),
        (-58,-172,321,7),(-55,-176,343,4),(-68,-201,358,.45)],0)
    _current(rng,[
        (21,-159,203,12),(11,-166,233,11),(-7,-156,264,8),
        (-22,-170,294,6),(-4,-179,320,5),(18,-183,332,2),
        (27,-172,328,.4)],0)
    spray([(-39,-169,299,4,-9,-21,43),(-77,-190,367,3,17,5,26),
           (-2,-180,223,5,16,-22,32),(51,-181,104,6,16,-11,26),
           (-135,-115,120,5,11,-36,31)])


def build():
    rng=Random(2302618)
    _falls(rng)
    _low(rng)
    _hook(rng)
    for name in ('YiSpate','YiEddyL','YiEddyR'):
        vertices=parts[name][2]
        for i,(x,y,z) in enumerate(vertices):
            # Rounded opening for the seal, including yaw during dissolution.
            # No hard crop across the surface when it touches the boundary.
            clear=99.+max(0.,abs(y)-44.)**2*.016
            if x>clear:
                x=clear+12.*(x-clear)/(12.+x-clear)
            radius=(x*x+y*y)**.5
            limit=194.+max(0.,z-135.)*.112
            if radius>limit:
                k=(limit+14.*(radius-limit)/(14.+radius-limit))/radius
                x,y=x*k,y*k
            if z<5.:z=5.-4.*(5.-z)/(9.-z)
            vertices[i]=(x,y,z)
