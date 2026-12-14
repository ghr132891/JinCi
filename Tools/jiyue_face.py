"""Shen Ting, Jiyue portrait. Sculpt in rig centimetres, facing +X."""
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
    (58.29,8.19,.6,7.78),(58.49,8.76,1.58,6.3),(58.86,9.24,2.56,4.54),
    (59.42,9.48,3.32,1.84),(60.09,9.49,4.06,-1.84),(61.02,9.33,4.98,-4.55),
    (61.82,9.29,5.48,-5.91),(62.91,9.36,6.012,-7.43),(64.31,9.24,6.46,-8.35),
    (65.6,9.17,6.75,-8.84),(66.96,9.21,7.06,-9.08),
    (68.57,9.24,7.32,-9.22),(70.68,9.29,7.46,-9.31),(73.31,9.34,7.72,-9.34),
    (76.1,9.14,7.91,-9.32),(79.55,7.24,7.29,-8.14),
    (81.86,4.26,5.23,-5.96),(82.45,.21,1.46,-2.21)]
DORSUM=[
    (63.58,9.51,.69),(64.05,9.67,.57),(64.44,10.01,.535),(64.79,10.77,.72),
    (65.06,11.204,.843),(65.39,11.349,.879),(65.62,11.315,.852),
    (66.12,11.171,.829),(67.13,10.841,.808),(68.43,10.254,.907),
    (69.28,9.963,1.04),(70.07,9.827,1.39),(71.88,9.44,1.71),(73.24,9.34,1.77)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'FFCFB2 EC8D76 B17161 E6A78C A95E57 D57B6A 632C2E'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.532*bell(y,.986)*bell(z-56.92,.845)+.117*bell(y,1.32)*bell(z-55.03,1.24)
        relief+=.415*bell(abs(y)-1.61-.456*(z-53.87),.87)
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
        cheek=.616*bell(a-4.63,2.57)*bell(z-66.83,2.2)
        cheek+=.19*bell(a-3.68,2.39)*bell(z-64.51,2.28)
        cheek+=.128*bell(a-5.14,1.17)*bell(z-68.39,1.45)
        cheek-=.139*bell(a-5.26,1.27)*bell(z-64.01,1.37)
        cheek+=.191*bell(a-5.03,1.32)*bell(z-62.21,1.14)
        cheek-=.049*bell(a-3.48,1.24)*bell(z-62.21,.83)
        orbit=-.287*bell(a-3.27,2.14)*bell(z-69.23,1.16)
        orbit+=.37*bell(a-3.28,2.27)*bell(z-70.37-.14*(a-2),1.056)
        orbit-=.101*bell(a-6.24,1.28)*bell(z-70.14,1.92)
        orbit+=.116*bell(a-3.24,1.79)*bell(z-67.82-.066*(a-3),.615)
        orbit+=.126*bell(a-1.17,.763)*bell(z-69.83,.852)
        bridge=0.
        if 63.58<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.58)/.83,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        # Round lower lateral cartilages. Recess the alar crease gently.
        wing=.487*bell(a-1.117,.48)*bell(z-65.157,.48)
        wing+=.202*bell(a-.907,.549)*bell(z-65.41,.731)
        wing-=.113*bell(a-.874,.306)*bell(z-64.746,.164)
        wing-=.049*bell(a-1.651,.28)*bell(z-65.176,.463)
        wing+=.087*bell(a,.368)*bell(z-64.6,.394)
        wing+=.058*bell(a-.326,.39)*bell(z-65.42,.389)
        mouth=.602*bell(a,2.482)*bell(z-62.968,1.357)
        mouth+=.101*bell(a-.406,.26)*bell(z-63.78,.532)
        mouth-=.052*bell(a,.257)*bell(z-63.836,.585)
        mouth+=.157*bell(a-2.15,1.34)*bell(z-62.75,1.67)
        mouth-=.095*bell(a-2.425,.574)*bell(z-62.63,.329)
        mouth+=.133*bell(a,1.48)*bell(z-62.29,.357)
        chin=.214*bell(a,2.28)*bell(z-60.024,1.23)
        chin-=.094*bell(a,1.76)*bell(z-61.611,.431)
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
        rise=1.88*arch*max(0.,min(1.,(65.41-z)/6.17))**2
        rise+=.134*bell(x-4.2,2.1)*bell(abs(y)-3.86,2.15)*bell(z-60.46,1.224)
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.34*bell(a-4.67,2.16)*bell(z-66.85,1.65)
        flush+=.146*bell(a,1.61)*bell(z-65.12,.89)
        flush+=.134*bell(a-1.31,1.39)*bell(z-62.41,.931)
        tone=.279*bell(a-3.19,2.27)*bell(z-69.56,.929)
        tone+=.238*bell(a-4.98,1.44)*bell(z-69.03,.84)
        tone+=.157*bell(a-2.63,1.38)*bell(z-68.04-.066*(a-2.5),.348)
        tone+=.264*bell(a-2.29,.374)*bell(z-62.662,.2)
        tone+=.146*bell(a-5.86,1.89)*bell(z-63.64,2.33)
        tone+=.099*bell(a-1.21,.665)*bell(z-67.48,2.25)
        tone+=.181*bell(a-1.09,.63)*bell(z-64.74,.248)
        tone+=.129*bell(a,1.39)*bell(z-61.637,.371)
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
        y=5.12*(u-.5)
        f=max(.0001,sin(pi*u))**.681
        # A shallow split in the upper lip, narrower at its corners.
        centre=62.648+.015*y+.081*(y/2.56)**2-.038*bell(y,.571)
        centre+=.027*bell(abs(y)-.721,.491)-.046*bell(abs(y)-1.65,.531)
        centre+=.036*bell(y-2.16,.527)
        peak=bell(abs(y)-.572,.393)
        h=.441+.111*peak-.012*bell(y,.348) if top else -.562-.06*bell(abs(y)-.669,.67)
        z=centre+v*f*h
        gain=.118*(1.-v)+(.166 if top else .162)*sin(pi*v)
        gain+=.047*sin(pi*v)**2*(bell(y,.456) if top else bell(abs(y)-.594,.497))
        return face(y,z,.014+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            u0=(i%52+.5)/52
            f=sin(pi*u0)
            color=tint(upper if top else lower,peach,min(1.,.139+.833*v**1.862+.391*(1.-f)+.026*sin(153.*u0+2.*v)))
            return tint(color,line,.747*(1.-v)**5)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.003+(.013+.012*cos(i*pi/12)**2)*sin(i*pi/50)**.74 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.589+.744*u
            z=64.802+.132*u-.089*sin(pi*u)+.157*(v-.49)*max(.001,sin(pi*u))**.72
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
    ivory=colour('FBF6F2')
    ink=colour('1B181F')
    start,width,centre=1.439,3.674,3.082
    iris_z=68.867
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.352-.252*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def contours(u):
        f=max(.0001,sin(pi*u))**.81
        # Lower inner canthus, flatter upper arc and taper at the temple.
        mid=68.573+.479*u+.022*s*(u-.39)-.068*bell(u-.079,.064)
        lower=mid-f*(.374+.166*u-.062*bell(u-.121,.149))
        upper=mid+f*(.544-.171*u+.099*bell(u-.365,.268)-.119*bell(u-.844,.205))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.166
        return lower+(rest-lower)*blink+.046*focus*f, upper+(rest-upper)*blink+.013*blink-.084*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('D8857D'),.94*bell(u,.115)+.41*bell(u-1,.168))
        return value(dye,(.969-.428*t**2.11)*(.64+.36*sin(pi*u)))
    # Keep the iris in front through every intermediate lid pose. The
    # sclera retreats faster than the iris as the lids cross the cornea.
    white_shift=.362
    iris_shift=.302
    assert .038+(white_shift-iris_shift)*blink>.03
    panel(lambda u,v:lid(u,v,-white_shift*blink),48,12,whites,'Skin',s<0)
    for top in (False,True):
        def rim(u,t):
            x,y,z=lid(u,top)
            f=max(.001,sin(pi*u))**.72
            d=f*(.908+.632*blink if top else -.947+.32*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            # Ease the lower eyelid into the cheek over a longer arc.
            w=t if top else t**.749
            h=edge*(1.-w*w*(3.-2.*w))+f*(.063 if top else .007)*sin(pi*t)
            if top:
                h-=.065*f*bell(t-.387,.149)
            else:
                h-=.007*f*bell(t-.546,.28)
            if top: h+=.142*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.433 if top else .163)*(1-v)**1.08
            if top:
                dye+=.179*bell(v-.366,.124)*sin(pi*u)**.67
            else:
                dye+=.063*bell(v-.638,.184)*bell(u-.546,.413)
            dye+=.204*bell(u-.88,.29)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.108) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.077),z+.026*i-.002*i*i,.098-i*.019) for i in range(1,5)])
            tube(edge,[.004+.063*max(0.,sin(pi*i/52))**.89+.045*bell(i-38,8.01) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.265+.119*i/44+.029*sin(i*pi/22)) for i in range(3,43)],
                 [.003+.022*sin(pi*i/44)**.84 for i in range(3,43)],colour('904C40'),'Skin',6)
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
                 [.002+.006*sin((i-7)*pi/26) for i in range(7,34)],colour('D6977F'),'Skin',5)
    def pupil(u,v):
        a=centre+1.292*(u-.5)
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
        lines=.94+.176*sin(37*k+1.61*cos(7*k))+.15*cos(k*28+3*r)+.14*sin(k*51+19*r)
        ring=bell(r-.402,.059)+.34*bell(r-.499,.027)
        shade=value(colour('734027'),lines*max(.127,.53-1.25*b+.62*ring))
        edge=min(1.,max(0.,min((r-.283)*23.,(.619-r)*13.)))
        color=tint(colour('100F18'),shade,edge)
        sky=bell(b-.143-.16*a*s,.097)*bell(a+.16*s,.49)
        arc=bell(r-.459,.066)*bell(b+.286,.186)*bell(a-.246*s,.215)
        color=tint(color,colour('D69C5C'),arc*.39)
        return tint(color,colour('9DBDD3'),.27*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.203*s,69.003,.083-.386*blink),(.045,.091,.081),colour('FFFEFC'),'Skin',10,7)
    ell(eye(centre-.33*s,68.938,.076-.368*blink),(.027,.048,.036),colour('E5F4FA'),'Skin',8,5)
    ell(eye(centre+.293*s,68.568,.068-.347*blink),(.019,.068,.026),colour('FEDAA5'),'Skin',8,5)

    # Inner hairs rise from a soft, open root. The peak travels up towards
    # the temple before turning into a narrow, slightly descending tail.
    def brow(u,v,d=.045):
        a=.884+4.906*u+.161*v-.122*focus*bell(u,.397)
        z=70.018+.898*u+.158*sin(3.83*u)-.156*bell(u-.993,.141)
        z+=.098*bell(u-.661,.224)-.036*bell(u-.316,.136)
        z+=.055*s*sin(pi*u+.55)-focus*(.347-.298*u)-.021*blink
        root=min(1.,u/.193)**.78
        a+=.306*(1.-root)*(v-.5)
        h=(.237+.277*sin(pi*u)+.197*bell(u-.219,.23))*(.28+.72*root)
        h*=max(.01,min(1.,(1.004-u)*3.31))**.934
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        k=.963*bell(u,.164)+.513*bell(v,.167)+.649*bell(v-1.,.187)
        k+=.075*(1.+sin(126*u+4*v))+.092*bell(u-.543,.261)
        return tint(ink,colour('AF7860'),min(1.,k))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(861+s)
    for i in range(102):
        u=.009+i*.00921
        t=rng.uniform(-.118,.328) if i%2 else rng.uniform(.729,1.113)
        reach=rng.uniform(.055,.176)*(.44+.88*u)
        rise=rng.uniform(.77,1.25) if u<.16 else rng.uniform(.37,.8)
        end=t+(rise if i%2 else -.58*rise)
        points=[brow(min(.998,u+reach*j/5),t+(end-t)*j/5+.153*sin(j*pi/5),.054+.02*sin(j*pi/5)) for j in range(6)]
        dye=tint(ink,colour('9C6854'),rng.uniform(.035,.182)+.316*bell(u,.164))
        tube(points,[.003,.013,.019,.014,.008,.002],dye,'Skin',4)
