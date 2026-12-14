"""Shen Ting's cloud crest. Coordinates in centimetres before head scaling."""
from math import sin, cos, exp, pi, tau
import pilgrim_shapes as geo
from pilgrim_shapes import solid, value, smooth, ell
from shenting_hair import _curve, gold, brass, pearl
from jade_hair import _lock, _pin, _tail, ink


def _roots():
    # A low widow's peak sits just off centre. Bury the root ring inside
    # the skin and let the hair come out at an acute angle to the forehead.
    n=156
    profiles=[]
    for i in range(n):
        a=i*tau/n
        ca,sa=cos(a),sin(a)
        arc=abs((a+pi)%tau-pi)
        back=max(0.,-ca)**1.57
        z=77.04-1.44*exp(-((sa-.141)/.132)**2)-2.9*min(1.,arc)**2
        z-=3.64/(1.+exp(-11*(arc-.98)))+9.26/(1.+exp(-8*(arc-2.02)))
        z+=.121*sin(15*a)+.084*sin(26*a)+.062*cos(61*a)+.72*back
        def row(dx,rx,ry,h,t):
            k=sin(pi*t)
            angle=a+.31*sin(a-.08)*k+.12*k
            flute=(.044*sin(31*a+1.32*t)+.065*cos(14*a-t)+.076*cos(7*a+1.31*t))*k**.39
            return dx+(rx+flute)*cos(angle),(ry+flute)*sin(angle),h
        profiles.append(list(_curve([
            (.08+(8.64-3.61*back)*ca,(7.31-1.77*back)*sa,z-.27),
            row(.04,9.26-3.28*back,8.-1.46*back,z,.008),
            row(-.03,9.63-1.97*back,8.19-.71*back,z+.86+.47*(1-ca),.084),
            row(-.56,10.16,8.46,74.7+4.35*ca,.29),
            row(-1.23,9.81,8.21,79.3+2.39*ca,.53),
            row(-1.89,7.49,6.59,82.19+.88*ca,.74),
            row(-2.94,4.41,4.06,84.32,.92),
            row(-3.65,2.84,2.74,85.36,1.)],3)))
    def dye(i):
        a=tau*(i%n)/n
        t=(i//n)/21
        grain=.11*sin(31*a+t)+.16*cos(14*a-t)+.19*cos(7*a+1.3*t)
        return value(ink,(.86+grain)*(.52+.69*sin(pi*t)))
    solid(list(zip(*profiles)),dye,'Lacquer',False)


def _part():
    # Combed up off the brow, then back in an S towards the high tie.
    # The longer fan curls to the right and leaves the other temple open.
    for s in (-1,1):
        wide=s<0
        for j in range(5):
            t=j/4
            w=1.-.34*t
            _lock([(-2.36,1.+s*(.97+1.36*t),84.03,.39),
                   (2.97-2.07*t,1.42+s*(.79+3.07*t),84.55-.86*t,.93*w),
                   (7.68-3.74*t,1.74+s*(1.21+4.49*t),83.41-1.45*t,1.26*w),
                   (10.01-4.87*t,1.61+s*(1.62+4.86*t),81.64-1.88*t,1.43*w),
                   (10.81-5.74*t,1.36+s*(2.67+4.22*t),79.36-1.68*t,1.3*w),
                   (10.26-6.36*t,1.03+s*(3.91+3.41*t),77.92-1.74*t,1.13*w),
                   (8.56-5.95*t,.72+s*(5.83+2.42*t),76.4-2.17*t,.94*w),
                   (6.26-5.27*t,.49+s*(7.09+1.17*t),74.81-2.41*t,.71*w),
                   (4.51-4.17*t,.13+s*(7.48+.62*t),73.57-2.67*t,.13)],
                  light=1.08+.26*sin(j*2.69),depth=.39,turn=-.54*s,n=9)
        # Swept-back narrow comb marks run from above the ear up to the tie.
        for j in range(5):
            t=j/4
            _lock([(4.89-6.63*t,s*(6.48+1.15*t),72.74-2.99*t,.19),
                   (3.19-7.56*t,s*(7.71-.41*t),74.16-3.57*t,.71),
                   (1.29-7.84*t,s*(8.15-1.78*t),76.57-3.11*t,.94),
                   (-.88-6.32*t,s*(7.99-2.21*t),79.27-2.16*t,.86),
                   (-2.31-4.48*t,s*(6.53-1.94*t),81.95-1.29*t,.69),
                   (-3.29-2.34*t,s*(4.17-.68*t),84.16-.33*t,.43),
                   (-3.88-1.44*t,s*2.66,85.02,.15)],
                  (0,0,1),1.11+.24*cos(j*2.84),.32,-.43*s,3,8)

        # Split the raised forelock into a soft fan at its lower edge.
        for j,r in enumerate((.038,.137,.583,.744,.429,.247,.047)):
            t=j/6
            reach=(.347,1.57,1.12,.54,1.29,.183,1.87)[j] if wide else (.64,.13,-.72,.69,-.24,.91,.31)[j]
            _lock([(2.11,1.35+s*.63,84.03,.36*r),
                   (8.11,1.54+s*(.23+1.92*t),82.91+.63*t,.91*r),
                   (10.98,1.5+s*(.11+2.13*t),80.15+.67*t,r),
                   (11.01-.71*t,1.57+s*(.39+3.31*t),77.75+.99*t,r),
                   (10.78-1.45*t,1.44+s*(1.75+3.77*t),75.31+1.89*t,.93*r),
                   (9.84-2.26*t,1.23+s*(3.76+3.19*t+.228*sin(j*2.35)),73.71+1.72*t,.64*r),
                   (9.12-3.38*t,1.03+s*(5.03+2.54*t+.306*sin(j*2.35)),72.68+1.32*t-.63*reach,.31*r),
                   (8.76-4.28*t,.8+s*(5.44+2.47*t+.283*sin(j*2.39)+.14*reach),71.89+.72*t-reach+.42*sin(j*2.61),.013)],
                  light=1.24+.21*cos(j*3.32),depth=.41,turn=-.48*s,n=7)


def _fringe():
    # An outer curl separates from the part high on the left temple,
    # its fine ends turn inward just before reaching the eyes.
    for i,r in enumerate((.045,.137,.356,.174,.048)):
        t=(.05,.31,.42,.65,1.)[i]
        _lock([(3.57,1.52,84.36,.32*r),
               (8.27,1.28+.61*t,82.79+.32*t,.78*r),
               (11.04,.88+1.08*t,80.41,r),
               (11.54,.94+1.21*t,77.89,r),
               (11.22,1.76+1.29*t,75.32+.37*t,r),
               (10.79,3.59+1.16*t,73.92+.42*t,.76*r),
               (10.16,4.74+1.17*t,72.32+.73*t,.49*r),
               (9.67,5.24+1.26*t+.13*sin(3*i),70.92+1.18*t,.24*r),
               (9.43,5.13+1.27*t+.17*sin(2.87*i),69.92+.81*t+.96*sin(i*2.11),.013)],
              light=1.43+.26*cos(i*2.41),depth=.41,turn=.62,n=7)
    for i,r in enumerate((.076,.18,.32,.082)):
        t=i/3
        _lock([(7.92,1.32-.29*t,82.71,.43*r),
               (10.51,1.37-.77*t,79.86,r),
               (10.64,1.47-1.56*t,76.49,r),
               (10.35,.18-1.77*t,74.92+.49*t,.93*r),
               (9.68,-1.99-1.52*t,73.52+.51*t,.55*r),
               (8.96,-3.49-1.09*t,71.61+.46*t+.37*sin(3.68*i),.013)],
              light=1.29+.23*cos(i*2.17),depth=.44,turn=-.49,n=6)


def _slip():
    # Three curved locks break away from the combed side. They turn
    # across the part before trailing off at different heights.
    for i,(t,w,length) in enumerate(((0.,.041,.07),(.192,.187,.34),(.37,.308,1.01),
                                      (.69,.141,1.46),(.79,.066,.57))):
        _lock([(3.09,1.58,84.11,.43*w),(8.17,1.66-.43*t,83.47,.86*w),
               (11.17,1.97-.87*t,80.71+.46*t,w),
               (11.69,1.99-1.02*t,78.14+.67*t,w),
               (11.32,1.34-.86*t,76.23+.36*t,1.06*w),
               (10.99,.01-.81*t,74.63+.39*t,.92*w),
               (10.53,-1.63-.97*t,73.58+.38*t-.19*length,.62*w),
               (10.04,-2.66-1.31*t,72.96+.24*t-.54*length,.44*w),
               (9.87,-3.04-1.56*t+.137*cos(7*t),72.55+.28*t-length,.014)],
              light=1.49+.21*cos(i*3.76),depth=.46,turn=-.67,n=7)
    # The other temple turns inwards, clipped short of the eyebrow.
    for i,w in enumerate((.045,.169,.398,.087)):
        t=i/3
        _lock([(4.51,-2.01,83.59,.45*w),(8.31,-3.35-2.13*t,81.59-.89*t,1.41*w),
               (8.34,-5.27-1.68*t,78.81-.89*t,1.23*w),
               (8.22,-6.22-1.35*t,76.4-1.26*t,w),
               (8.06,-5.87-1.59*t,74.82-1.66*t,w),
               (8.02,-5.58-1.61*t,73.63-2.33*t,.77*w),
               (7.92,-5.63-1.41*t,71.24-2.61*t+1.17*sin(i*1.32),.012)],
              light=1.41-.22*t,depth=.47,turn=.74,n=7)


def _loose():
    # One long isolated curl follows the outer orbit. The return wisps
    # lift away from the jaw, leaving the ear and cheek unobstructed.
    for s in (-1,1):
        for j,r in enumerate((.046,.127,.347,.361,.159,.056,.032)):
            t=(.017,.249,.343,.481,.794,.868,.982)[j]
            outward=.59*sin(j*1.74)
            reach=(0.,2.17,4.96,2.08,3.71,6.71,4.48)[j]+s*.93
            _lock([(8.27-2.14*t,s*(4.41+2.27*t),78.46,.38*r),
                   (8.67-3.18*t,s*(5.67+1.85*t),75.94,r),
                   (8.09-4.17*t,s*(6.43+1.91*t),73.53,r),
                   (7.86-4.58*t,s*(6.71+1.79*t),71.42,.91*r),
                   (7.32-4.45*t,s*(6.93+1.32*t),69.26,.84*r),
                   (6.47-3.47*t,s*(7.08+1.24*t),67.55-.17*reach,.62*r),
                   (6.28-1.66*t,s*(7.12+1.18*t+outward),66.06-.51*reach,.31*r),
                   (6.71-1.24*t,s*(6.71+1.12*t+outward),64.93-reach,.012)],
                  (1,0,0),.99+.25*cos(2.33*j),.39,.72*s,n=7)
        for j in range(4):
            t=j/3
            _lock([(-4.67,s*2.11*t,84.48,.26),
                   (-9.28+2.56*t*t,s*(.91+5.14*t),78.78,.98),
                   (-10.71+3.68*t*t,s*(1.+5.59*t),72.26,1.17),
                   (-9.33+3.47*t*t,s*(.91+5.83*t),66.57+.77*t,1.09),
                   (-7.52+2.73*t*t,s*(.64+5.82*t),63.37+1.48*t,.67),
                   (-5.91+2.46*t*t,s*(.47+5.3*t),59.87+1.67*t,.022)],
                  light=.78+.23*sin(2.74*j),turn=.49*s,steps=3,n=8)
        for j,r in enumerate((.46,.16,.061)):
            _lock([(-5.31,s*5.37,76.,.24*r),(-4.19,s*7.78,71.13,.87*r),
                   (-3.57+.33*j,s*(8.04+.28*j),66.11,r),
                   (-3.97+.32*j,s*(8.17+.48*j),62.31,.75*r),
                   (-3.53+.47*j,s*(9.18+.51*j),58.33,.37*r),
                   (-1.81+1.42*j,s*(10.72+.61*j),54.16+.87*j,.014)],
                  (1,0,0),.93+.21*j,.37,.74*s,3,6)


def _cloud():
    _pin()
    # Double hooked cloud ends and a jade bead along the base of the pin.
    for s in (-1,1):
        smooth([(-4.23,4.08*s,85.82),(-3.07,4.3*s,86.65),
                (-2.39,4.19*s,88.08),(-2.86,3.84*s,88.99),
                (-3.42,3.71*s,88.43),(-3.1,3.87*s,87.88)],
               [.07,.12,.14,.11,.091,.051],gold,'Bronze',6,3)
        ell((-3.11,3.96*s,87.91),(.16,.16,.16),pearl,'Lacquer',8,4)
        smooth([(-4.31,3.72*s,87.23),(-3.8,3.83*s,87.92),
                (-3.96,3.77*s,89.46),(-4.67,3.91*s,90.53)],
               [.07,.12,.08,.04],brass,'Bronze',6,3)


def _plume():
    # Preserve the tie and its opening. The outer bend drifts left in
    # the same breeze as the scarf, then the pointed ends turn back in.
    start=len(geo.verts)
    _tail()
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        t=min(1.,max(0.,(89.-z)/53.))
        turn=sin(pi*t)**2
        drift=2.19*sin(2*pi*t)*turn
        geo.verts[i]=(x+1.44*turn,y+drift+.088*(y-12*t)*turn,z-.83*t*t)


def hairstyle():
    _roots()
    _part()
    _fringe()
    _slip()
    _loose()
    _cloud()
    _plume()
