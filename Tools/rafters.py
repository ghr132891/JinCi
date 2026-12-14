"""Rafter theatre, mechanical dancer and suspended fittings.
Blender -b --factory-startup --python-exit-code 1 -P Tools/rafters.py -- --preview
Use --publish only for first creation of the artist file.
"""
from pathlib import Path
import sys
import bpy as b
from math import sin, cos, pi, tau, radians, sqrt
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (scene, slots, rng, colour, value, ink, gilt, copper, jade, celadon, cream, red, berry,
    joint, add, solid, loom, ell, band, tube, braid, circ, smooth, plaque, parts, export_meshes)
out=root/'Saved/Rafters'
out.mkdir(exist_ok=True,parents=True)
lagoon,reef,sea,fog,midnight,mint,amber,flame,ochre,clay,brick,patina,stone,dark,trim,obsidian=map(colour,
    '163C49 256361 459885 7BB5AC 162737 52F6E9 FFD089 FF6125 CC9146 7B5236 832F23 194446 6A7674 394747 9CA197 1C2A2D'.split())
for name,metal,rough,glow in [('Radiance',0,.35,3.4),('Inlay',.05,.38,.83),('Carving',.33,.51,0),('Stone',0,.82,0)]:
    mat=b.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    vc=nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Col'
    vc.location=(-285,240)
    bs=nodes.get('Principled BSDF')
    mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if glow:
        mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=glow
    slots[name]=mat

def block(x,y,z,d,w,h,c,m='Stone',r=1.2,angle=0):
    # Chamfered stone or metal casting. Rotation about +X.
    d,w,h=d/2,w/2,h/2
    r=min(r,min(d,w,h)*.42)
    rings=[]
    for v,l in [(-h,r),(-h+r,0),(h-r,0),(h,r)]:
        a,f=d-l,w-l
        rings.append([(x+u,y+j*cos(angle)-v*sin(angle),z+v*cos(angle)+j*sin(angle)) for u,j in
              [(-a+r,-f),(a-r,-f),(a,-f+r),(a,f-r),(a-r,f),(-a+r,f),(-a,f-r),(-a,-f+r)]])
    solid(rings,c,m)

def arc(path,r,c,m='Bronze',n=7):
    smooth(path,r,c,m,n,4)
def studs(x,y,z,r,n,k,c,m='Bronze',da=0):
    for i in range(n):
        a=tau*(i+da)/n
        ell((x,y+r*cos(a),z+r*sin(a)),(k*.8,k,k),c,m,9,5)
def wire(z,r,t,c,m='Bronze',x=0,y=0,n=44):
    braid(x,y,z,r,r,t,c,m,n=n)
def flame_tip(x,y,z,k,c,m='Inlay'):
    loom([(z+k*v,k*r,k*r,x,y) for v,r in [(0,.22),(.14,.36),(.31,.38),(.54,.29),(1,.025)]],c,m,12)
def water_mark(x,y,z,r,side=1):
    plaque(x,y,z,r,side)
    arc([(x+side*.11*r,y+r*t/10,z+r*(-.42+.066*sin(t*.57))) for t in range(-6,7,2)],r*.025,mint,'Inlay')

vermilion,wine,birch,cedar,ivory,honey,coral,river,coal,sky,blue,petal,umber,brass=map(colour,
    'DD422A 64162C EDBB78 B66532 FFE4BD FFD889 E96845 169C8C 24151C 72CBC8 216781 DB9382 5E2E1E E9A744'.split())
def dot(x,y,z,k,c,m='Bronze'):
    ell((x,y,z),(k,k,k),c,m,9,6)
def star(x,y,z,d,w,h,c,m='Bronze'):
    add([(x-d,y,z),(x+d,y,z),(x,y-w,z),(x,y+w,z),(x,y,z-h),(x,y,z+h)],
        [(0,2,5),(0,5,3),(0,3,4),(0,4,2),(1,5,2),(1,3,5),(1,4,3),(1,2,4)],c,m)

