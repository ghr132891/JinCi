"""Shen Ting · Ji Yue. Long swept fringe, lifted side locks and tied tail.
Coordinates in the original head pose, before the shared proportion pass.
"""
from math import atan2, cos, pi, sin, tau
from mathutils import Vector as V
import pilgrim_shapes as geo
from pilgrim_shapes import value, smooth, ell
from jade_hair import _lock
from lan_hair import _ease, _temples
from heng_hair import _mantle, _pin, _tail, _dye, gold, jade, pearl


def _roots():
    # Retain the tucked undercut of the previous portrait. Brush the nape
    # higher, closing towards the back of the skull more gently below the ear.
    first=len(geo.verts)
    _mantle()
    for k in range(first,len(geo.verts)):
        x,y,z=geo.verts[k]
        tuck=_ease((-x-4.)/5.)*_ease((72.-z)/7.)
        angle=atan2(y,x)
        wave=_ease((z-69.)/5.)*_ease((84.-z)/3.)
        grooves=.056*sin(15*angle+z*.77)+.083*sin(9*angle+.41*z)
        geo.verts[k]=(x+.49*tuck+wave*grooves*cos(angle),
                      y*(1.-.021*tuck)+wave*grooves*sin(angle),z+.57*tuck)


def _brush(s):
    # Unlike a continuous dome, each row of locks sweeps at a different
    # depth from the high part to either the brow or the ear. Positive Y
    # has the shorter fan; negative Y crosses over the forehead in a long S.
    if s<0:
        inner=((-2.73,1.78,84.61),(1.8,1.92,84.67),(6.2,1.68,84.01),
               (8.92,1.3,82.19),(10.01,.82,79.73),(10.27,.33,77.71),
               (10.01,-.78,76.13),(9.41,-2.71,74.87),(8.52,-4.62,73.79),
               (7.14,-5.94,72.13))
    else:
        inner=((-2.73,1.84,84.55),(1.79,2.15,84.31),(5.87,2.19,83.76),
               (8.46,2.38,81.89),(9.55,2.53,79.74),(9.65,2.52,77.9),
               (9.64,2.05,76.32),(9.29,2.74,75.18),(8.77,4.12,74.12),
               (7.39,5.54,73.54))
    outer=((-4.11,2.52,84.23),(-1.89,4.92,83.12),(.85,6.29,81.59),
           (2.27,7.43,79.32),(3.14,7.98,77.51),(3.02,8.02,75.98),
           (2.74,8.12,74.58),(1.61,8.15,73.81),(.63,8.01,73.47),
           (-1.38,7.73,73.58))
    strands=((0.,.36),(.052,.67),(.107,.39),(.155,.86),(.237,.71),(.301,.34),
             (.363,.93),(.482,.88),(.556,.15),(.627,.92),(.756,.81),(.88,.86),(.97,.52))
    for i,(u,r) in enumerate(strands):
        phase=3.83*i+.55*s
        t=u**.92
        wave=sin(pi*t)
        path=[]
        for j,(a,b) in enumerate(zip(inner,outer)):
            v=j/9
            p=V(a).lerp(V((b[0],s*b[1],b[2])),t)
            p.x+=wave*(1.14+1.21*v)-(.25+.46*t)*v**4
            p.y+=s*wave*(1.14+.86*v-1.84*v**4)+s*sin(pi*v)*.28*sin(phase+5*v)
            p.z+=wave*(.86+.25*sin(phase))*sin(pi*v)+(.64*t+.24*sin(phase))*v**4
            p.z-=v**3*(1.18*wave+.11+.66*sin(phase*.61))
            p.y-=s*(.2+.26*cos(phase+v))*v**6
            if j==9:
                p.z-=.34+.64*cos(phase)+.15*s
                p.x-=.72*cos(phase)
            w=(.32,.68,1.,1.18,1.11,.89,.87,.69,.39,.018)[j]
            path.append((*p,max(.014,r*w)))
        _lock(path,(0,1,0),1.19+.43*sin(phase),.4,-s*.74,3,8)
        # Narrow, brighter offshoots skim the crest and lift at the tips.
        if i in (0,1,3,4,6,8,9,10,12):
            strand=[]
            for j,(x,y,z,w) in enumerate(path):
                v=j/9
                roll=sin(pi*v)
                rise=.12+.24*roll+.11*sin(phase+5*v)
                strand.append((x+rise*v+.16*v,y+s*(.17*sin(phase+3*v)+rise*u),
                               z+rise*(1.-v)+.19*roll-.42*v**7,
                               .014+(.048+.024*cos(phase))*sin(pi*v)**.64))
            _lock(strand,(0,1,0),1.77+.56*cos(phase),.48,-s*.43,3,5)


