"""Shen Ting · Mingche. Head bind space, facing +X, units in centimetres."""
from math import sin, cos, pi, exp
import pilgrim_shapes as geo
from jade_hair import _lock
from lan_hair import _ease
from huaijin_hair import _silk
from jiyue_hair import _roots, _sides
from qingheng_hair import _top, _binding
from zhaolin_hair import _temples, _sweep
from yanqing_hair import _fringe, _returns


def _underpart():
    # Fold the two leading edges over a thinner, darker underlayer. Open
    # narrow splits at the ends only, outside the moving brow peaks.
    left=((9.14,2.12,79.92,.21),(10.04,1.82,77.28,.55),
          (10.11,.78,76.,.75),(10.08,-.59,75.25,.64),
          (9.97,-1.89,74.49,.69),(9.76,-3.32,73.89,.76),
          (9.32,-4.63,73.41,.61),(8.51,-5.74,72.91,.42),
          (7.41,-6.62,72.03,.189),(6.58,-7.19,70.59,.016))
    right=((8.66,3.53,80.19,.15),(9.22,3.06,77.55,.41),
           (9.26,3.31,76.24,.5),(8.86,4.06,75.17,.54),
           (8.27,4.96,74.39,.51),(7.69,5.86,73.72,.36),
           (6.91,6.63,72.68,.24),(5.93,7.16,71.22,.013))
    for s,path in ((-1,left),(1,right)):
        for j,(offset,lift,r,tone) in enumerate((
                (.03,-.23,1.09,.89),(.48,.06,.63,1.41),
                (-.56,.14,.42,1.06),(-.21,.33,.19,1.92),
                (-.92,.18,.121,1.62))):
            line=[]
            for k,(x,y,z,w) in enumerate(path):
                t=k/(len(path)-1)
                f=sin(pi*t)
                h=offset*w+.091*f*sin(6.*t+j*2.81)+t**4*.46*offset
                line.append((x+lift*f+.12*cos(t*4.5+1.52*j),
                             y+s*(h*.39+.24*t**3*cos(j*2.3)),z+h,max(.013,r*w)))
            _lock(line,(0,1,0),tone,.46,-s*.31,3,8 if j<2 else 5)


def _temple(s):
    # Curve the tips towards the hollow of the cheek. The bases overlap
    # the sweep above the ear but the tips separate at unequal heights.
    for j,(d,w,end) in enumerate(((-.47,.112,1.58),(-.18,.29,-.34),
                                 (.18,.175,.59),(.44,.049,2.14))):
        n=cos(2.38*j+.53*s)
        _lock([(6.72+d,6.91*s,76.19,.42*w),
               (6.16+d,7.62*s,74.04,w),
               (5.44+d,s*(7.96-.27*d),72.24,1.27*w),
               (5.17+d,s*(7.93-.31*d),70.73,1.21*w),
               (5.52+1.21*d,s*(7.79-.26*d),69.04,.94*w),
               (6.08+1.46*d,s*(7.43-.23*d),67.65+.21*n,.84*w),
               (6.33+1.52*d,s*(7.11-.19*d),66.16+.33*end,.6*w),
               (6.11+1.68*d,s*(7.08+.34*n),64.57+.61*end+.45*s,.39*w),
               (5.35+1.44*d,s*(7.14+.59*n),62.96+end+.72*s,.013)],
              (1,0,0),1.36+.31*n,.54,.53*s,3,6)
    for j,(t,r) in enumerate(((0.,.32),(.19,.115),(.47,.23),(.68,.061))):
        _lock([(-4.07,s*2.65,84.92,.4*r),
               (-5.91+t*.67,s*(4.86+.91*t),82.72+.62*t,r),
               (-6.91+1.21*t,s*(6.14+1.19*t),79.41+.88*t,1.32*r),
               (-6.29+1.71*t,s*(7.18+.97*t),76.61+.97*t,1.24*r),
               (-4.83+2.22*t,s*(7.92+.44*t),74.38+1.23*t,.83*r),
               (-2.81+2.27*t,s*(8.06+.34*t),73.16+1.32*t,.41*r),
               (-1.27+1.93*t,s*7.97,72.71+1.13*t,.016)],
              (1,0,0),1.38+.61*sin(2.72*j+.36*s),.43,.48*s,3,6)


