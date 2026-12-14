"""Shen Ting · Lingxiao. Combed in Head bind space before the proportions pass."""
from math import cos, exp, pi, sin

import pilgrim_shapes as geo
from shenting_hair import gold, pearl, jade
from jade_hair import _lock
from lan_hair import _ease
from jiyue_hair import _roots, _sides
from langyu_hair import _fall, _pinwork
from huaijin_hair import _temple, _undercomb, _forehead, _silk


def _sweep():
    # Follow the inside of the long wave down from the high side of
    # the part. The underside rolls forward and the tips fan apart over
    # the outer half of the brow. A few thinner hairs cross that curve.
    for j,(d,r) in enumerate(((-.44,.042),(-.28,.13),(-.095,.204),
                               (.106,.226),(.251,.052),(.38,.083),(.56,.037))):
        f=cos(2.43*j)
        a=sin(1.84*j)
        _lock([(6.36,2.39+d,83.86,.19*r),
               (9.78,2.17+1.16*d,81.97+.17*a,.86*r),
               (11.12+.21*f,1.97+1.34*d,79.43,1.16*r),
               (11.68+.16*f,1.99+1.27*d,77.41,1.25*r),
               (11.64+.17*f,1.47+.94*d,75.62+.23*a,1.06*r),
               (11.13+.19*f,.36+.92*d,74.33+.28*a,.89*r),
               (10.55+.13*f,-1.42+1.34*d,73.51+.32*a,.73*r),
               (10.16+.08*f,-3.06+1.44*d,72.93+.34*a,.48*r),
               (9.53+.15*f,-4.26+1.37*d,72.29+.31*a,.25*r),
               (8.89+.29*f,-5.06+1.47*d,71.80+.33*f+.21*a,.013)],
              light=1.69+.87*f,depth=.43,turn=.57,steps=3,n=6)
    # The smaller fan runs in the opposite direction. Three fine
    # curved ends extend past its silhouette, ahead of the sideburn.
    for j,(d,r) in enumerate(((-.18,.031),(-.04,.107),(.12,.059))):
        _lock([(9.02,3.82+d,81.78,.31*r),(10.36,3.63+d,79.48,r),
               (10.66,3.73+1.17*d,77.42,1.19*r),(10.14,4.39+d,75.62,.93*r),
               (9.73,5.23+d,74.69,.83*r),(8.74,6.37+d,73.12-.11*j,.61*r),
               (7.43,6.82+1.38*d,71.88-.26*j,.38*r),
               (6.83,6.94+1.74*d,70.91-.48*j,.013)],
              light=2.23-.29*j,depth=.48,turn=-.51,steps=3,n=5)


def _whorls(s):
    # Bridge the short edge of hair above the ear. Long and short
    # tips peel apart at the sideburn and turn back along the cheek.
    for j,(u,r) in enumerate(((0.,.057),(.18,.211),(.41,.137),
                               (.54,.241),(.77,.044),(.96,.101))):
        a=sin(2.63*j+.58*s)
        _lock([(-1.61+3.2*u,s*8.09,78.92,.24*r),
               (-1.17+3.74*u,s*(8.64+.076*a),76.19,r),
               (.09+3.14*u,s*(8.72+.109*a),74.69+.52*u,1.21*r),
               (1.41+2.42*u,s*(8.48+.11*a),73.44+.36*u,1.03*r),
               (2.28+1.96*u,s*(8.01+.19*a),71.81+.46*u,.92*r),
               (2.59+1.67*u,s*(7.73+.21*a),69.85+.31*a,.71*r),
               (2.86+1.58*u,s*(7.39+.17*a),68.14+.42*a,.44*r),
               (3.64+1.71*u,s*(7.09+.21*a),66.73-.69*u+.62*a,.013)],
              (1,0,0),1.84+.78*a,.42,.73*s,3,5)


