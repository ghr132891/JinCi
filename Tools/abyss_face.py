"""Blind spring guardian, in the pre-deformation frame of newt_detail.

The board shows a sunken orbit, a low snout and glimpses of small teeth.
The shape of each sealed membrane, upper palate and sensory pits is our own.
"""
from math import cos, sin, pi, exp, sqrt
from random import Random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mire_face import _tuck, lower as _tongue


def _bell(x):
    return exp(-x*x)


def _socket(g,skin,side,nostril):
    # Use the same tangent frame for the orbit and nares. The two cutouts
    # differ in size, inclination and curvature. Both sit in the actual hide.
    if nostril:
        center=V((221.,side*23.2,59.8))
        normal=V((.416,.258*side,.872)).normalized()
        width,span=9.3,6.9
        nx,na=22,30
    else:
        center=V((184.,side*52.7,62.3))
        normal=V((.24,.62*side,.75)).normalized()
        width,span=21.,15.2
        nx,na=42,44
    axis=V((1.,0.,0.))
    axis=(axis-normal*axis.dot(normal)).normalized()
    brow=normal.cross(axis)*(-side)
    def project(u,v):
        curve=(.274*u+.048*sin(4.*u) if nostril else -.164*u+.038*sin(6.*u))
        p=center+axis*(u*width)+brow*((v+curve)*span)
        hit=skin.ray_cast(p+normal*29.,-normal,58.)[0]
        return hit if hit is not None else p-normal*5.

    # A wrinkled margin turns into an unlit fold. The back half of each
    # section is buried to keep the outer edge from floating off the face.
    rows=[]; shades=[]
    for j in range(nx+1):
        u=2*j/nx-1
        row=[]; colors=[]
        for k in range(na):
            a=2*pi*k/na
            v=sqrt(1.-.992*u*u)*(.57*cos(a)+.43*cos(a)**3)
            p=project(u,v)
            skin_color=g.mix(g.skin(p,.56,1),g.reef,.26)
            color=skin_color
            if sin(a)>0:
                depth=sin(a)*sqrt(1.-.993*u*u)
                y=v+.019*sin(u*9.+side)+.036*sin(13.*u+8.*v)*v
                radius=sqrt((u*1.42)**2+((3.36 if nostril else 2.39)*y)**2)
                radius+=.039*sin(16.*u+9.*y)*sin(8.*y+1.3)
                rim=_bell((radius-.765)/.183)
                ripple=_bell((radius-1.18-.083*sin(6.*u))/.118)
                patch=g.ease(radius,.884,.397)
                seam=_bell(y/.067)*g.ease(abs(u),.69,.35)
                puff=g.ease(y,-.08,.56)
                lift=.59+(1.86+1.66*puff)*rim+1.21*ripple
                lift+=.33*sin(11.*v+5.*u)*sin(17.*u-4.*v)
                lift*=.84 if nostril else 1.
                lift=lift*depth-.34*(1.-depth)-.67*(1.-depth)**4
                color=g.mix(skin_color,g.kelp,.32*rim)
                color=g.mix(color,g.umber,.24*ripple)
                color=g.mix(color,g.black,.96*patch)
                color=g.mix(color,g.colour('09080C'),seam*.98)
            else:
                lift=-1.28+sin(a)*2.01
            row.append(p+normal*lift)
            colors.append(color)
        if side>0:
            row.reverse();colors.reverse()
        rows.append(row);shades.append(colors)
    g.flesh(rows,shades,g.wet)

    if nostril:
        for i in range(6):
            angle=i*2.111+1.3*side
            u,v=1.31*cos(angle),1.15*sin(angle)
            r=1.09+.61*sin(i*4.)
            g.oval(project(u,v),normal,(r*1.69,r*.82,r*.79),
                   g.mix(g.reef,g.kelp,.38+.3*sin(angle)),g.wet,9,5)
        for i in (-1,1):
            path=[project(u/16,i*.16*(1.-(u/11)**2))+normal*.47 for u in range(-10,11)]
            _tuck(g,path,.31,g.reef,6)
        return
    for lip in (-1,1):
        # Two dark, puckered leaves converge over the closed eye. An
        # incomplete return fold on either end leads into the cheek.
        rim=[]; crease=[]
        for j in range(25):
            u=(j/12-1)*.514
            arc=1.-(u/.514)**2
            y=lip*(.012+.112*arc)+.021*sin(11*u)
            rim.append(project(u,y)+normal*(.36+.54*arc))
            crease.append(project(u,y*1.51)+normal*.39)
        _tuck(g,rim,.33,g.colour('393232') if lip<0 else g.colour('252121'))
        _tuck(g,crease,.29,g.black,6)
        for branch in range(3):
            path=[]
            for j in range(21):
                t=j/20
                u=lip*(.487+(.39+.122*branch)*t)
                v=(branch-1)*(.039+.28*t)+.057*sin(pi*t)+.022*sin(t*8+branch)
                path.append(project(u,v)+normal*(.39*sin(pi*t)-.42))
            _tuck(g,path,.83-.16*branch,g.mix(g.reef,g.kelp,.57))
    for j in range(8):
        u=.111*j-.458
        v=.387+.048*sin(j*2.19+side)
        p=project(u,v)+normal*(.44+.51*abs(u))
        g.oval(p,normal,(1.72,.93,.73),g.mix(g.reef,g.kelp,.54),g.wet,8,4)


