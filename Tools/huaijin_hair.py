"""Shen Ting · Huaijin. Hand-combed hair in the Head bind pose, in cm."""
from math import atan2, cos, exp, pi, sin
from mathutils import Vector as V
import pilgrim_shapes as geo
from pilgrim_shapes import colour, value
from jade_hair import _lock
from lan_hair import _ease
from jiyue_hair import _roots, _sides
from langyu_hair import _pinwork, _comb, _fall


def _wave(path, sign, phase, light=1.):
    """A folded lock with a darker core, overlapping edges and lit flyaways."""
    # Transport the width along the guide so the fine hairs can cross a
    # curved parting without flipping sides where the ends turn sideways.
    pts=[V(p[:3]) for p in path]
    width=V((0,1,0))
    frames=[]
    for i,p in enumerate(pts):
        t=i/(len(pts)-1)
        direction=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        normal=direction.cross(width).normalized()
        width=normal.cross(direction)
        roll=-sign*(.32+.24*sin(phase+3.7*t))*sin(t*pi)
        frames.append((t,direction,width*cos(roll)+normal*sin(roll),
                       normal*cos(roll)-width*sin(roll)))
    # The little parting at the end opens in front of the temple, not
    # on top of the brow. Central ridges overlap their neighbours.
    for j,(d,r,h,lightness) in enumerate((
            (.0,.93,-.10,.74),(-.69,.334,.104,1.36),(.48,.51,.156,1.09),
            (-.08,.378,.242,1.43),(.849,.136,.051,1.01),
            (-.413,.081,.321,1.95),(.215,.054,.403,2.04),
            (-.963,.045,.039,1.64),(.705,.061,.246,1.82))):
        knots=[]
        a=phase+3.83*j
        for p,(_,_,_,w),(t,axis,across,out) in zip(pts,path,frames):
            tip=t**4
            turn=sin(pi*t)
            span=w*(d+turn*(.1*sin(5.2*t+a)+.055*cos(8.13*t-a)))
            span+=tip*(.263*d+.175*sin(a))
            lift=w*(h+.071*turn*cos(a+4.2*t))+.125*tip*sin(phase+1.7*j)
            end=tip*(.47*cos(a)+.41*sin(1.83*j))
            k=p+across*span+out*lift+axis*end
            knots.append((*k,max(.013,w*r*(1.+.146*turn*sin(5*t+a)))))
        _lock(knots,light=light*lightness,depth=.36 if j<4 else .54,
              turn=-sign*(.51+.33*cos(a)),steps=3,n=8 if j<4 else 5)


