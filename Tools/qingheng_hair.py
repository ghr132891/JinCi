"""Shen Ting · Qingheng. A swept, high-bound top and loose temple locks.

All guides are in the Head bind pose in cm, facing +X, before proportions().
"""
from math import cos, exp, pi, sin

import pilgrim_shapes as geo
from jade_hair import _lock
from lan_hair import _ease
from jiyue_hair import _roots, _sides
from langyu_hair import _fall
from huaijin_hair import _silk, _temple, _wave
from lingxiao_hair import _crest


def _top():
    # Part just above the inside of the right brow. Long diagonal ridges
    # travel past the opposite temple towards the tie. The dip between
    # them stays high on the forehead, with the roots visible underneath.
    _wave([(-3.04,.01,84.72,.46),(.61,-.74,84.97,1.21),
           (4.62,-2.7,83.39,1.64),(6.97,-4.31,81.32,1.67),
           (7.64,-5.39,79.29,1.53),(7.79,-5.78,77.32,1.26),
           (7.24,-6.28,75.62,.98),(6.11,-7.01,74.09,.7),
           (4.18,-7.64,72.98,.41),(2.85,-7.98,71.77,.026)],-1,.2,.89)
    _wave([(-3.01,-.88,84.34,.37),(1.32,-3.76,83.41,1.14),
           (4.04,-5.69,81.68,1.32),(5.28,-6.86,79.49,1.27),
           (5.52,-7.39,77.59,1.17),(4.71,-7.98,75.7,1.01),
           (3.04,-8.18,74.63,.69),(1.46,-8.23,73.79,.48),
           (.67,-7.91,72.78,.021)],-1,2.71,.8)
    _wave([(-2.93,.94,84.56,.42),(1.19,1.64,85.13,.96),
           (5.71,1.33,84.4,1.42),(8.44,.01,82.63,1.67),
           (9.78,-1.52,80.51,1.68),(9.84,-2.91,78.46,1.4),
           (9.08,-4.36,76.93,1.09),(7.97,-5.62,76.1,.83),
           (6.14,-6.89,75.19,.62),(4.09,-7.72,73.81,.023)],-1,2.18,1.08)
    # Turn the leading lock up at the root before sending it diagonally
    # across the corner of the forehead. Keep daylight under its tip.
    _wave([(-2.82,1.54,84.58,.29),(1.79,2.17,85.17,.74),
           (5.26,2.79,84.39,.86),(8.19,2.68,82.85,1.04),
           (9.89,2.06,80.17,1.23),(10.36,1.04,78.26,1.17),
           (10.26,-.77,76.56,1.06),(9.74,-2.94,75.55,.93),
           (8.96,-4.85,74.59,.77),(7.98,-6.28,73.51,.53),
           (6.76,-7.23,71.88,.24),(5.54,-7.71,70.32,.019)],-1,4.78,1.02)
    # The smaller return runs back behind the ear. Offset the two
    # ridges in height to flatten the profile above the short temple.
    _wave([(-3.11,1.62,84.46,.41),(.92,3.12,83.98,1.21),
           (4.6,4.39,82.64,1.33),(7.19,4.68,80.59,1.37),
           (8.37,4.36,78.93,1.32),(8.57,4.18,77.04,1.14),
           (8.21,4.92,75.66,.96),(6.84,6.41,74.57,.82),
           (4.53,7.56,73.6,.47),(2.26,7.85,72.7,.016)],1,.91,.93)
    _wave([(-3.81,2.12,84.46,.39),(-.74,4.39,83.5,1.16),
           (2.77,6.09,81.91,1.54),(5.45,6.76,79.57,1.43),
           (6.17,6.96,77.85,1.18),(5.61,7.43,76.21,1.03),
           (4.25,8.03,74.69,.74),(2.28,8.23,73.9,.51),
           (.74,8.06,73.47,.022)],1,2.42,.79)


