"""Fish Pond water lilies in UE centimetres, relative to the moving surface.

The old placement, seed sequence and pad outlines tie these plants to the
contact map. Shader UVs below are in Blender space, before FBX flips V.
"""
from math import cos, sin, pi, sqrt, tau
from random import Random

from tingying_lilies import PADS, FLOWERS, BUDS, _pad, _colour, _mix


def _sheet(g, verts, faces, colors, uv):
    if hasattr(g, 'leaf_uv'):
        g.leaf_uv(verts, faces, colors, uv)
    else:
        # The contact baker needs only positions and faces.
        g.leaf(verts, faces, colors)


class _Pad:
    """Dress the existing rib lattice while retaining its perimeter and stem."""
    def __init__(self, g, radius):
        self.g = g
        self.tube = g.tube
        self.radius = radius

    def leaf(self, original, faces, pigment):
        x,y,z = original[0]
        phase = .037*x-.018*y
        ribs = 13 if self.radius>=17 else 10 if self.radius>=12 else 7
        layers = (.087,.36,.69,.9,.988,1.) if ribs==13 else (.12,.57,.875,.985,1.)
        # U tiles 4, 6, 8 retain the radial vein count in the material.
        centre = {13:4.5, 10:6.5, 7:8.5}[ribs]
        n = len(layers)
        count = (len(original)-1)//n - 1
        near = count == ribs*5
        arcs = (0.,.065,.34,.66,.935) if near else (0.,.065,.935)
        assert count==len(arcs)*ribs and len(original)==1+(count+1)*n
        verts, quads = [(x,y,z)], []
        colors, uv = [_mix(pigment[0],pigment[2],.6)], [(centre,.5)]
        rim = []
        for k in range(count+1):
            rib,strip = divmod(k,len(arcs))
            # Fork a secondary vein off the raised primary rib. Its centre
            # and two flanks share their edges with the surrounding blade.
            branching = near and strip in (1,3)
            for lane in ((None,-1,0,1) if branching else (None,)):
                for j,f in enumerate(layers):
                    h = 1+k*n+j
                    p = original[h]
                    dye = pigment[h]
                    arc = arcs[strip]
                    highlight = 0.
                    if lane is not None:
                        bend = .20+.53*f+.04*sin(rib+phase)
                        blend = (bend if strip==1 else 1.-bend) + .11*lane
                        if lane==0:
                            highlight = sin(pi*f)**2
                        p = _mix(p,original[h+n],blend)
                        dye = _mix(dye,pigment[h+n],blend)
                        arc += (arcs[strip+1]-arc)*blend
                    a = .16+(tau-.32)*(rib+arc)/ribs
                    # Spring the interior just clear of the opaque water.
                    # Only the turned rim can dip through it. A soft floor
                    # keeps the crown smooth and the original XY outline.
                    height = p[2]+.047*highlight
                    if f < .98:
                        h = height-.118
                        height = .118+.5*(h+sqrt(h*h+.0025))
                    verts.append((p[0],p[1],height))
                    uv.append((centre+.5*f*cos(a),.5+.5*f*sin(a)))
                    mottling = .93+.082*sin(8.*a+phase+13.*f)+.05*cos(15.*a+phase-9.*f)
                    tint = tuple(c*mottling*gain for c,gain in zip(dye,(.84,.96,1.08)))
                    age = max(0.,cos(7.*a+phase))**6*f**3
                    tint = _mix(tint,(.31,.14,.022),.38*age)
                    colors.append(_mix(tint,(.48,.56,.153),highlight*.26))
                    v = len(verts)-1
                    if v>n:
                        quads.append((0,v-n,v) if not j else (v-n-1,v-n,v,v-1))
                rim.append(len(verts)-1)
        # A turned-under rim reads as a narrow bronze edge at grazing angles.
        for i,k in enumerate(rim):
            px,py,pz = verts[k]
            verts.append((x+.995*(px-x),y+.995*(py-y),pz-.085))
            colors.append(tuple(c*.66 for c in colors[k]))
            uv.append(_mix(uv[k],uv[0],.007))
            if i:
                end = len(verts)-1
                quads.append((rim[i-1],end-1,end,k))
        _sheet(self.g,verts,quads,colors,uv)


