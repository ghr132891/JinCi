"""Chenyuan, in the original articulated bind frame (cm).

FigJam 23 informs the low broad muzzle, vestigial eyes and drooping feelers.
The cloudy film, stippled skin, chipped teeth and unequal brows are sculpt
interpretations. Keep the seal and all three existing material slots intact.
"""
from math import cos, sin, pi, exp, sqrt
from random import Random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mire_face import _tuck, lower as _tongue


def barbels(g, s):
    """Grow whole feelers in the contiguous range consumed by mire_rig."""
    # Different root heights interrupt the row of feelers along the lip.
    # Bend in both axes, with a faint hook and a broken, shorter filament.
    for j,(q,a,reach,drop,bow) in enumerate((
            (14.61,.241,14.2,20.1,-3.2),
            (15.58,.098,21.3,26.7,4.1),
            (16.19,.228,10.2,13.8,2.3),
            (17.43,.129,25.6,27.8,5.2),
            (18.37,.294,17.2,25.7,-3.6),
            (19.67,.174,12.6,22.4,2.6))):
        q+=.154*s*sin(2.*j+.7)
        a+=.037*s*cos(j+.32)
        p=V(g.position(g.curve(g.trunk,q),a if s>0 else pi-a))
        n=V((g.ease(q,13.2,19.3),s*g.ease(q,20.4,16.5),.0)).normalized()
        transverse=V((-n.y*s,n.x*s,0.))
        reach*=1.+.105*s*cos(2.36*j)
        # Leave room for feeler pitch and the downward roll of the entire jaw.
        drop=min(p.z-13.6,drop*(1.+.082*s*sin(3.7*j)))
        root=.79+reach*.014
        path=[]; widths=[]
        for k in range(25):
            t=k/24.
            along=-2.89+(reach+2.89)*sin(2.03*t)+2.4*t**3*cos(7.*t+j+s)
            drift=bow*(sin(pi*t)**2-.65*t**2)+1.42*t**3*sin(t*8.+j)
            sag=drop*t**1.34+2.53*sin(2.*pi*t)*t-2.18*sin(pi*t)
            path.append(p+n*along+transverse*drift-V((0.,0.,sag)))
            widths.append(.053+root*(1.-t)**.78*(1.+1.23*exp(-((t-.073)/.111)**2)+.044*sin(36*t+j)))
        first=len(g.points)
        g.sweep(path,widths,g.reef,g.wet,8)
        for i in range(first,len(g.points)):
            t=((i-first)//8)/24.
            stain=.21*max(0.,cos(t*23.+j*1.31))**4
            color=g.mix(g.colour('433939'),g.colour('A49174'),.04+.26*t+stain)
            g.pigments[i]=g.mix(g.deep,color,g.ease(t,-.035,.21))


def _orbit(g, skin, side):
    # Project both sides into their actual cut sockets. All of the blind
    # membrane belongs to the same patch as its rim, including the fold
    # that partly covers it on one side. There is no exposed eyeball.
    center=V((184.,side*52.7,62.3))
    normal=V((.24,.62*side,.75)).normalized()
    axis=V((1.,0.,0.))
    axis=(axis-normal*axis.dot(normal)).normalized()
    up=normal.cross(axis)*(-side)
    cloud=g.colour('9D8F70' if side<0 else '918774')
    if g.futan:
        cloud=g.colour('6F6959' if side<0 else '655F54')
    rim=g.colour('463734')
    blood=g.colour('281B20')
    def cast(u,v):
        line=-.176*u+.066*sin(5.*u+.63*side)
        p=center+axis*(20.*u)+up*(15.*(v+line))
        hit=skin.ray_cast(p+normal*29.,-normal,58.)[0]
        return hit if hit is not None else p-normal*5.

    rows=[]; tints=[]
    for j in range(53):
        u=j/26.-1.
        row=[]; colors=[]
        for k in range(64):
            a=2*pi*k/64
            v=sqrt(1.-.994*u*u)*(.67*cos(a)+.33*cos(a)**3)
            p=cast(u,v)
            color=g.mix(g.skin(p,.58,1),g.reef,.21)
            if 0<k<32:
                # Shift the remnant off the lid axis. A recessed amber ash
                # tint catches grazing light without giving it a pupil.
                x=u+.059*side+.038*sin(9.*v+side)
                y=v+.036*sin(9.*u+side)+.12*x
                tiny=exp(-((x/.186)**2+(y/(.138+.014*side))**2))
                r=sqrt((x*2.18)**2+(y*2.84)**2)
                edge=r+.082*sin(13.*u-5.*y)*sin(7.*v+side)
                hood=g.ease(y,-.08,.27)
                broken=g.ease(sin(13.*u+2.4*side+6.*v)+.65*sin(16.*v),-.73,.71)
                ledge=exp(-((edge-.82)/(.16+.114*hood))**2)*(.15+.85*broken)
                welt=exp(-((edge-1.31-.17*sin(8.*u+side))/.18)**2)
                pit=exp(-((edge-.49)/.19)**2)
                grain=sin(27.*x+16.*y)*sin(24.*y-9.*x+side)
                cover=g.ease(r,.33,.85)
                h=.51+2.64*tiny+(1.44+1.72*hood)*ledge-.27*pit
                h+=cover*(.87*welt+.36*grain+.34*sin(18.*x+6.*v))
                taper=sin(a)*sqrt(1.-.995*u*u)
                if g.futan:
                    # A smooth dark crescent buried under the sloping brow.
                    # The remnant has a film, with no pupil or iris.
                    h = h*.76+1.44*exp(-((x/.266)**2+(y/.19)**2))
                    h += 1.17*hood*exp(-((r-.77)/.19)**2)
                lift=taper*h-.98*(1.-taper)**2
                color=g.mix(color,rim,.53*ledge)
                color=g.mix(color,blood,.43*welt)
                color=g.mix(color,g.black,.84*g.ease(r,.85,.31))
                color=g.mix(color,cloud,tiny**(.42 if g.futan else .69))
            else:
                lift=-.98+1.46*sin(a)
            row.append(p+normal*lift)
            colors.append(color)
        if side>0:
            row.reverse();colors.reverse()
        rows.append(row);tints.append(colors)
    g.flesh(rows,tints,g.wet)

    # Small dermal clusters trail off the broken orbit towards the nose.
    # Bury the base of each papilla beneath its cast point on the cheek.
    rng=Random(1490+side)
    for u0,v0,n in ((-.52,.27,8),(-.36,-.34,5),(.39,.33,7),(.68,-.11,6),(.91,.24,5)):
        for j in range(n):
            u=u0+rng.uniform(-.145,.145)
            v=v0+rng.uniform(-.12,.12)
            p=cast(u,v)
            r=rng.uniform(.61,1.92)
            c=g.mix(g.skin(p,.58,1),rng.choice((rim,g.kelp,g.jade)),rng.uniform(.25,.63))
            g.oval(p-normal*.11,normal,(r*1.24,r*.93,r*rng.uniform(.63,1.03)),
                   c,g.wet,8,4,axis=axis)


def _teeth(g,s):
    """Short uneven enamel slivers, recessed behind the dark rolled lip."""
    rng=Random(178+s)
    path=g.curve_on(g.trunk,'body',14.89,20.28,lambda x,t:.025,s,149)
    interval=rng.uniform(1.,3.)
    gum,ivory=map(g.colour,('5E3932','C5AD83'))
    for a,b in zip(path,path[1:]):
        step=V(b)-V(a)
        interval-=step.length
        if interval>0.:continue
        outward=V((-s*step.y,s*step.x,0.)).normalized()
        origin=V(b)+outward*rng.uniform(-.59,.48)
        r=rng.uniform(.41,.82)
        depth=rng.uniform(1.97,4.91)
        slant=step.normalized()*rng.uniform(-1.09,.89)
        track=[]; sizes=[]
        for t,w in ((0.,.83),(.22,1.),(.46,.79),(.69,.52),(.89,.31),(1.,.12)):
            track.append(origin+outward*(.64*sin(t*pi)-1.17*t*t)+slant*t+V((0.,0.,.41-t*depth)))
            sizes.append(r*w)
        start=len(g.points)
        g.sweep(track,sizes,ivory,g.wet,7)
        tone=g.value(ivory,rng.uniform(.65,.96))
        g.washed(start,lambda p:g.mix(gum,tone,g.ease(origin.z-p[2],.36,depth*.73)))
        interval+=rng.uniform(1.79,3.26) if rng.random()<.82 else rng.uniform(4.3,6.1)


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
        # Flatten and flare the front third, with a longer transition from
        # the shoulders. Carry the lip, its roots and the palate together.
        front=g.ease(x,150.,228.)
        crown=g.ease(x,141.,213.)*g.ease(z,42.,74.)
        drop=3.09*front*g.ease(z,12.,33.)+4.02*crown
        flare=1.+.092*front*g.ease(z,11.,33.)
        g.points[i]=(x,y*flare,z+offset*arc-drop)


def upper(g):
    from deep_face import _socket as deep_socket
    faces=next(fs for _,_,vs,fs,_ in g.parts.values() if vs is g.points)
    for i,(x,y,z) in enumerate(g.points):
        if x<153. or z<43.:continue
        s=1 if y>0 else -1
        p=V((x,y,z))
        for center,n,width,span,depth in (
            ((184.,52.7*s,62.3),(.24,.62*s,.75),9.7,7.18,4.45),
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
        _orbit(g,skin,s)
        deep_socket(g,skin,s,True)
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