def _crest():
    _pinwork()
    # A split gold rib frames the pool of pale green in the front leaf.
    # The enamel and the pin keep their own material and vertex colours.
    for s in (-1,1):
        geo.smooth([(1.68,.12*s,86.34),(1.76,.66*s,87.04),
                    (1.33,.81*s,88.12),(.94,.66*s,88.89),
                    (.56,.15*s,90.06),(.12,.04*s,91.04)],
                   [.068,.092,.077,.069,.057,.027],gold,'Bronze',6,3)
        geo.smooth([(1.57,.65*s,87.67),(1.29,1.14*s,87.92),
                    (.94,1.51*s,88.77),(.77,1.89*s,89.04)],
                   [.074,.083,.061,.03],gold,'Bronze',5,3)
        # Extend the main leaf's vein into the folded outer petal.
        geo.smooth([(.75,1.86*s,89.07),(.21,2.66*s,89.74),
                    (-.28,2.25*s,90.85),(-.69,2.27*s,92.33)],
                   [.062,.079,.068,.031],gold,'Bronze',5,3)
    geo.ell((1.44,0,87.81),(.26,.43,.66),jade,'Lacquer',10,6)
    geo.ell((1.675,-.12,87.98),(.056,.092,.14),pearl,'Lacquer',7,4)


def hairstyle():
    front=len(geo.faces)
    base=len(geo.verts)
    _roots()
    for k in range(base,base+156*22):
        x,y,z=geo.verts[k]
        part=_ease((x-6.1)/1.76)*_ease((78.27-z)/1.73)*_ease((2.6-abs(y-1.28))/1.21)
        geo.verts[k]=(x-1.33*part,y,z+.64*part)
    for s in (-1,1):
        _sides(s,base)
        _temple(s)
        _whorls(s)
    _undercomb()
    _forehead()
    # Lift the part to one side, tuck the bulge over the forehead, and
    # leave the short strands framing the eyes where the lids can move.
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        bank=_ease((x-3.8)/5.)*_ease((z-71.8)/4.)*_ease((85.1-z)/3.8)
        wave=exp(-((y-.66)/3.82)**2)
        side=_ease((abs(y)-5.4)/2.)*_ease((x-1.2)/3.)*_ease((74.-z)/4.)
        geo.verts[k]=(x-.286*bank+.23*side*sin(.69*z),
                      y+.87*bank*wave+.26*side*sin(.53*z+.17*y),
                      z+bank*(.28+.42*wave-.034*y))
    # Back the lifted outer wave with a tapered layer that follows the
    # forehead. Keep some daylight between the finer wisps at the edge.
    for j in range(4):
        f=j/3.
        _lock([(6.12,1.28-1.23*f,83.11,.27),
               (9.66,1.13-1.95*f,80.91,.77),
               (10.54,.84-2.07*f,78.24,.96),
               (10.66,.26-3.02*f,76.49,1.08),
               (10.24,-.84-3.22*f,75.17+.53*f,.94),
               (9.72-.31*f,-2.63-2.57*f,74.13+.64*f,.746),
               (8.89-.67*f,-4.38-1.71*f,73.01+.58*f,.572),
               (7.97-.78*f,-5.43-1.24*f,72.19+.14*f,.04)],
              light=.86+.11*j,depth=.43,turn=.57,steps=3,n=7)
    _sweep()
    pin=len(geo.faces)
    _crest()
    tail=len(geo.faces)
    start=len(geo.verts)
    _fall()
    # Draw the tail close to the binding before it flares behind the
    # shoulder. Keep the free ends within the original swing envelope.
    for k in range(start,len(geo.verts)):
        x,y,z=geo.verts[k]
        t=_ease((88.-z)/49.)
        fan=y-3.-12.*t
        bend=sin(pi*t)
        lift=bend*(.76*sin(.31*z+.61*fan)+.51*cos(.24*z-.43*x))
        gather=exp(-((z-76.)/7.8)**2)*_ease((-x-12.)/7.)
        geo.verts[k]=(x-.69*bend+.21*lift-.45*gather,
                      y-(.086*t+.124*gather)*fan+1.29*bend+.71*lift,z+.24*lift)
    for i in range(front,len(geo.faces)):
        if pin<=i<tail:
            continue
        tint,slot=geo.paints[i]
        geo.paints[i]=(_silk(tint,i>=tail),slot)
