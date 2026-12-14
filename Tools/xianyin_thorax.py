"""Xianyin. Casting on the bowed wood core and the long hanging silk.
Dimensions in cm. +X points to the audience. Use the same neck eye for all poses.
"""
from math import cos, sin, pi, tau
from random import Random
from pilgrim_shapes import joint, add, value, colour, tube, ell, circ, smooth
import theatre_body as thorax
import xianyin_votive as votive
from muling_body import weather

bronze, rim, burn, dark, ash, bronze2, pale, black, silk, cinnabar, rot = map(colour,
    '776048 C59C66 3B2B1F 211B18 806549 4C675A AD9065 2B211B C29251 773220 53462B'.split())
M,W,S='Bronze','Carving','Silk'


def shell(eye):
    joint('XianyinBody',(0,0,0))
    rng=Random(133)
    # Retain the timber back, pivot bosses and old tattered harness.
    thorax.elm, thorax.redwood, thorax.verdigris, thorax.brass=map(
        colour,'493125 6B432D 3A5144 7F5C3B'.split())
    thorax._shell(rng)
    thorax._mounts()
    thorax._tattered(rng)
    at=thorax._at
    # Two bands of carved elm converge into the collar. Leave a generous
    # opening between the three chased straps to see the fibres of the stave.
    heart,split,highlight,jade,glint=map(colour,'543324 201513 9B6B45 296958 7A9B76'.split())
    for side in (-1,1):
        for n in range(6):
            def rib(i,da=0,h=0):
                t=i/35.
                a=.115+n*.217+.16*sin(t*7.5+n*.25)+.053*sin(t*13)
                return at(2.25+8.18*t,side*(a*(.72+.28*sin(pi*t))+da),3.+h+sin(pi*t))
            tube([rib(i) for i in range(36)],[2.2+2.1*sin(pi*i/35) for i in range(36)],
                 value(heart,rng.uniform(.8,1.25)),W,7)
            for j in range(4):
                start=2+7*j+rng.randrange(4)
                tube([rib(i,.026*sin(i+j),2.4+1.6*sin(pi*i/35)) for i in range(start,start+8)],
                     [.12,.39,.55,.42,.31,.23,.18,.04],highlight if j==2 else split,W,4)
    for row,u in enumerate((2.48,5.0,7.58,9.83)):
        def curved(a,h,dt=0):
            return at(u+dt+.37*cos(2*a),a,h+.37*cos(7*a))
        for c,w,d,h in ((burn,3.9,-.02,6.1),(bronze,2.18,0,8.45),
                        (rim,.78,-.097,9.15),(bronze2,1.1,.11,8.6)):
            tube([curved(tau*j/48,h,d) for j in range(49)],w,c,M,6,True)
        for j in range(12):
            ell(curved(tau*j/12,10.),(1.61,1.61,1.61),rim if j%3 else bronze2,M,7,4)
        if row==3: continue
        for side in (-1,1):
            volute=[(.32,0),(.63,.29),(1.08,.54),(1.49,.50),(1.58,.34),
                    (1.39,.175),(1.17,.195),(1.12,.29),(1.22,.347)]
            for h,c in [(9.,bronze),(11.02,rim)]:
                smooth([at(u+t,side*a,h) for t,a in volute],
                       [w*(1. if h==9. else .26) for w in (1.8,2.7,3.2,2.9,2.5,2.6,2.3,1.6,.56)],c,M,7,3)
            for i in range(3):
                smooth([at(u+.41+t,side*(.43+i*.21+a),8.7) for t,a in
                        [(0,0),(.18,.05),(.37,.14),(.57,.13),(.81,.02)]],
                       [.4,2.2,2.81,1.94,.29],bronze2 if i==1 else bronze,M,6,2)
        # Drop-shaped jade in a raised double bezel, seated over the dark planks.
        k=1. if row==2 else .63
        for h,w,c in [(8.5,2.2,burn),(10.9,1.,rim)]:
            tube([at(u+1.19+.49*k*cos(a),k*.152*sin(a)*(1.+.32*cos(a)),h)
                  for a in (tau*i/24 for i in range(25))],w,c,M,6,True)
        tube([at(u+1.19+t*k,0,10.) for t in (-.43,-.21,.08,.24,.43)],
             [r*k for r in (.44,3.64,6.65,6.48,.72)],jade,M,10)
        ell(at(u+1.25,.044,10.+k*5.8),(1.39,1.25,1.98),glint,M,7,4)
    # Collar links and an open, weight-bearing rivet for the long streamer.
    x,y,z=eye
    for s in (-1,1):
        tube([(78,19*s,211),(62,16*s,195),(x-3,y+s*5,z+5),(x,y,z+3)],[5,4.7,3.3,2.7],bronze,M,9)
        tube([(69,19*s,204),(59,17*s,195),(x-6,y+s*6,z+6)],1.2,rim,M,6)
        for j in range(2):
            line=[(30,49*s,247),(43,(51+j)*s,197),(48,(44+j)*s,150-16*j),
                  (59,34*s,161-16*j),(73,21*s,199)]
            smooth(line,1.12,bronze if j else burn,M,6,4)
    circ(x,y,z,5.4,6.1,2.24,bronze,M,18)
    weather('XianyinBody')


