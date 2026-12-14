"""Expressive Spring Envoy. Model the face, then sculpt both lid and brow
poses on the very same surface before joining it to the skinned costume."""
from math import cos, sin, exp, sqrt, pi, tau, atan2
from functools import lru_cache
from array import array
import pilgrim_shapes as geo
from pilgrim_shapes import solid, ell, smooth, tube, value, colour


def bell(v, r):
    return exp(-(v/r)**2)


def tint(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


# The face narrows below the lateral cheek plane. The rear of the jaw
# joins the neck above the chin, so the chin has an underside in profile.
SKULL=[
    (58.55,.38,.72,8.41),(58.73,1.81,1.78,7.40),(59.25,3.97,3.03,5.45),
    (60.23,6.16,4.19,3.38),(61.15,7.18,5.02,2.36),(62.93,8.26,6.04,1.28),
    (64.76,8.77,6.75,.56),(66.72,9.11,7.31,.18),(68.89,9.27,7.48,.03),
    (71.14,9.32,7.45,.01),(73.31,9.34,7.72,0.),(76.1,9.23,7.91,-.09),
    (79.55,7.69,7.29,-.45),(81.86,5.11,5.23,-.85),(82.45,1.21,1.46,-1.)]
BRIDGE=[
    (63.76,9.62,.58),(64.16,9.79,.57),(64.53,10.23,.66),(64.82,11.02,.78),
    (65.07,11.45,.85),(65.38,11.55,.89),(65.73,11.41,.91),(66.78,11.02,.96),
    (68.35,10.34,.97),(69.51,9.96,1.19),(70.46,9.98,1.52),(71.79,9.52,1.7),
    (73.21,9.34,1.8)]


def portrait(section, panel):
    peach,rosy,shadow,lip,soft,sepia=map(colour,'F4C3A8 F48675 AC6250 AF5451 DA776B 6D3133'.split())
    # Slim neck with a slight laryngeal prominence and paired tendons.
    def throat(a,z):
        rx,ry,cx=shape_neck(z)
        y=ry*sin(a)
        detail=.29*bell(y,1.12)*bell(z-56.52,1.14)+.27*bell(abs(y)-1.75-.44*(z-54),.78)
        return cx+rx*cos(a)+max(0.,cos(a))*detail,y,z
    def shape_neck(z):
        return section([(49,7.94,9.74,-1.44),(52.8,6.51,7.37,-.65),(55.83,5.06,5.43,-.42),
                        (59.71,4.78,4.9,-.19),(62.17,4.89,4.91,.83),(66.55,5.28,4.72,1.02)],z)
    solid([[throat(tau*i/40,49+.5*j) for i in range(40)] for j in range(36)],
          lambda i:value(peach,.97-.27*bell(49+i//40*.5-59.8,2.9)),'Skin')

    @lru_cache(maxsize=1024)
    def row(z):
        return section(SKULL,z)
    @lru_cache(maxsize=1024)
    def nose(z):
        return section(BRIDGE,z)
    def planes(a,z):
        # Separate the frontal cheek planes and turn them towards the ear.
        malar=.365*bell(a-4.23,2.67)*bell(z-67.03,1.62)
        malar+=.155*bell(a-4.89,1.41)*bell(z-62.39,1.18)
        malar-=.128*bell(a-5.13,1.31)*bell(z-64.61,1.45)
        orbital=-.309*bell(a-3.31,2.06)*bell(z-69.,1.14)
        ridge=.383*bell(a-2.8,2.32)*bell(z-70.39-.116*(a-2),.78)
        temple=-.14*bell(a-6.33,1.28)*bell(z-70.04,1.67)
        brow=orbital+ridge+temple
        # Continuous bridge, rounded tip, alar cartilages and nostril notch.
        bridge=0.
        if 63.76<z<73.21:
            rx,_,cx=row(z)
            x,w=nose(z)
            entrance=min(1.,(z-63.76)/.51,(73.21-z)/.85)
            bridge=(x-rx-cx-.09*bell(z-70.1,.85))*bell(a,w)*entrance**2*(3.-2.*entrance)
        wing=.629*bell(a-.998,.488)*bell(z-65.03,.46)
        wing-=.111*bell(a-.856,.28)*bell(z-64.73,.115)
        wing+=.148*bell(a,.32)*bell(z-64.58,.37)
        groove=-.124*bell(a-1.51,.256)*bell(z-65.01,.45)
        muzzle=.394*bell(a,2.26)*bell(z-62.94,1.15)
        muzzle-=.117*bell(a-2.34,.37)*bell(z-62.76,.36)
        muzzle+=.092*bell(a-2.87,.81)*bell(z-63.45,1.02)
        chin=.164*bell(a,2.21)*bell(z-60.12,.77)-.084*bell(a,1.79)*bell(z-61.49,.45)
        return (malar+brow+bridge+wing+groove+muzzle+chin
                +.078*bell(a-.42,.29)*bell(z-63.71,.53)
                +.17*bell(a-4.13,1.94)*bell(z-62.,1.99))
    def face(y,z,h=0.):
        rx,ry,cx=row(z)
        return cx+rx*sqrt(max(0.,1.-(y/ry)**2))+planes(abs(y),z)+h,y,z
    def pt(a,z):
        rx,ry,cx=row(z)
        y=ry*sin(a)
        # Lift the rear underside of the chin up to the neck.
        lift=1.56*max(0.,1.-(z-58.55)/3.5)**2*max(0.,8.9-cx-rx*cos(a))*.23
        return (cx+rx*cos(a)+(planes(abs(y),z) if cos(a)>0 else 0.),y,z+lift)
    @lru_cache(maxsize=24576)
    def pigment(x,y,z):
        if x<0:return peach
        a=abs(y)
        blush=.354*bell(a-4.68,2.61)*bell(z-66.96,1.81)+.234*bell(a,1.8)*bell(z-65.,.89)
        blush+=.147*bell(a-1.44,1.31)*bell(z-62.77,.76)
        socket=.52*bell(a-3.47,2.09)*bell(z-69.6,.96)
        socket+=.201*bell(a-5.58,1.58)*bell(z-69.4,1.24)
        socket+=.246*bell(a-2.35,.49)*bell(z-62.76,.253)
        socket+=.125*bell(a-5.94,1.8)*bell(z-63.85,1.85)
        socket+=.13*bell(a-1.25,.58)*bell(z-66.76,1.44)
        socket+=.16*bell(a-1.13,.76)*bell(z-68.57,1.58)
        socket+=.329*bell(a-1.06,.53)*bell(z-64.71,.336)
        socket+=.17*bell(a,1.36)*bell(z-61.57,.44)
        return tint(tint(peach,rosy,blush),shadow,socket)
    angles=[-1.084+2.168*j/114 for j in range(114)]+[1.084+(tau-2.168)*j/42 for j in range(42)]
    zlist=[58.55+.19*i for i in range(27)]+[63.65+.11*i for i in range(32)]
    zlist+=[67.17+.174*i for i in range(30)]+[72.6,73.2,74.,75.2,76.1,78.,79.4,80.4,81.75,82.45]
    solid([[pt(a,z) for a in angles] for z in zlist],lambda _:pigment,'Skin')
    # The centre of the lower lip catches the light. Both vermilion borders
    # blend towards the surrounding skin. Corners lift only a little.
    def vermilion(u,v,upper):
        y=4.94*(u-.5)
        f=max(.0005,sin(pi*u))**.8
        m=62.612-.039*cos(y*2.81)+.154*(y/2.47)**2+.048*y/2.47
        z=m+v*f*(.304+.15*bell(abs(y)-.71,.45) if upper else -.503)
        return face(y,z,.024+f*(.196*(1-v)+(.175 if upper else .185)*sin(pi*v)))
    for top in [True,False]:
        def lip_colour(i):
            t=(i//48+.5)/9
            f=sin(pi*(i%48+.5)/48)
            dye=tint(lip if top else soft,peach,.112+.71*t**2+.185*(1-f))
            return tint(dye,sepia,.59*(1-t)**4)
        panel(lambda u,v:vermilion(u,v,top),48,9,lip_colour,'Skin',not top)
    tube([vermilion(i/42,0,True) for i in range(43)],[.006+.021*sin(i*pi/42) for i in range(43)],sepia,'Skin',6)

    for s in [-1,1]:
        tube([face(s*(.50+.76*i/18),64.72+.061*(i/18)+.088*(i/18)**2-.064*sin(i*pi/18),.023)
              for i in range(19)],[.007+.044*sin(i*pi/18) for i in range(19)],colour('724133'),'Skin',7)
        # Helix and forked antihelix, with space left for the earlobe.
        ell((-.55,7.15*s,66.72),(1.46,1.41,2.94),tint(peach,rosy,.19),'Skin',22,14)
        ell((-.68,7.88*s,68.13),(1.29,.59,1.24),tint(peach,rosy,.23),'Skin',16,9)
        ell((-.46,8.23*s,66.86),(.99,.39,1.79),tint(peach,shadow,.56),'Skin',18,12)
        def ear(path,radii,dye):
            smooth([(x,s*y,z) for x,y,z in path],radii,dye,'Skin',8)
        ear([(0,8.11,64.63),(-1.33,8.16,65.48),(-1.93,8.16,67.4),(-1.52,8.29,68.86),
             (-.3,8.28,69.2),(.77,8.29,68.71),(.51,8.51,67.92),(.11,8.53,67.71)],
            [.05,.25,.3,.33,.35,.28,.19,.05],peach)
        ear([(.38,8.32,65.16),(-.76,8.56,65.92),(-.97,8.65,67.11),(-.40,8.52,68.41)],
            [.08,.19,.2,.04],tint(peach,rosy,.35))
        _sculpt(s,panel,face,pigment,shadow)


# Cache the two alternate sculpts by vertex identity, even across the join
# with the other thirteen parts. Only these facial regions can move.
sculpts={'Blink':{}, 'Resolve':{}}


def _sculpt(*args,artist=None):
    shape=artist or _eye
    base=len(geo.verts)
    first=len(geo.faces)
    shape(*args,0.,0.)
    end=len(geo.verts)
    for name,target in sculpts.items():
        f=len(geo.faces)
        shape(*args,float(name=='Blink'),float(name=='Resolve'))
        assert len(geo.verts)-end==end-base
        assert len(geo.faces)==2*f-first
        assert all(tuple(v+end-base for v in a)==b for a,b in
                   zip(geo.faces[first:f],geo.faces[f:]))
        for i,(x,y,z) in enumerate(geo.verts[end:],base):
            if (x,y,z)!=geo.verts[i]:
                target[i]=(x,-y,z)
        del geo.verts[end:]
        del geo.faces[f:]
        del geo.paints[f:]


def track_vertices(head):
    attr=head.attributes.new('LidIndex','INT','POINT')
    attr.data.foreach_set('value',array('i',range(1,1+len(head.vertices))))


def expressions(mesh):
    attr=mesh.data.attributes['LidIndex']
    lookup={item.value-1:i for i,item in enumerate(attr.data) if item.value}
    mesh.data.attributes.remove(attr)
    basis=mesh.shape_key_add(name='Basis',from_mix=False)
    for name,points in sculpts.items():
        key=mesh.shape_key_add(name=name,from_mix=False)
        assert 500<len(points)<16000
        for i,xyz in points.items():
            target=key.data[lookup[i]]
            target.co=xyz
            assert (target.co-basis.data[lookup[i]].co).length<1.6
        print('JC_HERON_SHAPE',name,len(points))


def _eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('FFF4EB')
    ink=colour('211623')
    start,width,centre=1.514,3.596,3.192
    iris_z=68.903
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.744
        h=f*(.256-.156*(z-iris_z)**2)
        return face(s*a,z,h+.033+d)
    def bounds(u):
        f=max(.0001,sin(pi*u))**.756
        mid=68.59+.438*u+.023*s*(u-.4)
        lower=mid-f*(.427+.065*u)
        upper=mid+f*(.677-.18*u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*.281
        return lower+(rest-lower)*blink+.019*focus*f, upper+(rest-upper)*blink+.015*blink-.034*focus*f
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('C27364'),.59*bell(u,.128)+.41*bell(u-1,.159))
        return value(dye,(.985-.48*t**3)*(.72+.28*sin(pi*u)))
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
            d=f*(.68+.91*blink if top else -.789+.135*blink)
            z1=z+t*d
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            h=edge*(1.-t*t*(3.-2.*t))+f*(.047 if top else .016)*sin(pi*t)
            if top: h+=.117*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.213 if top else .107)*(1-v)**1.4
            dye+=.146*bell(u-.88,.29)*bell(v-.27,.3)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            edge=[lid(i/48,1,.094) for i in range(49)]
            x,y,z=edge[-1]
            edge.extend([face(s*(start+width+i*.077),z+.024*i+.004*i*i,.118-i*.019) for i in range(1,5)])
            tube(edge,[.009+.049*max(0.,sin(pi*i/52))**.68+.035*bell(i-42,9) for i in range(53)],ink,'Skin',7)
            tube([rim(i/44,.521+.126*i/44) for i in range(3,43)],
                 [.006+.018*sin(pi*i/44) for i in range(3,43)],colour('93524B'),'Skin',6)
            # A close grouping at the outer edge of the eyelid.
            for j in range(12):
                t=.55+.036*j+.004*sin(3.61*j)
                x,y,z=lid(t,1,.117)
                smooth([(x,y,z),(x+.046,y+.061*s,z+.038-.056*blink),
                        (x+.075,y+(.114+.008*j)*s,z+.086+.04*sin(2.9*j)-.194*blink)],
                       [.016,.019,.002],ink,'Skin',4,2)
        else:
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.005+.016*sin(i*pi/40) for i in range(41)],colour('AF645C'),'Skin',5)
            tube([lid(i/40,0,.092) for i in range(24,41)],
                 [.006+.017*sin(pi*(i-24)/16) for i in range(24,41)],colour('60362F'),'Skin',5)
            tube([rim(i/37,.46+.09*i/37) for i in range(7,34)],
                 [.004+.01*sin((i-7)*pi/26) for i in range(7,34)],colour('DDA188'),'Skin',5)
    def pupil(u,v):
        a=centre+1.328*(u-.5)
        h=sqrt(.673**2-(a-centre)**2)
        w=(a-start)/width
        # Keep circular fibres during the blink. The lids move in front of
        # them and the highlights, covering both when the eyes are closed.
        mid=68.59+.438*w+.023*s*(w-.4)
        f=max(.0001,sin(pi*w))**.756
        l=max(iris_z-h,mid-f*(.427+.065*w)-.016)
        r=min(iris_z+h,mid+f*(.677-.18*w)+.027)
        return eye(a,l+(r-l)*v,.038-iris_shift*blink)
    def amber(x,y,z):
        a,b=abs(y)-centre,z-iris_z
        r=sqrt(a*a+b*b)
        k=atan2(a,b)
        lines=.942+.16*sin(33*k+2*cos(7*k))+.129*cos(k*24+2*r)+.068*sin(k*52+17*r)
        ring=bell(r-.432,.099)
        shade=value(colour('93532E'),lines*(.69-1.06*b+.33*ring))
        return tint(colour('130F1B'),shade,min(1,max(0,min((r-.306)*16,(.65-r)*10))))
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.202*s,69.066,.078-.173*blink),(.057,.103,.095),colour('FFFCF7'),'Skin',11,7)
    ell(eye(centre-.324*s,68.962,.075-.178*blink),(.029,.047,.034),colour('D1E5F3'),'Skin',9,5)
    ell(eye(centre+.304*s,68.633,.065-.107*blink),(.027,.068,.034),colour('FFE597'),'Skin',9,5)
    # A soft root with short overlapping hairs, then a higher pointed tail.
    def brow(u,t,h=.043):
        a=1.079+4.682*u+.167*t-.121*focus*bell(u,.39)
        z=70.135+.692*u+.189*sin(3.3*u)-.052*sin(u*8.34)
        z+=.047*s*sin(pi*u)-focus*(.351-.381*u)-.049*blink
        width=.517*(.432+.664*sin(pi*u)**.688)*min(1.,(1.004-u)*3.217)
        return face(s*a,z+width*(t-.5),h)
    def dye(i):
        u,v=(i%44+.5)/44,(i//44+.5)/9
        return tint(ink,colour('BC775D'),.765*bell(u,.139)+.078*bell(v-.99,.188)+.021*sin(65*u)**2)
    panel(brow,44,9,dye,'Skin',s<0)
    for i in range(39):
        u=.0001+.0199*i
        length=.063+.099*sin(1.87*i)**2
        v=.04+.53*cos(3*i)**2
        points=[brow(u+j*length/5,v+j*(.173-.111*u),.059) for j in range(6)]
        tube(points,[.003,.014,.021,.018,.012,.003],value(ink,1+.33*sin(i*4.2)),'Skin',4)
