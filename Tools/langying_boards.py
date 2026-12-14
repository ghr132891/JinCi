"""Staggered stage boards. UE centimetres, X along a bay, -Y toward the well.

The narrow brass caps sit on the outside of the aperture. The stressed
floor remains at Z=0 on the same four gameplay boxes in RafterGallery.
"""
from math import sin,cos,tau
from random import Random
from pilgrim_shapes import parts,colour,value,joint,solid,loom,add

P,W,M='Plank','Carving','Bronze'
seam,bed,bronze,head,patina,rub,wax=map(colour,
    '2C211A 473124 594834 966B41 566057 B48251 4A3021'.split())
tones=list(map(colour,'94603C 906448 805439 925F43 8C5B3D 9D6744 8A5C40'.split()))
# Map each piece independently. In T_Timber the long fibres run along V.
offsets={}
bays={}


def uv(key,i):
    shift=offsets.get((key,i))
    if not shift: return None
    phase,length=shift
    vs,fs=parts[key][2:4]
    return [(vs[v][1]/128.+phase,vs[v][0]/403.+length) for v in fs[i]]


def outline(a,b,c,d,clip,step):
    x0,x1,y0,y1=a+step,b-step,c+step,d-step
    return [(x0+clip,y0),(x1-clip,y0),(x1,y0+clip),(x1,y1-clip),
            (x1-clip,y1),(x0+clip,y1),(x0,y1-clip),(x0,y0+clip)]


def slab(a,b,c,d,z,h,tint,slot):
    xy=[(a,c),(b,c),(b,d),(a,d)]
    solid([[(x,y,v) for x,y in xy] for v in (z,h)],tint,slot)


def pin(x,y,z,r,weather):
    # A nail set in an iron-stained recess. The top is flattened, no knobs
    # to catch a silhouette or cast an outsized shadow by the red warning.
    n=6
    profile=[(-.21,1.55),(.059,1.44),(.103,.93),(.221,.74)]
    rings=[[(x+r*w*cos(tau*i/n),y+r*w*sin(tau*i/n),z+h) for i in range(n)] for h,w in profile]
    solid(rings,lambda i:value((seam,wax,rub,head)[min(3,i//n)],weather),M)


def board(key,a,b,c,d,rng,studs=True):
    # A narrow rolled highlight catches along the sawn edges. Split the
    # bevel into two planes so the top can stay flat at grazing angles.
    a+=rng.uniform(.11,.26)
    b-=rng.uniform(.11,.26)
    c+=.18
    d-=.18
    z=rng.uniform(-.103,-.018)
    tint=value(rng.choice(tones),rng.uniform(.91,1.08))
    h=rng.uniform(.49,.76)
    clip=rng.uniform(.57,1.35)
    # Cut a hard break at the flat face. Smoothing across this last
    # shoulder would turn each board into a visible cylinder from afar.
    section=[(-9.5,0),(-1.06,0),(z-.425,h*.55),(z,h)]
    rings=[[(x,y,t) for x,y in outline(a,b,c,d,clip,step)] for t,step in section]
    start=len(parts[key][3])
    def col(i):
        if i==25: return tint
        return value(tint,(.34,.68,1.24,.32)[min(3,i//8)]*(.86 if i%8 in (2,6) else 1.))
    solid(rings,col,P)
    off=rng.random(),rng.random()
    for index in range(start,len(parts[key][3])):
        offsets[key,index]=off
    if not studs:return
    # Offset the two sides of a joint. Some boards were fastened with a
    # single nail. Split ends begin near one of these old fastenings.
    for s,end in ((1,a),(-1,b)):
        x=end+s*rng.uniform(5.1,8.6)
        y=rng.uniform(c+7,d-7)
        pin(x,y,z,rng.uniform(.91,1.25),rng.uniform(.78,1.25))
        if rng.random()<.34:
            y2=c+d-y
            if abs(y2-y)>11:
                pin(x+s*1.7,y2,z,.94,.88)
        if rng.random()>.48:continue
        length=rng.uniform(17,57)
        path=[]
        for i,w in enumerate((.16,.34,.42,.23,.19,.03)):
            xx=end+s*(1.25+length*(i/5)**1.62)
            yy=y+rng.uniform(-.55,.55)+i*.23
            path.extend([(xx,yy+v*w,z+.049) for v in (-s,s)])
        add(path,[(i,i+2,i+3,i+1) for i in range(0,10,2)],wax,W)


def corner(s):
    # Small bronze elbows cap the junction with the return at either end.
    a,b=sorted((s*800,s*848))
    for lo,z,h,c in [(0,-.46,.37,bronze),(3,.32,.66,patina),(7,.61,.86,bronze)]:
        xy=outline(a,b,-600,-552,2.2,lo)
        solid([[(x,y,t) for x,y in xy] for t in (z,h)],c,M)
    for dx in (9,39):
        for dy in (9,39):
            pin(s*(800+dx),-600+dy,.86,1.72,1.04)
    cx=s*824
    loom([(z,r,r,cx,-576) for z,r in ((.82,11),(1.2,10),(1.35,7),(1.49,6),(1.7,3))],
         lambda i:(bronze,rub,patina,head,rub)[min(4,i//12)],M,12)


def build(long):
    key='LangyingLong' if long else 'LangyingShort'
    joint(key,(0,0,0))
    half=1400 if long else 550
    rng=Random(1430+long)
    # The dark continuous underlayer spans the joints, stopping behind
    # the fascia. Only the two long sides extend over all four corners.
    slab(-half,half,-598,0,-82,-8.6,bed,W)
    heights=[0.]
    for i in range(1,16):
        heights.append(-34.5*i+rng.uniform(-1.7,1.7))
    heights.append(-552.)
    bays[key]=[]
    for i,(d,c) in enumerate(zip(heights,heights[1:])):
        # Stagger the joints over alternate supports. Avoid a repeated
        # stripe across the full width of the gallery.
        phase=(123.,-103.,17.,-213.,216.,-8.,-140.)[i%7]
        if long:
            if i in (8,11):phase=130.
            span=486.+rng.uniform(-28,35)
            joints=[phase+k*span+rng.uniform(-11,11) for k in range(-3,4)]
        else:
            joints=[phase+k*363+rng.uniform(-13,13) for k in range(-1,2)]
        ends=[-half]+[x for x in joints if -half+117<x<half-117]+[half]
        for a,b in zip(ends,ends[1:]):
            bays[key].append((a,b,c,d))
            board(key,a,b,c,d,rng)
    if long:
        for s in (-1,1):
            a,b=sorted((s*800,s*1400))
            for j in range(2):
                c=-600+j*24
                board(key,a,b,c,c+24,rng,False)
                bays[key].append((a,b,c,c+24))
            corner(s)
