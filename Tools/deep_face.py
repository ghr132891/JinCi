"""The spring guardian's muzzle in the undeformed bind frame (cm).

FigJam shows a short, low mouth, a dark degenerate socket and thin barbels.
The pressed eyelid, sensory folds and occasional inward teeth are interpretations.
"""
from math import cos, sin, pi, exp, sqrt
from random import Random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mire_face import _tuck, lower as _tongue


def barbels(g, s):
    """Grow whole feelers in the contiguous range consumed by mire_rig."""
    # The outer pair hangs almost vertically, the central pair fans forward.
    # Bend in both axes, with a faint hook and a broken, shorter filament.
    for j,(q,a,reach,drop,bow) in enumerate((
            (14.83,.167,12.8,15.3,1.5),
            (15.88,.122,23.3,25.9,-3.2),
            (16.53,.19,14.4,13.1,2.3),
            (17.51,.144,27.2,26.8,4.6),
            (18.71,.123,19.6,21.8,-2.4),
            (19.55,.094,10.4,15.3,1.7))):
        q+=.118*s*sin(2.*j+.7)
        a+=.018*s*cos(j+.32)
        p=V(g.position(g.curve(g.trunk,q),a if s>0 else pi-a))
        n=V((g.ease(q,13.2,19.3),s*g.ease(q,20.4,16.5),.0)).normalized()
        transverse=V((-n.y*s,n.x*s,0.))
        reach*=1.+.105*s*cos(2.36*j)
        drop*=1.+.058*s*sin(3.7*j)
        root=1.02+reach*.016
        path=[]; widths=[]
        for k in range(25):
            t=k/24.
            along=-2.89+(reach+2.89)*sin(1.79*t)+2.4*t**3*cos(7.*t+j+s)
            drift=bow*(sin(pi*t)**2-.65*t**2)+1.42*t**3*sin(t*8.+j)
            sag=drop*t**1.56+2.25*sin(2.*pi*t)*t-3.42*sin(pi*t)
            path.append(p+n*along+transverse*drift-V((0.,0.,sag)))
            widths.append(.053+root*(1.-t)**.78*(1.+.62*exp(-(t/.129)**2)+.044*sin(36*t+j)))
        first=len(g.points)
        g.sweep(path,widths,g.reef,g.wet,8)
        for i in range(first,len(g.points)):
            t=((i-first)//8)/24.
            stain=.21*max(0.,cos(t*23.+j*1.31))**4
            color=g.mix(g.colour('433939'),g.colour('9F8A6E'),.08+.32*t+stain)
            g.pigments[i]=g.mix(g.deep,color,g.ease(t,-.035,.21))


def _socket(g, skin, side, nostril):
    if nostril:
        center=V((221.,side*23.2,59.8))
        normal=V((.416,.258*side,.872)).normalized()
        width,span=8.9,6.7
        nx,na=26,30
    else:
        center=V((184.,side*52.7,62.3))
        normal=V((.24,.62*side,.75)).normalized()
        width,span=20.,14.25
        nx,na=46,52
    axis=V((1.,0.,0.))
    axis=(axis-normal*axis.dot(normal)).normalized()
    brow=normal.cross(axis)*(-side)

    def project(u,v):
        line=.34*u if nostril else -.127*u+.052*sin(4.3*u+.14*side)
        p=center+axis*(u*width)+brow*((v+line)*span)
        hit=skin.ray_cast(p+normal*29.,-normal,58.)[0]
        return hit if hit is not None else p-normal*5.

    # Continuous sculpt on the real cheek. The membrane rolls in from
    # above like a hood. The shorter underside gathers towards the snout.
    rows=[]; shades=[]
    for j in range(nx+1):
        u=2.*j/nx-1.
        row=[]; colors=[]
        for k in range(na):
            a=2*pi*k/na
            v=sqrt(1.-.994*u*u)*(.58*cos(a)+.42*cos(a)**3)
            p=project(u,v)
            color=g.mix(g.skin(p,.58,1),g.reef,.29)
            if sin(a)>0:
                t=sin(a)*sqrt(1.-.995*u*u)
                q=v+.017*sin(13.*u+side)+.047*v*sin(8.*u-5.*v)
                r=sqrt((u*1.79)**2+(q*(3.92 if nostril else 2.44))**2)
                r+=.043*sin(11.*u+6.*q)*sin(8.*q+2.4)
                hood=g.ease(q,-.18,.28)
                lid=exp(-((r-.711)/(.148+.096*hood))**2)
                crease=exp(-((r-.991)/.117)**2)
                fold=exp(-((r-1.22-.124*sin(7.*u))/.158)**2)
                ripple=.17*sin(17.*u+7.*q)*sin(13.*q-4.*u)
                cap=exp(-(r/.43)**2)
                slit=exp(-((q+.018)/.047)**2)*g.ease(abs(u),.48,.26)
                lift=.43+(1.09+1.62*hood)*lid+.73*fold+ripple+1.27*cap-.34*slit
                lift*=.56 if nostril else 1.
                lift=t*lift-.63*(1.-t)**2-.38*(1.-t)
                color=g.mix(color,g.kelp,(.23+.14*hood)*lid)
                color=g.mix(color,g.black,.61*crease)
                color=g.mix(color,g.colour('171419'),g.ease(r,.743,.446))
                color=g.mix(color,g.colour('080709'),.93*slit)
            else:
                lift=-1.17+1.83*sin(a)
            row.append(p+normal*lift)
            colors.append(color)
        if side>0:
            row.reverse();colors.reverse()
        rows.append(row);shades.append(colors)
    g.flesh(rows,shades,g.wet)

    # Neither pupil nor free-standing globe. Two low crests join at a
    # pinched seam, and short branching folds carry on beyond the orbit.
    if nostril:
        for h in (-1,1):
            path=[project(j/17.,h*.134*(1.-(j/11)**2))+normal*.43 for j in range(-10,11)]
            _tuck(g,path,.31,g.deep,6)
        return
    for h in (-1,1):
        ledge=[]; slit=[]
        for k in range(29):
            u=(k/14.-1.)*.38
            depth=1.-(u/.38)**2
            v=h*(.015+.074*depth)-.017*sin(13.*u+side)
            ledge.append(project(u,v)+normal*(.67+.91*depth))
            slit.append(project(u,v*.05-.017*sin(13.*u+side))+normal*(.55+.93*depth))
        _tuck(g,ledge,.26,g.colour('473933' if h<0 else '2A2322'))
        if h>0:
            _tuck(g,slit,.21,g.colour('060609'),6)
        for i in range(4 if h<0 else 2):
            path=[]
            for j in range(21):
                t=j/20.
                u=h*(.41+(.54+.114*i)*t)
                v=(i-1.1)*(.026+.39*t)+.068*sin(pi*t)+.024*sin(t*8.+i)
                path.append(project(u,v)+normal*(.47*sin(pi*t)-.37))
            _tuck(g,path,.79-.096*i,g.mix(g.reef,g.kelp,.47))


def _teeth(g,s):
    """Short uneven enamel slivers, recessed behind the dark rolled lip."""
    rng=Random(178+s)
    path=g.curve_on(g.trunk,'body',15.27,20.21,lambda x,t:.025,s,149)
    interval=rng.uniform(1.,3.)
    gum,ivory=map(g.colour,('5E3932','C5AD83'))
    for a,b in zip(path,path[1:]):
        step=V(b)-V(a)
        interval-=step.length
        if interval>0.:continue
        outward=V((-s*step.y,s*step.x,0.)).normalized()
        origin=V(b)+outward*rng.uniform(-.59,.48)
        r=rng.uniform(.52,.97)
        depth=rng.uniform(2.14,3.93)
        slant=step.normalized()*rng.uniform(-.88,.62)
        track=[]; sizes=[]
        for t,w in ((0.,.83),(.22,1.),(.46,.79),(.69,.52),(.89,.31),(1.,.12)):
            track.append(origin+outward*(.64*sin(t*pi)-1.17*t*t)+slant*t+V((0.,0.,.41-t*depth)))
            sizes.append(r*w)
        start=len(g.points)
        g.sweep(track,sizes,ivory,g.wet,7)
        tone=g.value(ivory,rng.uniform(.54,.89))
        g.washed(start,lambda p:g.mix(gum,tone,g.ease(origin.z-p[2],.36,depth*.73)))
        interval+=rng.uniform(2.7,4.46) if rng.random()<.8 else rng.uniform(5.,7.)


def _cheek(g,s):
    # Wide, low pleats gathered at the jaw hinge. Stagger the ends and
    # change the cross sections so they read as loose skin, not wire.
    for i,(u0,u1,a0,a1,size) in enumerate((
            (10.37,14.96,.57,.164,1.93),
            (11.42,16.38,.639,.16,1.52),
            (12.48,15.28,.679,.39,1.18),
            (14.49,17.31,.369,.207,.94))):
        rows=[]; tones=[]
        for k in range(34):
            t=k/33.
            key=g.curve(g.trunk,u0+t*(u1-u0))
            mid=a0+(a1-a0)*t+.062*sin(6.*t+s*.36+.76*i)
            taper=.044+.956*sin(pi*t)**.73
            row=[]; dye=[]
            for j in range(14):
                a=j*2.*pi/14.
                v=mid+.061*size*cos(a)*taper
                pt=V(g.position(key,v if s>0 else pi-v))
                n=V((.07,s*cos(v),sin(v)))
                f=(.54+.31*cos(a))*size
                lift=sin(a)*taper*size-.73+.57*taper-.21*f
                row.append(pt+n*lift)
                c=g.mix(g.skin(pt,sin(v),1),g.reef,.31)
                dye.append(g.mix(c,g.kelp,.18*cos(a)+.18))
            if s>0:
                row.reverse();dye.reverse()
            rows.append(row);tones.append(dye)
        g.flesh(rows,tones,g.wet)


def _camber(g):
    # Run identically on both pieces, including the gums and whiskers.
    # Keep the hinge and floor contact fixed while softening the lip line.
    for i,(x,y,z) in enumerate(g.points):
        if x<138.:continue
        arc=g.ease(x,138.,185.)*g.ease(z,14.,30.)*g.ease(z,56.,39.)
        offset=1.49*sin((x-151.)*.081)+.43*sin(y*.13+.074*x)+.17*sin(.36*y-.44*x)
        g.points[i]=(x,y,z+offset*arc)


def upper(g):
    faces=next(fs for _,_,vs,fs,_ in g.parts.values() if vs is g.points)
    for i,(x,y,z) in enumerate(g.points):
        if x<153. or z<43.:continue
        s=1 if y>0 else -1
        p=V((x,y,z))
        for center,n,width,span,depth in (
            ((184.,52.7*s,62.3),(.24,.62*s,.75),11.1,8.21,5.6),
            ((221.,23.2*s,59.8),(.416,.258*s,.872),5.13,3.15,2.66)):
            normal=V(n).normalized()
            delta=p-V(center)
            cross=normal.cross(V((1.,0.,0.))).normalized()
            r=(delta.dot(cross.cross(normal))/width)**2+(delta.dot(cross)/span)**2
            if r<6.:
                gain=exp(-r)*g.ease(delta.dot(normal),-12.,-6.)
                p-=normal*(depth*gain)
                if i in g.pigments:
                    g.pigments[i]=g.mix(g.pigments[i],g.black,.89*gain)
        g.points[i]=tuple(p)
    skin=BVHTree.FromPolygons(g.points,[f for f in faces if g.points[f[0]][0]>122
                                      and g.points[f[0]][2]>36])
    for s in (-1,1):
        _socket(g,skin,s,False)
        _socket(g,skin,s,True)
        _cheek(g,s)
        _teeth(g,s)
        for k in range(3):
            path=g.curve_on(g.trunk,'body',14.15+.14*k,20.1-.28*k,
                            lambda x,t:-.31-.19*k-.18*t,s,33,-.15)
            _tuck(g,[(x,y,z-.21) for x,y,z in path],.83+.11*k,
                  g.mix(g.umber,g.colour('914D39'),.74-.17*k),8)
    _camber(g)


def lower(g):
    # The mandible loft is the first solid. Its closing cap precedes the
    # added pleats. Detect the cap so changing ring resolution stays safe.
    faces=g.parts['NewtJaw'][3]
    end=max(next(f for f in faces if len(f)>4 and f[-1]>f[0]))
    _tongue(g)
    for i,(x,y,z) in enumerate(g.points):
        if x<128. or z>35.:continue
        # Sink the added ridges at unequal intervals, leaving short
        # exposed slivers of skin instead of three concentric stripes.
        if i>end:
            pull=g.ease(z,35.,28.)*(.98+.39*sin(.108*x+.43*z+.027*y))
            g.points[i]=(x,y*(1.-.018*pull),z+.72*pull)
        elif i in g.pigments:
            stain=g.ease(z,35.,19.)*(.26+.14*sin(x*.089+y*.17))
            g.pigments[i]=g.mix(g.pigments[i],g.reef,stain)
    _camber(g)
