"""Shen Ting, in centimetres. The central profile controls both the skin
and the edges of the eyelids and lips, including in strict profile."""
from math import cos, sin, exp, sqrt, pi, tau, atan2
from functools import lru_cache
from pilgrim_shapes import solid, ell, smooth, tube, value, colour


def bell(v, r):
    return exp(-(v/r)**2)


def tint(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


# The face narrows below the lateral cheek plane. The rear of the jaw
# joins the neck above the chin, so the chin has an underside in profile.
SKULL=[
    (58.55,.73,.78,8.08),(58.74,2.42,1.97,6.85),(59.28,4.44,3.13,5.14),
    (60.08,5.97,4.13,3.66),(61.26,7.12,5.23,2.34),(62.88,8.07,6.07,1.41),
    (64.98,8.74,6.77,.63),(67.12,9.14,7.49,.24),(68.86,9.29,7.61,.04),
    (70.81,9.39,7.53,.01),(73.31,9.34,7.72,0.),(76.1,9.23,7.91,-.09),
    (79.55,7.69,7.29,-.45),(81.86,5.11,5.23,-.85),(82.45,1.21,1.46,-1.)]
# z, centre of dorsum in X, width of the highlighted ridge
BRIDGE=[
    (63.76,9.62,.59),(64.09,9.77,.59),(64.37,10.26,.68),(64.62,10.99,.79),
    (64.96,11.41,.95),(65.24,11.52,.98),(65.66,11.4,.99),(66.72,10.95,1.03),
    (68.27,10.31,1.1),(69.45,9.98,1.24),(70.37,10.01,1.54),(71.79,9.55,1.72),
    (73.21,9.34,1.8)]


def portrait(section, panel):
    peach,rosy,shadow,lip,soft,sepia=map(colour,'F1BFA3 EE897C AE6458 A6514B D78374 542326'.split())
    # Slim neck with a slight laryngeal prominence and paired tendons.
    def throat(a,z):
        rx,ry,cx=shape_neck(z)
        y=ry*sin(a)
        detail=.29*bell(y,1.12)*bell(z-56.52,1.14)+.27*bell(abs(y)-1.75-.44*(z-54),.78)
        return cx+rx*cos(a)+max(0.,cos(a))*detail,y,z
    def shape_neck(z):
        return section([(49,7.94,9.74,-1.44),(52.8,6.51,7.37,-.65),(55.83,5.42,5.77,-.58),
                        (59.71,5.04,5.32,-.4),(62.17,5.38,5.64,-.18),(66.55,5.86,6.19,0.)],z)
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
        malar=.28*bell(a-4.43,2.71)*bell(z-66.97,1.75)
        orbital=-.245*bell(a-3.19,2.13)*bell(z-68.92,.97)
        ridge=.45*bell(a-2.91,2.51)*bell(z-70.19-.126*(a-2),.79)
        temple=-.14*bell(a-6.33,1.28)*bell(z-70.04,1.67)
        brow=orbital+ridge+temple
        # Continuous bridge, rounded tip, alar cartilages and nostril notch.
        bridge=0.
        if 63.76<z<73.21:
            rx,_,cx=row(z)
            x,w=nose(z)
            entrance=min(1.,(z-63.76)/.51,(73.21-z)/.85)
            bridge=(x-rx-cx-.09*bell(z-70.1,.85))*bell(a,w)*entrance**2*(3.-2.*entrance)
        wing=.715*bell(a-1.04,.565)*bell(z-64.87,.51)
        groove=-.113*bell(a-1.59,.32)*bell(z-64.87,.48)
        muzzle=.293*bell(a,2.16)*bell(z-62.91,1.3)
        chin=.141*bell(a,1.95)*bell(z-59.95,.77)-.053*bell(a,1.53)*bell(z-61.48,.49)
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
        blush=.33*bell(a-4.41,2.31)*bell(z-66.74,1.47)+.178*bell(a,1.8)*bell(z-65.,.89)
        socket=.43*bell(a-3.49,2.12)*bell(z-69.31,.92)
        socket+=.16*bell(a-1.13,.76)*bell(z-68.57,1.58)
        socket+=.22*bell(a-1.15,.66)*bell(z-64.49,.39)
        socket+=.17*bell(a,1.36)*bell(z-61.57,.44)
        return tint(tint(peach,rosy,blush),shadow,socket)
    angles=[-.893+1.786*j/88 for j in range(88)]+[.893+(tau-1.786)*j/32 for j in range(32)]
    zlist=[58.55+.19*i for i in range(27)]+[63.65+.11*i for i in range(32)]
    zlist+=[67.17+.174*i for i in range(30)]+[72.6,73.2,74.,75.2,76.1,78.,79.4,80.4,81.75,82.45]
    solid([[pt(a,z) for a in angles] for z in zlist],lambda _:pigment,'Skin')
    # The centre of the lower lip catches the light. Both vermilion borders
    # blend towards the surrounding skin. Corners lift only a little.
    def vermilion(u,v,upper):
        y=4.94*(u-.5)
        f=max(.0005,sin(pi*u))**.8
        m=62.56-.052*cos(y*2.84)+.094*(y/2.47)**2
        z=m+v*f*(.278+.139*bell(abs(y)-.71,.41) if upper else -.443)
        return face(y,z,.024+f*(.156*(1-v)+(.138 if upper else .155)*sin(pi*v)))
    for top in [True,False]:
        def lip_colour(i):
            t=(i//48+.5)/9
            f=sin(pi*(i%48+.5)/48)
            dye=tint(lip if top else soft,peach,.07+.61*t**3+.21*(1-f))
            return tint(dye,sepia,.59*(1-t)**4)
        panel(lambda u,v:vermilion(u,v,top),48,9,lip_colour,'Skin',not top)
    tube([vermilion(i/42,0,True) for i in range(43)],[.011+.029*sin(i*pi/42) for i in range(43)],sepia,'Skin',6)

    for s in [-1,1]:
        tube([face(s*(.53+.78*i/18),64.51+.083*(i/18)+.092*(i/18)**2-.051*sin(i*pi/18),.031)
              for i in range(19)],[.007+.055*sin(i*pi/18) for i in range(19)],colour('724133'),'Skin',7)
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
        _eye(s,panel,face,pigment,shadow)


def _eye(s,panel,face,pigment,shadow):
    start,width,centre=1.53,3.55,3.203
    iris_z=68.89
    ivory=colour('ECDCCF')
    ink=colour('211923')
    def eye(a,z,d=0.):
        # A low lens under the lids. The tapered corners rejoin the orbit.
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.75
        depth=f*(.158-.079*(z-68.88)**2)+.027+d
        return face(s*a,z,depth)
    def lid(u,t,d=0.):
        f=max(.001,sin(pi*u))**.779
        z=68.59+.437*u+f*((.989-.197*u)*t-.378-.06*u)
        return eye(start+width*u,z,d)
    def whites(i):
        u,t=(i%44+.5)/44,(i//44+.5)/12
        return value(tint(ivory,shadow,.45*bell(u,.117)+.26*bell(u-1,.149)),
                     (.85-.47*t**3)*(.68+.32*sin(pi*u)))
    panel(lid,44,12,whites,'Skin',s<0)
    for top in (False,True):
        def rim(u,t):
            x,y,z=lid(u,top)
            a=abs(y)
            f=max(.001,sin(pi*u))**.68
            z+=f*t*(.55 if top else -.82)
            h=x-face(y,lid(u,top)[2])[0]
            # Smoothstep the transition to the cheek, including its tangent.
            depth=h*(1-t*t*(3-2*t))+(.062 if top else .006)*f*sin(pi*t)**2
            return face(y,z,depth+.009-.024*t**3)
        def lid_colour(i):
            v=(i//44+.5)/10
            amount=(.305 if top else .19)*(1-v)**1.45
            return lambda x,y,z: tint(pigment(x,y,z),shadow,amount)
        panel(rim,44,10,lid_colour,'Skin',(s<0)==top)
        if top:
            # Project a tapered outer corner beyond the wet line.
            edge=[lid(i/48,1,.017) for i in range(49)]
            for i in range(1,5):
                edge.append(face(s*(start+width+.078*i),69.031+.034*i,.039))
            tube(edge,[.008+.069*max(0.,sin(pi*i/52))**.73+.027*bell(i-41,7) for i in range(53)],ink,'Skin',6)
            tube([rim(i/40,.58+.17*i/40) for i in range(4,39)],
                 [.006+.016*sin(pi*i/40) for i in range(4,39)],colour('985F51'),'Skin',5)
        else:
            tube([lid(i/40,0,.022) for i in range(41)],
                 [.007+.017*sin(pi*i/40) for i in range(41)],colour('A46456'),'Skin',5)
            tube([lid(i/40,0,.032) for i in range(26,41)],
                 [.009+.017*sin(pi*(i-26)/14) for i in range(26,41)],colour('583332'),'Skin',5)
    def pupil(u,v):
        # Clip the iris at each lid. It continues below the top lid at rest.
        a=centre+1.303*(u-.5)
        h=sqrt(.656**2-(a-centre)**2)
        w=(a-start)/width
        lo=max(iris_z-h,lid(w,0)[2]+.009)
        hi=min(iris_z+h,lid(w,1)[2]-.022)
        assert hi>lo
        return eye(a,lo+(hi-lo)*v,.031)
    def iris_tone(x,y,z):
        a=abs(y)-centre
        b=z-iris_z
        r=sqrt(a*a+b*b)
        k=atan2(a,b)
        fibres=.84+.17*sin(38*k+2*sin(7*k))+.1*cos(k*27)
        tone=value(colour('905333'),fibres*(.79-.87*b))
        return tint(colour('181320'),tone,min(1,max(0,min((r-.32)*12,(.62-r)*12))))
    panel(pupil,38,18,lambda _:iris_tone,'Lacquer',s<0)
    ell(eye(centre-.211*s,69.,.061),(.063,.088,.081),colour('FFFAE8'),'Skin',12,6)
    ell(eye(centre+.315*s,68.61,.056),(.036,.049,.026),colour('EBBD8C'),'Skin',9,5)
    # Overlap fine, directionally combed brow hairs at the head of the brow.
    def brow(u,t,depth=.031):
        a=1.016+4.78*u+.20*t
        z=69.98+.865*u+.173*sin(3.94*u)+.045*sin(7.63*u-2)
        height=.545*(.72+.44*sin(3.3*u))*min(1.,(1.002-u)*2.89)
        return face(s*a,z+height*(t-.5),depth)
    def dye(i):
        u=(i%42)/42
        return tint(ink,colour('764437'),.66*bell(u,.14)+.052*sin(66*u)**2)
    panel(brow,42,7,dye,'Skin',s<0)
    for i in range(12):
        u=-.043+.042*i
        f=.19+.1*sin(i*3.71)
        tube([brow(u+j*.036,f+.125*j,.049) for j in range(6)],
             [.006,.011,.019,.015,.012,.004],ink,'Skin',5)