def feather(x,y,z,a,length,width,depth,c,detail=True):
    # Rolled, bevelled vanes with a curled central shaft. The broad face
    # points forward; angle is measured from +Z towards +Y.
    def p(u,v,w):
        v*=width
        t=u*length
        return x+depth*w-1.9*u*u, y+v*cos(a)+t*sin(a), z-v*sin(a)+t*cos(a)
    loops=[]
    for u,k in [(0,.16),(.17,.72),(.37,1),(.62,.9),(.84,.47),(.99,.035)]:
        loops.append([p(u,k*cos(q),-k*sin(q)) for q in [j*tau/8 for j in range(8)]])
    solid(loops,c,'Carving')
    if detail:
        tube([p(u,0,r) for u,r in [(0,.28),(.18,.81),(.38,1.03),(.60,.97),(.84,.51),(.98,.04)]],
            [width*v for v in [.11,.13,.09,.07,.05,.016]],gilt,'Bronze',6)
        for k in [-1,1]:
            tube([p(.35,0,1.04),p(.49,.56*k,.74),p(.62,.88*k,.11)],[.11*width,.065*width,.018*width],celadon,'Inlay',5)

def knot(x,y,z,k,base=red):
    for a in [q*pi/2 for q in range(4)]:
        def p(v,t,off=0):return (x+k*off,y+k*(v*cos(a)-t*sin(a)),z+k*(v*sin(a)+t*cos(a)))
        arc([p(i,j,h) for i,j,h in [(0,-.39,-.05),(.37,-.54,.03),(.72,-.45,.06),(.92,-.16,-.06),
             (.81,.16,-.01),(.5,.22,.05),(.24,-.04,.12),(.06,-.33,.04)]],.103*k,base,'Silk')
        arc([p(i,j,.11) for i,j in [(.14,-.5),(.5,-.51),(.79,-.37),(.93,-.12)]],.019*k,amber)
    block(x+k*.05,y,z,k*.23,k*.72,k*.72,ochre,'Bronze',k*.05,pi*.25)
    star(x+k*.25,y,z,.14*k,.34*k,.34*k,mint,'Inlay')

def stream(path,ws,c):
    # Interpolate the edge widths and centre together so each silk
    # streamer turns freely through the plane in front of the wheel.
    knots=[V((*p,w)) for p,w in zip(path,ws)]
    points=[]
    for k in range(len(knots)-1):
        a,k0,d,e=knots[max(k-1,0)],knots[k],knots[k+1],knots[min(k+2,len(knots)-1)]
        for j in range(6):
            t=j/6
            points.append((2*k0+(d-a)*t+(2*a-5*k0+4*d-e)*t*t+(-a+3*k0-3*d+e)*t**3)*.5)
    points.append(knots[-1])
    path=[q.xyz for q in points]
    ws=[max(.3,q.w) for q in points]
    v=[]
    for i,pt in enumerate(path):
        x,y,z=pt
        dr=V(path[min(i+1,len(path)-1)])-V(path[max(i-1,0)])
        t=V((0,-dr.z,dr.y)).normalized()
        v.append([V(pt)+t*ws[i]*cos(q)+V((1,0,0))*sin(q)*ws[i]*.21 for q in [j*tau/10 for j in range(10)]])
    solid(v,c,'Silk')
    for j in [0,5]:tube([row[j] for row in v],[max(.08,w*.12) for w in ws],gilt,'Bronze',6)

