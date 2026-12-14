"""Shen Ting, bound hair and side part. Centimetres before head scaling."""
from math import atan2, cos, exp, pi, sin, tau
from mathutils import Vector as V

import pilgrim_shapes as geo
from pilgrim_shapes import colour, value, smooth, ell, solid, tube
from shenting_hair import gold, jade, pearl, brass, _curve
from jade_hair import _lock
from lan_hair import _temples, _crest, _plume, _ease, _feather
from yun_hair import _roots


def _mantle():
    # The roots seal the skull. Dress the nape towards the tie, letting
    # broad sections overlap in a diagonal rather than meridional ribs.
    base=len(geo.verts)
    _roots()
    n=156
    assert len(geo.verts)-base==22*n
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        a=atan2(y,x+1.)
        back=_ease((-x-1.)/5.)*_ease((71.-z)/5.)
        side=_ease((7.-x)/6.)*_ease((z-63.)/7.)*_ease((84.-z)/4.)
        wave=sin(4.4*a+.29*z)+.47*cos(7.8*a+.58*z)
        body=side*(.1+.145*wave)
        front=_ease((x-6.)/2.7)*_ease((77.8-z)/2.)
        geo.verts[k]=(x-.79*back+body*cos(a),y*(1.+.053*back)+body*sin(a),
                      z+.27*side*wave+front*(.13+.18*sin(4.33*y)))

    def scalp(a,h):
        k=a*n/tau
        j=int(k//1)
        return V(geo.verts[base+h*n+(j%n)]).lerp(V(geo.verts[base+h*n+((j+1)%n)]),k-j)
    for s in (-1,1):
        for j,(a,w) in enumerate(((1.03,.36),(1.11,.07),(1.24,.69),(1.48,.17),
                                   (1.54,.06),(1.68,.25),(1.97,.48),(2.04,.08),
                                   (2.16,.71),(2.29,.13),(2.51,.21),(2.67,.33),
                                   (2.8,.12),(2.86,.69),(3.09,.055))):
            phase=3.64*j+.76*s
            spread=.51+.13*cos(phase)
            path=[]
            for h in (20,17,15,12,9,7,5,4,3):
                t=(h-3)/17
                az=s*(a+spread*sin(t*pi*.87)*(1.-.37*(a-1.))+t*.25+.039*sin(phase+4.*t))
                p=scalp(az,h)
                outward=(scalp(az+.022,h)-scalp(az-.022,h)).cross(scalp(az,h+1)-scalp(az,h-1)).normalized()
                rise=(.063+.072*sin(phase))*sin(pi*t)+.023-.17*t**9
                p+=outward*rise
                path.append((*p,.016+w*sin(pi*t)**.74*(1.+.17*cos(phase-5*t))))
            _lock(path,(1,0,0) if a<2 else (0,1,0),
                  1.21+.56*sin(phase),.21,.45*s,2,6)


# Inside and outside rails of each continuous black wave. The longer
# wave crosses the brow high, then leaves room for the lifted eyebrow.
_INNER=(
    (-2.37,1.56,84.57),(2.55,1.96,84.78),(6.81,2.12,83.75),
    (9.18,2.29,81.83),(10.36,2.41,79.63),(10.57,2.43,77.86),
    (10.42,2.13,76.55),(9.96,1.33,75.58),(9.46,.44,75.01))
_OUTER=(
    (-4.63,2.7,84.71),(-1.29,4.96,83.75),(1.53,6.34,82.01),
    (3.13,7.49,79.75),(3.72,7.67,77.36),(3.37,7.98,75.84),
    (2.52,8.16,74.55),(1.61,8.15,73.38),(.58,7.82,72.08))
_WIDE=((.13,.20),(.21,.08),(.43,.31),(.45,.53),(.57,.61),
       (.76,.31),(1.13,-.08),(1.66,-.21),(2.33,-.29))


def _guide(s,u,lift=0.):
    path=[]
    f=sin(pi*u)
    for k,(inner,outer) in enumerate(zip(_INNER,_OUTER)):
        t=k/8.
        adv,h=_WIDE[k]
        x,y,z=inner
        if s>0:
            # The shorter wave folds away, leaving an off-centre part.
            y+=.03+(t**6)*3.37
            z+=.25*t**4
            x-=.74*t**4
        else:
            y-=adv
            z+=h
        turn=t*1.47
        height=(.27+.82*f)*sin(pi*.95*t)+lift
        # Shoulder of the wave rolls towards the temples near the end.
        q=V((x,y,z)).lerp(V((outer[0],outer[1]*s,outer[2])),u)
        q.x+=sin(turn)*height+f*(1.52+.74*t)
        q.y+=s*f*(.69+.71*t)+lift*u*s*.74
        q.z+=cos(turn)*height+f*.23
        path.append(q)
    return path


def _forelock(s):
    # A single convex hull carries the full lock. Narrow channels run
    # across its exposed surface. The section narrows gently at the part.
    cols=[]
    n=64
    for j in range(n):
        a=tau*j/n
        u=.5-.5*cos(a)
        fine=.028*cos(77*u+.6*s)+.043*sin(34*u+.54)+.057*sin(18*u)
        cols.append(list(_curve(_guide(s,u,.43*sin(a)-.37+fine),3)))
    rows=list(zip(*cols))
    # Make the winding independent of the side of the part.
    def dye(i):
        a=tau*((i%n)+.5)/n
        u=.5-.5*cos(a)
        v=(i//n)/24.
        sheen=exp(-((v-.43-.13*sin(4.2*u+s))/.23)**2)
        return value(colour('212B38'),(.81+.2*sheen+.11*cos(34*u)+.08*sin(77*u))*(.9+.16*sin(a)))
    if s>0:
        rows=[r[:1]+r[:0:-1] for r in rows]
        def pigment(i):
            return dye((i//n)*n+n-1-i%n)
    else:
        pigment=dye
    solid(rows,pigment,'Lacquer')
    # Tapered secondary locks. Hair tips split naturally away from the
    # continuous volume. Only the strands next to each other share a bend.
    tips=((.009,.072,1.52),(.036,.21,1.86),(.087,.34,2.21),(.125,.079,2.68),
          (.216,.171,1.41),(.237,.044,2.15),(.294,.31,1.96),(.391,.073,1.72),
          (.485,.198,2.88),(.517,.074,3.26),(.622,.41,2.55),(.69,.061,1.83),
          (.751,.102,1.92),(.829,.18,2.24),(.86,.051,2.57),(.944,.11,1.35))
    for j,(u,w,length) in enumerate(tips):
        phase=4.13*j+.71*s
        lift=.082*sin(phase)+.051
        p=_guide(s,u,lift)
        path=[(*pt,w*(.23+.99*sin(.27*k))) for k,pt in enumerate(p)]
        # Pull the lower tips in towards the skin, and gently turn the
        # outermost ones downwards to meet the hollow at the temples.
        dx=.46+u*.72
        dy=(1.-u)*(.82 if s>0 else 1.53)
        last=p[-1]
        z=length*(.81 if s>0 else 1.)
        path+=[(*(last+V((-.37*dx,.63*dy*s,-.44*z))),.47*w),
               (*(last+V((-dx,.99*s*dy+.25*sin(phase),-z))),.015)]
        _lock(path,(0,1,0),1.53+.53*cos(phase),.39,-s*.42,3,6)


def _strays(s):
    # Isolated curves over each lobe with a varied gap to the core.
    for i,(t,r) in enumerate(((.11,.052),(.168,.094),(.23,.035),(.49,.057),(.75,.039))):
        p=_guide(s,t,.09+.24*sin(3.1*i+s)**2)
        path=[]
        for j,q in enumerate(p):
            v=j/8
            q.x+=.22*sin(pi*v*1.35)
            q.y+=.54*s*sin(1.38*pi*v+i)
            q.z+=.74*sin(pi*v)+.23*cos(i)*sin(pi*v*3.)
            path.append((*q,r*(.25+.86*sin(pi*.88*v))))
        q=p[-1]
        path.extend([(*(q+V((-.22,1.41*s,-1.05))),.7*r),
                     (*(q+V((-1.2,(2.15+.4*sin(i))*s,-2.28+.59*cos(i)))),.014)])
        _lock(path,(0,1,0),1.88+.44*cos(2.33*i),.47,s*.72,3,5)

    # Small side locks arc over the bare region between the forelock
    # and nape. Only their central sections sit proud of the scalp.
    for j,(u,r) in enumerate(((.03,.076),(.16,.19),(.28,.048),(.47,.136),(.74,.26),(.83,.06))):
        _lock([(-3.25,s*2.37,84.1,.45*r),
               (-2.47+2.78*u,s*(6.91-.15*u),81.73+.46*u,r),
               (-2.97+3.09*u,s*(8.18-.17*u),79.78+.27*u,r),
               (-2.98+3.34*u,s*(8.49-.13*u),77.54+.36*u,r),
               (-2.34+3.06*u,s*(8.68-.23*u),75.44+.09*u,.94*r),
               (-1.31+2.77*u,s*(8.49-.18*u),73.38-.17*u,.56*r),
               (.84+2.03*u,s*(7.92-.16*u),71.96+.33*cos(j+s),.014)],
              (1,0,0),1.53+.41*cos(j*2.7),.32,.48*s,3,5)

    # Fine hair at the nape lifts off the neck just above the collar.
    for j,r in enumerate((.045,.13,.071,.23,.038)):
        u=j/4
        _lock([(-5.31,s*3.06,83.89,.2*r),
               (-9.14+3.11*u,s*(3.26+3.17*u),80.67,.5*r),
               (-10.61+4.46*u,s*(4.04+3.15*u),75.58,r),
               (-10.63+5.18*u,s*(4.24+3.72*u),70.3,r),
               (-9.69+5.33*u,s*(4.05+4.16*u),65.94,.81*r),
               (-8.11+3.72*u,s*(3.58+4.31*u),62.83+.54*sin(j),.58*r),
               (-6.73+3.41*u,s*(3.55+4.98*u),59.15+.88*cos(j+s),.014)],
              (0,1,0),1.14+.72*u,.31,s*.32,3,5)


def _parting():
    # Fine staggered hair across the widow's peak. Keep the pointed ends
    # high enough for the outer eyebrow to rise independently.
    for i,(u,w) in enumerate(((.0,.044),(.15,.12),(.26,.28),(.38,.34),
                              (.45,.15),(.65,.27),(.74,.12),(.88,.078),(.97,.034))):
        _lock([(5.41,2.03,84.03,.51*w),
               (9.44,2.13-1.28*u,82.12+.91*u,.77*w),
               (10.73,2.38-1.13*u,79.58+.63*u,w),
               (10.93,2.23-1.24*u,77.64+.12*u,w),
               (10.74,1.64-1.71*u,76.06+.67*u,w),
               (10.12,.35-2.19*u,74.93+.59*u,.81*w),
               (9.67,-1.34-1.96*u,74.03+.34*u,.55*w),
               (9.24,-2.57-1.52*u,73.32+.08*u,.32*w),
               (8.83,-3.41-1.61*u,72.16+.59*cos(i*1.91)+.46*u,.015)],
              light=1.3+.56*cos(i*2.3),turn=-.49,depth=.31,n=6,steps=3)


def _fall():
    # A short loose crescent breaks the heavier wave on the left. A few
    # narrow tips peel off the curl above the end of the eyebrow.
    for i,(d,w) in enumerate(((-.42,.031),(-.24,.073),(-.122,.142),
                               (.132,.118),(.35,.044),(.527,.023))):
        _lock([(8.36,.96+d,81.74,w*.28),
               (10.63,1.42+d,79.35,w*.91),
               (11.14,.89+d,77.42,w),
               (10.94,-.174+1.06*d,75.86+.47*d,w*1.23),
               (10.37,-1.52+1.25*d,74.74+.43*d,w*1.18),
               (9.73,-2.882+1.31*d,73.72+.39*d,w*.82),
               (9.265,-3.68+1.36*d,72.99+.67*d,w*.611),
               (8.81,-4.115+1.22*d,72.246+.44*d,w*.271),
               (8.52,-4.274+1.28*d,71.564+.476*sin(1.734*i),.005)],
              light=1.32+.51*cos(1.73*i),depth=.35,turn=-.41,n=5,steps=3)


def _pin():
    _crest()
    # The two ends of the horizontal hairpin carry short paired pendants,
    # a gently curved gold wire in a small jade disc. The drops finish
    # above the temple, leaving the ear and eye in silhouette.
    for s in (-1,1):
        x,y=-4.21,10.38*s
        curve=[(x+.37*cos(t*tau),y,87.84+.51*sin(t*tau)) for t in (k/14 for k in range(14))]
        tube(curve,.065,gold,'Bronze',5,True)
        ell((x,y,87.17),(.178,.17,.24),brass,'Bronze',8,4)
        ell((x,y,86.64),(.32,.32,.49),jade,'Lacquer',9,5)
        ell((x+.22,y+.16*s,86.81),(.087,.096,.104),pearl,'Lacquer',7,4)
        ell((x,y,86.11),(.142,.143,.137),gold,'Bronze',8,4)
        smooth([(x-.04,y,86.11),(x-.27,y-.04*s,85.32),(x-.67,y-.3*s,84.66)],
               [.051,.067,.017],gold,'Bronze',5,3)


def _tail():
    start=len(geo.verts)
    _plume()
    # Keep the knot anchored. Thin the top bend before it fans out.
    for k in range(start,len(geo.verts)):
        x,y,z=geo.verts[k]
        t=_ease((91.-z)/56.)
        middle=sin(t*pi)
        wave=sin(2.33*pi*t+.43)
        bend=exp(-((z-77.)/10.)**2)
        geo.verts[k]=(x-.88*bend-.76*middle*wave,
                      y-(y-3.65)*.14*bend+1.35*middle*wave,z+.63*middle)
    # Separate wisps lift on the outside of the bend then return to
    # different parts of the tail. The wisps catch a much narrower light.
    for s in (-1,1):
        for j,(r,d) in enumerate(((.038,-.53),(.094,-.26),(.24,.22),(.056,.96),(.087,1.39),(.043,1.14))):
            f=sin(1.68*j+.47*s)
            _lock([(-7.24,1.13*s,93.23,.33*r),
                   (-11.11,1.17+s*(2.25+d*.42),95.41+.58*f,.62*r),
                   (-17.17-.77*d,2.3+s*(3.14+d),90.01+f,r),
                   (-20.47-.81*d,4.02+s*(4.39+d),80.74+f,r),
                   (-21.58+.74*f,6.94+s*(5.23+.9*d),70.34,r),
                   (-20.83+1.26*f,9.57+s*(5.86+1.42*d),63.73+.65*f,.91*r),
                   (-24.43-2.28*f,13.61+s*(6.58+1.55*d),57.73+.97*f,.82*r),
                   (-29.17-1.39*f,15.29+s*(6.93+1.36*d),50.33+.77*f,.67*r),
                   (-29.63-.49*f,14.76+s*(6.21+d),42.41+2.39*f,.48*r),
                   (-24.98+1.53*f,12.51+s*(5.07+d),36.16+2.63*f+s,.29*r),
                   (-21.33+3.22*f,10.96+s*(3.57+d),32.1+2.97*f+1.48*s,.014)],
                  light=1.86+.64*f,depth=.42,turn=.71*s,n=5,steps=3)


def _dye(tone,tail):
    base=colour('1D2530')
    def strand(x,y,z):
        if tail:
            roll=1.8*y+.33*z+.7*sin(x*.63)
            glow=exp(-((z-78.-1.24*cos(.93*y))/4.6)**2)
        else:
            a=atan2(y,x+1.5)
            roll=15.*a-.54*z+.67*sin(.5*z+4.33*a)
            glow=exp(-((z-79.-1.28*sin(3.44*a))/2.9)**2)
        gloss=.9+.092*sin(roll)+.074*cos(1.89*roll)+.21*glow
        mix=.10+.21*glow
        return value(tuple(p*(1.-mix)+q*mix for p,q in zip(tone,base)),gloss)
    return strand


def hairstyle():
    start=len(geo.faces)
    _mantle()
    for side in (-1,1):
        _forelock(side)
        _strays(side)
    _feather()
    _parting()
    _fall()
    first=len(geo.verts)
    _temples()
    for k in range(first,len(geo.verts)):
        x,y,z=geo.verts[k]
        roll=_ease((z-70.)/2.14)*_ease((4.8-x)/2.11)*_ease((x+7.7)/3.61)
        geo.verts[k]=(x,y*(1.-roll*.091),z)
    middle=len(geo.faces)
    _pin()
    tail=len(geo.faces)
    _tail()
    for i in range(start,len(geo.faces)):
        if middle<=i<tail:
            continue
        tone,slot=geo.paints[i]
        geo.paints[i]=(_dye(tone,i>=tail),slot)
