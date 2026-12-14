"""Shen Ting · Langyu. An asymmetric part, combed sides and a high bound tail.

Use Head bind coordinates in centimetres, before the common proportions pass.
"""
from math import atan2, cos, exp, pi, sin

import pilgrim_shapes as geo
from pilgrim_shapes import colour, value, smooth, ell
from jade_hair import _lock
from lan_hair import _ease, _temples
from heng_hair import _tail, gold, jade, pearl
from jiyue_hair import _roots, _brush, _sides, _fringe, _ribbon


def _part():
    # Roll the longer side back before it falls. Keep the finest ends grouped
    # next to the broad lock. The opposing fan stops higher over the temple.
    for j,(d,r,h) in enumerate(((-.71,.043,.49),(-.55,.17,.1),(-.34,.075,.8),
                                (-.147,.314,.39),(.107,.221,.12),(.26,.061,.9),
                                (.396,.148,.32),(.543,.036,.68))):
        f=sin(3.82*j)
        tip=cos(2.53*j)
        _lock([(-1.87,1.3+d,84.63,.12*r),(3.83,1.93+d,84.75+.17*f,.73*r),
               (7.83,2.22+1.22*d,83.39+.21*f,.94*r),
               (10.13,2.29+1.38*d,81.14+.23*f,1.17*r),
               (11.04+.21*f,1.7+1.26*d,78.51,1.34*r),
               (11.51+.19*f,.59+1.17*d,76.64+.27*d,1.18*r),
               (11.19+.21*f,-1.16+1.22*d,75.24+.32*d+.11*tip,.97*r),
               (10.37+.27*f,-2.94+1.12*d,74.4+.39*d-.22*h+.29*tip,.77*r),
               (9.41+.15*f,-4.62+1.17*d,73.49+.31*d-.46*h+.44*tip,.51*r),
               (8.07+.32*f,-5.61+.96*d,72.42+.26*d-.71*h+.52*tip,.25*r),
               (7.46+.19*f,-5.94+.87*d,71.76-.91*h+.58*tip,.013)],
              light=1.46+.67*cos(2.87*j),depth=.38,turn=-.6,steps=3,n=7)
    for j,(d,r,h) in enumerate(((-.29,.039,.37),(-.116,.16,.07),(.034,.23,.45),
                               (.23,.076,.81),(.36,.059,.33))):
        _lock([(1.83,1.93+d,84.48,.18*r),(6.43,2.26+d,83.61,.82*r),
               (9.32,2.59+d,81.32,1.24*r),(10.36,2.91+d,78.44,1.17*r),
               (10.13,3.19+d,76.86,1.21*r),(9.73,4.01+1.18*d,75.64-.27*h,.97*r),
               (8.93,5.25+1.29*d,74.32-.39*h,.79*r),
               (8.02,6.09+1.22*d,73.28-.57*h,.42*r),
               (7.48,6.33+1.16*d,72.13-1.29*h,.013)],
              light=1.53+.73*sin(2.56*j),depth=.45,turn=.52,steps=3,n=6)


def _wisps():
    # A slim forelock rolls forward out of the part. The fibres meet twice
    # along its length but peel apart again near the outer third of the brow.
    for j,(d,r,h) in enumerate(((-.28,.041,.18),(-.13,.098,.6),(.08,.149,.92),
                               (.21,.046,.31),(.36,.033,.95))):
        f=cos(2.62*j)
        _lock([(9.01,1.62+d,81.69,.38*r),(10.78,1.51+d,79.16,.86*r),
               (11.14+.21*f,1.31+.91*d,77.44,1.06*r),
               (11.06+.19*f,.73+1.12*d,76.04,1.23*r),
               (10.81+.22*f,-.16+1.17*d,74.78+.24*f,1.11*r),
               (10.54+.11*f,-1.53+1.34*d,73.84+.21*f,.93*r),
               (10.27,-2.95+1.36*d,73.06-.37*h,.62*r),
               (9.75,-3.92+1.09*d,72.61-.51*h,.36*r),
               (9.37,-4.33+.95*d,72.39-.83*h,.013)],
              light=1.38+.46*sin(2.13*j),turn=-.41,depth=.44,n=5,steps=3)
    # The shorter arc leaves a narrow band of skin at the other temple.
    for j,(d,r) in enumerate(((-.24,.04),(-.084,.13),(.073,.086),(.29,.042))):
        _lock([(7.91,2.46+d,81.21,.28*r),(10.19,2.35+d,79.39,.94*r),
               (10.58,2.04+d,77.19,1.17*r),(10.62,1.96+d,75.71,1.08*r),
               (10.38,2.33+.96*d,74.53,.94*r),
               (9.88,3.37+1.37*d,73.47+.19*d,.78*r),
               (9.27,4.63+1.29*d,72.73-.19*j,.58*r),
               (8.46,5.58+1.08*d,72.21-.28*j,.33*r),
               (7.85,5.97+.87*d,71.83-.41*j,.013)],
              light=1.31+.64*cos(2.42*j),turn=.53,depth=.4,n=5,steps=3)
    for j,(d,r) in enumerate(((-.13,.045),(.04,.113),(.23,.038))):
        _lock([(8.18,-5.39+d,78.19,.48*r),(8.56,-5.47+d,76.52,1.06*r),
               (8.79,-5.36+d,74.81,1.24*r),(8.38,-5.49+d,73.34,1.04*r),
               (7.72,-6.09+d,72.04,.86*r),(7.06,-6.61+d,70.66,.69*r),
               (6.83,-6.74+1.17*d,69.61-.17*j,.51*r),
               (6.79,-6.65+1.26*d,68.72-.33*j,.27*r),
               (6.63,-6.55+1.48*d,68.06-.54*j,.013)],
              light=1.62+.43*cos(2.64*j),turn=.32,depth=.4,n=5,steps=3)


