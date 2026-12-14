"""Shen Ting's crossed vermilion scarf and overlapping spring-water spaulders.

Coordinates are in cm in the common pilgrim bind pose. The collar belongs
to Chest and each stack of plates to the corresponding upper sleeve.
"""
from math import sin, cos, tau, pi, exp
from pilgrim_shapes import colour, value, ell, solid, tube, smooth

oxblood, madder, russet, thread, jade, foam, ivory, gold, bronze, ink, lake, deep = map(
    colour, '591922 A4322B 762129 E88D55 218778 8AD5BA EBD9B9 EBC27E B97743 102031 17515C 213950'.split())


def collar():
    # Tuck the scarf under the jaw at the front and gather at the right
    # clavicle. Both the ridges and the needlework follow the same surface.
    def wrap(a,t,lift=0):
        front=.5+.5*cos(a)
        pinch=exp(7*(cos(a-.68)-1))
        z0=47.1+1.87*sin(a+.14)-2.69*cos(a)+2.9*pinch
        z1=57.3-4.32*front**3-.88*sin(a+.24)+1.5*pinch
        z=z0+(z1-z0)*t+.32*sin(3*a+3.8*t)
        phase=t*15.9+.98*sin(3*t+a)+1.3*cos(2*a+.82)
        pleat=(.51*cos(phase)+.12*sin(phase*2)+.11*sin(4*a+t*12))*(1-.58*pinch)
        r=1.31*sin(pi*t)-4.42*t*t+pleat+.27*sin(3*a-t)+lift
        # The staggered lower hem must clear the widest part of the chest
        # on the low side, and disappear *under* the two upper plates.
        ease=max(0,min(1,(50.7-z)/5.9))
        return ((15.74+r-.94*t)*cos(a),(16.76+r-2.2*t+3.42*ease)*sin(a),z)

    n=96
    def tone(i):
        a=tau*(i%n+.5)/n
        t=(i//n+.5)/32
        k=.81+.185*cos(t*15.9+.98*sin(3*t+a)+1.3*cos(2*a+.82))
        return value(madder,k) if .08<t<.92 else russet
    def ring(t,h=0):
        return [wrap(i*tau/n,t,h) for i in range(n)]
    solid([ring(i/32) for i in range(33)],tone,'Silk',False)
    for k in (0,1):
        turn=1-2*k
        lining=[]
        for j in range(7):
            u=j/6
            lining.append([(x,y,z+turn*(1.76*u-.37*sin(2*pi*u)))
                           for x,y,z in ring(k,-u*(6.76 if k else 4.45))])
        solid(lining if k else lining[::-1],oxblood,'Silk',False)
        for t,r,c in [(k,.17,oxblood),(k+.063*turn,.063,thread)]:
            path=ring(t,.055)
            tube(path+[path[0]],r,c,'Silk',6,True)
        for i in range(59):
            tube([wrap((i+u)*tau/59,k+.103*turn,.068) for u in (0,.35,.7)],.053,gold,'Silk',5)
    # Ivory standing collar cut away in a V under the chin.
    def inner(a,t):
        v=max(0,cos(a))**6
        h=57.14-2.85*v-.27*sin(2*a)
        return ((11.72-(4.67-1.46*v)*t)*cos(a),(15.54-(7.55-2.2*v)*t)*sin(a),50.1+(h-50.1)*t)
    solid([[inner(i*tau/64,j/5) for i in range(64)] for j in range(6)],ivory,'Silk',False)
    tube([inner(i*tau/64,1) for i in range(65)],.135,ink,'Silk',6,True)
    # Openwork knot clasp. A pale stone hangs at the tip of the bezel.
    x,y,z=wrap(.62,.51,.55)
    def at(u,v,h=0):
        return (x-.57*u+.82*h,y+.82*u+.57*h,z+v)
    ell(at(0,0),(.94,1.41,1.74),bronze,'Bronze',16,9)
    ell(at(0,0,.61),(.89,.94,1.41),jade,'Lacquer',16,8)
    for s in (-1,1):
        smooth([at(s*u,v,.57) for u,v in [(0,2.42),(.51,1.48),(1.4,.03),(1.09,-1.06),(0,-1.93)]],
               [.045,.14,.2,.14,.06],gold,'Bronze',6)
        smooth([at(s*u,v,.33) for u,v in [(1.23,.22),(2.42,1.11),(2.21,.11),(1.1,-.91)]],
               [.12,.13,.11,.08],bronze,'Bronze',5)
    ell(at(0,-2.15,.65),(.35,.35,.49),foam,'Lacquer',10,6)
    # Keep the old tie point for the two animated ribbon tails.
    ell((-11,-7,53.7),(4.83,5.7,4.5),madder)
    ell((-14,-9,54.1),(2.2,2.9,2.61),bronze,'Bronze')


def sleeve(s):
    # Curved hems rise towards the outside, where the top lip flares
    # upwards. A narrow rolled edge casts a shadow on the next lame.
    n=56
    for layer in range(3):
        def point(a,t,h=0):
            q=s*sin(a)
            high=(layer==2)
            lobe=(.43+.17*layer)*cos(6*a)
            hem=(37.95,42.37,46.95)[layer]+lobe+(.99+.51*layer)*q*q+.94*q
            if high:
                theta=t*1.545
                dr=cos(theta)
                z=hem+(56.25-hem)*sin(theta)
                lift=(.52*sin(2*theta)+.18*cos(6*a)*sin(2*theta))
                rx=10.4*dr+lift
                ry=11.34*dr+lift
                cy=20.02+1.18*dr
                z+=h*sin(theta)
                h*=dr
            else:
                z=hem+(47.4+layer*4.7-hem)*t
                flare=.86*(1-t)**4+.24*sin(t*pi)
                rx=9.14+.49*layer+flare-.82*t
                ry=8.43+.59*layer+flare-.79*t
                cy=21.3-.5*t
            return ((rx+h)*cos(a),s*cy+(ry+h)*sin(a),z)
        def loop(t,h=0):
            return [point(i*tau/n,t,h) for i in range(n)]
        def tone(i):
            row=i//n
            if row<2:return ink
            a=(i%n+.5)*tau/n
            base=(deep,lake,deep)[layer]
            return value(base,.78+.28*sin(3*a)**2+.1*cos(6*a+row*.37))
        rings=[loop(0,-1.4),loop(0,-.26),loop(.017)]
        rings.extend(loop(.036+.964*j/10) for j in range(11))
        solid(rings,tone,'Lacquer',False)
        if layer==2:
            # Cap the tiny opening at the top of the dome.
            ell((0,s*20.05,56.22),(.56,.65,.17),gold,'Bronze',12,5)
        for t,r,c in [(.026,.22,bronze),(.085,.093,gold)]:
            path=loop(t,.04)
            tube(path+[path[0]],r,c,'Bronze',6,True)
        if layer==0:
            for j in range(2):
                tube([point(i*tau/96,.24+.132*j+.064*sin(i*tau/12),.066)
                      for i in range(97)],.084,foam if j else jade,'Silk',5,True)
        elif layer==1:
            for i in range(10):
                a=tau*i/10
                ell(point(a,.268,.1),(.41,.41,.41),gold,'Bronze',8,5)
                for sign in (-1,1):
                    tube([point(a+sign*.31*u,.255+.17*sin(u*pi/2)**2,.078)
                          for u in (.18,.33,.5,.67,.83,1)],.089,bronze,'Bronze',5)
        else:
            # A pearl between two branching ripples faces both the player
            # and the rear chase camera. Chasing follows the curved dome.
            for side in (1,-1):
                def relief(u,v,lift=.09):
                    return point((0 if side==1 else pi)+side*s*(.108+u),v,lift)
                ell(relief(0,.269,.14),(.48,.88,1.07),jade,'Lacquer',12,7)
                for sign in (-1,1):
                    smooth([relief(sign*u,v,.16) for u,v in
                            [(0,.126),(.108,.221),(.095,.31),(.054,.371),(0,.493)]],
                           [.05,.13,.16,.12,.034],gold,'Bronze',6,3)
                    smooth([relief(sign*u,v) for u,v in
                            [(.068,.333),(.24,.407),(.524,.368),(.73,.403),(.841,.338),(.763,.265),(.646,.284),(.68,.331)]],
                           [.052,.16,.12,.15,.12,.11,.09,.037],bronze,'Bronze',6,3)
                    smooth([relief(sign*u,v) for u,v in
                            [(.11,.192),(.25,.29),(.42,.26),(.675,.198),(.99,.223),(1.26,.383)]],
                           [.04,.12,.11,.15,.11,.038],gold,'Bronze',5,3)
                    smooth([relief(sign*u,v) for u,v in
                            [(.202,.177),(.298,.222),(.47,.189),(.544,.163)]],
                           [.025,.108,.09,.025],foam,'Lacquer',5,3)
                    ell(relief(sign*.457,.472),(.26,.29,.26),gold,'Bronze',8,5)
