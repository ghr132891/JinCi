"""Shen Ting's side-swept forelock, layered temples and bound ponytail.
Coordinates are in centimetres, before the shared head proportion pass.
"""
from math import sin, cos, pi, exp, atan2

import pilgrim_shapes as geo
from pilgrim_shapes import ell, smooth, value
from shenting_hair import gold, jade, pearl, brass
from jade_hair import _lock
import yun_hair as cloud


def _ease(x):
    t=max(0.,min(1.,x))
    return t*t*(3.-2.*t)


def _sweep():
    # Part above the inner end of the brow. The larger wave rises from
    # the part, bends over the opposite temple and breaks at the tips.
    cap=len(geo.verts)
    cloud._roots()
    for i in range(cap,len(geo.verts)):
        x,y,z=geo.verts[i]
        # Leave positive coverage on the occiput, including at the first
        # nape fold, where the cranium still widens above the collar.
        back=_ease((-x-1.)/5.)*_ease((71.-z)/5.)
        a=atan2(y,x)
        side=_ease((abs(y)-5.)/2.)*_ease((z-69.)/3.)*_ease((85.-z)/5.)
        flute=.081*sin(24*a+.37*z)+.042*cos(49*a+.83*z)
        front=_ease((x-6.)/2.77)*_ease((77.5-z)/1.86)
        z+=front*(.26+.34*sin(3.1*y)+.19*sin(5.47*y))
        geo.verts[i]=(x-.79*back+.77*flute*cos(a)*side,
                      y*(1.+.053*back)+flute*sin(a)*side,z)
    first=len(geo.verts)
    cloud._part()
    cloud._slip()
    fringe=len(geo.verts)
    cloud._fringe()
    for i in range(first,len(geo.verts)):
        x,y,z=geo.verts[i]
        f=_ease((x-3.)/6.)*_ease((85.-z)/3.)
        wide=_ease((2.6-y)/5.)
        crest=exp(-((z-81.)/3.1)**2)
        temple=_ease((75.-z)/5.)
        dy=f*(1.28*exp(-((y-1.)/5.4)**2)*(.95-.83*temple)
              -temple*.31*(2.*wide-1.))
        dz=f*(crest*(1.32*wide-.57)+temple*(.77+.19*sin(2.53*y+1.1*x)))
        if i>=fringe:
            dz+=_ease((73.3-z)/2.42)*.73
            dy+=_ease((73.3-z)/2.42)*.29
        dx=-f*(.42+.43*crest+.59*temple)
        geo.verts[i]=(x+dx,y+dy,z+dz)

    # Thin split ends leave a wedge of forehead visible between the two
    # main locks. No tips below brow height in front of the eye sockets.
    for i,r in enumerate((.045,.18,.29,.085,.033)):
        u=i/4
        _lock([(5.1,2.32,84.09,.27*r),
               (9.66,2.38-.64*u,82.06+.41*u,.88*r),
               (11.18,2.44-1.42*u,79.09+.96*u,r),
               (11.37,1.46-2.01*u,76.89+.82*u,r),
               (10.95,-.63-2.62*u,75.18+.57*u,.81*r),
               (10.11,-2.71-2.34*u,74.04+.59*u,.56*r),
               (9.46,-3.92-1.48*u,72.91+.56*u,.29*r),
               (8.93,-4.35-1.75*u+.15*cos(4*i),71.82+.67*u+.49*sin(2.2*i),.014)],
              light=1.46+.22*cos(i*2.61),depth=.26,turn=-.55,n=6,steps=3)