def _forehead():
    # Long side fans from the pin root. Three different ridgelines carry
    # the light out and down, breaking the horizontal band above the brow.
    _wave([(-3.,1.,84.55,.31),(1.9,1.13,85.09,.88),
           (6.37,.65,84.41,1.15),(9.59,-.09,82.45,1.21),
           (10.92,-.24,80.03,1.19),(11.38,-.76,77.91,1.1),
           (11.03,-1.93,76.18,.96),(10.,-3.87,74.84,.81),
           (8.72,-5.49,73.54,.49),(7.36,-6.44,72.18,.025)],-1,.03,1.12)
    _wave([(-3.24,.4,84.44,.33),(1.2,-.79,84.91,.91),
           (5.63,-1.62,84.03,1.44),(8.89,-2.94,82.27,1.63),
           (10.16,-3.49,79.85,1.67),(10.,-4.89,77.34,1.25),
           (8.58,-6.31,75.53,.94),(6.69,-7.37,74.21,.77),
           (5.28,-7.81,72.59,.53),(4.71,-7.71,70.28,.023)],-1,1.71,.94)
    _wave([(-3.12,-1.02,84.55,.27),(.71,-3.17,84.34,.94),
           (4.67,-4.75,82.53,1.51),(6.41,-6.61,80.41,1.47),
           (6.72,-7.7,78.3,1.37),(5.67,-8.16,75.91,1.27),
           (3.76,-8.25,74.64,.81),(2.09,-8.24,73.17,.48),
           (1.77,-8.12,71.14,.018)],-1,3.94,.84)
    # Short bank of hair sweeps back towards the ear, leaving skin between
    # the long wave and the small return curl at the front of the part.
    _wave([(-3.47,1.84,84.41,.24),(1.74,2.71,84.67,.83),
           (5.96,3.26,83.56,1.24),(8.71,3.27,81.46,1.42),
           (9.77,3.02,79.03,1.49),(10.13,3.59,77.21,1.21),
           (9.56,4.8,75.71,1.03),(8.12,6.29,74.61,.82),
           (6.29,7.27,73.67,.54),(4.81,7.49,72.49,.025)],1,5.72,.94)
    _wave([(-3.37,2.27,84.23,.33),(.48,4.12,83.74,.79),
           (4.89,5.57,82.48,1.32),(7.53,6.44,80.12,1.32),
           (7.94,7.14,78.04,1.29),(7.22,7.85,76.52,1.25),
           (5.08,8.31,74.62,1.04),(3.12,8.27,73.59,.77),
           (1.98,8.09,71.62,.024)],1,.96,.83)
    _wave([(-1.94,1.42,84.44,.126),(3.7,1.99,84.82,.45),
           (7.77,2.18,83.08,.513),(10.37,1.93,80.44,.59),
           (11.44,1.72,78.18,.564),(11.54,1.05,76.34,.5),
           (11.04,-.19,75.09,.39),(10.44,-2.16,73.96,.31),
           (9.27,-4.03,73.12,.183),(8.29,-5.51,71.97,.016)],-1,3.36,1.11)

    # Soft central hooks curve away unevenly to reveal both brow peaks.
    for side in (-1,1):
        for j,(u,r) in enumerate(((-.17,.049),(.01,.127),(.15,.067),(.31,.036))):
            if side<0:
                path=[(10.31,1.67+u,80.06,.24*r),(11.35,1.72+u,77.78,r),
                      (11.38,1.24+u,76.,1.14*r),(10.94,.39+u,74.74,r),
                      (10.64,-1.19+u,73.78,.89*r),(10.08,-2.91+u,73.13,.54*r),
                      (9.59,-4.06+1.21*u,72.59-.183*j,.014)]
            else:
                path=[(8.91,2.62+u,81.13,.31*r),(10.06,2.29+u,79.55,.97*r),
                      (10.36,2.09+u,77.77,1.13*r),(10.46,2.61+u,76.03,1.26*r),
                      (10.03,3.83+u,74.87,r),(9.32,5.49+u,73.68,.76*r),
                      (8.06,6.26+u,72.05,.48*r),(7.47,6.61+u,70.67-.52*j,.013)]
            _lock(path,light=1.59+.56*cos(j*2.3),depth=.46,turn=.47*side,steps=3,n=6)


def _undercomb():
    # Follow the valleys between the six main locks. The lower edge of
    # the parting drifts down and out towards the brow, never straight
    # across it. Shorter curls vanish underneath the raised outer ridges.
    gaps=(
        ((4.11,1.45,84.2,.24),(8.12,1.36,82.76,.65),
         (10.08,.99,80.4,.91),(10.91,.64,78.14,.94),
         (10.99,.12,76.76,.87),(10.67,-.91,75.36,.63),
         (10.01,-2.53,74.33,.36),(9.12,-4.34,73.34,.016)),
        ((2.81,.31,84.15,.41),(7.38,-.94,82.81,.91),
         (9.53,-1.71,80.86,1.37),(10.34,-2.25,78.69,1.52),
         (10.28,-2.99,76.96,1.34),(9.64,-4.21,75.53,1.09),
         (8.71,-5.31,74.01,.63),(7.62,-6.53,72.67,.016)),
        ((1.26,3.17,84.09,.21),(5.63,4.57,82.7,.94),
         (8.17,4.98,80.85,1.21),(8.99,5.06,78.91,1.34),
         (9.05,5.47,77.15,1.19),(8.52,6.03,75.48,.97),
         (7.51,6.82,74.07,.65),(6.57,7.24,72.72,.014)))
    for i,guide in enumerate(gaps):
        s=1 if i==2 else -1
        for j,(d,r,depth,light) in enumerate((
                (0.,.94,-.04,.96),(-.56,.48,.12,1.06),(.53,.49,.17,1.27),
                (.08,.26,.32,1.61),(-.39,.091,.29,1.97),
                (.73,.081,.28,1.54),(-.79,.042,.23,1.88))):
            a=2.53*j+1.29*i
            path=[]
            for k,(x,y,z,w) in enumerate(guide):
                t=k/7
                tilt=sin(t*pi)
                tip=t**5
                offset=d+.083*tilt*cos(4.31*t+a)
                path.append((x+depth*w+.082*tilt*sin(5.*t+a)-.21*tip*cos(a),
                             y+w*offset+.31*tip*d,
                             z-s*.53*offset*t*w+tip*.42*sin(a),
                             max(.013,r*w)))
            _lock(path,light=light,depth=.31,turn=-s*.61,steps=3,n=6)