def arm(s,shoulder,elbow,wrist,palm,width,main=False):
    def mirror(q):return V((q[0],q[1]*s,q[2]))
    p,a,w,h=map(mirror,[shoulder,elbow,wrist,palm])
    def segment(start,end,r1,r2):
        t=end-start
        tube([start+t*f for f in [0,.17,.33,.76,.89,1]],[r1*.74,r1,r1*.95,r2*.91,r2,r2*.6],
             lambda i:value(cedar,.79+.27*sin(i*2.22)), 'Carving',12)
        for center,r,col,span in [(.15,r1,umber,.085),(.22,r1,gilt,.027),(.76,r2,copper,.051),(.86,r2,gilt,.088)]:
            tube([start+t*(center-span/2),start+t*(center+span/2)],r*1.12,col,'Bronze',12)
    segment(p,a,width*1.26,width)
    segment(a,w,width*1.09,width*.85)
    for pt,r in [(p,width*1.24),(a,width),(w,width*.78)]:
        ell(pt,(1.23*r,1.15*r,1.15*r),umber,'Carving',12,7)
        x,y,z=pt
        tube([(x+r*.9,y,z),(x+r*1.36,y,z)],.77*r,brass,'Bronze',12)
        ell((x+r*1.45,y,z),(.22*r,.49*r,.49*r),river,'Carving',10,5)
        dot(x+r*1.6,y,z,.21*r,mint,'Inlay')
    up=(h-w).normalized()
    left=V((0,up.z,-up.y))*s
    k=width
    tube([w,h-(up*k*.17),h+up*k*.36],[.7*k,k,.81*k],birch,'Carving',10)
    # Carved knuckles and five tapered digits.
    for j,reach in enumerate([1.34,1.61,1.47,1.12]):
        offset=(j-1.5)*.49
        path=[h+left*k*offset*.74,h+up*k*.57+left*k*offset,
              h+up*k*(.83*reach)+left*k*offset*1.13+V((k*.12,0,0)),
              h+up*k*reach+left*k*offset*1.25+V((k*.27,0,0))]
        tube(path,[.28*k,.24*k,.207*k,.13*k],birch,'Carving',7)
        dot(*path[-1],.135*k,honey,'Carving')
    tube([w+up*k*.51,h-left*k*1.07,h+up*k*.51-left*k*1.41+V((k*.26,0,0))],
         [k*.46,k*.33,k*.17],birch,'Carving',8)
    if main:
        circ(h.x+width,h.y,h.z,width*.57,width*.57,width*.12,brass)
        dot(h.x+width,h.y,h.z,width*.34,mint,'Radiance')

joint('Puppet',(0,0,0))
# Suspended wheel with raised trefoils, a braid of cloud scrolls and a
# glowing mark at every fourth division. Arms extend past the gilt disk.
for r,t,c,m in [(207,6,umber,'Carving'),(211,2.7,gilt,'Bronze'),(201,2,copper,'Bronze'),(195,1.3,mint,'Inlay'),
                (178,4,patina,'Carving'),(181,1.6,brass,'Bronze'),(169,1.3,honey,'Bronze')]:
    circ(-58,0,235,r,r,t,c,m,110)
studs(-52,0,235,206,64,3.4,gilt)
for i in range(36):
    a=i*tau/36
    def radial(r,b=0,h=0):return -53+h,r*cos(a+b),235+r*sin(a+b)
    tube([radial(r,b) for r,b in [(181,0),(190,.045),(196,0),(190,-.045),(181,0)]],1.2,copper,'Bronze',6,True)
    if i%3==0:
        star(*radial(206,0,4),5,10,10,gilt)
        dot(*radial(206,0,8),4,mint,'Radiance')
    if i%2==0:
        tube([radial(164,b) for b in [-.114,-.064,0,.064,.114]],1.25,celadon,'Inlay',6)
    arc([radial(r,b) for r,b in [(179,.01),(168,.07),(157,.08),(151,.04),(157,0)]],
         [2.7,2,1.61,1.42,.41],ochre)
for r,c in [(103,patina),(97,umber),(91,copper)]:
    tube([(-64+r*.09,0,235),(-21+r*.04,0,235)],r,c,'Carving',48)
water_mark(-59,0,235,76,-1)
# Balance the longer reaches either side of the puppet's face.
for side in [-1,1]:
    for j,(degree,radius) in enumerate([(-61,213),(-40,243),(-20,268),(0,276),(20,268),(40,243),(61,213)]):
        a=radians(degree)
        def pos(x,r,d):return (x,r*cos(a+d),235+r*sin(a+d))
        arm(side,pos(-15,74,0),pos(-7+14*(j%2),151,(.11 if j%2 else -.13)),
            pos(6,radius-11,-.045),pos(8,radius,.014),9.1)
