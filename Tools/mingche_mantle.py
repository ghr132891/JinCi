"""Mingche. Crossed charcoal wool, slub-linen revers and a short rain cape.

All patterns use the original bind pose in cm. Keep the two separate throat
returns, but replace the breast motifs, pearl border and layered pauldrons.
"""
from math import sin, cos, exp, pi, tau, atan2
import pilgrim_shapes as geo
import huaijin_mantle as base
from qingheng_mantle import neckline, skirt, flap, tailor as fit_sleeve
from lan_mantle import _ease

ink, midnight, slate, rain, flax, smoke, welt, ash, seal = map(
    geo.colour, '192129 253341 344659 536777 A1AA9E 485254 363231 839291 774D38'.split())


def robe(tunic, cloth_panel):
    # Undercoat with bias creases radiating from the sash.
    for i in range(len(geo.paints)):
        geo.paints[i] = (slate,'Silk')
    for s in (-1,1):
        long=s==1
        length=39.4 if long else 15.6
        rows=62 if long else 29

        def lapel(u,v,h=0.):
            z=52.6-length*v
            shoulder=_ease(46.,54.,z)
            a=s*((u-.5)*(.523-.079*v+.06*shoulder)-.052*(z-40.6)-.081*shoulder)
            x,y,z=tunic(a,z)
            end=_ease(16.7,13.3,z) if long else _ease(41.6,38.91,z+(.5-u)*2.41)
            roll=.237*sin(pi*u)+.139*sin(3*pi*u)+.11*cos(6*pi*u+.91*sin(8*v))
            roll+=.18*exp(-((u-.79)/.062)**2)
            d=(1.084 if long else .495)+roll+h+(.28+.4*u)*shoulder-1.85*end
            return x+d*cos(a),y+d*sin(a)-s*1.4*shoulder,z+(-1.08+2.*u)*shoulder

        dyes=[ink,smoke,midnight,midnight,ink,midnight,slate,slate,midnight,midnight,
              midnight,ink,ink,smoke,smoke,slate,ink,rain,ash,slate,slate,ink]
        cloth_panel(lapel,len(dyes),rows,lambda i:dyes[i%len(dyes)],reverse=long)
        for u,r,c in ((.092,.077,slate),(.619,.097,ink),(.858,.072,ash)):
            geo.tube([lapel(u,k/rows,.038) for k in range(rows+1)],r,c,'Silk',5)
        # Discontinuous running stitch inside the rolled linen band.
        for j in range(6,rows-3):
            geo.tube([lapel(.813+.013*f,(j+f)/rows,.119) for f in (0.,.24,.47)],
                     [.028,.058,.027],flax,'Silk',5)
        # Overlapping bias tucks, ending under the wrap.
        for j in range(4):
            def tuck(u,v):
                a=s*(.246+.983*u+.047*j)
                z=17.66+j*5.36+8.51*u+3.15*sin(pi*u)+4.27*v
                x,y,z=tunic(a,z)
                d=-.24+(.63+.2*sin(3*u+j))*sin(pi*u)*sin(pi*v)**1.3
                return x+d*cos(a),y+d*sin(a),z
            cloth_panel(tuck,28,9,lambda i:geo.value(slate,.57+.61*sin(pi*(i//28)/9)),reverse=s<0)

    # A kerchief panel fills the underlap between the throat and tunic.
    def modesty(u,v):
        z=39.5+13.7*v
        angle=(u-.5)*(.46+1.02*v)
        x,y,z=tunic(angle,z)
        reach=.24+.88*v+.125*cos(3.*pi*v+1.5*u)
        return x+reach*cos(angle),y+reach*sin(angle),z
    cloth_panel(modesty,27,23,lambda i:geo.value(smoke,.74+.18*sin((i//27)*.86)))

    # Twin knotted frogs with a crossed linen keeper on the wearer's right.
    for a,z in ((-.157,33.35),(-.238,28.55),(-.332,23.74)):
        def cord(u,v,h):
            q=a+.066*u
            x,y,w=tunic(q,z+v+.17*u)
            return x+h*cos(q),y+h*sin(q),w
        for side in (-1,1):
            path=[cord(u*side,v*side,h) for u,v,h in
                  ((.08,.18,.58),(.91,.43,.47),(1.86,.54,.39),
                   (2.24,.19,.31),(1.87,-.15,.39),(.81,-.19,.49),(.09,.03,.53))]
            geo.smooth(path,[.122,.17,.192,.161,.147,.155,.125],rain,'Silk',6,3)
            geo.tube([cord(1.39*side,v,h) for v,h in ((-.29,.33),(.05,.68),(.59,.39))],
                     [.072,.106,.085],ash,'Silk',5)
        geo.ell(cord(0.,0.,.57),(.474,.742,.467),seal,'Silk',12,7)
        for side in (-1,1):
            geo.smooth([cord(side*.26,v,h) for v,h in
                        ((-.4,.47),(-.26,.927),(.12,1.03),(.38,.746),(.27,.41))],
                       .067,flax,'Silk',5,2)

    for i,(x,y,z) in enumerate(geo.verts):
        front=_ease(1.,6.,x)*_ease(42.,54.,z)*exp(-((y+.15)/6.7)**2)
        slack=_ease(15.,21.,z)*_ease(41.,29.,z)
        q=z-.392*abs(y)-.19*y+.35*sin(.41*x)
        d=slack*(.37*sin(.94*q)+.146*sin(1.657*q+.24*y))
        geo.verts[i]=(x+.77*front+x*d/13.,y*(1.+.04*front+d/16.),z-6.54*front)

    # Preserve the audited fold boundaries at the throat.
    first=len(geo.paints)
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
    facing=[ink,ink,slate,rain,flax,ash,smoke,slate,midnight,slate,midnight,rain,ink]
    for i in range(first,len(geo.paints)):
        geo.paints[i]=(facing[(i-first)%13],'Silk')


def collar():
    # A folded, asymmetrical travel cape. High behind the neck, hanging
    # farther down the back and closing at the upper breast on one side.
    def cloth(u,t,h=0.):
        a=.43+(tau-.945)*u
        back=(1.-cos(a))*.5
        gather=exp(-(u/.08)**2)+exp(-((1.-u)/.089)**2)
        end=(1.-_ease(0.,.064,min(u,1.-u)))
        # Follow the cap of the arm. Length and flare fall off at the
        # throat so both ends of the cape roll under the lapels.
        shoulder=sin(a)**4
        fold=cos(11.4*t+.74*sin(3*a+.8*t)+.28*cos(5*a))
        lift=.278*fold+.124*sin(18.*t+1.33*cos(3.*a))
        edge=44.41-9.62*back+1.65*sin(a)+.52*cos(5*a)-.23*sin(11*a)
        rim=55.28+2.13*back-6.31*gather+.37*sin(3*a)
        z=edge+(rim-edge)*t+.42*sin(3*a+4.1*t)*sin(pi*t)
        z+=shoulder*(2.58*max(0.,sin(pi*t))**1.52-1.11*(1.-t)**2)
        roll=lift+.79*sin(pi*t)-5.51*t**3+(.24+.13*cos(a))*sin(7*a+.51*t)+h
        x=(15.68+roll+1.55*back+1.77*shoulder*(1.-t))*cos(a)
        y=(21.9+roll-6.32*t+1.27*cos(2*a)+6.32*shoulder*(1.-t*t))*sin(a)
        return x-.38*gather-2.64*end,y*(1.-.057*end),z-.49*end

    def strip(low,high,depth,colors):
        n,m=112,len(colors)
        rows=[]
        for j in range(m+1):
            v=j/m
            line=[]
            for i in range(n+1):
                u=i/n
                t=low+(high-low)*v
                if depth:
                    t+=.036*sin(7.*u+.4)*sin(pi*u)*(1.-.78*v)
                h=depth*(.66+.56*sin(pi*v))-.22*(depth>0 and j==m)
                line.append(cloth(u,t,h))
            rows.extend(line)
        faces=[]
        for j in range(m):
            for i in range(n):
                k=j*(n+1)+i
                faces.append((k,k+1,k+n+2,k+n+1))
        def yarn(i):
            k=i%n
            return geo.value(colors[i//n],.86+.12*sin(.27*k+2.03*(i//n))+.055*cos(1.32*k))
        geo.add(rows,faces,yarn,'Silk')
    strip(0.,1.,0.,[ink,smoke,rain,slate]+[midnight]*20+[slate,smoke,slate,smoke])
    strip(.273,.704,.317,[midnight,slate,rain,slate]+[slate]*6+[midnight])
    strip(.701,.977,.26,[slate,smoke,rain]+[slate]*7+[slate,smoke])
    for t,h,r,c in ((.01,.02,.128,ink),(.277,.319,.096,rain),(.981,.064,.177,smoke)):
        geo.tube([cloth(i/112,t,h) for i in range(113)],r,c,'Silk',6)
    # Saddle stitches threaded around the hem. Taper the ends of each
    # stitch into the cloth instead of leaving a continuous bright stripe.
    for i in range(3,157):
        geo.tube([cloth((i+v)/160,.081+.021*v,h) for v,h in
                  ((0.,-.059),(.145,.072),(.42,.092),(.603,-.063))],
                 [.035,.085,.079,.033],ash,'Silk',5)

    # Turn the cape over the clavicle and back into the garment. Both
    # free front ends return to the breast behind the knotted toggle.
    for side in (0,1):
        hem=[cloth(i/112,side) for i in range(113)]
        front=[cloth(side,i/28) for i in range(29)]
        for top,line in ((True,hem),(False,front)):
            m=len(line)
            rows=[]
            for j in range(7):
                v=j/6.
                for x,y,z in line:
                    gain=1.-(.322 if top else .209)*v
                    lift=(.31*sin(2*pi*v)-2.51*v) if side else -.23*sin(pi*v)+1.37*v
                    rows.append((x*gain,y*gain,z+(lift if top else -.71*v)))
            faces=[(k,k+1,k+m+1,k+m) for j in range(6)
                   for k in range(j*m,(j+1)*m-1)]
            geo.add(rows,faces,lambda i:smoke if i//(m-1)==0 else midnight,'Silk')

    # A flat knotted textile toggle. Keep the tails against the wrap.
    p=cloth(.055,.49,.53)
    def tie(u,v,d):
        x,y,z=p
        return x-.68*u+.73*d,y+.73*u+.68*d,z+v-.28*u
    for s in (-1,1):
        geo.smooth([tie(u*s,v*s,h) for u,v,h in
                    ((0,0,.16),(1.33,.52,.23),(2.01,.21,.1),(1.64,-.48,.04),(.09,-.16,.31))],
                   [.185,.2,.186,.199,.15],seal,'Silk',6,3)
        geo.smooth([tie(.15*s,.22,.37),tie(.78*s,-1.22,.29),
                    tie(1.06*s,-2.14,.17),tie(.74*s,-3.06-.35*s,.06)],
                   [.18,.156,.161,.124],ash,'Silk',6,3)
    geo.ell(tie(0,0,.23),(.58,.59,.68),seal,'Silk',10,6)


def sleeve(s):
    # Soft gathered sleeves. The rolled cuff follows the existing 42
    # meridians. No second armour shell or rigid embroidery above it.
    base._turnback()


def tailor(s):
    fit_sleeve(s)
    for i,(x,y,z) in enumerate(geo.verts):
        axis=20.+2.*_ease(44.,25.,z)
        side=s*y-axis
        a=atan2(side,x)
        cap=_ease(37.,51.,z)
        body=_ease(26.,32.,z)*_ease(51.,42.,z)
        fold=(.312*sin(5*a+.42*z)+.158*sin(9*a-.24*z)+.132*cos(3*a+.98*z))*body
        fall=cap*(1.17+1.81*_ease(-4.,6.,side))
        geo.verts[i]=(x+fold*cos(a),y+s*fold*sin(a),z-fall+.31*fold)
    def dye(i):
        if i<42*48:
            k=i//42
            return geo.value(slate,.7+.083*cos(k*.58)+.081*sin(i%42*1.35))
        return (ink,smoke,slate,rain,slate,midnight,ink,smoke)[(i//42)%8]
    for i in range(len(geo.paints)):
        geo.paints[i]=(dye(i),'Silk')
