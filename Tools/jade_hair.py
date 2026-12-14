"""Shen Ting. A side part, brushed temple locks and a folded high tail.
All control points are in the original head bind pose, in centimetres.
"""
from math import cos, sin, pi, exp, tau
from mathutils import Vector as V
from pilgrim_shapes import colour, value, solid, smooth, ell, tube
from shenting_hair import _curve, gold, brass, jade, pearl
from heron_hair import _crown, _clasp

# Blue black in the creases, slate blue where sunlight grazes the outer arc.
ink = colour('1E2631')
glint = colour('3D4956')


def _lock(path, axis=(0,1,0), light=1., depth=.32, turn=0., steps=4, n=10):
    """Transport a shallow elliptical section along the comb direction.
    The varying blue-black accent is painted along each strand in bind space.
    """
    spine=list(_curve(path,steps))
    width=V(axis)
    rows=[]
    for k,p in enumerate(spine):
        t=k/(len(spine)-1)
        tangent=(spine[min(k+1,len(spine)-1)].xyz-spine[max(0,k-1)].xyz).normalized()
        side=tangent.cross(width).normalized()
        width=side.cross(tangent)
        w=turn*t*(2.-t)
        along=width*cos(w)+side*sin(w)
        normal=side*cos(w)-width*sin(w)
        r=max(.013,p.w)
        row=[]
        for i in range(n):
            a=tau*i/n
            u=cos(a)
            v=sin(a)*(1+.09*sin(5*a-.83*t))+.32*u*u
            row.append(p.xyz+r*(along*u+normal*v*depth))
        rows.append(row)

    def tone(i):
        a=tau*(i%n+.5)/n
        t=min(1.,(i//n+.5)/(len(spine)-1))
        # Fade into the gathered knot. Break long bands of identical colour.
        grain=.93+.14*sin(5*a+t)+.16*cos(3.*a+1.6*t)
        sheen=exp(-((t-.42-.079*cos(a))/.16)**2)
        h=.30*sheen*(.59+.41*cos(5.*a))+.083*sin(8.3*t+a)**2
        c=tuple(x+(y-x)*h for x,y in zip(ink,glint))
        return value(c,light*grain*(.49+.58*sin(pi*t)**.64))
    solid(rows,tone,'Lacquer')


def _front():
    # The knot sits behind the part. Sweep an unequal fan out of it, turning
    # the long side down over the outer third of the forehead. All loose
    # ends that fall below eyebrow height sit outside the eye sockets.
    for s in (-1,1):
        long=s<0
        for i in range(5 if long else 4):
            t=i*.24 if long else i/3
            r=(1.-.35*t)*(1. if long else .89)
            pts=[
                (-1.75,.96+s*(.72+1.38*t),84.11,.29),
                (3.98-.54*t,1.64+s*(.71+1.93*t),84.49-.57*t,1.02*r),
                (8.27-1.57*t,1.87+s*(.87+2.71*t),82.61+.47*t,1.39*r),
                (10.48-1.34*t,2.03+s*(1.18+3.59*t),79.98+1.03*t,1.51*r)]
            if long:
                pts.extend([
                    (11.14-1.31*t,-.87-3.78*t,77.24+1.96*t,1.42*r),
                    (10.49-1.47*t,-3.71-2.50*t,74.75+2.03*t,1.07*r),
                    (8.77-2.43*t,-5.86-1.41*t,73.13+1.28*t,.82*r),
                    (7.64-2.74*t,-6.89-1.28*t,71.06+.72*t,.42*r),
                    (6.93-2.67*t,-7.17-1.09*t,68.68+1.20*t+.52*sin(i*2.67),.13*r),
                    (6.38-2.26*t,-7.07-1.19*t,67.61+1.06*t+.68*sin(i*2.26),.017)])
            else:
                pts.extend([
                    (10.29-2.43*t,3.95+2.97*t,77.68+1.39*t,1.23*r),
                    (8.58-2.84*t,5.71+1.96*t,75.31+.96*t,1.11*r),
                    (6.99-3.13*t,6.97+1.50*t,73.44+.82*t,.79*r),
                    (5.97-3.12*t,7.34+1.16*t,71.14+.32*t,.42*r),
                    (5.68-3.01*t,7.27+1.18*t,68.62+1.24*t+.53*sin(i*3.6),.018)])
            _lock(pts,light=1.01+.31*cos(i*2.28+s),depth=.29,turn=.71*s)

        # Locks drawn up from the ear; the side view shows a faint break
        # of light between each crest instead of a smooth cap.
        for j in range(4):
            t=j/3
            _lock([(-3.2,s*.81,84.99,.36),
                   (1.96-5.68*t,s*5.23,83.07+.36*t,.84),
                   (5.68-6.21*t,s*(7.16+1.25*t),79.32,1.17),
                   (5.94-6.84*t,s*(7.94+1.33*t),76.61,1.04),
                   (4.32-5.77*t,s*(8.19+.84*t),73.23,.84),
                   (2.71-4.66*t,s*(8.02+.34*t),70.44+1.24*t,.41),
                   (2.26-4.68*t,s*(7.75+.34*t),69.76+.49*sin(j*2.17+s),.018)],
                  (1,0,0),1.04+.24*cos(j*1.38),.31,-.46*s,3,8)

    # Separate wisps near the high temple sweep back from the hairline.
    # Their roots tuck under the wide front locks.
    for j in range(5):
        t=j/4
        r=(.14,.053,.36,.108,.046)[j]
        _lock([(7.99,2.74,80.94,.29*r),(10.04,2.72+.73*t,77.44,r),
               (10.23,3.12+1.2*t,75.53,r),
               (9.56,4.25+.91*t,73.72+.71*t,.65*r),
               (8.74,5.58+.66*t,71.79+1.15*t,.31*r),
               (7.97,5.54+1.36*t,69.82+1.57*t,.014)],
              light=1.24+.31*cos(1.69*j),depth=.29,turn=.51,n=7)
    for j in range(3):
        t=j/2
        r=(.067,.151,.044)[j]
        _lock([(9.24,1.77,79.69,.13),(11.04,.95+.44*t,77.61,r),
               (11.41,-.61+.56*t,75.53,r),(10.9,-2.42+.53*t,73.89,.72*r),
               (10.42,-3.78+.43*t,72.08,.36*r),
               (9.98,-4.35+.47*t,71.22-.25*t,.012)],light=1.24,depth=.26,turn=-.41,n=7)
    # A split crescent drops out of the deeper part and returns towards
    # the cheek. Its longest tip threads between the brow tail and temple.
    for i,(t,r,end) in enumerate(((0.,.17,70.2),(.24,.56,71.24),(.56,.39,71.61),
                                 (.71,.16,71.88),(.99,.071,72.33))):
        _lock([(5.17,1.87+.32*t,82.91,.33*r),
               (9.46,.91+1.14*t,81.21+.16*t,.73*r),
               (11.03,-.36+1.77*t,78.47-.42*t,r),
               (11.41,-1.59+1.82*t,76.53-.88*t,r),
               (10.88,-3.82+2.28*t,74.71-.97*t,.81*r),
               (9.75+.34*t,-5.27+1.83*t,73.51-.68*t,.50*r),
               (8.68+.89*t,-5.98+1.72*t,end+.64,.18*r),
               (8.38+.95*t,-6.14+1.42*t,end,.014)],
              light=1.20+.27*cos(i*2.72),depth=.36,turn=-.65,n=8)

    # Soft, uneven filaments at the root veil the geometric edge of the cap.
    for j in range(6):
        u=j/5
        r=(.16,.077,.24,.109,.143,.063)[j]
        _lock([(8.37,2.07+.31*u,81.56,.06),
               (10.83,1.68+.58*u,79.31,.69*r),
               (11.2,1.03+.94*u,77.19-.41*u,r),
               (10.83,.02+1.22*u,75.36-.41*u,.82*r),
               (10.11,-1.48+1.71*u,74.04-.38*u,.48*r),
               (9.78-.23*u,-3.11+1.93*u,73.12-.41*u+.26*sin(j*1.36),.014)],
              light=1.00+.14*j,depth=.45,turn=-.52,n=6)
    for j in range(4):
        u=j/3
        _lock([(7.27,2.91+.85*u,82.63,.11),
               (10.26,3.41+.94*u,79.24,.23),
               (10.24,4.13+1.34*u,76.68+.69*u,.21),
               (9.24,5.22+1.16*u,74.48+.42*u,.19-.08*u),
               (7.89,5.85+.89*u,73.05+.13*u,.118-.04*u),
               (7.13,6.31+.82*u,71.16+.58*sin(j*2.56),.014)],
              light=1.16+.23*cos(j*4.12),depth=.37,turn=.44,n=6)


def _temples():
    for s in (-1,1):
        # A tapered sideburn frames the ear. The outer pair separates
        # softly at the cheek, one short strand turning in towards the jaw.
        for j,r in enumerate((1.,.62,.32,.16,.075)):
            u=j/4
            tip=(62.7,59.68,57.42,60.66,58.29)[j]+.68*s
            _lock([(4.81,s*7.42,77.15,.51*r),
                   (4.19+1.14*u,s*(7.94+.32*u),73.05,1.04*r),
                   (2.98+2.48*u,s*(8.03+.42*u),69.92,.91*r),
                   (2.61+2.11*u,s*(7.86+.75*u),67.07,.78*r),
                   (3.21+1.44*u,s*(7.64+.82*u),65.06,.47*r),
                   (3.47+1.34*u,s*(7.31+.74*u),64.33,.31*r),
                   (3.83+1.17*u,s*(7.07+1.11*u),tip+.91,.14*r),
                   (3.61+1.89*u,s*(7.22+1.18*u),tip,.013)],
                  (1,0,0),.96+.25*sin(j*3.45),.39,.56*s,n=8)
        for j in range(5):
            u=j/4
            _lock([(-5.11,s*1.58*u,84.33,.48),
                   (-9.41+2.36*u*u,s*(.84+5.62*u),78.3,1.03),
                   (-10.83+3.94*u*u,s*(1.01+5.85*u),72.11,1.09),
                   (-9.31+3.43*u*u,s*(.82+5.67*u),66.51+.72*u,.98),
                   (-7.32+2.27*u*u,s*(.38+6.26*u),63.82+1.21*u,.68),
                   (-6.18+2.48*u*u,s*(.19+5.68*u),61.47+1.12*u,.21),
                   (-5.4+2.18*u*u,s*(.23+5.21*u),59.87+1.31*u+.81*sin(j*4.23+s),.016)],
                  light=.76+.26*sin(2.1*j),turn=.63*s,steps=3,n=8)
        for j,r in enumerate((.72,.33,.16)):
            _lock([(-4.71,s*6.14,76.,.46*r),(-4.76,s*7.63,71.5,.92*r),
                   (-4.68+.34*j,s*(8.17+.37*j),66.19,.82*r),
                   (-4.1+.72*j,s*(8.65+.62*j),62.16,.47*r),
                   (-3.27+1.03*j,s*(10.27+.59*j),58.53,.28*r),
                   (-2.17+1.79*j,s*(12.44+.57*j),56.37+.72*j,.14*r),
                   (-1.89+2.53*j,s*(14.03+.38*j),54.36+.92*j,.015)],
                  (1,0,0),.82+.18*j,.38,.74*s,3,6)


def _tail():
    # A narrow knot above a clear arch. Beyond it the hair fans away
    # from the red scarf, then doubles back rather than forming a straight cut.
    for j in range(13):
        f,g=sin(j*2.4),cos(j*2.4)
        r=1.-.036*j
        end=36.8+3.77*f+2.9*sin(j*3.4)
        flow=[(-4.74+1.34*g,1.57*f,89.27,1.37*r),
              (-6.87+1.35*g,1.68*f,93.36+.59*g,1.62*r),
              (-10.81+1.28*g,.67+2.24*f,93.81+1.27*g,1.99*r),
              (-15.47+1.84*g,1.71+2.46*f,90.21+1.11*g,2.21*r),
              (-18.04+1.92*g,2.98+3.45*f,82.74+.49*g,1.97*r),
              (-17.82+1.58*g,4.01+3.81*f,74.04+f,1.85*r),
              (-17.42+1.74*g,6.69+4.37*f,65.98+1.21*g,1.65*r),
              (-20.02+2.57*g,11.02+4.68*f,58.61+1.72*f,1.39*r),
              (-24.63+2.97*g,14.11+4.98*f,51.44+2.12*f,.96*r),
              (-26.58+3.52*g,14.58+4.69*f,45.87+3.68*f,.57*r),
              (-25.94+3.17*g,13.65+4.27*f,end+3.81,.23*r),
              (-22.71+3.93*g,11.39+5.47*f,end,.017)]
        _lock(flow,light=1.+.42*cos(j*1.74),depth=.46,turn=.83*g)
        if j%2==0:
            wisps=[(x+1.25*g,y+1.26*f,z+.28*g,.097*w) for x,y,z,w in flow]
            _lock(wisps,light=1.42+.21*f,depth=.52,turn=-.58*f,steps=3,n=6)
    for s in (-1,1):
        for i in range(3):
            r=(.45,.23,.115)[i]
            _lock([(-10.02,.51+1.83*s,93.54,.57*r),
                   (-15.38,1.49+2.91*s,90.77,.82*r),
                   (-18.64-.47*i,2.63+(4.08+.49*i)*s,80.77,r),
                   (-18.51-.78*i,4.81+(4.72+.44*i)*s,70.36,.93*r),
                   (-19.27-.35*i,8.79+(5.19+.58*i)*s,61.88+.82*i,.88*r),
                   (-25.21-.37*i,13.61+(5.96+.61*i)*s,53.86+.53*i,.68*r),
                   (-27.81+.23*i,14.72+(5.43+.58*i)*s,47.33+1.07*s-i,.33*r),
                   (-23.36+.41*i,11.89+4.79*s,39.79+1.46*s-i,.014)],
                  light=1.16+.31*i,depth=.38,turn=-.58*s,n=6)


def _pin():
    # A long, peened crosspin. Wire petals leave a see-through eye at
    # each tip. Repeat the spring droplet from the shoulder and back plate.
    _clasp()
    for s in (-1,1):
        tube([(-4.19,s*y,88.52) for y in (7.25,8.51,9.39,10.97)],
             [.152,.13,.095,.031],gold,'Bronze',8)
        for sign in (-1,1):
            smooth([(-4.17,7.14*s,88.55),(-4.1,7.94*s,88.54+sign*.69),
                    (-4.32,9.21*s,88.58+sign*.91),(-4.67,10.05*s,88.52+sign*.48),
                    (-4.19,10.99*s,88.52)],
                   [.086,.121,.094,.081,.036],gold,'Bronze',6,3)
        ell((-4.17,8.77*s,88.52),(.39,.76,.42),jade,'Lacquer',12,6)
        ell((-3.84,8.73*s,88.57),(.11,.26,.119),pearl,'Lacquer',8,4)
        for k in range(4):
            a=.94+.53*k
            x=-3.92+3.842*cos(a)
            y=4.11*sin(a)*s
            ell((x,y,86.05),(.17,.17,.17),gold,'Bronze',8,4)
        # Unbroken arc across the back of the binding, visible above the ear.
        smooth([(-3.72,s*4.36,85.04),(-4.31,s*4.14,85.86),
                (-5.82,s*3.46,86.72),(-7.01,s*2.37,87.41)],
               [.08,.12,.088,.14],brass,'Bronze',6,3)
        smooth([(.40,1.58*s,84.27),(.29,1.62*s,85.26),
                (.14,1.61*s,86.14),(.16,1.81*s,87.29)],
               [.075,.117,.084,.047],gold,'Bronze',6,3)


def hairstyle():
    _crown()
    _front()
    _temples()
    _pin()
    _tail()
