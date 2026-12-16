"""Zesui. Folded wet rosettes and sparse emergent flower sprays, in court cm."""
from math import cos,sin,pi,tau,hypot
from random import Random
from pathlib import Path
import sys
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import tingpu as bed

geo=bed.geo
up=Vector((0,0,1))
rng=Random(20671)
counts=dict(leaves=0,stalks=0,buds=0,flowers=0,sheaths=0,shoots=0)


def radial(a):
    return Vector((cos(a),sin(a),0))


def patch(vertices,faces,dyes,uv):
    start=len(geo.faces)
    geo.add(vertices,faces,dyes.__getitem__,'Leaf')
    for j,f in enumerate(faces):
        bed.corners[bed.part][start+j]=[uv[k] for k in f]


def leaf(origin,a,size,rank):
    # A narrow petiole, flared shoulders, a creased midrib and a rolled margin.
    along,across=radial(a),radial(a+pi*.5)
    reach=size*(.51+.52*rank)
    height=size*(1.19-.60*rank)
    width=size*rng.uniform(.18,.285)
    turn=rng.uniform(-.89,.89)
    phase=rng.uniform(0,tau)
    dye=geo.colour(rng.choice(('4F8260','729657','6E995C','8BA454','6E9051','84A951')
                              if rank<.86 else ('868B4D','899851','AC9654')))
    pts,faces,uv,colors=[],[],[],[]
    rows=((0,.055),(.27,.062),(.39,.46),(.56,.96),(.72,1),(.86,.76),(.96,.33),(1,.027))
    for j,(t,r) in enumerate(rows):
        arc=height*(1.59*t-.65*t**3-.29*rank*t**4)
        mid=origin+along*reach*t**1.4+up*arc+across*.18*turn*size*sin(pi*t)
        tilt=turn*t+.17*sin(phase+t*6)
        for k in (-1,-.33,0,.33,1):
            curl=.19 if k==0 else -.035 if abs(k)<.9 else .19+.12*cos(phase+8*t+k)
            p=mid+width*r*(across*(k*cos(tilt))+up*(k*sin(tilt)+curl)-along*(.13*k*k))
            pts.append(tuple(p))
            uv.append((2.5+.5*k,t))
        if j:
            for lane in range(4):
                i=(j-1)*5+lane
                faces.append((i,i+1,i+6,i+5))
                colors.append(geo.value(dye,(.41+.64*t)*(.91,1.11,1.,.84)[lane]))
    patch(pts,faces,colors,uv)
    counts['leaves']+=1


def stem(nodes,radii,hue,n=5):
    # A closed cross-section. Stem, calyx and petals use the same wind field.
    pts,faces,uv,colors=[],[],[],[]
    axis=(nodes[-1]-nodes[0]).normalized()
    side=axis.orthogonal().normalized()
    other=axis.cross(side)
    for j,(mid,r) in enumerate(zip(nodes,radii)):
        for k in range(n):
            t=tau*k/n
            p=mid+r*(side*cos(t)+other*sin(t))
            pts.append(tuple(p))
            uv.append((4.5,max(0.,min(1.,(p.z+700)/70))))
            if j:
                i=(j-1)*n+k
                h=(j-1)*n+(k+1)%n
                faces.append((i,h,h+n,i+n))
                colors.append(geo.value(geo.colour(hue),.87+.1*cos(t)))
    patch(pts,faces,colors,uv)


def bloom(base,a,r,closed):
    aim=(radial(a)+up*rng.uniform(.52,1.55)).normalized()
    x=radial(a+pi*.5)
    y=aim.cross(x)
    if closed:
        stem([base,base+aim*r*.58,base+aim*r*1.16],[.15*r,.34*r,.035*r],'CEB875',6)
        counts['buds']+=1
        return
    counts['flowers']+=1
    # Three concave petals around a raised, ochre heart.
    for petal in range(3):
        phi=tau*petal/3+.41*a
        along=x*cos(phi)+y*sin(phi)
        across=y*cos(phi)-x*sin(phi)
        pts,faces,uv,colors=[],[],[],[]
        for j,(t,w) in enumerate(((0,.03),(.38,.32),(.76,.51),(.98,.29),(1.04,.04))):
            for k in (-1,0,1):
                p=base+r*(t*along+k*w*across+(.56*t*t+.16*abs(k)*w)*aim)
                pts.append(tuple(p))
                uv.append((5.5+.44*k,t))
            if j:
                i=3*j-3
                faces.extend(((i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4)))
                for shade in (.92,1.):
                    colors.append(geo.value(geo.colour('F0CA79' if j==1 else 'F6E9C4'),shade))
        patch(pts,faces,colors,uv)
    stem([base,base+aim*r*.32,base+aim*r*.48],[.23*r,.22*r,.035*r],'D39539',7)


