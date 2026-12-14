"""Heng. Narrow-sleeved travelling robe, kingfisher silk and a curved waist jade.

The two sides of the lapel, its gold binding and the fine needlework are
cut together on the same tunic. Local measurements in centimetres before
the rig conversion and Y reflection in pilgrim_shapes.
"""
from math import atan2, cos, exp, pi, sin, tau
import pilgrim_shapes as geo
import lan_mantle as lan
from lan_mantle import _ease
from jade_mantle import (ink, reed, mist, pale, ivory, gilt, bronze, ochre,
                         jade, red, _line, _leaf)

turquoise, glaze, thread, snow, pearl, oxblood = map(
    geo.colour, '318D92 72BBA9 D9AB67 E0EBD4 F8E4AC 8E2224'.split())


def neckline(coat):
    # Fit over the ribs, with a gentle inward break where the sash binds.
    # Preserve the original seam at the waist and the neck intersection.
    lan.neckline(coat)
    coat[1:7]=[(15.5,12.17,16.15),(21.,10.75,14.26),(28.,11.04,14.94),
               (37.8,13.28,17.91),(43.7,13.26,18.51),(48.,11.62,16.45)]


def _wings(tunic):
    # A second egret on the wearer's left front. Satin stitches follow
    # the breast curvature. The beak points towards the upper toggle.
    def at(a,z,h=.30):
        x,y,z=tunic(-a,z)
        return x+h*cos(a),y-h*sin(a),z
    def line(path,width,c):
        _line([at(a,z) for a,z in path],width,c)

    line([(.25,32.14),(.37,32.96),(.43,33.32),(.50,32.89),(.49,32.1),
          (.51,31.48),(.63,31.06),(.74,31.29)],
         [.027,.143,.265,.171,.124,.18,.28,.24],snow)
    _leaf(at,[(.24,32.0),(.29,32.4),(.32,32.64),(.364,32.91)],thread,.102)
    geo.ell(at(.411,33.39,.54),(.11,.10,.093),ink,'Silk',7,4)
    _leaf(at,[(.406,33.61),(.457,33.71),(.501,33.61),(.54,33.17)],red,.125)
    _leaf(at,[(.51,31.23),(.61,30.96),(.709,31.02),(.962,32.48)],ivory,.60)
    _leaf(at,[(.551,31.11),(.7,30.73),(.879,31.51),(1.02,32.61)],glaze,.33)
    # The longer primaries cross the loop of reeds and open into the
    # empty ground above the breast. Leave silk between the shafts.
    for j,c in enumerate((snow,ivory,pale,mist,glaze,turquoise)):
        _leaf(at,[(.598+.018*j,31.18),(.654+.047*j,32.4),
                  (.675+.081*j,34.61-.38*j),(.601+.111*j,37.28-.61*j)],c,.29-.023*j)
    _leaf(at,[(.57,31.29),(.578,31.80),(.555,33.03),(.537,34.62)],mist,.215)
    for j in range(2):
        line([(.72,30.94-j*.45),(.88,30.71-j*.43),
              (1.062,31.96-j*.81),(1.13,31.34-j*.81)],[.11,.086,.068,.023],thread)

    # Gold grains and a second, thinner tuft on the opposite breast.
    def near(a,z):
        return at(-a,z,.256)
    for k,c in enumerate((reed,glaze,thread)):
        _leaf(near,[(.72,30.1),(.641-.037*k,31.38),
                    (.594-.095*k,33.83),(.655-.104*k,36.81-.97*k)],c,.177-.029*k)
    for a,z in [(.41,35.7),(.58,37.8),(.87,35.9),(1.06,34.4),(-.51,34.77)]:
        geo.ell(at(a,z),(.110,.112,.195),pearl,'Silk',6,4)


def _silk(first,last):
    # Lift the old charcoal ground into ink blue. Varied bias sheen on
    # the wider folds keeps highlights off the pale threads and hardware.
    for i in range(first,last):
        c,slot=geo.paints[i]
        if slot!='Silk' or callable(c) or c[0] > .043 or c[1] > .122 or c[2]<c[0]:
            continue
        def dye(x,y,z,c=c):
            warp=.5+.5*sin(.26*y+.38*z+.86*cos(.51*x-.13*z))
            bias=.5+.5*cos(.67*x-.25*z+.29*y)
            k=.83+.20*warp+.15*bias
            return c[0]*k,c[1]*k*1.61,c[2]*k*1.32
        geo.paints[i]=dye,slot


def robe(tunic,cloth_panel):
    _wings(tunic)
    lan.robe(tunic,cloth_panel)
    _silk(0,len(geo.faces))
    # Unroll the raised neckline to expose a little more throat. Keep
    # the two ivory returns and their piping continuous at the shoulder.
    for i,(x,y,z) in enumerate(geo.verts):
        v=_ease(1.6,7.3,x)*_ease(33.,50.,z)
        center=exp(-((y+.7)/7.5)**2)
        throat=v*center
        geo.verts[i]=(x+.32*throat,y*(1.+.063*throat),z-1.98*throat-.42*v)


