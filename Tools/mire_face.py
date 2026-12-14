"""Blind facial skin and soft mouth folds for the articulated cave newt.

All positions are in the original model space, centimetres. The sealed lid,
feelers and broad muzzle are from the FigJam board. Scar tissue, sensory
papillae, the ridges of the palate and tongue are local interpretations.
"""
from math import pi, sin, cos, exp, sqrt
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


def _tuck(g, path, radius, color, n=7):
    # Fine ends are buried so ridges meet the adjacent skin without a bead.
    count=len(path)-1
    widths=[.095+radius*max(0.,sin(pi*i/count))**.74 for i in range(count+1)]
    g.sweep(path,widths,color,g.wet,n)


def _orbit(g, side, skin):
    normal=V((.24,.62*side,.75)).normalized()
    origin=V((184,52.7*side,62.3))
    axis=V((1,0,0))
    axis=(axis-normal*axis.dot(normal)).normalized()
    up=normal.cross(axis)*(-side)
    def lid(x):
        u=x/12.2
        return -1.58*u+.4*sin(4*u)
    def cast(x,v):
        base=origin+axis*x+up*(v+lid(x))
        p=skin.ray_cast(base+normal*16,-normal,40)[0]
        return p if p is not None else base-normal*5

    # Use a single relief surface tapering into the actual cheek. Raised
    # margins contract around the blind seam, fading into two lateral pleats.
    rings=[]; colors=[]
    for k in range(41):
        x=18*(k/20-1)
        taper=1-(x/18.1)**2
        seam=exp(-(x/11.2)**4)
        ring=[]; shades=[]
        for j in range(44):
            a=2*pi*j/44
            v=11.6*sqrt(taper)*(.41*cos(a)+.59*cos(a)**3)
            p=cast(x,v)
            q=v+.16*sin(x*.75+v*.68)
            width=1.54+.34*cos(.18*x)
            fold=exp(-((abs(q)-width)/1.04)**2)
            skin_tone=g.mix(g.skin(p,.61,1),g.reef,.32)
            if sin(a)>0:
                rim=exp(-((abs(q)-5.3-.56*sin(.28*x))/1.16)**2)
                slope=exp(-.1*(abs(q)-3.)**2)
                morph=(.17+1.11*fold+.66*rim+.34*slope)*sin(a)**.7
                lift=morph*taper**.45-.46*(1-sin(a))-.39*(1-taper)
                tint=g.mix(skin_tone,g.lip,.38*seam*fold)
                tint=g.mix(tint,g.colour('958372'),.72*fold*seam)
                tint=g.mix(tint,g.umber,.41*rim)
                tint=g.mix(tint,g.black,.95*seam*exp(-(q/.66)**2))
            else:
                lift=-.82+sin(a)*1.46
                tint=skin_tone
            ring.append(p+normal*lift)
            shades.append(tint)
        # A tangent frame with v growing toward the brow reverses at +Y.
        if side==1:
            ring.reverse(); shades.reverse()
        rings.append(ring);colors.append(shades)
    g.flesh(rings,colors,g.wet)
    for k in (-1,1):
        # Lids are fused into one flat scar. No cornea or visible pupil.
        for v0,c,r in ((k*.92,g.colour('A38970') if k<0 else g.colour('776358'),.35),
                       (k*3.4,g.kelp,.47)):
            path=[]
            for i in range(23):
                u=i/11-1
                x=12.2*u+.32*k
                v=v0*(1-.52*u*u)+.16*sin(x*.91+k)
                p=cast(x,v)
                path.append(p+normal*((1-u*u)*(.93 if abs(v0)<1 else .46)-.11))
            _tuck(g,path,r,c)
        for i in range(3):
            path=[]
            for j in range(16):
                t=j/15
                x=k*(9.5+(9.8+1.8*i)*t)
                v=(i-1)*(.45+7.4*t)+.78*sin(t*pi)+.18*sin(6*t+i)
                path.append(cast(x,v)+normal*(.39*sin(pi*t)-.18))
            _tuck(g,path,.64-i*.09,g.mix(g.reef,g.jade,.38))
    seam_path=[cast(10.6*i/13,.08*sin(.51*i))+normal*.43 for i in range(-13,14)]
    _tuck(g,seam_path,.34,g.black)


def _roots(g,faces):
    # The source whisker has a seven-sided, 1.38 cm radius first section.
    # Find the buried cap rather than regenerating its random placement.
    for f in faces:
        if len(f)!=7 or f[-1]>=f[0]:
            continue
        p=V(g.points[f[-1]])
        if not (155<p.x<247 and 37<p.z<55):
            continue
        center=sum((V(g.points[i]) for i in f),V())/7
        if abs((p-center).length-1.38)>.002:
            continue
        outward=(sum((V(g.points[i+7]) for i in f),V())/7-center).normalized()
        yield center+outward*1.8,outward