def _fringe():
    # A few fine strands bend inward from the part before peeling off
    # above the brow, leaving a narrow gap to the dark hairline.
    for i,(d,r,h) in enumerate(((-.17,.045,.63),(-.04,.091,.05),(.173,.037,.98))):
        _lock([(9.52,1.23+d,81.05,.024),(10.22,1.04+d,79.44,.73*r),
               (10.72,.746+d,77.27,r),(10.75,.11+d,75.73,1.13*r),
               (10.31,-.94+d,74.63,.81*r),(9.97,-2.63+d*1.34,73.95-.14*h,.58*r),
               (9.41,-3.79+d*1.45,73.14-.29*h,.32*r),
               (8.77,-4.43+d*1.63,72.32-.56*h,.014)],
              light=1.76+.34*i,depth=.44,turn=-.44,steps=3,n=5)
    # A long isolated arc leaves the centre forehead bare. Tiny return
    # fibres at the hairline frame the lifted outside corner of the brow.
    for i,(d,r,reach) in enumerate(((-.33,.037,.74),(-.16,.08,.17),(.014,.178,.38),
                                    (.19,.089,.92),(.31,.033,1.08))):
        _lock([(6.68,1.88+d,83.49,.24*r),(9.42,1.1+d,81.49,.74*r),
               (10.51,.65+d,79.72,r),(10.73,.29+d,77.7,1.23*r),
               (10.57,-.46+d,76.04+.27*d,r),(10.01,-1.72+1.42*d,74.86+.44*d,.79*r),
               (9.53,-3.11+1.54*d,73.92+.47*d,.63*r),
               (8.88,-4.29+1.41*d,73.05+.37*d,.39*r),
               (8.12,-5.21+1.68*d,72.40-.56*reach,.013)],
              light=1.37+.48*cos(i*2.41),turn=-.33,depth=.42,steps=3,n=6)
    for s in (-1,1):
        for i,(d,r,tail) in enumerate(((-.23,.043,.61),(-.06,.156,1.24),(.15,.24,.29),
                                       (.36,.064,2.45),(.56,.081,.82))):
            # Keep the hooked ends outside the eyebrows even at full resolve.
            q=.6*s
            _lock([(8.74,s*(3.26+d),80.64,.33*r),(9.43,s*(3.93+d),78.28,r),
                   (9.26,s*(4.23+d),76.35+.55*q,1.33*r),
                   (8.84,s*(4.85+d),75.14+.55*q,1.16*r),
                   (8.39,s*(5.78+d),73.92+.76*q,r),
                   (7.61,s*(6.33+d),72.72+.86*q,.83*r),
                   (7.09,s*(6.63+d),71.35-.42*tail+q,.58*r),
                   (6.94,s*(6.58+d),70.28-1.38*tail+q,.013)],
                  light=1.13+.68*sin(1.94*i),depth=.38,turn=.5*s,n=6,steps=3)


def _sweep():
    # Leave fine, uneven ribbons loose in front of the knot. A few return
    # strands break away before the rest turns around the brow.
    for i,(d,w) in enumerate(((-.18,.047),(-.05,.086),(.125,.033))):
        _lock([(9.22,.52+d,81.41,.018),(10.62,.146+d,79.88,.82*w),
               (11.07,-.55+d,77.82,w),(11.16,-.86+d,76.63,.93*w),
               (10.95,-.62+1.37*d,75.69,.88*w),(10.51,.12+1.6*d,74.89,.78*w),
               (10.07,1.26+1.9*d,74.14,.63*w),(9.65,2.42+2.16*d,73.23-.35*i,.34*w),
               (9.31,2.99+2.28*d,72.11-.31*i,.013)],
              light=1.46+.38*i,depth=.39,turn=.46,steps=4,n=6)
    for j,(d,w,k) in enumerate(((-.48,.038,.63),(-.36,.16,.38),(-.14,.342,.05),
                                 (.162,.23,.52),(.336,.073,.99),(.501,.038,1.56))):
        swing=.18*sin(j*2.36)
        _lock([(5.27,1.76+d,83.43,.11*w),(9.15,1.63+d,82.01,.58*w),
               (10.38,1.19+d,79.95,.89*w),(10.96,1.03+d,78.32,1.37*w),
               (11.14+swing,.51+d,76.47,1.26*w),(10.99+swing,-.37+d,75.12,w),
               (10.66,-1.76+1.21*d,73.92-.19*k,.89*w),
               (10.14,-3.28+1.34*d,72.72-.31*k,.63*w),
               (9.17,-4.49+1.33*d,71.76-.45*k,.32*w),
               (8.37,-5.04+1.21*d,70.89-.68*k,.014)],
              light=1.43+.65*cos(4.21*j),turn=-.57,depth=.38,steps=4,n=7)
    for j,(d,w,k) in enumerate(((-.21,.046,1.1),(-.04,.19,.69),(.18,.141,.15),(.32,.054,.76))):
        _lock([(9.46,1.55+d,80.76,.22*w),(10.42,1.69+d,78.84,.71*w),
               (10.38,1.78+d,77.24,w),(10.12,2.21+d,75.81,1.11*w),
               (9.79,3.58+d,74.62-.13*k,.79*w),(8.91,4.78+d,73.36-.32*k,.61*w),
               (8.02,5.49+1.15*d,71.89-.52*k,.35*w),
               (7.54,5.76+1.18*d,70.48-1.61*k,.013)],
              light=1.66+.61*sin(2.13*j),turn=.36,depth=.4,steps=4,n=6)


