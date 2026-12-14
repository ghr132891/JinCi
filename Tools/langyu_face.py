"""Shen Ting, Langyu portrait. Sculpt in rig centimetres, facing +X."""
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
    (58.29,8.11,.60,7.75),(58.54,8.71,1.62,6.1),(58.99,9.08,2.58,3.44),
    (59.65,9.32,3.41,.90),(60.32,9.39,4.11,-2.08),(61.09,9.32,4.842,-4.7),
    (61.91,9.34,5.38,-6.09),(62.94,9.394,5.93,-7.44),(64.22,9.25,6.377,-8.34),
    (65.58,9.17,6.69,-8.85),(66.99,9.23,7.14,-9.09),
    (68.57,9.24,7.33,-9.22),(70.68,9.31,7.46,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
DORSUM=[
    (63.58,9.64,.73),(64.05,9.82,.556),(64.44,10.11,.465),(64.77,10.81,.68),
    (65.079,11.18,.813),(65.394,11.286,.847),(65.69,11.25,.819),
    (66.13,11.119,.748),(67.16,10.762,.71),(68.36,10.22,.786),
    (69.28,9.901,.967),(70.18,9.81,1.32),(71.88,9.44,1.71),(73.24,9.34,1.77)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FFCFB3 EB816F B37766 EAA98D AE5F54 D77A68 6A3331'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.532*bell(y,.986)*bell(z-56.92,.845)+.117*bell(y,1.32)*bell(z-55.03,1.24)
        relief+=.31*bell(abs(y)-1.77-.46*(z-53.87),.96)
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
        cheek=.603*bell(a-4.72,2.47)*bell(z-rim,2.38)
        cheek+=.232*bell(a-3.22,2.26)*bell(z-64.96,2.69)
        cheek+=.121*bell(a-5.26,1.16)*bell(z-68.12,1.6)
        cheek-=.101*bell(a-5.13,1.48)*bell(z-64.12,1.89)
        cheek+=.205*bell(a-5.,1.43)*bell(z-62.18,1.24)
        cheek-=.078*bell(a-3.43,1.29)*bell(z-62.1,.91)
        orbit=-.297*bell(a-3.19,2.12)*bell(z-69.23,1.08)
        orbit+=.384*bell(a-3.03,2.29)*bell(z-70.43-.15*(a-2),.919)
        orbit-=.148*bell(a-6.14,1.24)*bell(z-70.01,1.86)
        orbit+=.098*bell(a-3.12,1.91)*bell(z-67.896-.074*(a-3),.708)
        orbit-=.018*bell(a-2.45,1.28)*bell(z-67.32+.176*(a-2.5),.346)
        orbit+=.141*bell(a-1.17,.72)*bell(z-69.83,.83)
        bridge=0.
        if 63.58<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.58)/.83,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        # Round lower lateral cartilages. Recess the alar crease gently.
        wing=.443*bell(a-1.067,.485)*bell(z-65.119,.493)
        wing+=.228*bell(a-.903,.52)*bell(z-65.33,.716)
        wing-=.084*bell(a-.923,.318)*bell(z-64.784,.148)
        wing-=.045*bell(a-1.587,.275)*bell(z-65.132,.441)
        wing+=.068*bell(a,.34)*bell(z-64.61,.386)
        wing+=.036*bell(a-.346,.396)*bell(z-65.43,.44)
        mouth=.551*bell(a,2.64)*bell(z-62.98,1.44)
        mouth+=.074*bell(a-.404,.269)*bell(z-63.73,.579)
        mouth-=.035*bell(a,.268)*bell(z-63.86,.535)
        mouth+=.231*bell(a-2.239,1.31)*bell(z-62.7,1.62)
        mouth-=.092*bell(a-2.366,.489)*bell(z-62.76,.293)
        mouth+=.151*bell(a,1.57)*bell(z-62.13,.481)
        chin=.092*bell(a,2.58)*bell(z-60.231,1.38)
        chin-=.047*bell(a,1.67)*bell(z-61.479,.404)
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
        rise=1.654*arch*max(0.,min(1.,(65.41-z)/6.17))**2
        rise+=.107*bell(x-4.2,2.1)*bell(abs(y)-3.86,2.15)*bell(z-60.46,1.224)
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.261*bell(a-4.14,2.29)*bell(z-66.48-.161*(a-4.1),1.95)
        flush+=.146*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.134*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.352*bell(a-3.19,2.27)*bell(z-69.56,.929)
        tone+=.238*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.092*bell(a-2.68,1.42)*bell(z-67.72+.126*(a-2.5),.323)
        tone+=.048*bell(a-4.36,1.38)*bell(z-67.94-.281*(a-4.),.452)
        tone+=.207*bell(a-2.34,.359)*bell(z-62.805,.199)
        tone+=.149*bell(a-5.86,1.89)*bell(z-63.64,2.33)
        tone+=.099*bell(a-1.21,.665)*bell(z-67.48,2.25)
        tone+=.181*bell(a-1.09,.63)*bell(z-64.74,.248)
        tone+=.09*bell(a,1.499)*bell(z-61.574,.386)
        tone+=.063*bell(a,.353)*bell(z-63.59,.681)
        fade=min(1.,max(0.,x*.36))
        return tint(tint(peach,rose,fade*flush),shade,fade*tone)

    # Denser near the nose and lips. Each ring closes behind the ears.
    angles=[.53*j/42 for j in range(-42,42)]
    angles+=[.53+.68*j/22 for j in range(22)]
    angles+=[1.21+(tau-2.42)*j/36 for j in range(36)]
    angles+=[-1.21+.68*j/22 for j in range(22)]
    heights=[58.29+.169*i for i in range(21)]+[61.82+.094*i for i in range(44)]
    heights+=[65.96+.154*i for i in range(42)]+[72.46,73.3,74.,75.2,76.1,78.,79.4,80.4,81.75,82.45]
    solid([[pt(a,z) for a in angles] for z in heights],lambda _:pigment,'Skin')

    # The upper and lower lips meet along a shared, asymmetric seam.
    def mouth(u,v,top):
        y=5.221*(u-.5)
        f=max(.0001,sin(pi*u))**.755
        # The upper tubercle hangs slightly over the split of the
        # lower lip. A tiny lift on one side breaks the straight seam.
        centre=62.66+.013*y+.09*(y/2.61)**2-.032*bell(y,.557)
        centre+=.016*bell(abs(y)-.681,.516)-.037*bell(abs(y)-1.66,.59)
        centre+=.069*bell(y-2.269,.532)+.021*bell(y+2.33,.431)
        peak=bell(abs(y)-.598,.364)
        h=.456+.099*peak-.018*bell(y,.408) if top else -.594-.053*bell(abs(y)-.633,.685)
        z=centre+v*f*h
        gain=.096*(1.-v)+(.157 if top else .134)*sin(pi*v)
        gain+=.042*sin(pi*v)**2*(bell(y,.484) if top else bell(abs(y)-.597,.538))
        return face(y,z,.012+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            u0=(i%52+.5)/52
            f=sin(pi*u0)
            color=tint(upper if top else lower,peach,min(1.,.151+.829*v**1.782+.381*(1.-f)+.041*sin(126.*u0+3.*v)))
            if not top:
                color=tint(color,peach,.134*bell(v-.486,.172)*f)
            return tint(color,line,.855*(1.-v)**6)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.002+(.012+.011*bell(i-25,3.4)+.009*bell(abs(i-25)-19.,3.))*sin(i*pi/50)**.594 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.578+.788*u
            z=64.86+.09*u-.144*sin(pi*u)+.142*(v-.49)*max(.001,sin(pi*u))**.72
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
            turn=.294*min(1.,max(0.,(abs(y)-6.15)/1.31))
            u=x+.515
            v=s*y-7.81
            geo.verts[i]=(u*cos(turn)+v*sin(turn)-.434,
                          s*(7.74+v*cos(turn)-u*sin(turn)),z)
        _sculpt(s,panel,face,pigment,shade,artist=eye)


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('FFF9F3')
    ink=colour('241C22')
    start,width,centre=1.431,3.633,3.083
    iris_z=68.786+.011*s
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.343-.243*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def contours(u):
        f=max(.0001,sin(pi*u))**.81
        # Lower inner canthus, flatter upper arc and taper at the temple.
        mid=68.6+.441*u+.024*s*(u-.49)-.072*bell(u-.067,.07)
        lower=mid-f*(.372+.149*u-.088*bell(u-.134,.17)-.021*bell(u-.75,.18))
        upper=mid+f*(.508-.154*u+.073*bell(u-.344,.319)-.071*bell(u-.871,.191))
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
        return value(dye,( .948-.47*t**1.93)*(.691+.309*sin(pi*u)))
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
            d=f*(.94+.61*blink if top else -.94+.313*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            # Ease the lower eyelid into the cheek over a longer arc.
            w=t if top else t**.719
            h=edge*(1.-w*w*(3.-2.*w))+f*(.067 if top else .015)*sin(pi*t)
            if top:
                h-=.074*f*bell(t-.408,.143)
            else:
                # A raised lid margin, then a soft fold turning into cheek.
                h+=.007*f*bell(t-.256,.197)-.011*f*bell(t-.667,.211)
            if top: h+=.142*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.421 if top else .191)*(1-v)**1.08
            if top:
                dye+=.179*bell(v-.366,.124)*sin(pi*u)**.67
            else:
                dye+=.041*bell(v-.654,.132)*bell(u-.406,.384)
            dye+=.204*bell(u-.88,.29)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.108) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.062),z+.021*i-.003*i*i,.09-i*.017) for i in range(1,5)])
            tube(edge,[.003+.043*max(0.,sin(pi*i/52))**.857+.028*bell(i-38,7.8) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.265+.119*i/44+.029*sin(i*pi/22)) for i in range(3,43)],
                 [.002+.016*sin(pi*i/44)**.92 for i in range(3,43)],colour('96524A'),'Skin',6)
            # A close grouping at the outer edge of the eyelid.
            for j in range(13):
                t=.43+.044*j+.006*sin(3.61*j)
                x,y,z=lid(t,1,.117)
                smooth([(x,y,z),(x+.046,y+.061*s,z+.038-.056*blink),
                        (x+.075,y+(.093+.007*j)*s,z+.063+.031*sin(2.9*j)-.153*blink)],
                       [.016,.019,.002],ink,'Skin',4,2)
        else:
            # A pale meniscus sits just above the lower lid. At the
            # inner canthus it disappears into the warm tear duct.
            tube([lid(i/48,0,.096) for i in range(6,39)],
                 [.004+.013*sin((i-6)*pi/32)**1.44 for i in range(6,39)],colour('FFE2C9'),'Skin',5)
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.003+.017*sin(i*pi/40) for i in range(41)],colour('AC675A'),'Skin',5)
            tube([lid(i/40,0,.092) for i in range(22,41)],
                 [.004+.017*sin(pi*(i-22)/18) for i in range(22,41)],colour('5B3338'),'Skin',5)
            tube([rim(i/37,.513+.078*i/37) for i in range(7,34)],
                 [.002+.005*sin((i-7)*pi/26) for i in range(7,34)],colour('D59983'),'Skin',5)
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
        shade=value(colour('79452B'),lines*max(.101,.423-1.16*b+.575*ring))
        edge=min(1.,max(0.,min((r-.319)*26.,(.626-r)*14.)))
        color=tint(colour('100F18'),shade,edge)
        sky=bell(b-.176-.235*a*s,.089)*bell(a+.165*s,.52)
        arc=bell(r-.459,.066)*bell(b+.286,.186)*bell(a-.246*s,.215)
        color=tint(color,colour('DCAA6C'),arc*.337)
        return tint(color,colour('9DBDD3'),.22*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.201*s,68.973,.092-.438*blink),(.046,.093,.077),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.35*s,68.905,.076-.415*blink),(.024,.046,.035),colour('E5F4FA'),'Skin',8,5)
    ell(eye(centre+.269*s,68.51,.068-.387*blink),(.021,.077,.025),colour('FEDAA5'),'Skin',8,5)

    # Inner hairs rise from a soft, open root. The peak travels up towards
    # the temple before turning into a narrow, slightly descending tail.
    def brow(u,v,d=.045):
        a=.952+4.769*u+.145*v-.105*focus*bell(u,.396)
        z=70.072+.976*u+.097*sin(3.73*u)-.237*bell(u-.992,.175)
        z+=.072*bell(u-.719,.179)-.038*bell(u-.331,.129)
        z+=.069*s*sin(pi*u+.58)-focus*(.357-.307*u)-.024*blink
        root=min(1.,u/.191)**.72
        a+=.171*(1.-root)*(v-.5)
        h=(.303+.249*sin(pi*u)+.195*bell(u-.228,.21))*(.45+.55*root)
        h*=max(.01,min(1.,(1.004-u)*3.02))**.932
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        k=1.27*bell(u,.157)+.634*bell(v,.169)+.771*bell(v-1.,.188)
        k+=.075*(1.+sin(126*u+4*v))+.092*bell(u-.543,.261)
        return tint(ink,colour('CD947D'),min(1.,k))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(861+s)
    for i in range(102):
        u=.009+i*.00921
        t=rng.uniform(-.068,.312) if i%2 else rng.uniform(.71,1.078)
        reach=rng.uniform(.055,.176)*(.521+.724*u)
        rise=rng.uniform(.701,1.074) if u<.16 else rng.uniform(.292,.651)
        end=t+(rise if i%2 else -.58*rise)
        points=[brow(min(.998,u+reach*j/5),t+(end-t)*j/5+.153*sin(j*pi/5),.054+.02*sin(j*pi/5)) for j in range(6)]
        dye=tint(ink,colour('9C6854'),rng.uniform(.024,.136)+.354*bell(u,.164))
        tube(points,[.003,.012,.019,.016,.007,.001],dye,'Skin',4)