def _socket_bases(g,faces):
    # Inspect only the whisker ranges supplied by the rig. The reversed
    # first cap and next cross section give a root and a growth direction
    # independent of the number, thickness or curvature of the barbels.
    ranges=tuple(g.rig.feelers.values())
    for cap in faces:
        if len(cap)!=7 or cap[0]<cap[-1]:
            continue
        if not any(a<=cap[-1] and cap[0]+7<b for a,b in ranges):
            continue
        center=sum((V(g.points[i]) for i in cap),V())/7.
        after=sum((V(g.points[i+7]) for i in cap),V())/7.
        outward=(after-center).normalized()
        yield center+outward*1.86,outward


def _teeth(g,s):
    # Resample the projecting lip by distance. Slight gaps and alternating
    # heights keep the teeth legible in the thin gap above the jaw.
    rng=Random(779+s)
    path=g.curve_on(g.trunk,'body',15.55,20.56,lambda x,t:.029,s,87)
    interval=rng.uniform(1.,3.)
    gum=g.colour('825540')
    ivory=g.colour('E5CCA3')
    for i,(a,b) in enumerate(zip(path,path[1:])):
        step=V(b)-V(a)
        interval-=step.length
        if interval>0.:continue
        origin=V(b)
        outward=V((-s*step.y,s*step.x,0.)).normalized()
        origin+=outward*rng.uniform(.42,1.07)
        r=rng.uniform(.62,1.27)
        depth=rng.uniform(2.26,4.73)+.41*sin(i)
        slant=step.normalized()*rng.uniform(-.72,.72)
        track=[]; sizes=[]
        for t,w in ((0.,.75),(.21,.95),(.45,.74),(.71,.42),(1.,.143)):
            track.append(origin+outward*(.71*sin(t*pi)-.88*t*t)+slant*t+V((0.,0.,.54-t*depth)))
            sizes.append(r*w)
        start=len(g.points)
        g.sweep(track,sizes,ivory,g.wet,7)
        tone=g.value(ivory,rng.uniform(.56,1.))
        g.washed(start,lambda p:g.mix(gum,tone,g.ease(origin.z-p[2],.07,depth*.72)))
        interval+=rng.uniform(3.15,5.41) if rng.random()<.85 else 6.1


def upper(g):
    faces=next(fs for _,_,vs,fs,_ in g.parts.values() if vs is g.points)
    roots=list(_socket_bases(g,faces))
    # Carve the depressions into the original skin before laying on the
    # fine ridges. Existing colour samples follow the deformed vertices.
    for i,(x,y,z) in enumerate(g.points):
        if x<153 or z<43:continue
        side=1 if y>0 else -1
        p=V((x,y,z))
        for center,n,width,span,depth in (
            ((184.,52.7*side,62.3),(.24,.62*side,.75),10.3,7.1,4.4),
            ((221.,23.2*side,59.8),(.416,.258*side,.872),4.8,2.56,2.12)):
            normal=V(n).normalized()
            delta=p-V(center)
            h=delta.dot(normal)
            cross=normal.cross(V((1.,0.,0.))).normalized()
            radius=(delta.dot(cross.cross(normal))/width)**2+(delta.dot(cross)/span)**2
            if radius<6.:
                gain=exp(-radius)*g.ease(h,-12.,-6.)
                p-=normal*(depth*gain)
                if i in g.pigments:
                    g.pigments[i]=g.mix(g.pigments[i],g.black,.83*gain)
        g.points[i]=tuple(p)
    skin=BVHTree.FromPolygons(g.points,[f for f in faces if g.points[f[0]][0]>122
                                      and g.points[f[0]][2]>36])
    for s in (-1,1):
        _socket(g,skin,s,False)
        _socket(g,skin,s,True)
        _teeth(g,s)
        for i in range(4):
            path=g.curve_on(g.trunk,'body',10.15+.77*i,15.18+.312*i,
                            lambda x,t:.173+.092*i+.045*sin(8*t+s*.41+i)+.086*(1-t)**2,
                            s,31,-.41)
            _tuck(g,path,1.37-.177*i,g.mix(g.kelp,g.reef,.67))
            for j in range(5):
                n=3+5*j+round(1.8*sin(i*2.514+j*3.67))
                r=1.26+.64*sin(n+s*3.58+i*2.74)
                x,y,z=path[n]
                g.oval((x,y,z+.47),(0,s,.23),(r*1.68,r,r),
                       g.mix(g.reef,g.kelp,.31+.25*cos(j)),g.wet,8,4)
        for k in range(3):
            path=g.curve_on(g.trunk,'body',14.15+.14*k,20.1-.28*k,
                            lambda x,t:-.31-.19*k-.18*t,s,33,-.15)
            _tuck(g,[(x,y,z-.21) for x,y,z in path],.83+.11*k,
                  g.mix(g.umber,g.colour('914D39'),.74-.17*k),8)
    for i,(p,n) in enumerate(roots):
        socket=g.oval(p,n,(3.25,3.56,2.43),g.mix(g.lip,g.reef,.63),
                      g.wet,12,6,axis=(0,0,1))
        arc=[socket(2.51*cos(a*.29),2.61*sin(a*.29),1.63) for a in range(-8,9)]
        _tuck(g,arc,.49,g.mix(g.jade,g.reef,.41+.19*sin(2.7*i)),6)


def lower(g):
    _tongue(g)
    # Short soft sensory lobes follow the moving chin. Keep the lower
    # margin dark so it does not turn into a second bright line of teeth.
    rng=Random(389)
    for s in (-1,1):
        for j in range(16):
            q=5.4+(j+.29*rng.random())*.329
            p=g.position(g.curve(g.mandible,q),-.162 if s>0 else pi+.162,'jaw')
            n=(.11+.64*g.ease(q,6.,10.),s*g.ease(q,11.,8.),-.45)
            r=rng.uniform(.59,1.47)
            g.oval(p,n,(r*1.38,r,r*.85),g.mix(g.lip,g.reef,rng.random()),g.wet,8,4)