def _windward():
    # A lifted wave folds down on the long side of the part. A few
    # splinters slip across the fold before turning away from the temple.
    path=((1.52,2.31,83.96,.29),(5.11,2.41,84.34,.62),
          (9.11,2.36,82.98,.81),(11.19,1.17,80.53,.92),
          (11.94,-.79,78.58,.87),(11.79,-3.06,77.29,.79),
          (10.41,-5.67,76.32,.69),(9.19,-7.23,74.87,.52),
          (8.04,-8.21,72.55,.33),(7.69,-8.47,70.51,.24),
          (8.01,-8.82,68.44,.09),(8.39,-9.59,67.24,.013))
    for j,(d,r,raise_,tone) in enumerate((
            (-.66,.38,-.31,.92),(-.43,.18,.07,1.73),(.02,.84,-.18,.92),
            (.12,.19,.21,1.81),(.59,.096,.23,2.),(.81,.42,-.13,1.29),
            (1.22,.078,-.16,1.81))):
        track=[]
        for i,(x,y,z,w) in enumerate(path):
            f=i/(len(path)-1)
            bow=sin(pi*f)
            end=f**3
            ph=j*2.64+5.6*f
            offset=w*(d+.23*bow*cos(ph))+.36*end*d
            track.append((x+raise_*bow+.19*sin(ph)+end*.71*cos(1.37*j),
                         y+.81*offset+.61*end*sin(ph),
                         z-.91*offset*f+.33*bow*cos(ph*.71)+1.53*end*sin(1.93*j),
                         max(.013,r*w)))
        _lock(track,(0,1,0),tone,.44,.47,3,7 if j==2 else 5)
    # Short bank: a thinner loop is lifted from above the temple.
    for j,(d,r) in enumerate(((-.62,.093),(-.32,.32),(.15,.18),(.71,.057))):
        _lock([(6.41+.27*d,3.91,81.98,.12+r*.6),(9.31,4.29+.67*d,80.83+.64*d,1.23*r),
               (10.41,4.24+d,78.61+.39*d,1.47*r),
               (10.03,5.24+.73*d,76.46+.53*d,1.26*r),
               (8.84,7.12+.49*d,75.31+.51*d,r),
               (6.96,8.21+.43*d,73.89+.65*d,.67*r),
               (5.38+d,8.52+.33*d,72.32+.56*d,.38*r),
               (4.26+1.31*d,8.32+.42*d,71.34+.93*d,.013)],
              (0,1,0),1.39+.51*cos(2.41*j),.47,-.53,3,5)


