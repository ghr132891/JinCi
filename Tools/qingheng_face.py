"""Shen Ting, Qingheng portrait. Sculpt in rig centimetres, facing +X."""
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
    (62.09,9.358,5.493,-6.355),(63.04,9.342,5.909,-7.681),(64.22,9.271,6.272,-8.34),
    (65.58,9.189,6.626,-8.85),(66.99,9.242,7.049,-9.09),
    (68.57,9.24,7.32,-9.22),(70.68,9.31,7.46,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
# Tip, supratip and radix are sculpted separately. The nasal root
# broadens and recedes underneath the medial ends of the brows.
DORSUM=[
    (63.54,9.58,.985),(63.99,9.724,.846),(64.294,9.916,.618),
    (64.521,10.349,.607),(64.782,10.911,.754),(65.091,11.231,.857),
    (65.46,11.278,.843),(65.938,11.183,.793),(66.836,10.834,.845),
    (67.688,10.504,.905),(68.571,10.042,1.126),(69.334,9.889,1.382),
    (70.043,9.902,1.629),(71.26,9.621,1.946),(73.24,9.34,2.09)]



def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FFD1B8 F08B7C AF6E64 F1A98D AD5051 D36A67 713336'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.29*bell(y,1.151)*bell(z-56.76,1.02)+.131*bell(y,1.32)*bell(z-55.08,1.24)
        relief+=.227*bell(abs(y)-1.83-.43*(z-53.87),1.31)
        relief-=.225*bell(y,1.76)*bell(z-53.78,1.83)
        return cx+rx*cos(a)+max(0.,cos(a))*relief,y,z
    def flesh(x,y,z):
        f=.071+.21*bell(z-59.1,2.47)+.065*bell(abs(y)-2.4,1.19)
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
        rim=66.483+.415*(a-3.71)
        cheek=.471*bell(a-4.517,2.865)*bell(z-rim,2.461)
        cheek+=.222*bell(a-2.934,2.38)*bell(z-65.067,2.548)
        cheek+=.135*bell(a-5.21,1.268)*bell(z-68.12,1.63)
        cheek-=.042*bell(a-5.121,1.96)*bell(z-64.29,1.959)
        cheek+=.117*bell(a-5.35,1.571)*bell(z-62.038,1.746)
        cheek-=.046*bell(a-3.417,1.326)*bell(z-62.377,1.028)
        # Carry the low brow ridge down into the inner corner of the orbit.
        # Its outer third lifts away from the receding temple.
        orbit=-.303*bell(a-3.22,2.32)*bell(z-69.173,1.084)
        orbit+=.398*bell(a-3.113,2.771)*bell(z-70.236-.193*(a-2),.914)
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
        wing=.439*bell(a-1.109,.482)*bell(z-65.031,.473)
        wing+=.139*bell(a-1.096,.686)*bell(z-65.263,.818)
        wing-=.082*bell(a-.908,.283)*bell(z-level,.177)
        wing-=.074*bell(a-1.567,.297)*bell(z-65.022,.436)
        wing+=.091*bell(a,.415)*bell(z-64.431,.423)
        wing+=.064*bell(a-.398,.298)*bell(z-65.109,.352)
        # The lower lip rolls towards the chin. Use a longer philtrum
        # beyond the tubercle and widen the dental arc behind the corners.
        mouth=.457*bell(a,2.863)*bell(z-62.93,1.528)
        mouth+=.082*bell(a-.433+.119*(z-63.36),.234)*bell(z-63.68,.631)
        mouth-=.019*bell(a,.241)*bell(z-63.713,.438)
        mouth+=.316*bell(a-1.931,1.389)*bell(z-62.574,1.466)
        mouth-=.053*bell(a-2.461,.434)*bell(z-62.692,.293)
        mouth+=.184*bell(a,1.97)*bell(z-62.079+.022*a,.788)
        mouth+=.094*bell(a,1.646)*bell(z-63.107,.524)
        chin=.194*bell(a,1.899)*bell(z-60.188,1.106)
        chin-=.035*bell(a,1.641)*bell(z-61.399-.041*a,.419)
        chin+=.068*bell(a-1.521,1.588)*bell(z-59.993,.847)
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
        rise=1.55*arch*max(0.,min(1.,(65.41-z)/6.17))**2
        rise+=.142*bell(x-4.81,2.86)*bell(abs(y)-3.77,2.37)*bell(z-60.31,1.675)
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.208*bell(a-4.14,2.29)*bell(z-66.48-.161*(a-4.1),1.95)
        flush+=.146*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.134*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.276*bell(a-3.19,2.27)*bell(z-69.56,.929)
        tone+=.186*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.092*bell(a-2.68,1.42)*bell(z-67.72+.126*(a-2.5),.323)
        tone+=.048*bell(a-4.36,1.38)*bell(z-67.94-.281*(a-4.),.452)
        tone+=.207*bell(a-2.34,.359)*bell(z-62.805,.199)
        tone+=.141*bell(a-5.86,1.82)*bell(z-63.807,2.62)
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
    heights=[58.47+.159*i for i in range(21)]+[61.82+.094*i for i in range(44)]
    heights+=[65.96+.154*i for i in range(42)]+[72.46,73.3,74.,75.2,76.1,78.,79.4,80.4,81.75,82.45]
    solid([[pt(a,z) for a in angles] for z in heights],lambda _:pigment,'Skin')

    # The upper and lower lips meet along a shared, asymmetric seam.
    def mouth(u,v,top):
        y=5.107*(u-.5)
        f=max(.0001,sin(pi*u))**.761
        centre=62.674+.009*y+.052*(y/2.54)**2-.042*bell(y,.48)
        centre+=.025*bell(abs(y)-.757,.432)-.044*bell(abs(y)-1.678,.696)
        centre+=.093*bell(y-2.342,.453)+.044*bell(y+2.263,.391)
        peak=bell(abs(y)-.571,.393)
        h=.555+.093*peak-.026*bell(y,.332) if top else -.721-.043*bell(abs(y)-.61,.676)
        z=centre+v*f*h
        gain=.079*(1.-v)+(.166 if top else .128)*sin(pi*v)
        gain+=.039*sin(pi*v)**2*(bell(y,.471) if top else bell(abs(y)-.619,.597))
        return face(y,z,.012+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            u0=(i%52+.5)/52
            f=sin(pi*u0)
            color=tint(upper if top else lower,peach,min(1.,.076+.916*v**2.061+.354*(1.-f)+.027*sin(109.*u0+2.*v)))
            if not top:
                color=tint(color,peach,.177*bell(v-.429,.117)*f)
            return tint(color,line,.855*(1.-v)**6)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.002+(.012+.011*bell(i-25,3.4)+.009*bell(abs(i-25)-19.,3.))*sin(i*pi/50)**.594 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.576+.735*u
            z=64.593+.201*u-.044*sin(pi*u)+.153*(v-.49)*max(.001,sin(pi*u))**.76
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
            turn=.346*min(1.,max(0.,(abs(y)-6.16)/1.4))
            u=x+.515
            v=s*y-7.81
            geo.verts[i]=(u*cos(turn)+v*sin(turn)-.434,
                          s*(7.614+.965*v*cos(turn)-u*sin(turn)),66.61+.957*(z-66.78))
        _sculpt(s,panel,face,pigment,shade,artist=eye)


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('FFF4F0')
    ink=colour('231D22')
    start,width,centre=1.483,3.622,3.071
    iris_z=68.843+.007*s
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
        mid=68.548+.501*u+.026*s*(u-.51)-.082*bell(u-.061,.092)
        lower=mid-f*(.341+.187*u-.119*bell(u-.139,.156)-.082*bell(u-.847,.166))
        upper=mid+f*(.584-.183*u+.072*bell(u-.358,.269)-.039*bell(u-.839,.181))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.207
        return lower+(rest-lower)*blink+.071*focus*f, upper+(rest-upper)*blink+.013*blink-.098*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('DB958C'),1.03*bell(u,.148)+.476*bell(u-1,.177))
        return value(dye,( .961-.514*t**2.57)*(.637+.354*sin(pi*u)))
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
                h-=(.046-.026*blink)*f*bell(t-.366,.164)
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
                dye+=.237*bell(v-.366,.109)*sin(pi*u)**.67
            else:
                dye+=.034*bell(v-.654,.141)*bell(u-.406,.384)
            dye+=.169*bell(u-.88,.26)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.099) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.062),z+.029*i-.002*i*i,.09-i*.017) for i in range(1,5)])
            tube(edge,[.003+.054*max(0.,sin(pi*i/52))**.873+.024*bell(i-38,8.6) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.299+.084*i/44+.024*sin(i*pi/22)) for i in range(3,43)],
                 [.002+.016*sin(pi*i/44)**.92 for i in range(3,43)],colour('885653'),'Skin',6)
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
        ring=bell(r-.412,.081)+.29*bell(r-.494,.036)
        shade=value(colour('703E26'),lines*max(.136,.489-1.275*b+.468*ring))
        edge=min(1.,max(0.,min((r-.337)*24.,(.632-r)*15.)))
        color=tint(colour('100F18'),shade,edge)
        sky=bell(b-.167-.26*a*s,.134)*bell(a+.149*s,.436)
        arc=bell(r-.459,.066)*bell(b+.286,.186)*bell(a-.246*s,.215)
        color=tint(color,colour('ECB976'),arc*.358)
        return tint(color,colour('99B7CA'),.291*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.192*s,68.979,.099-.463*blink),(.049,.103,.087),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.342*s,68.91,.087-.441*blink),(.022,.039,.035),colour('E5F4FA'),'Skin',8,5)
    ell(eye(centre+.289*s,68.477,.081-.432*blink),(.021,.068,.027),colour('FEDAA5'),'Skin',8,5)

    # Low, nearly straight medial brow, lifted at the outer third.
    # The two streams converge above the temple into a tapered point.
    def brow(u,v,d=.045):
        root=min(1.,u/.189)**.747
        a=.918+4.897*u+.177*v-.083*focus*bell(u,.397)
        a+=.275*(1.-root)*(v-.451)
        z=70.177+.743*u-.054*bell(u-.253,.254)
        z+=.092*bell(u-.706,.192)-.082*bell(u-1.,.128)
        z+=.044*s*sin(pi*u+.439)-focus*(.308-.273*u)-.021*blink
        h=(.334+.277*sin(pi*u)+.101*bell(u-.261,.213))*(.538+.462*root)
        h*=max(.01,min(1.,(1.006-u)*3.131))**.898
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        k=.953*bell(u,.175)+.489*bell(v,.172)+.542*bell(v-1.,.208)
        k+=.091*(1.+sin(136*u+7*v))+.027*bell(u-.461,.298)
        return tint(ink,colour('D1997C'),min(1.,k))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(648+s)
    for i in range(106):
        u=.008+i*.00884+.009*sin(i*1.86)
        root=bell(u,.241)
        low=i%3!=1
        v=rng.uniform(-.051,.264) if low else rng.uniform(.789,1.041)
        reach=rng.uniform(.094,.193)*(.963-.613*root)
        rise=rng.uniform(.397,.677)+.368*root
        end=v+(rise if low else -.739*rise)
        path=[]
        for j in range(6):
            t=j/5.
            a=min(.998,u+reach*t)
            b=v+(end-v)*t+(.075+.067*root)*sin(t*pi)
            path.append(brow(a,b,.054+.024*sin(t*pi)))
        dye=tint(ink,colour('956454'),rng.uniform(.063,.211)+.309*root)
        tube(path,[.003,.012,.017,.014,.006,.0015],dye,'Skin',4)
