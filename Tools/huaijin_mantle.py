"""Huai Jin. Folded silk revers, bias-cut coat and turned-back sleeves.

Work in the standing bind pose in centimetres. The waist, skirts and
pendant retain the Langyu cut. No additional joints or material slots.
"""
from math import atan2, cos, exp, pi, sin, tau

import pilgrim_shapes as geo
import langyu_mantle as base
from langyu_mantle import flap, skirt
from lan_mantle import _ease
from jade_mantle import ink, navy, tide, reed, mist, ochre
from shenting_hair import _curve


def neckline(profile):
    base.neckline(profile)
    # Let the front stand away from the ribs, then draw the waist in
    # just above the sash. Keep the neck and belt intersections fixed.
    profile[2:7] = [(21.,10.58,13.93), (28.8,11.54,15.09), (37.8,13.57,18.50),
                    (43.7,13.63,19.24), (48.,11.72,16.82)]


def _bell(x):
    return exp(-x*x)


def _inner_revers():
    # Wrap first around the neck, then out over the breast. The old
    # round binding lies at z=50.1 at the front. These lips cross above
    # it at z=52.3 and disappear under the claret edge of the next layer.
    rim = [(-4.55,4.36,56.42),(-2.62,5.21,57.02),(.46,5.56,57.18),
           (3.05,4.98,56.49),(4.65,3.92,55.48),(5.67,2.44,54.32),
           (6.34,.84,53.01),(7.09,-.84,51.65),(8.02,-2.45,50.31),
           (8.69,-4.26,48.74)]
    fold = [(-4.63,6.74,53.37),(-2.4,7.47,53.46),(.82,7.61,53.15),
            (3.81,7.39,52.48),(6.23,6.19,51.37),(7.88,4.72,50.05),
            (9.49,3.23,48.49),(10.65,1.62,47.19),(10.78,-.12,46.34),
            (10.92,-2.16,45.18)]
    # The turned-in hem carries one pale silk stitch. Grade the celadon
    # ground towards the seam while keeping the outer cream lapels brighter.
    cut = [(.12,-.59),(.024,-.32),(0.,-.115),(.008,.005),(.036,.087),
           (.085,.131),(.115,.141),(.15,.128),(.26,.095),(.49,.058),
           (.59,.079),(.73,.075),(.86,-.08),(1.,-.28)]
    dye = list(map(geo.colour,('263C43 325855 486865 7CA59A B9C3A5 DCCB92 '
                              '6B988F 457876 386666 375B60 407275 386464 284C51').split()))
    m = len(cut)
    for s in (-1,1):
        verts,faces = [],[]
        for i,(a,b) in enumerate(zip(_curve(rim,5),_curve(fold,5))):
            front = _ease(9.,25.,i)
            cross = _ease(22.,32.,i)
            for u,h in cut:
                p = a.lerp(b,u)
                roll = h+.17*sin(pi*u)*front
                x = p.x+roll*front+cross*(.37 if s<0 else -.05)
                y = s*(p.y+roll*(1.-front))-.061
                z = p.z+.39*roll
                verts.append((x,y,z))
            if i:
                for j in range(m-1):
                    k = (i-1)*m+j
                    quad = (k,k+1,k+m+1,k+m)
                    faces.append(quad if s<0 else quad[::-1])
        geo.add(verts,faces,lambda i:dye[i%(m-1)],'Silk')


def robe(tunic,cloth_panel):
    base.robe(tunic,cloth_panel)
    # Pull the layered revers together just below the throat. Move all
    # threads with their panel, including the gilt wire on the outer lapel.
    for i,(x,y,z) in enumerate(geo.verts):
        front = _ease(1.1,8.1,x)
        opening = _bell((y+.36)/6.8)*_bell((z-48.5)/4.36)*front
        shoulder = _ease(3.,11.,abs(y))*_ease(20.,13.,abs(y))*_ease(43.,51.,z)
        # The bust stays smooth under the egret. Fold the silk diagonally
        # under the ribs, letting the seams grow shallow near each end.
        waist = _ease(15.8,20.,z)*_ease(35.,26.,z)
        bias = z-.56*abs(y)-.17*y+.65*cos(.23*y)
        fold = .44*_bell((bias-19.)/1.09)-.32*_bell((bias-20.5)/1.27)
        fold += .24*_bell((bias-22.4)/1.4)-.14*_bell((bias-23.7)/1.52)
        ease = waist*front*(.32+.68*_ease(.4,6.,abs(y)))
        chest = front*_ease(3.7,9.,abs(y))*_ease(41.,36.,z)
        press = chest*_bell((z-.44*abs(y)-29.65)/2.07)
        d = ease*fold-.22*press
        geo.verts[i] = (x+.24*opening+d,
                        y*(1.-.041*opening+.019*shoulder+d/16.),
                        z+1.13*opening+.26*shoulder-.16*press)
    _inner_revers()