def _comb(s):
    # Gather the hair over the ear into the tie in arcs. Vary the pitch so
    # each larger section has a separate ridge, valley and escaping thread.
    for j,(t,r) in enumerate(((0.,.069),(.101,.262),(.158,.076),(.35,.147),
                              (.489,.042),(.69,.271),(.769,.091),(.881,.047))):
        a=sin(4.71*j+.41*s)
        _lock([(-3.81,s*(2.76+.44*t),84.79,.31*r),
               (-4.69+3.1*t,s*(5.24+.67*t),83.33+.76*t,.88*r),
               (-5.16+4.72*t,s*(7.16+.47*t),81.16+1.74*t+.14*a,1.21*r),
               (-5.12+6.47*t,s*(8.11+.68*t+.17*a),78.38+2.51*t,1.33*r),
               (-4.34+7.16*t,s*(8.46+.37*t+.19*a),75.78+2.87*t,1.26*r),
               (-2.81+6.82*t,s*(8.63-.23*t+.21*a),73.8+2.48*t,1.16*r),
               (-.27+5.33*t,s*(8.24-.42*t+.11*a),72.37+2.31*t,.89*r),
               (1.4+4.17*t,s*(7.98-.58*t),71.83+1.89*t-.21*a,.51*r),
               (2.76+2.71*t,s*(7.39-.33*t),71.36+.92*t-.34*a,.013)],
              (1,0,0),1.8+.79*cos(j*2.32+s),.34,.62*s,3,5)
    # Taper from the top of the ear into the sideburn without a square cut.
    for j,(d,r) in enumerate(((-.29,.067),(-.18,.17),(.09,.052),(.26,.066))):
        _lock([(.73+d,8.04*s,73.93,.41*r),(1.46+d,8.13*s,71.89,r),
               (1.39+1.46*d,7.75*s,69.78,1.14*r),
               (1.58+1.87*d,7.36*s,67.97,1.07*r),
               (2.37+2.04*d,7.09*s,66.61+.31*d,.68*r),
               (3.08+2.11*d,6.92*s,65.83-.49*d,.46*r),
               (3.35+2.07*d,6.73*s,65.22-.42*j+.34*s,.013)],
              (1,0,0),1.53+.49*sin(2.31*j),.37,.47*s,3,5)


def _pinwork():
    _ribbon()
    # A pair of curling gold veins and inlaid droplets on the outer petals.
    for s in (-1,1):
        smooth([(-.82,2.77*s,84.86),(-1.04,3.92*s,86.43),
                (-1.58,4.49*s,87.74),(-2.39,4.59*s,89.32),
                (-3.24,5.19*s,90.99)],
               [.074,.097,.11,.067,.032],gold,'Bronze',5,3)
        smooth([(-1.05,3.94*s,86.46),(-1.22,4.77*s,87.12),
                (-1.92,5.07*s,87.96),(-2.39,4.59*s,89.32)],
               [.079,.061,.071,.033],gold,'Bronze',5,3)
        ell((-1.54,4.74*s,87.54),(.154,.234,.334),jade,'Lacquer',8,4)
        ell((-1.39,4.79*s,87.66),(.056,.093,.097),pearl,'Lacquer',7,3)


def _fall():
    start=len(geo.verts)
    _tail()
    # Fine gathers cross the tail on its back and return towards the core.
    # Keep the low ends behind the collar throughout the stroke.
    for s in (-1,1):
        for j,(t,r) in enumerate(((.08,.065),(.19,.197),(.28,.081),
                                  (.47,.34),(.69,.121),(.89,.071))):
            a=cos(2.12*j+.68*s)
            _lock([(-5.87,s*(1.27+t),92.67,.46*r),
                   (-10.36,s*(1.44+1.23*t),95.81+.37*a,r),
                   (-15.99-.63*a,1.47+s*(1.71+1.56*t),92.57+.91*a,1.28*r),
                   (-20.77+.78*t,3.91+s*(1.46+3.71*t),83.68+.63*a,1.41*r),
                   (-21.63+1.29*t,6.27+s*(.87+5.27*t),72.73+.63*a,1.34*r),
                   (-21.15+1.68*t,9.47+s*(.14+6.41*t),64.59+.89*a,1.13*r),
                   (-24.91+2.12*t,12.41+s*(.19+6.58*t),58.23+1.33*a,.91*r),
                   (-29.45+2.18*t,14.87+s*(.48+6.36*t),51.57+1.67*a,.79*r),
                   (-30.18+1.89*t,15.28+s*(1.89+4.27*t),44.36+2.21*a,.56*r),
                   (-27.49+2.14*t,12.55+s*(2.46+3.65*t),38.73+2.18*a,.24*r),
                   (-23.11+2.43*t,11.29+s*(2.12+2.84*t),34.91+2.79*a,.014)],
                  light=1.93+.58*a,depth=.42,turn=.69*s,steps=3,n=5)
    for k in range(start,len(geo.verts)):
        x,y,z=geo.verts[k]
        t=_ease((86.-z)/47.)
        roll=sin(t*pi*1.62)
        dy=y-3.-12.*t
        fold=sin(.26*z+.64*dy)*sin(pi*t)
        geo.verts[k]=(x-1.36*roll-.57*fold,
                      y-.12*dy*t+2.09*roll+.57*fold,z+.61*fold)