def _sides(s,base):
    # Follow the exact scalp profile between the ear and crown; rays of
    # hair trace across rather than poke through the exterior.
    def at(a,h):
        t=a*156/tau
        j=int(t//1)
        i=base+h*156
        return V(geo.verts[i+j%156]).lerp(V(geo.verts[i+(j+1)%156]),t-j)

    for j,r in enumerate((.18,.31,.06,.56,.22,.49,.11,.33,.63,.17,.21,.52,.1,.29,.33,.08)):
        u=j/15
        phase=j*4.12+.63*s
        path=[]
        for h in (20,17,15,13,11,9,7,5,3):
            t=(20-h)/17
            arc=s*(.84+1.42*u-.27*t+.096*sin(t*pi)+.062*sin(phase+3*t))
            p=at(arc,h)
            n=(at(arc+.03,h)-at(arc-.03,h)).cross(at(arc,h+1)-at(arc,h-1)).normalized()
            p+=n*(.026+(.102+.092*cos(phase))*sin(pi*t)-.113*t**6)
            w=.013+r*(.24*(1.-t)+sin(t*pi)**.54)
            path.append((*p,w))
        _lock(path,(1,0,0),1.43+.61*cos(phase),.22,s*.23,3,6)


def _ribbon():
    # A lace of looping gold wires on each pin, below the existing crest.
    _pin()
    for s in (-1,1):
        smooth([(-4.16,s*5.57,88.65),(-3.85,s*6.79,89.34),(-3.92,s*8.07,89.53),
                (-4.11,s*9.43,88.71),(-4.04,s*8.09,88.89),(-3.92,s*7.6,89.02)],
               [.08,.082,.097,.056,.044,.016],gold,'Bronze',5,3)
        ell((-3.86,s*8.03,89.22),(.125,.33,.19),jade,'Lacquer',8,4)
        ell((-3.75,s*7.92,89.3),(.058,.063,.056),pearl,'Lacquer',6,3)


def hairstyle():
    front=len(geo.faces)
    base=len(geo.verts)
    _roots()
    for s in (-1,1):
        _brush(s)
        _sides(s,base)
    _fringe()
    _sweep()
    first=len(geo.verts)
    _temples()
    for k in range(first,len(geo.verts)):
        x,y,z=geo.verts[k]
        side=1 if y>0 else -1
        tuck=_ease((z-68.)/3.)*_ease((4.37-x)/2.34)*_ease((x+6.)/4.)
        end=_ease((74.-z)/6.)*_ease((x-2.9)/2.)
        geo.verts[k]=(x+end*(.66+.45*sin(.61*z)),y*(1.-.058*tuck)+side*.22*end,z)
    # Let the last centimetre of the flyaways leave the skin as they
    # reach the eyebrow. The folded fan roots are still anchored higher up.
    for k in range(base,len(geo.verts)):
        x,y,z=geo.verts[k]
        lift=_ease((73.55-z)/1.35)*_ease((z-68.2)/1.6)*_ease((x-4.12)/1.16)*_ease((6.94-abs(y))/.96)
        geo.verts[k]=(x+.42*lift,y+(.47 if y>0 else -.47)*lift,z+.16*lift)
    pin=len(geo.faces)
    _ribbon()
    tail=len(geo.faces)
    start=len(geo.verts)
    _tail()
    # Preserve the knot and shoulder clearances. Gather the loose ends
    # into a slimmer reverse curve in the wake of the high ponytail.
    for k in range(start,len(geo.verts)):
        x,y,z=geo.verts[k]
        t=_ease((86.-z)/47.)
        twist=sin(t*pi*1.62)
        center=3.+12.*t
        geo.verts[k]=(x-1.16*twist,y-.089*(y-center)*t+1.92*twist,z)
    for i in range(front,len(geo.faces)):
        if pin<=i<tail:continue
        tint,slot=geo.paints[i]
        geo.paints[i]=(_dye(value(tint,1.13 if i<tail else .97),i>=tail),slot)