def _part():
    # Three progressively looser, finer locks. They cross in front view,
    # but have different depths and lengths when the head turns. Keep the
    # ends which reach brow level well forward of its mobile outer edge.
    guides=(
        ((6.06,2.54,83.1,.17),(9.28,2.67,81.02,.45),
         (10.26,2.33,79.06,.58),(10.54,1.85,77.44,.59),
         (10.41,.79,75.96,.5),(10.23,-.99,74.74,.47),
         (9.87,-3.06,73.93,.39),(9.24,-4.93,73.11,.29),
         (8.21,-6.11,72.04,.18),(7.57,-6.65,70.1,.02)),
        ((9.91,2.12,79.38,.055),(10.44,2.13,77.91,.16),
         (10.76,1.84,76.37,.19),(10.81,1.27,74.9,.19),
         (10.74,.45,73.96,.17),(10.61,-.81,73.06,.141),
         (10.38,-1.98,72.41,.093),(10.08,-2.73,71.84,.068),
         (9.99,-3.15,71.19,.013)),
        ((7.39,4.32,80.03,.14),(8.72,3.67,78.85,.51),
         (9.21,3.12,77.19,.6),(9.26,3.31,75.9,.53),
         (8.88,4.39,74.56,.48),(8.06,5.82,73.36,.37),
         (7.34,6.73,71.77,.25),(6.89,6.98,70.08,.13),
         (6.98,6.77,68.69,.013)))
    for i,guide in enumerate(guides):
        side=1 if i==2 else -1
        for j,(d,r,h) in enumerate(((-1.,.09,.12),(-.53,.41,.11),
                                    (.03,.84,-.13),(.24,.18,.36),
                                    (.72,.31,.16),(1.12,.068,.08))):
            a=3.24*i+4.18*j
            path=[]
            for k,(x,y,z,w) in enumerate(guide):
                t=k/(len(guide)-1)
                wave=sin(pi*t)
                spread=d+.19*wave*sin(6.2*t+a)
                tips=t**4*(.58 if i!=1 else .32)
                path.append((x+h*w+.12*wave*cos(a+.67*k)+.22*tips*sin(a),
                             y+spread*(w+.5*tips),
                             z-side*.72*spread*t*w+tips*cos(a),max(.013,w*r)))
            _lock(path,light=(1.92,1.26,.84,2.18,1.57,2.02)[j],
                  depth=.48,turn=.51*side,steps=3,n=7 if j==2 else 5)
    # The free lock divides at two different heights. Let one filament
    # turn back into the trailing edge and the others cross over the brow.
    for j,(r,x,y,z) in enumerate(((.067,-.17,.5,.24),(.038,.09,.83,.37),
                                 (.096,-.06,-.56,.52),(.043,.21,-.89,.93))):
        _lock([(10.31+x,2.14,78.29,.37*r),(10.57+x,1.96,76.84,r),
               (10.64+x,1.48+.23*y,75.34+.11*z,1.26*r),
               (10.65+x,.51+.53*y,74.04+.12*z,1.12*r),
               (10.43+x,-.83+.87*y,73.08+.38*z-.26*y,.92*r),
               (10.19+x,-2.01+1.17*y,72.46+.67*z-.18*y,.66*r),
               (10.05+x,-2.91+1.32*y,71.85+.85*z,.31*r),
               (9.94+x,-3.39+1.54*y,71.27+z,.013)],
              light=1.48+.31*j,depth=.52,turn=-.37,steps=4,n=5)
    # Back the outer bend of the leading wave where it folds into the
    # temple. The separate locks remain visible on the exposed side.
    _lock([(8.65,-3.11,77.63,.24),(8.48,-4.11,76.22,.76),
           (8.09,-5.21,75.11,.87),(7.52,-5.98,74.03,.77),
           (6.84,-6.63,73.23,.56),(6.02,-7.21,72.48,.032)],
          light=.92,depth=.41,turn=-.58,steps=3,n=7)