def _wisp(s):
    # Two uneven side burns. A longer S on the lee side lifts off the
    # cheek and opens out under the ear. Keep the cheekbones legible.
    for j,(d,w) in enumerate(((-.72,.075),(-.51,.27),(-.18,.12),(.11,.34),
                              (.37,.069),(.62,.19),(.88,.042))):
        a=cos(2.83*j+.81*s)
        b=sin(3.46*j+.97*s)
        length=2.59*a+.84*s
        _lock([(6.31+d,s*7.41,76.62,.31*w),
               (6.74+1.13*d,s*(8.17-.32*d),73.77,1.24*w),
               (6.59+d,s*(8.47+.28*a),71.83,1.16*w),
               (7.26+.82*d,s*(8.19+.34*b),69.17,w),
               (8.14+.68*d,s*(7.64+.39*a),67.14+.19*length,.88*w),
               (8.24+.79*d,s*(7.19+.61*b),64.89+.31*length,.71*w),
               (7.56+d,s*(7.36+.84*b),62.51+.48*length,.54*w),
               (5.87+1.13*d,s*(7.87+.91*a),60.86+.76*length,.24*w),
               (4.18+1.23*d,s*(8.72+1.24*b),59.61+length,.013)],
              (1,0,0),1.32+.46*b,.41,.63*s,3,5)
    # The fine tips brush the back of the exposed ear.
    for j,(d,r) in enumerate(((-.62,.093),(-.36,.26),(.09,.052),(.53,.19),(.91,.079))):
        a=cos(2.17*j+.72*s)
        _lock([(-3.47+d,7.16*s,77.41,.21*r),
               (-3.06+d,8.13*s,75.26,1.23*r),
               (-2.98+1.11*d,s*(8.26+.19*d),73.31,1.32*r),
               (-3.61+.91*d,s*(8.03+.2*a),70.84,r),
               (-4.21+.72*d,s*(7.73+.31*a),68.73+.59*a,.72*r),
               (-4.03+d,s*(7.02+.37*a),66.61+.74*a,.56*r),
               (-3.44+1.29*d,s*(6.78+.44*a),64.26+1.38*a,.013)],
              (1,0,0),1.4+.51*a,.44,.56*s,3,5)


def _nape():
    # One fine lock, caught between the bound tail and the raised collar.
    for j,(d,r) in enumerate(((-.46,.073),(-.23,.28),(.05,.11),(.33,.19),(.61,.059))):
        a=cos(2.52*j)
        _lock([(-6.26,6.33+d,73.54,.63*r),
               (-6.61,6.48+d,70.17,r),
               (-7.11,6.29+.86*d,66.64,1.38*r),
               (-7.77,5.94+d,64.33,1.12*r),
               (-8.92+d,6.11+.72*d,62.09+.53*a,.94*r),
               (-9.33+1.31*d,6.82+.84*d,59.81+.81*a,.63*r),
               (-8.79+1.21*d,7.16+1.17*d,57.72+1.21*a,.36*r),
               (-7.62+.99*d,7.87+1.36*d,56.36+1.72*a,.013)],
              (0,1,0),1.55+.45*a,.41,.18,3,5)


def _bound_hair():
    # Keep the fitted hairline as the skin contact. The crown now closes
    # over the skull in overlapping waves all the way back to the nape.
    base=len(geo.verts)
    first=len(geo.faces)
    _roots()
    for s in (-1,1):
        _sides(s,base)
        _temples(s)
    _top()
    _sweep()
    _binding()
    _fringe()
    for s in (-1,1):
        _returns(s)
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        if k-base<156*22:
            j=(k-base)//156
            fit=_ease((j-1.)/3.)*_ease((17.-j)/4.)
            belt=fit*_ease((z-70.8)/2.7)*_ease((81.2-z)/2.54)
            temple=belt*_ease((abs(y)-4.12)/2.41)*_ease((x+5.7)/3.8)
            y+=.071*y*temple
            x+=.043*x*temple+.176*belt*_ease((x-5.5)/2.)
        front=_ease((x-3.6)/5.7)*_ease((z-72.)/4.)*_ease((86.-z)/2.)
        cap=_ease((x+2.)/6.)*_ease((z-79.)/4.)
        wave=sin(.48*z-1.28*y)
        geo.verts[k]=(x-.32*front+.18*front*wave,y+.52*front,
                      z-.46*cap+.23*front*wave)
    # Close the opening in the hair foundation under the roots of the part.
    geo.ell((-2.87,.25,82.19),(5.79,5.37,2.58),'151C26','Lacquer',26,11)
    for i in range(first,len(geo.faces)):
        c,m=geo.paints[i]
        geo.paints[i]=(_silk(geo.colour(c) if isinstance(c,str) else c,False),m)