# Pleated theatre costume and fretted hem of overlapping peacock scales.
loom([(23,49,95),(37,57,89),(65,55,74),(111,40,53),(153,32,38),(174,31,40)],wine,'Silk',56,.069,3)
for i in range(15):
    a=tau*i/15
    def rib(z,r,f=1):return (r*.67*f*cos(a),r*f*sin(a),z)
    arc([rib(166,39),rib(124,52),rib(78,69),rib(35,86)], [4,10,15,15],reef if i%2 else lagoon,'Silk',9)
    arc([rib(166,39,1.08),rib(124,52,1.21),rib(78,69,1.24),rib(35,86,1.19)], [1.6,1.6,2,.87],gilt)
    dot(*rib(48,82,1.19),3.6,celadon,'Inlay')
for k in [-1,1]:
    for j in range(5):
        y=(13+j*15)*k
        x=57-j*4.6
        feather(x,y,137,radians(k*(162-4.3*j)),106-j*6,15,7,vermilion if j%2 else brick)
    arc([(30,39*k,146),(46,59*k,110),(53,61*k,74),(58,52*k,51)],[2.4,3.6,2.1,.55],brass)
# Lotus foot and central gold chord.
ell((0,0,23),(59,87,20),patina,'Carving',30,13)
for h,rx,ry,r in [(12,51,76,3),(17,58,87,2.1),(24,61,91,3.4),(31,58,88,1.5)]:
    braid(0,0,h,rx,ry,r,gilt,'Bronze')
for i in range(18):
    a=tau*i/18
    ell((51*cos(a),76*sin(a),19),(9,10,15),sea if i%2 else reef,'Carving',10,7)
    dot(60*cos(a),86*sin(a),14,3,gilt)
for x in [59,66]:
    tube([(x,0,139),(x,0,46)],4,gilt,'Bronze')
knot(73,0,95,22,red)
# Bodice, sleeve ornaments, articulated forearms and two open hands.
loom([(142,37,51),(163,40,46),(180,41,49),(217,49,64),(247,48,71),(266,40,59),(280,27,30)],
    vermilion,'Silk',48,.019)
for z,rx,ry,h,c in [(141,39,52,7,copper),(149,41,53,7,gilt),(161,41,51,16,midnight),
        (172,44,53,5,gilt),(269,42,53,6,gilt),(277,33,38,9,patina),(284,32,32,5,gilt)]:
    band(0,0,z,rx,ry,h,c,'Bronze' if c in [gilt,copper] else 'Carving')
for s in [-1,1]:
    for j in range(4):
        feather(17,s*(49+11*j),265-j*6,radians(s*(126-j*9)),73,20,12,reef if j%2 else lagoon)
    arm(s,(28,64,243),(49,95,172),(80,54,182),(89,38,191),13,True)
    arc([(26,37*s,271),(49,38*s,250),(54,32*s,225),(50,19*s,200),(47,0,189)],4,brass)
    for j in range(4):
        dot(49, (37-1.8*j)*s,246-j*9,4,celadon if j%2 else amber,'Inlay')
    for j in range(2):
        pts=[(12,64,254),(30,105,238),(45,126,200),(52,119,158),(52,132,123),
             (35,165,109),(31,205,117),(32,227,101),(35,220,73),(41,193,54),(45,184,31)]
        stream([(x-12*j,(y+15*j)*s,z-15*j) for x,y,z in pts],
            [11,14,10,8,13,11,8,6,9,11,1],vermilion if j==0 else river)
    for j in range(6):
        dot(42-j*.7,s*(10+j*6),157,3.7,gilt)
ell((48,0,229),(11,36,36),patina,'Carving',24,12)
water_mark(59,0,229,34)
circ(62,0,229,30,30,1.7,mint,'Radiance',48)
flame_tip(62,0,231,19,mint,'Radiance')
star(46,0,156,7,17,17,gilt)
star(52,0,156,4,11,11,river,'Inlay')
# Stage face: porcelain cheeks, downcast lacquer lids, arched painted brows.
ell((-2,0,332),(48,56,58),coal,'Lacquer',36,20)
band(13,0,290,22,23,32,cedar,'Carving',n=22)
loom([(286,14,12,22),(291,23,22,20),(304,33,34,17),(323,41,43,12),
      (338,40,42,12),(358,34,37,8),(365,29,23,7),(368,13,12,6)],ivory,'Lacquer',48)
