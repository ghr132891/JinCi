"""Shen Ting's spring robe. Coordinates in cm before the FBX reflection.

All seams follow the sampled cloth. Thigh inlays use the thigh surface,
and the short front and back apron inlays share the waist's skin weights.
"""
from math import sin, cos, pi, tau, exp
from pilgrim_shapes import add, colour, ell, smooth, solid, tube, value

ink, navy, storm, tide, reed, mist, pale, ivory, gilt, bronze, ochre, jade, jade_light, wine, red, thread = map(
    colour, '0C1E2D 183246 244251 144958 317679 70A49E ACD1BC E9DFBE DDB97B B58954 A68150 167E72 5AC3A2 5E1720 A83227 D5844F'.split())


def _line(p,w,c,material='Silk'):
    smooth(p,w,c,material,5,3)


def _leaf(fn,path,c,r=.25):
    # A satin stitch widens in the middle and tapers into the next.
    _line([fn(*p) for p in path],[.034,r*.84,r,.026],c)


def _cuff(fn,n,r,c,material='Bronze'):
    path=[fn(tau*i/n) for i in range(n)]
    tube(path+[path[0]],r,c,material,6,True)


def neckline(coat):
    # Flatten the upper front beneath the crossed facings. The back
    # still supports the drape and its two articulated ends.
    coat[-2:]=[(53.64,6.37,8.13),(55.42,4.12,4.82),(57.,3.55,3.96)]


