"""Langyu. Crossed silk under-robe and fitted travelling coat, bind-pose cm."""
from math import cos, exp, pi, sin

import pilgrim_shapes as geo
import heng_mantle as coat
from lan_mantle import _ease
from shenting_hair import _curve


def neckline(profile):
    coat.neckline(profile)
    # More room across the clavicles. Keep the same aperture for the neck
    # and the same seam where the lower portion meets the leather belt.
    profile[2:7] = [(21.,10.63,14.16), (28.8,11.37,15.18), (37.8,13.4,18.24),
                    (43.7,13.5,18.96), (48.,11.62,16.45)]


def _underlap():
    # The two lips roll from the nape to the hollow at the sternum. The
    # wearer's left edge passes in front at all three crossing points.
    ink, jade, claret, red, gold, pearl, ivory, flax = map(
        geo.colour, '142736 346568 701F25 A43528 D6AD66 F7EACA E6D6BC BFAE93'.split())
    inner = [(-5.01,3.82,56.16), (-2.42,5.72,56.55), (.77,5.93,56.24),
             (3.87,5.41,54.94), (5.91,4.50,53.21), (7.48,3.21,51.41),
             (9.01,1.76,49.87), (10.24,-.11,48.18), (11.17,-2.23,46.46),
             (10.68,-4.22,44.76)]
    outer = [(-5.47,5.41,52.41), (-2.74,8.16,52.58), (.91,8.16,51.84),
             (4.69,7.49,50.01), (7.54,6.44,48.17), (9.94,4.61,46.73),
             (11.77,3.07,45.49), (12.47,1.41,44.26), (12.54,-.61,43.29),
             (12.67,-2.33,42.25)]
    # Distance across the cloth and relief normal to its surface.
    # The first four points round the free edge back underneath the facing.
    cut = ((.07,-.45), (.007,-.28), (0.,-.08), (.023,.054), (.066,.1),
           (.106,.103), (.131,.12), (.206,.118), (.25,.088), (.299,.067),
           (.358,.012), (.47,.097), (.62,.04), (.73,-.072), (.87,-.17), (1.,-.43))
    colours = (ink,ink,jade,jade,ink,gold,red,claret,ink,ivory,pearl,ivory,ivory,flax,jade)
    steps = 6
    width = len(cut)
    length = steps*(len(inner)-1)
    for s in (-1,1):
        verts,quads = [],[]
        for i,(a,b) in enumerate(zip(_curve(inner,steps),_curve(outer,steps))):
            t = i/length
            front = _ease(.18,.7,t)
            overlap = _ease(.42,.74,t)
            for u,h in cut:
                p = a.lerp(b,u)
                # Lie flat behind the neck and turn out gently below the chin.
                roll = h+.11*sin(2*pi*u)*sin(pi*t)
                x = p.x+roll*front+overlap*(.47 if s<0 else -.14)
                y = s*(p.y+roll*(1.-front))-.055
                z = p.z+.49*roll+.16*sin(pi*u)
                verts.append((x,y,z))
        for i in range(length):
            for j in range(width-1):
                k = i*width+j
                face = (k,k+1,k+width+1,k+width)
                quads.append(face if s<0 else face[::-1])
        geo.add(verts,quads,lambda i: colours[i%(width-1)],'Silk')


def robe(tunic,cloth_panel):
    coat.robe(tunic,cloth_panel)
    _underlap()
    # Roll the silk into a longer V with the embroidery and toggles on the
    # same surface. Give the fabric a little ease where it gathers over the sash.
    for i,(x,y,z) in enumerate(geo.verts):
        edge = _ease(.5,8.,x)*_ease(32.,43.,z)*_ease(57.,52.,z)
        drop = edge*(.47+1.21*exp(-((y+.33)/7.7)**2))
        slack = _ease(14.,17.,z)*_ease(29.,18.,z)
        wave = .26*sin(.87*z+.25*y+.36*sin(.57*x))+.2*cos(.34*y-.4*z)
        size = 1.+slack*wave/13.
        geo.verts[i] = (x*size+.31*drop,y*size,z-drop)


def collar():
    first = len(geo.verts)
    coat.collar()
    # Seat the scarf under the collar and leave its knot and tails fixed.
    for i in range(first,len(geo.verts)):
        x,y,z = geo.verts[i]
        fall = _ease(-7.,6.,x)*_ease(44.,52.,z)
        geo.verts[i] = (x,y,z-.81*fall)


def sleeve(s):
    coat.sleeve(s)


def tailor(s):
    coat.tailor(s)
    # Ease the projecting shoulder point down over the deltoid. Shift the
    # trim together with the underlying cloth, keeping the elbow band fixed.
    for i,(x,y,z) in enumerate(geo.verts):
        cap = _ease(32.,46.,z)
        outside = _ease(20.,27.,s*y)
        bias = _ease(24.9,29.,z)*_ease(39.,32.,z)
        gather = bias*(.37*sin(.91*z+.48*x)+.23*cos(.74*z+.52*s*y))
        drop = _ease(30.,37.,z)*outside*(1.66-.7*cap)
        geo.verts[i] = (x*(1.-.043*cap-.037*bias),y-s*.33*cap,z+gather-drop)


def flap(sign,surface):
    start = geo.verts.index(surface(0.,-1.))
    coat.flap(sign,surface)
    for i in range(start,len(geo.verts)):
        x,y,z = geo.verts[i]
        t = _ease(-7.,-27.,z)
        geo.verts[i] = (x+.31*sign*t,y*(1.-.058*t),z-2.67*t)


def skirt(s,surface):
    start = geo.verts.index(surface(0.,0.))
    coat.skirt(s,surface)
    # The free front edges follow the forward thigh. Retain the longer
    # rear cut and split above the boots as the knees lift on stairs.
    for i in range(start,len(geo.verts)):
        x,y,z = geo.verts[i]
        front = _ease(-8.,12.,x)
        t = _ease(-4.,-32.,z)
        fold = .39*sin(.86*y+.12*z)*t*front
        geo.verts[i] = (x+fold,y*(1.-.019*t),z-t*(1.26+2.36*front))
