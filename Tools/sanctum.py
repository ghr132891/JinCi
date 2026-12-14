"""Sanctum: gilded apparition, dark spring, articulated lotus and lockwork.
Blender -b --factory-startup --python-exit-code 1 -P Tools/sanctum.py -- --preview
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
out=root/'Saved/Sanctum'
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
    smooth(path,r,c,m,n,3)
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
    ell((x,y,z),(k,k,k),c,m,8,5)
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

def stream(path,ws,c):
    # Interpolate the edge widths and centre together so each silk
    # streamer turns freely through the plane in front of the wheel.
    knots=[V((*p,w)) for p,w in zip(path,ws)]
    points=[]
    for k in range(len(knots)-1):
        a,k0,d,e=knots[max(k-1,0)],knots[k],knots[k+1],knots[min(k+2,len(knots)-1)]
        for j in range(5):
            t=j/5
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

nectar,sun,burnished,sienna,lapis,plum,dawn,shell,night,pearl,glint,shale,violet,ghost=map(colour,
    'F6BC67 FFDC8A D69346 954222 124660 5D3144 D65044 EDA6A1 1A1327 FFF3D6 6EF9ED 181830 57447A E888B0'.split())

def path4(knots,div=4):
    pts=list(map(V,knots))
    for j in range(len(pts)-1):
        a,p,q,d=pts[max(0,j-1)],pts[j],pts[j+1],pts[min(len(pts)-1,j+2)]
        for t in [i/div for i in range(div)]:
            yield (2*p+(q-a)*t+(2*a-5*p+4*q-d)*t*t+(-a+3*p-3*q+d)*t**3)*.5
    yield pts[-1]

def pendant(x,y,z,l,k=1):
    tube([(x,y,z),(x,y,z-l)],.56*k,gilt,'Bronze',5)
    for h in range(0,int(l)-3,max(4,int(5*k))):
        dot(x,y,z-h,1.72*k,pearl if h%3 else jade,'Lacquer')
    dot(x,y,z-l,2.8*k,gilt)
    flame_tip(x,y,z-l-k*9,8*k,river,'Inlay')

def cloud(x,y,z,s,k,c,m='Bronze'):
    arc([(x,y+s*k*v,z+k*t) for v,t in [(0,0),(6,5),(17,5),(26,7),(28,14),(23,17),(19,14),(21,11),(23,12)]],
        [r*k for r in [.18,1.4,1.2,1.6,1.8,1.65,1.23,.87,.27]],c,m,6)
    arc([(x,y+s*k*v,z+k*t) for v,t in [(8,1),(17,-1),(28,0),(34,7),(33,12)]],
        [r*k for r in [.21,1,1.15,.7,.18]],c,m,6)

def festoon(path,k=1):
    pts=list(path4(path,6))
    tube(pts,.73*k,copper,'Bronze',6)
    for i,pt in enumerate(pts):dot(*pt,k*(2 if i%4==0 else 1.55),river if i%4==0 else pearl,'Lacquer')

# The apparition carries a tear of clear water over the black lotus.
# A pointed aureole sits behind the tall ceremonial headdress.
joint('YiJiang',(0,0,0))
profile=[(0,99),(45,115),(93,154),(119,213),(117,260),(99,303),(60,336),(24,359),(0,388)]
for s in [-1,1]:
    for dx,scale,r,col,m in [(-82,1,6.2,sienna,'Carving'),(-79,1.038,2,gilt,'Bronze'),
            (-75,.985,2.3,brass,'Bronze'),(-78,.917,1.2,mint,'Inlay'),(-80,.80,2.6,gilt,'Bronze')]:
        arc([(dx,s*y*scale,235+(z-235)*scale) for y,z in profile],r,col,m,7)
    for j in range(10):
        a=radians(24+j*13)
        y,z=s*108*sin(a),235+132*cos(a)
        dot(-74,y,z,3.4,brass)
        dot(-70,y,z,1.7,celadon,'Inlay')
    for i,(y,z,k) in enumerate([(13,343,48),(46,324,37),(78,294,33),(102,248,30),(103,203,30),(82,166,29)]):
        feather(-76,y*s,z,radians(s*(28+21*i)),k,9,4.3,brass,False)
    cloud(-70,45*s,296,s,1.15,copper)
    cloud(-72,74*s,264,s,1.12,gilt)
    cloud(-72,79*s,191,s,.82,copper)
    arc([(-69,y*s,z) for y,z in [(16,327),(43,312),(75,286),(77,270),(64,263),(54,271),(59,279),(67,277)]],
        [1.1,1.8,2.3,2.8,3,2.2,1.6,.42],gilt)
    stream([(-61,100*s,218),(-71,131*s,240),(-69,145*s,275),(-69,134*s,301),(-74,137*s,326)],
        [5,11,8,5,.4],river)
for y,z,k in [(0,377,11),(0,359,7),(0,340,5)]:
    star(-75,y,z,3,k,k*1.4,amber,'Inlay')

# Robes use a tiered skirt with a curved hem for the seated posture.
loom([(0,67,96),(7,73,102),(25,73,100),(40,65,93),(58,57,78),(92,43,63),(112,39,49),
      (149,45,58),(175,43,68),(192,38,66),(200,31,47),(207,20,24)],lambda i:value(burnished,.93+.13*sin((i%60)*1.4)),
      'Carving',60,.044,1.2)
for z,rx,ry,h,c,m in [(6,78,106,10,lagoon,'Silk'),(13,76,104,3,gilt,'Bronze'),(19,75,103,6,sienna,'Silk'),
    (24,74,102,3,sun,'Bronze'),(99,46,61,6,gilt,'Bronze'),(107,44,57,12,lapis,'Silk'),
    (115,45,57,4,gilt,'Bronze'),(118,44,55,3,red,'Silk')]:
    band(0,0,z,rx,ry,h,c,m,n=48)
for s in [-1,1]:
    def sh(path):return [(x,y*s,z) for x,y,z in path]
    # Layered drape over the knees with contours embroidered in gold.
    for j in range(6):
        a=.24+j*.238
        arc([(rx*cos(a),s*ry*sin(a),z) for rx,ry,z in [(39,52,109),(47,61,83),(56,74,59),(70,94,27)]],
            [5,7,10,10],nectar if j%2==0 else brass,'Carving',9)
        arc([(rx*cos(a),s*ry*sin(a),z) for rx,ry,z in [(44,57,109),(55,70,83),(67,86,59),(81,105,27)]],
            [1,1.1,1.55,.86],gilt)
    stream(sh([(47,9,109),(56,12,87),(68,14,62),(80,18,33),(81,16,6)]),[7,8,11,12,11],lagoon)
    arc(sh([(28,23,199),(45,21,186),(50,14,167),(49,0,144),(42,-17,118)]),
        [11,9,9,8,7],sienna if s==1 else patina,'Carving',9)
    arc(sh([(38,23,199),(54,21,186),(59,14,167),(58,0,144),(47,-17,118)]),[1,2.1,2.4,2.2,2],gilt)
    for j in range(4):dot(43-j,12*s+j*6*s,106,2.6,ivory,'Lacquer')
    # Volume of the wide sleeve, flowing free from shoulder to hanging rim.
    curves=[(45,18,14,38,87),(53,23,18,35,88),(79,28,24,26,89),
        (112,31,28,15,84),(142,31,32,7,77),(165,29,32,3,68),
        (182,23,29,0,61),(192,15,19,-1,54)]
    loom([(z,r,w,x,s*y) for z,r,w,x,y in curves],lambda i:value(nectar if i%36<21 else brass,.88+.18*sin((i%36)*1.59)),
        'Carving',36,.061,1.95)
    for j in range(4):
        arc(sh([(19,57+6*j,182),(29,73+5*j,149),(43,74+6*j,119),
                (54,75+6*j,84),(59,75+6*j,59)]),[2,2.8,2.67,3,1],
            gilt if j%2 else copper)
    # Shoulder guard, half cape and strips flowing alongside the silhouette.
    for j in range(6):
        feather(28-j*2,s*(34+j*8),191-j*4,radians(s*(154-j*10)),49-j*3,9,4,
            lagoon if j%2 else patina)
    arc(sh([(9,26,206),(24,44,190),(30,61,183),(22,81,175),(3,90,153)]),
        [6,5,4,3,.4],gilt)
    stream(sh([(-6,34,206),(-7,67,194),(-4,89,170),(-3,94,137),(7,109,101),(8,122,89),
              (10,143,92),(7,164,119),(-8,169,148),(-9,151,175),(-3,160,205)]),
        [8,12,11,11,12,9,6,8,9,6,.45],wine)
    stream(sh([(-14,84,166),(-21,112,114),(-18,144,103),(-14,155,83),(-12,141,64),
               (-4,125,53),(9,121,34),(18,131,17),(13,149,13)]),
        [7,11,10,9,6,6,9,6,.45],jade)
    # Arms tilt in and cradle the gold-rimmed water vessel.
    fore=sh([(14,82,122),(32,79,114),(48,66,108),(66,49,108),(78,33,112)])
    arc(fore,[23,25,26,23,15],nectar,'Carving',15)
    for x,y,z,d,col in [(59,57,107,27.1,patina),(63,53,107,25.5,gilt),(67,49,108,23.7,river),(71,45,109,21,gilt)]:
        vec=V((.72,-s*.68,.1))
        org=V((x,y*s,z))
        tube([org-vec*2.3,org+vec*2.3],d,col,'Bronze' if col==gilt else 'Carving',22)
    arc(sh([(47,95,130),(56,89,127),(62,84,117),(67,80,104),(59,76,95)]),
        [1,2.3,2,1.67,.63],ochre)
    cloud(72,62*s,102,s,.63,brass)
    arc(sh([(75,42,110),(81,32,111),(85,24,111),(90,17,114)]),[9.7,8,8.1,6],nectar,'Carving',12)
    for j in range(4):
        arc(sh([(83+j*3.2,24,110),(87+j*3,14,109+j*1.7),
              (92+j*3,6+j*1.25,111+j*2),(94+j*2,4+j*1.9,114+j*2.5)]),
            [2.15,1.93,1.78,1.08],sun,'Carving',7)
    arc(sh([(87,27,113),(94,22,121),(100,15,124)]),[3.3,2.6,1.18],sun,'Carving')
    # Lotus collar drops and shoulder beads.
    festoon(sh([(20,41,201),(43,38,178),(55,30,159),(58,13,150),(58,0,148)]))
    festoon(sh([(26,42,195),(45,44,171),(55,34,150),(56,21,138),(56,0,134)]),1.16)
    festoon(sh([(28,49,189),(40,63,174),(45,86,161),(32,93,167)]),.93)
    for j in range(3):pendant(55-j*2,(19+j*6)*s,151+j*4,10-j*2,.75)
    cloud(66,18*s,68,s,1.02,ochre)
# Blue jewel held separately from the dark seal below.
for z,r,t,c in [(111,13,4,gilt),(117,19,7,lagoon),(122,25,4,brass),(126,26,3,gilt)]:
    band(84,0,z,r,r,t,c,'Bronze' if c!=lagoon else 'Lacquer',n=26)
for i in range(10):
    a=i*tau/10
    arc([(84+cos(a)*r,sin(a)*r,z) for r,z in [(14,115),(25,122),(29,133)]],[4.5,5.6,.34],gilt,'Bronze')
flame_tip(84,0,124,39,sky,'Inlay')
flame_tip(92,0,126,26,mint,'Radiance')
wire(113,19,1.2,copper,x=84)
star(49,0,108,5,14,12,gilt)
star(53,0,108,3,9,8,mint,'Inlay')
water_mark(87,0,43,19)
# An oval, gilt face with softly angled eyelids and elongated eyebrows.
loom([(192,18,19,4),(207,17,18,4),(225,16,17,4),(232,21,22,4)],nectar,'Carving',28)
for z,r,c in [(200,25,gilt),(205,23,patina),(209,21,gilt)]:band(5,0,z,r,r,4.2,c,'Bronze',n=28)
ell((-8,0,260),(39,43,47),night,'Lacquer',32,17)
ell((-18,0,292),(34,42,29),coal,'Lacquer',26,15)
rows=[(218,8,10,21),(221,14,15,17),(229,22,24,13),(239,26,29,10),
      (252,29,32,8),(264,29,32,7),(281,24,28,5),(289,13,20,3)]
loops=[]
for z,rx,ry,x in path4(rows,3):
    rings=[]
    for j in range(44):
        a=j*tau/44
        rings.append((x+rx*cos(a),ry*sin(a),z))
    loops.append(rings)
solid(loops,nectar,'Carving')
for s in [-1,1]:
    def sh(path):return [(x,y*s,z) for x,y,z in path]
    ell((6,32*s,239),(7,5,12),nectar,'Carving',14,8)
    # Eyes, contour lines and lips stay legible in shadow.
    arc(sh([(36.5,5,249),(35,10,247),(32.7,16,247.6),(29,21,250),(26,24,253)]),
        [.43,1.02,1.29,.91,.12],coal,'Lacquer')
    arc(sh([(36.6,6,251),(34.7,12,250),(32.2,17,251),(28,22,254)]),
        [.4,1.5,1.14,.2],sienna,'Lacquer')
    arc(sh([(35.6,7,257),(34.3,12,259),(31,18,260.4),(26,24,260.5)]),
        [.75,1.46,1.15,.27],umber,'Lacquer')
    arc(sh([(35,9,245),(32,15,244.7),(28.5,21,247)]),[.23,.71,.08],sun,'Bronze')
    arc(sh([(11,29,246),(21,35,217),(19,41,203),(10,58,199),(6,61,208)]),
        [8,6.1,4.2,2.7,.67],coal,'Lacquer')
    arc(sh([(23,28,273),(21,38,257),(13,39,236),(9,48,225),(-8,64,227),(-21,64,242),(-20,54,244)]),
        [9,8,7.7,6,5.6,4,.41],night,'Lacquer')
    for j in range(3):
        arc(sh([(18,34+j*2,281),(9,40+j*3,265),(7,42+j*3,243),(-7,55+j*2,235)]),
            [1.87,1.92,1.32,.14],plum if j!=1 else copper,'Carving')
    circ(17,s*35,225,5.1,9.4,1.43,gilt,'Bronze',20)
    dot(18,s*35,234,3.2,pearl,'Lacquer')
    pendant(17,s*35,217,10,.84)
    for i in range(5):
        a=tau*i/5
        ell((19,s*37+6*cos(a),267+6*sin(a)),(3,4,4),gilt,'Bronze',8,5)
    dot(22,s*37,267,4,jade,'Inlay')
arc([(36,0,256),(38,0,245),(39.3,0,240),(36,0,238)],[.61,1.71,2.36,2],sun,'Carving',10)
for s in [-1,1]:
    ell((37,s*2,239),(1.46,1.9,.96),burnished,'Carving',9,5)
    arc([(34.6,0,232),(35,2.8*s,232.7),(33,8*s,232.2)],[1.16,1.29,.12],brick,'Lacquer',9)
ell((35,0,230.5),(1.41,5.6,1.58),dawn,'Lacquer',14,7)
star(36,0,265,1.66,2.61,5.42,red,'Lacquer')
# A raised headdress with two inward-looking birds, beaded combs and
# suspended jade drops. Front silhouette deliberately differs from the puppet.
for z,rx,ry,h,c in [(278,33,43,7,brick),(283,34,43,4,brass),(293,31,41,17,wine),
                     (303,34,45,4,gilt),(308,30,41,5,copper)]:
    band(3,0,z,rx,ry,h,c,'Carving' if c in [wine,brick] else 'Bronze',n=32)
for q in range(13):
    a=(q-6)*.217
    dot(4+32*cos(a),43*sin(a),284,2.41,pearl,'Lacquer')
    if q%2==0:star(4+31*cos(a),42*sin(a),295,3,4,6,jade,'Inlay')
block(-3,0,314,78,135,6,coal,'Lacquer',1.2)
block(-3,0,317,79,138,3.1,gilt,'Bronze',.7)
for s in [-1,1]:
    def sh(path):return [(x,y*s,z) for x,y,z in path]
    for j in range(4):
        y=42+j*8
        pendant(37,s*y,315,32+j*9,1.1)
        pendant(-40,s*y,314,49+j*8,.93)
        dot(36,y*s,317,3.7,gilt)
    for j in range(3):
        arc(sh([(24,38,296-j*6),(19,61,282-j*4),(12,81,294-j*3),(2,91,312-j*3)]),
            [4.6,5.4,3.5,.5],brass if j!=1 else red,'Carving')
    # Phoenix silhouettes in the upper crown.
    ell((15,40*s,331),(7,17,10),burnished,'Bronze',16,8)
    arc(sh([(16,38,329),(17,29,334),(16,27,345),(18,21,351),(18,16,350)]),[6.5,6,4,4,3],gilt)
    dot(20,s*18,348,5.5,brass)
    dot(25,s*17,348,1.65,ink,'Lacquer')
    tube(sh([(20,16,349),(20,11,346),(21,10,343)]),[2.6,1.4,.13],honey,'Bronze',6)
    for j in range(3):
        arc(sh([(19,19,352),(18,26+j*4,357+j*2),(18,30+j*4,354+j*3)]),[1.4,1.18,.28],gilt)
    for j in range(5):
        feather(20,(35+j*3)*s,331,radians(s*(22+14*j)),34-j*2,5.5,3.2,sea if j%2 else gilt,False)
    for j in range(3):
        arc(sh([(11,41,326),(10,58,324+j*5),(10,73,335+j*5),(11,84,334+j*5),(10,88,341+j*4)]),
            [2.9,3,2.1,1.57,.39],gilt if j%2==0 else jade)
    cloud(31,6*s,287,s,.7,brass)
star(35,0,298,6,9,16,brass)
star(41,0,298,3,6,10,river,'Inlay')
for z,r,h,c in [(324,13,11,patina),(330,15,4,gilt),(335,9,6,brick),(340,8,4,brass)]:
    band(12,0,z,r,r,h,c,'Bronze',n=16)
flame_tip(12,0,341,22,river,'Inlay')

# The static core, including the luminous band revealed by the petals.
joint('Throne',(0,0,0))
loom([(0,134,134),(5,146,146),(11,154,154),(19,154,154),(23,148,148),(29,142,142),
      (38,128,128),(45,117,117),(53,108,108),(78,97,97),(97,95,95),(106,102,102),
      (111,108,108),(116,109,109),(124,103,103)],patina,'Carving',64)
for z,r,h,c,m in [(6,147,6,copper,'Bronze'),(13,154,5,lagoon,'Carving'),(21,151,5,gilt,'Bronze'),
        (30,141,6,umber,'Carving'),(41,125,5,copper,'Bronze'),(47,116,4,gilt,'Bronze'),
        (59,106,12,river,'Inlay'),(75,101,19,sea,'Inlay'),(92,97,14,jade,'Inlay'),
        (107,106,5,copper,'Bronze'),(115,110,8,brick,'Carving'),(122,106,4,gilt,'Bronze')]:
    band(0,0,z,r,r,h,c,m,n=48)
for z,r,t,col,m in [(8,151,2,brass,'Bronze'),(16,154,1.5,amber,'Inlay'),(24,148,2,copper,'Bronze'),
    (36,132,2,gilt,'Bronze'),(55,108,1.7,mint,'Radiance'),(102,103,2,mint,'Radiance'),
    (112,110,2.2,gilt,'Bronze'),(120,109,1.71,gilt,'Bronze')]:wire(z,r,t,col,m,n=64)
for j in range(32):
    a=tau*j/32
    def p(r,t,z):return (r*cos(a)-t*sin(a),r*sin(a)+t*cos(a),z)
    dot(*p(154,0,13),3.4,gilt)
    tube([p(r,t,z) for r,t,z in [(147,-10,25),(145,0,29),(133,0,36)]],
        [1,3,1],brass,'Bronze',5)
    tube([p(133,0,36),p(145,0,29),p(147,10,25)],[1,3,1],brass,'Bronze',5)
    if not j%2:
        for u in [-1,1]:
            arc([p(r,t*u,z) for r,t,z in [(106,0,58),(104,9,67),(103,12,78),(99,9,89),(99,0,99)]],
                [1,2.3,2.7,2.21,1],amber,'Inlay',6)
        tube([p(106,0,62),p(104,0,75),p(103,0,80),p(99,0,92)],
             [.5,5,4.7,.16],mint,'Radiance',8)

# Single hinged petal. The local X-positive convex side faces the player
# when closed. Opening exposes the much paler inner face from above.
joint('Petal',(0,0,0))
prof=list(path4([(0,0,30,4),(12,6,42,6),(36,11,52,7),(62,10,52,7),(85,6,46,6),
                 (103,-1,34,5),(121,-14,17,3.1),(138,-29,.8,.34)],3))
def leaf(row,angle):
    z,x,w,d=row
    y=w*sin(angle)
    return (x+d*cos(angle)-y*y/270,y,z)
def glaze(q):
    x=cos((q%24+.5)*tau/24)
    t=min(1,q/(24*len(prof)))
    return value((night if x>.58 else lapis) if x>=0 else (sea if x>-.6 else celadon),.83+t*.24)
solid([[leaf(row,i*tau/24) for i in range(24)] for row in prof],glaze,'Carving')
for s in [-1,1]:
    tube([leaf(row,s*pi/2) for row in prof],[1.9-j*.041 for j in range(len(prof))],gilt,'Bronze',6)
    tube([leaf(row,s*1.23) for row in prof],1.18,ochre,'Bronze',6)
    for k in [0,1,2]:
        inds=range(3+k*4,13+k*3)
        path=[]
        for i in inds:
            t=(i-inds.start)/(inds.stop-inds.start-1)
            path.append(leaf(prof[i],s*(.06+1.32*t)))
        tube(path,[.55+1.14*sin(i*pi/(len(path)-1)) for i in range(len(path))],jade,'Carving',5)
    for k in [0,1,2]:
        inds=range(2+k*4,11+k*4)
        tube([leaf(prof[i],pi+s*.145*(i-inds.start)) for i in inds],.81,cream,'Inlay',5)
for a,c,r in [(0,copper,2.5),(pi,honey,1.44)]:
    tube([leaf(row,a) for row in prof],r,c,'Bronze',7)
arc([(16,0,50),(18,0,64),(13,0,81),(6,0,96),(-7,0,114),(-17,0,127)],
    [.76,2.6,3,2.3,1.6,.17],gilt)
star(13,0,82,6,8,14,ochre)
star(18,0,82,4,4.6,9,dawn,'Inlay')

# Rigid lock ring has the same origin as the throne. It disappears on
# an open window so no part of a rotating petal clips its rim.
joint('Lock',(0,0,0))
for z,r,t,c,m in [(73,144,2.2,copper,'Bronze'),(78,146,1.31,flame,'Radiance'),
                   (83,144,2.2,gilt,'Bronze')]:wire(z,r,t,c,m,n=72)
for j in range(8):
    a=tau*j/8
    def p(r,y,z):return (r*cos(a)-y*sin(a),r*sin(a)+y*cos(a),z)
    tube([p(141,0,78),p(149,0,78)],16.4,plum,'Carving',12)
    for rad,t,c in [(16,1.7,gilt),(12,1.1,coral)]:
        tube([p(150,rad*cos(q*tau/20),78+rad*sin(q*tau/20)) for q in range(21)],t,c,
             'Bronze' if c==gilt else 'Inlay',6,True)
    tube([p(151,t,z) for t,z in [(-7,78),(0,68),(7,78),(0,88),(-7,78)]],1.8,flame,'Radiance',6,True)
    dot(*p(151,0,78),3.2,amber,'Radiance')
    for s in [-1,1]:
        tube([p(r,s*y,z) for r,y,z in [(147,16,78),(145,26,84),(140,35,78),(139,42,78)]],1.2,ochre,'Bronze',6)
        dot(*p(142,27*s,78),2.8,gilt)

# Violet-black spring with asymmetrical sweeping curls. A clear arc remains
# in front of the lotus so its closing seal can be read at normal camera height.
joint('Silt',(0,0,0))
for radius,thick,z,k in [(170,13,13,5),(188,7,9,7),(202,4,7,8)]:
    pts=[]
    for i in range(87):
        a=i*tau/86
        r=radius+6*sin(k*a)+3.6*cos(9*a)
        pts.append((r*cos(a),r*sin(a),z+3*sin(7*a)))
    tube(pts,[thick*(.84+.18*sin(5*i*tau/86)) for i in range(87)],shale,'Lacquer',9,True)
for j in range(8):
    a=(j+.5)*tau/8
    # Tallest tendrils curve up at the sides, shorter ones skim the water.
    lift=[.31,.96,1,.74,.74,1,.96,.31][j]
    s=1 if j%2 else -1
    def p(r,t,z):return (r*cos(a)-t*s*sin(a),r*sin(a)+t*s*cos(a),14+z*lift)
    points=[p(r,t,z) for r,t,z in [(121,-44,5),(161,-31,13),(188,-10,32),(203,3,64),
        (216,11,101),(224,-8,125),(226,-37,119),(225,-44,97),(221,-29,86),(217,-21,97)]]
    widths=[14,19,16,13,10,7.5,5.6,3.3,1.55,.21]
    arc(points,widths,shale,'Lacquer',11)
    for k in [-1,1]:
        arc([(x+r*cos(a)*.92-sin(a)*r*k*.27,y+r*sin(a)*.92+cos(a)*r*k*.27,z+r*.29)
             for (x,y,z),r in zip(points,widths)],[r*.102 for r in widths],violet if k<0 else plum,'Lacquer',5)
    for m in range(3):
        far=211+rng.uniform(0,15)
        r=rng.uniform(2.1,5.7)
        dot(*p(far,32+m*7,63+17*m),r,plum if m%2 else violet,'Lacquer')
        dot(*p(far+1.7,32+m*7,65+17*m),r*.38,ghost,'Inlay')
    arc([p(r,t,z) for r,t,z in [(158,21,3),(179,42,14),(188,65,17),(199,82,23),(199,76,31)]],
        [8,7,4.3,2.9,.28],violet,'Lacquer',7)
    dot(*p(199,76,36),1.94,ghost,'Inlay')

# Centre the seated figure on the lotus. The lock is world-aligned by
# design. The petal stays local to the hinge at the base of its midrib.
mire=parts["Silt"][2]
mx,my,mz=zip(*mire)
shift=((max(mx)+min(mx))*.5,(max(my)+min(my))*.5,min(mz))
mire[:]=[tuple(v-s for v,s in zip(pt,shift)) for pt in mire]
verts=parts['YiJiang'][2]
xs,ys,zs=zip(*verts)
x0,y0,z0=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs)
scale=340/(max(ys)-min(ys))
height=390/(max(zs)-min(zs))
verts[:]=[((x-x0)*scale,(y-y0)*scale,(z-z0)*height) for x,y,z in verts]
manifest,objects=export_meshes('SM_',out)
assert set(manifest)=={'SM_YiJiang','SM_Throne','SM_Lock','SM_Silt','SM_Petal'}
for name,item in manifest.items():print('SANCTUM_MESH',name,item['triangles'],item['bounds'])
body=objects['YiJiang']
body.location=(0,0,114)
petals=[objects['Petal']]
for i in range(1,8):
    obj=objects['Petal'].copy()
    scene.collection.objects.link(obj)
    petals.append(obj)
def open_seat(amount):
    objects['Lock'].hide_render=amount>0
    for i,p in enumerate(petals):
        a=tau*i/8
        p.location=(124*cos(a),-124*sin(a),42)
        p.rotation_euler=(0,radians(66)*amount,-a)
open_seat(0)
scene.world=b.data.worlds.new('Above the spring')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.061,.08,.108,1)
for pt,energy,rgb in [((170,104,197),4.4,(1,.82,.56)),((164,-226,32),1.94,(.50,.85,1)),((-165,-86,125),4.4,(1,.65,.32))]:
    b.ops.object.light_add(type='SUN',location=pt)
    light=b.context.object
    light.rotation_euler=(-V(pt)).to_track_quat('-Z','Y').to_euler()
    light.data.energy=energy
    light.data.color=rgb
    light.data.angle=radians(16)
b.ops.object.camera_add(location=(1210,152,473))
cam=scene.camera=b.context.object
cam.rotation_euler=(V((0,0,239))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=681
cam.data.clip_end=9000
scene.render.resolution_x=1380
scene.render.resolution_y=1220
scene.cycles.samples=5
scene.cycles.max_bounces=3
scene.render.filepath='//Sanctum.png'
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=651
            v.region_3d.view_location=(0,0,240)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Sanctum.blend'
    assert not dest.exists(),'Preserve existing artist edits. Use a fresh target.'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if '--preview' in sys.argv:
    b.ops.mesh.primitive_plane_add(size=30000,location=(0,0,-2))
    b.context.object.data.materials.append(b.data.materials.new('Spring mirror'))
    floor=b.context.object.data.materials[0]
    floor.use_nodes=True
    bs=floor.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.008,.017,.027,1)
    bs.inputs['Roughness'].default_value=.245
    bs.inputs['Metallic'].default_value=.56
    scene.render.filepath=str(out/'Sanctum.png')
    b.ops.render.render(write_still=True)
    open_seat(1)
    cam.location=(1200,-352,770)
    cam.rotation_euler=(V((0,0,222))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=687
    scene.render.filepath=str(out/'Bloom.png')
    b.ops.render.render(write_still=True)
