"""Shen Ting, mountain mist portrait. Sculpt in rig centimetres, facing +X."""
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
    (58.29,8.08,.664,7.45),(58.43,8.68,1.62,6.38),(58.86,9.16,2.71,4.43),
    (59.46,9.34,3.58,1.14),(60.24,9.34,4.43,-2.31),(61.44,9.31,5.26,-5.06),
    (62.93,9.37,5.96,-7.23),(64.92,9.31,6.54,-8.61),(66.87,9.29,7.19,-9.04),
    (68.57,9.24,7.34,-9.22),(70.68,9.28,7.44,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
DORSUM=[
    (63.58,9.48,.65),(64.05,9.71,.59),(64.34,10.08,.55),(64.59,10.62,.71),
    (64.84,11.11,.802),(65.16,11.37,.89),(65.45,11.36,.862),(65.98,11.17,.809),
    (67.12,10.73,.782),(68.54,10.13,.932),(69.27,9.91,1.088),
    (70.46,9.75,1.49),(71.94,9.41,1.7),(73.24,9.34,1.77)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FBCDAD EE856A 995842 E39774 B16556 D7816D 6D322C'.split())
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
        cheek=.636*bell(a-4.51,2.72)*bell(z-66.84,2.31)
        cheek+=.146*bell(a-4.02,2.26)*bell(z-63.45,2.71)
        cheek+=.156*bell(a-5.12,1.42)*bell(z-68.63,1.44)
        cheek+=.106*bell(a-3.11,2.1)*bell(z-64.13,1.79)
        cheek-=.159*bell(a-5.47,1.35)*bell(z-64.21,1.61)
        cheek+=.081*bell(a-4.92,1.71)*bell(z-61.76,1.4)
        orbit=-.483*bell(a-3.02,2.12)*bell(z-69.19,1.08)
        orbit+=.457*bell(a-2.93,2.31)*bell(z-70.19-.13*(a-2),.837)
        orbit-=.134*bell(a-6.36,1.31)*bell(z-70.22,1.66)
        orbit+=.128*bell(a-3.12,1.78)*bell(z-67.92-.1*(a-3),.529)
        bridge=0.
        if 63.58<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.58)/.83,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        # Round lower lateral cartilages. Recess the alar crease gently.
        wing=.679*bell(a-1.134,.472)*bell(z-64.95,.468)
        wing+=.228*bell(a-.916,.497)*bell(z-65.29,.714)
        wing-=.126*bell(a-.933,.33)*bell(z-64.61,.153)
        wing-=.105*bell(a-1.641,.233)*bell(z-64.98,.459)
        wing+=.153*bell(a,.331)*bell(z-64.38,.34)
        mouth=.661*bell(a,2.34)*bell(z-62.88,1.36)
        mouth+=.073*bell(a-.41,.275)*bell(z-63.54,.664)
        mouth-=.054*bell(a,.257)*bell(z-63.67,.59)
        mouth+=.147*bell(a-2.47,1.44)*bell(z-62.73,1.83)
        mouth-=.084*bell(a-2.517,.47)*bell(z-62.55,.29)
        chin=.242*bell(a,2.209)*bell(z-59.93,1.194)
        chin-=.119*bell(a,1.79)*bell(z-61.21,.483)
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
        rise=2.16*arch*max(0.,min(1.,(65.41-z)/6.17))**2
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.292*bell(a-4.41,2.32)*bell(z-66.74,1.42)
        flush+=.214*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.185*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.436*bell(a-3.19,2.27)*bell(z-69.56,.929)
        tone+=.238*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.177*bell(a-2.38,1.43)*bell(z-68.07-.09*(a-2.5),.329)
        tone+=.213*bell(a-2.39,.431)*bell(z-62.49,.211)
        tone+=.146*bell(a-5.86,1.89)*bell(z-63.64,2.33)
        tone+=.222*bell(a-1.17,.673)*bell(z-67.48,2.25)
        tone+=.241*bell(a-1.09,.712)*bell(z-64.61,.277)
        tone+=.141*bell(a,1.63)*bell(z-61.43,.508)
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
        y=5.263*(u-.5)
        f=max(.0001,sin(pi*u))**.794
        centre=62.447+.144*(y/2.6315)**2+.027*y-.038*bell(y,.48)+.034*bell(abs(y)-.87,.572)-.014*bell(abs(y)-1.91,.48)
        z=centre+v*f*(.467+.097*bell(abs(y)-.774,.527) if top else -.599-.04*bell(abs(y)-.75,.71))
        gain=.134*(1.-v)+(.158 if top else .159)*sin(pi*v)
        return face(y,z,.009+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            f=sin(pi*(i%52+.5)/52)
            color=tint(upper if top else lower,peach,min(1.,.044+.952*v**1.72+.284*(1.-f)))
            return tint(color,line,.573*(1.-v)**6)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.003+(.016+.011*cos(i*pi/12)**2)*sin(i*pi/50)**.74 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.563+.838*u
            z=64.626+.151*u-.079*sin(pi*u)+.154*(v-.49)*max(.001,sin(pi*u))**.72
            return face(s*a,z,.019)
        def dark(i):
            return tint(colour('66322C'),warm,.66*(1.-sin(pi*(i%24+.5)/24))+.12*(i//24)/5)
        panel(nostril,24,5,dark,'Skin',s<0)
        base=tint(peach,rose,.23)
        # Back the projecting helix along its entire length. Thin ridges
        # otherwise separate from the far ear in a three-quarter view.
        ell((-.67,7.02*s,66.72),(1.49,1.422,2.854),base,'Skin',24,16)
        ell((-.491,7.936*s,66.94),(1.217,.564,2.215),tint(base,rose,.19),'Skin',19,13)
        ell((-.57,7.88*s,67.84),(1.17,.556,1.353),base,'Skin',18,12)
        ell((-.46,8.219*s,66.78),(.911,.353,1.684),tint(base,shade,.57),'Skin',18,14)
        def ear(path,r,swatch):
            smooth([(x,s*y,z) for x,y,z in path],r,swatch,'Skin',8)
        ear([(.11,7.99,64.55),(-1.22,8.1,65.61),(-1.81,8.21,67.4),(-1.39,8.23,68.89),
             (-.39,8.24,69.34),(.74,8.19,68.72),(.56,8.44,68.09),(.11,8.55,67.87)],
            [.048,.22,.291,.322,.33,.245,.16,.049],tint(peach,rose,.14))
        ear([(.38,8.31,65.26),(-.68,8.53,65.94),(-.91,8.56,67.01),(-.36,8.518,68.34)],
            [.071,.161,.18,.04],base)
        ear([(-.82,8.55,66.93),(-.31,8.589,67.51),(.01,8.541,67.66)],[.08,.125,.04],base)
        ell((.527,8.451*s,66.55),(.316,.138,.438),tint(base,rose,.3),'Skin',10,7)
        _sculpt(s,panel,face,pigment,shade,artist=eye)


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('F6EDE1')
    ink=colour('251B1D')
    start,width,centre=1.476,3.446,3.11
    iris_z=68.804
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.389-.284*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def contours(u):
        f=max(.0001,sin(pi*u))**.79
        mid=68.615+.411*u+.041*s*(u-.4)-.041*bell(u-.13,.119)
        lower=mid-f*(.309+.145*u-.024*bell(u-.21,.15))
        upper=mid+f*(.606-.149*u+.048*bell(u-.369,.236)-.034*bell(u-.82,.17))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.243
        return lower+(rest-lower)*blink+.028*focus*f, upper+(rest-upper)*blink+.013*blink-.09*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('C57361'),.74*bell(u,.135)+.43*bell(u-1,.143))
        return value(dye,(.937-.595*t**2.26)*(.63+.37*sin(pi*u)))
    # Keep the iris in front through every intermediate lid pose. The
    # sclera retreats faster than the iris as the lids cross the cornea.
    white_shift=.183
    iris_shift=.137
    assert .038+(white_shift-iris_shift)*blink>.03
    panel(lambda u,v:lid(u,v,-white_shift*blink),48,12,whites,'Skin',s<0)
    for top in (False,True):
        def rim(u,t):
            x,y,z=lid(u,top)
            f=max(.001,sin(pi*u))**.72
            d=f*(.886+.742*blink if top else -.97+.276*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            # Ease the lower eyelid into the cheek over a longer arc.
            w=t if top else t**.84
            h=edge*(1.-w*w*(3.-2.*w))+f*(.047 if top else .003)*sin(pi*t)
            if top: h+=.142*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.436 if top else .17)*(1-v)**1.24
            dye+=.204*bell(u-.88,.29)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.108) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.077),z+.009*i+.002*i*i,.103-i*.024) for i in range(1,5)])
            tube(edge,[.004+.059*max(0.,sin(pi*i/52))**.91+.035*bell(i-40,7.91) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.208+.204*i/44+.023*sin(i*pi/22)) for i in range(3,43)],
                 [.003+.022*sin(pi*i/44)**.84 for i in range(3,43)],colour('9D5D49'),'Skin',6)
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
                 [.004+.009*sin((i-6)*pi/32)**1.33 for i in range(6,39)],colour('FDCBAD'),'Skin',5)
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.003+.012*sin(i*pi/40) for i in range(41)],colour('AC675A'),'Skin',5)
            tube([lid(i/40,0,.092) for i in range(22,41)],
                 [.005+.019*sin(pi*(i-22)/18) for i in range(22,41)],colour('60362F'),'Skin',5)
            tube([rim(i/37,.404+.078*i/37) for i in range(7,34)],
                 [.002+.006*sin((i-7)*pi/26) for i in range(7,34)],colour('DE9F82'),'Skin',5)
    def pupil(u,v):
        a=centre+1.30*(u-.5)
        h=sqrt(.656**2-(a-centre)**2)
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
        ring=bell(r-.391,.067)
        # Cool reflection of the sky high on the cornea and a thin, warm
        # broken crescent on the opposite side of the pupil.
        shade=value(colour('7C4828'),lines*max(.106,.467-1.27*b+.59*ring))
        edge=min(1.,max(0.,min((r-.294)*17.,(.633-r)*12.)))
        color=tint(colour('100F17'),shade,edge)
        sky=bell(b-.157,.103)*bell(a+.14*s,.391)
        return tint(color,colour('8EA3B4'),.35*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.216*s,68.954,.082-.236*blink),(.047,.094,.076),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.347*s,68.86,.079-.238*blink),(.03,.041,.033),colour('ECFAFF'),'Skin',8,5)
    ell(eye(centre+.349*s,68.603,.069-.17*blink),(.022,.063,.022),colour('FFE1A9'),'Skin',8,5)

    # Taper to a sword tip beyond the peak. Short hairs at the root
    # stand upright while outer ones lie along the arch.
    def brow(u,v,d=.045):
        a=.911+4.764*u+.177*v-.122*focus*bell(u,.38)
        z=69.982+1.014*u+.113*sin(3.625*u)-.189*bell(u-.979,.183)+.018*sin(7.*u+s)
        z+=.043*s*sin(pi*u)-focus*(.295-.31*u)-.024*blink
        k=max(0.,sin(pi*u))**.721
        h=(.182+.399*k+.082*bell(u-.262,.169))*min(1.,(1.006-u)*2.879)
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        a=1.24*bell(u,.159)+.556*bell(v,.184)+.489*bell(v-1.,.211)
        a+=.062*(1.+sin(118*u+4*v))
        return tint(ink,colour('B98770'),min(.99,a))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(719+s)
    for i in range(80):
        u=.006+i*.0114
        t=rng.uniform(-.142,.354) if i%2 else rng.uniform(.671,1.134)
        reach=rng.uniform(.064,.152)*(.68+.64*u)
        rise=rng.uniform(.63,.99) if u<.14 else rng.uniform(.32,.77)
        end=t+(rise if i%2 else -.59*rise)
        points=[brow(min(.999,u+reach*j/5),t+(end-t)*j/5+.134*sin(j*pi/5),.051+.019*sin(j*pi/5)) for j in range(6)]
        dye=tint(ink,colour('966450'),rng.uniform(.012,.173)+.47*bell(u,.146))
        tube(points,[.003,.013,.019,.016,.01,.002],dye,'Skin',4)