def _petal(g, centre, scale, bud, layer, angle, length, height, half, roll, lean, blush):
    x,y,z = centre
    sepals = layer==0
    root, body, tip = map(_colour, ('42562C','749439','A0AC54') if sepals else
                          ('EF9F43','FFF6E5',blush))
    verts, faces, colors, uv = [], [], [], []
    # Truncate each longitudinal arc at a different distance. This rounds
    # the free edge without a collapsed fan of triangles at a pointed tip.
    columns = (-1.,-.82,-.52,-.23,0.,.23,.52,.82,1.)
    for i,t in enumerate((0.,.13,.27,.42,.57,.70,.82,.92,1.)):
        for j,s in enumerate(columns):
            v = t*(1.-.119*s*s-.056*s**4)
            if bud:
                # The green cup and the pale petals close over the same core.
                r = .65+(length-.65)*sin(pi*(.038+.94*v))**.81
                a = angle+s*(.655 if sepals else .535)+.16*roll*sin(pi*v)
                r *= 1.-.067*s*s+.041*s
                lift = height*v+.18*layer+.22*roll*s
                point = r*cos(a), r*sin(a)
            else:
                w = .161+.84*sin(pi*.906*v)**1.15
                lateral = s*half*w+lean*4.*sin(pi*v)
                along = 1.08+(length-1.08)*v
                bowl = .18*v+.82*v*v-.136*max(0.,(v-.74)/.26)**2
                lip = w*(.57*s*s+.44*s**4+.073*(j==4))
                lift = .32*layer+height*bowl+lip+roll*lateral
                lift += .105*sin(4.*angle+5.*s)*v**3
                point = along*cos(angle)-lateral*sin(angle), along*sin(angle)+lateral*cos(angle)
            verts.append((x+scale*point[0],y+scale*point[1],z+scale*lift))
            uv.append((2.5+(.5 if bud else -.5)*s,v))
            hue = _mix(root,body,min(1.,3.12*v))
            flush = max(0.,(t-.51)/.49)**1.73
            hue = _mix(hue,tip,.86*flush+.12*s*s)
            thin = (.97-.086*s*s+.027*cos(5.*pi*s))*(.89+.11*v)
            colors.append(tuple(c*thin for c in hue))
            if i and j:
                k = len(verts)-1
                # Show the upper surface of an open petal and the outside
                # of a closed bud, with matching tangent orientation.
                faces.append((k-10,k-9,k,k-1) if bud else (k-10,k-1,k,k-9))
    _sheet(g,verts,faces,colors,uv)


def _heart(g, x, y, z, scale, phase, rng):
    # A low, fluted golden cushion inside three rings of curved filaments.
    for h,r,d,c in ((4.18,2.98,2.98,'DB8021'),(6.94,1.92,1.12,'FFD05B')):
        g.ell((x,y,z+scale*h),(scale*r,scale*r,scale*d),c,'Leaf',n=14,rings=5)
    # Keep the phase of the following flower identical to Tingying.
    jitter = [rng.uniform(-.49,.49) for _ in range(19)]
    for layer,(n,r,h) in enumerate(((19,3.81,7.91),(15,2.88,8.83),(11,1.98,8.25))):
        for i in range(n):
            a = phase+tau*i/n+layer*2.397
            top = h+jitter[(i+layer*7)%19]
            path = [(x+scale*d*cos(a),y+scale*d*sin(a),z+scale*b)
                    for d,b in ((r*.53,4.42),(r*.98,top-1.49),(r,top-.81),(r-.23,top))]
            g.tube(path,[scale*v for v in (.17,.14,.37,.18)],
                   ('FFB326','FFCF41','FFE577')[(i+layer)%3],'Leaf',n=4)


def _bloom(g, rng, x, y, scale, bud):
    phase = rng.uniform(0,tau)
    z = (7.4 if bud else 1.77)*scale
    g.tube([(x-3.*scale,y+1.,-4.),(x-1.4*scale,y,.18),(x,y,z+1.2*scale)],
           [.88*scale,.95*scale,1.31*scale],'67773A','Leaf',n=7)
    g.ell((x,y,z+.41*scale),(2.4*scale,2.4*scale,1.31*scale),'777E3E','Leaf',n=10,rings=5)
    if bud:
        g.ell((x,y,z+7.82*scale),(2.48*scale,2.48*scale,7.05*scale),
              'F4C39C','Leaf',n=10,rings=6)
    # Length, rise and breadth follow separate arcs. The outer petals open
    # almost to the water and leave the stamens visible from the bridge.
    whorls = ((5,4.68,12.7,2.81),(6,3.52,15.1,2.17)) if bud else (
        (6,12.7,2.09,3.86),(11,16.1,4.16,4.13),(9,13.25,6.28,3.87),
        (7,10.58,8.13,3.41),(6,7.56,7.28,2.63))
    blush = rng.choice(('F47C94','FF9AA8','E47397'))
    for layer,(count,reach,high,span) in enumerate(whorls):
        phase += 2.397
        for i in range(count):
            angle = phase+tau*i/count+rng.uniform(-.034,.034)
            length = reach*rng.uniform(.935,1.052)
            height = high*rng.uniform(.944,1.058)
            roll, lean = rng.uniform(-.21,.21),rng.uniform(-.1,.135)
            _petal(g,(x,y,z),scale,bud,layer,angle,length,height,span,roll,lean,blush)
    if not bud:
        _heart(g,x,y,z,scale,phase,rng)


def build(g):
    rng = Random(847219)
    for x,y,r in PADS:
        _pad(_Pad(g,r),rng,x,y,r)
    for x,y,r in FLOWERS:
        _bloom(g,rng,x,y,r/17.,False)
    for x,y,r in BUDS:
        _bloom(g,rng,x,y,r/7.,True)
