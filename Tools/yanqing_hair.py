"""Shen Ting · Yanqing. Head bind pose before proportions(), centimetres."""
from math import cos, exp, pi, sin, tanh

import pilgrim_shapes as geo
from huaijin_hair import _silk
from jade_hair import _lock
from lan_hair import _ease
from shenting_hair import gold, jade, pearl
from zhaolin_hair import hairstyle as _bound_hair


def _fringe():
    # A high arcing lock and a smaller return. Each has a shaded core,
    # one folded edge and a thin strand that peels off at a different point.
    # The leading edge crosses the diagonal ridges above the outer brow.
    for side,guide in (
        (-1,((5.11,1.44,84.12,.16),(8.16,1.71,83.09,.37),
             (10.17,1.77,81.18,.56),(11.22,1.13,78.94,.58),
             (11.36,-.28,77.14,.49),(10.92,-2.67,75.97,.44),
             (10.13,-4.69,75.13,.28),(9.11,-6.11,74.16,.17),
             (7.96,-6.92,72.62,.017))),
        (1,((5.08,3.23,83.52,.17),(7.83,3.69,81.92,.47),
            (9.37,3.79,79.71,.5),(9.94,3.19,77.91,.51),
            (9.9,3.27,76.2,.39),(9.59,4.18,75.01,.31),
            (8.79,5.43,74.12,.19),(7.61,6.77,72.73,.017)))):
        for j,(offset,weight,lift,tone) in enumerate((
                (0.,.96,-.23,.68),(-.47,.44,.19,1.67),
                (.31,.32,.43,1.15),(.83,.101,.24,2.24))):
            curve=[]
            for i,(x,y,z,w) in enumerate(guide):
                t=i/(len(guide)-1)
                peak=sin(pi*t)
                d=side*(offset*w+.056*peak*sin(6.23*t+2.38*j)+.31*offset*t**4)
                curve.append((x+lift*w+.17*peak-.17*d*side,
                              y+d,z+.23*peak-.71*d*side*t+.37*t**4*cos(2.7*j),
                              max(.013,w*weight)))
            _lock(curve,light=tone,depth=.46,turn=.48*side,steps=3,n=7 if not j else 5)


def _returns(s):
    # Lift the side strands away from the tie and turn them back into the
    # comb just above the ear. The lower pair follows the long sideburn.
    for d,r,tone in ((-.28,.059,2.),(.07,.27,.97),(.29,.112,1.74)):
        _lock([(-2.94,3.09*s,84.17,.23*r),
               (-1.12+d,5.73*s,83.38,.7*r),
               (.98+1.26*d,7.68*s,81.92,.94*r),
               (2.17+1.51*d,8.35*s,79.32,r),
               (2.05+1.28*d,8.54*s,76.87,.94*r),
               (1.07+1.16*d,8.59*s,74.79,.65*r),
               (-.67+d,8.19*s,73.43+.42*d,.013)],
              (1,0,0),tone,.42,.45*s,3,6)
    for d,r,h in ((-.24,.069,.35),(.13,.112,1.07)):
        _lock([(6.83+d,7.12*s,74.26,.38*r),
               (5.43+.84*d,7.91*s,72.08,.83*r),
               (4.97+.67*d,8.07*s,70.31,r),
               (5.14+.46*d,7.85*s,68.72,.91*r),
               (5.65+.76*d,7.61*s,67.48,.72*r),
               (5.96+d,7.52*s,66.13+.31*s,.45*r),
               (5.57+1.21*d,7.36*s,64.48+.85*s+h,.013)],
              (1,0,0),1.54+.37*s*d,.51,.19*s,3,5)


def _cabochon():
    # The central jade cabochon sits above its two raised gold shoulders.
    # Its long axis inclines with the tip of the leaf.
    for s in (-1,1):
        geo.smooth([(1.71,.078*s,86.56),(1.84,.48*s,87.03),
                    (1.75,.586*s,87.74),(1.45,.39*s,88.24),
                    (1.16,.056*s,88.77)],
                   [.042,.083,.078,.061,.029],gold,'Bronze',6,3)
    start=len(geo.verts)
    geo.ell((1.71,0.,87.59),(.33,.46,.75),jade,'Lacquer',12,7)
    geo.ell((1.96,-.11,87.93),(.063,.099,.139),pearl,'Lacquer',7,4)
    for k in range(start,len(geo.verts)):
        x,y,z=geo.verts[k]
        geo.verts[k]=(x-.316*(z-87.59),y,z)


def hairstyle():
    first=len(geo.verts)
    _bound_hair()
    # Carve a changing part into the upper mass. Pull the shorter bank
    # inward and lower the bulge in front of the pin in side view. Blend
    # to zero below the fringe and behind the head to retain the fitted
    # brow, neck and shoulder clearances.
    for k in range(first,len(geo.verts)):
        x,y,z=geo.verts[k]
        if x<-8 or z<57:
            continue
        front=_ease((x-2.)/6.)*_ease((z-72.)/4.)*_ease((86.-z)/2.)
        cap=_ease((x-.42)/4.83)*_ease((z-79.31)/4.)*_ease((86.-z)/1.24)
        u=y-2.53-.54*sin(.51*(z-75.))
        part=exp(-(u/.84)**2)
        short=_ease((y-1.3)/3.72)
        valley=sin(1.68*y-.46*z+.72*sin(.56*z))
        ear=_ease((x+8.)/2.27)*_ease((abs(y)-6.41)/1.42)*_ease((z-72.)/4.)*_ease((84.-z)/2.)
        # Ease past the ends of the shortest locks to avoid folding the
        # last ring back on itself where the tip crosses the jawline.
        cheek=_ease((z-57.)/4.6)*_ease((x-3.)/1.53)*_ease((abs(y)-6.)/1.04)*_ease((71.4-z)/4.2)
        curl=sin(.73*(z-63.27)+.11*y)
        edge=_ease((x-9.22)/1.07)*_ease((75.9-z)/1.92)*_ease((z-70.9)/1.5)
        if k-first<156*22:
            # The first 22 rings form the hair foundation. Fit these
            # to the convex temple without inflating the brushed locks.
            j=(k-first)//156
            fit=_ease((j-1.)/3.)*_ease((17.-j)/4.)
            belt=fit*_ease((z-70.8)/2.7)*_ease((81.2-z)/2.54)
            temple=belt*_ease((abs(y)-4.12)/2.41)*_ease((x+5.7)/3.8)
            y+=.072*y*temple
            x+=.039*x*temple+.214*belt*_ease((x-5.5)/2.)
        geo.verts[k]=(x-front*(.33+.41*part+.19*short+.115*valley)+.38*cheek*curl,
                      y+front*.39*tanh(1.97*u)-.029*ear*y+.044*cheek*y,
                      z-cap*(.62+.47*short+.17*valley)+.22*front*valley+
                      edge*(.42+.31*cos(.94*y))+.49*cheek)
    new_faces=len(geo.faces)
    _fringe()
    for side in (-1,1):
        _returns(side)
    for i in range(new_faces,len(geo.faces)):
        tint,slot=geo.paints[i]
        geo.paints[i]=(_silk(tint,False),slot)
    _cabochon()
