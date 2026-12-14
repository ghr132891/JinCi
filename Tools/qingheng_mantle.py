"""Qingheng. Diagonal robe facing with a narrow pearl selvedge.

Bind-pose measurements in cm. The scarf anchors, embroidered herons,
split skirts and protective forearm cuffs retain their original joints.
"""
from math import cos, exp, pi, sin

import pilgrim_shapes as geo
import huaijin_mantle as base
from huaijin_mantle import flap, skirt, sleeve
from heng_mantle import _silk, _wings
from jade_mantle import (ink, navy, tide, reed, mist, pale, ivory, gilt, bronze,
                         jade, _leaf, _line)
from lan_mantle import _ease


def neckline(profile):
    base.neckline(profile)
    profile[2:7] = [(21.,10.45,13.74), (28.8,11.47,15.06),
                    (37.8,13.44,18.62), (43.7,13.54,19.32), (48.,11.96,17.57)]


def _facing(tunic, cloth_panel, side):
    # A single continuous facing per side. Start at the shoulder seam,
    # carry the long panel to the opposite hip and tuck the short panel
    # into the coat underneath the junction. Keep the gold on the bias.
    long = side == 1
    span = 39. if long else 15.
    count = 58 if long else 24

    def point(u, v, h=0.):
        z = 52.6 - span*v
        q = z-40.9
        lift = _ease(47.,54.,z)
        slope = .0537*q+.091*lift-.0036*min(q,0.)
        angle = side*((u-.5)*(.417-.069*v+.12*lift)-slope)
        x,y,z = tunic(angle,z)
        tuck = _ease(16.5,13.7,z) if long else _ease(41.0,39.36,z+(.5-u)*2.47)
        roll = .16*sin(pi*u)+.075*sin(3*pi*u)+.087*exp(-((u-.82)/.09)**2)
        d = (1.09 if long else .51)+roll+h+(.34+.63*u)*lift-1.47*tuck
        return x+d*cos(angle), y+d*sin(angle)-side*1.49*lift, z+(-1.14+1.96*u)*lift

    def back(u,v,h=0.):
        # Return over the trapezius, under the claret silk at the back.
        a = point(u,0.,h)
        b = point(u,.58/span,h)
        shoulder = (1.44,-side*(11.63-5.12*u+h),49.47+5.02*u)
        nape = (-6.46,-side*(9.76-3.68*u+h),49.42+1.47*u)
        t = 1.-v
        return tuple(p*v**3+3*(p+1.43*(p-q))*v*v*t+3*r*v*t*t+s*t**3
                     for p,q,r,s in zip(a,b,shoulder,nape))

    colors = [ink,bronze,ink,navy,navy,navy,navy,navy,navy,navy,tide,reed,
              tide,ink,ink,gilt,ivory,ivory,pale,ink]
    for fn,n in ((point,count),(back,14)):
        cloth_panel(fn,len(colors),n,lambda i:colors[i%len(colors)],reverse=long)
    for u,r,c in [(.068,.096,bronze),(.751,.066,gilt)]:
        path = [back(u,i/14,.055) for i in range(14)]
        path.extend(point(u,i/count,.055) for i in range(count+1))
        geo.tube(path,r,c,'Bronze',5)

    # A narrow turned edge stitches the raised outer hem down to the
    # shoulder. The lining disappears below the claret wrap at the nape.
    def lining(fn,u,v):
        x,y,z=fn(0.,v)
        return x-2.26*u,y+side*1.31*u,z-2.61*u
    for fn,n in ((point,count),(back,14)):
        cloth_panel(lambda u,v:lining(fn,u,v),4,n,
                    lambda i:(ink,navy,tide,navy)[i%4],reverse=not long)

    # A reed bends in and out of the dark central stripe. Leave gaps on
    # both sides of the quill so the thread reads at portrait distance.
    def stitch(u,z):
        return point(u,(52.6-z)/span,.101)

    def stalk(z):
        return .318+.071*sin(.69*z)

    lo = 16 if long else 42
    geo.tube([stitch(stalk(i*.5),i*.5) for i in range(2*lo,106)],.052,gilt,'Silk',5)
    for j,z in enumerate(range(lo+1,51,3)):
        s = 1 if j%2 else -1
        _leaf(stitch,[(stalk(z),z),(.327+s*.077,z+.52),
                      (.317+s*.122,z+1.38),(.325+s*.103,z+2.23)],
              mist if s>0 else reed,.139)
        geo.ell(stitch(.315-s*.113,z+.71),(.093,.096,.142),gilt,'Silk',6,4)


