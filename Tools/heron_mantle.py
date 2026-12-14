"""Shen Ting's crossed vermilion scarf and overlapping spring-water spaulders.

Coordinates are in cm in the common pilgrim bind pose. The collar belongs
to Chest and each stack of plates to the corresponding upper sleeve.
"""
from math import sin, cos, tau, pi, exp
from pilgrim_shapes import colour, value, ell, solid, tube, smooth

oxblood, madder, russet, thread, jade, foam, ivory, gold, bronze, ink, lake, deep = map(
    colour, '591922 AF3224 832728 E88D55 218778 8AD5BA EBD9B9 DFB971 B4814D 0D2031 18525A 233D52'.split())


# The tunic is tucked into the standing collar. The front of the neck
# crosses its silhouette just below the chin, leaving room for movement.
def neckline(coat):
    coat[-2:]=[(54.27,4.61,5.97),(56,3.49,4.26)]


def robe(tunic,cloth_panel):
    """Crossed facings, woven reeds and loop closures, all on Chest."""
    silk,shale,spruce,river,sky,shadow,glint=map(colour,
        'DED5AF 223F51 194354 347678 70A8A2 102438 AB9060'.split())

    def stitch(a,z,d=.15):
        x,y,z=tunic(a,z)
        return x+d*cos(a),y+d*sin(a),z

    # Fit both lapels to the same curved robe. The short underlap stops
    # inside the other facing so the crossover has no detached lower edge.
    for s in (-1,1):
        full=s==1
        length=36.95 if full else 15.64
        def lapel(u,v,h=0):
            z=51.4-v*length
            w=(u-.5)*(6.52-.92*v)
            dz=35.64-z
            a=dz*(.048+.000026*dz*dz)*s+w/17
            r=(1.18 if full else .522)+.167*cos(.98*w)+h
            r-=max(0,z-47.8)*.163+max(0.,15.2-z)*.93
            return stitch(a,z,r)
        n=44 if full else 20
        colors=[shadow,glint,sky,river,spruce,shadow,shadow,shadow,shadow,shadow,
                shadow,spruce,river,silk,silk,silk,shale]
        if not full:
            colors=colors[::-1]
        cloth_panel(lapel,len(colors),n,lambda i:colors[i%len(colors)],reverse=True)
        for w in (.057,.942):
            tube([lapel(w,k/n,.04) for k in range(n+1)],.092,bronze,'Bronze',6)
        # A continuous rising wave frames pairs of leaves in the brocade.
        tube([lapel(.468+.112*sin(i*pi/8),i/(n*2),.06) for i in range(n*2+1)],
             .067,glint,'Silk',5)
        for i in range(2,n-1,4):
            q=-1 if (i//4)%2 else 1
            tube([lapel(u,(i+v)/n,.064) for u,v in
                  [(.468-q*.095,-.85),(.468-q*.055,-.39),(.468+q*.048,.22),
                   (.468+q*.103,.76),(.468+q*.098,1.28)]],
                 [.021,.067,.116,.094,.022],sky,'Silk',5)

    # Subtle diagonal folds lift out of the waistband. Ink-coloured
    # welts and pale thread only line the outer face of a fold.
    for side in (-1,1):
        for j in range(3):
            def fold(u,v):
                a=side*(.21+.14*j+u*(1.28-j*.14))
                z=15.04+2.6*j+u*(7.4+1.25*j)+1.23*sin(u*pi)
                span=.22+sin(u*pi)
                return stitch(a,z+span*(v-.5)*2.14,.035+span*(.19*sin(pi*v)-.041))
            cloth_panel(fold,14,4,lambda i:value(shale,(.36,.49,.65,.46)[i//14]),reverse=side<0)
            tube([fold(i/14,.55) for i in range(15)],
                 [.023+.047*sin(pi*i/14) for i in range(15)],spruce,'Silk',5)
    # Three frog closures laid on the wearer’s right. Rounded ends
    # are sewn to the same curved surface so they turn with the ribs.
    for i in range(3):
        z0=20.6+5.17*i
        a0=-.37-.05*i
        for d in (-1,1):
            path=[(0,0),(.067,.49),(.15,.62),(.182,.07),(.142,-.38),(.083,-.37),(.049,.12)]
            smooth([stitch(a0+d*u,z0+v+d*u*2.3,.24) for u,v in path],
                   [.125,.165,.165,.15,.13,.118,.075],spruce,'Silk',5,3)
        ell(stitch(a0,z0,.26),(.57,.64,.59),bronze,'Bronze',10,6)
        ell(stitch(a0,z0,.64),(.37,.42,.39),jade,'Lacquer',9,5)
    # Tonal spray of narrow leaves embroidered on the open breast.
    def embroider(path,c,w):
        smooth([stitch(-a,z,.13) for a,z in path],w,c,'Silk',5,3)
    embroider([(.92,28.9),(.66,32.3),(.51,36.1),(.55,39.2),(.76,42.)],
              spruce,[.05,.1,.13,.09,.027])
    for path,c in [
        ([(.64,32.9),(.61,34.1),(.74,36.85),(.77,38.92)],river),
        ([(.52,35.7),(.42,36.56),(.37,38.66),(.26,39.86)],river),
        ([(.54,38.5),(.65,39.5),(.91,40.2),(1.01,41.6)],spruce),
        ([(.59,39.6),(.58,41.2),(.64,42.4),(.61,44.1)],spruce),
        ([(.76,30.45),(.89,32.01),(.99,34.25),(.92,36.68)],spruce)]:
        embroider(path,c,[.026,.125,.203,.026])
    for a,z in [(.8,39.3),(.31,40.05),(.74,42.69)]:
        ell(stitch(-a,z,.11),(.16,.17,.21),glint,'Silk',7,4)


def collar():
    # Tuck the scarf under the jaw at the front and gather at the right
    # clavicle. Both the ridges and the needlework follow the same surface.
    def wrap(a,t,lift=0):
        front=.5+.5*cos(a)
        pinch=exp(7*(cos(a-.68)-1))
        z0=47.84+2.35*sin(a+.12)-3.10*cos(a)+2.31*pinch
        z1=57.13-7.47*front**3+1.56*sin(a+.31)+1.76*pinch
        z=z0+(z1-z0)*t+.32*sin(3*a+3.8*t)
        phase=t*15.9+.98*sin(3*t+a)+1.3*cos(2*a+.82)
        pleat=(.46*cos(phase)+.15*sin(phase*2)+.19*sin(4*a+t*12))*(1-.58*pinch)
        r=1.16*sin(pi*t)-2.75*t*t+pleat+.27*sin(3*a-t)+lift
        # The staggered lower hem must clear the widest part of the chest
        # on the low side, and disappear *under* the two upper plates.
        ease=max(0,min(1,(50.7-z)/5.9))
        return ((15.88+r-.48*t)*cos(a),(16.36+r-1.93*t+4.03*ease)*sin(a),z)

    n=96
    def tone(i):
        a=tau*(i%n+.5)/n
        t=(i//n+.5)/32
        k=.795+.225*cos(t*15.9+.98*sin(3*t+a)+1.3*cos(2*a+.82))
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
    # Two nested facings climb alongside the neck. The upper rim
    # dips in front to reveal the throat and is tucked under at the back.
    def inner(a,t,depth=0):
        v=max(0.,cos(a))
        h=56.37-3.2*v**5-.28*sin(2*a)
        k=.53*sin(pi*t)+depth-3.38*(1-t)**4
        return ((14.31-(7.28-2.81*v)*t+k)*cos(a),
                (17.23-(9.13-2.21*v)*t+k)*sin(a),
                47.22+(h-47.22)*t)
    def edge(i):
        return [ink,lake,lake,jade,ivory,ivory,ivory,ivory,gold,ink][i//72]
    solid([[inner(i*tau/72,t) for i in range(72)]
           for t in (0,.12,.2,.45,.64,.69,.753,.81,.876,.932,1)],edge,'Silk',False)
    tube([inner(i*tau/72,1) for i in range(73)],.159,deep,'Silk',6,True)
    tube([inner(i*tau/72,.546,.04) for i in range(73)],.102,jade,'Silk',6,True)
    for s in (-1,1):
        smooth([inner(s*a,t,.085) for a,t in
                [(-.04,.53),(.208,.66),(.53,.77),(.86,.90),(1.11,.92)]],
               [.14,.12,.111,.092,.04],deep,'Silk',5)
    # Openwork knot clasp. A pale stone hangs at the tip of the bezel.
    x,y,z=wrap(.691,.51,.55)
    def at(u,v,h=0):
        return (x-.636*u+.771*h,y+.771*u+.636*h,z+v)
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
    # The upper plate follows the slope of the deltoid. Both lower
    # plates taper under it and their hems fall slightly towards the arm.
    n=56
    for layer in range(3):
        def point(a,t,h=0):
            q=s*sin(a)
            high=(layer==2)
            lobe=(.31+.12*layer)*cos(4*a)+.27*cos(8*a)
            hem=(38.16,42.29,46.47)[layer]+lobe+(.28+.18*layer)*q*q-.84*q
            if high:
                theta=t*1.545
                dr=cos(theta)
                z=hem+(55.91-hem)*sin(theta)
                lift=(.39*sin(2*theta)+.08*cos(4*a)*sin(2*theta))
                rx=9.91*dr+lift
                ry=9.91*dr+lift
                cy=20.02+.41*dr-.49*sin(2*theta)
                z+=h*sin(theta)
                h*=dr
            else:
                z=hem+(44.44+layer*4.55-hem)*t
                flare=.41*(1-t)**4+.145*sin(t*pi)
                rx=9.12+.32*layer+flare-.83*t
                ry=8.38+.48*layer+flare-1.12*t
                cy=20.86-.86*t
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
            ell((0,s*20.05,55.88),(.56,.65,.17),gold,'Bronze',12,5)
        for t,r,c in [(.026,.164,bronze),(.091,.083,gold)]:
            path=loop(t,.04)
            tube(path+[path[0]],r,c,'Bronze',6,True)
        if layer==0:
            for j in range(2):
                tube([point(i*tau/96,.327+.143*j+.08*sin(i*tau/12),.066)
                      for i in range(97)],.081,jade if j else lake,'Silk',5,True)
        elif layer==1:
            for i in range(10):
                a=tau*i/10
                ell(point(a,.355,.1),(.325,.325,.325),gold,'Bronze',8,5)
                for sign in (-1,1):
                    tube([point(a+sign*.31*u,.354+.199*sin(u*pi/2)**2,.078)
                          for u in (.18,.33,.5,.67,.83,1)],.089,bronze,'Bronze',5)
        else:
            # A pearl between two branching ripples faces both the player
            # and the rear chase camera. Chasing follows the curved dome.
            for side in (1,-1):
                def relief(u,v,lift=.09):
                    return point((0 if side==1 else pi)+side*s*(.098+u),v,lift)
                ell(relief(0,.269,.14),(.48,.73,1.04),jade,'Lacquer',12,7)
                for sign in (-1,1):
                    smooth([relief(sign*u,v,.16) for u,v in
                            [(0,.126),(.108,.221),(.095,.31),(.054,.371),(0,.493)]],
                           [.05,.13,.16,.12,.034],gold,'Bronze',6,3)
                    smooth([relief(sign*u,v) for u,v in
                            [(.068,.333),(.24,.407),(.524,.368),(.73,.403),(.841,.338),(.763,.265),(.646,.284),(.68,.331)]],
                           [.035,.136,.102,.131,.1,.081,.063,.032],bronze,'Bronze',6,3)
                    smooth([relief(sign*u,v) for u,v in
                            [(.11,.192),(.25,.29),(.42,.26),(.675,.198),(.99,.223),(1.32,.451)]],
                           [.04,.12,.11,.15,.11,.038],gold,'Bronze',5,3)
                    smooth([relief(sign*u,v) for u,v in
                            [(.202,.177),(.298,.222),(.47,.189),(.544,.163)]],
                           [.025,.108,.09,.025],foam,'Lacquer',5,3)
                    ell(relief(sign*.457,.472),(.26,.29,.26),gold,'Bronze',8,5)