def _stream():
    # Small cloth tie at the base of the skull. Overlapping locks sweep
    # behind the ears and change direction under the binding. No hairpin.
    for s in (-1,1):
        for j,(d,w) in enumerate(((.03,.87),(.16,1.18),(.34,.96),(.48,1.21),
                                  (.63,.91),(.79,1.07),(.93,.86),(1.,.51),
                                  (.22,.15),(.57,.21),(.88,.092))):
            a=cos(j*2.84+.41*s)
            q=sin(3.29*j+.77*s)
            _lock([(6.28-1.52*d,2.01+s*(.4+2.62*d),82.64-.49*d,.33*w),
                   (2.76-1.41*d,1.53+s*(.49+3.35*d),84.48-1.13*d*d+.23*a,.87*w),
                   (-1.37-.86*d,.69+s*(.29+4.48*d),85.08-1.77*d*d+.53*a,1.27*w),
                   (-5.19+1.36*d,s*(.37+5.81*d),84.27-2.07*d*d+.53*a,1.17*w),
                   (-9.29+3.76*d*d,s*(.51+7.26*d),81.18-1.68*d+.64*a,1.29*w),
                   (-11.06+4.39*d*d,s*(.51+7.18*d),76.54-.67*d+.61*q,1.38*w),
                   (-11.97+3.51*d*d,s*(.51+6.92*d),72.17+.59*q,1.25*w),
                   (-12.61+2.12*d*d,s*(.31+5.57*d),68.08+.31*a,1.19*w),
                   (-13.64+.51*d,s*(.16+3.48*d),64.26+.18*q,.86*w),
                   (-14.79+.64*d,s*(.05+2.11*d),62.28,.19*w)],
                  light=1.12+.38*a,depth=.54,turn=.45*s,steps=3,n=7)
    for j in range(32):
        a=2*pi*j/32
        u,v=cos(a),sin(a)
        w=(.91+.39*sin(3.14*j+.81)+.31*cos(2.27*j)) if j%3 else .16
        f=cos(2.33*j)
        q=sin(3.63*j)
        _lock([(-12.98+1.39*u,2.08*v,65.31,.47*w),
               (-14.47+1.48*u,2.22*v,62.82,.84*w),
               (-16.71+1.91*u,2.88*v+.47,60.11,w),
               (-19.23+2.86*u,4.06*v+1.26,56.23,1.17*w),
               (-21.11+3.16*u+.33*q,5.46*v+1.46,51.64+.71*q,1.21*w),
               (-22.77+3.33*u+.71*q,6.32*v+.63,45.39+.84*q,1.14*w),
               (-24.81+3.18*u+1.17*q,6.91*v+1.16,38.43+1.59*f,.97*w),
               (-25.44+3.48*u+1.48*q,6.17*v+3.34,32.56+2.81*f,.84*w),
               (-24.48+3.16*u+1.69*q,5.43*v+5.56,27.91+4.14*f,.52*w),
               (-22.92+2.88*u+1.74*q,5.72*v+6.48,24.86+5.09*f,.25*w),
               (-22.51+2.39*u+2.09*q,6.41*v+6.16,21.48+6.12*f,.014)],
              light=1.29+.48*q,depth=.57,turn=.74*u,steps=3,n=6)


def _wrap():
    # Narrow indigo binding. Half the lower edge disappears under the hair.
    from math import tau
    rings=[]
    for step in range(8):
        t=step/7
        ring=[]
        for i in range(28):
            a=tau*i/28
            r=1.+.031*sin(2.6*step)+.014*cos(9*a)
            ring.append((-15.03+1.23*t+2.61*r*cos(a),3.26*r*sin(a),
                         61.86+1.81*t-.96*cos(a)+.19*sin(a)))
        rings.append(ring)
    geo.solid(rings,geo.colour('243644'),'Lacquer',False)


