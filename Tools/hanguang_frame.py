"""Wall piers and lantern windows for the listening pool, in local cm.

Retain the original eight-sided bearing section and the open view of
the water steles. Relief, weathered gilt and pierced silk lighting are
interpretations for the underground chamber. The water faces -Y.
"""
from math import cos, sin, pi, tau
from random import Random

from pilgrim_shapes import colour, joint, solid, tube, value
import tarn_pier as old


def _corolla():
    # The small petals are centred over the gaps of the main row. Their
    # tips curl into the underside of the projecting octagonal drip.
    old._petals(((269,39,1.2,2.), (276,42.2,6.,4.5), (284,45,9.8,6.9),
                 (290,48,8.3,6.4), (296,51.6,1.9,4.1)), 0.)
    old._shaft(((259.6,43.7,0,'555748'), (260.4,45.3,.35,'A1A08B'),
                (262.7,45.5,.45,'C1B79C'), (264,43.7,.3,'676B61')))
    # Trace the radial folds of the exposed upper petals with a stone
    # lip. The dark return at each edge reads in the light from below.
    for j in (-4,-3,-2,-1):
        a=(j+.5)*pi/4
        for s in (-1,1):
            vein=[]
            for z,r,w in ((269,39.1,1.), (275,43.1,5.2), (284,47.4,9.8),
                          (291,51.3,7.8), (297,52.9,2.4)):
                vein.append((r*cos(a)-s*w*sin(a), r*sin(a)+s*w*cos(a)-4.8, z))
            tube(vein,[.26,.77,1.1,.96,.24],colour('C6BFA4'),old.STONE,4)


def _splash():
    # Narrow flutes rise around the old seed relief. Keep this band
    # low contrast so it cannot be mistaken for a playable wheel or seal.
    for j in (-1,0,1):
        a=j*pi/4
        for s in (-1,1):
            for n in range(1 if j else 2):
                path=[]
                for x,z in ((3,134),(10,141),(13,151),(14,164),(13.7,175)):
                    u=s*(x-2.8*n)
                    r=38.8-.2*n
                    path.append((r*sin(a)+u*cos(a),-4.8-r*cos(a)+u*sin(a),z-6*n))
                tube(path,[.24,.95,1.12,.87,.31] if not n else [.21,.64,.7,.48,.2],
                     colour('ABA991' if not n else '6C7165'),old.STONE,4)


def _fans():
    rng=Random(627)
    # Asymmetrical sprigs start in the same broken joint as the old fern.
    # Vary their cant and let each tip turn under its own weight.
    for i,(start,reach,drop,tint) in enumerate((
            (-16,-33,28,'808948'), (13,29,49,'799A61'), (-14,-19,69,'688451'),
            (6,24,19,'A6A55F'))):
        def stem(t):
            return (start+reach*sin(1.57*t)+2*sin(5*t+i),
                    -51.-(14.+i*2.)*sin(2.03*t)+4.5*t*t,
                    304.+(9.+i)*sin(t*3.14)-drop*t*t)
        tube([stem(k/8) for k in range(9)],[.99-.76*k/8 for k in range(9)],
             colour('536136'),old.FERN,4)
        for k in range(8):
            for side in (-1,1):
                t=.15+.097*(k+side*.25)
                x,y,z=stem(t)
                length=(5.1+6*sin(pi*t))*(1.-.22*t)*rng.uniform(.8,1.11)
                tip=(x+length*(side*t+.25*reach/33),y-rng.uniform(1.,4.6),
                     z+length*(side*(.89-t)-.53*t))
                old._pinna((x,y,z),tip,length*.186,value(colour(tint),.72+.61*t))
        x,y,z=stem(1)
        old._pinna(stem(.91),(x+reach*.04,y-1.7,z-6.),1.99,colour('B1AF68'))


def pier():
    joint('HanguangPier',(0,0,0))
    old._lotus()
    _corolla()
    _splash()
    old._wood()
    # A second tier of painted bearing blocks under the outer purlin.
    for side in (-1,1):
        old._dou(side*88,-77,588,29,25,20)
    old._arm(0,-79,605,127,30,21,old.teal)
    old._growth()
    _fans()


