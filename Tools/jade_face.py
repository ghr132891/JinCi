"""Sculpted male portrait for the existing Shen Ting skeleton, centimetres.
The neutral eye, lids and brow are sampled again for both morph targets.
"""
from math import sin, cos, tau, pi, sqrt, atan2
from functools import lru_cache
from random import Random
import pilgrim_shapes as geo
from pilgrim_shapes import colour, value, solid, ell, tube, smooth
from heron_face import bell, tint, _sculpt, sculpts, expressions, track_vertices


def proportions():
    # The hair must follow the same transformation as its sockets. Blend
    # back to the original collar and to the low end of the long ponytail.
    def head(x,y,z):
        k=min(1.,max(0.,(z-52.)/7.))
        return x*(1.-.044*k),y*(1.-.056*k),z-.036*(z-60.)*k
    geo.verts[:]=[head(*p) for p in geo.verts]
    for morph in sculpts.values():
        for index,p in morph.items():
            morph[index]=head(*p)


# Facial sections are measured from the lower tip of the chin. Keep the
# frontal plane continuous as it passes over the mouth to the nasal spine.
PROFILE=[
    (58.29,.38,.57,8.39),(58.55,1.96,1.86,7.23),(59.02,3.69,2.93,5.67),
    (59.86,5.63,4.13,3.83),(60.51,6.43,4.88,2.98),(61.25,7.23,5.43,2.24),
    (62.66,8.14,5.92,1.37),(64.52,8.81,6.56,.55),(66.35,9.12,7.21,.11),
    (67.81,9.25,7.42,.03),(69.57,9.28,7.39,.01),(71.14,9.32,7.45,.01),
    (73.31,9.34,7.72,0.),(76.1,9.23,7.91,-.09),(79.55,7.69,7.29,-.45),
    (81.86,5.11,5.23,-.85),(82.45,1.21,1.46,-1.)]
DORSUM=[
    (63.61,9.7,.52),(64.11,9.87,.53),(64.39,10.28,.616),(64.68,11.01,.721),
    (64.98,11.43,.853),(65.29,11.61,.909),(65.59,11.59,.914),(66.3,11.33,.887),
    (67.7,10.69,.86),(68.78,10.21,.932),(69.6,10.03,1.13),(70.72,9.86,1.47),
    (71.94,9.46,1.7),(73.24,9.34,1.77)]
NECK=[(49,7.93,9.57,-1.47),(52.8,6.55,7.47,-.73),(55.9,5.15,5.42,-.47),
      (59.51,4.81,4.74,-.34),(62.38,4.89,4.76,.21),(66.67,5.27,4.64,.82)]