def offerings():
    votive.build()
    joint('XianyinSilk',(0,0,0))
    for j in range(4):
        votive._link(0,0,-3-j*6.,(j+1)*pi/2,3.5,4.9,1.2,rim if j==1 else bronze)
    votive._coin(0,0,-29,.11)
    for s in (-1,1):
        tube([(0,0,-30),(0,s*15,-44),(0,s*20,-50)],[2.,1.06,1.98],bronze,M,8)
        tube([(0,0,-36),(0,s*6,-44),(0,0,-49)],1.41,rim,M,6)
        ell((0,s*21,-50),(2.34,2.34,2.34),rim,M,9,5)
    tube([(0,-21,-50),(0,21,-50)],2.08,ash,W,10)

    # Warp the whole strip, including the ink and split thread ends. The
    # centre cut reaches higher than the two tips and tears to one side.
    rng=Random(2014)
    cols,rows=24,70
    cut=(44,39,33,38,24,13,25,34,40,53,55,52,49,41,37,25,31,13,6,0,8,23,15,21,26)
    def silk_at(y,d,h=0.):
        t=d/209
        yy=y*(1.-.025*sin(9*t))+t*16-10*sin(5*t)
        xx=8*sin(5*t)+t*(.58*y*sin(5*t+.5)+2.3*cos(.39*y+9*t)+2.*sin(.82*y-8*t))
        return xx+h,yy,-50-d
    holes=set()
    for x,y in [(0,18),(23,23),(2,34),(0,45),(21,49),(19,61),(6,56),(0,63),(20,66)]:
        holes.update([(x,y),(x,y+1),(x,y+2),(x+(1 if x<=11 else -1),y+1)])
    verts,faces,tones=[],[],[]
    for j in range(rows+1):
        for i in range(cols+1):
            t=j/rows
            depth=209*t-cut[i]*max(0,(t-.68)/.32)**1.045
            y=(i/cols-.5)*38
            if i in (0,cols) or (i,j) in holes:
                y+=rng.uniform(-.66,.66)
            verts.append(silk_at(y,depth))
            if j==rows or i==cols or (i,j) in holes: continue
            k=j*(cols+1)+i
            faces.append((k,k+cols+1,k+cols+2,k+1))
            c=rot if i in (0,23) or j<2 or (i+1,j) in holes else pale if i in (1,22) else silk
            if j in (2,4) or i in (2,21) and j%7==0: c=cinnabar
            tones.append(value(c,(1.+.09*sin(i*.86+j*.23)-.42*t*t)*rng.uniform(.89,1.11)))
    used=sorted({i for f in faces for i in f})
    ix={v:i for i,v in enumerate(used)}
    add([verts[i] for i in used],[tuple(ix[i] for i in f) for f in faces],tones.__getitem__,S)

    def mark(path,c=black):
        # Short spans stay close to the deformed cloth at grazing angles.
        verts=[]
        for a,b in zip(path,path[1:]):
            dy,dz=b[0]-a[0],b[1]-a[1]
            dist=(dy**2+dz**2)**.5
            n=max(2,int(dist//1.6))
            for j in range(n+1):
                t=j/n
                y,d,w=[v+(u-v)*t for v,u in zip(a,b)]
                for s in (-1,1):
                    verts.append((y+s*w*dz/dist,d-s*w*dy/dist))
        for sign in (-1,1):
            add([silk_at(y,d,sign*.53) for y,d in verts],
                [(i,i+1,i+3,i+2) for i in range(0,len(verts)-2,2) if verts[i]!=verts[i+2]],c,S)
    # Seal, broken strings and ink handprints, invented for the cloth.
    for s in (-1,1):
        mark([(s*12,10,.6),(s*10,29,1.3),(0,32,.7)],cinnabar)
        mark([(0,13,.48),(s*10,20,1.82),(0,26,.85)])
    mark([(0,16,.26),(0,22,2.33),(0,25,.7)])
    # Five separate brush strokes taper towards the fingertips.
    for i in range(3):
        start=38+39*i
        hand=1 if i%2 else -1
        for j in range(-2,3):
            h=start+abs(j)*2.2+(3.8 if j==-2 else 0)
            mark([(j*5*hand,h,.23),((j*4.55-1)*hand,h+6,1.46),
                  ((j*3.3-1.7)*hand,start+17,1.6),((j*1.45+.3)*hand,start+23,.86)])
        mark([(-8,start+16,.34),(-3,start+19,3.6),(2,start+20,4.9),(7,start+16,.7)])
        mark([(0,start+22,2.6),(2*hand,start+27,1.8),(-7*hand,start+31,.23)])
        mark([(-11,start+33,.25),(4,start+31,1.15),(11,start+35,.34)],cinnabar)
    mark([(-5,157,.7),(-7,166,1.1),(5,165,.78),(5,157,1.01),(-6,158,.74)],cinnabar)
    for i in (2,4,5,10,15,18,19,22):
        p=verts[rows*(cols+1)+i]
        x,y,z=p
        tube([p,(x+1,y+1,z-3),(x+1,y+3,z-rng.uniform(5,12))],[.58,.28,.06],ash,S,4)