for s in [-1,1]:
    def side(points):return [(x,y*s,z) for x,y,z in points]
    arc(side([(51,7,323),(49,12,321),(47,20,321),(43,27,324),(39,32,330)]),
        [.6,1.7,2.2,1.9,.2],coal,'Lacquer')
    arc(side([(51,7,327),(49,15,329),(46,22,331),(39,31,334)]),
        [.3,2.4,2,.26],coral,'Lacquer')
    arc(side([(51,7,335),(48,14,338),(43,23,341),(38,29,340)]),
        [.5,2,1.75,.3],umber,'Lacquer')
    arc(side([(49,17,315),(46,22,316),(43,26,318)]),[.4,1.5,.45],petal,'Lacquer')
    for j in range(3):dot(46-j*1.3,(20+j*2)*s,311+j*.8,1,red,'Lacquer')
    arc(side([(25,39,344),(32,42,320),(27,40,293),(22,47,275)]),[10,8,6,1.7],coal,'Lacquer')
    arc(side([(17,37,340),(10,63,333),(-3,80,342),(-14,82,368)]),[17,16,11,.6],coal,'Lacquer')
    circ(35,49*s,298,8,13,2.4,gilt)
    dot(37,49*s,286,5,jade,'Inlay')
    for v in range(3):
        arc(side([(37,49,282),(40,49+2*v,272),(39,54+v*3,258)]),[1.2,2,1.3],red,'Silk')
    for j in range(3):
        arc(side([(35,13,346+j*4),(21,38,357+j*3),(26,59,353+j*2),(13,80,366+j*3)]),
            [2.1,3.7,3.1,.6],ochre if j==1 else copper)
    for k in range(7):
        a=tau*k/7
        dot(35,51*s+10*cos(a),350+10*sin(a),6,coral,'Lacquer')
    dot(41,51*s,350,7,gilt)
    dot(46,51*s,350,4,mint,'Inlay')
arc([(51,0,327),(53,0,318),(54,0,314),(51,0,312)],[1.5,2.5,3,2.4],ivory,'Lacquer')
arc([(47,-9,304),(49,-4,303),(50,0,303),(49,4,303),(47,9,304)],[.15,1.31,1.5,1.31,.15],wine,'Lacquer')
ell((49,0,301),(1.51,5.5,1.6),red,'Lacquer',14,7)
star(52,0,339,1.73,3.2,6.5,red,'Lacquer')
# Headdress of turquoise feathers and strings of brass petals.
for i in range(-5,6):
    a=radians(i*15)
    feather(2,29*sin(a),361+22*cos(a),a,71-abs(i)*4,15,7,sea if i%2 else patina)
    dot(2,(98-abs(i)*4)*sin(a),361+(92-abs(i)*4)*cos(a),4.8,gilt)
for i in range(-4,5):
    a=radians(i*17)
    feather(15,23*sin(a),356+11*cos(a),a,50-abs(i)*2,11,6,brick if i%2 else vermilion)
for z,rx,ry,t,c in [(357,44,51,3,copper),(364,42,52,4,gilt),(369,39,49,2,jade)]:
    braid(3,0,z,rx,ry,t,c,'Bronze')
for i in range(-7,8):
    a=i*.17
    dot(5+42*cos(a),53*sin(a),362,3.3,honey,'Inlay')
star(48,0,367,6,14,22,brass)
star(54,0,367,3,8,13,mint,'Radiance')

