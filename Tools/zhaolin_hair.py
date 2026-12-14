"""Shen Ting · Zhaolin. Hair in Head bind space, in centimetres, facing +X."""
from math import cos, exp, pi, sin
import pilgrim_shapes as geo
from jade_hair import _lock
from lan_hair import _ease
from jiyue_hair import _roots, _sides
from langyu_hair import _comb, _fall
from huaijin_hair import _earline, _silk
from lingxiao_hair import _crest
from qingheng_hair import _top, _binding


def _sweep():
    # The main crossing lock lifts clear of the part before folding down
    # towards the left temple. The second arc stays above the moving brow.
    # Thin hairs split on the inside of the arc and tuck under the ridge.
    arcs=(
        ((5.33,2.48,83.73,.21),(8.42,2.71,81.94,.67),
         (10.05,2.44,79.96,.8),(10.67,1.88,77.91,.75),
         (10.74,.79,76.31,.67),(10.41,-1.38,75.11,.55),
         (9.92,-3.87,74.37,.43),(9.06,-5.47,73.36,.32),
         (7.98,-6.74,72.31,.18),(6.98,-7.04,70.93,.016)),
        ((8.74,2.36,81.06,.08),(10.09,2.57,79.15,.19),
         (10.69,2.09,77.23,.29),(10.81,1.08,75.62,.36),
         (10.62,-.47,74.46,.31),(10.43,-2.32,73.82,.24),
         (10.12,-3.69,73.36,.17),(9.78,-4.61,72.83,.12),
         (9.34,-5.71,72.18,.014)),
        ((6.58,4.72,81.31,.19),(8.42,4.05,79.78,.56),
         (9.24,3.65,77.83,.61),(9.37,3.87,76.19,.53),
         (9.03,4.86,74.64,.49),(8.19,6.06,73.67,.37),
         (6.98,7.01,72.54,.26),(6.23,7.48,71.14,.14),
         (5.94,7.76,69.74,.013)))
    for i,curve in enumerate(arcs):
        s=1 if i==2 else -1
        for j,(offset,radius,relief) in enumerate((
                (-1.04,.084,.15),(-.59,.44,.14),(.005,.81,-.084),
                (.18,.21,.32),(.73,.35,.06),(1.03,.071,.16))):
            phase=2.57*j+3.36*i
            path=[]
            for k,(x,y,z,w) in enumerate(curve):
                t=k/(len(curve)-1)
                bow=sin(pi*t)
                spread=offset+.22*bow*sin(6.18*t+phase)
                end=t**4*(.36 if i==1 else .66)
                path.append((x+relief*w+.127*bow*cos(phase+.57*k)+end*.28*sin(phase),
                             y+spread*(w+.53*end),
                             z-s*.84*spread*t*w+end*cos(phase),max(.013,radius*w)))
            _lock(path,light=(1.51,1.27,.91,1.69,1.08,1.52)[j],
                  depth=.42,turn=.61*s,steps=3,n=7 if j==2 else 5)
    # Several fine return strokes soften the edge on the short side.
    for j,(d,r,h) in enumerate(((-.45,.055,.36),(-.18,.117,.06),
                               (.08,.072,.51),(.38,.038,.9))):
        _lock([(8.91,3.35+d,78.13,.037),(9.47,2.96+d,76.81,r),
               (9.27,3.13+.91*d,75.52+.33*h,.88*r),
               (8.91,3.82+d,74.79+.31*h,.67*r),
               (8.42,4.62+.79*d,74.13+.27*h,.51*r),
               (8.18,5.01+.67*d,73.48+.21*h,.013)],
              light=1.11+.14*j,depth=.47,turn=.24,steps=3,n=5)
    for i,(d,r,length) in enumerate(((-.34,.057,1.31),(.02,.122,.71),
                                     (.17,.048,.19),(.48,.033,-.29))):
        _lock([(10.23,2.31+d,78.43,.016),(10.79,2.08+d,76.98,r),
               (10.94,1.36+d,75.38,1.16*r),(10.81,.25+d,74.26,.89*r),
               (10.46,-1.32+d,73.41,.67*r),(10.22,-2.74+d,72.79,.41*r),
               (9.94,-3.59+d-.58*length,72.36-.39*length,.014)],
              light=1.36+.21*i,depth=.49,turn=-.39,steps=3,n=5)


