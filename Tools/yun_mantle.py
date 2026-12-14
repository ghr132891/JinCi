"""Cloud mantle for Shen Ting, centimetres in the original bind pose."""
from math import sin, cos, pi, tau, exp
from pilgrim_shapes import value, ell, solid, tube
from jade_mantle import (
    ink, navy, storm, tide, reed, mist, pale, ivory, gilt, bronze, ochre,
    jade, red, _line, _leaf, _cuff,
    neckline, collar, flap, skirt,
)


def robe(tunic,cloth_panel):
    def stitch(a,z,d=.15):
        x,y,z=tunic(a,z)
        return x+d*cos(a),y+d*sin(a),z

    def fall(z):
        h=37.1-z
        return h*(.046+.000018*h*h)

    # The nearer lapel runs from the left clavicle to the right hip.
    # The ivory undercollar has a second, higher V at the throat.
    for side in (-1,1):
        full=side==1
        span=40.5 if full else 17.72
        def body(u,v,h=0):
            z=53.92-v*span
            w=8.91-1.83*v
            angle=side*(fall(z)+(u-.5)*w/(17.94-.46*v))
            shoulder=max(0,(z-49.48)/4.44)
            seam=1.33 if full else .68
            roll=.31*sin(pi*u)+.18*sin(3*pi*u)+.13*exp(-120*(u-.75)**2)
            d=seam+roll+h-max(0.,16.-z)*.57+2.24*shoulder**2
            x,y,z=stitch(angle,z,d)
            return x-1.49*shoulder**4, y-side*(4.03-1.61*u)*shoulder**2, z+1.08*u*shoulder**2
        def facing(u,v,h=0):
            # Continue the facing behind the scarf, bending away from the
            # neck. Keep a tangent through the join at the clavicle.
            if v>=0.:return body(u,v,h)
            x,y,z=body(u,0.,h)
            a,b,c=body(u,.41/span,h)
            p=((x,y,z),(x+2.33*(x-a),y+2.33*(y-b),z+2.33*(z-c)),
               (-1.2+4.4*u,-side*(13.1-5.27*u+h),54.+2.79*u),
               (-6.14+1.61*u,-side*(9.83-3.99*u+h),52.11+3.7*u))
            t=-v*span/6.
            return tuple(i*(1-t)**3+3*j*(1-t)**2*t+3*k*(1-t)*t*t+l*t**3 for i,j,k,l in zip(*p))
        colors=[ink,ochre,reed,tide,navy,navy,navy,navy,navy,navy,tide,
                reed,mist,reed,ink,gilt,reed,tide,navy,navy,pale,ink]
        n=46 if full else 20
        cloth_panel(facing,len(colors),n,lambda i:colors[i%len(colors)],reverse=full)
        cloth_panel(lambda u,v:facing(u,(v-1.)*6./span),len(colors),12,
                    lambda i:colors[i%len(colors)],reverse=full)
        for u,r,c in [(.048,.11,bronze),(.669,.06,gilt),(.954,.078,ochre)]:
            tube([facing(u,j*.5/span,.073) for j in range(-12,0)]+[facing(u,j/n,.073) for j in range(n+1)],r,c,'Bronze',5)
        # Fine interleaving willow stems with a central spine.
        def seed(u,v):return facing(u,v/n,.087)
        tube([seed(.292+.076*sin(i*pi/8),i*.5) for i in range(n*2+1)],.073,gilt,'Silk',5)
        for k in range(1,n-3,4):
            sign=1 if k%8==1 else -1
            _leaf(seed,[(.29-.058*sign,k),(.29+.039*sign,k+.69),
                       (.29+.099*sign,k+1.72),(.29+.113*sign,k+2.69)],mist,.149)
            ell(seed(.29-.089*sign,k+1.59),(.107,.116,.118),gilt,'Silk',6,4)

    # An ivory under-robe crosses higher than the blue outer layer. Shape
    # it on the same curved support and bury the ends beneath the facings.
    for s in (-1,1):
        def fold(u,v,d=0.):
            # One continuous strip. The inner edge turns at the back of
            # the neck and dips towards the sternum. The wider edge sits
            # under the red scarf. The free end rolls under the blue lapel.
            def front(z):
                angle=s*((46.71-z)*.088+(u-.5)*.388)
                end=min(1.,max(0.,(44.65-z+1.29*u)/2.24))
                depth=.418+.35*(s>0)+.106*sin(u*pi)-1.7*end*end-.36*(1-u)**3-.362*end*(s>0)-.08*end*(1.-u)
                return stitch(angle,z,depth+d)
            step=v*9
            if step>=4.:return front(51.62-(step-4.)*1.97)
            def upper(x,y,z,dx,dy,dz,a):
                f=d+.17*sin(u*pi)
                return x+u*dx+f*cos(a),-s*(y+u*dy+f*sin(a)),z+u*dz
            p=[upper(-10.04,.0,51.98,3.17,.0,5.94,pi),
               upper(-6.34,9.93,52.25,2.23,-4.46,5.87,2.18),
               upper(.58,11.27,52.48,-.44,-5.27,5.43,1.52),
               upper(5.48,9.63,52.18,-.84,-5.45,3.82,.81),
               front(51.62),front(49.65)]
            i=int(step)
            a=step-i
            def spline(w,x,y,z):
                return x+a*(y-w+a*(2*w-5*x+4*y-z+a*(3*x-3*y+z-w)))*.5
            return tuple(spline(*q) for q in zip(p[max(0,i-1)],*p[i:i+3]))
        colors=[ink,bronze,pale,ivory,ivory,ivory,ivory,ivory,pale,reed,ink]
        cloth_panel(fold,len(colors),54,lambda i:colors[i%len(colors)],reverse=s>0)
        for u,r,c in [(.088,.05,gilt),(.92,.052,navy)]:
            tube([fold(u,k/54,.036) for k in range(55)],r,c,'Silk',5)

    # Narrow round binding over the indigo undergarment.
    def binding(a,t):
        x,y,z=tunic(a,52.28+t*2.64-.41*cos(a))
        offset=.23+1.17*t+.099*sin(pi*t)
        return x+offset*cos(a),y+offset*sin(a),z
    solid([[binding(i*tau/72,t) for i in range(72)] for t in (0,.22,.34,.52,.86,1)],
          lambda i:[ink,tide,reed,navy,ink][i//72],'Silk',False)
    _cuff(lambda a:binding(a,1.),72,.149,ink,'Silk')

    # The sash pulls pleats toward one hip. Keep them below the piping.
    for side in (-1,1):
        for j in range(3):
            def fold(u,v):
                a=side*(.06+.13*j+u*(1.32-.13*j))
                z=14.64+1.62*j+u*(5.9+1.3*j)+1.63*sin(u*pi)
                span=.12+sin(u*pi)
                return stitch(a,z+span*(v-.5)*1.8,.062+span*(.22*sin(pi*v)-.042))
            cloth_panel(fold,18,4,lambda i:value(storm,(.35,.49,.68,.39)[i//18]),reverse=side<0)
            tube([fold(i/18,.57) for i in range(19)],
                 [.027+.045*sin(pi*i/18) for i in range(19)],tide,'Silk',5)

    # Side fasteners follow the outer fold, clear of the inner ivory edge.
    for a,z in ((-.27,30.3),(-.32,25.48),(-.39,20.8)):
        for s in (-1,1):
            loop=[(0,0),(.076,.45),(.138,.57),(.174,.12),(.138,-.34),(.061,-.32),(.03,.06)]
            _line([stitch(a+s*u,z+v+s*2.1*u,.31) for u,v in loop],
                  [.13,.16,.177,.15,.155,.127,.093],reed)
        ell(stitch(a,z,.36),(.61,.75,.69),bronze,'Bronze',11,6)
        ell(stitch(a,z,.71),(.44,.56,.48),jade,'Lacquer',11,6)
        ell(stitch(a-.012,z+.13,1.11),(.07,.12,.14),pale,'Lacquer',7,4)

    # Water reeds rise from the folded waist towards the lifted left arm.
    def sew(a,z):return stitch(-a,z,.185)
    _line([sew(a,z) for a,z in [(.91,22.8),(.632,27.3),(.61,31.51),(.69,35.46),(.56,38.68),(.61,41.7)]],
          [.033,.12,.13,.108,.083,.029],reed)
    for path,c,r in [
        ([(.76,25.1),(.84,27.63),(.97,30.1),(.95,33.15)],tide,.28),
        ([(.633,27.3),(.515,29.61),(.514,31.93),(.42,33.04)],reed,.226),
        ([(.618,31.4),(.713,32.84),(.88,34.4),(.91,37.62)],reed,.287),
        ([(.683,34.96),(.535,35.42),(.437,36.81),(.318,37.75)],mist,.195),
        ([(.614,37.44),(.709,39.26),(.86,40.12),(.953,41.69)],tide,.288),
        ([(.554,39.31),(.50,41.3),(.51,42.39),(.448,43.82)],mist,.179)]:
        _leaf(sew,path,c,r)
    for a,z in [(.31,38.5),(.75,36.3),(.57,42.52),(.433,34.43)]:
        ell(sew(a,z),(.121,.133,.174),gilt,'Silk',7,4)


def sleeve(s):
    # A single flared silk epaulette drapes from the neckline across the
    # shoulder. Lift the inner hem and let the outer end fall over the arm.
    n=72

    def fabric(a,t,h=0.):
        q=s*sin(a)
        drape=.34*cos(4*a)+.18*cos(6*a)+.27*q*cos(3*a)
        lip=44.23-4.38*q-1.12*q*q+drape
        arc=(max(0.,t-.43)/.57)**1.78*1.55
        fold=(.32*cos(7*a+t*1.44)+.22*sin(10*a-2*t)+.15*cos(4*a))*(1.-t)**2
        z=lip+(56.2-lip)*t-(1.24*q+.19)*sin(t*pi)*t
        z+=(56.2-lip)*(max(0.,(t-.66)/.34)**2)*(1-t)
        life=h+fold+.3*(1.-t)**3
        rx=(9.41+life)*cos(arc)
        ry=(8.42+life)*cos(arc)
        y=20.64-.73*t-.3*t*t
        return rx*cos(a),s*y+ry*sin(a),z+sin(arc)*h

    levels=[0,.023,.053,.082,.106,.135,.163,.187]+[.22+.78*i/20 for i in range(21)]
    colors=[ink,bronze,tide,reed,tide,navy,ink]
    def dye(i):
        row=i//n
        if row<len(colors): return colors[row]
        a=(i%n+.5)*tau/n
        return value(navy,1.+.18*cos(a*7+levels[row]*1.44)+.21*sin(a*5+levels[row]*3)**2)
    solid([[fabric(i*tau/n,t) for i in range(n)] for t in levels],dye,'Silk',False)
    for t,w,c in [(.011,.117,bronze),(.153,.063,gilt)]:
        _cuff(lambda a:fabric(a,t,.053),n,w,c,'Silk')

    # Embroider both faces with a long-winged white egret, extended neck,
    # russet crown, parallel primaries and a wind-drawn trailing plume.
    for side in (1,-1):
        def point(u,v,h=.118):
            a=(0 if side==1 else pi)+side*s*u
            return fabric(a,v,h)
        def line(path,w,c,h=.118):
            _line([point(*uv,h) for uv in path],w,c)
        line([(-.73,.264),(-.49,.294),(-.15,.239),(.18,.204),(.49,.234),
              (.73,.305),(.99,.318),(1.13,.271),(1.02,.245),(.96,.268)],
             [.032,.126,.108,.09,.132,.094,.127,.105,.093,.028],ochre)
        _leaf(point,[(-.17,.256),(.08,.268),(.37,.279),(.63,.337)],mist,.159)
        line([(-.57,.398),(-.442,.45),(-.35,.479),(-.215,.46),(.018,.382),(.18,.389)],
             [.022,.108,.196,.182,.173,.28],ivory)
        _leaf(point,[(.054,.382),(.23,.399),(.42,.417),(.805,.38)],pale,.418)
        line([(.44,.411),(.69,.382),(.91,.41),(1.09,.465)], [.178,.12,.103,.023],gilt)
        line([(.419,.388),(.66,.35),(.91,.358)], [.116,.085,.018],ochre)
        for j,c in enumerate((ivory,pale,mist,reed)):
            _leaf(point,[(.103+.072*j,.38),(.074+.11*j,.471),
                   (.165+.104*j,.607-.035*j),(.501+.082*j,.748-.064*j)],c,.262-.028*j)
        line([(.141,.401),(.021,.545),(.222,.721),(.584,.836)],
             [.062,.19,.119,.027],gilt)
        line([(.04,.404),(-.117,.564),(-.281,.607),(-.4,.603)],
             [.18,.26,.188,.024],mist)
        ell(point(-.346,.493,.23),(.127,.228,.146),red,'Silk',8,5)
        for a,t,r in ((-.533,.548,.16),(.762,.537,.173),(.841,.494,.114),(.977,.523,.088)):
            ell(point(a,t), (r,r,r),gilt,'Bronze',8,5)


def tailor(s):
    # Narrow the sleeve and embroidery as a unit, excluding the forearm.
    # Slope the cap down towards the outside and fit it under the scarf.
    import pilgrim_shapes as geo
    for i,(x,y,z) in enumerate(geo.verts):
        weight=min(1.,max(0.,(z-24.)/13.))
        weight=weight*weight*(3.-2.*weight)
        cap=min(1.,max(0.,(z-36.)/20.))
        offset=s*y-20.
        lift=cap*(1.88+.143*offset)
        geo.verts[i]=(x*(1.-weight*.118),y-s*weight*(.67+.118*offset),z-lift)
