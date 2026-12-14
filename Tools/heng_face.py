"""Shen Ting, jade pendant portrait. Sculpt in rig centimetres, facing +X."""
from math import sin, cos, tau, pi, sqrt, atan2
from functools import lru_cache
from random import Random
from pilgrim_shapes import colour, value, solid, ell, tube, smooth
from heron_face import bell, tint, _sculpt, expressions, track_vertices
from jade_face import proportions


# Seat the throat between the collar and the angle of the mandible.
NECK=[(49,7.87,9.49,-1.47),(52.8,6.48,7.37,-.73),(55.9,5.11,5.33,-.47),
      (58.38,4.69,4.71,-.46),(60.2,4.89,4.82,-.16),(62.38,5.32,4.93,.08),
      (66.67,5.36,4.73,.73)]


# Keep depth of the facial plane separate from the back of the skull.
# Moving the angle of the jaw must not kink the nose or the lips.
# Height, frontal tangent, half width, occipital tangent.
PROFILE=[
    (58.29,8.01,.61,7.59),(58.46,8.62,1.47,6.54),(58.81,9.12,2.45,4.54),
    (59.32,9.31,3.31,1.92),(60.09,9.39,4.22,-1.73),(61.02,9.34,4.91,-4.49),
    (61.82,9.34,5.395,-5.85),(62.91,9.4,5.992,-7.43),(64.31,9.33,6.48,-8.35),
    (65.6,9.25,6.81,-8.84),(66.96,9.26,7.21,-9.08),
    (68.57,9.24,7.34,-9.22),(70.68,9.28,7.44,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
DORSUM=[
    (63.58,9.58,.78),(63.97,9.75,.66),(64.32,10.08,.53),(64.65,10.72,.68),
    (64.951,11.125,.76),(65.26,11.355,.85),(65.53,11.307,.857),(65.93,11.15,.819),
    (67.13,10.67,.764),(68.43,10.12,.85),(69.2,9.858,.947),
    (70.27,9.756,1.38),(71.88,9.43,1.71),(73.24,9.34,1.77)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FFD1AE EE9170 B8785F E0A47F BA6B5B DC8670 733832'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.373*bell(y,1.06)*bell(z-56.96,.93)+.129*bell(y,1.32)*bell(z-55.03,1.24)
        relief+=.354*bell(abs(y)-1.51-.494*(z-53.87),.94)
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
        cheek=.617*bell(a-4.39,2.85)*bell(z-66.76,2.64)
        cheek+=.146*bell(a-4.02,2.26)*bell(z-63.45,2.71)
        cheek+=.156*bell(a-5.12,1.42)*bell(z-68.63,1.44)
        cheek+=.106*bell(a-3.11,2.1)*bell(z-64.13,1.79)
        cheek-=.159*bell(a-5.47,1.35)*bell(z-64.21,1.61)
        cheek+=.176*bell(a-4.98,1.65)*bell(z-62.16,1.12)
        cheek-=.067*bell(a-3.62,1.3)*bell(z-62.55,.75)
        orbit=-.318*bell(a-3.26,1.96)*bell(z-69.18,1.18)
        orbit+=.329*bell(a-2.98,2.06)*bell(z-70.32-.129*(a-2),.971)
        orbit-=.134*bell(a-6.36,1.31)*bell(z-70.22,1.66)
        orbit+=.079*bell(a-3.12,1.98)*bell(z-67.932-.079*(a-3),.682)
        orbit+=.092*bell(a-1.21,.662)*bell(z-69.9,.74)
        bridge=0.
        if 63.58<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.58)/.83,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        # Round lower lateral cartilages. Recess the alar crease gently.
        wing=.564*bell(a-1.132,.527)*bell(z-65.04,.491)
        wing+=.228*bell(a-.916,.497)*bell(z-65.29,.714)
        wing-=.082*bell(a-.91,.341)*bell(z-64.61,.19)
        wing-=.074*bell(a-1.697,.197)*bell(z-64.98,.459)
        wing+=.16*bell(a,.353)*bell(z-64.42,.34)
        wing+=.09*bell(a-.32,.32)*bell(z-65.25,.371)
        mouth=.699*bell(a,2.446)*bell(z-62.924,1.374)
        mouth+=.107*bell(a-.438,.307)*bell(z-63.63,.6)
        mouth-=.054*bell(a,.257)*bell(z-63.67,.59)
        mouth+=.147*bell(a-2.47,1.44)*bell(z-62.73,1.83)
        mouth-=.078*bell(a-2.538,.49)*bell(z-62.63,.336)
        mouth+=.095*bell(a,1.62)*bell(z-62.12,.451)
        mouth+=.041*bell(a-.972,.542)*bell(z-62.89,.372)
        chin=.261*bell(a,2.13)*bell(z-59.898,1.147)
        chin-=.068*bell(a,1.64)*bell(z-61.49,.562)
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
        rise=1.79*arch*max(0.,min(1.,(65.41-z)/6.17))**2
        rise+=.105*bell(x-4.2,2.1)*bell(abs(y)-3.86,2.15)*bell(z-60.46,1.224)
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.289*bell(a-4.41,2.32)*bell(z-66.74,1.42)
        flush+=.146*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.134*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.315*bell(a-3.19,2.27)*bell(z-69.56,.929)
        tone+=.238*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.097*bell(a-2.38,1.43)*bell(z-68.07-.09*(a-2.5),.329)
        tone+=.213*bell(a-2.39,.431)*bell(z-62.49,.211)
        tone+=.146*bell(a-5.86,1.89)*bell(z-63.64,2.33)
        tone+=.099*bell(a-1.21,.665)*bell(z-67.48,2.25)
        tone+=.199*bell(a-1.09,.712)*bell(z-64.61,.277)
        tone+=.108*bell(a,1.54)*bell(z-61.563,.466)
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
        y=5.42*(u-.5)
        f=max(.0001,sin(pi*u))**.794
        centre=62.45+.118*(y/2.71)**2+.024*y-.039*bell(y,.53)
        centre+=.025*bell(abs(y)-.754,.52)-.039*bell(abs(y)-1.79,.536)
        z=centre+v*f*(.469+.108*bell(abs(y)-.675,.469) if top else -.642-.062*bell(abs(y)-.73,.64))
        gain=.109*(1.-v)+(.169 if top else .185)*sin(pi*v)
        gain+=.03*sin(pi*v)**2*(bell(y,.491) if top else bell(abs(y)-.629,.453))
        return face(y,z,.009+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            u0=(i%52+.5)/52
            f=sin(pi*u0)
            color=tint(upper if top else lower,peach,min(1.,.112+.916*v**1.952+.366*(1.-f)+.028*sin(22.*u0+2.*v)))
            return tint(color,line,.594*(1.-v)**6)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.003+(.016+.011*cos(i*pi/12)**2)*sin(i*pi/50)**.74 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.593+.789*u
            z=64.649+.147*u-.072*sin(pi*u)+.134*(v-.49)*max(.001,sin(pi*u))**.72
            return face(s*a,z,.019)
        def dark(i):
            return tint(colour('713B33'),warm,.66*(1.-sin(pi*(i%24+.5)/24))+.12*(i//24)/5)
        panel(nostril,24,5,dark,'Skin',s<0)
        auricle(s,peach,rose,shade)
        _sculpt(s,panel,face,pigment,shade,artist=eye)


def auricle(s,peach,rose,shade):
    # Draw the helix and the split antihelix in one folded surface. Radial
    # lines turn under the rim at the back and disappear into the skull.
    def shape(t,r,under=0.):
        a,b=r*cos(t),r*sin(t)
        x=-.515-.326*b+1.53*a*(1.+.167*b)
        x+=.174*bell(a-.65,.31)*bell(b+.342,.179)-.232*bell(a-.8,.256)*bell(b+.132,.19)
        z=66.669+2.872*b+.132*a+.115*a*a
        lobe=bell(a-.05,.576)*bell(b+.788,.283)
        helix=bell(r-.885,.096)*(.69+.31*sin(t+.16))
        # A shallow Y-shaped ridge encloses the triangular fossa.
        stem=bell(a+.32-.48*b*b,.182)*bell(b+.107,.538)
        fork=bell(a+.34-.86*(b-.14),.163)*bell(b-.421,.28)
        upper=bell(a+.35,.125)*bell(b-.388,.302)
        tragus=bell(a-.66,.196)*bell(b+.155,.163)
        bowl=bell(a-.257,.313)*bell(b+.047,.335)
        curl=bell(b-.139+.16*a-.18*a*a,.089)*bell(a-.32,.38)
        y=7.96-.227*a+.14*b-.18*bell(r-.66,.119)
        y+=.618*helix+.36*stem+.272*fork+.191*upper+.522*tragus+.277*curl
        y+=.33*lobe-.456*bowl
        y+=.132*bell(b+.328,.104)*bell(a-.015,.364)
        y-=.432*bell(r-1.04,.072)
        y=y*(1.-under)+(6.06+.741*r)*under
        return x,s*y,z
    levels=[(.009+.991*(i/29)**.737,0.) for i in range(30)]
    levels.extend([(.982,.37),(.894,.7),(.61,.93),(.12,1.)])
    def dye(x,y,z):
        warm=tint(peach,rose,.263+.076*bell(z-65.,1.2))
        dark=.192+.286*bell(x+.228,.726)*bell(z-66.572,.796)
        dark+=.164*bell(x+1.13,.45)*bell(z-67.61,.661)
        return tint(warm,shade,max(.026,min(.74,dark+.45*(7.997-abs(y)))))
    solid([[shape(s*tau*j/58,r,d) for j in range(58)] for r,d in levels],
          lambda _:dye,'Skin')


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('FBF6F2')
    ink=colour('201C23')
    start,width,centre=1.475,3.476,3.133
    iris_z=68.749
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.375-.274*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def contours(u):
        f=max(.0001,sin(pi*u))**.79
        mid=68.625+.394*u+.036*s*(u-.4)-.05*bell(u-.096,.071)
        lower=mid-f*(.318+.185*u-.059*bell(u-.21,.174))
        upper=mid+f*(.635-.146*u+.058*bell(u-.392,.241)-.079*bell(u-.827,.16))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.201
        return lower+(rest-lower)*blink+.057*focus*f, upper+(rest-upper)*blink+.013*blink-.105*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('D8857D'),.94*bell(u,.115)+.41*bell(u-1,.168))
        return value(dye,(.927-.513*t**2.33)*(.606+.394*sin(pi*u)))
    # Keep the iris in front through every intermediate lid pose. The
    # sclera retreats faster than the iris as the lids cross the cornea.
    white_shift=.267
    iris_shift=.216
    assert .038+(white_shift-iris_shift)*blink>.03
    panel(lambda u,v:lid(u,v,-white_shift*blink),48,12,whites,'Skin',s<0)
    for top in (False,True):
        def rim(u,t):
            x,y,z=lid(u,top)
            f=max(.001,sin(pi*u))**.72
            d=f*(.886+.742*blink if top else -1.072+.383*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            # Ease the lower eyelid into the cheek over a longer arc.
            w=t if top else t**.749
            h=edge*(1.-w*w*(3.-2.*w))+f*(.063 if top else .007)*sin(pi*t)
            if top:
                h-=.056*f*bell(t-.372,.145)
            else:
                h-=.007*f*bell(t-.546,.28)
            if top: h+=.142*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.367 if top else .122)*(1-v)**1.08
            if top:
                dye+=.16*bell(v-.383,.132)*sin(pi*u)**.67
            else:
                dye+=.063*bell(v-.638,.184)*bell(u-.546,.413)
            dye+=.204*bell(u-.88,.29)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.108) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.077),z+.009*i+.002*i*i,.103-i*.024) for i in range(1,5)])
            tube(edge,[.004+.064*max(0.,sin(pi*i/52))**.87+.045*bell(i-39,7.72) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.208+.204*i/44+.023*sin(i*pi/22)) for i in range(3,43)],
                 [.003+.022*sin(pi*i/44)**.84 for i in range(3,43)],colour('975343'),'Skin',6)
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
                 [.004+.009*sin((i-6)*pi/32)**1.33 for i in range(6,39)],colour('FFE2C9'),'Skin',5)
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.003+.012*sin(i*pi/40) for i in range(41)],colour('AC675A'),'Skin',5)
            tube([lid(i/40,0,.092) for i in range(22,41)],
                 [.005+.019*sin(pi*(i-22)/18) for i in range(22,41)],colour('5B3338'),'Skin',5)
            tube([rim(i/37,.404+.078*i/37) for i in range(7,34)],
                 [.002+.006*sin((i-7)*pi/26) for i in range(7,34)],colour('DE9F82'),'Skin',5)
    def pupil(u,v):
        a=centre+1.356*(u-.5)
        h=sqrt(.689**2-(a-centre)**2)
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
        lines=.93+.139*sin(31*k+2*cos(7*k))+.14*cos(k*24+2*r)+.126*sin(k*52+17*r)
        ring=bell(r-.424,.056)+.35*bell(r-.523,.024)
        # Cool reflection of the sky high on the cornea and a thin, warm
        # broken crescent on the opposite side of the pupil.
        shade=value(colour('874E2E'),lines*max(.086,.419-1.38*b+.54*ring))
        edge=min(1.,max(0.,min((r-.322)*21.,(.645-r)*12.)))
        color=tint(colour('0C0E17'),shade,edge)
        sky=bell(b-.188-.17*a*s,.138)*bell(a+.16*s,.422)
        arc=bell(r-.503,.052)*bell(b+.247,.171)*bell(a-.353*s,.223)
        color=tint(color,colour('F8C486'),arc*.46)
        return tint(color,colour('9CBCD1'),.397*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.196*s,68.937,.091-.318*blink),(.048,.104,.084),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.359*s,68.868,.085-.312*blink),(.027,.051,.039),colour('ECFAFF'),'Skin',8,5)
    ell(eye(centre+.375*s,68.584,.077-.269*blink),(.022,.078,.032),colour('FFE1A9'),'Skin',8,5)

    # Taper to a sword tip beyond the peak. Short hairs at the root
    # stand upright while outer ones lie along the arch.
    def brow(u,v,d=.045):
        a=.877+4.82*u+.153*v-.125*focus*bell(u,.38)
        z=69.994+.944*u+.118*sin(3.326*u)-.082*bell(u-.98,.178)+.028*sin(6.12*u+s)
        z+=.064*bell(u-.679,.197)-.041*bell(u-.37,.144)
        z+=.043*s*sin(pi*u)-focus*(.354-.335*u)-.024*blink
        k=max(0.,sin(pi*u))**.721
        h=(.198+.352*k+.064*bell(u-.189,.182))*min(1.,(1.01-u)*3.526)
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        a=1.054*bell(u,.173)+.548*bell(v,.177)+.561*bell(v-1.,.221)
        a+=.062*(1.+sin(118*u+4*v))
        return tint(ink,colour('B98770'),min(.99,a))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(762+s)
    for i in range(88):
        u=.007+i*.01052
        t=rng.uniform(-.142,.354) if i%2 else rng.uniform(.671,1.134)
        reach=rng.uniform(.053,.165)*(.54+.71*u)
        rise=rng.uniform(.72,1.16) if u<.14 else rng.uniform(.32,.77)
        end=t+(rise if i%2 else -.59*rise)
        points=[brow(min(.999,u+reach*j/5),t+(end-t)*j/5+.134*sin(j*pi/5),.051+.019*sin(j*pi/5)) for j in range(6)]
        dye=tint(ink,colour('A76D54'),rng.uniform(.036,.211)+.491*bell(u,.152))
        tube(points,[.003,.014,.018,.017,.009,.002],dye,'Skin',4)