def _temples(s):
    # Under the band, broad, dark sections fill the hollow behind the
    # finer ridges which rise from the ear. Stop inside the gathered hair.
    _lock([(-3.04,2.21*s,84.67,.39),(-1.38,3.84*s,83.82,.87),
           (.34,5.27*s,82.93,1.37),(1.86,6.54*s,81.36,1.46),
           (3.09,7.31*s,79.03,1.17),(3.33,7.54*s,76.96,.56),
           (3.14,7.52*s,75.29,.067)],axis=(1,0,0),light=.83,
          depth=.51,turn=.52*s,steps=3,n=8)
    _comb(s)
    _earline(s)
    # Comb short hair backward over each ear. Keep the tips light and
    # turn them back into the curve of the sideburn, clear of the helix.
    for j,(u,w) in enumerate(((0.,.059),(.14,.268),(.24,.156),(.42,.369),
                              (.56,.29),(.73,.127),(.88,.246),(.99,.052))):
        a=sin(3.67*j+.87*s)
        _lock([(.41+3.51*u,s*(7.84-.35*u),76.12,.33*w),
               (1.49+3.27*u,s*(8.21-.4*u),73.92,1.23*w),
               (1.88+2.26*u,s*(8.1-.16*u),71.69,1.28*w),
               (1.77+2.09*u,s*(7.61-.24*u),70.01,w),
               (1.97+1.69*u,s*(7.28-.09*u),68.51-.43*u,.63*w),
               (2.53+1.54*u,s*(7.09-.15*u),67.34-u+.83*a,.013)],
              (1,0,0),1.19+.39*a,.31,.48*s,3,6)
    # Two arcs leave a sliver of skin between them at eye height.
    # The long one swings forward before bending back at the jaw. Its
    # partner on the far cheek ends higher and turns a little wider.
    for i,guide in enumerate((
        ((6.74,6.31,78.42,.36),(7.41,6.79,76.01,.88),
         (6.48,7.42,73.47,1.07),(5.03,7.86,71.54,.87),
         (4.13,7.88,69.44,.71),(4.04,7.57,67.48,.56),
         (4.51,7.32,65.95,.39),(4.89,7.03,64.74,.17),
         (4.81,6.97,63.13,.013)),
        ((8.37,5.26,78.51,.37),(8.21,6.58,75.74,.81),
         (7.48,7.27,73.63,.94),(6.29,7.71,71.49,.91),
         (5.97,7.55,69.36,.67),(6.46,7.26,67.26,.52),
         (6.82,7.06,65.03,.41),(6.65,6.79,62.87,.27),
         (6.06,6.91,61.39,.13),(5.37,7.32,60.24,.013)))):
        for j,(d,r,l) in enumerate(((-.91,.043,.21),(-.58,.119,.57),
                                   (-.23,.29,.39),(.125,.376,.9),
                                   (.48,.153,.68),(.68,.072,.13),(.89,.036,.82))):
            q=cos(2.79*j+1.36*s+.62*i)
            path=[]
            for k,(x,y,z,w) in enumerate(guide):
                t=k/(len(guide)-1)
                tip=_ease((t-.53)/.47)
                sway=sin(pi*t)
                spread=d*(.88*w+.55*tip)+.16*q*sway
                path.append((x+spread+.22*tip*s,
                             s*(y-.27*spread+.18*sway*q+.37*tip*q),
                             z+tip*(.93*s+2.11*(.56-l)+.42*q+.86*i),
                             max(.013,w*r*(1.-.21*t))))
            _lock(path,(1,0,0),1.35+.35*q,.42,s*(.53+.2*q),3,6 if r>.12 else 5)