def _breakaway():
    # Fill the exposed strip behind the crossing wave, splitting the edge
    # into two fine asymmetrical arcs which turn before the brow ridges.
    for d,r,tone in ((-.44,.54,.76),(.17,.79,.85),(.74,.39,1.15)):
        _lock([(8.76,3.31+d,80.46,.54*r),
               (9.96,2.27+d,78.22,r),
               (10.23,.64+d,76.39+.43*d,1.23*r),
               (10.06,-1.12+d,75.42+.59*d,1.21*r),
               (9.66,-3.23+d,74.69+.67*d,1.23*r),
               (8.76,-5.36+.78*d,73.85+.53*d,.87*r),
               (7.38,-6.65+.43*d,72.76+.46*d,.19*r)],
              (0,1,0),tone,.69,.52,3,7)
    for d,r,tone in ((-.18,.108,1.47),(.01,.196,1.03),(.22,.056,1.84)):
        _lock([(9.33,2.56+d,79.14,.61*r),
               (10.49,2.11+d,77.34,1.33*r),
               (10.98,1.67+d,75.81,1.28*r),
               (11.08,1.16+d,74.59,r),
               (10.92,.28+d,73.41+.56*d,.84*r),
               (10.49,-.78+d,72.69+1.39*d,.51*r),
               (10.11,-1.41+2.13*d,71.74+1.94*d,.013)],
              (0,1,0),tone,.56,.37,3,6)
    for d,r in ((-.08,.114),(.121,.041)):
        _lock([(9.14,3.62+d,78.51,.39*r),
               (10.19,3.25+d,76.61,1.18*r),
               (10.46,3.22+d,74.92,r),
               (10.21,3.61+d,73.54+.7*d,.63*r),
               (9.84,4.18+d,72.29+2.23*d,.013)],
              (0,1,0),1.42,.54,-.59,3,5)


def hairstyle():
    start=len(geo.verts)
    _bound_hair()
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        # Draw the lowest stray hairs towards the arc to leave the outer
        # brow tail clean. Taper behind the jaw without widening the cap.
        low=_ease((74.39-z)/1.7)*_ease((z-71.31)/1.05)*_ease((x-8.)/1.1)
        side=_ease((abs(y)-5.9)/1.12)*_ease((x-3.44)/1.2)*_ease((70.-z)/4.5)
        curve=.17*sin(.71*(z-60.)+.37*y)
        geo.verts[i]=(x+side*curve,y*(1.-.039*side),z+.36*low+.23*side)
    first=len(geo.faces)
    _underpart()
    for s in (-1,1):
        _temple(s)
    _windward()
    _breakaway()
    # Tuck the far temple into the plane beside the cheekbone. The
    # shortest tips turn back from the cheek rather than hanging straight.
    _wisp(-1)
    _wisp(1)
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        tuck=_ease((y-3.45)/3.74)*_ease((x-2.14)/2.34)*_ease((74.-z)/4.12)
        nose=_ease((x-3.)/3.)*_ease((abs(y)-5.92)/1.28)*_ease((69.-z)/5.)
        geo.verts[i]=(x+tuck*(.31+.55*sin(.61*z)),
                      y-tuck*(1.14+.29*cos(.69*z))-.034*nose*y,z+.19*tuck)
    nape=len(geo.verts)
    _nape()
    tail=len(geo.verts)
    tie=len(geo.faces)
    _stream()
    for i in range(first,len(geo.faces)):
        c,m=geo.paints[i]
        geo.paints[i]=(_silk(c,i>=tie),m)
    _wrap()
    # Blend to the roots above the nape. Below the tie the loose hair
    # follows the back of the mantle opposite the two scarf streamers.
    for i in range(nape,len(geo.verts)):
        x,y,z=geo.verts[i]
        if i<tail:
            # Lift only the two tips that touch the folded collar in a dodge.
            extra=(0.,.99,0.,0.,.22)[(i-nape)//110]
            geo.verts[i]=(x,y,z+4.41*_ease((66.-z)/11.)+extra*_ease((65.-z)/8.))
        else:
            amp=_ease((-x-7.)/4.)
            dx=(3.24*_ease((69.-z)/7.)+1.12*_ease((61.-z)/5.8))
            dx*=.49+.51*_ease((z-24.)/16.)
            geo.verts[i]=(x-amp*dx,y+2.38*amp*_ease((66.-z)/17.),z)
