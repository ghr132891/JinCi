"""A gallery column and one projecting roof beam, in cm from the deck.

The decreasing thickness of the bracket members follows the Shengmu Hall
study at https://arch.xmu.edu.cn/info/1161/19204.htm. The carving, colours
and inward reach here are for the fictional upper stage. -Y faces the well.
"""
from math import cos, sin, pi, tau

from pilgrim_shapes import colour, value, joint, solid

WOOD, PAINT, STONE, METAL = 'Carving', 'Lacquer', 'Stone', 'Bronze'
shadow, elm, worn, wine, red, clay, ink, lapis, jade, mist, ochre, brass = map(
    colour, '241C18 50352B 845736 6C2D23 9B4430 AE593A 1F3637 30505C '
            '40786E 78A398 A57547 B18B56'.split())
slate, ash, lime, darkstone = map(colour, '585959 8A887B A6A396 393F40'.split())


def _turn(levels, slot, n=24):
    # A little variation runs along the stave, even between painted courses.
    rings = [[(r*cos(tau*j/n), r*sin(tau*j/n), z) for j in range(n)]
             for z,r,tint in levels]
    def dye(i):
        if i >= n*(len(levels)-1):
            return levels[-1 if i%2 else 0][2]
        k,j=divmod(i,n)
        return value(levels[k][2],1.+.06*sin(j*2.13)+.035*cos(j*3.91+.48*k))
    solid(rings,dye,slot)


def _seat(x,y,w,d,levels,slot):
    # Chamfer the corners of each spreading bearing block.
    outline=((-1,-.83),(-.83,-1),(.83,-1),(1,-.83),(1,.83),(.83,1),(-.83,1),(-1,.83))
    rings=[[(x+u*w*.5*s, y+v*d*.5*s, z) for u,v in outline] for z,s,c in levels]
    def dye(i):
        k,j=divmod(i,8)
        return value(levels[k][2],1.07 if j%2==0 else .97)
    solid(rings,dye,slot)


def _foot():
    _seat(0,0,100,100,[(0,.99,darkstone),(3,1,slate),(14,1,ash),
                       (17,.95,lime),(18,.94,ash)], STONE)
    _turn([(17,44,darkstone),(19,47,ash),(21,47.5,lime),(23,47.5,slate),
           (25,44,darkstone),(27,43,slate),(30,44,ash),(34,41,ash),
           (39,36,darkstone),(40,36,ash),(42,40,lime),(44,40,slate),
           (45,36,darkstone),(49,36,ash),(51,34,slate)],STONE)
    # Petal crests grow out of the stone drum, in relief above its shadow.
    for j in range(12):
        a=(j+.5)*tau/12
        rings=[]
        for z,r,w,h in ((26,43,1,1.2),(29,43,7.7,3.4),(33,41,10.2,4.3),
                        (37,38,7.7,3.2),(40,35,3,1.4)):
            row=[]
            for t,b in ((-3,0),(-1,-1),(.52,-.70),(1,0),(.52,.70),(-1,1)):
                u,v=r+h*t,w*b
                row.append((u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z))
            rings.append(row)
        solid(rings,lambda i:(slate,ash,lime,ash,slate,darkstone)[i%6],STONE)


def _post():
    _turn([(49,29,shadow),(54,30,wine),(79,30,red),(135,30,red),
           (262,29.7,red),(361,29.1,wine),(393,28.6,wine),
           (424,27.9,shadow),(444,27.6,shadow)],PAINT,28)
    for z,r in ((54,32),(390,31.1)):
        _turn([(z,r-2,shadow),(z+2,r,elm),(z+7,r,worn),(z+9,r-1,wine),
               (z+20,r-1,elm),(z+22,r,shadow),(z+26,r,elm),(z+27,r-2,elm)],WOOD)
        for dz in (5,22):
            _turn([(z+dz,r-.4,ochre),(z+dz+1,r+.44,brass),(z+dz+2.6,r+.44,ochre),
                   (z+dz+3.35,r-.4,ochre)],METAL)
    _turn([(416,29,shadow),(419,32,lapis),(423,33,jade),(431,36,ink),
           (434,36,ochre),(436,34,elm),(441,34,elm)],PAINT)


def _dou(x,y,z,w,d,h,tint):
    steps=((0,.59,shadow),(.17,.59,tint),(.57,.94,elm),
           (.64,.94,ochre),(.72,1,tint),(1,1,shadow))
    _seat(x,y,w,d,[(z+h*t,s,c) for t,s,c in steps],PAINT)


