"""Qiansi. Casting on the bowed wood core and the long hanging silk.
Dimensions in cm. +X points to the audience. Use the same neck eye for all poses.
"""
from math import cos, sin, pi, tau
from random import Random
from pilgrim_shapes import joint, parts, add, value, colour, tube, ell, circ, smooth
import theatre_body as thorax
import nuo_votive as votive
from muling_body import weather

bronze, rim, burn, dark, ash, bronze2, pale, black, silk, cinnabar, rot = map(colour,
    '776048 C59C66 3B2B1F 211B18 806549 4C675A AD9065 2B211B C5A773 773220 53462B'.split())
M,W,S='Bronze','Carving','Silk'


def shell(eye):
    joint('QiansiBody',(0,0,0))
    rng=Random(133)
    # Retain the timber back, pivot bosses and old tattered harness.
    thorax.elm, thorax.redwood, thorax.verdigris, thorax.brass=map(
        colour,'41352F 5A4230 414C3E 795A35'.split())
    thorax._shell(rng)
    thorax._mounts()
    thorax._tattered(rng)
    at=thorax._at
    # A series of pierced flanges taper along the spine. Each pair of
    # scalloped copper ribs converges at a lozenge on the breastbone.
    for i,u in enumerate((2.5,3.73,5.17,6.75,8.2,9.62,10.29)):
        def curved(a,h,dt=0):
            return at(u+dt+.33*cos(2*a),a,h+.43*cos(7*a))
        for c,w,d,h in [(dark,3.9,-.03,2.3),(bronze,3.1,0,4.6),(rim,1.08,.05,7.41),
                         (bronze2,1.74,.18,4.1)]:
            tube([curved(tau*j/48,h,d) for j in range(49)],w,c,M,7,True)
        for j in range(16):
            a=tau*j/16
            ell(curved(a,7.1),(1.66,1.66,1.66),rim if (i+j)%3 else bronze2,M,7,4)
        if i>=5: continue
        for side in (-1,1):
            path=[(0,0,6.2),(.12,.27,9.),(.46,.44,10.),(.73,.49,10),(.94,.409,9.),
                  (1.05,.24,8.2),(.91,.148,8.5),(.76,.221,8.6),(.83,.296,8.6)]
            for dz,c in [(0,bronze),(3.1,rim)]:
                smooth([at(u+t,a*side,h+dz) for t,a,h in path],
                       [w*(.33 if dz else 1) for w in (2,3.1,4.2,4.9,4.1,3.4,2.9,2.1,.65)],c,M,6,3)
            for j in range(4):
                # Vanes sit above the staves, leaving the timber visible in the slots.
                a=.47+j*.23
                line=[at(u+.03+k*.22,side*(a+.14*sin(k*pi/6)),3.7+3.4*sin(k*pi/6)) for k in range(7)]
                tube(line,[1.81,3.12,3.2,3.15,2.84,2.1,.59],bronze if j%2 else burn,M,6)
                tube([at(u+.03+k*.22,side*(a+.14*sin(k*pi/6)),6.1+3.4*sin(k*pi/6))
                      for k in range(7)],.69,pale,M,5)
        p=at(u+.59,0,8.6)
        ell(p,(5.12,6.88,5.3),burn,M,12,6)
        ell(at(u+.59,0,12.15),(3.7,4.22,4.8),rim if i==4 else bronze2,M,10,5)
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
    weather('QiansiBody')


def offerings():
    # Keep the lateral chime geometry and finial sockets. Muted warm patina
    # distinguishes these from the high-contrast red interactive releases.
    votive.flax,votive.ochre,votive.ink,votive.cast,votive.brass,votive.patina=map(
        colour,'BA986A 99724D 392F23 89673F B99054 4D6049'.split())
    votive.build()
    parts['QiansiVotive']=parts.pop('NuoVotive')
    joint('QiansiSilk',(0,0,0))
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
    cut=(30,21,17,8,0,4,10,13,26,35,41,52,58,55,51,43,31,29,24,12,16,22,23,30,34)
    def silk_at(y,d,h=0.):
        t=d/209
        yy=y*(1.-.025*sin(9*t))+t*17-8*sin(5*t)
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
    # An invented seal of an eye above three interrupted ripples.
    for s in (-1,1):
        mark([(s*12,10,.6),(s*10,29,1.3),(0,32,.7)],cinnabar)
        mark([(0,13,.48),(s*10,20,1.82),(0,26,.85)])
    mark([(0,16,.26),(0,22,2.33),(0,25,.7)])
    for i in range(3):
        start=37+39*i
        direction=-1 if i==1 else 1
        mark([(-11,start+8,.44),(-3,start+6,1.44),(6,start+2,1.94),(10,start+5,.1)])
        mark([(0,start-1,.27),(-1,start+12,2.44),(2,start+28,1.84),(-4,start+24,.31)])
        for s in (-1,1):
            mark([(direction*s*8,start+7,.36),(s*4,start+15,1.63),
                  (s*12,start+22,1.38),(s*11,start+24,.08)])
        mark([(-10,start+32,.5),(2,start+30,1.68),(12,start+33,.17)],rot if i==1 else black)
    mark([(-5,157,.7),(-7,166,1.1),(5,165,.78),(5,157,1.01),(-6,158,.74)],cinnabar)
    for i in (2,4,5,10,15,18,19,22):
        p=verts[rows*(cols+1)+i]
        x,y,z=p
        tube([p,(x+1,y+1,z-3),(x+1,y+3,z-rng.uniform(5,12))],[.58,.28,.06],ash,S,4)