def _feather():
    # Carry the part across the lower hairline. Stagger the wisps over
    # the scalp seam and alternate the direction of their last bend.
    for j,(u,r,d) in enumerate(((0.,.034,-.05),(.17,.116,.38),(.44,.24,.96),
                                 (.61,.14,.33),(.79,.059,.77),(.97,.032,.18))):
        _lock([(8.24,2.34+.48*u,82.17,.52*r),
               (10.32,2.53+.52*u,80.23,.84*r),
               (11.21,2.51+.83*u,78.71,r),
               (11.24,2.1+1.38*u,76.79,r),
               (10.87,2.19+1.56*u,75.47+.29*u,.86*r),
               (10.08,2.99+1.34*u,74.41+.23*u-.21*d,.61*r),
               (9.43,3.67+1.28*u,73.78+.35*u-.68*d,.32*r),
               (9.04,3.95+1.44*u+.09*sin(4*j),73.08+.5*u-1.14*d,.014)],
              light=1.12+.38*cos(2.3*j),depth=.33,turn=.51,n=6,steps=3)
    # Fine tapered locks begin inside the raised wave. An outside thread
    # separates at the temple then crosses the adjacent strand.
    for j,(u,r) in enumerate(((.0,.046),(.19,.132),(.42,.271),(.63,.11),(.88,.04))):
        _lock([(1.1,.81-1.24*u,84.44,.35*r),
               (6.69,.7-2.36*u,84.67-.57*u,.83*r),
               (9.71,.27-2.69*u,82.88-.84*u,r),
               (10.91,-.39-2.75*u,80.16+.28*u,r),
               (11.16,-1.61-2.84*u,77.78+1.12*u,r),
               (10.74,-3.57-2.06*u,76.21+1.24*u,.91*r),
               (9.59,-4.88-1.79*u,74.56+.71*u,.69*r),
               (8.77,-5.87-1.31*u,73.38+.34*u,.48*r),
               (8.23,-6.41-1.22*u,71.36+.46*cos(2.31*j),.014)],
              light=1.53+.52*sin(2.26*j),depth=.32,turn=-.62,n=6,steps=3)
    # Loose strands bridge the raised wave and the temple.
    for j,r in enumerate((.042,.112,.061)):
        u=j/2
        _lock([(.97,-1.1,84.12,.2*r),(6.53,-1.34-u,84.09,.68*r),
               (8.74,-1.77-1.58*u,83.31,.91*r),
               (10.39,-2.14-1.93*u,81.59,r),
               (10.61,-3.27-1.92*u,78.95+.62*u,r),
               (10.23,-4.92-1.51*u,76.56+.39*u,.87*r),
               (9.29,-5.96-1.13*u,75.34-.13*u,.61*r),
               (8.41,-6.31-.97*u,74.03-.58*u,.43*r),
               (7.83,-6.57-.69*u,72.18-1.1*u,.014)],
              light=1.17+.29*j,depth=.36,turn=-.59,n=5,steps=3)


def _temples():
    # Anchor a short tapered sideburn just ahead of the helix. Its upper
    # strands lie almost flat on the head. Their uneven tips turn forward
    # and become increasingly sparse below the tragus.
    for s in (-1,1):
        for j,(u,r,tip) in enumerate((
                (.0,.084,68.46),(.074,.239,68.12),(.165,.382,66.92),
                (.247,.154,67.27),(.338,.496,65.94),(.417,.285,65.42),
                (.527,.468,65.83),(.628,.172,64.63),(.751,.219,65.24),
                (.818,.073,64.11),(.921,.149,66.06),(1.,.045,65.31))):
            end=tip+.22*sin(4*j+s)
            # The lowest section follows the cheek only on the broader
            # locks. Fine tips separate and curl out a little.
            gap=.064*sin(4.3*j)+(.217 if r<.1 else .0)
            _lock([(-.48+4.4*u,s*(7.63-.49*u),77.45+.54*u,.45*r),
                   (.36+4.21*u,s*(8.31-.62*u),74.81+.08*j,1.18*r),
                   (1.01+3.62*u,s*(8.04-.78*u),72.21+.41*u,1.21*r),
                   (1.06+3.24*u,s*(7.71-.75*u+gap),70.36+.21*u,1.33*r),
                   (1.27+2.51*u,s*(7.35-.48*u+gap),69.22,.97*r),
                   (1.37+2.15*u,s*(7.32-.52*u+gap),68.87+.53*(end-68.87),.62*r),
                   (1.83+2.22*u+.21*cos(3.12*j),s*(7.15-.79*u+gap),end,.014)],
                  (1,0,0),.89+.26*cos(2.91*j),.39,.33*s,3,6)

        # Shallow lines radiating up from the ear towards the knot break
        # the hard edge of the cap in the profile and three-quarter views.
        for j in range(8):
            t=j/7
            r=(.069,.14,.31,.093,.347,.17,.062,.105)[j]
            _lock([(-3.89,s*(1.74+1.31*t),84.74,.31*r),
                   (-3.68+3.39*t,s*(6.92+.52*t),80.46+.92*t,1.45*r),
                   (-3.81+5.38*t,s*(7.81+.57*t),76.35+1.44*t,1.89*r),
                   (-3.26+5.26*t,s*(8.05+.32*t),73.57+1.65*t,1.63*r),
                   (-2.19+4.58*t,s*(7.91+.09*t),71.46+.82*t,.91*r),
                   (-2.38+5.27*t,s*(7.51+.09*t),69.54+.32*cos(j*1.33+s),.014)],
                  (1,0,0),1.59+.43*sin(2.83*j),.32,.61*s,3,6)

    # Preserve the separate low locks behind the ear and soften the shape
    # of the original cheek curl. Draw it towards the ear then off the jaw.
    start=len(geo.verts)
    cloud._loose()
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        if x>2.:
            side=1. if y>0 else -1.
            f=_ease((75.-z)/5.)*_ease((x-2.)/1.37)
            w=_ease((69.-z)/9.)
            x-=f*(.48+.75*sin(pi*w)+.12*side)
            y+=side*f*(.46+1.17*w+.14*sin(.81*x))
            z+=f*(.49-.54*side+w*(.47+.63*side))
            geo.verts[i]=(x,y,z)