# Winged wind chime with cloud tassels, a kingfisher's crest and a red
# release knot on its back. Feathers are layered from shoulder to wingtip.
joint('Feather',(0,0,0))
for s in [-1,1]:
    arc([(-4,s*13,96),(-6,s*30,112),(-4,s*51,120),(-3,s*77,122),(-5,s*98,136)],
        [8,10,8,5,.5],lagoon,'Carving')
    for j in range(9):
        r=j/8
        feather(-9-j*.5,s*(15+36*r),87+27*r,s*radians(157-98*r),48+36*r,8+r*3,4,
            [sky,sea,celadon,ivory][j%4])
    for j in range(7):
        r=j/6
        feather(-4,s*(14+33*r),92+24*r,s*radians(148-86*r),37+26*r,8.1,4.2,
            [blue,reef,sea][j%3])
    for j in range(5):
        r=j/4
        feather(2,s*(10+36*r),98+19*r,s*radians(135-80*r),27+9*r,6.1,4.8,
            honey if j%2 else brass)
    arc([(4,s*17,102),(3,s*27,118),(1,s*45,124),(-3,s*64,125),(-2,s*91,135)],
        [2.6,2.7,2,1.5,.31],gilt)
    stream([(-5,20*s,98),(12,29*s,79),(19,38*s,56),(23,54*s,49),(19,68*s,52),
        (21,80*s,44),(23,78*s,30),(20,64*s,19),(20,48*s,17)],
        [3,6,4,3,6,5,4,3,.3],vermilion)
    arc([(3,13*s,93),(12,23*s,87),(19,24*s,71),(24,20*s,68)], [7,6,4,3],ivory,'Silk',9)
    for j in range(3):
        arc([(24,(20+j)*s,68),(26,(18+j*1.7)*s,64),(29,(17+j*1.9)*s,61)], [1.5,1,.35],birch,'Carving')
for j in range(-3,4):
    feather(-4,j*4,70,radians(180-10*j),67-abs(j)*9,10,4,river if j%2 else blue)
loom([(38,18,20),(49,16,22),(62,13,16),(77,14,17),(91,17,22),(103,14,21),(112,8,11)],
     ivory,'Silk',28,.038)
for z,rx,ry,t,c in [(41,18,22,1.8,brass),(48,16,22,1,ochre),(61,14,17,2.5,red),(68,14,17,1,gilt),(102,15,23,2,brass)]:
    braid(0,0,z,rx,ry,t,c,'Bronze')
ell((0,0,119),(17,20,20),blue,'Carving')
ell((11,0,117),(12,16,16),ivory,'Lacquer')
for s in [-1,1]:
    arc([(22,2*s,118),(21,7*s,120),(16,13*s,124),(9,19*s,130)], [1.5,3.5,3,.25],midnight,'Lacquer')
    arc([(23,4*s,118),(22,8*s,120),(18,12*s,123)], [.3,1.2,.5],mint,'Radiance')
    arc([(23,3*s,122),(20,9*s,126),(15,19*s,130),(11,29*s,139)],[1.2,2.4,2,.21],gilt)
    for j in range(3):
        feather(14,13*s,115-j*5,radians(s*(64+j*19)),18,4,2.2,sea)
    dot(14,16*s,107,3.1,gilt)
    for i in range(4):
        dot(12,(16-3*i)*s,94-2*i,1.75,sea,'Inlay')
tube([(19,0,116),(25,0,115),(34,0,111),(36,0,108)],[6,4,1.8,.16],ochre,'Bronze',9)
for j in range(-2,3):
    feather(6,j*3,131,radians(j*20),36-abs(j)*6,6,3,sea if j%2 else celadon)
star(20,0,132,4,7,10,brass)
star(23,0,132,3,4,6,mint,'Inlay')
water_mark(19,0,84,10)
knot(-24,0,87,20,red)
for s in [-1,1]:
    arc([(-26,s*5,82),(-27,s*12,63),(-22,s*9,55),(-23,s*12,46)], [2.3,3,3,1],red,'Silk')

