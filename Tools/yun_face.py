"""Shen Ting in the cloud crown. Sculpt in rig centimetres, facing +X."""
from math import sin, cos, tau, pi, sqrt, atan2
from functools import lru_cache
from random import Random
from pilgrim_shapes import colour, value, solid, ell, tube, smooth
from heron_face import bell, tint, _sculpt, expressions, track_vertices
from jade_face import NECK, proportions


# Keep depth of the facial plane separate from the back of the skull.
# Moving the angle of the jaw must not kink the nose or the lips.
# Height, frontal tangent, half width, occipital tangent.
PROFILE=[
    (58.29,8.69,.56,8.06),(58.44,8.99,1.57,6.89),(58.84,9.29,2.56,4.41),
    (59.46,9.42,3.48,1.01),(60.24,9.47,4.39,-2.43),(61.44,9.49,5.19,-5.31),
    (62.93,9.46,5.89,-7.31),(64.92,9.37,6.57,-8.64),(66.87,9.29,7.15,-9.04),
    (68.57,9.24,7.34,-9.22),(70.68,9.28,7.44,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
DORSUM=[
    (63.58,9.43,.58),(64.07,9.65,.56),(64.34,9.94,.536),(64.58,10.48,.639),
    (64.81,10.95,.762),(65.09,11.19,.844),(65.41,11.23,.844),(65.94,11.08,.791),
    (67.37,10.56,.771),(68.63,10.06,.849),(69.38,9.91,1.055),
    (70.46,9.75,1.49),(71.94,9.41,1.7),(73.24,9.34,1.77)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FFD1B9 EB836D A5584D DF9273 B45B54 DC806E 652D2A'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.32*bell(y,1.05)*bell(z-56.77,1.03)
        relief+=.26*bell(abs(y)-1.49-.461*(z-53.85),.82)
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
        cheek=.531*bell(a-4.48,2.79)*bell(z-66.93,2.72)
        cheek+=.241*bell(a-4.04,2.01)*bell(z-63.42,2.43)
        cheek+=.156*bell(a-5.12,1.42)*bell(z-68.63,1.44)
        cheek+=.106*bell(a-3.11,2.1)*bell(z-64.13,1.79)
        orbit=-.438*bell(a-3.05,1.94)*bell(z-69.08,1.23)
        orbit+=.361*bell(a-2.91,2.37)*bell(z-70.28-.097*(a-2),.858)
        orbit-=.134*bell(a-6.36,1.31)*bell(z-70.22,1.66)
        orbit+=.118*bell(a-3.14,1.36)*bell(z-67.91,.462)
        bridge=0.
        if 63.58<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.58)/.83,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        # Round lower lateral cartilages. Recess the alar crease gently.
        wing=.565*bell(a-1.075,.492)*bell(z-64.92,.476)
        wing+=.167*bell(a-.84,.451)*bell(z-65.27,.589)
        wing-=.111*bell(a-.932,.321)*bell(z-64.61,.16)
        wing-=.084*bell(a-1.567,.258)*bell(z-64.96,.438)
        wing+=.09*bell(a,.393)*bell(z-64.41,.353)
        mouth=.491*bell(a,2.16)*bell(z-62.86,1.48)
        mouth+=.061*bell(a-.421,.226)*bell(z-63.61,.61)
        mouth-=.024*bell(a,.238)*bell(z-63.71,.479)
        mouth+=.147*bell(a-2.47,1.44)*bell(z-62.73,1.83)
        mouth-=.088*bell(a-2.39,.352)*bell(z-62.44,.294)
        chin=.187*bell(a,2.174)*bell(z-59.89,1.083)
        chin-=.093*bell(a,1.57)*bell(z-61.17,.627)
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
        rear=max(0.,min(1.,(8.-x)/9.))
        rise=2.51*rear*max(0.,min(1.,(65.41-z)/6.17))**2
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.337*bell(a-4.41,2.32)*bell(z-66.89,1.76)
        flush+=.214*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.185*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.436*bell(a-3.19,2.27)*bell(z-69.56,.929)
        tone+=.238*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.156*bell(a-2.42,1.44)*bell(z-68.09,.418)
        tone+=.213*bell(a-2.39,.431)*bell(z-62.49,.211)
        tone+=.104*bell(a-5.92,1.67)*bell(z-63.48,2.4)
        tone+=.176*bell(a-1.23,.597)*bell(z-67.73,2.01)
        tone+=.241*bell(a-1.09,.712)*bell(z-64.61,.277)
        tone+=.112*bell(a,1.47)*bell(z-61.29,.481)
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

    # A shallow cupid's bow. The two lips share the same curved seam.
    def mouth(u,v,top):
        y=5.054*(u-.5)
        f=max(.0001,sin(pi*u))**.794
        centre=62.475+.147*(y/2.527)**2+.031*y-.049*bell(y,.46)+.046*bell(abs(y)-.91,.529)
        z=centre+v*f*(.486+.134*bell(abs(y)-.731,.467) if top else -.643)
        gain=.155*(1.-v)+(.129 if top else .183)*sin(pi*v)
        return face(y,z,.018+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            f=sin(pi*(i%52+.5)/52)
            color=tint(upper if top else lower,peach,min(1.,.082+.869*v**2.14+.219*(1.-f)))
            return tint(color,line,.704*(1.-v)**5)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.004+.022*sin(i*pi/50)**.73 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.571+.777*u
            z=64.663+.092*u-.103*sin(pi*u)+.131*(v-.49)*max(.001,sin(pi*u))**.72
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
    ivory=colour('FCECE0')
    ink=colour('211923')
    start,width,centre=1.511,3.421,3.126
    iris_z=68.786
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.359-.247*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def contours(u):
        f=max(.0001,sin(pi*u))**.79
        mid=68.636+.318*u+.031*s*(u-.4)
        lower=mid-f*(.336+.061*u-.042*bell(u-.44,.24))
        upper=mid+f*(.569-.113*u-.034*bell(u-.82,.157))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.254
        return lower+(rest-lower)*blink+.019*focus*f, upper+(rest-upper)*blink+.015*blink-.061*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('C27364'),.59*bell(u,.128)+.41*bell(u-1,.159))
        return value(dye,(.84-.503*t**2)*(.62+.38*sin(pi*u)))
    # Keep the iris in front through every intermediate lid pose. The
    # sclera retreats faster than the iris as the lids cross the cornea.
    white_shift=.126
    iris_shift=.083
    assert .038+(white_shift-iris_shift)*blink>.03
    panel(lambda u,v:lid(u,v,-white_shift*blink),48,12,whites,'Skin',s<0)
    for top in (False,True):
        def rim(u,t):
            x,y,z=lid(u,top)
            f=max(.001,sin(pi*u))**.72
            d=f*(.886+.69*blink if top else -.811+.22*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            h=edge*(1.-t*t*(3.-2.*t))+f*(.047 if top else .016)*sin(pi*t)
            if top: h+=.099*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.391 if top else .132)*(1-v)**1.35
            dye+=.199*bell(u-.88,.29)*bell(v-.27,.3)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.108) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.077),z+.008*i+.005*i*i,.123-i*.021) for i in range(1,5)])
            tube(edge,[.009+.063*max(0.,sin(pi*i/52))**.72+.047*bell(i-42,9) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.314+.143*i/44) for i in range(3,43)],
                 [.008+.024*sin(pi*i/44) for i in range(3,43)],colour('965449'),'Skin',6)
            # A close grouping at the outer edge of the eyelid.
            for j in range(13):
                t=.43+.044*j+.006*sin(3.61*j)
                x,y,z=lid(t,1,.117)
                smooth([(x,y,z),(x+.046,y+.061*s,z+.038-.056*blink),
                        (x+.075,y+(.114+.008*j)*s,z+.069+.047*sin(2.9*j)-.153*blink)],
                       [.016,.019,.002],ink,'Skin',4,2)
        else:
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.005+.016*sin(i*pi/40) for i in range(41)],colour('AC645A'),'Skin',5)
            tube([lid(i/40,0,.092) for i in range(22,41)],
                 [.007+.026*sin(pi*(i-22)/18) for i in range(22,41)],colour('60362F'),'Skin',5)
            tube([rim(i/37,.46+.09*i/37) for i in range(7,34)],
                 [.004+.01*sin((i-7)*pi/26) for i in range(7,34)],colour('EAA08D'),'Skin',5)
    def pupil(u,v):
        a=centre+1.354*(u-.5)
        h=sqrt(.681**2-(a-centre)**2)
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
        ring=bell(r-.421,.074)
        # Cool reflection of the sky high on the cornea and a thin, warm
        # broken crescent on the opposite side of the pupil.
        shade=value(colour('774125'),lines*max(.1,.449-1.32*b+.61*ring))
        edge=min(1.,max(0.,min((r-.298)*17.,(.649-r)*10.)))
        color=tint(colour('100F17'),shade,edge)
        sky=bell(b-.157,.103)*bell(a+.14*s,.391)
        return tint(color,colour('748193'),.236*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.224*s,68.913,.082-.181*blink),(.044,.089,.068),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.347*s,68.86,.079-.183*blink),(.03,.041,.033),colour('ECFAFF'),'Skin',8,5)
    ell(eye(centre+.349*s,68.603,.069-.111*blink),(.022,.086,.025),colour('FFE1A9'),'Skin',8,5)

    # Taper to a sword tip beyond the peak. Short hairs at the root
    # stand upright while outer ones lie along the arch.
    def brow(u,v,d=.045):
        a=1.004+4.749*u+.142*v-.115*focus*bell(u,.38)
        z=70.064+.824*u+.063*sin(4.42*u)-.117*bell(u-.965,.121)
        z+=.039*s*sin(pi*u)-focus*(.309-.325*u)-.028*blink
        k=max(0.,sin(pi*u))**.721
        h=(.224+.344*k+.074*bell(u-.269,.194))*min(1.,(1.006-u)*2.673)
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        a=1.12*bell(u,.164)+.326*bell(v,.173)+.287*bell(v-1.,.197)
        a+=.062*(1.+sin(118*u+4*v))
        return tint(ink,colour('AC745E'),min(.94,a))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(719+s)
    for i in range(80):
        u=.006+i*.0114
        t=rng.uniform(-.092,.331) if i%2 else rng.uniform(.77,1.128)
        reach=rng.uniform(.064,.152)*(.68+.64*u)
        rise=rng.uniform(.63,.99) if u<.14 else rng.uniform(.32,.77)
        end=t+(rise if i%2 else -.59*rise)
        points=[brow(min(.999,u+reach*j/5),t+(end-t)*j/5+.134*sin(j*pi/5),.051+.019*sin(j*pi/5)) for j in range(6)]
        dye=tint(ink,colour('704738'),rng.uniform(.009,.206))
        tube(points,[.003,.013,.019,.016,.01,.002],dye,'Skin',4)
