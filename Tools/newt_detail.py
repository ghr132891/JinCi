"""Sculpt the blind cavern giant, its bronze spring seal and articulated parts.

Blender -b --factory-startup --python-exit-code 1 -P Tools/newt_detail.py -- --preview
Use -- --futan for 1.48, -- --chenyuan for 1.39, -- --deep for 1.30, -- --abyss for 1.21 or -- --mire for the 1.13 skeletal mesh.
Append --publish once to save the editable master. The FBXs retain common actor space.
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians, sqrt, exp, copysign, ceil
from random import Random
from array import array
import sys, json
import bpy as b
from mathutils import Vector as V, noise
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (scene, slots, colour, value, gilt, copper, cream, joint,
                           add, solid, ell, band, tube, braid, smooth, parts)
assert sum(flag in sys.argv for flag in ('--futan','--chenyuan','--deep','--abyss','--mire'))<=1
futan='--futan' in sys.argv
chenyuan=futan or '--chenyuan' in sys.argv
sunken=chenyuan or '--deep' in sys.argv
abyss=sunken or '--abyss' in sys.argv
articulated=abyss or '--mire' in sys.argv
if articulated:
    import mire_rig as rig
    if abyss:
        import abyss_limbs as mire_limbs
        if futan:
            import futan_body as abyss_body
            import chenyuan_face as mire_face
            import futan_relic as abyss_relic
            import futan_limbs as mire_limbs
        elif chenyuan:
            import chenyuan_body as abyss_body
            import chenyuan_face as mire_face
            import chenyuan_relic as abyss_relic
        elif sunken:
            import deep_body as abyss_body
            import deep_face as mire_face
            import deep_relic as abyss_relic
        else:
            import abyss_body
            import abyss_face as mire_face
            import abyss_relic
    else:
        import mire_face
        import mire_limbs
    module=sys.modules[__name__]
out=root/('Saved/Futan' if futan else 'Saved/Chenyuan' if chenyuan else 'Saved/Deep' if sunken else 'Saved/Abyss' if abyss else 'Saved/Mire' if articulated else 'Saved/Atelier')
study=out/'newt'
study.mkdir(parents=True,exist_ok=True)
rng=Random(1942)
noise.seed_set(907)
jaw_pivot=(135,0,40)
tail_pivot=(-115,0,40)
for name,metal,rough,glow in [('Radiance',0,.32,3.4),('Inlay',.05,.33,.83),('Carving',.33,.5,0)]:
    mat=b.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    vc=nt.nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Col'
    vc.location=(-285,240)
    bs=nt.nodes.get('Principled BSDF')
    nt.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if glow:
        nt.links.new(vc.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=glow
    slots[name]=mat
wet='Lacquer'
slots[wet].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.285
deep,reef,kelp,jade,fog,honey,turquoise,ice,umber,red,lip,black,clay,verdigris=map(colour,
    '252329 413837 4D4D45 706453 918275 926B42 43D8CA B1FFF2 38222B 703739 64524C 120F16 673C2B 31564F'.split())
if sunken:
    deep,reef,kelp,jade,fog,honey=map(colour,'201F22 352E2D 433D35 534F40 776451 694836'.split())
if futan:
    deep,reef,kelp,jade,fog,honey=map(colour,'191E25 2C2A2C 393939 515044 756A58 5D4637'.split())
def sat(t):return max(0.,min(1.,t))
def ease(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,t):
    return tuple(pa+(pb-pa)*t for pa,pb in zip(a,b))
def curve(keys,u):
    t=max(0,min(len(keys)-1,u))
    i=min(int(t),len(keys)-2)
    t-=i
    p,a,d,q=keys[max(0,i-1)],keys[i],keys[i+1],keys[min(i+2,len(keys)-1)]
    return tuple(y+.5*t*((z-x)+t*((2*x-5*y+4*z-w)+t*(-x+3*y-3*z+w))) for x,y,z,w in zip(p,a,d,q))
def sample(keys,n):
    return [curve(keys,k/n) for k in range((len(keys)-1)*n+1)]
def fbm(x,y,z,k):
    return noise.noise((x*k,y*k,z*k),noise_basis='PERLIN_ORIGINAL')
def skin(p,t,face=0):
    # A single 3D colour field across seams. Broken mineral islands, pale speckles
    # and olive transitions sit over a charcoal umber, lightly flushed underside.
    x,y,z=p
    a=fbm(x+31.2,y+4.3,z+7.1,.033)
    h=fbm(x+8.2,y-13.5,z,.081)
    small=fbm(x+.58*y,y-.42*z,z+.18*x-7.1,.106)
    v=a+.45*h+.17*small
    u=t+.13*v
    c=mix(deep,reef,ease(u,1.06,.23))
    c=mix(c,kelp,ease(u,.38,-.57)*.77)
    c=mix(c,fog,ease(u,-.19,-1.12)*.79)
    c=mix(c,black,ease(v,.12,.51)*.73)
    c=mix(c,mix(jade,honey,ease(a,-.55,-.9)),ease(v,-.18,-.59)*(.74-.24*face))
    c=mix(c,honey,ease(small+.24*a,.23,.74)*.47)
    return value(c,(.94+.18*h+.12*small+.15*face))
# Store overrides per shared vertex. Adjacent face corners receive identical values.
tones={}
def begin(name):
    global pigments,points
    joint(name,(0,0,0))
    points=parts[name][2]
    tones[name]=pigments={}
def washed(start,fn):
    for i in range(start,len(points)):
        pigments[i]=fn(points[i])
def flesh(rings,colors,m=wet):
    start=len(points)
    solid(rings,reef,m)
    pigments.update(enumerate((c for row in colors for c in row),start))
def ridge(path,r,c,m=wet,n=8,steps=5):
    smooth(path,r,c,m,n,steps)
def sweep(points,r,c,m=wet,n=8):
    tube(points,r,c,m,n)
def oval(center,normal,radii,c,m=wet,n=24,k=11,axis=(1,0,0)):
    board=V(normal).normalized()
    along=(V(axis)-board*V(axis).dot(board)).normalized()
    cross=board.cross(along)
    center=V(center)
    def p(a,d,h):return center+along*a+cross*d+board*h
    rx,ry,rz=radii
    rings=[]
    for j in range(k+1):
        v=(2*j/k-1)*1.54
        rings.append([p(rx*cos(v)*cos(i*tau/n),ry*cos(v)*sin(i*tau/n),rz*sin(v)) for i in range(n)])
    solid(rings,c,m)
    return p

# Sections run along X. Each half has its own camber to allow a real opening,
# a dark palate, and the complete articulated lower lip.
trunk=[(-143,40,1,2,2,1),(-135,40,19,24,24,1),(-123,40,31,35,35,0),
       (-103,41,39,39,38,0),(-77,44,46,43,42,0),(-38,47,54,48,45,0),
       (6,48,57,52,46,0),(41,48,56,50,46,0),(72,47,55,46,44,0),
       (94,45,56,44,41,0),(112,43,60,43,35,0),(124,42,65,43,25,0),
       (136,41,69,43,12,0),(149,40.5,72,42,4,0),(164,40,73,40,2,0),
       (185,39.2,69,36,1.7,0),(204,39,60,31,1.7,0),(220,39.5,48,24,1.7,0),
       (231,40,35,19,1.6,0),(238,41,19,11,1.4,0),(241,41.5,6,4,.7,0),
       (241.3,41.5,.7,.7,.3,0)]
mandible=[(106,33,3,1,2,0),(114,34,39,4,20,0),(124,36,57,7,27,0),
          (136,37,65,7,30,0),(149,37.5,70.5,3.6,29,0),(164,37,71.8,2.3,28,0),
          (185,36.2,68,2.2,25.7,0),(204,36,59,2.1,22,0),(220,36.5,47,1.9,18,0),
          (231,37,34,1.8,13.5,0),(237,38,18,1.7,9,0),(240,38.6,5,1,3,0),
          (240.4,38.7,.7,.3,.5,0)]
fin=[(-242,29,.7,1,1,-19),(-239,28,2.1,8,7,-16),(-230,29,4,17,14,-8),
     (-209,31,8,25,22,10),(-187,34,14,29,28,16),(-164,36,20,33,32,11),
     (-143,38,27,36,34,4),(-125,40,32,37,35,0),(-112,40,33,35,34,0),
     (-96,40,27,30,27,0),(-86,40,10,13,12,0),(-82,40,1,2,2,0)]
def position(row,a,kind='body'):
    x,z,w,up,down,cy=row
    t=sin(a)
    sy=cos(a)
    side=1 if sy>0 else -1
    rear=kind=='tail'
    jaw=kind=='jaw'
    head=ease(x,98,155)
    weight=ease(w,2,25)
    line=.085*sin(x*.075+side)+.036*sin(x*.158+side*.89)
    edge=t-line
    # Continuous loose folds in the actual skin, round on the crest, pinched below.
    crease=(4.9*exp(-((edge+.09)/.112)**2)-1.75*exp(-((edge+.23)/.073)**2)
            +2.25*exp(-((edge+.37)/.082)**2)+1.65*exp(-((edge-.11)/.066)**2))
    crease*=weight*(1-head)*(.58 if rear else 1)*ease(x,-230,-163)
    # Incomplete cross grooves become finer at the cheek.
    ridgefield=(.5+.5*cos(.33*x+1.3*t+side+.75*sin(.14*x+t*6)))**4
    ribs=weight*ease(x,-150,-70)*(1-head)*exp(-((t-.13)/.5)**2)*(1.05-1.73*ridgefield)
    # Corrugations follow the broad crown and break up at the blind cheek.
    roof=ease(t,.09,.65)*weight*(.38 if rear else 1.)
    phase=.53*x+1.45*sin(3.*sy+side*.23)+1.1*fbm(x,sy*w,z,.065)
    grain=(.76+roof*1.6)*fbm(x,sy*w,z+t*up,.17)*weight
    grain+=roof*(.8*sin(phase)-1.1*(.5+.5*cos(phase))**4)
    if abyss and kind=='body':
        if chenyuan:
            # Interrupt the mirror-symmetric waist rolls underneath the hanging skin.
            crease*=1.-.75*ease(x,-125.,-72.)*ease(x,134.,68.)
        if futan:
            # Keep the brow, lip and shoulder in one broad plane of wet skin.
            grain*=1.-.42*ease(x,47.,118.)*ease(x,230.,186.)
            ribs*=.65
        grain+=abyss_body.folds(x,t,sy)*weight
        if sunken: grain*=1.-.63*ease(x,117.,183.)
    rr=1+.009*sin(3*a+x*.084)+.006*sin(7*a+x*.15)
    rr=1+(rr-1)*(1-head*.78)
    liproll=2.15*exp(-((t-(-.12 if jaw else .11))/.095)**2)*head*weight
    width=w*rr+crease+ribs+grain+liproll
    h=up if t>=0 else down
    dz=t*h*rr+roof*grain
    if rear and t>0:
        dz+=5.1*exp(-((sy/.36)**2))*ease(x,-240,-205)*ease(x,-107,-158)
    return (x,cy+sy*width,z+dz)
def paint_body(keys,kind,n,res):
    rings=[]; colors=[]
    for row in sample(keys,res):
        x=row[0]; rowp=[]; rowc=[]
        for j in range(n):
            a=tau*j/n
            t=sin(a)
            p=position(row,a,kind)
            c=skin(p,t,ease(x,128,202))
            if kind=='jaw':
                c=mix(c,mix(lip,fog,.29),ease(t,-.71,.03)*.55)
                c=mix(c,umber,ease(t,-.025,.115))
                c=mix(c,red,ease(t,.42,.99)*.45)
            elif kind=='body':
                c=mix(c,black,ease(x,122,153)*ease(t,.08,-.07)*.91)
                c=mix(c,umber,ease(x,130,159)*ease(t,-.23,-.72)*.9)
            rowp.append(p); rowc.append(c)
        rings.append(rowp);colors.append(rowc)
    flesh(rings,colors)
def curve_on(keys,kind,a,b,angle,side,n=64,lift=0):
    path=[]
    for j in range(n+1):
        t=j/n
        row=curve(keys,a+(b-a)*t)
        v=angle(row[0],t)
        p=position(row,v if side>0 else pi-v,kind)
        path.append((p[0],p[1]+side*lift*cos(v),p[2]+lift*sin(v)))
    return path
def taper(n,r):
    return [r*(.08+.92*min(1,j*.13,(n-1-j)*.13)) for j in range(n)]
def sideline(keys,kind,start,end,side):
    path=curve_on(keys,kind,start,end,lambda x,t:.475+.06*cos(.08*x+.55*side)+.025*sin(.16*x),side,90,.3)
    sweep(path,taper(len(path),.74),mix(deep,clay,.4),wet,7)
    for j in range(8,len(path)-3,8):
        x,y,z=path[j]
        ell((x,y,z),(1.46,1.,.93),kelp,wet,10,5)
def flecks(keys,kind,start,stop,count,side):
    for k in range(count):
        t=rng.uniform(start,stop)
        a=rng.uniform(.21,1.48)
        row=curve(keys,t)
        center=position(row,a if side>0 else pi-a,kind)
        p=V(center)
        if center[0]>150 and (abs(center[0]-185)<23 and .3<a<1.07 or center[0]>208 and a>.53):continue
        n=V((max(0,p.x-166)*.008,side*cos(a),sin(a))).normalized()
        r=rng.uniform(.85,3.36)
        c=mix(skin(p,sin(a)),rng.choice([jade,deep,reef,honey]),.48)
        oval(p-.14*n,n,(r*1.31,r*.9,r*.57),c,wet,8,4)
begin('NewtDetail')
paint_body(trunk,'body',144,8)
for s in (-1,1):
    if not sunken: sideline(trunk,'body',2.7,14.45,s)
    flecks(trunk,'body',2.9,14.38 if sunken else 19.8,50 if sunken else 112 if abyss else 197,s)
    start_feelers=len(points)
    # Broken sensory barbels follow the upper lip, keeping the jaw hinge free.
    if sunken: mire_face.barbels(module,s)
    elif abyss: abyss_body.barbels(module,s)
    for i in range(0 if abyss else 14):
        q=14.3+(i+rng.uniform(.08,.92))*.4
        a=rng.uniform(.08,.19)
        base=V(position(curve(trunk,q),a if s>0 else pi-a))
        outward=V((ease(q,14.,19.2),s*ease(q,20.1,16.),0.)).normalized()
        w=rng.uniform(6.,18.)
        h=rng.uniform(11.,31.)
        tip=base+outward*w+V((-rng.uniform(1.,8.),s*2.,-h))
        mid=base+outward*w*.87+V((0.,0.,-h*.28))
        ridge([base-outward*1.7,base+outward*3.,mid,tip],
              [1.38,1.13,.68,.055],mix(reef,honey,rng.random()*.47),wet,7,4)
        oval(base,outward,(1.6,2.,1.17),kelp,wet,8,4,axis=(0,0,1))
    if articulated: rig.feelers[s]=(start_feelers,len(points))
    # Short conical points interleave under the lip. They turn inward at the tips.
    for i in range(0 if abyss else 22):
        q=15.7+(i+rng.random()*.55)*.194
        row=curve(trunk,q)
        origin=V(position(row,.025 if s>0 else pi-.025))
        inward=V((-.75*ease(q,16.,19.6),-s*ease(q,20.,16.),0.)).normalized()
        origin+=inward*2.4
        reach=rng.uniform(1.9,4.2)
        ridge([origin,origin+V((0,0,-reach*.6)),origin+inward*.85+V((0,0,-reach))],
              [1.16,.7,.055],mix(fog,honey,.19),wet,6,2)
    for j in range(3):
        # Gently arc branching gill folds back toward the neck.
        coords=[]
        for k in range(24):
            u=k/23
            row=curve(trunk,9.5+.92*j+.81*u-.14*sin(pi*u))
            a=.06+u*1.24
            coords.append(position(row,a if s==1 else pi-a))
        sweep(coords,taper(len(coords),1.55-.15*j),mix(reef,kelp,.42),wet,10)
    for start,stop in [(2.75,5.7),(5.6,7.6),(8.35,11.4)]:
        path=curve_on(trunk,'body',start,stop,lambda x,t:.085*sin(x*.075+s)+.036*sin(x*.158+s*.89)-.085,s,42,.13)
        sweep(path,taper(len(path),.98),mix(reef,jade,.44),wet,8)
    # Soft lip margin and the pigmented commissure, both following the mouth contour.
    for a,r,col in [(.02,1.29,black),(.105,.92,mix(reef,jade,.54))]:
        if s>0:continue
        left=curve_on(trunk,'body',12.5,19.9,lambda x,t:a,-1,68)
        right=curve_on(trunk,'body',12.5,19.9,lambda x,t:a,1,68)
        x0,y0,z0=left[-1]
        path=left+[(x0+.54*(1-(j/6)**2),-y0*j/6,z0) for j in range(-5,6)]+right[::-1]
        sweep(path,taper(len(path),r),col,wet,9)
    ridge([(132,s*68.5,43),(143,s*72,40),(150,s*72.6,38.7),(159,s*73.2,38.8)],
          [.16,1.3,1.4,.18],umber)
    if not abyss:
        # FigJam section 24. The lid has fused into a sunken, puckered scar.
        n=V((.24,s*.62,.75)).normalized()
        center=V((184,s*52.7,62.3))
        start=len(points)
        scar=oval(center-2.6*n,n,(14.2,9.8,4.84),reef,wet,30,12)
        washed(start,lambda p:mix(skin(p,.5),umber,.32))
        for arch,h,r,shade in [(0,4.74,.59,black),(1.73,4.37,1.74,reef),
                                 (-1.64,4.38,1.25,kelp),(4.2,3.1,1.,umber),(-4.1,3.24,.66,reef)]:
            pts=[]; widths=[]
            for j in range(27):
                u=j/13-1
                f=(1-u*u)**.84
                pts.append(scar(12.2*u,-s*(arch*f-1.58*u+.4*sin(4.*u)),h*f+.4))
                widths.append(.14+r*f)
            sweep(pts,widths,shade,wet,8)
        # Nostrils nested in raised oval rims with rear folds.
        normal=V((.42,s*.29,.86)).normalized()
        p=V((219,s*25.5,60.05))
        nose=oval(p,normal,(7.5,4.95,2.25),reef,wet,24,11)
        oval(nose(.16,0,1.90),normal,(4.51,2.65,.64),black,wet,24,10)
        pts=[nose(4.83*cos(j*tau/36),3.05*sin(j*tau/36),2.17-.64*cos(j*tau/36)) for j in range(37)]
        sweep(pts,[1.24-.62*cos(j*tau/36) for j in range(37)],kelp,wet,9)
    if articulated:
        for front in (False,True):
            start=len(points)
            mire_limbs.build(module,s,front)
            rig.record_limb(start,len(points),s,front)
        continue
    # Limbs. The underside of each foot rests on the same plane as the trunk.
    for front in (False,True):
        dx=1 if front else -1
        shoulder=80 if front else -69
        tx=shoulder+dx*9
        path=[(shoulder,s*29,43),(shoulder-dx*12,s*51,37),
              (shoulder-dx*24,s*69,26),(shoulder-dx*22,s*83,20),
              (shoulder-dx*9,s*98,15),(tx,s*111,9)]
        start=len(points)
        ridge(path,[22,21,18.5,15.8,12.5,9],reef,wet,24,7)
        ell((tx,s*112,8),(18,13.3,8),reef,wet,24,12)
        washed(start,lambda p:skin(p,sat(p[2]/45)*1.58-.47+.20*cos(p[1]*.03)))
        for i in (-1,1):
            line=[(x+5*i,y,z+u) for (x,y,z),u in zip(path,[19,19.6,17.1,14.8,11,6])]
            ridge(line,[.14,.68,1.43,1.06,.62,.15],mix(reef,kelp,.78),wet,8,4)
        count=4 if front else 5
        tracks=[]
        for j in range(count):
            v=2*j/(count-1)-1
            reach=142-abs(v)*11+2*sin(j*3.1)
            toe=[(tx+v*10,s*110,9.6,5.3),
                 (tx+v*16+dx*3.7,s*119,7.1,5.08),
                 (tx+v*24+dx*6,s*(reach-7.),5.25,3.43),
                 (tx+v*29+dx*8,s*reach,4.3,3.02),
                 (tx+v*30.5+dx*8,s*(reach+2),4.13,1.06)]
            tracks.append(toe)
            start=len(points)
            steps=sample(toe,5)
            sweep([a[:3] for a in steps],[a[3] for a in steps],kelp,wet,11)
            ell(toe[-2][:3],(3.73,3.79,3.4),jade,wet,14,8)
            washed(start,lambda p:mix(skin(p,-.26),jade,ease(abs(p[1]),reach-10,reach+3)*.72))
        for tr,other in zip(tracks,tracks[1:]):
            # A thin, closed curved membrane with a scalloped free edge.
            rings=[]; colors=[]
            for j in range(10):
                t=j/9
                pts=[]; col=[]
                for i in range(20):
                    q=tau*i/20
                    u=.5+.5*cos(q)
                    w=t*(2.47-.69*sin(pi*u))+.21
                    a=curve(tr,w); d=curve(other,w)
                    p=tuple(a[k]+(d[k]-a[k])*u for k in range(3))
                    pts.append((p[0],p[1],p[2]-s*.88*sin(q)-.84*sin(pi*u)))
                    col.append(mix(reef,jade,.32+.35*t))
                rings.append(pts);colors.append(col)
            flesh(rings,colors)

# Fluted green-bronze remnant. The legs of an overturned fangding break through
# the hide. Keep its centre open for the platform's three-current landing mark.
def parasitic_vessel():
    rand=Random(23971)
    decay=Random(4517)
    iron,soot,oxide,bloom,chipped,rust,peat,root,blight,rot=map(colour,
        '33413D 172725 44675A 709280 948261 785436 3A2D25 4A392B 685035 907052'.split())
    casting='Carving'
    def xyz(x,y,z):
        return (x+.038*(z-112),y-.022*(z-112),z-.055*x+.031*y)
    def aging(base,p):
        x,y,z=p
        q=fbm(x+.91,y+3.17,z+.4,.096)
        lime=fbm(x-18.13,y+3.08,z+2.77,.213)
        base=mix(base,bloom,.71*ease(q+.58*lime,.03,.58))
        return value(mix(base,rust,.68*ease(lime-q,.19,.62)),.94+.38*lime)
    def oxidize(start,c):
        washed(start,lambda p:aging(c,p))
    def section(x,y,z,w,d,k):
        return [xyz(x+i,y+j,z) for i,j in [(-w+k,-d),(w-k,-d),(w,-d+k),(w,d-k),
               (w-k,d),(-w+k,d),(-w,d-k),(-w,-d+k)]]
    def bronze(rows,c=iron,m=casting):
        start=len(points)
        solid([section(*row) for row in rows],c,m)
        oxidize(start,c)
    def moulding(z1,z2,w,d,c,cut=6):
        bronze([(0,0,z1,w-1,d-1,cut),(0,0,z1+.94,w,d,cut),
                (0,0,z2-.94,w,d,cut),(0,0,z2,w-1,d-1,cut)],c)
    # Splayed mouth embedded in the body. A dark recessed frieze supports the relief.
    bronze([(0,0,65,54,31,8),(0,0,77,63,39,8),(0,0,91,64,40,7),
            (0,0,97,64,40,7),(0,0,118,59,36,7),(0,0,126,53,33,7),
            (0,0,130,49,29,6)],iron)
    moulding(84,91,67,43,oxide)
    moulding(91,95,66,42,soot)
    moulding(95,98,65.5,41.5,chipped)
    moulding(117,121,61,38,oxide)
    moulding(121,124,58,36,iron)
    # Mirrored square spirals, bordered by narrow grooves and rectangular spines.
    for s in (-1,1):
        for across,locations in ((True,(-39,-20,20,39)),(False,(-16,16))):
            def wall(u,z,raised=.77):
                if across:return xyz(u,s*(40-(z-97)*4/21+raised),z)
                return xyz(s*(64-(z-97)*5/21+raised),u,z)
            for center in locations:
                sense=copysign(1,center)
                motif=[(-9,-7.7),(7.8,-7.7),(7.8,7.4),(-7.1,7.4),(-7.1,-3.8),
                       (3.85,-3.8),(3.85,3.55),(-3.1,3.55),(-3.1,-.1),(.45,-.1)]
                start=len(points)
                sweep([wall(center+u*sense,107+v) for u,v in motif],1.39,oxide,casting,6)
                oxidize(start,mix(oxide,bloom,.47))
            for u in ((-50,0,50) if across else (0,)):
                ribs=[]
                for z,w,d in [(85,2.6,4),(92,4.3,7),(98,4.3,7),(99,3,5),
                              (114,3,5),(116,4.5,7),(121,4.5,7),(126,2.85,3)]:
                    off=40-(z-97)*4/21 if across else 64-(z-97)*5/21
                    ribs.append((u,s*off,z,w,d,1.12) if across else (s*off,u,z,d,w,1.12))
                bronze(ribs,oxide)
                sweep([wall(u,92,7),wall(u,98,7),wall(u,100,5),wall(u,114,5),
                       wall(u,116,7),wall(u,121,7)],.73,chipped,'Bronze',5)
    # Four hollow, fractured feet. Each torn edge has a different lean and silhouette.
    def stump(x,y,w,d,high,lean_x,lean_y):
        def base(t,scale):
            return (x+lean_x*t,y+lean_y*t,120+t*(high-120),w*scale,d*scale,2.1)
        bronze([base(0,1.23),base(.16,1.28),base(.19,1.08),base(.26,1.08)],oxide)
        bronze([base(.20,1.14),base(.235,1.16),base(.28,1.14)],chipped)
        start=len(points)
        rings=[section(*base(t,k)) for t,k in [(.14,1.06),(.43,1.),(.77,.89)]]
        outer=section(*base(1,.86))
        inner=section(*base(1,.60))
        heights=[rand.uniform(-4.2,3.6)+1.65*sin(j*1.9+x) for j in range(8)]
        heights[rand.randrange(8)]-=3.5
        rings.extend([[(a,b,z+heights[i]+shift) for i,(a,b,z) in enumerate(ring)]
                      for ring,shift in [(outer,0),(inner,-1.16)]])
        rings.append(section(*base(.52,.55)))
        solid(rings,iron,casting)
        oxidize(start,iron)
        for j in range(start+24,start+40):
            pigments[j]=aging(mix(chipped,oxide,.43),points[j])
        for j in range(start+40,start+48):pigments[j]=soot
        for side in (-1,1):
            edge=[]
            for t in (.27,.41,.68,.79):
                a,b,z,_,r,_=base(t,1.1-.26*t)
                edge.append(xyz(a,b+side*r,z))
            sweep(edge,[2.2,1.92,1.6,.34],oxide,casting,5)
        # Fractures pick up green oxide on one edge and expose dark metal on the other.
        sy=copysign(1,y)
        def on_foot(u,t,off=0):
            k=1.+(.89-1.)*(t-.43)/.34 if t>.43 else 1.06-.06*(t-.14)/.29
            a,b,z,_,r,_=base(t,k)
            return xyz(a+u*w,b+sy*(r+off),z)
        for lean in (-1,1):
            path=[on_foot(lean*u,t,.32) for u,t in [(.22,.91),(.14,.78),(.46,.61),(.31,.53),(.6,.32)]]
            sweep(path,[.74,1.02,.64,.49,.14],soot,casting,5)
            sweep([path[2],on_foot(.23*lean,.58,.59),on_foot(.15*lean,.43,.26)],
                  [.61,.46,.04],bloom,casting,5)
        for j in range(14):
            center=on_foot(decay.uniform(-.56,.56),decay.uniform(.29,.78),.21)
            a=decay.uniform(.36,1.4)
            ell(center,(a,.37,a*1.49),decay.choice((oxide,iron,soot,bloom,rust)),casting,6,3)
    for params in [(-38,-21,11.8,9.3,163,-6,-4),(-37,20,11.2,10,146,-10,7),
                   (38,-20,11,9.5,150,8,-5),(39,21,11.8,9,160,4,8)]:
        stump(*params)
    # Asymmetrically torn ribs puncture the upper silhouette at the rim.
    for x,y,h,dx,dy in [(-58,-25,142,-11,-8),(56,26,135,8,5),(4,-34,150,-8,-6),
                         (-6,34,139,6,6),(57,-14,132,11,-5),(-58,19,136,-9,4)]:
        bronze([(x,y,91,5.3,4.2,1.3),(x,y,112,5.46,4.55,1.6),
                (x+.27*dx,y+.3*dy,123,4.2,3.6,1.05),(x+dx,y+dy,h,1.2,.9,.4)],oxide)
    # The old crest survives as a recessed lozenge in the exposed underside.
    diamond=[(25,0),(0,21),(-25,0),(0,-21)]
    solid([[xyz(x*a,y*a,z) for x,y in diamond] for a,z in [(1.08,127),(1.04,130.7),(.93,131.3)]],soot,casting)
    for scale,height,width,c,m in [(1.02,130.9,1.2,chipped,casting),(.905,131.5,.59,turquoise,'Inlay')]:
        tube([xyz(x*scale,y*scale,height) for x,y in diamond+diamond[:1]],width,c,m,6,True)
    for j in (-1,0,1):
        extent=14-5*abs(j)
        sweep([xyz(j*6.65+1.36*sin(v*.39),v,132.16) for v in range(-extent,extent+1,2)],
              1.14,turquoise,'Radiance',7)
    # Deposits of compacted humus and roots engulf the lowest register on all sides.
    for side in (-1,1):
        for j in range(30):
            x=rand.uniform(-63,63)
            u=rand.uniform(0,1)
            y=side*(39.4+10.5*u)
            z=84-15*u+rand.uniform(-4.2,3.2)
            c=rand.choice((root,peat,blight,iron,rot))
            k=rand.uniform(2.,6.8)
            mark=len(points)
            ell((x,y,z),(k*1.58,k*.93,k*1.26),c,casting,7,4)
            for i in range(mark,len(points)):
                p,q,r=points[i]
                points[i]=(p+.56*sin(r+x),q+.56*sin(p-z),r+.72*cos(q+x))
                pigments[i]=value(c,.54+decay.random()*.8)
        for j in range(11):
            x=-59+j*11.7+rand.uniform(-3,3)
            offset=rand.uniform(-13,13)
            seed=rand.uniform(52,67)
            path=[(x+offset,side*44,seed),(x+offset*.52,side*54,seed+6),
                  (x+rand.uniform(-7,7),side*49.8,77),(x,side*43.6,85),
                  (x+offset*.36,side*42.2,92),(x+offset*.51,side*38,rand.uniform(96,109))]
            ridge(path,[.36,2.27,3.55,3.15,1.65,.17],rand.choice((peat,root,blight,iron)),casting,7,3)
            fork=decay.uniform(-18,18)
            ridge([path[4],(x+fork*.35,side*46,85),(x+fork,side*51,78),
                   (x+fork*1.29,side*57,68),(x+fork*1.65,side*51,seed-5)],
                  [.1,1.2,1.8,1.05,.1],decay.choice((root,blight,iron,oxide)),casting,5,3)
            if j%2:
                ridge([path[3],path[2],(x-offset,side*53,68),(x-offset-7,side*56,56)],
                      [1.64,2.1,1.12,.14],rot,casting,6,3)
        for j in range(10):
            y=rand.uniform(-34,34)
            x=side*63
            height=91-.012*y*y
            ell((x,y,height),(rand.uniform(4,8),5.4,6.2),rand.choice((root,blight,peat)),casting,8,5)
            ridge([(side*59,y,97),(side*65,y-4,height+2),(side*74,y,height-2),
                   (side*88,y+rand.uniform(-9,9),height-8)],[.15,2.4,1.52,.16],root,casting,6,3)
        # Alternating oval links dangle from torn lugs. A longer chain on the left.
        x0=side*24
        for j in range(8 if side<0 else 6):
            x=x0+side*(3.6*sin(j*.54)-.25*j)
            y=side*(44+17*ease(j,-.75,4))
            z=93-7.45*j
            a=.44 if j%2 else 1.42
            chain=[(x+cos(a)*3.35*cos(u*tau/12),y+sin(a)*3.35*cos(u*tau/12)
                    -side*1.7*sin(u*tau/12)*ease(j,5,1),z+5.28*sin(u*tau/12)) for u in range(13)]
            tube(chain,1.09,iron if j%2 else rust,'Bronze',6,True)
        ell((x0,side*43,94),(4.5,3.6,4.75),oxide,casting,12,7)
if articulated:
    mire_face.upper(module)
    if abyss: abyss_body.shoals(module)
    else: rig.infection(module)
    rig.bronze_start=len(points)
if abyss:
    abyss_relic.build(module)
else:
    parasitic_vessel()
    if articulated: rig.crown(module)

begin('NewtJaw')
paint_body(mandible,'jaw',80,6)
for s in (-1,1):
    if s<0:
        left=curve_on(mandible,'jaw',2.8,10.95,lambda x,t:-.13,-1,70)
        right=curve_on(mandible,'jaw',2.8,10.95,lambda x,t:-.13,1,70)
        x0,y0,z0=left[-1]
        path=left+[(x0+.5*(1-(j/6)**2),-y0*j/6,z0) for j in range(-5,6)]+right[::-1]
        sweep(path,taper(len(path),1.18),lip,wet,10)
    path=curve_on(mandible,'jaw',3.2,11.5,lambda x,t:.08,s,64)
    sweep(path,taper(len(path),.96),umber,wet,9)
    for j in range(2):
        path=curve_on(mandible,'jaw',3.7+j,8.4-.5*j,lambda x,t:-.48-j*.24+.035*sin(.16*x),s,51)
        sweep(path,taper(len(path),.83),mix(fog,kelp,.65),wet,8)
ell((178,0,37.1),(45,43,3.1),red,wet,44,16)
for s in (-1,1):
    ridge([(139,s*50,36.9),(166,s*59,37.6),(201,s*49,36.8),(227,s*24,38.4)],
          [1.3,1.5,1.3,.12],red,wet,8,6)

if articulated: mire_face.lower(module)

begin('NewtTail')
paint_body(fin,'tail',68,6)
for s in (-1,1):
    flecks(fin,'tail',2,6.82,28,s)
    sideline(fin,'tail',1.4,6.65,s)
path=curve_on(fin,'tail',.58,7.55,lambda x,t:pi/2,1,66)
sweep(path,taper(len(path),1.68),kelp,wet,11)
path=curve_on(fin,'tail',1.08,7.33,lambda x,t:pi/2,1,60,1.59)
sweep(path,taper(len(path),.72),mix(kelp,jade,.53),wet,8)

# Preserve the common origin for the articulated parts. Only the pads reach the floor.
for name,(_,_,verts,faces,paint) in parts.items():
    for i,(x,y,z) in enumerate(verts):
        if z<1.85:verts[i]=(x,y,max(0.,1.85*((max(0.,z-.05))/1.8)**1.5))
    print(name,'Z',min(p[2] for p in verts))

if articulated:
    rig.export(module)
else:
    objects={}
    manifest={}
    for name,(origin,parent,vs,fs,paint) in parts.items():
        label='SM_'+name
        data=b.data.meshes.new(label)
        data.from_pydata([(x,-y,z) for x,y,z in vs],[],[f[::-1] for f in fs])
        data.update()
        assert not data.validate(verbose=True),name
        data.polygons.foreach_set('use_smooth',[True]*len(fs))
        data.set_sharp_from_angle(angle=1.16)
        attr=data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        colors=array('f')
        uv=array('f')
        index=array('i')
        names=[]
        for f,(c,m) in zip(fs,paint):
            if m not in names:names.append(m)
            index.append(names.index(m))
            for vi in reversed(f):
                x,y,z=vs[vi]
                colors.extend((*tones[name].get(vi,c),1))
                uv.extend(((x+.34*z)/38.,(y+.69*z)/38.))
        for m in names:data.materials.append(slots[m])
        data.polygons.foreach_set('material_index',index)
        attr.data.foreach_set('color',colors)
        data.uv_layers.new(name='River').data.foreach_set('uv',uv)
        data.update()
        obj=b.data.objects.new(label,data)
        scene.collection.objects.link(obj)
        objects[name]=obj
        pivot=jaw_pivot if name=='NewtJaw' else tail_pivot if name=='NewtTail' else (0,0,0)
        obj['Hinge_UE_cm']=pivot
        obj.select_set(True)
        b.context.view_layer.objects.active=obj
        if '--quick' not in sys.argv:
            b.ops.export_scene.fbx(filepath=str(out/(label+'.fbx')),use_selection=True,object_types={'MESH'},
                axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)
        obj.select_set(False)
        tris=sum(len(f)-2 for f in fs)
        bounds=[[fn(col) for col in zip(*vs)] for fn in (min,max)]
        print('NEWT_DETAIL',label,len(vs),names,tris,bounds,flush=True)
        manifest[label]=dict(parent=None,origin=origin,slots=names,triangles=tris,bounds=bounds,hinge=pivot)
    if '--quick' not in sys.argv:
        (study/'parts.json').write_text(json.dumps(manifest,indent=2))
    for pitch in (0,-3,-5,-7,-9,-11):
        bottom=min(40+(x-135)*sin(radians(pitch))+(z-40)*cos(radians(pitch)) for x,y,z in parts['NewtJaw'][2])
        print('NEWT_JAW_Z',pitch,bottom,flush=True)
    scene.world=b.data.worlds.new('Spring light')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.066,.098,.117,1)
    for pt,energy,rgb,angle in [((175,115,240),3.5,(1,.91,.74),17),((110,-175,70),2,(.56,.82,1),16),((-115,-99,72),3.5,(.53,.91,1),18)]:
        b.ops.object.light_add(type='SUN',location=pt)
        light=b.context.object
        light.rotation_euler=(-V(pt)).to_track_quat('-Z','Y').to_euler()
        light.data.energy=energy
        light.data.color=rgb
        light.data.angle=radians(angle)
    b.ops.object.camera_add(location=(405,820,360))
    cam=scene.camera=b.context.object
    def pose(eye,target,span):
        cam.location=eye
        cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.type='ORTHO'
        cam.data.ortho_scale=span
        cam.data.clip_end=5000
    pose((405,820,360),(0,0,56),540)
    scene.render.resolution_x=1280
    scene.render.resolution_y=744
    scene.cycles.samples=4
    scene.cycles.max_bounces=2
    scene.render.filepath='//NewtDetail.png'
    b.ops.object.select_all(action='DESELECT')
    for scr in b.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.shading.color_type='VERTEX'
                v.shading.show_cavity=True
                v.overlay.show_overlays=False
                v.region_3d.view_distance=465
                v.region_3d.view_location=(0,0,48)
                v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
    if '--publish' in sys.argv:
        dest=root/'Art/JinCi_NewtDetail.blend'
        assert not dest.exists(),'Preserve existing artist edits. Choose a fresh target.'
        b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    if '--preview' in sys.argv:
        b.ops.mesh.primitive_plane_add(size=5000,location=(0,0,-.2))
        floor=b.data.materials.new('Slate water')
        floor.use_nodes=True
        floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.024,.048,.065,1)
        b.context.object.data.materials.append(floor)
        if '--quick' in sys.argv:
            scene.render.resolution_percentage=80
            scene.cycles.samples=2
        def snap(label):
            scene.render.filepath=str(study/(label+'.png'))
            b.ops.render.render(write_still=True)
        snap('Newt')
        pose((444,302,134),(180,0,45),205)
        snap('Face')
        from mathutils import Matrix
        for name,ang,axis,pivot in [('NewtJaw',5,'Y',jaw_pivot),('NewtTail',-10,'Z',tail_pivot)]:
            objects[name].matrix_world=Matrix.Translation(pivot) @ Matrix.Rotation(radians(ang),4,axis) @ Matrix.Translation(-V(pivot))
        pose((532,145,105),(172,0,50),186)
        snap('Jaw')
        pose((123,750,212),(0,0,54),526)
        snap('Open')