def robe(tunic,cloth_panel):
    def stitch(a,z,d=.15):
        x,y,z=tunic(a,z)
        return x+d*cos(a),y+d*sin(a),z

    def fall(z):
        h=38.55-z
        return h*(.046+.000018*h*h)

    # The nearer lapel runs from the left clavicle to the right hip.
    # The ivory undercollar has a second, higher V at the throat.
    for side in (-1,1):
        full=side==1
        span=40.5 if full else 15.86
        def body(u,v,h=0):
            z=53.92-v*span
            w=9.24-2.39*v
            angle=side*(fall(z)+(u-.5)*w/(17.94-.46*v))
            shoulder=max(0,(z-49.48)/4.44)
            seam=1.15 if full else .51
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
                reed,mist,reed,ink,gilt,ivory,ivory,ivory,ivory,pale,ink]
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
                angle=s*((48.46-z)*.109+(u-.5)*.41)
                end=min(1.,max(0.,(47.87-z)/4.19))
                depth=.298+.382*(s>0)+.124*sin(u*pi)-2.78*end*end-.49*(1-u)**3-.41*end*(s>0)-.26*end*(1.-u)
                return stitch(angle,z,depth+d)
            step=v*9
            if step>=4.:return front(51.62-(step-4.)*1.54)
            def upper(x,y,z,dx,dy,dz,a):
                f=d+.17*sin(u*pi)
                return x+u*dx+f*cos(a),-s*(y+u*dy+f*sin(a)),z+u*dz
            p=[upper(-10.04,.0,51.98,3.17,.0,5.94,pi),
               upper(-6.34,9.93,52.25,2.23,-4.46,5.87,2.18),
               upper(.58,12.24,52.48,-.44,-5.97,5.43,1.52),
               upper(5.48,9.93,52.18,-.84,-5.87,3.82,.81),
               front(51.62),front(50.08)]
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
        x,y,z=tunic(a,52.28+t*2.67-.155*cos(2*a))
        offset=.18+.85*t+.099*sin(pi*t)
        return x+offset*cos(a),y+offset*sin(a),z
    solid([[binding(i*tau/72,t) for i in range(72)] for t in (0,.22,.34,.52,.86,1)],
          lambda i:[ink,navy,storm,navy,ink][i//72],'Silk',False)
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


def collar():
    # The scarf opens over the sternum. Its hems bury into the right jade
    # clasp and the opposite facing rather than spanning the throat.
    def wrap(u,t,h=0):
        a=.74+(tau-1.53)*u
        rear=(1-cos(a))*.5
        gather=exp(-(u/.083)**2)+exp(-((1-u)/.106)**2)
        fold=t*13.54+.78*sin(t*3+a)+.94*cos(2*a+.5)
        z0=45.88+rear*3.57+1.12*sin(a)+1.9*gather
        z1=56.76+.41*sin(2*a)+.81*rear-4.39*gather
        z=z0+(z1-z0)*t+.27*sin(3*a+3.64*t)
        dr=(.43*cos(fold)+.14*sin(2*fold)+.14*sin(a*5+10*t))*(1-.7*gather)
        dr+=.76*sin(pi*t)-3.43*t*t+.32*sin(3*a-t)+h
        dr-=3.49*gather
        if u>.87:dr-=3.75*((u-.87)/.13)**2
        return ((15.41+dr)*cos(a),(16.83+dr+1.34*(1-t))*sin(a),z)

    n,m=94,25
    rows=[[wrap(i/n,j/m) for i in range(n+1)] for j in range(m+1)]
    def quad(i,j):
        a=j*(n+1)+i
        return a,a+1,a+n+2,a+n+1
    def tone(i):
        u=(i%n+.5)/n
        t=(i//n+.5)/m
        a=.74+(tau-1.53)*u
        k=.81+.205*cos(t*13.54+.78*sin(t*3+a)+.94*cos(2*a+.5))
        return value(red,k) if .08<t<.92 else wine
    add(sum(rows,[]),[quad(i,j) for j in range(m) for i in range(n)],tone,'Silk')
    for k in (0,1):
        sign=1-2*k
        lip=[]
        for j in range(5):
            v=j/4
            lip.extend((x,y,z+sign*(.89*v-.31*sin(tau*v)))
                       for x,y,z in [wrap(i/n,k,-v*(5.84 if k else 2.92)) for i in range(n+1)])
        faces=[quad(i,j) for j in range(4) for i in range(n)]
        add(lip,faces if k else [f[::-1] for f in faces],wine,'Silk')
        for t,r,c in [(k,.153,wine),(k+.078*sign,.075,thread)]:
            tube([wrap(i/n,t,.048) for i in range(n+1)],r,c,'Silk',6)
        for i in range(45):
            tube([wrap((i+u)/45,k+.113*sign,.075) for u in (0,.31,.68)],.057,gilt,'Silk',5)
    # A pendant jade droplet and a pair of gilded lotus leaves fasten the
    # gathered scarf at the clavicle. The clasp moves with the chest.
    x,y,z=wrap(.003,.5,.92)
    def knot(u,v,h=.0):return x-.62*u+.785*h,y+.785*u+.62*h,z+v
    ell(knot(0,0), (1.68,2.05,2.31),bronze,'Bronze',15,9)
    ell(knot(0,0,1.03),(1.03,1.32,1.71),jade,'Lacquer',15,8)
    for s in (-1,1):
        _line([knot(s*u,v,1.32) for u,v in [(0,3.05),(.77,1.67),(1.54,-.17),(1.26,-1.37),(0,-2.39)]],
              [.047,.18,.19,.16,.077],gilt,'Bronze')
        _line([knot(s*u,v,.58) for u,v in [(1.29,.43),(2.77,1.45),(2.34,-.12),(1.33,-1.23)]],
              [.112,.116,.165,.066],bronze,'Bronze')
    ell(knot(-.37,.61,1.98),(.174,.183,.407),jade_light,'Lacquer',8,5)
    ell(knot(0,-2.71,1.1),(.41,.46,.645),mist,'Lacquer',9,6)
    # Keep the ribbon roots. The original scarf bones start here.
    ell((-11,-7,53.7),(4.83,5.7,4.5),red)
    ell((-14,-9,54.1),(2.2,2.9,2.61),bronze,'Bronze')

    # Align with the existing rear mantle's elliptical profile.
    def yoke(a,t,d=.17):
        a+=pi
        x=9+6.1*t+1.15*(1-cos(a))*.5*t
        z=54-t*(12-8*cos(a)-3*cos(2*a))
        return (x+d)*cos(a),(12+15*t+d)*sin(a),z
    for s in (-1,1):
        def stitch(a,t):return yoke(s*a,t)
        _line([stitch(.207+i*.096,.65-.192*sin(pi*i/10)) for i in range(11)],.09,reed)
        for j in range(3):
            a=.348+j*.211
            _leaf(stitch,[(a,.614),(a+.032,.537),(a+.093,.47),(a+.118,.343)],mist,.23)
            _leaf(stitch,[(a,.614),(a+.106,.603),(a+.18,.558),(a+.219,.471)],ochre,.15)


def sleeve(s):
    # Two overlapping leaf-shaped shells follow the deltoid. The high
    # inside edge falls away to a petal tip on the outside of the arm.
    n=56
    for upper in (False,True):
        def shell(a,t,h=0):
            q=s*sin(a)
            crest=.57*cos(4*a)+.24*cos(8*a)
            lip=(47.44 if upper else 42.11)-2.42*q-.65*q*q+crest
            if upper:
                theta=t*1.544
                dr=cos(theta)
                lift=.27*sin(2*theta)
                z=lip+(55.48-lip+h)*sin(theta)
                rx=(9.74+h)*dr+lift
                ry=(8.99+h)*dr+lift
                cy=20.03+.28*dr
            else:
                z=lip+(49.38-lip)*t
                flare=.27*(1-t)**3+.11*sin(t*pi)
                rx=9.19+flare-.64*t+h
                ry=8.09+flare-.68*t+h
                cy=20.63-.57*t
            return rx*cos(a),s*cy+ry*sin(a),z

        def ring(t,h=0):
            return [shell(tau*i/n,t,h) for i in range(n)]
        def tone(i):
            row=i//n
            if row<2:return ink
            a=(i%n+.5)*tau/n
            c=navy if upper else tide
            return value(c,.83+.15*cos(4*a+row*.42)+.19*sin(7*a)**2+.11*sin(a))
        rings=[ring(0,-1.31),ring(0,-.22),ring(.016)]
        rings.extend(ring(.042+.958*i/11) for i in range(12))
        solid(rings,tone,'Lacquer',False)
        for t,r,c in [(.028,.143,bronze),(.101,.078,gilt)]:
            _cuff(lambda a:shell(a,t,.04),n,r,c)
        if not upper:
            # Set small studs just above the lower embossed wave.
            _cuff(lambda a:shell(a,.34+.083*cos(8*a),.072),96,.096,mist,'Silk')
            for j in range(8):
                a=j*tau/8
                ell(shell(a,.433,.12),(.255,.255,.264),gilt,'Bronze',9,5)
            continue
        ell((0,s*20.03,55.46),(.56,.56,.15),bronze,'Bronze',10,5)
        # A tripartite enamel lotus with split tips. Front and back are
        # chased on the curved surface, including its sloped outer edge.
        for side in (-1,1):
            def point(a,t,h=.12):
                return shell((0 if side==1 else pi)+side*s*(.16+a),t,h)
            ell(point(0,.317,.21),(.49,.79,1.17),jade,'Lacquer',14,8)
            ell(point(.016,.354,.62),(.162,.194,.317),jade_light,'Lacquer',9,5)
            for hand in (-1,1):
                def path(points,h=.13):return [point(hand*a,t,h) for a,t in points]
                _line(path([(0,.135),(.109,.224),(.105,.353),(.051,.421),(0,.545)],.19),
                      [.062,.144,.142,.106,.048],gilt,'Bronze')
                _line(path([(.011,.145),(.247,.211),(.362,.34),(.481,.494),(.304,.39),(.132,.325)]),
                      [.054,.117,.118,.052,.098,.044],bronze,'Bronze')
                _line(path([(.163,.247),(.245,.29),(.302,.336),(.394,.427)]),
                      [.037,.177,.148,.03],mist)
                _line(path([(.311,.19),(.535,.279),(.782,.245),(.975,.32),(.902,.423),(.746,.399),(.746,.353)]),
                      [.024,.142,.113,.116,.092,.093,.036],gilt,'Bronze')
                _line(path([(.384,.225),(.598,.32),(.702,.468),(.872,.526)]),
                      [.041,.146,.222,.032],reed)
                ell(point(hand*.619,.492,.103),(.229,.228,.229),gilt,'Bronze',8,5)


def flap(sign,surface):
    # A small jade in the existing central embroidered lozenge; the apron
    # is sewn to the sash, not to either leg.
    def at(u,t,h=.157):
        x,y,z=surface(t,u)
        return x+sign*h,y,z
    for side in (-1,1):
        def seam(u,t):return at(side*u,t)
        _line([seam(.876,k*.064+.015) for k in range(13)],.122,reed)
        _line([seam(u,t) for u,t in [(0,.698),(.329,.644),(.586,.536),(.682,.38),(.533,.31),(.362,.36),(.41,.43)]],
              [.051,.154,.208,.19,.179,.126,.052],ochre)
        _leaf(seam,[(.283,.593),(.398,.551),(.461,.475),(.571,.446)],mist,.231)
        _leaf(seam,[(.66,.416),(.639,.28),(.363,.246),(.11,.28)],reed,.218)
        _leaf(seam,[(.177,.467),(.254,.378),(.157,.316),(.064,.167)],reed,.214)
        ell(seam(.667,.622),(.177,.224,.24),gilt,'Bronze',8,5)
    ell(at(0,.555,.036),(.443,1.22,1.96),jade,'Lacquer',12,7)
    ell(at(-.032,.539,.49),(.084,.182,.36),jade_light,'Lacquer',9,5)


def skirt(s,surface):
    # Long tonal knife pleats, with a brighter selvedge and a spray of
    # watergrass. Sample the skirt rather than attaching a second rigid prop.
    def at(q,t,h=.147):
        x,y,z=surface(t,q)
        a=s*(-1.51+4.57*q)
        return x+cos(a)*h,y+sin(a)*h,z

    for q in (.327,.442,.587,.713,.819,.929):
        def pleat(u,v):
            t=.02+.716*v
            fade=sin(pi*v)**.63
            a=q+.02*(u-.5)*(.4+fade)-.046*t
            return at(a,t,.044+fade*(.12+.19*sin(pi*u)))
        pts=[pleat(i/4,j/14) for j in range(15) for i in range(5)]
        fs=[]
        for j in range(14):
            for i in range(4):
                k=j*5+i
                f=(k,k+5,k+6,k+1)
                fs.append(f if s>0 else f[::-1])
        add(pts,fs,lambda i:value(storm,(.42,.66,.88,.44)[i%4]),'Silk')
    for near in (True,False):
        def stitch(u,t):
            q=.408+u if near else .816-u
            return at(q,t,.396)
        _line([stitch(*p) for p in [(-.109,.694),(-.013,.633),(.011,.531),(-.024,.387),(-.013,.23),(.026,.169)]],
              [.04,.18,.149,.116,.097,.032],reed)
        _leaf(stitch,[(-.094,.688),(-.055,.632),(-.041,.556),(-.057,.511)],mist,.201)
        _leaf(stitch,[(.002,.522),(.033,.479),(.071,.419),(.076,.326)],reed,.275)
        _leaf(stitch,[(-.018,.42),(-.042,.374),(-.061,.303),(-.107,.259)],tide,.33)
        _leaf(stitch,[(-.016,.294),(-.002,.222),(.038,.174),(.046,.146)],ochre,.176)
        for a,t in ((.072,.291),(-.079,.453),(.043,.587)):
            ell(stitch(a,t),(.17,.212,.23),ochre,'Silk',7,4)
