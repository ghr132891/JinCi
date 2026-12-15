"""Create a layered Blender model plus FBX meshes in UE centimetres. Run with Blender 5.2."""
import bpy as b
from mathutils import Vector as V
from math import pi, sin, cos, sqrt, ceil
from pathlib import Path
from random import Random
import json
import os

root = Path(__file__).resolve().parents[1]
out = root / 'Saved/ArtSource'
out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.scale_length=.01
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.render.resolution_x,scene.render.resolution_y=1680,945
scene.render.resolution_percentage=100
scene.world=b.data.worlds.new('Daylight')
scene.world.color=(.38,.45,.56)
scene.view_settings.view_transform='AgX'
rng=Random(7343)
def linear(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def tint(c,g):
    return tuple(min(1,k*g) for k in c)
wood,red,rust,ink,ochre,tea,blue,gold,jade,green,tile,slate,ash,ivory,sand,bronze,moss,pine,leaf,shadow = map(linear,
    '663629 913D29 AD5132 232724 CE8647 492D27 305259 DDA957 307360 578567 465055 606769 928D7E D5C8AB AFA489 996037 6B713B 233D32 3B5D40 151D21'.split())
mat=b.data.materials.new('Jinci | mineral washes')
mat.use_nodes=True
nt=mat.node_tree
node=nt.nodes.new('ShaderNodeVertexColor')
node.layer_name='Col'
nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
nt.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.72
groups={}
manifest={}
def group(name,origin=(0,0,0)):
    global vs,fs,cs
    vs,fs,cs=groups.setdefault(name,([],[],[]))
    manifest[name]=origin
def add(pts,polys,c,shade=True):
    idx=len(vs)
    vs.extend(pts)
    for f in polys:
        fs.append(tuple(i+idx for i in f))
        cs.append(tint(c,rng.uniform(.94,1.05)) if shade else c)
BF=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,a,d,h,c):
    add([(x+i*a/2,y+j*d/2,z+k*h/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],BF,c)
def beam(a,d,w,h,c):
    a,d=V(a),V(d)
    f=(d-a).normalized()
    u=V((0,0,1)).cross(f).normalized() if abs(f.z)<.999 else V((0,1,0))
    v=f.cross(u)
    add([tuple(pt+u*(w*i/2)+v*(h*j/2)) for j in [-1,1] for pt,i in [(a,-1),(d,-1),(d,1),(a,1)]],BF,c)
def tube(pts,r,c,n=8):
    pts=list(map(V,pts))
    rings=[]
    last=None
    for index,p in enumerate(pts):
        axis=(pts[min(len(pts)-1,index+1)]-pts[max(0,index-1)]).normalized()
        if last is None:
            last=V((0,0,1)) if abs(axis.z)<.9 else V((1,0,0))
        u=last.cross(axis).normalized()
        last=axis.cross(u)
        rad=r[index] if isinstance(r,list) else r
        rings += [tuple(p+rad*(u*cos(2*pi*j/n)+last*sin(2*pi*j/n))) for j in range(n)]
    end=len(rings)-n
    polys=[tuple(reversed(range(n))),tuple(range(end,end+n))]
    for k in range(0,end,n):
        for i in range(n):
            a=k+i
            d=k+(i+1)%n
            polys.append((a,d,d+n,a+n))
    add(rings,polys,c)
def col(x,y,z,Z,r,c,n=12):
    tube([(x,y,z),(x,y,Z)],r,c,n)
def bead(x,y,z,r,c,n=8,s=1):
    pts=[(x,y,z-r*s)]
    for t in [-.83,0,.83]:
        pts.extend((x+r*cos(t)*cos(i*2*pi/n),y+r*cos(t)*sin(i*2*pi/n),z+r*sin(t)*s) for i in range(n))
    pts.append((x,y,z+r*s))
    faces=[]
    for i in range(n):
        a=i+1
        d=(i+1)%n+1
        faces.extend([(0,d,a),(a,d,d+n,a+n),(a+n,d+n,d+2*n,a+2*n),(a+2*n,d+2*n,len(pts)-1)])
    add(pts,faces,c)

def roof(x,y,z,d,w,rise,stop,cap=True,pitch=24,ornament=None,*,rafter_floor=None):
    """Hip to gable transition; d, w are half extents. Form each of the four tile fields."""
    def lift(q):
        return min(d,w)*.089*max(0,1-q/(min(d,w)*.42))**2.35
    def ht(u):
        t=u/(d if cap else stop)
        return z+rise*(.55*t+.45*t*t)
    for side in range(4):
        along=(side%2==0)
        sign=1 if side<2 else -1
        across=w if along else d
        depth=d if along else w
        span=d if along and cap else stop
        def xyz(v,u,ofs=0):
            a=sign*(depth-u)
            return (x+a if along else x+v,y+v if along else y+a,
                    ht(u)+lift(across-abs(v))*(1-u/span)+ofs)
        # Separate upper and lower silk curves follow the same eave line at the hip seams.
        stations=[stop*j/6 for j in range(7)]
        if span>stop:
            stations += [stop+(span-stop)*i/5 for i in range(1,6)]
        for u0,u1 in zip(stations,stations[1:]):
            m0=across-min(u0,stop)
            m1=across-min(u1,stop)
            for k in range(28):
                l=k/14-1
                h=(k+1)/14-1
                p=[xyz(l*m0,u0),xyz(h*m0,u0),xyz(h*m1,u1),xyz(l*m1,u1)]
                if (along and sign<0) or (not along and sign>0): p.reverse()
                add(p,[(0,1,2,3)],tint(tile,rng.uniform(.88,1.13)))
                add([(a,b,c-21) for a,b,c in p],[(3,2,1,0)],tea)
        # A shadow-only roof keeps the hip and ridge profiles. Replace the
        # dense tiled edge and rafters by a continuous swept fascia.
        rows=int((across-8)/pitch) if pitch else -1
        if not pitch:
            for u,h,b,t in [(-5,-4,17,22),(35,-54,20,19),(211 if not cap else 110,-93,44,33)]:
                # Limit the swept edge to the actual rafter depth below the
                # eaves. The upper hall has a much shallower initial slope.
                if rafter_floor is not None:
                    h=max(h,z-rafter_floor+t*.5-ht(u))
                line=[xyz((across-abs(u))*(i/24-1),u,h) for i in range(49)]
                for start,end in zip(line,line[1:]): beam(start,end,b,t,wood)
        for f in range(-rows,rows+1):
            v=f*pitch
            limit=span if abs(v)<across-stop else across-abs(v)
            if limit<7: continue
            rib=[0]+[t for t in stations if 0<t<limit-1]+[limit]
            c=tint(jade if abs(v)>across-stop and across-abs(v)<70 else slate,rng.uniform(.81,1.16))
            tube([xyz(v,u,2) for u in rib],pitch*.245,c,6)
            tube([xyz(v,-10,1),xyz(v,54 if limit>54 else limit,3)],pitch*.315,jade,8)
            tube([xyz(v,-13,1),xyz(v,-10,1)],pitch*.165,green,7)
            if f%2==0:
                beam(xyz(v,-6,-34),xyz(v,min(250,limit),-34),15,21,ochre if f%4==0 else rust)
        for zh,rh,c in [(-24,26,red),(-8,16,jade),(-41,7,gold)]:
            for i in range(32):
                beam(xyz(across*(i/16-1),0,zh),xyz(across*((i+1)/16-1),0,zh),19,rh,c)
        if along:
            for s in [-1,1]:
                for off,rad,c in [(8,20,ink),(30,12,green)]:
                    tube([xyz(s*(w-u),u,off) for u in stations if u<=stop],rad,c)
                for i in range(4):
                    u=25+28*i
                    if u>stop:break
                    X,Y,Z=xyz(s*(w-u),u,48)
                    if ornament:
                        # Keep all later tree placements independent of the tessellation.
                        state=rng.getstate()
                        ornament(X,Y,Z,sign,s,i)
                        rng.setstate(state)
                        for _ in range(52):rng.random()
                    else:
                        bead(X,Y,Z,13,bronze,7,1.24)
                        bead(X+sign*10,Y+s*10,Z+15,8,gold,6)
                X,Y,Z=xyz(s*w,0,-35)
                col(X,Y,Z-45,Z,2,bronze,6)
                col(X,Y,Z-75,Z-43,[16,6],bronze,8)
                bead(X,Y,Z-81,6,gold,6)
    if not cap:return
    length=w-stop
    for s in [-1,1]:
        end=y+s*length
        for k in range(-16,17):
            a=k*(d-stop)/17
            h=ht(d-abs(a))-ht(stop)
            box(x+a,end,ht(stop)+h/2,2*(d-stop)/33,20,h,red if k%2 else wood)
        for sx in [-1,1]:
            edge=[(x+sx*(d-u),end,ht(u)+15) for u in stations if u>=stop]
            if len(edge)>1: tube(edge,22,jade)
            beam((x,end,ht(d)-58),(x+sx*(d-stop),end,ht(stop)-30),32,34,ochre)
        box(x,end,ht(stop),2*(d-stop),64,55,tea)
        # Chiwei: upswept ceramic tails with a gilt lip and central spiral.
        scale=min(1,d/900)
        tip=[(x,end+s*l*scale,z+rise+h*scale) for l,h in [(-90,40),(-10,65),(32,112),(28,163),(-36,205)]]
        tube(tip,[t*scale for t in [24,52,41,24,5]],jade,10)
        for i in range(5):
            bead(x,end+s*(12-i*13)*scale,z+rise+(119-i*10)*scale,15*scale,ochre)
        for sx in [-1,1]:
            bead(x+sx*44*scale,end,z+rise+75*scale,16*scale,gold)
    for off,thick,high,c in [(12,84,44,ink),(52,56,53,jade),(80,74,13,green)]:
        box(x,y,z+rise+off,thick,length*2+48,high,c)
    for i in range(-int(length/52),int(length/52)+1):
        box(x,y+i*52,z+rise+53,58,12,40,ochre if i%3==0 else green)
    bead(x,y,z+rise+121,36,bronze)
    col(x,y,z+rise+115,z+rise+188,[25,1],gold)

def bracket(x,y,z,s=1,side=-1,swap=False):
    # The local x axis points toward the eave, y runs along the purlin.
    def p(a,b,c):
        return (x+s*(b if swap else a*side),y+s*(a*side if swap else b),z+s*c)
    def B(a,b,c,A,D,H,C):
        box(*p(a,b,c),s*(D if swap else A),s*(A if swap else D),s*H,C)
    B(0,0,0,63,63,34,tea)
    for i in range(3):
        u,v=i*39,i*37
        B(u,0,v+18,32,130+i*19,16,blue if i%2 else green)
        B(u+22,0,v+24,106,28,22,rust)
        for j in [-1,1]:
            B(u,j*(56+i*10),v+34,32,31,22,ochre)
            beam(p(u,j*16,v+9),p(u,j*(70+i*9),v+32),s*21,s*15,wood)
        B(u+56,0,v+30,28,33,18,ivory)
    beam(p(-23,0,120),p(157,0,72),s*23,s*22,tea)
    B(144,0,68,20,25,16,gold)
    B(110,0,123,48,218,19,red)

def pillar(x,y,z,Z,r,dragon=False):
    col(x,y,z,z+25,r*1.52,ash,8)
    col(x,y,z+25,z+54,[r*1.44,r*1.1],sand,16)
    for off,rr,hh,c in [(50,1.21,11,ivory),(61,1.12,15,ink),(76,1.04,9,bronze)]:
        col(x,y,z+off,z+off+hh,r*rr,c,16)
    col(x,y,z+83,Z,[r,r*.90],red,20)
    for off in [13,54]: col(x,y,Z-off-14,Z-off,r*1.07,ochre if off<20 else blue,16)
    if not dragon:return
    length=Z-z-344
    def pos(t,R=1.2,phase=0):
        a=pi+phase+(t-1)*pi*4.3
        return (x+r*R*cos(a),y+r*R*sin(a),z+116+length*t)
    pts=[pos(i/72) for i in range(73)]
    tube(pts,[5+16*sqrt(i/72) for i in range(73)],bronze,9)
    tube([pos(i/72,1.49,.15) for i in range(73)],4,ochre,5)
    for i in range(7,72,2):
        t=i/72
        tube([pos(t,1.47),pos(t-.018,1.92)], [7,1],gold,5)
    for i in (22,37,53,65):
        t=i/72
        tube([pos(t),pos(t+.02,2.2),pos(t+.092,1.45,.6)],[10,8,5],bronze,6)
        for q in (-.13,0,.13):
            tube([pos(t+.092,1.45,.6),pos(t+.109,1.83,.71+q)],[5,1],ochre,5)
    X,Y,H=pts[-1]
    bead(X-14,Y,H,35,bronze,12,1.08)
    bead(X-22,Y,H+21,26,ochre,10,.78)
    for j in [-1,1]:
        for l in range(4):
            tube([(X-14,Y+j*22,H-16+l*7),(X+2,Y+j*(44+l*3),H-22+l*12),(X+17,Y+j*(59+l*2),H-7+l*13)],[10,7,1],ochre if l%2 else bronze,6)
        tube([(X-12,Y+j*12,H+26),(X-26,Y+j*25,H+57),(X-9,Y+j*47,H+89),(X+21,Y+j*54,H+111)],[9,8,5,1],ochre,7)
        tube([(X-23,Y+j*28,H+58),(X-4,Y+j*15,H+87)],[7,1],gold,6)
        tube([(X-40,Y+j*28,H+16),(X-49,Y+j*15,H+22),(X-34,Y+j*3,H+17)],[4,7,2],gold,7)
    bead(X-46,Y+5,H-12,24,bronze,10,.66)
    bead(X-53,Y+9,H-24,17,tea,10,.57)
    bead(X-64,Y+10,H-19,7,gold)
    for k in [-1,1]:
        bead(X-65,Y+7+k*9,H-9,5,ink,6)
        tube([(X-53,Y+15*k,H-13),(X-74,Y+58*k,H-37),(X-91,Y+67*k,H-10),(X-79,Y+73*k,H+13)],[4,3,2,.6],gold,6)
        tube([(X-42,Y+11*k,H-21),(X-47,Y+13*k,H-55),(X-32,Y+9*k,H-73)],[7,4,.5],bronze,6)
    bead(X-34,Y+14,H-12,23,ochre,10,.75)
    for k in [-1,1]:
        bead(X-44,Y+k*16,H+9,8,ivory)
        bead(X-50,Y+k*17,H+11,5,ink)
        tube([(X-12,Y+k*14,H+15),(X+8,Y+k*36,H+53),(X+28,Y+k*32,H+62)],[8,5,1],gold,7)
        tube([(X-46,Y+21,H-11),(X-71,Y+k*39,H-23),(X-72,Y+k*64,H-4)],[4,3,.7],gold,5)

def plaque(x,y,z,txt,sign=-1,h=126):
    width=h*(len(txt)*.92+.55)
    for dist,a,d,c in [(0,0,0,wood),(14,21,18,gold),(18,36,30,blue),(21,47,39,ink)]:
        box(x+sign*dist,y,z,12,width-a,h*1.42-d,c)
    font_path=Path('/System/Library/Fonts/Supplemental/Songti.ttc')
    if not font_path.exists(): return
    f=b.data.curves.new('Sign','FONT')
    f.font=b.data.fonts.load(str(font_path), check_existing=True)
    f.body=txt
    f.extrude=.014
    f.resolution_u=3
    obj=b.data.objects.new('Sign',f)
    scene.collection.objects.link(obj)
    b.context.view_layer.update()
    mo=obj.evaluated_get(b.context.evaluated_depsgraph_get()).to_mesh()
    lo,hi=[fun(v.co.x for v in mo.vertices) for fun in (min,max)]
    bot,top=[fun(v.co.y for v in mo.vertices) for fun in (min,max)]
    sc=min(h*.83/(top-bot), (width-65)/(hi-lo))
    add([(x+sign*(30+v.co.z*sc),y-sign*(v.co.x-(lo+hi)/2)*sc,z+(v.co.y-(top+bot)/2)*sc) for v in mo.vertices],
        [tuple(p.vertices) for p in mo.polygons],gold,False)
    b.data.objects.remove(obj,do_unlink=True)

def screen(x,y,z,w,h,swap=False,openwork=False):
    def B(u,v,t,a,d,k,c):
        box(x+(v if swap else u),y+(u if swap else v),z+t,d if swap else a,a if swap else d,k,c)
    B(0,0,69,51,w,138,ash if openwork else rust)
    B(0,0,138,69,w,18,sand)
    if not openwork:
        B(0,0,h*.5,21,w,h,wood)
        B(-12,0,h*.64,14,w-39,h*.58,shadow)
        for i in [-1,1]:
            B(-25,i*w*.247,h*.2,18,w*.39,h*.21,red)
            B(-35,i*w*.247,h*.2,12,w*.31,h*.16,rust)
    n=round(w/19)
    for i in range(n):
        B(-22,(i-(n-1)/2)*w/n,(h+144)/2,17,8,h-144,red if i%4 else rust)
    for off in ([154,h-15] if openwork else [h*.35,h*.45,h*.80,h*.95]):
        B(-31,0,off,22,w,15,wood)
        B(-43,0,off+4,5,w,4,ochre)
    for i in [-1,1]:B(-27,i*(w-25)/2,h/2,36,36,h,tea)

def main(*, simple_lamps=True):
    center=(4510,0,150)
    group('SM_ShengMu_Frame',center)
    # Seven bays across and six deep, with a wider central opening.
    grid=[-1770,-1280,-805,-341,341,805,1280,1770]
    for x in (3220,5720):
        for y in grid:
            pillar(x,y,150,873,44,x<4000)
            bracket(x,y,871,1,-1 if x<4000 else 1)
        for a,d in zip(grid,grid[1:]):
            bracket(x,(a+d)/2,888,.83,-1 if x<4000 else 1)
        for z,w,h,c in [(768,71,92,wood),(817,95,23,rust),(846,86,33,blue),(988,114,43,red)]:
            box(x,0,z,w,3690,h,c)
    for s in (-1,1):
        for i in range(1,6):
            x=3220+2500*i/6
            pillar(x,s*1770,150,873,38)
            bracket(x,s*1770,861,.93,s,True)
        box(4470,s*1770,814,2560,99,123,wood)
        box(4470,s*1770,963,2630,78,66,red)
        for j in range(4):screen(3870+365*j,s*1560,150,370,768,True)
        for i in range(3):screen(3625,s*(582+475*i),150,480,686)
        for y in [585,1080,1510]:
            pillar(3930,s*y,155,823,37)
        for x in (3800,4440,5090):
            box(x,0,826,57,3120,112,wood)
    box(4520,0,963,1990,3160,158,wood)
    box(3625,0,864,102,3130,200,red)
    box(5050,0,732,95,3100,1150,tea)
    for i in range(-6,7):
        box(4980,214*i,480,55,34,650,red)
    for i in range(22):
        box(3143,(i-10.5)*158,770,22,142,68,jade)
        box(3127,(i-10.5)*158,768,12,116,43,blue)
        bead(3118,(i-10.5)*158,768,15,ochre,8)
    plaque(3020,0,791,'圣母殿',h=145)
    for i in ([-1,1] if simple_lamps else []):
        for y in [560,1040,1520]:
            col(3060,y*i,685,833,3,ochre)
            bead(3060,y*i,649,36,rust,12,1.29)
            for z in [608,690]: col(3060,y*i,z-6,z+6,21,bronze)
            col(3060,y*i,574,605,5,gold)
    group('SM_ShengMu_Eaves',center)
    roof(4470,0,1030,1660,2180,322,674,False,23)
    group('SM_ShengMu_Gallery',center)
    box(4470,0,1351,2110,3090,125,wood)
    for s in [-1,1]:
        for z,c in [(1321,ochre),(1397,green),(1411,ochre)]:
            box(4470+s*1060,0,z,28,3088,12,c)
        for k in range(-15,16):
            box(4470+s*1067,k*98,1360,25,85,48,blue)
            box(4470+s*1082,k*98,1360,8,63,25,jade)
            bead(4470+s*1086,k*98,1360,9,gold,6)
    for sx in (-1,1):
        for i in range(-3,4):
            x=4470+sx*915
            y=i*436
            screen(x,y,1340,441,303)
            pillar(x-68,y+202,1320,1555,24)
            bracket(x-68,y+202,1550,.77,sx)
            bracket(x-68,y-20,1550,.70,sx)
        box(4470+sx*960,0,1540,95,3180,62,rust)
        for i in range(-2,3):
            screen(4470+i*365,sx*1460,1320,370,312,True)
            bracket(4470+i*365,sx*1460,1544,.79,sx,True)
    group('SM_ShengMu_Roof',center)
    roof(4470,0,1675,1280,1860,611,704,True,22)
    group('SM_ShengMu_Doors',(3590,0,461))
    for i in (-1,1):
        for j in range(10):
            box(3541,i*(17+j*34),461,22,33,608,red if j%2 else rust)
        for h in [170,260,653,753]:box(3520,169*i,h,31,337,31,tea)
        for j in range(6):
            for k in range(6):bead(3523,i*(35+j*55),305+k*55,8,bronze,6)
        bead(3502,i*68,428,32,bronze)
        tube([(3469,68*i+24*cos(t*pi/9),401+24*sin(t*pi/9)) for t in range(19)],6,gold,6)

def offering():
    center=(-4825,0,410)
    group('SM_XianDian_Screen',center)
    for x in [-5650,-3890]:
        for y in [-815,-307,307,815]:
            pillar(x,y,410,974,32)
            bracket(x,y,969,.93,1 if x>-4000 else -1)
        for s in [-1,1]:
            screen(x,s*560,410,510,492,False,True)
            bracket(x,s*556,987,.75,1 if x>-4000 else -1)
        box(x,0,951,86,1690,73,red)
        box(x,0,1053,105,1910,64,wood)
    for s in [-1,1]:
        pillar(-4770,s*815,410,966,35)
        bracket(-4770,s*815,966,.89,s,True)
        for x in [-5210,-4330]:
            screen(x,s*815,410,870,497,True,True)
            bracket(x,s*815,990,.72,s,True)
        box(-4770,s*815,959,1850,64,105,red)
    for i in range(-4,5):
        box(-4770+i*193,0,1075,46,1950,76,wood)
    for k in [-1,1]:plaque(-4770+k*940,0,958,'献殿',k,105)
    group('SM_XianDian_Roof',center)
    roof(-4770,0,1123,1110,1170,541,622,True,22)

def bridge():
    group('SM_YuZhao_StonePiers')
    # 24 supports along the spine and 10 under the clear portion of the north wing.
    pts=[(x*s,y) for x in [255,743,1160,1800,2280,2740] for s in [-1,1] for y in [-218,218]]
    pts += [(x,y) for y in [570,1040,1560,2040,2510] for x in [-212,212]]
    assert len(pts)==34
    for x,y in pts:
        for z,h,r,c in [(-700,30,85,ash),(-670,24,69,sand),(-646,30,[73,44],ivory),
                        (-616,341,[37,33],sand),(-275,34,[35,56],ash),(-241,24,59,ivory)]:
            col(x,y,z,z+h,r,c,8)
        for i in range(8):
            a=pi*i/4
            bead(x+53*cos(a),y+53*sin(a),-631,14,ash,6,1.35)
        bracket(x,y,-210,.72,1 if y>0 else -1)
    for s in [-1,1]:
        box(0,s*218,-127,6000,64,71,tea)
        box(s*212,1560,-126,63,2760,71,tea)
    group('SM_YuZhao_Parapets')
    def rail(x,y,L,sw=False):
        count=round(L/180)
        def at(t):return (x,y+t) if sw else (x+t,y)
        for i in range(count+1):
            X,Y=at(L*(i/count-.5))
            box(X,Y,49,27,27,98,sand)
            box(X,Y,83,37,37,18,ivory)
            col(X,Y,93,104,[21,13],ash,8)
            bead(X,Y,110,11,ivory,8,1.09)
        for z,w,h,c in [(12,34,24,ash),(37,17,38,sand),(64,24,13,ivory),(79,18,13,sand)]:
            box(x,y,z,w if sw else L,L if sw else w,h,c)
        for i in range(count):
            X,Y=at(L*((i+.5)/count-.5))
            box(X,Y,38,20 if sw else L/count-45,L/count-45 if sw else 20,24,ash)
            bead(X,Y,38,14,ivory,8,.89)
    for i in [-1,1]:
        for j in [-1,1]:
            rail(i*812,j*292,748)
            rail(i*2344,j*292,1220)
        rail(i*292,1488,2080,True)
        rail(i*292,-701,545,True)
    group('SM_YuZhao_Paving')
    def paving(x,y,n,m,z):
        for i in range(n):
            for j in range(m):
                c=tint(sand if j%2 else ivory,rng.uniform(.76,1.01))
                box(x+150*i,y+100*j,z-5,148,98,10,c)
    paving(-2925,-250,40,6,2)
    paving(-225,355,4,26,2)
    paving(-225,-945,4,7,2)
    for i in range(4):
        col(0,0,2+i*2,5+i*2,424-i*34,[ash,ivory,ash,sand][i],32)
    for i in range(16):
        a=i*pi/8
        beam((92*cos(a),92*sin(a),12),(268*cos(a),268*sin(a),12),27 if i%2 else 44,4,ash)
    col(0,0,10,15,90,bronze,16)
    for s in [-1,1]:
        for i in range(20):
            box(s*(78+149*i),0,4,147,8,5,ash)
        for i in range(8):
            box(s*329,-1115-i*244,14,64,242,25,sand)
            box(s*329,-1115-i*244,62,29,237,71,ash)
            box(s*329,-1115-i*244,95,43,240,18,ivory)

def pavilion(side, *, caster=False):
    y=3500*side
    for x in [-200,800]:
        for j in [-460,460]:
            pillar(x,y+j,150,1635,40)
            bracket(x,y+j,1610,.82,1 if x>0 else -1)
        box(x,y,1606,88,1090,84,red)
    for j in [-460,460]:
        box(300,y+j,1605,1120,85,90,wood)
    for z,w,c in [(860,68,wood),(815,29,ochre),(777,52,red)]:
        box(300,y,z,1270,1170,w,c)
    roof(300,y,1745,801,819,376,450,True,None if caster else 24)
    if side>0:
        for j in [-1,1]:
            for k in [-1,1]:
                col(300+241*k,y+242*j,2050,2320,32,red)
        roof(300,y,2336,501,542,246,287,True,None if caster else 26)

def court():
    for side,word in [(1,'North'),(-1,'South')]:
        group('SM_'+word+'_Pavilion',(300,3500*side,900))
        pavilion(side)
        group('SM_'+word+'_Gallery',(0,side*5170,150))
        for i in range(2):
            for x in range(-4900,5100,700):
                pillar(x,side*(4960+420*i),150,718,21)
                bracket(x,side*(4960+420*i),700,.54,side*(1 if i else -1),True)
            box(0,side*(4960+420*i),704,10510,55,62,red)
        for j in [-1,1]:
            for k in range(9):
                a=(0,side*5170+j*k*43,968-16*k)
                box(*a,10860,47,24,tile)
            for i in range(-172,173):
                beam((i*31,side*5170,975),(i*31,side*5170+j*370,841),11,12,slate)
        box(0,side*5170,993,10940,52,51,jade)
        for x in [-4940,-4380,-3810,-2650,-1720,1280,1820,4140]:
            cypress(x,side*rng.uniform(4130,4570),150,rng.uniform(1100,2090))
    group('SM_Cypress_Grove')
    for s in [-1,1]:
        for y in [-3780,-2920,3030,4080]:
            cypress(s*rng.uniform(4700,5570),y,150,rng.uniform(1400,2870))
        for x in range(-6000,6200,620):
            cypress(x,s*rng.uniform(6150,7400),0,rng.uniform(1530,3200))
        for y in range(-5350,5300,655):
            cypress(s*rng.uniform(6400,7900),y,0,rng.uniform(1950,3540))
    group('SM_Hills')
    for i in range(27):
        x=rng.uniform(11000,19700)
        y=rng.uniform(-24200,24200)
        bead(x,y,-3400,rng.uniform(3600,6120),tint(pine,rng.uniform(.9,1.9)),14,rng.uniform(1.2,1.74))

def cypress(x,y,z,h):
    off=rng.uniform(-180,180)
    tube([(x,y,z),(x-45,y+off*.3,z+h*.26),(x+20,y+off*.8,z+h*.47),(x+off,y+off,z+h*.92)],
         [h*.036,h*.025,h*.017,12],tea,8)
    for i in range(15):
        q=i/15
        a=i*2.4
        X=x+off*q+cos(a)*h*.173*(1-q)
        Y=y+off+sin(a)*h*.158*(1-q)
        Z=z+h*(.45+q*.56)
        tube([(x+q*off,y+off*.7,Z-h*.15),(X,Y,Z)], [22,6],wood,5)
        for k in range(3):
            a=i*2.4+k*2.09
            rad=h*(.116-.060*q)*rng.uniform(.68,1.06)
            cone=[(X+rad*cos(a)*.67,Y+rad*sin(a)*.67,Z+rad*u) for u in [-.94,-.55,.13,.69,1.7]]
            tube(cone,[rad*t for t in [.19,.94,.88,.65,.03]],tint(leaf if k==1 else pine,rng.uniform(.66,1.52)),7)


def bases():
    group('SM_Court_Terraces')
    for s in [-1,1]:
        X=4500*s
        box(X+s*150,0,-285,2700,6000,866,ash)
        for q in [-1,1]:
            box(X,4500*q,-285,3000,3000,866,ash)
            box(1500*s,4500*q,88,3000,3000,117,ash)
            for k in range(2,13):
                x=(k+.5)*230*s
                box(x,2993*q,132,227,45,36,sand)
            for j in range(10):
                for k in range(1,9):
                    box(3001*s,(k+.5)*331*q,94-j*84,50,328,81,tint(ash,rng.uniform(.7,1.12)))
            for k in range(1,9):
                box(3020*s,(k+.5)*331*q,143,81,329,17,ivory)
        for i in range(6):
            box(s*(3025+i*50),0,30*i-48,50,840,96,sand)
        for j in range(-7,8):
            box(3000*s,j*78,-189,54,76,370,ash)
    for x,y,w,d,z in [(4515,0,2740,3770,155),(-4825,0,2120,1740,410),(300,3500,1250,1160,900),(300,-3500,1250,1160,900)]:
        box(x,y,z-49,w,d,90,ash)
        for s in [-1,1]:
            box(x+s*(w/2-10),y,z-25,44,d,34,ivory)
        for a in range(13):
            for k in range(19):
                box(x+w*((a+.5)/13-.5),y+d*((k+.5)/19-.5),z-2,w/13-1.6,d/19-1.6,8,tint(sand,rng.uniform(.82,1.03)))
    for i in range(9):
        box(-3740+40*i,0,390-30*i-38,40,850,76,sand)
    box(-4825,0,253,2130,1750,297,ash)
    for i in range(10):
        box(0,160+i*300,-54,609,300,100,ash)
    box(0,0,-56,6000,606,108,ash)
    box(0,-635,-56,615,729,108,ash)
    for i in range(25):box(0,-1040-i*80,-28*i-37,620,80,74,ash)
    for s in [-1,1]:
        box(s*320,-2000,-340,40,2000,678,ash)
    # Keep the original gate landing steps unobstructed, including the approach in the game.
    # The four tall buttresses below the temple frame a separate arcade.
    for j in [-1,1]:
        for x in [1390,2070,2690]:
            col(x,3500*j,148,760,40,wood)

def timber_ways():
    group('SM_Court_Walkways')
    def deck(x,y,w,d,z):
        n=ceil(w/48)
        for i in range(n):
            box(x-w/2+(i+.5)*w/n,y,z+1,w/n-1.7,d,5,tint(wood if i%4==0 else bronze,rng.uniform(.76,1.03)))
        for sign in (-1,1):
            for height,depth,c in [(-46,98,wood),(-73,18,red),(-6,13,ochre)]:
                box(x,y+sign*d/2,z+height,w+6,24,depth,c)
                box(x+sign*w/2,y,z+height,22,d+6,depth,c)
            for c,off,dy in [(blue,3,20),(ochre,5,6)]:
                box(x,y+sign*(d/2-46),z+off,w,dy,4,c)
        for j in range(ceil(w/175)):
            box(x-w/2+(j+.5)*w/ceil(w/175),y,z-105,33,d+64,28,red)
    deck(-3300,-2840,950,1820,900)
    deck(-2530,-3500,640,680,900)
    deck(-1120,-3500,1590,680,900)
    deck(-1640,3500,2635,680,900)
    for s in [-1,1]:
        deck(1880,s*3500,1930,660,900)
        for x in [-2950,-2380,-1580,-780,1350,2110,2820]:
            for j in [-1,1]:
                beam((x,s*3500,551),(x,s*3500+j*267,791),28,27,wood)
            for z,r,h,c in [(482,48,20,red),(705,60,41,blue),(747,68,22,ochre)]:
                col(x,s*3500,z,z+h,r,c,10)
    deck(2160,2350,1150,840,1400)
    deck(3300,2350,1150,840,1400)
    for x in [1770,2500,3480]:
        for j in [-1,1]:
            beam((x,2640,1030),(x+j*207,2570,1280),45,45,wood)
        beam((x,2640,906),(x,2070,1280),46,50,red)
        col(x,2640,1180,1250,79,wood,10)
        col(x,2640,1210,1230,82,ochre,10)
    box(2730,2750,1508,2250,25,24,red)
    box(2730,2750,1444,2250,20,18,wood)
    for i in range(11):
        x=1610+224*i
        box(x,2750,1463,32,32,130,wood)
        bead(x,2750,1530,17,ochre)
    # Four egress staircases, central entrance and B1, with a small separation from the gameplay floor.
    for s in (-1,1):
        for j in (-1,1):
            for i in range(25):
                box(1450*s,j*(1780-60*i),-684+28*i,472,60,31,tint(sand,rng.uniform(.88,1.03)))
        for k in range(6):
            box(s*(3025+k*50),0,30*k-12,50,840,32,sand)
    for i in range(25):
        box(0,-1040-80*i,-28*i-13,616,80,35,tint(ash,rng.uniform(.75,1.08)))
    for i in range(9):
        box(-3740+40*i,0,377-30*i,40,851,35,sand)
    # Discreet edge tiling connects the upper courtyard with its two lateral wings.
    for s in (-1,1):
        for j in (-1,1):
            for n in range(9):
                box(s*(440+n*295),j*3130,149,291,259,8,tint(sand,rng.uniform(.8,1.03)))
            for n in range(8):
                box(s*3140,j*(632+307*n),149,273,304,8,tint(sand,rng.uniform(.83,1.05)))
        box(0,s*9200,-140,25000,6410,280,pine)
        box(s*9200,0,-140,6410,12000,280,pine)

def export():
    b.context.preferences.filepaths.save_version=0
    for name,(verts,faces,colors) in groups.items():
        pivot=manifest[name]
        data=b.data.meshes.new(name)
        data.from_pydata([(x-pivot[0],pivot[1]-y,z-pivot[2]) for x,y,z in verts],[],
                         [f[::-1] for f in faces])
        data.update()
        attr=data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        attr.data.foreach_set('color',[v for f,c in zip(faces,colors) for _ in f for v in (*c,1)])
        # Project each face onto its dominant plane. Continuous 2 m density for tileable surface detail.
        uv=data.uv_layers.new(name='Surface')
        from array import array
        coords=array('f')
        for poly in data.polygons:
            n=poly.normal
            k=max(range(3),key=lambda i:abs(n[i]))
            i,j=(k+1)%3,(k+2)%3
            sign=1 if n[k]>0 else -1
            for vert in poly.vertices:
                q=data.vertices[vert].co
                coords.extend((sign*q[i]/200.,q[j]/200.))
        uv.data.foreach_set('uv',coords)
        obj=b.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        data.materials.append(mat)
        obj.select_set(True)
        b.context.view_layer.objects.active=obj
        b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
            axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)
        obj.select_set(False)
        obj.location=(pivot[0],-pivot[1],pivot[2])
        print('JC_OBJECT',name,len(verts),sum(len(f)-2 for f in faces),flush=True)
    (out/'scene.json').write_text(json.dumps(manifest,indent=2))
    for cam,p,t,lens in [('Towards the hall',(-2760,390,720),(4030,0,1080),41),
                         ('Offering hall',(300,1860,950),(-4670,0,820),43),
                         ('Stone piers',(-2350,-2160,-268),(250,200,-145),24)]:
        b.ops.object.camera_add(location=p)
        obj=b.context.object
        obj.name=cam
        obj.data.lens=lens
        obj.data.clip_end=100000
        obj.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
        if cam=='Towards the hall':scene.camera=obj
    b.ops.object.light_add(type='SUN',location=(0,0,6200))
    sun=b.context.object
    sun.rotation_euler=(.45,-.76,-.37)
    sun.data.energy=3.5
    sun.data.angle=.1
    for scr in b.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.shading.color_type='VERTEX'
                v.shading.show_cavity=True
                v.clip_end=100000
                v.region_3d.view_distance=11200
                v.region_3d.view_location=(0,0,720)
                v.region_3d.view_rotation=(V((0,0,600))-V((-9000,5700,6340))).to_track_quat('-Z','Y')
    import runpy
    runpy.run_path(str(root/"Tools/setting.py"))["make_setting"]()
    b.ops.wm.save_as_mainfile(filepath=str(root/'Art/JinCi.blend'),compress=True)

if __name__ == "__main__":
    main()
    offering()
    bridge()
    court()
    bases()
    timber_ways()
    export()