def _binding():
    # The upper wave turns away from the scalp where the hair is tied.
    # Span that space with a flattened underlayer and narrower ridges so
    # the part stays closed when seen at a grazing angle from the side.
    for d,r,h,tone in ((0.,2.28,-.54,.74),(-1.34,1.13,-.31,.97),
                       (-.41,.91,.05,1.27),(.55,.74,.17,1.09),
                       (1.39,.63,.08,1.4),(-.12,.11,.36,1.84)):
        _lock([(-2.21,.41+.32*d,84.49,.39*r),
               (.67,.62+.71*d,83.81+.43*h,.86*r),
               (3.79,.54+d,83.94+h,r),
               (5.86,-.12+1.06*d,83.44+h,1.04*r),
               (7.63,-1.19+1.13*d,81.94+h,.84*r),
               (8.89,-2.76+d,80.29+.61*h,.66*r),
               (9.21,-3.66+.51*d,78.43,.12*r)],
              light=tone,depth=.47,turn=-.16,steps=3,n=8)


def _tendrils(s):
    # Two thin windblown wedges skim the cheeks and then curl away from
    # the jaw. A break between the short and long tips exposes the ear.
    for j,(d,r,l) in enumerate(((-.71,.04,.43),(-.54,.16,.57),(-.34,.27,.8),
                               (-.13,.32,1.),(.08,.17,.86),(.29,.041,.55),
                               (.54,.1,.63),(.74,.04,.71))):
        a=cos(2.73*j+.97*s)
        q=sin(3.72*j-.21*s)
        reach=6.81*l-.86*s
        _lock([(7.03+d,s*6.31,78.14,.23*r),
               (7.79+.85*d,s*(6.58-.37*d),75.61,r),
               (7.44+.96*d,s*(7.11-.28*d+.1*q),73.79,1.27*r),
               (6.79+1.05*d,s*(7.56-.38*d+.15*q),71.27,1.16*r),
               (6.54+.83*d,s*(7.47-.41*d+.22*a),69.27,.97*r),
               (6.93+.79*d,s*(6.94-.2*d+.26*a),67.38,.88*r),
               (7.32+.92*d,s*(6.38+.36*a),66.68-.47*reach,.63*r),
               (7.06+1.07*d,s*(6.36+.47*q),66.31-.77*reach,.38*r),
               (6.41+1.31*d,s*(6.93+.64*q),66.06-reach,.013)],
              (1,0,0),1.46+.57*q,.43,.68*s,3,6)


def hairstyle():
    front=len(geo.faces)
    base=len(geo.verts)
    _roots()
    # Ease the underlying widow's peak out from the skin. Lower the
    # banks to either side of the part to avoid an abrupt straight edge.
    for k in range(base,base+156*22):
        x,y,z=geo.verts[k]
        bank=_ease((x-4.12)/3.4)*_ease((80.25-z)/3.32)
        part=exp(-((y-2.06)/1.28)**2)
        # Attenuate the tiny scalp grooves as they reach exposed skin.
        # The edge curves away from the shorter bank to meet the wisps.
        line=75.31-.079*(y-1.84)**2-.24*exp(-((y-1.11)/.71)**2)
        dz=bank*(.42*part-1.08-.072*sin(2.71*y))
        smooth=bank*_ease((77.42-z)/1.31)*_ease((4.6-abs(y-1.83))/1.2)
        geo.verts[k]=(x-.23*bank*part,y,z+dz+.66*smooth*(line-z-dz))
    for s in (-1,1):
        _sides(s,base)
        _temple(s)
    # Gather the sides close behind the ear. Keep the knot and nape in
    # the same position with respect to the pin and original head joint.
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        tuck=_ease((abs(y)-6.8)/1.63)*_ease((z-69.)/4.)*_ease((83.6-z)/3.8)
        gather=_ease((x-2.)/2.)*_ease((74.6-z)/4.)
        geo.verts[k]=(x-.37*gather,y*(1.-.032*tuck)+.17*gather*sin(.63*z),z+.45*gather)
    _top()
    _part()
    for s in (-1,1):
        _tendrils(s)
    # Let the top strands slip under the circlet. Preserve the height
    # of the ridge where it first emerges in front of the central leaf.
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        root=_ease((x+2.)/2.5)*_ease((6.-x)/3.1)*_ease((z-82.)/2.8)
        geo.verts[k]=(x,y,z-1.11*root)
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