def robe(tunic,cloth_panel):
    _wings(tunic)
    for s in (-1,1):
        _facing(tunic,cloth_panel,s)
        for k in range(3):
            # Ease the side seam into three darts below the underarm.
            def dart(u,v):
                a=s*(.60+u*.94+.05*k)
                z=21.+4.3*k+u*(9.6-.46*k)+1.8*sin(pi*u)+(v-.5)*2.3
                x,y,z=tunic(a,z)
                d=-.124+.49*sin(pi*u)*sin(pi*v)
                return x+d*cos(a),y+d*sin(a),z
            cloth_panel(dart,23,6,lambda i:geo.value(navy,(.48,.76,1.28,1.21,.82,.58)[i//23]),
                        reverse=s<0)

    # Bridge the hollow below the wrap with a bias-cut dark celadon
    # underbody. Both side seams and the point finish under the trim.
    ground=geo.colour("294949")
    def insert(u,v):
        z=40.6+14.1*v
        a=(2*u-1)*(.065+(z-40.6)*.053)
        x,y,z=tunic(a,z)
        d=.135+.245*_ease(41.,47.,z)+.74*_ease(49.,53.,z)
        return x+d*cos(a),y+d*sin(a),z
    cloth_panel(insert,28,24,lambda i:geo.value(ground,.94-.29*_ease(12.,24.,i//28)))
    # Three small jade frogs close the coat below the embroidered wing.
    for a,z in ((-.235,30.3),(-.32,25.48),(-.39,20.8)):
        def at(u,v,d=.28):
            x,y,w=tunic(a+u,z+v+1.7*u)
            return x+d*cos(a+u),y+d*sin(a+u),w
        for s in (-1,1):
            _line([at(s*u,v) for u,v in ((0,0),(.083,.42),(.158,.29),(.16,-.19),
                                          (.106,-.39),(.026,-.11))],
                  [.13,.165,.142,.142,.14,.09],reed)
        geo.ell(at(0,0),(.64,.81,.68),bronze,'Bronze',10,6)
        geo.ell(at(0,0,.67),(.43,.63,.49),jade,'Lacquer',10,6)

    _silk(0,len(geo.faces))
    # Roll the neckline down at centre front. Leave the nape, belt and
    # shoulder seams fixed. The same adjustment applies to the embroidery.
    for i,(x,y,z) in enumerate(geo.verts):
        centre = exp(-((y+.15)/6.7)**2)
        opening = _ease(1.,6.,x)*_ease(42.,54.,z)*centre
        pleat = _ease(15.,19.,z)*_ease(34.,25.,z)*_ease(.7,9.,abs(y))
        d = .59*pleat*(.28*sin(.81*z-.4*abs(y))+.074*cos(1.5*z-.52*abs(y)))
        geo.verts[i] = (x+.77*opening+x*d/13.,y*(1.+.04*opening+d/16.),z-6.54*opening)

    # Let the long panel run diagonally over the lining all the way
    # under the opposing ivory selvedge. Tuck the short tip beneath it.
    # Preserve the 46 x 14 grid on each side for the motion audit.
    seam = len(geo.verts)
    base._inner_revers()
    for i in range(seam,seam+46*14):
        x,y,z=geo.verts[i]
        row,col=divmod(i-seam,14)
        v=max(0.,(row-27)/18.)
        t=v*v*(2.-v)
        u=_ease(3.,13.,col)
        x+=t*(2.64-1.81*u)
        y+=t*(3.13+.91*u)
        z-=t*(2.02-.64*u)
        geo.verts[i]=(x,y,z)
    for i in range(seam+46*14,len(geo.verts)):
        x,y,z=geo.verts[i]
        tuck = .43*_ease(.35,-1.53,y)*_ease(7.19,8.52,x)
        turn = .73*min(0.,y)*_ease(6.23,7.83,x)
        geo.verts[i] = (x-tuck-1.82*_ease(7.86,10.66,x),y-turn,z)


def collar():
    first = len(geo.verts)
    base.collar()
    # Roll the two front ends of the seven horizontal yoke bands under
    # the wrap. Leave the outer scallops and the rear pendant in place.
    start=geo.verts.index((9.*cos(.95),12.*sin(.95),54.))
    for i in range(start,start+7*2*49):
        x,y,z=geo.verts[i]
        col=(i-start)%49
        edge=_ease(21.,14.,abs(y))*_ease(9.,0.,min(col,48-col))
        geo.verts[i]=(x-5.4*edge,y,z-3.5*edge)

    for i in range(first,len(geo.verts)):
        x,y,z = geo.verts[i]
        # Seat the wrap behind the facing, away from the gold clasp.
        fall = _ease(-8.,4.,x)*_ease(9.,14.,abs(y))*_ease(43.,51.,z)
        pad = _ease(2.,5.,x)*_ease(8.,11.,abs(y))*_ease(15.,11.,abs(y))*_ease(46.,50.,z)
        recess = .91*_ease(3.,6.,x)*_ease(10.,6.,abs(y))
        geo.verts[i]=(x-.48*fall-recess+.67*pad,y-.64*pad*_ease(1.,8.,y),z-.87*fall+.51*pad)


def tailor(s):
    base.tailor(s)
    for i,(x,y,z) in enumerate(geo.verts):
        # A flatter shoulder line, then a narrower fall to the arm guard.
        # Keep armhole clearance through rotations and hold the cuff.
        cap = _ease(34.,47.,z)
        spread = _ease(16.,25.,s*y)
        gather = _ease(24.,30.,z)*_ease(41.,34.,z)
        axis = s*(20.+2.*_ease(44.,25.,z))
        geo.verts[i] = (x*(1.-.043*gather+.041*cap),
                        y-.063*gather*(y-axis)+s*cap*(.53*spread-.14),
                        z+cap*(.28+1.21*spread)+.68*spread*_ease(27.,35.,z)*(1.-cap))