def _tie(s):
    # Shallow comb ridges lead from the back of the ear into the band.
    # Thin returns lift out for a moment and then turn under the knot.
    for j,(t,r) in enumerate(((0.,.59),(.17,.41),(.32,.097),(.46,.87),
                              (.58,.54),(.73,.36),(.81,.103),(.94,.33))):
        a=cos(j*2.68+.57*s)
        _lock([(-4.54,s*(1.47+t),84.51,.19*r),
               (-7.22+1.39*t,s*(1.41+4.11*t),82.66,.78*r),
               (-9.68+4.02*t*t,s*(.91+6.36*t),78.61,1.17*r),
               (-10.84+6.41*t*t,s*(.68+7.44*t),72.72,1.21*r),
               (-9.77+6.38*t*t,s*(.74+6.84*t),68.02+1.33*t,.91*r),
               (-8.12+4.24*t*t,s*(.77+5.72*t),63.86+2.51*t,.56*r),
               (-6.51+2.36*t*t,s*(.39+4.85*t),61.96+2.16*t+.44*a,.016)],
              light=1.11+.36*a,turn=.58*s,steps=3,n=6)
    for j,(d,r) in enumerate(((-.61,.11),(-.31,.21),(.08,.42),(.41,.16),(.81,.05))):
        _lock([(-3.89,s*(2.33+.36*d),85.82,.27*r),
               (-2.13,s*(3.32+.61*d),84.64,.68*r),
               (-.34+1.1*d,s*(5.57+.52*d),83.23+.26*d,.94*r),
               (.19+1.69*d,s*(7.61+.17*d),80.69+.81*d,r),
               (.94+1.91*d,s*(8.39-.31*d),78.14+.82*d,.91*r),
               (2.76+1.83*d,s*(8.04-.54*d),75.73+.86*d,.47*r),
               (4.08+1.44*d,s*(7.68-.57*d),74.16+.71*d,.013)],
              (1,0,0),1.17+.36*cos(j*2.3+s),.34,.49*s,3,6)


def hairstyle():
    front=len(geo.faces)
    base=len(geo.verts)
    _roots()
    # Blend the near-flat central hairline into the two uneven banks.
    # Keep the buried seam inside the scalp at the corners.
    for k in range(base,base+156*22):
        x,y,z=geo.verts[k]
        bank=_ease((x-4.12)/3.4)*_ease((80.25-z)/3.32)
        part=exp(-((y-1.81)/1.22)**2)
        line=75.64-.116*(y-1.76)**2-.83*part+.073*sin(3.51*y)
        dz=bank*(.46*part-.93-.059*sin(2.71*y))
        fade=bank*_ease((77.42-z)/1.31)*_ease((4.86-abs(y-1.46))/1.2)
        geo.verts[k]=(x-.19*bank*part,y,z+dz+.74*fade*(line-z-dz))
    for s in (-1,1):
        _sides(s,base)
        _temples(s)
        _tie(s)
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        tuck=_ease((abs(y)-6.8)/1.63)*_ease((z-69.)/4.)*_ease((83.6-z)/3.8)
        geo.verts[k]=(x,y*(1.-.033*tuck),z)
    _top()
    _sweep()
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        root=_ease((x+2.)/2.5)*_ease((6.-x)/3.1)*_ease((z-82.)/2.8)
        wave=_ease((x-3.)/6.)*_ease((z-74.)/4.)*_ease((85.-z)/3.)
        geo.verts[k]=(x+.24*wave,y-.21*wave,z-1.11*root+.38*wave)
    _binding()
    pin=len(geo.faces)
    start=len(geo.verts)
    _crest()
    for k in range(start,len(geo.verts)):
        x,y,z=geo.verts[k]
        geo.verts[k]=(x,y*(1.-.069*_ease((abs(y)-2.)/2.)),z-.11*max(0.,z-86.))
    tail=len(geo.faces)
    start=len(geo.verts)
    _fall()
    # Keep the free ends in the tested shoulder envelope of Lingxiao.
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
