"""Water palace spirit bestiary, carved architecture and machinery.
Blender -b --factory-startup --python-exit-code 1 -P Tools/grotto.py -- --preview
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
out=root/'Saved/Grotto'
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

# Amphibian silhouette with flattened jaws, loose lateral folds, tubercles
# and a high tail compressed from side to side. Local nose faces +X.
joint('Newt',(0,0,0))
stations=[(-240,29,1,4,-17),(-226,29,4,15,-6),(-202,29,8,25,11),(-181,32,13,29,16),
    (-153,36,22,32,10),(-123,39,31,37,3),(-88,42,42,40,0),(-40,49,52,46,0),
    (6,52,56,49,0),(48,51,52,47,0),(84,48,55,44,0),(105,47,61,42,0),
    (136,46,72,40,0),(165,44,72,38,0),(194,42,65,33,0),(220,41,48,26,0),
    (234,42,29,17,0),(240,43,6,5,0)]
profile=[]
for i in range(len(stations)-1):
    a,b0,d,e=[V(stations[j][:4]) for j in [max(0,i-1),i,i+1,min(len(stations)-1,i+2)]]
    for k in range(4):
        t=k/4
        q=(2*b0+(d-a)*t+(2*a-5*b0+4*d-e)*t**2+(-a+3*b0-3*d+e)*t**3)*.5
        profile.append((*q,(1-t)*stations[i][4]+t*stations[i+1][4]))
profile.append(stations[-1])

def body(row,a,f=1):
    x,z,w,h,y=row
    f*=1+.014*sin(x*.16+9*a)*sin(2*a)**2+.008*cos(a*15)
    return (x,y+w*f*cos(a),z+h*f*sin(a))
def skin(i):
    a=(i%48+.5)*tau/48
    x=profile[min(len(profile)-1,i//48)][0]
    t=sin(a)
    s=.95+.15*sin(11*a+x*.13)+.08*cos(31*a+x*.29)
    return value(midnight if t>.71 else lagoon if t>-.18 else reef if t>-.58 else fog,s)
solid([[body(row,i*tau/48) for i in range(48)] for row in profile],skin,'Lacquer')
for side in (-1,1):
    # Raised warty spots run with the lateral line.
    for k in range(10,len(profile)-6):
        for j in range(2):
            a=rng.uniform(.12,1.34)
            p=body(profile[k],a if side==1 else pi-a,.994)
            r=rng.uniform(1.2,3.5)
            ell(p,(r*1.3,r,r),rng.choice([reef,sea,lagoon,midnight,sea]),'Lacquer',8,5)
    for angle,col,r in [(0,reef,4.1),(.13,sea,1.7),(-.18,reef,2.8),(.53,mint,1.05)]:
        path=[]
        for k in range(6,len(profile)-12):
            a=angle+sin(k*.78)*.06
            path.append(body(profile[k],a if side==1 else pi-a,1.004))
        tube(path,[min(1,j*.17,(len(path)-j)*.18)*r for j in range(len(path))],col,'Inlay' if angle>.3 else 'Lacquer',7)
    # Four fore-toes, five hind-toes. Soft limbs bend out to the wet floor.
    for front in [False,True]:
        shoulder=83 if front else -69
        dx=1 if front else -1
        toe_x=shoulder+dx*7
        leg=[(shoulder,side*30,43),(shoulder-dx*21,side*61,32),
             (shoulder-dx*25,side*82,23),(shoulder-dx*10,side*99,14),(toe_x,side*110,9)]
        arc(leg,[22,19,16,13,8],lagoon,'Lacquer',14)
        arc([(x,y,h+dh) for (x,y,h),dh in zip(leg,[19,19,16,13,7])],[.4,3.2,3,2.8,.6],sea,'Lacquer')
        ell((toe_x,side*111,8.5),(18,12,8.5),reef,'Lacquer',18,8)
        n=4 if front else 5
        for j in range(n):
            v=(j-(n-1)/2)*.5
            tip=(toe_x+v*33+dx*8,side*(141-abs(v)*13),5)
            arc([(toe_x+v*10,side*109,9),(toe_x+v*23+dx*6,side*(125-abs(v)*6),6),tip],
                [5.5,4.8,3.2],sea,'Lacquer')
            ell(tip,(4.2,4.1,3.3),fog,'Lacquer',9,6)
    # Short dark eyes lie under a milky crescent of copper.
    def flank(a):return [(x,side*y,z) for x,y,z in a]
    ell((175,side*53,63),(22,14,12),reef,'Lacquer',22,10)
    ell((184,side*57,65),(9,9,8),ink,'Lacquer',20,12)
    arc(flank([(168,63,65),(177,63,73),(188,59,72),(193,54,66)]),[1,2.6,2,1],copper)
    arc(flank([(181,65,66),(189,64,67),(193,56,66)]),[.5,1.5,.8],mint,'Radiance')
    ell((218,side*26,61),(7,5.4,3.3),ink,'Lacquer',12,7)
    arc(flank([(210,25,62),(217,28,64),(223,27,60)]),[.5,1.3,.4],sea,'Lacquer')
    lip=[(238,0,39),(235,22,38),(222,45,37),(202,60,36),(168,72,38),(151,74,43)]
    arc(flank(lip),[2.7,2.5,2.6,2.8,3,1],ink,'Lacquer')
    arc(flank([(x-1,y-.6,z-4.5) for x,y,z in lip]),[2.1,2.3,3,3.5,2.5,.2],celadon,'Lacquer')
    for j in range(3):
        arc(flank([(153-j*14,30,76),(147-j*15,58,65),(141-j*13,74-j*4,42),
                   (139-j*13,70-j*4,29)]),[.2,2.6,3.4,.35],sea if j else copper,'Carving')
    # Bands anchored around back medallion.
    for sx in [-1,1]:
        arc(flank([(37*sx,25,98),(50*sx,40,84),(67*sx,53,57),(78*sx,48,39)]),
            [6,6,6,3],clay)
        arc(flank([(37*sx,25,103),(50*sx,43,88),(67*sx,58,57),(78*sx,51,39)]),
            [2.1,2.4,2.2,1],gilt)
# Spiral bronze sump seal. Radial pins encircle three raised wave marks.
for z,r,h,c,m in [(96,49,14,clay,'Carving'),(104,47,7,copper,'Bronze'),(109,43,6,patina,'Carving'),
                   (113,34,6,gilt,'Bronze'),(117,30,4,midnight,'Lacquer')]:
    band(0,0,z,r,r,h,c,m,n=48)
for rz,r,w,c in [(108,45,1.4,gilt),(113,38,1.8,ochre),(119,29,1.3,mint)]:
    wire(rz,r,w,c,'Inlay' if c==mint else 'Bronze')
for j in range(12):
    a=j*tau/12
    ell((39*cos(a),39*sin(a),113),(3.5,3.5,3),gilt,'Bronze',10,6)
for j in [-1,0,1]:
    tube([(8*j+2.1*cos(v*.21),v,121) for v in range(-21,22,2)],1.6,mint,'Radiance',6)
arc([(-15,0,119),(-14,0,130),(0,0,136),(14,0,130),(15,0,119)],4.2,gilt)
# Tail keel edged with a luminous thread.
tube([body(row,pi/2) for row in profile[:24]],[min(5,.4+i*.7,(24-i)*.84) for i in range(24)],sea,'Lacquer')
tube([body(row,pi/2,1.116) for row in profile[2:20]],1.12,mint,'Inlay')

# Pale eyeless listener, blindfold and trailing ribbons resembling rain.
joint('Shade',(0,0,0))
loom([(34,10,12,-7),(57,16,17,-6),(72,16,15,-5),(105,17,29,-4),(117,16,28),(128,9,12)],midnight,'Silk',32,.052,1)
ell((7,0,139),(15,17,21),patina,'Lacquer')
ell((16,0,137),(10,13,17),fog,'Carving')
for z in [140,144,148]:
    braid(10,0,z,17,18,3.2,obsidian,'Silk',dz=2.4,n=32)
for z in [137,151]:
    braid(10,0,z,17,18,1.1,copper,'Bronze',dz=2.4,n=32)
for s in [-1,1]:
    arc([(24,6*s,138),(24,7*s,132),(21,7*s,124),(23,7*s,120)],[1.45,1,.6,.1],mint,'Radiance')
    arc([(6,13*s,139),(-9,27*s,143),(-17,34*s,159),(-15,29*s,167)],[5.3,4.4,2,.2],sea,'Carving')
    arc([(-2,16*s,112),(0,30*s,104),(3,41*s,80),(13,39*s,63),(24,33*s,57)],[12,11,8,6,4],reef,'Silk',10)
    for i in range(4):
        arc([(23,(31+i)*s,57),(29,(29+i*2)*s,52),(37,(28+i*2)*s,48-i)],[2.4,1.5,.3],fog,'Lacquer')
    arc([(-4,26*s,118),(8,21*s,108),(17,12*s,100),(17,0,91)],2,copper)
    for i in range(3):
        arc([(-4,23*s,110-i*6),(-7,37*s,100-i*6),(-16,41*s,90-i*7),(-23,39*s,69-i*8)],
            [6,5,4,.3],sea if i==0 else lagoon,'Silk')
for i in range(14):
    a=tau*i/14
    r=10 if i%2 else 13
    h=(i%3)*7
    pts=[(-4+14*cos(a),15*sin(a),80),(-6+13*cos(a),16*sin(a),60),(-9+19*cos(a),23*sin(a),41),
        (-14+18*cos(a+.64),21*sin(a+.64),21+h*.4),(-4+12*cos(a+1),15*sin(a+1),h+.3)]
    arc(pts,[5,7,r*.53,3,.14],reef if i%2 else lagoon,'Silk')
    if i%2==0:arc([(x+5*cos(a),y+6*sin(a),z+1) for x,y,z in pts],[1,1,1,.8,.1],mint,'Inlay')
circ(18,0,93,10,10,1.6,ochre)
flame_tip(19,0,86,15,mint,'Radiance')
flame_tip(5,0,153,17,mint)

# Backward-leaning cloaked silhouette carrying an alarm bell and a forked yoke.
joint('Chime',(0,0,0))
for i in range(10):
    a=tau*i/10
    lane=[(10+14*cos(a),20*sin(a),78),(15+16*cos(a),19*sin(a),56),
          (6+20*cos(a+.36),24*sin(a+.36),27),(8+16*cos(a-1),14*sin(a-1),.5+8*(i%3))]
    arc(lane,[6,8,6,.26],brick if i%2 else patina,'Silk')
    if i%2:arc([(x+6*cos(a),y+6*sin(a),z+.5) for x,y,z in lane],[.6,1.4,1,.2],ochre)
loom([(39,18,21,14),(77,21,20,17),(104,20,24,12),(118,19,25,14),(127,11,13,21)],patina,'Silk',32,.053,1)
for i in range(3):
    braid(14,0,71+5*i,22,21,3,clay if i else copper,'Carving',dz=3)
ell((25,0,135),(15,16,17),lagoon,'Carving')
ell((33,0,132),(11,11,13),obsidian,'Lacquer')
for s in [-1,1]:
    arc([(44,2*s,131),(43,6*s,133),(40,10*s,135)],[.8,1.5,.4],flame,'Radiance')
    arc([(12,17*s,112),(16,32*s,107),(31,33*s,86),(41,24*s,103),(40,16*s,113)],
        [12,12,9,8,4],clay,'Silk',10)
    arc([(2,20*s,119),(16,28*s,121),(34,14*s,113),(37,0,95)],2,ochre)
    for i in range(3):
        arc([(15,22*s,118-i*4),(31,21*s,109-i*3),(34,9*s,101-i*4)],
            [3.2,3.5,.6],reef if i else gilt,'Carving')
    for i in range(4):
        ell((42-i*.6,16*s,107+i*2.8),(5,4,1.66),fog,'Lacquer',10,5)
# Wide rain hat with gilt finial and stitched ribs.
loom([(142,26,31,24),(145,27,32,24),(150,20,23,24),(161,7,8,24),(163,3,4,24)],brick,'Carving',36)
braid(24,0,144,27,32,1.5,ochre,'Bronze')
for i in range(12):
    a=i*tau/12
    tube([(24+rx*cos(a),ry*sin(a),z) for rx,ry,z in [(27,32,145),(20,23,151),(6,7,162)]],.83,copper,'Bronze',6)
ell((24,0,164),(4,4,5),gilt,'Bronze',12,7)
# Alarm bell with alternating scallops, raised bosses, emitter slots and hanger.
loom([(54,28,34,-32),(56,32,37,-32),(64,29,34,-32),(73,25,30,-32),
      (94,22,26,-32),(118,21,24,-32),(130,18,21,-32),(137,10,12,-32)],patina,'Carving',48,.009)
for z,rx,ry,r,c,m in [(55,32,37,2.2,ochre,'Bronze'),(61,31,36,1.1,gilt,'Bronze'),
    (67,28,33,1.4,flame,'Radiance'),(77,25,30,1.5,copper,'Bronze'),(102,22,26,2,gilt,'Bronze'),
    (120,21,24,1.4,copper,'Bronze'),(131,18,20,1.1,ochre,'Bronze'),(137,11,12,1.6,ochre,'Bronze')]:
    braid(-32,0,z,rx,ry,r,c,m,n=44)
for i in range(16):
    a=tau*i/16
    ell((-32+22*cos(a),26*sin(a),110),(2.7,2.7,3.5),gilt,'Bronze',9,6)
    tube([(-32+rx*cos(a),ry*sin(a),z) for rx,ry,z in [(25,30,77),(24,28,88),(22,26,101)]],
        1.6 if i%2 else 1,flame if i%2 else copper,'Inlay' if i%2 else 'Bronze',6)
ell((-32,0,53),(13,13,15),ochre,'Bronze')
for s in [-1,1]:
    arc([(-34,0,138),(-29,24*s,153),(-15,37*s,139),(21,26*s,124),(39,17*s,111)],
        [4.5,4.5,4.5,3.3,2],gilt)
    arc([(-28,27*s,151),(-32,37*s,154),(-39,43*s,171),(-38,42*s,179)],
        [5.4,5,3.4,.3],copper)
    arc([(-32,37*s,154),(-36,44*s,142),(-25,50*s,116),(-42,57*s,97)],
        [3.4,4.4,2.7,.2],red,'Silk')
circ(-32,0,149,12,14,2.1,copper)
flame_tip(-32,0,153,32,flame,'Radiance')

# Twin-rimmed lift wheel. Spokes and buckets are laid out radially on the YZ plane.
joint('Pump',(0,0,0))
for z,d,w,h,c in [(5,111,175,10,dark),(13,108,169,8,stone),(20,105,164,6,copper),(26,101,160,6,patina)]:
    block(0,0,z,d,w,h,c,'Stone' if z<20 else 'Carving')
for s in [-1,1]:
    for i in [-1,1]:
        x=s*37
        y=72*i
        arc([(x,y,22),(x,y*.89,58),(x,y*.24,121),(x,0,129)],9,clay,'Carving',10)
        arc([(x+s*8,y,25),(x+s*8,y*.8,63),(x+s*8,y*.19,124)],1.8,copper)
        for z,k in [(27,13),(34,11)]:
            band(x,y,z,k,k,4,ochre,'Bronze',n=10)
    for r,w,c,m in [(86,5.2,clay,'Carving'),(90,2,copper,'Bronze'),(79,4.6,patina,'Carving'),
                    (75,1.4,gilt,'Bronze'),(65,2,copper,'Bronze'),(63,1,mint,'Inlay'),(28,3,gilt,'Bronze')]:
        circ(18*s,0,126,r,r,w,c,m,72)
    studs(23*s,0,126,85,24,2.3,gilt)
for j in range(16):
    a=tau*j/16
    def radial(x,r,t):return (x,r*cos(a)-t*sin(a),126+r*sin(a)+t*cos(a))
    block(*radial(0,85,0),43,19,7,reef,'Carving',1.2,a+.26)
    block(*radial(0,93,2),45,3.2,10,copper,'Bronze',.7,a+.26)
    if j%2:continue
    block(*radial(0,45,0),20,63,10,clay,'Carving',1,a)
    for s in [-1,1]:
        block(*radial(11*s,44,0),4,61,4,ochre,'Bronze',.54,a)
        arc([radial(11*s,25,0),radial(12*s,37,10),radial(13*s,46,12),
             radial(11*s,54,9),radial(11*s,51,5)], [2,2.5,2,1.5,.55],sea,'Carving')
        for r in [32,58,70]:
            ell(radial(14*s,r,0),(2.1,2,2),gilt,'Bronze',9,6)
tube([(-48,0,126),(48,0,126)],17,patina,'Carving',32)
for s in [-1,1]:
    tube([(42*s,0,126),(51*s,0,126)],26,patina,'Carving',36)
    water_mark(52*s,0,126,24,s)
    circ(53*s,0,126,25,25,.9,mint,'Radiance')
    for i in [-1,1]:
        a=tau*i/9
        tube([(47*s,20*i,126),(50*s,25*i,126),(55*s,36*i,126+12*i)],3,copper,'Bronze')
        ell((55*s,36*i,126+12*i),(4.1,4.1,4.1),gilt,'Bronze',12,6)

# Ritual measuring bowl. A hollow inner gold rim holds a turquoise water surface.
joint('Cup',(0,0,0))
loom([(0,27,27),(4,27,27),(7,25,25),(12,19,19),(22,14,14),(26,19,19),(28,23,23),
      (31,26,26),(40,33,33),(56,41,41),(66,43,43),(69,45,45),(73,45,45),
      (73,41,41),(69,40,40),(53,36,36),(29,16,16)],patina,'Carving',48)
for z,r,w,c in [(3,27,1.6,gilt),(8,24,1.4,ochre),(20,15,2.1,copper),(26,20,1.5,gilt),
    (32,27,1.2,ochre),(38,32,1.2,gilt),(63,43,1.5,gilt),(68,45,1.6,copper),(71,45,1.7,gilt)]:
    wire(z,r,w,c)
for i in range(16):
    a=tau*i/16
    def petal(r,z,dx=0):return (r*cos(a+dx),r*sin(a+dx),z)
    tube([petal(r,z,k) for r,z,k in [(33,39,0),(37,46,-.113),(41,54,-.089),
        (43,61,0),(41,54,.089),(37,46,.113),(33,39,0)]],.8,ochre,'Bronze',6,True)
    ell(petal(39,50),(2.15,2.15,2.38),jade if i%2 else mint,'Inlay',9,5)
band(0,0,66,40.3,40.3,1.5,jade,'Lacquer',n=48)
wire(67,27,.62,mint,'Inlay')
wire(67,18,.45,mint,'Inlay')
wire(67,11,.39,celadon,'Inlay')

# Lantern housing inspired by a stone pagoda, with a ridged upturned roof.
joint('Lamp',(0,0,0))
for z,w,h,c in [(4,64,8,dark),(10,61,4,trim),(16,55,8,stone),(22,49,4,copper),
        (27,42,6,patina),(58,33,56,stone),(85,42,6,patina),(90,50,4,trim),(94,60,4,copper),
        (98,64,4,stone),(118,45,36,amber),(137,61,4,copper)]:
    block(0,0,z,w,w,h,c,'Radiance' if c==amber else 'Stone' if c in [stone,trim,dark] else 'Carving')
for s in (-1,1):
    for t in (-1,1):
        block(24*s,24*t,117,6,6,37,patina,'Carving')
        block(24*s,8*t,117,3,3,35,clay,'Carving')
        block(8*t,24*s,117,3,3,35,clay,'Carving')
        block(15*s,15*t,56,4,4,51,dark)
    water_mark(17*s,0,58,13,s)
for z in [105,129]:
    for s in (-1,1):
        block(24*s,0,z,3,51,3,copper,'Bronze')
        block(0,24*s,z,51,3,3,copper,'Bronze')
ribs=[(137,34,5),(141,35,5),(145,25,3),(151,15,2),(158,6,.5)]
solid([[(s*w,t*w,z+r) for s,t,r in [(-1,-1,h),(0,-1,0),(1,-1,h),(1,0,0),
        (1,1,h),(0,1,0),(-1,1,h),(-1,0,0)]] for z,w,h in ribs],dark,'Stone')
for s in (-1,1):
    for t in (-1,1):
        arc([(s*w,t*w,z+h) for z,w,h in ribs[1:]],1.9,ochre)
        arc([(29*s,29*t,143),(36*s,36*t,146),(41*s,41*t,151)],[3,2,.5],copper)
        for v in [-.74,-.36,0,.36,.74]:
            tube([(w*s,w*v,z+h*abs(v)) if t==1 else (w*v,w*s,z+h*abs(v)) for z,w,h in ribs[1:]],1,stone,'Stone',6)
band(0,0,158,7,7,4,copper,'Bronze',n=12)
flame_tip(0,0,159,11,gilt,'Bronze')

# An oblong stele. Brass linework rises from rolling water to a misty
# mountain and the pearl of the spring. Depth remains below 52 cm.
def cloud(x,y,z,k,s,c):
    path=[(0,0),(10,9),(26,10),(40,6),(51,14),(49,28),(39,32),(31,25),(37,19),(41,21)]
    arc([(x,y+s*v*k,z+h*k) for v,h in path],[k*r for r in [.45,1.6,2.2,2.6,3,3,3,2.4,1.6,.4]],c)
    arc([(x,y+s*v*k,z+h*k) for v,h in [(14,0),(27,-2),(49,-3),(62,3),(66,13)]],
        [k*r for r in [.2,1.1,1.6,1.1,.15]],c)
def border(x,y,z,w,h,d,t,c,m):
    block(x,y,z,d,w,t,c,m)
    block(x,y,h,d,w,t,c,m)
    for s in [-1,1]:
        block(x,y+s*(w-t)/2,(z+h)/2,d,t,h-z,c,m)
joint('Stele',(0,0,0))
block(-5,0,210,34,370,420,stone,'Stone',4)
block(11,0,210,7,342,392,dark)
block(15,0,210,3,309,356,patina,'Carving')
border(15,0,12,345,408,12,10,trim,'Stone')
border(17,0,27,315,393,6,5,copper,'Bronze')
border(17,0,33,305,387,4,2,gilt,'Bronze')
for s in [-1,1]:
    for z in [16,404]:
        block(21,167*s,z,6,20,20,copper,'Bronze',1,pi/4)
        ell((25,167*s,z),(3,4,4),gilt,'Bronze',10,5)
for j in range(8):
    h=45+12*j
    tube([(18,-143+i*3.25,h+5*sin(i*.26+j*.43)+2*cos(i*.15)) for i in range(89)],1.3 if j%3 else 2.1,
        [reef,sea,gilt,sea,celadon][j%5],'Carving',6)
for s in [-1,1]:
    for j in range(2):
        cloud(19,18*s,124+j*41,1.23+j*.6,s,ochre if j==0 else sea)
    cloud(19,81*s,307,.94,s,gilt)
    cloud(19,51*s,346,.77,s,sea)
    for j in range(4):
        q=[(0,248),(24,208),(33,215),(50,174),(78,190),(93,164),(112,185),(141,148)]
        tube([(18,s*y,h-10*j) for y,h in q],2.7 if not j else 1.2,gilt if not j else jade,'Carving',7)
    for r in [98,114,135]:
        tube([(19,s*r*cos(a),268+r*.72*sin(a)) for a in [i*.04 for i in range(-12,30)]],1.04,
            sea if r!=114 else copper,'Carving',6)
water_mark(19,0,289,58,1)
studs(19,0,289,70,24,2.1,gilt)
for i in range(12):
    a=tau*i/12
    block(19,0+81*cos(a),289+81*sin(a),4,10,6,mint if i%3==0 else copper,'Inlay' if i%3==0 else 'Bronze',1,a)

# Rows of stone drums, a lifted lintel, striated copper bands, silk lanterns
# under the outer eaves and carved cloud returns. Traversable aperture 460 x 420.
joint('Arch',(0,0,0))
for side in [-1,1]:
    y=270*side
    for z,w,d,h,c in [(9,80,112,18,dark),(21,78,109,6,trim),(30,74,103,12,stone),
        (39,68,97,6,copper),(50,64,94,16,patina),(60,61,87,4,gilt),
        (75,57,81,26,stone),(93,59,85,10,dark),(102,64,89,8,trim),
        (210,58,81,208,patina),(319,63,85,10,trim),(339,59,81,30,stone),
        (359,63,85,10,dark),(367,69,89,6,copper),(378,70,91,16,patina),(391,75,96,10,trim),
        (408,80,105,24,stone)]:
        block(0,y,z,d,w,h,c,'Stone' if c in [stone,trim,dark] else 'Bronze' if c in [copper,gilt] else 'Carving',2.1)
    for s in [-1,1]:
        block(40*s,y,210,8,40,193,dark)
        border(44*s,y,116,39,304,5,3,ochre,'Bronze')
        block(44*s,y,210,4,27,129,reef,'Carving',1.5)
        for z in [137,283]:
            block(46*s,y,z,5,18,18,ochre,'Bronze',1,pi/4)
            ell((49*s,y,z),(3,4,4),mint,'Inlay',9,6)
        for flip in [-1,1]:
            tube([(47*s,y+v,210+flip*h) for v,h in [(0,56),(8,41),(8,24),(0,18),(-8,24),(-8,41),(0,56)]],
                1.3,copper,'Bronze',6,True)
            arc([(47*s,y,210+flip*h) for h in [33,44,53,69]],1,mint,'Inlay')
            block(39*s,y+24*flip,210,7,4,205,stone)
            block(47*s,y+24*flip,378,4,8,8,gilt,'Bronze',1,pi/4)
        water_mark(47*s,y,210,15,s)
        for z in [46,55,373,384]:
            block(46*s,y,z,4,66,2,ochre,'Bronze')
        for y0 in [-15,0,15]:
            ell((49*s,y+y0,378),(4,4,4),copper,'Bronze',10,5)
        for z in [75,339]:
            block(41*s,y,z,4,20,20,patina,'Carving',1,pi/4)
            block(44*s,y,z,3,13,13,copper,'Bronze',1,pi/4)
    for z in [80,208,341]:
        block(0,y-side*29,z,52,4,21,stone)
        block(0,y-side*32,z,40,3,12,copper,'Bronze')
for z,d,w,h,c in [(426,89,596,12,dark),(436,98,610,8,trim),(464,82,590,48,patina),
                 (491,90,604,6,copper),(500,105,616,12,stone),(511,114,620,10,dark)]:
    block(0,0,z,d,w,h,c,'Stone' if c in [stone,trim,dark] else 'Carving',2)
for s in [-1,1]:
    for z in [445,483]:
        block(42*s,0,z,7,589,3,ochre,'Bronze')
    for j in [-1,1]:
        for k in range(4):
            cloud(44*s,(49+60*k)*j,453,.77,j,ochre if k%2==0 else sea)
            ell((45*s,(78+60*k)*j,449),(2,2,2),mint,'Inlay',9,5)
    for i in range(-9,10):
        block(56*s,i*32,500,9,12,10,trim)
    block(47*s,0,466,14,82,55,dark)
    block(54*s,0,466,5,79,51,copper,'Bronze')
    block(56*s,0,466,6,70,45,patina,'Carving')
    water_mark(60*s,0,466,22,s)
    circ(61*s,0,466,24,24,1.1,mint,'Inlay')
    for j in [-1,1]:
        x=s*75
        y=j*266
        block(s*58,y,417,53,14,9,copper,'Bronze')
        tube([(x,y,417),(x,y,392)],2,clay,'Carving')
        ell((x,y,375),(18,18,22),amber,'Radiance',20,10)
        for z in [394,356]:
            band(x,y,z,13,13,5,copper,'Bronze',n=14)
        for i in range(8):
            a=i*tau/8
            arc([(x+r*cos(a),y+r*sin(a),375+v) for r,v in [(12,19),(17,10),(19,0),(17,-10),(12,-19)]],
                1.1,clay)
        for i in range(-2,3):
            tube([(x,y+i,354),(x,y+i*2,331-abs(i)*3)],1.1,red,'Silk',5)

# Centre every runtime pivot on its exact footprint, including small
# asymmetries introduced by surface ornament and the Chime's carrying yoke.
for info in parts.values():
    verts=info[2]
    xs,ys,zs=zip(*verts)
    origin=((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs))
    verts[:]=[(x-origin[0],y-origin[1],z-origin[2]) for x,y,z in verts]

# Group picture of the eight individually pivoted objects.
manifest,objects=export_meshes('SM_',out)
assert len(manifest)==8
for name,it in manifest.items():
    print('GROTTO_MESH',name,it['triangles'],it['bounds'])
for name,loc in dict(Arch=(-224,174,0),Stele=(-180,-420,0),Newt=(241,-2,0),
    Chime=(39,-462,0),Shade=(42,-316,0),Lamp=(179,536,0),Cup=(323,369,0),Pump=(65,305,0)).items():
    objects[name].location=loc
objects['Newt'].rotation_euler.z=radians(-42)
objects['Stele'].rotation_euler.z=radians(19)
objects['Pump'].rotation_euler.z=radians(-14)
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
b.ops.object.camera_add(location=(1760,301,789))
cam=scene.camera=b.context.object
cam.rotation_euler=(V((0,-23,238))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=1420
cam.data.clip_end=9000
scene.render.resolution_x=1760
scene.render.resolution_y=1070
scene.cycles.samples=8
scene.cycles.max_bounces=3
scene.render.filepath='//Grotto.png'
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=1100
            v.region_3d.view_location=(0,-23,238)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Grotto.blend'
    assert not dest.exists(),'Preserve existing artist edits. Use a fresh target.'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if '--preview' in sys.argv:
    b.ops.mesh.primitive_plane_add(size=30000,location=(0,0,-1))
    b.context.object.data.materials.append(b.data.materials.new('Slate floor'))
    floor=b.context.object.data.materials[0]
    floor.use_nodes=True
    floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.024,.048,.065,1)
    floor.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.58
    scene.render.filepath=str(out/'Grotto.png')
    b.ops.render.render(write_still=True)

    # Isolated portrait so the bronze seal and narrow eyes remain readable.
    for name,obj in objects.items():obj.hide_render=(name!="Newt")
    target=objects["Newt"].location + V((0,0,58))
    cam.location=target+V((745,157,342))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=550
    scene.render.resolution_x=1450
    scene.render.resolution_y=820
    scene.render.filepath=str(out/'Newt.png')
    b.ops.render.render(write_still=True)