def _silk(tone,tail):
    # Bake broad, broken bands at the two bends. Keep a little reflected
    # light inside the ponytail so it reads against the lacquered wood.
    blue=colour('26303C' if not tail else '2B3643')
    def mark(x,y,z):
        if tail:
            u=y-.48*x+.34*z+1.07*sin(.21*z)
            wave=.71*sin(.84*u)+.29*cos(2.16*u)
            bend=exp(-((z-79.3-2.83*wave)/4.93)**2)
            bend+=.86*exp(-((z-53.94-3.76*wave)/5.74)**2)
            crest=.49*exp(-((z-92.-2.32*wave)/3.06)**2)
            grain=1.92*u+.58*sin(.13*z+.87*x)
            body=1.06+.18*wave
            mix=.17+.12*bend
        else:
            a=atan2(y,x+1.3)
            wave=sin(3.48*a+.17*z)+.33*cos(6.31*a)
            bend=exp(-((z-79.62-1.47*wave)/2.04)**2)
            crest=.66*exp(-((z-73.89-1.66*wave)/1.46)**2)
            grain=16.*a-.57*z+.78*sin(.49*z+3.88*a)
            body=1.08+.094*cos(6.76*a+.39*z)
            mix=.054+.18*bend
        gloss=body+.11*sin(grain)+.078*cos(1.74*grain)+.31*bend+.18*crest
        return value(tuple(p+(q-p)*mix for p,q in zip(tone,blue)),gloss)
    return mark


def hairstyle():
    front=len(geo.faces)
    base=len(geo.verts)
    _roots()
    # Sink only the skull cap under the skin where its pointed lower edge
    # used to peek through. Leave the overlying combed locks independent.
    for k in range(base,base+156*22):
        x,y,z=geo.verts[k]
        part=_ease((x-6.1)/1.76)*_ease((78.27-z)/1.73)*_ease((2.25-abs(y-1.24))/1.21)
        geo.verts[k]=(x-1.33*part,y,z+.64*part)
    for s in (-1,1):
        _brush(s)
        _sides(s,base)
    _fringe()
    # Draw the top of the longer fan diagonally over the brow. Lift the
    # hairline where the two fans meet, retaining a small crescent of skin.
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        fan=_ease((x-2.41)/5.46)*_ease((z-71.88)/4.42)*_ease((85.43-z)/2.21)
        narrow=_ease((7.47-abs(y))/3.34)
        roll=sin(.53*(z-76.1))
        peak=exp(-((y-1.17)/1.12)**2-((z-75.62)/1.96)**2)
        rise=exp(-((y+2.73)/3.37)**2-((z-81.03)/3.05)**2)
        geo.verts[k]=(x+.49*fan*rise,
                      y+fan*narrow*(.03+.77*roll),
                      z+fan*(.91*rise+.47*peak-.17*roll))
    _part()
    first=len(geo.verts)
    _temples()
    for k in range(first,len(geo.verts)):
        x,y,z=geo.verts[k]
        side=1 if y>0 else -1
        tuck=_ease((z-68.)/3.)*_ease((4.37-x)/2.34)*_ease((x+6.)/4.)
        end=_ease((74.-z)/6.)*_ease((x-2.9)/2.)
        cheek=_ease((70.-z)/3.37)*end
        geo.verts[k]=(x+end*(.48+.32*sin(.59*z))-.47*cheek,
                      y*(1.-.052*tuck)+side*(.21*end+.25*cheek),
                      z+cheek*(.95+.44*side+.21*sin(x)))
    for s in (-1,1):
        _comb(s)
    # Keep the inflection above the eyebrow even when the skin moves.
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        lift=_ease((73.93-z)/1.81)*_ease((z-68.2)/1.6)*_ease((x-4.12)/1.16)*_ease((7.01-abs(y))/.96)
        geo.verts[k]=(x+.46*lift,y+(.59 if y>0 else -.59)*lift,z+.64*lift)
    _wisps()
    pin=len(geo.faces)
    _pinwork()
    tail=len(geo.faces)
    _fall()
    for i in range(front,len(geo.faces)):
        if pin<=i<tail:
            continue
        tint,slot=geo.paints[i]
        geo.paints[i]=(_silk(tint,i>=tail),slot)