def _earline(s):
    # Soft tapered hairs ease the edge into the nape. Keep the tips
    # above the neck and leave daylight between them and the helix.
    for j,(u,r) in enumerate(((0.,.047),(.11,.24),(.33,.073),
                               (.52,.18),(.69,.084),(.81,.122),(.91,.036))):
        a=sin(j*3.88+.24*s)
        _lock([(-5.83+2.69*u,s*(6.16+1.59*u),76.79,.22*r),
               (-5.11+2.81*u,s*(7.44+.92*u),73.48,r),
               (-4.47+2.15*u,s*(7.35+1.08*u),70.35+.49*a,1.28*r),
               (-4.01+1.63*u,s*(6.79+1.11*u),67.87+.73*u,r),
               (-4.21+1.31*u,s*(6.29+.92*u),65.11+1.12*u,.63*r),
               (-4.99+1.83*u,s*(5.82+.84*u),62.46+1.76*u+.76*a,.013)],
              (1,0,0),1.47+.43*a,.36,.38*s,3,5)
    # A few tapering wisps soften the rectangular corner above the ear.
    for j,(d,r) in enumerate(((-.19,.042),(-.06,.145),(.15,.073),(.32,.038))):
        a=cos(2.6*j+.74*s)
        _lock([(6.17+d,s*6.32,76.14,.42*r),(6.03+d,s*6.84,74.12,r),
               (5.68+d,s*(6.89+.09*a),72.52,1.17*r),
               (5.18+d,s*(6.79+.11*a),71.28,.89*r),
               (4.93+d,s*(6.71+.13*a),70.09+.29*a,.64*r),
               (4.74+d,s*(6.88+.17*a),68.62+.67*a,.014)],
              (1,0,0),1.47+.32*a,.33,.52*s,3,5)


def _temple(s):
    _earline(s)
    _comb(s)
    # A pale rim peeks out of a dark sideburn. Stop ahead of the ear
    # rather than drawing a vertical thread over its outer edge.
    for j,(u,w) in enumerate(((0.,.091),(.13,.381),(.24,.236),(.39,.47),
                              (.48,.223),(.63,.394),(.71,.19),(.85,.11),(.97,.039))):
        tip=66.74-1.3*u+.73*cos(1.74*j+.51*s)
        _lock([(.65+3.64*u,s*(7.92-.32*u),75.73,.37*w),
               (1.24+3.1*u,s*(8.13-.39*u),73.14,1.35*w),
               (1.36+2.67*u,s*(7.98-.33*u),71.14,1.21*w),
               (1.49+2.45*u,s*(7.56-.26*u),69.24,w),
               (1.91+2.29*u,s*(7.33-.19*u),68.17,.63*w),
               (2.68+1.98*u,s*(7.06-.12*u),tip,.013)],
              (1,0,0),1.23+.42*sin(2.7*j),.35,.37*s,3,6)
    # Taper the ends in two separate rhythms at either cheek. Below
    # the outer eye corner the return fibres curl away from bare skin.
    for j,(d,r,h) in enumerate(((-.77,.065,.48),(-.56,.178,.82),(-.27,.36,.72),
                               (.04,.25,1.),(.22,.109,.76),(.45,.076,.68),
                               (.66,.14,.31),(.81,.032,.63))):
        a=cos(j*4.12+s)
        _lock([(7.81+d,5.86*s,79.03,.41*r),
               (8.33+.92*d,s*(6.51-.27*d),76.64,r),
               (7.47+1.11*d,s*(7.05-.27*d),74.24,1.21*r),
               (6.32+1.36*d,s*(7.38-.22*d),72.13,1.06*r),
               (5.34+1.27*d,s*(7.61-.17*d+.19*a),70.11,.96*r),
               (4.69+.94*d,s*(7.66+.23*a),68.16,.78*r),
               (4.88+.69*d,s*(7.91+.36*a),66.77-1.36*h,.49*r),
               (5.73+.96*d,s*(7.42+.61*a),65.84-3.16*h+.61*s,.24*r),
               (5.61+1.14*d,s*(7.13+.81*a),65.31-4.67*h+.84*s,.013)],
              (1,0,0),1.14+.73*h,.42,.55*s,3,6)
    # Brush the back towards the nape. Pull the short ends behind the
    # ear and into the hairline; the old low tail crossed the neck.
    for j,(t,r) in enumerate(((0.,.79),(.16,.69),(.29,.127),(.39,1.07),(.55,.69),
                              (.73,.56),(.79,.173),(.91,.471),(1.,.13))):
        a=cos(j*2.68)
        _lock([(-4.87,s*(1.36+t),84.44,.17*r),
               (-9.67+3.93*t*t,s*(.68+6.46*t),78.28,.94*r),
               (-10.88+6.38*t*t,s*(.66+7.36*t),72.63,1.21*r),
               (-9.79+6.24*t*t,s*(.77+6.69*t),67.94+1.24*t,.98*r),
               (-8.09+4.01*t*t,s*(.92+5.67*t),63.79+2.38*t,.69*r),
               (-6.43+2.31*t*t,s*(.41+4.84*t),61.67+2.14*t+.61*a,.018)],
              light=1.12+.43*a,turn=.47*s,steps=3,n=7)


