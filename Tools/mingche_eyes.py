"""Mingche. Almond lids, amber irides and two brush-like brow streams.
The same topology is sampled at neutral, Blink and Resolve in rig centimetres.
"""
from math import sin, cos, pi, atan2, sqrt
from random import Random

from heron_face import bell, tint
from pilgrim_shapes import colour, value, ell, tube, smooth


def eye(s,panel,face,pigment,shadow,blink,focus):
    ivory=colour('FFF3E9')
    ink=colour('281E20')
    start,width,centre=1.394,3.727,3.098
    iris_z=68.864+.009*s
    def eye(a,z,d=0.):
        u=(a-start)/width
        f=max(.0001,sin(pi*u))**.811
        # Keep the corneal bulge off the inner corner in profile.
        h=f*(.244-.236*(z-iris_z)**2)+.107*bell(a-centre,.746)*f
        return face(s*a,z,h+.032+d)
    def contours(u):
        # The high point of the upper lid is nasal to the low point
        # of the lower lid. The two arcs turn together at the temple.
        f=max(.0001,sin(pi*u))**.832
        mid=68.628+.312*u+.024*s*(u-.51)-.071*bell(u-.055,.096)
        mid+=.081*bell(u-.938,.127)-.043*bell(u-.685,.21)
        lower=mid-f*(.307+.276*u-.109*bell(u-.09,.16)+.034*bell(u-.631,.218))
        upper=mid+f*(.55-.103*u+.099*bell(u-.313,.224)+.049*bell(u-.67,.202))
        return lower,upper,mid,f
    def bounds(u):
        lower,upper,mid,f=contours(u)
        # The crease bends over the cornea. The lower lid rises slightly.
        rest=mid-f*(.244+.046*bell(u-.513,.303))
        return lower+(rest-lower)*blink+.059*focus*f, upper+(rest-upper)*blink+.01*blink-.104*focus*f*(1.17-.39*u)
    def lid(u,t,d=0.):
        lo,hi=bounds(u)
        return eye(start+width*u,lo+(hi-lo)*t,d)
    def whites(i):
        u,t=(i%48+.5)/48,(i//48+.5)/12
        dye=tint(ivory,colour('DB958C'),1.0*bell(u,.138)+.51*bell(u-1,.185))
        return value(dye,(.962-.389*t**2.34)*(.686+.299*sin(pi*u)))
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
            anchor=contours(u)[int(top)]+f*(.891 if top else -1.003)
            z1=z+t*(anchor-z)
            edge=x-face(y,z)[0]
            # The lid hugs the eye at its edge and fades into the socket.
            # Ease the lower eyelid into the cheek over a longer arc.
            w=t if top else t**.719
            h=edge*(1.-w*w*(3.-2.*w))+f*(.067 if top else .015)*sin(pi*t)
            if top:
                fold=.316+.081*bell(u-.495,.3)+.061*u
                h-=(.043-.036*blink)*f*bell(t-fold,.144)
                h+=.019*f*bell(t-.159,.11)
            else:
                # A raised lid margin, then a soft fold turning into cheek.
                h+=.024*f*bell(t-.231,.146)-.012*f*bell(t-.624,.178)
            if top: h+=.094*blink*f*sin(pi*t)
            return face(y,z1,h+.023+.063*(1.-t)**3-.031*t*t)
        def lid_colour(i):
            v=(i//48+.5)/12
            u=(i%48+.5)/48
            dye=(.372 if top else .164)*(1-v)**1.35
            if top:
                dye+=.19*bell(v-.316-.081*bell(u-.495,.3)-.061*u,.129)*sin(pi*u)**.76
            else:
                dye+=.034*bell(v-.654,.141)*bell(u-.406,.384)
            dye+=.169*bell(u-.88,.26)*bell(v-.27,.3)+.137*bell(u-.086,.09)*bell(v,.224)
            return lambda x,y,z:tint(pigment(x,y,z),shadow,dye)
        panel(rim,48,12,lid_colour,'Skin',(s<0)==top)
        if top:
            # Narrow, warm lash line, tapering where it enters the orbital fold.
            edge=[lid(i/48,1,.093) for i in range(49)]
            z=edge[-1][2]
            edge.extend([face(s*(start+width+i*.048),z+.008*i+.004*i*i,.082-i*.015) for i in range(1,5)])
            tube(edge,[.003+.044*max(0.,sin(pi*i/52))**.901+.017*bell(i-34,6.9)
                       for i in range(53)],ink,'Skin',7)
            # The moving fold is modelled by rim(). A second floating
            # stroke above the lashes splits the silhouette during closure.
            # A close grouping at the outer edge of the eyelid.
            for j in range(13):
                t=.407+.044*j+.009*sin(3.61*j)
                x,y,z=lid(t,1,.102)
                smooth([(x,y,z),(x+.046,y+.061*s,z+.038-.056*blink),
                        (x+.075,y+(.081+.006*j)*s,z+.041+.022*sin(2.9*j)-.096*blink)],
                       [.012,.013,.002],ink,'Skin',4,2)
        else:
            # A pale meniscus sits just above the lower lid. At the
            # inner canthus it disappears into the warm tear duct.
            tube([lid(i/48,0,.096) for i in range(6,39)],
                 [.006+.013*sin((i-6)*pi/32)**1.71 for i in range(6,39)],colour('FFE2C9'),'Skin',5)
            tube([lid(i/40,0,.095) for i in range(41)],
                 [.003+.017*sin(i*pi/40) for i in range(41)],colour('B67560'),'Skin',5)
            tube([lid(i/40,0,.099) for i in range(22,41)],
                 [.002+.013*sin(pi*(i-22)/18) for i in range(22,41)],colour('8D5245'),'Skin',5)
            tube([rim(i/37,.513+.078*i/37) for i in range(7,34)],
                 [.002+.005*sin((i-7)*pi/26) for i in range(7,34)],colour('D59983'),'Skin',5)
    tube([lid(i/160,.184+.004*i,.061) for i in range(1,19)],
         [.003+.026*sin((i-1)*pi/18) for i in range(1,19)],colour('CD8979'),'Skin',5)
    def pupil(u,v):
        a=centre+1.301*(u-.5)
        h=sqrt(.657**2-(a-centre)**2)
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
        # Broken amber fibres around the pupillary margin, fading to
        # a mahogany limbus. Keep the upper iris under the lash shadow.
        lines=.96+.193*sin(29*k+1.51*cos(7*k))+.168*cos(19*k+3*r)+.101*sin(k*46+17*r)
        ring=bell(r-.402-.014*cos(19*k),.057)+.26*bell(r-.491,.041)
        shade=value(colour('703C1A'),lines*max(.16,.449-1.153*b+.478*ring))
        edge=min(1.,max(0.,min((r-.309)*25.,(.623-r)*13.)))
        dark=tint(colour('100E13'),colour('2E1D18'),min(1.,max(0.,(r-.4)*5.)))
        color=tint(dark,shade,edge)
        sky=bell(b-.178-.19*a*s,.108)*bell(a+.141*s,.365)
        arc=bell(r-.458,.053)*bell(b+.292,.188)*bell(a-.231*s,.206)
        color=tint(color,colour('EDB270'),arc*.222)
        return tint(color,colour('9DB2BA'),.247*sky)
    panel(pupil,48,22,lambda _:amber,'Lacquer',s<0)
    ell(eye(centre-.185*s,68.991,.088-.463*blink),(.037,.089,.078),colour('FFF9E3'),'Skin',10,7)
    ell(eye(centre-.292*s,68.962,.079-.441*blink),(.022,.036,.031),colour('D6E4E9'),'Skin',8,5)
    ell(eye(centre+.316*s,68.545,.073-.432*blink),(.017,.062,.023),colour('E8AD71'),'Skin',8,5)

    # Low, nearly straight medial brow, lifted at the outer third.
    # The two streams converge above the temple into a tapered point.
    def brow(u,v,d=.045):
        root=min(1.,u/.189)**.747
        a=1.056+4.818*u+.119*v-.097*focus*bell(u,.361)
        a+=.275*(1.-root)*(v-.451)
        z=70.297+.594*u-.053*bell(u-.202,.217)
        z+=.186*bell(u-.709,.233)-.235*bell(u-1.023,.175)
        z+=.066*s*sin(pi*u+.197)-focus*(.304-.278*u)-.029*blink
        h=(.403+.181*sin(pi*u)+.109*bell(u-.241,.201))*(.445+.555*root)
        tail=min(1.,max(.012,(1.006-u)*3.254))
        h*=tail*(1.+tail-tail*tail)
        return face(s*a,z+h*(v-.5),d)
    def base(i):
        u,v=(i%48+.5)/48,(i//48+.5)/10
        k=.864*bell(u,.161)+.468*bell(v,.241)+.528*bell(v-1.,.208)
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
            b=v+(end-v)*t+(.084+.085*root)*sin(t*pi)
            path.append(brow(a,b,.054+.024*sin(t*pi)))
        dye=tint(ink,colour('8B5C4B'),rng.uniform(.014,.147)+.179*root)
        tube(path,[.002,.011,.014,.012,.005,.0015],dye,'Skin',4)