def upper(g):
    """Apply after the original skin, feelers and orbital pads are present."""
    faces=next(fs for _,_,vs,fs,_ in g.parts.values() if vs is g.points)
    roots=list(_roots(g,faces))
    # Bring the orbital pad into the brow before draping the facial folds.
    # This deforms only the current part and keeps all existing weight ranges.
    for i,(x,y,z) in enumerate(g.points):
        if not (157<x<210 and 30<abs(y)<74 and z>46):
            continue
        s=1 if y>0 else -1
        p=V((x,y,z))
        n=V((.24,.62*s,.75)).normalized()
        delta=p-V((184,s*52.7,62.3))
        h=n.dot(delta)
        scale=g.ease((delta-h*n).length,22,9)*g.ease(h,-9,-1)
        if scale:
            g.points[i]=tuple(p-n*(.98+.43*max(0,h))*scale)
    skin=BVHTree.FromPolygons(g.points,[f for f in faces if g.points[f[0]][0]>122
                                      and g.points[f[0]][2]>36])
    for s in (-1,1):
        _orbit(g,s,skin)
        # Branching lines follow the cheek curvature almost parallel to the lip.
        for i,(a,b) in enumerate(((10.4,14.9),(11.62,14.2),(13.1,16.1),(15.4,17.6))):
            def angle(x,t):
                return .205+.091*i+.042*sin(6*t+s*.41)+.12*(1-t)**2
            path=g.curve_on(g.trunk,'body',a,b,angle,s,27,-.12)
            _tuck(g,path,.79-.094*i,g.mix(g.kelp,g.reef,.74))
            for j in (6,15,23):
                x,y,z=path[j]
                n=V((.21,s*.82,.56)).normalized()
                g.oval((x,y,z),n,(1.42,.85,.94),g.mix(g.jade,g.clay,.23),g.wet,8,4)
        # An upper soft palate with successive low corrugations, behind the
        # existing lip and teeth. They disappear between the resting jaws.
        for k in range(3):
            path=g.curve_on(g.trunk,'body',14.15+.14*k,20.1-.28*k,
                            lambda x,t:-.31-.19*k-.18*t,s,33,-.15)
            _tuck(g,[(x,y,z-.21) for x,y,z in path],.83+.11*k,
                  g.mix(g.umber,g.colour('914D39'),.74-.17*k),8)
    for i,(p,n) in enumerate(roots):
        socket=g.oval(p,n,(2.64,2.21,1.28),g.mix(g.lip,g.reef,.5),
                      g.wet,10,5,axis=(0,0,1))
        arc=[socket(1.92*cos(a*.36),1.65*sin(a*.36),.63) for a in range(-5,6)]
        _tuck(g,arc,.29,g.mix(g.jade,g.honey,.14+.14*sin(2.7*i)),6)


def lower(g):
    """Apply to the mandible so the tongue travels with the existing hinge."""
    # The broad tip nests between the lower lip and the old tongue. Keep the
    # centre furrow shallow so it reads through a small opening at idle.
    rings=[]; colors=[]
    for i in range(33):
        t=i/32
        x=147+80*t
        w=(.065+.935*sin(pi*t)**.56)*(42-11*t)
        row=[]; shades=[]
        for j in range(40):
            a=2*pi*j/40
            y=w*cos(a)
            ripple=.61*sin(1.02*x+.23*abs(y)+.24*sin(.54*y))
            top=max(0.,sin(a))
            center=exp(-(y/3.1)**2)
            z=37.25+sin(a)*(.22+sin(pi*t)**.46*(4.84+top*(ripple-1.22*center)))
            row.append((x,y,z))
            c=g.mix(g.umber,g.colour('9B5240'),.32+.54*top)
            shades.append(g.mix(c,g.colour('B47959'),top*(.24+.23*ripple)*(1-center)))
        rings.append(row);colors.append(shades)
    g.flesh(rings,colors,g.wet)
    for s in (-1,1):
        for i in range(3):
            # Soft under-chin pleats and a warmer return just inside the lip.
            path=g.curve_on(g.mandible,'jaw',2.64+.41*i,8.72-.32*i,
                            lambda x,t:-.23-.13*i-.069*sin(t*5+i),s,34,.08)
            _tuck(g,path,1.04-.17*i,g.mix(g.lip,g.reef,.28+.2*i))
        path=g.curve_on(g.mandible,'jaw',3.1,11.28,lambda x,t:.29+.16*t,s,40)
        _tuck(g,[(x,y,z+.53) for x,y,z in path],1.15,g.colour('8E513B'),8)
