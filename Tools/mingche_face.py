"""Shen Ting, Mingche portrait. Sculpt in rig centimetres, facing +X."""
from math import sin, cos, tau, pi, sqrt, atan2
from functools import lru_cache
from mingche_eyes import eye
import pilgrim_shapes as geo
from pilgrim_shapes import colour, value, solid, ell, tube, smooth
from heron_face import bell, tint, _sculpt, expressions, track_vertices
from jade_face import proportions


from heng_face import NECK, auricle

# Chin and angle of jaw project forward of the throat. Use separate
# front/back tangents so the lower cheek can turn under the ear.
PROFILE=[
    (58.47,8.20,.65,7.77),(58.66,8.79,1.68,6.25),(59.06,9.23,2.88,3.69),
    (59.84,9.44,3.87,.57),(60.53,9.47,4.52,-2.11),(61.23,9.34,5.14,-4.66),
    (62.09,9.29,5.74,-6.355),(63.04,9.21,6.09,-7.681),(64.22,9.16,6.39,-8.34),
    (65.58,9.09,6.75,-8.85),(66.99,9.17,7.09,-9.09),
    (68.57,9.25,7.32,-9.22),(70.68,9.31,7.46,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]

# Long nasal root, broad side planes, narrower at the bony ridge.
# The tip turns back under the septum rather than ending in a point.
DORSUM=[
    (63.54,9.46,1.02),(63.99,9.551,.892),(64.297,9.863,.683),
    (64.511,10.365,.606),(64.741,10.852,.811),(65.062,11.137,.862),
    (65.387,11.206,.814),(65.926,11.094,.793),(66.828,10.805,.874),
    (67.683,10.484,.982),(68.547,10.155,1.123),(69.297,9.886,1.282),
    (70.051,9.941,1.596),(71.26,9.654,1.897),(73.24,9.34,2.12)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'F4C29C D38072 895345 E99C79 984D48 B96A59 663A34'.split())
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
        cheek=.571*bell(a-4.32,2.444)*bell(z-rim,2.153)
        cheek+=.209*bell(a-2.968,2.516)*bell(z-65.32,2.443)
        cheek+=.135*bell(a-5.21,1.268)*bell(z-68.12,1.63)
        cheek-=.263*bell(a-4.55,1.776)*bell(z-64.18,1.886)
        cheek+=.243*bell(a-5.074,1.407)*bell(z-62.284,1.618)
        cheek-=.046*bell(a-3.417,1.326)*bell(z-62.377,1.028)
        # Carry the low brow ridge down into the inner corner of the orbit.
        # Its outer third lifts away from the receding temple.
        orbit=-.345*bell(a-3.264,2.41)*bell(z-69.234,1.194)
        orbit+=.535*bell(a-3.216,2.687)*bell(z-70.244-.125*(a-2),.928)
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
        wing=.288*bell(a-1.051,.481)*bell(z-64.986,.461)
        wing+=.144*bell(a-1.094,.682)*bell(z-65.163,.791)
        wing-=.049*bell(a-.979,.33)*bell(z-level,.168)
        wing-=.049*bell(a-1.618,.324)*bell(z-65.042,.469)
        wing+=.132*bell(a,.362)*bell(z-64.45,.374)
        wing+=.064*bell(a-.398,.298)*bell(z-65.109,.352)
        # The lower lip rolls towards the chin. Use a longer philtrum
        # beyond the tubercle and widen the dental arc behind the corners.
        mouth=.413*bell(a,2.729)*bell(z-62.92,1.654)
        mouth+=.048*bell(a-.431+.139*(z-63.36),.214)*bell(z-63.68,.719)
        mouth-=.019*bell(a,.241)*bell(z-63.713,.438)
        mouth+=.285*bell(a-1.931,1.389)*bell(z-62.574,1.466)
        mouth-=.063*bell(a-2.477,.45)*bell(z-62.681,.315)
        mouth+=.146*bell(a,1.812)*bell(z-62.219+.028*a,.559)
        mouth+=.078*bell(a,1.716)*bell(z-63.412,.721)
        chin=.253*bell(a,2.178)*bell(z-60.076,1.078)
        chin-=.071*bell(a,1.845)*bell(z-61.59-.055*a,.526)
        chin+=.134*bell(a-1.521,1.304)*bell(z-60.029,.794)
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
        flush=.176*bell(a-4.28,2.19)*bell(z-66.54-.327*(a-4.1),1.627)
        flush+=.112*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.134*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.245*bell(a-3.27,2.212)*bell(z-69.537,.959)
        tone+=.159*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.092*bell(a-2.68,1.42)*bell(z-67.72+.126*(a-2.5),.323)
        tone+=.048*bell(a-4.36,1.38)*bell(z-67.94-.281*(a-4.),.452)
        tone+=.144*bell(a-2.43,.359)*bell(z-62.805,.199)
        tone+=.166*bell(a-5.231,1.838)*bell(z-64.317-.37*(a-5.),2.367)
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
        (7.88,4.84,-5.184, 58.61,61.01,61.54),
        (8.92,5.084,-5.386, 58.77,61.46,61.96),
        (9.35,5.31,-5.559, 59.48,61.81,62.22),
        (9.39,5.46,-5.727, 60.69,62.08,62.36)]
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
            plane=.226*bell(z-rim-.58,1.16)-.181*bell(z-rim+1.14,1.56)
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
    print('JC_MINGCHE_HEAD rows',len(rings),'columns',len(angles),'single surface')

    # The upper and lower lips meet along a shared, asymmetric seam.
    def mouth(u,v,top):
        y=5.281*(u-.5)
        f=max(.0001,sin(pi*u))**.761
        centre=62.627+.012*y-.012*(y/2.64)**2-.044*bell(y,.461)
        centre+=.036*bell(abs(y)-.703,.426)-.028*bell(abs(y)-1.712,.715)
        centre+=.032*bell(y-2.535,.49)-.014*bell(y+2.401,.409)
        peak=bell(abs(y)-.571,.393)
        h=.503+.114*peak-.044*bell(y,.319) if top else -.708-.027*bell(abs(y)-.652,.541)
        z=centre+v*f*h
        gain=.038*(1.-v)+(.087 if top else .132)*sin(pi*v)
        gain+=.024*sin(pi*v)**2*(bell(y,.471) if top else bell(abs(y)-.619,.597))
        return face(y,z,.012+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            u0=(i%52+.5)/52
            f=sin(pi*u0)
            color=tint(upper if top else lower,peach,min(1.,.184+.732*v**1.697+.369*(1.-f)+.023*sin(109.*u0+2.*v)))
            if not top:
                color=tint(color,peach,.135*bell(v-.423,.188)*f)
            return tint(color,line,.755*(1.-v)**4)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.002+(.012+.011*bell(i-25,3.4)+.009*bell(abs(i-25)-19.,3.))*sin(i*pi/50)**.594 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.618+.636*u
            z=64.617+.191*u-.066*sin(pi*u)+.095*(v-.49)*max(.001,sin(pi*u))**.76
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