def flare(z,k,c):
    # Slotted bronze shell with raised water scrolls and a rounded bottom lip.
    def line(v,r):return (z+v*k,r*k,r*k)
    loom([line(v,r) for v,r in [(0,45),(2,47),(6,47),(10,43),(18,39),(43,34),
         (59,31),(65,26),(69,17),(72,8)]],c,'Carving',48,.008)
    for v,r,t,col in [(3,47,1.8,gilt),(7,46,1,copper),(14,41,1.5,brass),(18,39,1.1,honey),
          (49,34,1.2,ochre),(51,33,1,brass),(60,31,1.3,gilt),(64,28,1,copper),(70,16,2,ochre)]:
        wire(z+v*k,r*k,t*k,col)
    wire(z+11*k,43*k,.55*k,mint,'Inlay')
    for j in range(16):
        a=tau*j/16
        def p(v,r,t=0):return (k*r*cos(a+t),k*r*sin(a+t),z+v*k)
        dot(*p(55,32),2.55*k,brass)
        dot(*p(22,39),1.73*k,sea,'Inlay')
        arc([p(v,r,t) for v,r,t in [(21,39,.08),(30,37,.16),(43,35,.13),
            (46,35,0),(43,35,-.12),(30,37,-.16),(21,39,-.08)]],k*.76,copper)
        tube([p(24,39),p(34,37.6),p(40,36.3),p(44,35.3)],
            [.42*k,1.78*k,1.51*k,.28*k],brass if j%2 else jade,'Carving',7)

def fringe(x,y,z,k,length,col,n):
    band(x,y,z+1,k,k,6,gilt,'Bronze',n=14)
    ell((x,y,z-3),(k,k,k*1.24),col,'Silk',12,8)
    for j in range(n):
        a=2.39996*j
        u,v=cos(a)*sqrt((j+1)/n),sin(a)*sqrt((j+1)/n)
        tube([(x+k*.7*u,y+k*.7*v,z),(x+k*u,y+k*v,z-length*.34),
              (x+1.5*k*u-1,y+1.7*k*v+1,z-length*.8),(x+1.7*k*u-3,y+2*k*v+1,z-length+rng.uniform(1,7))],
            [k*.14,k*.24,k*.26,k*.18],value(col,rng.uniform(.7,1.34)) if j%8 else honey,'Silk',5)

joint('Tassel',(0,0,0))
for j in range(3):
    a=tau*j/3
    tube([(3*cos(a+t*.35),3*sin(a+t*.35),214+t*2.5) for t in range(29)],2.4,red,'Silk',6)
for h in [265,275]:
    band(0,0,h,6.3,6.3,5,gilt,'Bronze',n=14)
for k in [52,42]:
    circ(-4,0,209,k,k,1.6,ochre,'Bronze',48)
for x in [-6,6]:
    knot(x,0,209,50,vermilion)
for s in [-1,1]:
    arc([(0,4*s,248),(0,26*s,242),(0,45*s,254),(-5,51*s,245),(-3,43*s,234),(0,32*s,230)],
        [4,4,4.2,3.5,3,2.6],red,'Silk')
    arc([(0,32*s,179),(-2,44*s,168),(-2,45*s,144)],[4.2,3.3,2.5],red,'Silk')
    fringe(0,45*s,147,5,54,vermilion,19)
    dot(0,45*s,154,6.6,gilt)
    water_mark(24*s,0,209,14,s)
    circ(25*s,0,209,15,15,.96,mint,'Radiance')
dot(0,0,162,9.5,sea,'Inlay')
circ(0,0,148,12,14,3,brass)
flare(76,.89,patina)
ell((0,0,76),(12,12,13),brass,'Bronze',16,9)
fringe(0,0,61,9,62,vermilion,39)
for y in [-22,22]:
    fringe(0,y,73,4.7,52,sea,19)
for s in [-1,1]:
    ell((32*s,0,105),(5,15,15),patina,'Carving')
    water_mark(36*s,0,105,14,s)

joint('Counterweight',(0,0,0))
flare(14,2.51,patina)
for z,r,h,c in [(4,103,8,copper),(9,114,6,umber),(13,119,5,gilt),(181,58,6,gilt),(192,42,16,patina),
                (201,47,4,gilt),(207,37,8,copper)]:
    band(0,0,z,r,r,h,c,'Bronze' if c!=patina else 'Carving',n=24)