def sheath(base,angle,h,reach,width,dye,bract=False):
    # Folded leaf sheath wraps the flower stem before arching down. Smaller
    # versions form basal shoots. Bracts share their parent stalk's UV band.
    pts,faces,uv,colors=[],[],[],[]
    direction,side=radial(angle),radial(angle+pi*.5)
    curve=sin(angle*7.34)
    for j,(t,w) in enumerate(((0,.21),(.24,.49),(.44,.86),(.66,1.),(.86,.54),(1.,.035))):
        mid=base+direction*(reach*t**1.9)+up*(h*(1.83*t-1.19*t**3)) + side*(curve*t*h*.13)
        for k in (-1,0,1):
            p=mid+w*width*(k*side+up*(k*curve*t*.67+(.32 if not k else -.06)))
            pts.append(tuple(p))
            uv.append((4.5 if bract else .5+.5*k,t))
        if j:
            i=3*j-3
            faces.extend(((i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4)))
            for shade in (.84,1.09):
                colors.append(geo.value(geo.colour(dye),(.32+.73*t)*shade))
    patch(pts,faces,colors,uv)


def raceme(x,y,h,bearing):
    counts['stalks']+=1
    root=Vector((x,y,-703.2))
    flow=radial(bearing)
    def at(t):
        return root+h*(up*t+flow*.21*t*t+radial(bearing+1.55)*.079*sin(pi*t))
    for j in range(7):
        size=(1.-.104*j)*h
        sheath(root,bearing+2.4*j,size*.54,(h-size)*.46+6,1.4+1.1*sin(j*.59),
               ('649252','7E9D4B','758E47','729354','5E823F','858542','907642')[j])
        counts['sheaths']+=1
    ts=(0,.23,.45,.62,.76,.89,1.)
    stem([at(t) for t in ts],[.67-.47*t for t in ts],'9AA050')
    for j,t in enumerate(ts[3:]):
        sheath(at(t),bearing+2.4*j+.2,4.4-j*.61,4.1-j*.72,.86,'A4B361',True)
        for k in range(2 if j<3 else 1):
            a=bearing+2.4*j+k*pi
            length=h*(.18-.039*j)*rng.uniform(.76,1.24)
            p=at(t)
            end=p+length*(radial(a)+up*.68)
            stem([p,p+length*(radial(a)*.39+.061*up),p+length*(radial(a)*.75+.28*up),end],
                 [.29,.24,.2,.14],'B1AC63',4)
            bloom(end,a,rng.uniform(2.1,3.65)*(1.-.11*j),j==3 or (j==2 and k==1))


def understory(starts,x,y,flow,sign,scale):
    # Keep the arch visible. Anchor all roots in mud outside the stair cheeks.
    def open_soil(px,py):
        return (abs(px-1450*(1 if px>0 else -1))>254 and
                hypot(px-1720,py+1900)>182 and abs(abs(py)-1480)>38)
    spread=[]
    for px,py in starts:
        if len(spread)==5 or not open_soil(px,py): continue
        if any(hypot(px-u,py-v)<19 for u,v in spread): continue
        spread.append((px,py))
        angle=rng.random()*tau
        count=rng.randint(5,7)
        size=rng.uniform(18,27)*(.56+.49*scale)
        for j in range(count):
            leaf(Vector((px,py,-702.1)),angle+j*2.39996,size*rng.uniform(.76,1.17),j/(count-1))
    for j,d in enumerate((-75,-24,48,87)):
        px=x+sign*(27+17*cos(j*3.66))
        py=y+d*scale
        if not open_soil(px,py) or any(hypot(px-u,py-v)<11 for u,v in spread): continue
        origin=Vector((px,py,-701.8))
        for k in range(4):
            sheath(origin,flow+2.4*k+.76*j,14-2*k,4+2.15*k,1.9,('83994C','6F934D','768A47','91864C')[k])
        counts['shoots']+=1
    for k in range(2 if scale>.88 else 1):
        for offset in (1,-1,2,-2):
            px=x+sign*(14+9*k)
            py=y+offset*(31+26*k)
            if open_soil(px,py):
                raceme(px,py,rng.uniform(57,70)*scale*(1.-.32*k),flow+sign*(k-.46))
                break


bed.build('Zesui',understory)
print('JC_ZESUI',counts)