def _crest():
    cloud._cloud()
    # Gold ribs carry the central jade upwards. A small side rosette at
    # each pin root repeats its colour in side and rear views.
    for s in (-1,1):
        smooth([(1.21,.1*s,84.19),(1.71,.36*s,85.59),
                (1.6,.47*s,87.07),(1.23,.12*s,88.37),
                (.65,.04*s,89.67)],[.064,.089,.072,.062,.03],gold,'Bronze',5,3)
        ell((-4.26,3.92*s,86.98),(.68,.24,.91),brass,'Bronze',10,5)
        ell((-4.19,4.07*s,87.03),(.46,.21,.71),jade,'Lacquer',10,5)
        ell((-4.09,4.27*s,87.29),(.1,.07,.138),pearl,'Lacquer',7,4)
    ell((1.69,0.,86.68),(.165,.335,.43),pearl,'Lacquer',10,5)


def _plume():
    # Preserve the base of the tie and the original weight transition at
    # z=74. Spread the lower wave into a fan with a twist at the free end.
    start=len(geo.verts)
    cloud._plume()
    for s in (-1,1):
        for j,r in enumerate((.091,.28,.059)):
            _lock([(-8.87,.51+s*1.8,93.83,.42*r),
                   (-15.4,1.66+s*(2.28+.27*j),91.89,.93*r),
                   (-19.58-.42*j,3.18+s*(3.02+.47*j),82.29,r),
                   (-19.31-.31*j,5.21+s*(3.67+.41*j),73.54,.87*r),
                   (-18.91-.42*j,7.72+s*(5.09+.38*j),65.71,.85*r),
                   (-22.43-.43*j,12.21+s*(5.56+.39*j),57.16,.69*r),
                   (-26.88-.63*j,15.61+s*(4.71+.67*j),50.65,.44*r),
                   (-29.47-.48*j,15.86+s*(3.61+.71*j),45.09,.21*r),
                   (-25.52-1.21*j,11.09+s*(4.47+1.01*j),38.34+2.61*j+.97*s,.014)],
                  light=1.77+.34*j,depth=.34,turn=.59*s,n=6,steps=3)
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        t=_ease((91.-z)/56.)
        f=sin(pi*t)
        a=.46*f-.47*t*t
        u=x+17.1+8.43*t*t
        v=y-3.14-10.38*t
        dx=(cos(a)-1)*u-sin(a)*v
        dy=sin(a)*u+(cos(a)-1)*v
        # The two sides of the fan have visibly different lengths.
        geo.verts[i]=(x+dx-.75*f,y+dy+1.44*t+.33*v*f,
                      z+.63*t*t*v+.25*f*u)


_SOFT=geo.colour('202935')


def _tone(tone,is_tail):
    # Per-corner evaluation keeps comb marks continuous across wide faces.
    def strand(x,y,z):
        if is_tail:
            phase=2.33*(y-.51*x+.28*z)+.56*sin(.43*z)
        else:
            arc=atan2(y,x+1.36)+.049*sin(.37*z)
            phase=29.*arc-.54*z
        gloss=.96+.16*sin(phase)+.112*cos(1.73*phase+.27*z)
        if not is_tail:
            # Subdue the contrast between planes along the comb line.
            root=_ease((z-73.)/8.)*_ease((x-3.)/4.)*_ease((7.-abs(y))/4.)
            gloss*=1.+root*(.23+.13*cos(.85*y+.66*z))
            f=.68*root
            return value(tuple(a*(1.-f)+b*f for a,b in zip(tone,_SOFT)),gloss)
        return value(tone,gloss)
    return strand


def hairstyle():
    start=len(geo.faces)
    _sweep()
    _feather()
    _temples()
    middle=len(geo.faces)
    _crest()
    tail=len(geo.faces)
    _plume()
    # Modulate neighbouring ridges across their width in bind space.
    for i in range(start,len(geo.faces)):
        if middle<=i<tail:
            continue
        tone,slot=geo.paints[i]
        geo.paints[i]=(_tone(tone,i>=tail),slot)