def collar():
    # Turn the forward tips of the existing rear yoke under the scarf.
    # The arm must be able to swing forward without cutting the egret
    # in half along the straight front edge of the yoke.
    start=geo.verts.index((9.*cos(.95),12.*sin(.95),54.))
    for i in range(start,start+7*2*49):
        x,y,z=geo.verts[i]
        k=_ease(0.,6.,x)*_ease(10.,17.,abs(y))
        geo.verts[i]=(x*(1.-.56*k),y,z-1.04*k)
    first=len(geo.verts)
    lan.collar()
    # Press the trailing edge into the garment at each deltoid. The
    # clasp remains slightly proud, with its jade tip below the piping.
    for i in range(first,len(geo.verts)):
        x,y,z=geo.verts[i]
        weight=_ease(-6.,8.,x)*_ease(40.,53.,z)
        geo.verts[i]=(x+.33*weight,y*(1.-.027*weight),z-.59*weight)


def sleeve(s):
    lan.sleeve(s)
    _silk(0,len(geo.faces))


def tailor(s):
    # The inset and the egret are one stitched piece. Fold the high
    # shoulder into a flatter slope and take the sleeve in at the elbow.
    # The cuff still lines up with the existing wrist guard.
    for i,(x,y,z) in enumerate(geo.verts):
        axis=20.+2.*_ease(46.,24.,z)
        u=s*y-axis
        a=atan2(u,x)
        t=_ease(22.3,34.,z)
        cap=_ease(33.,54.,z)
        bias=_ease(23.,30.,z)*_ease(39.,32.,z)
        pleat=.051*cos(5.*a+.162*z)+.035*sin(3*a-.17*z)+.018*sin(9*a+.59*z)
        radial=.919-.199*t+.047*cap+bias*pleat
        shoulder=cap*(3.65+.25*u)+1.10*_ease(50.2,56.2,z)
        drape=bias*(.74*cos(a+.080*z)+.43*sin(2*a-.152*z))
        tip=_ease(0.,7.,u)*_ease(32.,39.,z)*_ease(48.,41.,z)
        geo.verts[i]=(x*radial,s*(axis+u*radial-.28*t-.075*cap),
                      z-shoulder+drape-1.73*tip)


def _pendant(surface):
    # Curved jade suspended from the lower edge of the belt. Cords,
    # jade and tassel are couched on the front panel; use the same
    # surface for every channel to follow the waist/thigh weight blend.
    def at(q,t,h=.62):
        x,y,z=surface(t,q)
        return x+h,y,z

    for s in (-1,1):
        for j in range(2):
            _line([at(s*(.59+.048*j),-.109,.32),at(s*(.559+.042*j),-.018,.98),
                   at(s*(.52+.032*j),.054,1.24),at(s*.50,.123,1.17)],
                  [.189,.146,.124,.116],oxblood if not j else ochre)
        geo.ell(at(s*.51,.052,1.1),(.38,.38,.39),gilt,'Bronze',8,5)
        geo.ell(at(s*.49,.114,1.19),(.39,.46,.48),red,'Silk',9,5)

    # The jade is a bevelled crescent with a milky pale rim. The
    # section widens at the middle, retaining a curved negative space.
    def cut(u,v):
        return at(.587*u,.181-.066*u*u+.027*(1.23-.44*u*u)*sin(v),
                  .903+(.38+.11*(1-u*u))*cos(v))
    rows=[[cut(-1.+i/16.,tau*k/12) for k in range(12)] for i in range(33)]
    def body(i):
        if i>=384:return jade
        return [glaze,turquoise,jade,turquoise,jade,jade,jade,jade,
                turquoise,glaze,pale,glaze][i%12]
    geo.solid(rows,body,'Lacquer')
    for s in (-1,1):
        # Paired gold end caps and a curled inward vein.
        geo.tube([cut(s*.938,tau*k/12) for k in range(13)],.083,bronze,'Bronze',6,True)
        _line([at(s*u,.181-.188*u*u+d,1.399) for u,d in
               [(0,.01),(.14,-.009),(.289,.002),(.394,.004),(.434,-.009),(.393,-.016)]],
              [.043,.088,.078,.076,.066,.039],thread,'Bronze')
    for d,r,c in [(.226,.46,red),(.247,.21,gilt),(.272,.49,glaze)]:
        geo.ell(at(0,d,1.),(r,r,r*1.12),c,'Bronze' if c==gilt else 'Lacquer',10,6)
    for i in range(7):
        q=(i-3)*.015
        geo.tube([at(0,.29,.91),at(q,.316,.83),at(q+.016,.363,.78),
                  at(1.29*q+.022,.409+.017*sin(4.*i),.81)],
                 [.081,.123,.12,.051],geo.value(red,.74+.21*sin(i)),'Silk',6)


def flap(sign,surface):
    # Install the pendant before cutting the apron so that the raised
    # hardware and the pleats lengthen together.
    if sign>0:
        _pendant(surface)
    lan.flap(sign,surface)


def skirt(s,surface):
    start=geo.verts.index(surface(0.,0.))
    face=next(i for i,f in enumerate(geo.faces) if start in f)
    lan.skirt(s,surface)
    # Carry the bias into the split side panels and lengthen the back
    # points, still ending above the heaviest part of the boot winding.
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        weight=_ease(0.,-34.,z)
        back=_ease(10.,-13.,x)
        # Ease the upper ends of the pleats into the elliptical belt.
        at_belt=_ease(-7.,5.25,z)
        radius=max(1.,((x/13.30)**2+(y/18.06)**2)**.5)
        k=1.-at_belt*(1.-1./radius)
        geo.verts[i]=(x*k-.60*weight,s*(10.+(s*y-10.)*(1.+.096*weight))*k,
                      z-(1.37+4.32*back)*weight)
    _silk(face,len(geo.faces))
