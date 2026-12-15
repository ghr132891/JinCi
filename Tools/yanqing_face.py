"""Shen Ting, Yanqing portrait. Sculpt in rig centimetres, facing +X."""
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
    (58.47,8.115,.63,7.79),(58.66,8.68,1.58,6.26),(59.06,9.115,2.694,3.69),
    (59.84,9.294,3.643,.57),(60.53,9.348,4.329,-2.11),(61.23,9.329,4.95,-4.66),
    (62.09,9.336,5.521,-6.355),(63.04,9.294,5.869,-7.681),(64.22,9.227,6.231,-8.34),
    (65.58,9.139,6.694,-8.85),(66.99,9.203,7.162,-9.09),
    (68.57,9.24,7.32,-9.22),(70.68,9.31,7.46,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
# Tip, supratip and radix are sculpted separately. The nasal root
# broadens and recedes underneath the medial ends of the brows.
DORSUM=[
    (63.54,9.62,.919),(63.99,9.689,.717),(64.297,9.874,.564),
    (64.511,10.294,.546),(64.741,10.981,.719),(65.062,11.332,.756),
    (65.387,11.388,.692),(65.926,11.211,.667),(66.828,10.882,.696),
    (67.683,10.584,.774),(68.547,10.227,.899),(69.297,9.927,1.125),
    (70.051,9.939,1.534),(71.26,9.659,1.835),(73.24,9.34,2.09)]



def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FFD1B1 E67E74 995E53 ED9C80 9C514E C96B5F 57282C'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.29*bell(y,1.151)*bell(z-56.76,1.02)+.131*bell(y,1.32)*bell(z-55.08,1.24)
        relief+=.227*bell(abs(y)-1.83-.43*(z-53.87),1.31)
        relief-=.225*bell(y,1.76)*bell(z-53.78,1.83)
        return cx+rx*cos(a)+max(0.,cos(a))*relief,y,z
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
        rim=66.517+.539*(a-3.71)
        cheek=.649*bell(a-4.34,2.691)*bell(z-rim,2.153)
        cheek+=.209*bell(a-2.968,2.516)*bell(z-65.32,2.443)
        cheek+=.135*bell(a-5.21,1.268)*bell(z-68.12,1.63)
        cheek-=.207*bell(a-4.686,1.79)*bell(z-64.18,1.886)
        cheek+=.187*bell(a-5.074,1.407)*bell(z-62.284,1.618)
        cheek-=.046*bell(a-3.417,1.326)*bell(z-62.377,1.028)
        # Carry the low brow ridge down into the inner corner of the orbit.
        # Its outer third lifts away from the receding temple.
        orbit=-.393*bell(a-3.264,2.41)*bell(z-69.234,1.194)
        orbit+=.493*bell(a-3.216,2.687)*bell(z-70.244-.125*(a-2),.928)
        orbit-=.173*bell(a-6.09,1.28)*bell(z-70.053,1.94)
        orbit+=.094*bell(a-3.07,1.826)*bell(z-67.828-.098*(a-3),.59)
        orbit-=.012*bell(a-2.29,1.408)*bell(z-67.31+.226*(a-2.5),.365)
        orbit+=.081*bell(a-1.428,1.15)*bell(z-69.628,1.187)
        bridge=0.
        if 63.58<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.58)/.83,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        # Curve each ala back around a tilted aperture. The columella
        # descends between the openings independently of the two alar rims.
        level=64.603+.178*(a-.91)+.327*(a-.89)**2
        wing=.327*bell(a-1.024,.422)*bell(z-64.986,.461)
        wing+=.118*bell(a-1.031,.665)*bell(z-65.163,.791)
        wing-=.059*bell(a-.926,.27)*bell(z-level,.168)
        wing-=.061*bell(a-1.476,.27)*bell(z-65.042,.469)
        wing+=.132*bell(a,.362)*bell(z-64.45,.374)
        wing+=.064*bell(a-.398,.298)*bell(z-65.109,.352)
        # The lower lip rolls towards the chin. Use a longer philtrum
        # beyond the tubercle and widen the dental arc behind the corners.
        mouth=.464*bell(a,2.676)*bell(z-62.862,1.415)
        mouth+=.066*bell(a-.431+.139*(z-63.36),.214)*bell(z-63.68,.719)
        mouth-=.019*bell(a,.241)*bell(z-63.713,.438)
        mouth+=.316*bell(a-1.931,1.389)*bell(z-62.574,1.466)
        mouth-=.088*bell(a-2.527,.398)*bell(z-62.681,.315)
        mouth+=.224*bell(a,1.899)*bell(z-62.159+.038*a,.614)
        mouth+=.094*bell(a,1.646)*bell(z-63.107,.524)
        chin=.313*bell(a,1.997)*bell(z-60.162,1.044)
        chin-=.093*bell(a,1.697)*bell(z-61.49-.061*a,.447)
        chin+=.094*bell(a-1.521,1.304)*bell(z-60.029,.794)
        return cheek+orbit+bridge+wing+mouth+chin

    def face(y,z,h=0.):
        rx,ry,cx=skull(z)
        return cx+rx*sqrt(max(0.,1.-(y/ry)**2))+relief(abs(y),z)+h,y,z

    def pt(a,z):
        rx,ry,cx=skull(z)
        c=cos(a)
        x,y=cx+rx*c,ry*sin(a)
        # Recede under the jaw and lift again behind the mandibular angle.
        # Finish the back of the jaw on a rising tangent beneath the ear.
        rear=max(0.,min(1.,(8.43-x)/10.61))
        arch=rear*(.66+.34*rear*(3.-2.*rear))
        rise=1.55*arch*max(0.,min(1.,(65.41-z)/6.17))**2
        rise+=.142*bell(x-4.81,2.86)*bell(abs(y)-3.77,2.37)*bell(z-60.31,1.675)
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.224*bell(a-4.28,2.19)*bell(z-66.54-.327*(a-4.1),1.627)
        flush+=.146*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.134*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.307*bell(a-3.27,2.212)*bell(z-69.537,.959)
        tone+=.186*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.092*bell(a-2.68,1.42)*bell(z-67.72+.126*(a-2.5),.323)
        tone+=.048*bell(a-4.36,1.38)*bell(z-67.94-.281*(a-4.),.452)
        tone+=.207*bell(a-2.34,.359)*bell(z-62.805,.199)
        tone+=.199*bell(a-5.231,1.838)*bell(z-64.317-.37*(a-5.),2.367)
        tone+=.022*bell(a-1.46+.13*(z-67),.957)*bell(z-67.48,1.898)
        tone+=.082*bell(a-1.078,.476)*bell(z-64.621,.241)
        tone+=.057*bell(a,1.441)*bell(z-61.534-.041*a,.376)
        tone+=.063*bell(a,.353)*bell(z-63.59,.681)
        fade=min(1.,max(0.,x*.36))
        return tint(tint(peach,rose,fade*flush),shade,fade*tone)

    # Denser near the nose and lips. Each ring closes behind the ears.
    angles=[.53*j/42 for j in range(-42,42)]
    angles+=[.53+.68*j/22 for j in range(22)]
    angles+=[1.21+(tau-2.42)*j/36 for j in range(36)]
    angles+=[-1.21+.68*j/22 for j in range(22)]
    # A single watertight set of loops from the collar to the crown.
    # Each guide describes a cross section of the jaw by its moving
    # front, width and rear, and three independent vertical landmarks.
    # The chin folds forward over the throat. The ramus keeps climbing.
    guides=[
        (4.53,4.832,-5.189, 57.67,57.73,57.81),
        (4.42,4.658,-5.107, 58.36,58.51,58.72),
        (4.67,4.559,-5.054, 58.94,59.25,59.62),
        (5.45,4.528,-5.039, 59.28,59.91,60.43),
        (6.55,4.573,-5.076, 59.13,60.50,61.05),
        (7.87,4.681,-5.184, 58.61,61.01,61.54),
        (8.82,4.89,-5.386, 58.77,61.46,61.96),
        (9.27,5.122,-5.559, 59.48,61.81,62.22),
        (9.31,5.294,-5.727, 60.69,62.08,62.36)]
    def guide(a,row):
        front,width,back,tip,side,nape=row
        c=cos(a)
        x=.5*(front+back+(front-back)*c)
        # Flatten the side slightly under the angle of the jaw, with
        # a narrower tuck beneath the chin and a low, curved chin pad.
        y=width*sin(a)*(1.-.202*max(0.,c)**2*bell(tip-58.77,1.65))
        z=side+(tip-side)*max(0.,c)**1.34+(nape-side)*max(0.,-c)**1.56
        x+=relief(abs(y),tip)*max(0.,c)**4*min(1.,max(0.,(tip-58.4)/1.34))
        return x,y,z
    def rail(a):
        path=[throat(a,56.22),throat(a,56.86)]
        path.extend(guide(a,row) for row in guides)
        path.extend([pt(a,61.82),pt(a,62.196)])
        return [(i,*point) for i,point in enumerate(path)]
    rails=[rail(a) for a in angles]
    rings=[[throat(a,49.+.655*j) for a in angles] for j in range(12)]
    rings+=[[section(curve,1.+j/3.) for curve in rails] for j in range(30)]
    heights=[61.82+.094*i for i in range(44)]
    heights+=[65.96+.154*i for i in range(42)]+[72.46,73.3,74.,75.2,76.1,78.,79.4,80.4,81.75,82.45]
    rings.extend([pt(a,z) for a in angles] for z in heights)
    # Put the angle just ahead of the ear. Beneath it the soft tissue
    # falls away to the throat instead of matching the width of the jaw.
    # Vary the height with X so no horizontal band reaches the cheek.
    for ring in rings:
        for j,(x,y,z) in enumerate(ring):
            side=min(1.,max(0.,(abs(y)-1.35)/2.55))
            side=side*side*(3.-2.*side)
            along=side*bell(x-2.64,4.83)
            rim=61.88-.36*(x-.72)-.177*bell(x-3.75,1.89)
            plane=.193*bell(z-rim-.58,1.16)-.245*bell(z-rim+1.14,1.56)
            shift=along*plane
            dz=along*(.41-.136*x)*bell(z-61.,2.41)
            ring[j]=(x,y+shift*(1 if y>0. else -1),z+dz)

    # Spread the bend over a finite strip on each meridian. Using
    # opposite lengths as weights preserves straight, unevenly sampled
    # stretches, especially where the close lip rings meet the jaw.
    for _ in range(14):
        old=rings[:]
        for k in range(11,66):
            rings[k]=old[k][:]
            for j,(lo,mid,hi) in enumerate(zip(old[k-1],old[k],old[k+1])):
                x,y,z=mid
                w=min(1.,max(0.,(abs(y)-1.24)/2.54))
                w=max(w,min(1.,max(0.,(6.91-x)/3.)))
                amp=(.062+.439*w*w*(3.-2.*w))*min(1.,max(0.,(64.-z)/.98))
                if x>7.: amp*=min(1.,max(0.,(62.-z)/.57))
                left=sqrt(sum((a-b)**2 for a,b in zip(lo,mid)))
                right=sqrt(sum((a-b)**2 for a,b in zip(mid,hi)))
                t=left/(left+right)
                rings[k][j]=tuple(b+amp*((1.-t)*a+t*c-b) for a,b,c in zip(lo,mid,hi))

    def skin(x,y,z):
        throat=.089+.137*bell(z-58.83,2.085)+.047*bell(abs(y)-2.32,1.29)
        t=min(1.,max(0.,(z-56.86+.09*x)/5.32))
        return tint(tint(peach,warm,throat),pigment(x,y,z),t*t*(3.-2.*t))
    solid(rings,lambda _:skin,'Skin')
    print('JC_YANQING_HEAD rows',len(rings),'columns',len(angles),'single surface')

    # The upper and lower lips meet along a shared, asymmetric seam.
    def mouth(u,v,top):
        y=5.141*(u-.5)
        f=max(.0001,sin(pi*u))**.761
        centre=62.605+.014*y+.084*(y/2.54)**2-.068*bell(y,.442)
        centre+=.047*bell(abs(y)-.721,.469)-.054*bell(abs(y)-1.633,.676)
        centre+=.117*bell(y-2.43,.461)+.073*bell(y+2.405,.446)
        peak=bell(abs(y)-.571,.393)
        h=.503+.143*peak-.061*bell(y,.32) if top else -.733-.016*bell(abs(y)-.74,.611)
        z=centre+v*f*h
        gain=.079*(1.-v)+(.173 if top else .191)*sin(pi*v)
        gain+=.039*sin(pi*v)**2*(bell(y,.471) if top else bell(abs(y)-.619,.597))
        return face(y,z,.012+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            u0=(i%52+.5)/52
            f=sin(pi*u0)
            color=tint(upper if top else lower,peach,min(1.,.163+.765*v**1.759+.369*(1.-f)+.023*sin(109.*u0+2.*v)))
            if not top:
                color=tint(color,peach,.135*bell(v-.423,.188)*f)
            return tint(color,line,.855*(1.-v)**6)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.002+(.012+.011*bell(i-25,3.4)+.009*bell(abs(i-25)-19.,3.))*sin(i*pi/50)**.594 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.564+.629*u
            z=64.617+.191*u-.074*sin(pi*u)+.114*(v-.49)*max(.001,sin(pi*u))**.76
            return face(s*a,z,.019)
        def dark(i):
            return tint(colour('71443D'),warm,.72*(1.-sin(pi*(i%24+.5)/24))+.154*(i//24)/5)
        panel(nostril,24,5,dark,'Skin',s<0)
        # Tip the outer helix ahead of the concha. Keep the root seated
        # in the skull; only the exposed shell opens towards the camera.
        first=len(geo.verts)
        auricle(s,peach,rose,shade)
        for i in range(first,len(geo.verts)):
            x,y,z=geo.verts[i]
            turn=.357*min(1.,max(0.,(abs(y)-6.16)/1.4))
            u=x+.515
            v=s*y-7.81
            geo.verts[i]=(u*cos(turn)+v*sin(turn)-.434,
                          s*(7.618+.953*v*cos(turn)-u*sin(turn)),66.547+.918*(z-66.78))
        _sculpt(s,panel,face,pigment,shade,artist=eye)


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('FFF4F0')
    ink=colour('231D22')
    start,width,centre=1.346,3.869,3.164
    iris_z=68.823+.012*s
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.811
        # Keep the corneal bulge off the inner corner in profile.
        h=f*(.272-.201*(z-iris_z)**2)+.067*bell(a-centre,.704)*f
        return face(s*a,z,h+.032+d)
    def contours(u):
        # A shallow outer point, a rounded lower arc below the pupil and
        # a small downward hook to the warm inner corner.
        f=max(.0001,sin(pi*u))**.766
        mid=68.561+.492*u+.034*s*(u-.51)-.099*bell(u-.061,.097)
        lower=mid-f*(.348+.197*u-.114*bell(u-.11,.172)-.058*bell(u-.841,.138))
        upper=mid+f*(.593-.226*u+.122*bell(u-.325,.223)-.042*bell(u-.821,.166))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*(.214+.05*bell(u-.563,.273))
        return lower+(rest-lower)*blink+.071*focus*f, upper+(rest-upper)*blink+.013*blink-.098*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('DB958C'),1.03*bell(u,.148)+.476*bell(u-1,.177))
        return value(dye,( .966-.478*t**2.27)*(.637+.354*sin(pi*u)))
    # Keep the iris in front through every intermediate lid pose. The
    # sclera retreats faster than the iris as the lids cross the cornea.
    white_shift=.462
    iris_shift=.383
    assert .038+(white_shift-iris_shift)*blink>.03
    panel(lambda u,v:lid(u,v,-white_shift*blink),48,12,whites,'Skin',s<0)
    for top in (False,True):
        def rim(u,t):
            x,y,z=lid(u,top)
            f=max(.001,sin(pi*u))**.72
            # Keep the border stationary where the mobile lid meets the
            # brow or cheek. The remaining tissue follows the closing edge.
            anchor=contours(u)[int(top)]+f*(.896 if top else -.956)
            z1=z+t*(anchor-z)
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            # Ease the lower eyelid into the cheek over a longer arc.
            w=t if top else t**.719
            h=edge*(1.-w*w*(3.-2.*w))+f*(.067 if top else .015)*sin(pi*t)
            if top:
                h-=(.041-.035*blink)*f*bell(t-.366,.164)
            else:
                # A raised lid margin, then a soft fold turning into cheek.
                h+=.012*f*bell(t-.287,.201)-.008*f*bell(t-.651,.174)
            if top: h+=.094*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.418 if top else .189)*(1-v)**1.08
            if top:
                dye+=.215*bell(v-.381,.146)*sin(pi*u)**.73
            else:
                dye+=.034*bell(v-.654,.141)*bell(u-.406,.384)
            dye+=.169*bell(u-.88,.26)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.099) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.062),z+.029*i-.002*i*i,.09-i*.017) for i in range(1,5)])
            tube(edge,[.003+.057*max(0.,sin(pi*i/52))**.937+.031*bell(i-38,7.9) for i in range(53)],ink,'Skin',7)
            # The moving fold is modelled by rim(). A second floating
            # stroke above the lashes splits the silhouette during closure.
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
        a=centre+1.319*(u-.5)
        h=sqrt(.663**2-(a-centre)**2)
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
        ring=bell(r-.433,.086)+.29*bell(r-.494,.036)
        shade=value(colour('68381E'),lines*max(.148,.512-1.362*b+.572*ring))
        edge=min(1.,max(0.,min((r-.321)*24.,(.632-r)*16.)))
        color=tint(colour('100F18'),shade,edge)
        sky=bell(b-.185-.24*a*s,.126)*bell(a+.149*s,.416)
        arc=bell(r-.459,.066)*bell(b+.286,.186)*bell(a-.246*s,.215)
        color=tint(color,colour('FFCA8B'),arc*.358)
        return tint(color,colour('A3BBC8'),.347*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.206*s,68.946,.101-.463*blink),(.046,.094,.079),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.342*s,68.91,.087-.441*blink),(.022,.039,.035),colour('E5F4FA'),'Skin',8,5)
    ell(eye(centre+.328*s,68.501,.081-.432*blink),(.024,.083,.029),colour('FEDAA5'),'Skin',8,5)

    # Low, nearly straight medial brow, lifted at the outer third.
    # The two streams converge above the temple into a tapered point.
    def brow(u,v,d=.045):
        root=min(1.,u/.189)**.747
        a=.913+5.042*u+.117*v-.099*focus*bell(u,.361)
        a+=.275*(1.-root)*(v-.451)
        z=70.188+.786*u-.113*bell(u-.195,.213)
        z+=.161*bell(u-.707,.204)-.234*bell(u-1.,.138)
        z+=.094*s*sin(pi*u+.174)-focus*(.344-.307*u)-.027*blink
        h=(.351+.236*sin(pi*u)+.177*bell(u-.237,.207))*(.495+.505*root)
        h*=max(.01,min(1.,(1.006-u)*3.467))**1.042
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        k=.781*bell(u,.164)+.471*bell(v,.214)+.543*bell(v-1.,.186)
        k+=.036*(1.+sin(136*u+7*v+sin(63.*u-4.*v)))+.027*bell(u-.461,.298)
        return tint(ink,colour('D1997C'),min(1.,k))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(648+s)
    for i in range(106):
        u=.012+i*.0088+.009*sin(i*1.86)
        root=bell(u,.241)
        low=i%3!=1
        v=rng.uniform(-.092,.211) if low else rng.uniform(.825,1.087)
        reach=rng.uniform(.111,.204)*(.982-.714*root)
        rise=rng.uniform(.371,.622)+.443*root
        end=v+(rise if low else -.865*rise)
        path=[]
        for j in range(6):
            t=j/5.
            a=min(.998,u+reach*t)
            b=v+(end-v)*t+(.075+.067*root)*sin(t*pi)
            path.append(brow(a,b,.054+.024*sin(t*pi)))
        dye=tint(ink,colour('8B5C4B'),rng.uniform(.014,.147)+.179*root)
        tube(path,[.002,.011,.014,.012,.005,.0015],dye,'Skin',4)