def _silk(tone,tail):
    blue=colour('2C3948' if tail else '344052')
    def mark(x,y,z):
        # Break up specular bands across the forehead, with the high
        # bank catching light further back than the shorter return.
        if tail:
            u=y-.47*x+.34*z+1.07*sin(.21*z)
            wave=.71*sin(.84*u)+.29*cos(2.16*u)
            bend=exp(-((z-79.3-2.83*wave)/4.93)**2)
            crest=.86*exp(-((z-53.94-3.76*wave)/5.74)**2)
            grain=1.92*u+.58*sin(.13*z+.87*x)
            gloss=.94+.17*wave+.34*bend+.25*crest
            mix=.081+.136*bend+.079*crest
        else:
            a=atan2(y,x+1.3)
            wave=sin(3.48*a+.17*z)+.33*cos(6.31*a)
            bend=exp(-((z-80.31-1.63*wave+.36*y)/2.08)**2)
            crest=exp(-((z-73.89-1.73*wave)/1.46)**2)
            grain=16.*a-.57*z+.78*sin(.49*z+3.88*a)
            gloss=.94+.11*cos(6.76*a+.39*z)+.32*bend+.14*crest
            # Keep a blue-black undertone on exposed roots in the valleys.
            roots=_ease((x-4.)/3.)*_ease((z-70.)/5.)
            mix=.041+.141*bend+.129*roots
        gloss+=.103*sin(grain)+.075*cos(1.74*grain)
        return value(tuple(p+(q-p)*mix for p,q in zip(tone,blue)),gloss)
    return mark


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
    _undercomb()
    _forehead()
    pin=len(geo.faces)
    _pinwork()
    tail=len(geo.faces)
    start=len(geo.verts)
    _fall()
    # At the shoulder, let the gathered tail turn in a loose S. Retain
    # the placement of the clasp and draw the free ends slightly inwards.
    for k in range(start,len(geo.verts)):
        x,y,z=geo.verts[k]
        t=_ease((88.-z)/49.)
        fan=y-3.-12.*t
        bend=sin(pi*t)
        lift=bend*(.76*sin(.31*z+.61*fan)+.51*cos(.24*z-.43*x))
        geo.verts[k]=(x-.69*bend+.21*lift,y-.086*t*fan+1.29*bend+.71*lift,z+.24*lift)
    for i in range(front,len(geo.faces)):
        if pin<=i<tail:
            continue
        tint,slot=geo.paints[i]
        geo.paints[i]=(_silk(tint,i>=tail),slot)