def _piece(x,y,z,w,d,h,c,slot='Lacquer',angle=0.):
    ca,sa=cos(angle),sin(angle)
    points=[(u*w*.5,v*d*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    solid([[(x+ca*u-sa*t,y+v,z+sa*u+ca*t) for u,v in points]
           for t in (-h*.5,h*.5)],c,slot)


def _coursing():
    rng=Random(1871)
    # The mortar stays behind the raised faces. Gently sloped arrises
    # catch the reflected ripple at the 110 and 240 cm water lines.
    _piece(0,-2,275,662,5,390,colour('332F2A'))
    for j in range(6):
        n=6+j%2
        cuts=[-329.5]+[(k/n-.5)*659.+rng.uniform(-13.,13.) for k in range(1,n)]+[329.5]
        for a,b in zip(cuts,cuts[1:]):
            z=117+j*63
            front=rng.uniform(-16.,-12.)
            stone=colour(rng.choice(('827F73','918979','767769','88857A','878677')))
            rows=[]
            for depth,cut in ((-3.,0.),(front+2.,0.),(front,2.1)):
                rows.append([(x,depth,z+s*(30.85-cut)) for x,s in (
                    (a+.62+cut,-1),(b-.62-cut,-1),(b-.62-cut,1),(a+.62+cut,1))])
            solid(rows,lambda k:value(stone,(.56,.69,.87,.59,.63,.82,1.11,.77,.53,1.)[k]),'Stone')


def _silk():
    # Six silk panels held by bent ribs. Same local centre as the water
    # reflection proxy: (0, -114, 746), once per 756 cm opening.
    _piece(0,-90,911,17,77,13,old.pine)
    _piece(0,-114,858,3.5,3.5,98,old.copper)
    def shade(rows,slot='Lacquer'):
        loops=[[(r*cos(tau*j/6),-114+r*sin(tau*j/6),z) for j in range(6)]
               for z,r,col in rows]
        solid(loops,lambda i:colour(rows[min(i//6,len(rows)-1)][2]),slot)
    shade(((707,14,'CE7131'),(721,24,'FFB357'),(745,27,'FFDE9D'),
           (766,25,'F69948'),(780,15,'D88241')),'Sky')
    shade(((776,18,'41281D'),(780,25,'BE894B'),(784,25,'482C22'),
           (790,14,'3D6861'),(801,7,'CB9A50'),(806,8,'88432A'),(814,2,'BE894B')))
    shade(((664,5,'883420'),(695,2,'A24730'),(701,11,'B18B5E'),(706,21,'44332B'),
           (711,22,'C48F53'),(714,19,'352823')))
    for j in range(6):
        a=tau*j/6
        tube([(cos(a)*r,-114+sin(a)*r,z) for z,r in
              ((710,18),(721,24),(745,27),(766,25),(779,16))],1.65,old.dark,'Lacquer',5)
    for z,r in ((723,25.1),(765,25.8)):
        shade(((z-1.3,r,'BB884C'),(z+1.3,r,'5A3823')))


def clerestory():
    joint('HanguangLight',(0,0,0))
    _coursing()
    elm,rose,gilt,teal=map(colour,'55392D 8D3D29 AC824E 345D54'.split())
    _piece(0,-19,776,656,36,397,old.dark)
    for i in range(4):
        x=(i-1.5)*150
        # Cool inner screens and amber outside leaves. Separate glazing
        # strips keep the lower rail in the shadow of the sill.
        glow=colour(('D99854','ADCFD4','A8C9CB','E4A760')[i])
        for z,h,gain in ((651,41.5,.46),(744,141.5,.89),(846,59.5,.62)):
            _piece(x,-43,z,144,14,h,value(glow,gain),'Sky')
        for s in (-1,1):
            _piece(x+s*70,-55,754,11,27,282,rose)
            _piece(x+s*62,-65,754,3,9,239,gilt)
            _piece(x,-54,754+s*126,134,23,12,elm)
            _piece(x,-66,754+s*118,131,4,2.5,gilt)
            for u in (19,42):
                _piece(x+s*u,-55,744,4.7,13,149,elm)
            for z in (654,845):
                _piece(x+s*39,-56,z,4.6,12,37,elm)
                _piece(x+s*31,-61,z,20,8,5,teal)
                _piece(x+s*22,-61,z,5,8,21,teal)
            # Clipped diamond lattice set forward of the straight mullions.
            for h in (-1,1):
                _piece(x+s*27,-66,744+h*27,79,11,6.1,teal,angle=-s*h*pi/4)
                _piece(x+s*19,-67,744+h*19,53,10,3.1,gilt,angle=-s*h*pi/4)
            _piece(x+s*57,-65,744,13,9,13,rose,angle=pi/4)
        for z in (672,816,826):
            _piece(x,-58,z,129,15,5,elm)
        _piece(x,-66,744,26,11,26,rose,angle=pi/4)
        _piece(x,-73,744,14,6,14,gilt,angle=pi/4)
    for z,h,d,c in ((600,28,85,elm),(617,7,93,gilt),(625,7,78,teal),
                    (898,18,74,teal),(911,7,82,gilt),(939,44,73,rose),(966,11,85,elm)):
        _piece(0,-d*.5,z,660,d,h,c)
    for x in (-315,315):
        _piece(x,-44,754,27,40,278,elm)
    for k in range(-7,8):
        _piece(k*42,-75,939,19,9,19,teal,angle=pi/4)
        _piece(k*42,-81,939,9,7,9,gilt,angle=pi/4)
    _silk()
