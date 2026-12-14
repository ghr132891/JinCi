"""Shen Ting, Huaijin portrait. Sculpt in rig centimetres, facing +X."""
from math import sin, cos, tau, pi, sqrt, atan2
from functools import lru_cache
from random import Random
import pilgrim_shapes as geo
from pilgrim_shapes import colour, value, solid, ell, tube, smooth
from heron_face import bell, tint, _sculpt, expressions, track_vertices
from jade_face import proportions


from heng_face import NECK, auricle

# Chin and angle of jaw project forward of the throat. Use separate
# front/back tangents so the lower cheek can turn under the ear.
PROFILE=[
    (58.47,7.99,.59,7.69),(58.66,8.41,1.65,6.18),(59.06,8.865,2.63,3.57),
    (59.84,9.138,3.54,.65),(60.53,9.21,4.286,-2.18),(61.23,9.226,4.961,-4.55),
    (62.09,9.292,5.56,-6.355),(63.04,9.355,6.01,-7.581),(64.22,9.31,6.372,-8.34),
    (65.58,9.17,6.65,-8.85),(66.99,9.23,7.08,-9.09),
    (68.57,9.24,7.32,-9.22),(70.68,9.31,7.46,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
# Tip, supratip and radix are sculpted separately. The nasal root
# broadens and recedes underneath the medial ends of the brows.
DORSUM=[
    (63.54,9.57,.87),(64.12,9.774,.722),(64.413,10.182,.661),
    (64.746,10.929,.738),(65.066,11.294,.827),(65.375,11.38,.844),
    (65.78,11.297,.846),(66.52,11.021,.868),(67.514,10.57,.896),
    (68.472,10.013,1.005),(69.05,9.789,1.23),(69.84,9.753,1.583),
    (71.17,9.58,1.92),(73.24,9.34,2.09)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FFD1B6 EC826F B36E60 EDA589 B95950 D76D61 6D302A'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.38*bell(y,1.141)*bell(z-56.65,.96)+.131*bell(y,1.32)*bell(z-55.08,1.24)
        relief+=.227*bell(abs(y)-1.83-.43*(z-53.87),1.31)
        relief-=.225*bell(y,1.76)*bell(z-53.78,1.83)
        return cx+rx*cos(a)+max(0.,cos(a))*relief,y,z
    def flesh(x,y,z):
        f=.141+.31*bell(z-59.1,2.71)+.065*bell(abs(y)-2.4,1.19)
        return tint(peach,warm,f)
    solid([[throat(tau*i/52,49+j*.42) for i in range(52)] for j in range(43)],
          lambda _:flesh,'Skin')

    @lru_cache(maxsize=1024)
    def skull(z):
        front,width,back=section(PROFILE,z)
        return .5*(front-back),width,.5*(front+back)

    @lru_cache(maxsize=1024)
    def nose(z):
        return section(DORSUM,z)

    @lru_cache(maxsize=65536)
    def relief(a,z):
        # Keep the malar and buccal planes broad. The flatter arc near the
        # outer eye gives the lids room to turn around the cornea.
        # The zygomatic ridge sweeps up under the outer canthus. A hollow
        # above the masseter turns the light towards the angle of the jaw.
        rim=66.61+.31*(a-3.73)
        cheek=.562*bell(a-4.72,2.47)*bell(z-rim,2.38)
        cheek+=.232*bell(a-3.22,2.26)*bell(z-64.96,2.69)
        cheek+=.121*bell(a-5.26,1.16)*bell(z-68.12,1.6)
        cheek-=.158*bell(a-5.11,1.65)*bell(z-64.13,1.749)
        cheek+=.206*bell(a-5.17,1.58)*bell(z-62.18,1.307)
        cheek-=.078*bell(a-3.43,1.29)*bell(z-62.1,.91)
        orbit=-.218*bell(a-3.38,2.04)*bell(z-69.27,1.1)
        orbit+=.32*bell(a-3.02,2.69)*bell(z-70.41-.117*(a-2),1.003)
        orbit-=.148*bell(a-6.14,1.24)*bell(z-70.01,1.86)
        orbit+=.098*bell(a-3.12,1.91)*bell(z-67.896-.074*(a-3),.708)
        orbit-=.018*bell(a-2.45,1.28)*bell(z-67.32+.176*(a-2.5),.346)
        orbit+=.094*bell(a-1.44,1.21)*bell(z-69.56,1.09)
        bridge=0.
        if 63.58<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.58)/.83,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        # Round lower lateral cartilages. Recess the alar crease gently.
        wing=.427*bell(a-1.116,.511)*bell(z-64.992,.473)
        wing+=.187*bell(a-.975,.58)*bell(z-65.137,.749)
        wing-=.111*bell(a-.952,.308)*bell(z-64.659,.154)
        wing-=.063*bell(a-1.616,.24)*bell(z-64.947,.392)
        wing+=.058*bell(a,.476)*bell(z-64.523,.336)
        wing+=.036*bell(a-.346,.396)*bell(z-65.43,.44)
        mouth=.589*bell(a,2.38)*bell(z-62.961,1.369)
        mouth+=.083*bell(a-.435,.24)*bell(z-63.674,.521)
        mouth-=.042*bell(a,.231)*bell(z-63.78,.545)
        mouth+=.231*bell(a-2.239,1.31)*bell(z-62.7,1.62)
        mouth-=.092*bell(a-2.366,.489)*bell(z-62.76,.293)
        mouth+=.219*bell(a,1.536)*bell(z-62.178+.027*a,.624)
        chin=.122*bell(a,2.248)*bell(z-60.202,1.14)
        chin-=.046*bell(a,1.45)*bell(z-61.493-.047*a,.494)
        chin+=.088*bell(a-1.294,1.1)*bell(z-59.844,.938)
        return cheek+orbit+bridge+wing+mouth+chin

    def face(y,z,h=0.):
        rx,ry,cx=skull(z)
        return cx+rx*sqrt(max(0.,1.-(y/ry)**2))+relief(abs(y),z)+h,y,z

    def pt(a,z):
        rx,ry,cx=skull(z)
        c=cos(a)
        x,y=cx+rx*c,ry*sin(a)
        # Recede under the jaw and lift again behind the mandibular angle.
        # The throat intersects the underside instead of ending at the ear.
        rear=max(0.,min(1.,(8.43-x)/10.61))
        arch=rear*(.66+.34*rear*(3.-2.*rear))
        rise=1.526*arch*max(0.,min(1.,(65.41-z)/6.17))**2
        rise+=.115*bell(x-5.21,2.72)*bell(abs(y)-3.83,2.14)*bell(z-60.21,1.434)
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.261*bell(a-4.14,2.29)*bell(z-66.48-.161*(a-4.1),1.95)
        flush+=.146*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.134*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.244*bell(a-3.19,2.27)*bell(z-69.56,.929)
        tone+=.186*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.092*bell(a-2.68,1.42)*bell(z-67.72+.126*(a-2.5),.323)
        tone+=.048*bell(a-4.36,1.38)*bell(z-67.94-.281*(a-4.),.452)
        tone+=.207*bell(a-2.34,.359)*bell(z-62.805,.199)
        tone+=.149*bell(a-5.86,1.89)*bell(z-63.64,2.33)
        tone+=.049*bell(a-1.26,.873)*bell(z-67.48,1.898)
        tone+=.147*bell(a-1.053,.646)*bell(z-64.637,.254)
        tone+=.104*bell(a,1.377)*bell(z-61.534-.041*a,.376)
        tone+=.063*bell(a,.353)*bell(z-63.59,.681)
        fade=min(1.,max(0.,x*.36))
        return tint(tint(peach,rose,fade*flush),shade,fade*tone)

    # Denser near the nose and lips. Each ring closes behind the ears.
    angles=[.53*j/42 for j in range(-42,42)]
    angles+=[.53+.68*j/22 for j in range(22)]
    angles+=[1.21+(tau-2.42)*j/36 for j in range(36)]
    angles+=[-1.21+.68*j/22 for j in range(22)]
    heights=[58.47+.159*i for i in range(21)]+[61.82+.094*i for i in range(44)]
    heights+=[65.96+.154*i for i in range(42)]+[72.46,73.3,74.,75.2,76.1,78.,79.4,80.4,81.75,82.45]
    solid([[pt(a,z) for a in angles] for z in heights],lambda _:pigment,'Skin')

    # The upper and lower lips meet along a shared, asymmetric seam.
    def mouth(u,v,top):
        y=5.143*(u-.5)
        f=max(.0001,sin(pi*u))**.702
        # The upper tubercle hangs slightly over the split of the
        # lower lip. A tiny lift on one side breaks the straight seam.
        centre=62.712+.008*y+.045*(y/2.58)**2-.039*bell(y,.584)
        centre+=.027*bell(abs(y)-.697,.436)-.046*bell(abs(y)-1.62,.653)
        centre+=.069*bell(y-2.283,.437)+.044*bell(y+2.33,.484)
        peak=bell(abs(y)-.598,.364)
        h=.491+.092*peak-.024*bell(y,.351) if top else -.633-.066*bell(abs(y)-.59,.723)
        z=centre+v*f*h
        gain=.122*(1.-v)+(.184 if top else .153)*sin(pi*v)
        gain+=.042*sin(pi*v)**2*(bell(y,.484) if top else bell(abs(y)-.597,.538))
        return face(y,z,.012+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            u0=(i%52+.5)/52
            f=sin(pi*u0)
            color=tint(upper if top else lower,peach,min(1.,.102+.876*v**1.964+.439*(1.-f)+.027*sin(109.*u0+2.*v)))
            if not top:
                color=tint(color,peach,.134*bell(v-.486,.172)*f)
            return tint(color,line,.855*(1.-v)**6)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.002+(.012+.011*bell(i-25,3.4)+.009*bell(abs(i-25)-19.,3.))*sin(i*pi/50)**.594 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.639+.716*u
            z=64.723+.108*u-.096*sin(pi*u)+.144*(v-.49)*max(.001,sin(pi*u))**.72
            return face(s*a,z,.019)
        def dark(i):
            return tint(colour('713B33'),warm,.66*(1.-sin(pi*(i%24+.5)/24))+.12*(i//24)/5)
        panel(nostril,24,5,dark,'Skin',s<0)
        # Tip the outer helix ahead of the concha. Keep the root seated
        # in the skull; only the exposed shell opens towards the camera.
        first=len(geo.verts)
        auricle(s,peach,rose,shade)
        for i in range(first,len(geo.verts)):
            x,y,z=geo.verts[i]
            turn=.408*min(1.,max(0.,(abs(y)-6.16)/1.4))
            u=x+.515
            v=s*y-7.81
            geo.verts[i]=(u*cos(turn)+v*sin(turn)-.434,
                          s*(7.614+.965*v*cos(turn)-u*sin(turn)),66.61+.957*(z-66.78))
        _sculpt(s,panel,face,pigment,shade,artist=eye)


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('FFF9F3')
    ink=colour('241C22')
    start,width,centre=1.465,3.675,3.145
    iris_z=68.809+.009*s
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.302-.207*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def contours(u):
        f=max(.0001,sin(pi*u))**.77
        # Lower inner canthus, flatter upper arc and taper at the temple.
        mid=68.631+.378*u+.027*s*(u-.47)-.064*bell(u-.04,.074)
        lower=mid-f*(.361+.144*u-.101*bell(u-.152,.164)-.046*bell(u-.79,.18))
        upper=mid+f*(.547-.181*u+.078*bell(u-.314,.318)-.069*bell(u-.831,.178))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.187
        return lower+(rest-lower)*blink+.057*focus*f, upper+(rest-upper)*blink+.013*blink-.099*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('D8857D'),.94*bell(u,.115)+.41*bell(u-1,.168))
        return value(dye,( .982-.457*t**2.32)*(.763+.237*sin(pi*u)))
    # Keep the iris in front through every intermediate lid pose. The
    # sclera retreats faster than the iris as the lids cross the cornea.
    white_shift=.409
    iris_shift=.334
    assert .038+(white_shift-iris_shift)*blink>.03
    panel(lambda u,v:lid(u,v,-white_shift*blink),48,12,whites,'Skin',s<0)
    for top in (False,True):
        def rim(u,t):
            x,y,z=lid(u,top)
            f=max(.001,sin(pi*u))**.72
            d=f*(.927+.621*blink if top else -.979+.301*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            # Ease the lower eyelid into the cheek over a longer arc.
            w=t if top else t**.719
            h=edge*(1.-w*w*(3.-2.*w))+f*(.067 if top else .015)*sin(pi*t)
            if top:
                h-=.059*f*bell(t-.361,.151)
            else:
                # A raised lid margin, then a soft fold turning into cheek.
                h+=.007*f*bell(t-.256,.197)-.011*f*bell(t-.667,.211)
            if top: h+=.142*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.357 if top else .164)*(1-v)**1.08
            if top:
                dye+=.157*bell(v-.36,.132)*sin(pi*u)**.67
            else:
                dye+=.041*bell(v-.654,.132)*bell(u-.406,.384)
            dye+=.169*bell(u-.88,.26)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.099) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.062),z+.021*i-.003*i*i,.09-i*.017) for i in range(1,5)])
            tube(edge,[.003+.041*max(0.,sin(pi*i/52))**.965+.026*bell(i-39,7.1) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.207+.137*i/44+.041*sin(i*pi/22)) for i in range(3,43)],
                 [.002+.016*sin(pi*i/44)**.92 for i in range(3,43)],colour('965957'),'Skin',6)
            # A close grouping at the outer edge of the eyelid.
            for j in range(13):
                t=.413+.045*j+.011*sin(3.61*j)
                x,y,z=lid(t,1,.117)
                smooth([(x,y,z),(x+.046,y+.061*s,z+.038-.056*blink),
                        (x+.075,y+(.093+.007*j)*s,z+.042+.026*sin(2.9*j)-.111*blink)],
                       [.014,.015,.002],ink,'Skin',4,2)
        else:
            # A pale meniscus sits just above the lower lid. At the
            # inner canthus it disappears into the warm tear duct.
            tube([lid(i/48,0,.096) for i in range(6,39)],
                 [.006+.013*sin((i-6)*pi/32)**1.71 for i in range(6,39)],colour('FFE2C9'),'Skin',5)
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.003+.017*sin(i*pi/40) for i in range(41)],colour('B67560'),'Skin',5)
            tube([lid(i/40,0,.092) for i in range(22,41)],
                 [.004+.017*sin(pi*(i-22)/18) for i in range(22,41)],colour('5B3338'),'Skin',5)
            tube([rim(i/37,.513+.078*i/37) for i in range(7,34)],
                 [.002+.005*sin((i-7)*pi/26) for i in range(7,34)],colour('D59983'),'Skin',5)
    tube([lid(i/160,.184+.004*i,.061) for i in range(1,19)],
         [.003+.026*sin((i-1)*pi/18) for i in range(1,19)],colour('CD8979'),'Skin',5)
    def pupil(u,v):
        a=centre+1.304*(u-.5)
        h=sqrt(.664**2-(a-centre)**2)
        w=(a-start)/width
        # Keep circular fibres during the blink. The lids move in front of
        # them and the highlights, covering both when the eyes are closed.
        bottom,top,_,_=contours(w)
        l=max(iris_z-h,bottom-.036)
        r=min(iris_z+h,top+.054)
        return eye(a,l+(r-l)*v,.038-iris_shift*blink)
    def amber(x,y,z):
        a,b=abs(y)-centre,z-iris_z
        r=sqrt(a*a+b*b)
        k=atan2(a,b)
        lines=.94+.176*sin(37*k+1.61*cos(7*k))+.15*cos(k*28+3*r)+.14*sin(k*51+19*r)
        ring=bell(r-.402,.059)+.34*bell(r-.499,.027)
        shade=value(colour('77452A'),lines*max(.13,.529-1.17*b+.484*ring))
        edge=min(1.,max(0.,min((r-.297)*21.,(.61-r)*14.)))
        color=tint(colour('100F18'),shade,edge)
        sky=bell(b-.165-.19*a*s,.108)*bell(a+.165*s,.456)
        arc=bell(r-.459,.066)*bell(b+.286,.186)*bell(a-.246*s,.215)
        color=tint(color,colour('E8B467'),arc*.375)
        return tint(color,colour('93B3CF'),.249*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.208*s,68.952,.096-.448*blink),(.048,.094,.085),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.351*s,68.89,.079-.422*blink),(.022,.039,.035),colour('E5F4FA'),'Skin',8,5)
    ell(eye(centre+.27*s,68.504,.072-.395*blink),(.021,.068,.027),colour('FEDAA5'),'Skin',8,5)

    # Low, nearly straight medial brow, lifted at the outer third.
    # The two streams converge above the temple into a tapered point.
    def brow(u,v,d=.045):
        root=min(1.,u/.143)**.79
        a=.987+4.853*u+.15*v-.109*focus*bell(u,.376)
        a+=.203*(1.-root)*(v-.45)
        z=70.188+.764*u-.01*bell(u-.236,.173)
        z+=.083*bell(u-.744,.181)-.154*bell(u-.996,.169)
        z+=.054*s*sin(pi*u+.67)-focus*(.352-.296*u)-.024*blink
        h=(.336+.208*sin(pi*u)+.127*bell(u-.184,.229))*(.522+.478*root)
        h*=max(.01,min(1.,(1.005-u)*2.94))**.849
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        k=1.12*bell(u,.169)+.53*bell(v,.183)+.653*bell(v-1.,.181)
        k+=.052*(1.+sin(111*u+5*v))+.028*bell(u-.461,.298)
        return tint(ink,colour('BA846C'),min(1.,k))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(648+s)
    for i in range(106):
        u=.009+i*.00874+.009*sin(i*1.86)
        root=bell(u,.18)
        low=i%3!=1
        v=rng.uniform(-.051,.264) if low else rng.uniform(.789,1.041)
        reach=rng.uniform(.094,.193)*(.956-.457*root)
        rise=rng.uniform(.36,.649)+.259*root
        end=v+(rise if low else -.739*rise)
        path=[]
        for j in range(6):
            t=j/5.
            a=min(.998,u+reach*t)
            b=v+(end-v)*t+(.075+.067*root)*sin(t*pi)
            path.append(brow(a,b,.054+.024*sin(t*pi)))
        dye=tint(ink,colour('805449'),rng.uniform(.041,.192)+.436*root)
        tube(path,[.003,.012,.017,.014,.006,.0015],dye,'Skin',4)