def collar():
    first = len(geo.verts)
    base.collar()
    # The red wrap bears on the clavicle. Sink its outer edge under the
    # blue shoulder pieces, leave the streamer knot fixed at the nape.
    for i in range(first,len(geo.verts)):
        x,y,z = geo.verts[i]
        load = _ease(-8.,2.,x)*_ease(9.,16.,abs(y))*_ease(42.,47.,z)
        t = _ease(46.,54.,z)
        ripple = .17*sin(.89*z+.72*x+.35*y)*load
        geo.verts[i] = (x+.19*load+ripple,y*(1.+.032*load),
                        z-load*(.31+.39*t)+.43*ripple)


def _turnback():
    # Sample the untrimmed sleeve itself. The base pattern has 42 points
    # around the grain, with ring 3 at z=25 and a 3.9 mm spacing above.
    # A small rolled edge catches the light above the jade elbow binding.
    n = 42
    bands = [geo.verts[n*j:n*(j+1)] for j in range(3,12)]
    assert all(len(row)==n for row in bands)
    assert all(abs(row[0][2]-25.-j*.39)<.0001 for j,row in enumerate(bands))

    def point(k,u,h):
        a = tau*k/n
        # At most 7.7 rings up. Return the outer edge into the sleeve
        # before the larger elbow folds start to gather.
        f = 7.17*u+.46*u*sin(3*a+.44)
        j = int(f)
        t = f-j
        b,c = bands[j][k%n],bands[j+1][k%n]
        x,y,z = (p+t*(q-p) for p,q in zip(b,c))
        return x+h*cos(a),y+h*sin(a),z

    cut = [(0.,-.11),(.14,.09),(.20,.13),(.31,.17),(.71,.18),
           (.78,.21),(.88,.25),(.94,.22),(1.,-.12)]
    dye = (ink,tide,reed,navy,ink,mist,tide,ink)
    geo.solid([[point(k,u,h) for k in range(n)] for u,h in cut],
              lambda i:dye[i//n],'Silk',False)
    # A two-tone silk cord echoes the waves on the back of the glove.
    # Continue the pattern around the inside of the elbow.
    for r,shift in enumerate((0.,.12)):
        path = [point(k,.43+shift+.084*sin(tau*k/7),.208) for k in range(n+1)]
        geo.tube(path,.052 if r else .063,ochre if r else reed,'Silk',5,True)


def sleeve(s):
    _turnback()
    base.sleeve(s)


def tailor(s):
    base.tailor(s)
    # Ease the inside edge over the clavicle. Keep the armhole and all
    # its embroidery together through the existing arm/spine blend.
    for i,(x,y,z) in enumerate(geo.verts):
        side = s*y
        cap = _ease(33.,48.,z)
        inner = _ease(23.,15.,side)
        edge = _ease(20.,27.,side)
        a = atan2(side-20.,x)
        flute = .17*cos(5*a+.11*z)*_ease(33.,38.,z)*_ease(48.,39.,z)
        # Relief falls off before the arm meets the neck. Give the
        # upper sleeve a soft taper towards the elbow from both sides.
        taper = _ease(22.,28.,z)*_ease(39.,31.,z)
        tuck = .41*_bell((z-29.37-.24*x)/1.33)-.25*_bell((z-31.2-.24*x)/1.39)
        dr = taper*(tuck-.26)+flute
        geo.verts[i] = (x+dr*cos(a)+.24*cap*inner,
                        y+s*(dr*sin(a)-.49*inner*cap+.23*edge*cap),
                        z+cap*(.51*inner-.37*edge)+.26*flute)