def portrait(section,panel):
    peach,rose,shade,warm,upper,lower,line=map(colour,
        'F4C7B0 E78F7E 994F46 D99376 AC605B CF7F75 7A403C'.split())
    def throat(a,z):
        rx,ry,cx=section(NECK,z)
        y=ry*sin(a)
        relief=.32*bell(y,1.05)*bell(z-56.77,1.03)
        relief+=.26*bell(abs(y)-1.49-.461*(z-53.85),.82)
        return cx+rx*cos(a)+max(0.,cos(a))*relief,y,z
    def flesh(x,y,z):
        f=.16+.19*bell(z-60,1.98)+.05*bell(abs(y)-2.4,.88)
        return tint(peach,warm,f)
    solid([[throat(tau*i/52,49+j*.42) for i in range(52)] for j in range(43)],
          lambda _:flesh,'Skin')

    @lru_cache(maxsize=1024)
    def skull(z):
        return section(PROFILE,z)

    @lru_cache(maxsize=1024)
    def nose(z):
        return section(DORSUM,z)

    @lru_cache(maxsize=65536)
    def relief(a,z):
        # Shallow temporal hollow, planar cheek, bony jaw and a soft
        # transition under the lower lid. Roll the outer edge into the ear.
        cheek=.47*bell(a-4.31,2.43)*bell(z-66.78,1.61)
        cheek+=.174*bell(a-4.15,1.54)*bell(z-62.34,1.54)
        cheek-=.133*bell(a-5.21,1.57)*bell(z-64.12,1.32)
        orbit=-.38*bell(a-3.24,1.93)*bell(z-69.11,1.01)
        orbit+=.406*bell(a-2.85,2.17)*bell(z-70.25-.118*(a-2),.74)
        orbit-=.146*bell(a-6.37,1.48)*bell(z-70.23,1.87)
        orbit+=.111*bell(a-3.1,1.59)*bell(z-67.91,.59)
        bridge=0.
        if 63.61<z<73.24:
            rx,_,cx=skull(z)
            goal,width=nose(z)
            t=min(1.,(z-63.61)/.77,(73.24-z)/1.06)
            bridge=(goal-rx-cx)*bell(a,width)*t*t*(3.-2.*t)
        wing=.684*bell(a-1.082,.517)*bell(z-64.97,.461)
        wing+=.158*bell(a-.79,.41)*bell(z-65.45,.713)
        wing-=.115*bell(a-.936,.34)*bell(z-64.72,.15)
        wing-=.107*bell(a-1.618,.28)*bell(z-65.04,.491)
        wing+=.076*bell(a,.339)*bell(z-64.43,.384)
        mouth=.495*bell(a,2.11)*bell(z-62.88,1.19)
        mouth+=.084*bell(a-.392,.215)*bell(z-63.65,.63)
        mouth-=.053*bell(a,.27)*bell(z-63.71,.51)
        mouth+=.134*bell(a-2.81,1.17)*bell(z-63.13,1.25)
        mouth-=.118*bell(a-2.52,.395)*bell(z-62.64,.329)
        chin=.162*bell(a,2.17)*bell(z-60.03,.85)
        chin-=.088*bell(a,1.68)*bell(z-61.38,.383)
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
        rise=1.81*rear*max(0.,min(1.,(64.57-z)/5.35))**2
        return x+relief(abs(y),z)*min(1.,max(0.,c*3.)),y,z+rise

    @lru_cache(maxsize=32768)
    def pigment(x,y,z):
        a=abs(y)
        flush=.228*bell(a-4.57,2.5)*bell(z-66.58,1.73)
        flush+=.283*bell(a,1.56)*bell(z-65.27,.87)
        flush+=.186*bell(a-1.53,1.31)*bell(z-62.54,.87)
        tone=.48*bell(a-3.08,2.21)*bell(z-69.45,.947)
        tone+=.17*bell(a-5.18,1.93)*bell(z-69.,1.065)
        tone+=.11*bell(a-2.75,1.6)*bell(z-68.24,.599)
        tone+=.26*bell(a-2.47,.44)*bell(z-62.6,.239)
        tone+=.17*bell(a-5.87,1.49)*bell(z-64.08,1.75)
        tone+=.232*bell(a-1.11,.59)*bell(z-67.56,1.99)
        tone+=.38*bell(a-1.16,.614)*bell(z-64.65,.326)
        tone+=.196*bell(a,1.62)*bell(z-61.4,.44)
        tone+=.106*bell(a,.327)*bell(z-63.61,.637)
        fade=min(1.,max(0.,x*.36))
        return tint(tint(peach,rose,fade*flush),shade,fade*tone)

    # Denser near the nose and lips. Each ring closes behind the ears.
    angles=[.53*j/49 for j in range(-49,49)]
    angles+=[.53+.68*j/22 for j in range(22)]
    angles+=[1.21+(tau-2.42)*j/36 for j in range(36)]
    angles+=[-1.21+.68*j/22 for j in range(22)]
    heights=[58.29+.169*i for i in range(21)]+[61.82+.09*i for i in range(46)]
    heights+=[65.96+.154*i for i in range(42)]+[72.46,73.3,74.,75.2,76.1,78.,79.4,80.4,81.75,82.45]
    solid([[pt(a,z) for a in angles] for z in heights],lambda _:pigment,'Skin')

    # A shallow cupid's bow. The two lips share the same curved seam.
    def mouth(u,v,top):
        y=5.39*(u-.5)
        f=max(.0001,sin(pi*u))**.72
        centre=62.487+.153*(y/2.695)**2+.03*y-.041*bell(y,.49)+.033*bell(abs(y)-1.13,.77)
        z=centre+v*f*(.402+.163*bell(abs(y)-.712,.409) if top else -.573)
        gain=.159*(1.-v)+(.116 if top else .133)*sin(pi*v)
        return face(y,z,.015+f*gain)
    for top in (True,False):
        def lip_colour(i):
            v=(i//52+.5)/12
            f=sin(pi*(i%52+.5)/52)
            color=tint(upper if top else lower,peach,min(1.,.109+.841*v**2.16+.25*(1.-f)))
            return tint(color,line,.562*(1.-v)**4)
        panel(lambda u,v:mouth(u,v,top),52,12,lip_colour,'Skin',not top)
    tube([mouth(i/50,0,True) for i in range(51)],
         [.005+.018*sin(i*pi/50)**.81 for i in range(51)],line,'Skin',6)

    for s in (-1,1):
        # A recessed crescent fades to the outer alar furrow.
        def nostril(u,v):
            a=.55+.846*u
            z=64.72+.099*u-.108*sin(pi*u)+.147*(v-.49)*max(.001,sin(pi*u))**.72
            return face(s*a,z,.019)
        def dark(i):
            return tint(colour('522B29'),warm,.66*(1.-sin(pi*(i%24+.5)/24))+.12*(i//24)/5)
        panel(nostril,24,5,dark,'Skin',s<0)
        base=tint(peach,rose,.23)
        ell((-.64,7.02*s,66.72),(1.46,1.328,2.85),base,'Skin',24,16)
        ell((-.57,7.88*s,67.84),(1.17,.556,1.353),base,'Skin',18,12)
        ell((-.46,8.143*s,66.78),(.911,.366,1.752),tint(base,shade,.57),'Skin',18,14)
        def ear(path,r,swatch):
            smooth([(x,s*y,z) for x,y,z in path],r,swatch,'Skin',8)
        ear([(.11,7.99,64.55),(-1.22,8.1,65.61),(-1.81,8.21,67.4),(-1.39,8.23,68.89),
             (-.39,8.24,69.34),(.74,8.19,68.72),(.56,8.44,68.09),(.11,8.55,67.87)],
            [.048,.22,.291,.322,.33,.245,.16,.049],tint(peach,rose,.14))
        ear([(.38,8.31,65.26),(-.68,8.45,65.94),(-.91,8.5,67.01),(-.36,8.57,68.34)],
            [.071,.161,.18,.04],base)
        ear([(-.82,8.46,66.93),(-.31,8.52,67.51),(.01,8.52,67.66)],[.08,.125,.04],base)
        ell((.527,8.451*s,66.55),(.316,.138,.438),tint(base,rose,.3),'Skin',10,7)
        _sculpt(s,panel,face,pigment,shade,artist=eye)


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('E7D9CF')
    ink=colour('281C1B')
    start,width,centre=1.487,3.468,3.135
    iris_z=68.886
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.268-.149*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def contours(u):
        f=max(.0001,sin(pi*u))**.79
        mid=68.622+.396*u+.026*s*(u-.4)
        lower=mid-f*(.358+.075*u)
        upper=mid+f*(.625-.164*u-.021*bell(u-.81,.17))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.266
        return lower+(rest-lower)*blink+.019*focus*f, upper+(rest-upper)*blink+.015*blink-.061*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('C27364'),.59*bell(u,.128)+.41*bell(u-1,.159))
        return value(dye,(.914-.56*t**2)*(.643+.357*sin(pi*u)))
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
            d=f*(.825+.77*blink if top else -.868+.212*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            h=edge*(1.-t*t*(3.-2.*t))+f*(.047 if top else .016)*sin(pi*t)
            if top: h+=.117*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.36 if top else .16)*(1-v)**1.4
            dye+=.199*bell(u-.88,.29)*bell(v-.27,.3)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.094) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.077),z+.024*i+.004*i*i,.118-i*.019) for i in range(1,5)])
            tube(edge,[.009+.039*max(0.,sin(pi*i/52))**.69+.027*bell(i-42,10) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.375+.135*i/44) for i in range(3,43)],
                 [.006+.018*sin(pi*i/44) for i in range(3,43)],colour('995F50'),'Skin',6)
            # A close grouping at the outer edge of the eyelid.
            for j in range(13):
                t=.43+.044*j+.006*sin(3.61*j)
                x,y,z=lid(t,1,.117)
                smooth([(x,y,z),(x+.046,y+.061*s,z+.038-.056*blink),
                        (x+.075,y+(.114+.008*j)*s,z+.069+.047*sin(2.9*j)-.153*blink)],
                       [.016,.019,.002],ink,'Skin',4,2)
        else:
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.005+.016*sin(i*pi/40) for i in range(41)],colour('AF645C'),'Skin',5)
            tube([lid(i/40,0,.092) for i in range(24,41)],
                 [.006+.017*sin(pi*(i-24)/16) for i in range(24,41)],colour('60362F'),'Skin',5)
            tube([rim(i/37,.46+.09*i/37) for i in range(7,34)],
                 [.004+.01*sin((i-7)*pi/26) for i in range(7,34)],colour('DDA188'),'Skin',5)
    def pupil(u,v):
        a=centre+1.308*(u-.5)
        h=sqrt(.661**2-(a-centre)**2)
        w=(a-start)/width
        # Keep circular fibres during the blink. The lids move in front of
        # them and the highlights, covering both when the eyes are closed.
        bottom,top,_,_=contours(w)
        l=max(iris_z-h,bottom-.036)
        r=min(iris_z+h,top+.045)
        return eye(a,l+(r-l)*v,.038-iris_shift*blink)
    def amber(x,y,z):
        a,b=abs(y)-centre,z-iris_z
        r=sqrt(a*a+b*b)
        k=atan2(a,b)
        lines=.942+.16*sin(33*k+2*cos(7*k))+.129*cos(k*24+2*r)+.068*sin(k*52+17*r)
        ring=bell(r-.448,.089)
        # Cool shadow from the upper lid and a warm lower crescent.
        shade=value(colour('754123'),lines*max(.13,.57-1.32*b+.44*ring))
        return tint(colour('0F1018'),shade,min(1,max(0,min((r-.32)*14,(.65-r)*11))))
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.202*s,69.066,.078-.173*blink),(.039,.093,.072),colour('FFFCF7'),'Skin',11,7)
    ell(eye(centre-.324*s,68.962,.075-.178*blink),(.02,.037,.025),colour('D1E5F3'),'Skin',9,5)
    ell(eye(centre+.304*s,68.633,.065-.107*blink),(.019,.074,.022),colour('FFE597'),'Skin',9,5)

    # Two ranks of short, interleaved fibres with different root angles.
    # Their density falls towards the glabella and the tapered outer end.
    def brow(u,v,d=.045):
        a=1.071+4.612*u+.177*v-.119*focus*bell(u,.37)
        z=70.097+.758*u+.099*sin(3.76*u)-.103*bell(u-.99,.158)
        z+=.051*s*sin(pi*u)-focus*(.303-.34*u)-.026*blink
        k=max(0.,sin(pi*u))**.64
        h=(.166+.385*k)*min(1.,(1.01-u)*3.221)
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        a=.81*bell(u,.175)+.35*bell(v,.17)+.265*bell(v-1.,.203)
        a+=.049*(1.+sin(113*u+3*v))
        return tint(ink,colour('A16753'),min(.86,a))
    panel(brow,48,10,base,'Skin',s<0)
    rng=Random(719+s)
    for i in range(74):
        u=.006+i*.012
        t=rng.uniform(-.041,.31) if i%2 else rng.uniform(.76,1.107)
        reach=rng.uniform(.064,.152)*(.68+.64*u)
        rise=rng.uniform(.63,.99) if u<.14 else rng.uniform(.32,.77)
        end=t+(rise if i%2 else -.59*rise)
        points=[brow(min(.999,u+reach*j/5),t+(end-t)*j/5+.134*sin(j*pi/5),.051+.019*sin(j*pi/5)) for j in range(6)]
        dye=tint(ink,colour('704738'),rng.uniform(.041,.33))
        tube(points,[.003,.013,.019,.016,.01,.002],dye,'Skin',4)