for s in [-1,1]:
    ell((96*s,0,101),(12,53,53),umber,'Carving',24,12)
    ell((103*s,0,101),(12,48,48),patina,'Carving',24,12)
    water_mark(115*s,0,101,39,s)
    circ(116*s,0,101,45,45,1.8,mint,'Inlay',48)
    studs(111*s,0,101,49,20,3.6,gilt)
    for j in [-1,1]:
        arc([(18*j,s*73,159),(20*j,s*88,141),(14*j,s*93,119),(0,s*96,115)],
            [5,6,5,3],copper)
        arc([(7*j,29*s,183),(11*j,54*s,191),(14*j,71*s,213),(17*j,60*s,222),(9*j,47*s,213)],
            [6,9,7,4,1.45],gilt)
    circ(0,s*105,117,15,23,4,brass)
    fringe(0,117*s,94,6,57,red,21)
for radius,h in [(18,6),(13,2.6)]:
    circ(0,0,218,radius,radius,h,copper if radius==18 else gilt,'Bronze')
for i in range(24):
    a=tau*i/24
    dot(115*cos(a),115*sin(a),28,4.6,brass)

# Match declared extents while keeping the central pivot on the floor.
sizes=dict(Puppet=(600,465),Tassel=(110,285),Feather=(235,165),Counterweight=(250,240))
for name,info in parts.items():
    verts=info[2]
    xs,ys,zs=zip(*verts)
    origin=((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs))
    w,h=sizes[name]
    k=w/(max(ys)-min(ys))
    l=h/(max(zs)-min(zs))
    verts[:]=[((x-origin[0])*k,(y-origin[1])*k,(z-origin[2])*l) for x,y,z in verts]
manifest,objects=export_meshes('SM_',out)
assert len(manifest)==4
for name,item in manifest.items():print('RAFTER_MESH',name,item['triangles'],item['bounds'])
for name,loc in dict(Puppet=(0,-55,8),Feather=(0,-454,266),Tassel=(0,318,168),Counterweight=(4,460,0)).items():
    objects[name].location=loc
objects['Feather'].rotation_euler.z=radians(12)
objects['Counterweight'].rotation_euler.z=radians(-24)
scene.world=b.data.worlds.new('Mineral light')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.045,.083,.103,1)
for pt,energy,rgb in [((165,120,240),4.6,(1,.85,.65)),((115,-185,70),2.3,(.56,.82,1)),((-115,-80,47),4,(.96,.59,.31))]:
    b.ops.object.light_add(type='SUN',location=pt)
    light=b.context.object
    light.rotation_euler=(-V(pt)).to_track_quat('-Z','Y').to_euler()
    light.data.energy=energy
    light.data.color=rgb
    light.data.angle=radians(15)
b.ops.object.camera_add(location=(1790,197,535))
cam=scene.camera=b.context.object
cam.rotation_euler=(V((0,0,240))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=1290
cam.data.clip_end=9000
scene.render.resolution_x=1760
scene.render.resolution_y=977
scene.cycles.samples=6
scene.cycles.max_bounces=3
scene.render.filepath='//Rafters.png'
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=1100
            v.region_3d.view_location=(0,11,245)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Rafters.blend'
    assert not dest.exists(),'Preserve existing artist edits. Use a fresh target.'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if '--preview' in sys.argv:
    b.ops.mesh.primitive_plane_add(size=30000,location=(0,0,-1))
    b.context.object.data.materials.append(b.data.materials.new('Slate floor'))
    floor=b.context.object.data.materials[0]
    floor.use_nodes=True
    floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.011,.020,.032,1)
    floor.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.58
    scene.render.filepath=str(out/'Rafters.png')
    b.ops.render.render(write_still=True)


    for name,obj in objects.items():obj.hide_render=(name!="Puppet")
    target=objects["Puppet"].location+V((0,0,231))
    cam.location=target+V((1240,-444,187))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=675
    scene.render.resolution_x=1440
    scene.render.resolution_y=1120
    scene.render.filepath=str(out/'Puppet.png')
    b.ops.render.render(write_still=True)
