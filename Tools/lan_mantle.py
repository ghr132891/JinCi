"""Lan. Fitted cross collar, silk sleeve and divided travelling robe.

Coordinates are in cm in the original standing pose. Shape the cloth and
all its stitches together, before reflection and automatic skin weighting.
"""
from math import sin, cos, pi, exp, atan2
import pilgrim_shapes as geo
import yun_mantle as yun
from jade_mantle import storm


def _ease(a,b,t):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3.-2.*u)


def neckline(coat):
    # Keep the belt fixed. Taper the waist, pull the mid-chest forward
    # slightly, and give the clavicles a gradual slope under the lapels.
    coat[:]=[(9.5,11.5,15.),(15.5,12.31,16.46),(21.,11.29,15.42),
             (31.,11.93,16.51),(39.,13.31,18.34),(44.,13.18,18.46),
             (48.,11.73,16.36),(50.5,10.43,13.54),(52.,9.17,11.32),
             (53.64,6.37,8.13),(55.42,4.12,4.82),(57.,3.55,3.96)]


def robe(tunic,cloth_panel):
    yun.robe(tunic,cloth_panel)
    # Two sets of shallow bias folds running from the armhole into the
    # sash. Their ends taper into the cloth rather than ending in a line.
    for s in (-1,1):
        for j in range(3):
            def dart(u,v):
                a=s*(.69+.83*u+.056*j+.023*sin(5*u+j))
                z=23.54+4.39*j+(9.34-.45*j)*u+2.21*sin(pi*u)
                reach=sin(pi*u)
                z+=(v-.5)*(1.5+1.04*reach)
                x,y,z=tunic(a,z)
                d=-.23+.15*reach+.47*reach*sin(pi*v)
                return x+d*cos(a),y+d*sin(a),z
            cloth_panel(dart,25,6,lambda i:geo.value(storm,(.29,.55,.88,.72,.42,.26)[i//25]),reverse=s<0)

    # Keep the dark binding below the ivory lapels. Add one soft ridge
    # running through the breast between the arm and the raised facing.
    for s in (-1,1):
        def sweep(u,v):
            a=s*(.865+.415*u+.035*sin(u*pi)+(v-.5)*.146)
            z=46.64-12.2*u+3.04*sin(pi*u)
            x,y,z=tunic(a,z)
            d=-.14+.15*sin(pi*u)+.41*sin(pi*u)*sin(pi*v)
            return x+d*cos(a),y+d*sin(a),z
        cloth_panel(sweep,21,6,lambda i:geo.value(storm,(.23,.68,.91,.72,.52,.32)[i//21]),reverse=s<0)

    # Pull the high, flat neckline into a soft V. The entire facing and
    # tunic follow this displacement; the shoulders retain the neck ring.
    for i,(x,y,z) in enumerate(geo.verts):
        front=_ease(1.,5.2,x)*_ease(42.,53.6,z)
        throat=exp(-(y/5.36)**2)
        natural=front*throat
        geo.verts[i]=(x+.33*natural,y,z-1.97*natural)


def collar():
    start=len(geo.verts)
    yun.collar()
    # Settle the red scarf onto the clavicle. Keep the scarf knot and
    # streamer roots fixed behind the neck.
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        k=_ease(-8.,1.,x)*_ease(44.,54.,z)
        geo.verts[i]=(x,y*(1.-.049*k),z-1.18*k)


def sleeve(s):
    yun.sleeve(s)


def tailor(s):
    # Keep the lower edge concentric with the elbow. On the upper arm
    # work in a frame that follows the sleeve axis, so the crest, egret
    # and piping all follow the same curve as the silk beneath them.
    for i,(x,y,z) in enumerate(geo.verts):
        axis=20.+2.*_ease(46.,24.,z)
        u=s*y-axis
        a=atan2(u,x)
        t=_ease(23.,35.,z)
        cap=_ease(33.,54.,z)
        pinch=.087+.134*t-.055*cap
        bias=_ease(25.,28.,z)*_ease(37.,32.,z)
        gather=.046*cos(5.*a+.14*z)+.033*sin(3*a-.14*z)+.013*sin(9*a+.6*z)
        # Bias-cut folds gather into a narrowed band above the elbow.
        radial=1.-pinch+bias*gather
        slope=cap*(2.46+.225*u)
        drape=bias*(.57*cos(a+.072*z)+.39*sin(2*a-.13*z))
        shoulder=cap*.12*cos(4*a+.4)*_ease(54.,45.,z)
        geo.verts[i]=(x*radial,s*(axis+u*radial-.49*t-.23*cap),
                      z-slope+drape+shoulder)


def flap(sign,surface):
    start=geo.verts.index(surface(0.,-1.))
    yun.flap(sign,surface)
    # The apron and piping are already on the waist. Apply the longer
    # front cut only to this half, leaving the leather belt untouched.
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        t=_ease(4.1,-25.,z)
        geo.verts[i]=(x+sign*.46*t,y*(1.+.044*t),z-4.14*t)


def skirt(s,surface):
    # The travelling robe separates over the legs. Lengthen both side
    # panels as a unit with their knife pleats. Do not move the trousers.
    start=geo.verts.index(surface(0.,0.))
    yun.skirt(s,surface)
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        t=_ease(4.,-30.,z)
        geo.verts[i]=(x-.53*t,s*(10.+(s*y-10.)*(1.-.061*t)),z-5.4*t)