def _member(stations,width,colors,cross=False,x=0,y=0,slot=PAINT):
    # Each section is normal to the run. Its top remains flat where the
    # next tier bears on it. Positive transverse stations point outwards.
    rings=[]
    for a,bottom,top in stations:
        cut=min((top-bottom)*.19,width*.086)
        w=width*.5
        yz=((-w+cut,bottom),(w-cut,bottom),(w,bottom+cut),(w,top-cut),
            (w-cut,top),(-w+cut,top),(-w,top-cut),(-w,bottom+cut))
        rings.append([(x-u,y+a,z) if cross else (x+a,y+u,z) for u,z in yz])
    def dye(i):
        if i>=8*(len(rings)-1):
            return colors[-1]
        return value(colors[i%8],.98+.08*sin(.72*(i//8)+.2*x))
    solid(rings,dye,slot)


def _arm(x,y,z,r,w,h,tint,cross=False):
    # The undercut takes four steps towards each swept end.
    rise=((-1,.68),(-.92,.41),(-.79,.18),(-.64,.05),(-.44,0),
          (.44,0),(.64,.05),(.79,.18),(.92,.41),(1,.68))
    _member([(t*r,z+h*u,z+h) for t,u in rise],w,
            (ink,ochre,tint,elm,shadow,elm,tint,mist,red),cross,x,y)


def _line(path,depth,side,tint):
    # Raised tapering paint stroke. In the drawing plane, the second
    # coordinate goes up. Depth points either towards the well or along X.
    rings=[]
    for j,(x,z,w) in enumerate(path):
        a,b=path[max(j-1,0)],path[min(j+1,len(path)-1)]
        dx,dz=b[0]-a[0],b[1]-a[1]
        k=w/(dx*dx+dz*dz)**.5
        row=[]
        for u,v in ((-1,-.7),(.83,-.7),(.88,.57),(.04,1),(-.9,.57)):
            p,h=x-u*k*dz,z+u*k*dx
            d=depth+v*.96
            if side:
                row.append((side*d,side*p,h))
            else:
                row.append((p,-d,h))
        rings.append(row)
    solid(rings,tint,PAINT)


def _brackets():
    # Crossing first arms, a second shelf, then the small bearings. The
    # perimeter lintel sits at 526 and the tie-beam moulding starts at 570.
    _dou(0,0,436,86,90,29,red)
    _arm(0,-18,462,95,38,34,lapis,True)
    _arm(0,0,465,92,31,29,jade)
    for x in (-66,0,66):
        _dou(x,0,492,43,44,17,red)
    _dou(0,-87,494,44,45,16,red)
    _arm(0,0,506,146,28,22,jade)
    _arm(0,-66,506,109,36,32,lapis,True)
    _arm(0,-87,509,93,29,27,jade)
    for x in (-66,66):
        _arm(x,-39,506,81,24,28,lapis,True)
        _dou(x,-87,533,32,34,18,red)
    for y in (-87,-146):
        _dou(0,y,536,37,38,15,red)
    _arm(0,-87,549,112,26,24,jade)
    _arm(0,-146,550,64,24,23,lapis)
    # Two interrupted cloud curls on the cheeks of the last two arms.
    for s in (-1,1):
        for y,z,k in ((101.2,522,.92),(99.75,561,1.),(158,562,.58)):
            _line([(s*x*k,z+h*k,r*k) for x,h,r in
                   ((6,3,.24),(22,-1,1.11),(31,-4,1.6),(43,-6,1.78),(57,-4,1.56),
                    (64,0,1.25),(70,2,1.2),(74,1,1.18),(73,-1.8,1),(69,-2,.26))],
                  y,0,ochre)
            _line([(s*x*k,z+h*k,r*k) for x,h,r in
                   ((25,0,.64),(35,3,1.26),(40,2,1.76),(42,-.4,.98),(40,-2,.18))],
                  y,0,mist)


def _roof():
    # A curved knee below the projecting capitals. The end is housed in
    # the underside of the tie and its lower tenon runs into the shaft.
    _member([(-280,561,584),(-264,539,578),(-233,513,559),(-190,482,521),
             (-151,458,489),(-105,423,453),(-80,401,438),(-59,376,426),
             (-48,356,421),(-35,350,400),(-22,350,394)],30,
            (wine,elm,red,clay,elm,worn,red,ochre,elm),True)
    for s in (-1,1):
        _line([(s*y,z,r) for y,z,r in
               ((-45,363,.39),(-52,383,1.35),(-66,401,1.68),(-95,427,1.75),
                (-148,467,2.1),(-191,495,2.1),(-235,527,1.76),(-260,553,.34))],
              14.94,s,ochre)
        _line([(s*y,z,r) for y,z,r in
               ((-54,390,.3),(-66,409,1.62),(-65,416,2.53),(-58,417,2),
                (-55,412,1.5),(-59,408,.37))],14.92,s,jade)
    # Preserve the original beam span. Recess the soffit and finish the
    # sawn face with stepped arrises, a centre boss and worn painted bands.
    _member([(-771,593,619),(-767,589,623),(-750,587,623),(-727,579,623),
             (-575,579,623),(-426,579,623),(-275,579,623),(-45,579,623),
             (211,579,623),(229,587,620)],48,
            (elm,worn,elm,worn,shadow,worn,elm,worn,elm),True,slot=WOOD)
    _member([(-768,590,594),(-740,575,585),(-712,570,581),
             (-259,570,581),(209,570,581),(227,582,589)],36,
            (jade,ochre,lapis,ink,ink,ink,lapis,ochre,elm),True)
    for y,w in ((-758,9),(-743,4),(-545,8),(-303,9),(-126,6)):
        z=587 if y < -700 else 578
        _member([(y-w*.5,z,624),(y+w*.5,z,624)],49.8,
                (ink,ochre,jade,ochre,ink,ochre,jade,ochre,red),True)
    for s in (-1,1):
        _line([(s*y,z,r) for y,z,r in
               ((-724,603,.46),(-701,602,1.8),(-684,595,2),(-660,593,2.3),
                (-641,598,2.1),(-632,610,2.03),(-621,613,1.6),(-615,606,1.6),
                (-620,601,1.3),(-625,603,.28))],23.96,s,jade)
        _line([(s*y,z,r) for y,z,r in
               ((-726,610,.19),(-705,608,1.1),(-677,601,1.48),(-659,601,1.6),
                (-650,606,1.48),(-652,611,1.18),(-660,610,.19))],23.94,s,ochre)
    for x in (-13,0,13):
        r=9 if not x else 5.6
        rings=[[(x+r*k*cos(tau*j/8),-d,606+r*k*sin(tau*j/8)) for j in range(8)]
               for d,k in ((770,1),(772,1),(773,.74),(774,.38))]
        solid(rings,lambda i:(ink,brass,ochre,brass)[i//8],METAL)


def build():
    joint('LingguangBent',(0,0,0))
    _foot()
    _post()
    _brackets()
    _roof()
