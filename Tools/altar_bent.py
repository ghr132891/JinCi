"""Interior bracket set for the fictional tide chamber.

The projecting pair of sloping arms echoes the lower eaves at Jinci.
Proportions and cloud scrolls are an adaptation to the chamber's tie beams.
Centimetres, local X along the wall, +Y into the hall. Seat at post head.
"""
from math import sin, cos, pi
from pilgrim_shapes import colour, value, solid, tube, joint

WOOD, PAINT, GILT = 'Lacquer', 'Skin', 'Bronze'
claret, earth, walnut, endgrain, soot, pine, lake, blue, willow, ochre, metal = map(
    colour, '793B2A 91452E 55382B 73422B 382720 396259 406963 314F53 709380 AC8350 B78D51'.split())


def _dye(tone, salt=0):
    # Dry pigment catches along the ridges and sinks into the end grain.
    def brush(x,y,z):
        p=.224*x+.197*y+.326*z+salt
        chip=max(0.,.44*sin(p)+.39*cos(.173*x-.242*y+salt)+.26*cos(.16*z+.17*p))
        return value(tone,.96+.12*sin(.58*p)-.29*chip)
    return brush


def _block(x,y,z,w,d,h,large=False):
    # Short neck, splayed foot, rebate below the upper lip. The post block
    # uses the same profile as the smaller bearing blocks above the arms.
    steps=((0,.71,walnut),(.11,.71,claret),(.47,.94,earth),
           (.55,1,ochre),(.62,1,soot),(.68,.98,claret),(.935,.98,earth),(1,.94,walnut))
    corners=((-1,-.88),(-.88,-1),(.88,-1),(1,-.88),(1,.88),(.88,1),(-.88,1),(-1,.88))
    rings=[[(x+.5*w*s*a,y+.5*d*s*b,z+h*t) for a,b in corners] for t,s,_ in steps]
    def shade(i):
        if i>=56:return walnut
        row,edge=divmod(i,8)
        c=steps[row][2]
        return _dye(value(c,1.13 if edge%2==0 else 1),x+z)
    solid(rings,shade,WOOD)
    if large:
        # A worn, shallow lozenge on the face of the main block.
        for k in (-1,1):
            tube([(k*x0,y+.492*d,z+h*t) for x0,t in
                  ((0,.75),(8,.81),(15,.77),(21,.84),(26,.8))],
                 [.91,1.24,.76,1.08,.42],ochre,PAINT,5)


def _section(w,h):
    # Circumferential ring of a chamfered octagonal timber.
    return ((-.86*w,0),(.86*w,0),(w,.11*h),(w,.9*h),
            (.86*w,h),(-.86*w,h),(-w,.9*h),(-w,.11*h))


def _gong(x,y,z,r,width,height,tone,along=False):
    # Cut the underside back in several strokes but leave the bearing face
    # level. Short grain is visible at the two bevelled tips.
    def point(u,v,t):
        return (x-v,y+u,z+t) if along else (x+u,y+v,z+t)
    stations=((0,0),(.36,.006),(.59,.07),(.76,.19),(.88,.36),(.979,.62),(1,.69))
    half=width*.5
    rings=[]
    for s,f in [(-u,v) for u,v in stations[:0:-1]]+list(stations):
        bot=height*f
        cap=height*(.94 if abs(s)==1 else 1)
        w=half*(.91 if abs(s)==1 else 1)
        rings.append([point(r*s,a,bot+t) for a,t in _section(w,cap-bot)])
    colors=(blue,ochre,tone,pine,walnut,lake,tone,ochre)
    def pigment(i):
        if i>=8*(len(rings)-1):return endgrain
        return _dye(colors[i%8],x*.13+y*.21+z*.044)
    solid(rings,pigment,PAINT)
    if along:
        # Flakes of the old green edging remain on the visible lower arris.
        for side in (-1,1):
            tube([point(r*u,.54*half*side,height*t-.04) for u,t in
                  ((-.58,.067),(-.36,.006),(0,0),(.36,.006),(.59,.07),(.76,.19),(.87,.346))],
                 [.18,.61,.56,.67,.54,.43,.11],willow,PAINT,5)
        return
    # Shallow cloud hook in paired halves on the cheek facing the nave.
    for sign in (-1,1):
        # A gilt sprig on the underside catches the side window light.
        for k in (-1,1):
            tube([point(r*sign*u,k*half*v,height*t-.1) for u,v,t in
                  ((.26,0,.004),(.39,.14,.014),(.54,.47,.055),(.68,.56,.135),
                   (.78,.42,.22),(.86,.26,.33),(.913,.09,.45))],
                 [.31,.54,1.09,.94,.75,.59,.18],ochre,PAINT,5)
        def path(stations):
            return [point(r*u*sign,half+.05,height*t) for u,t in stations]
        tube(path([(.14,.42),(.29,.365),(.49,.357),(.65,.44),(.73,.56),(.72,.683),
                   (.664,.742),(.613,.705),(.597,.602),(.632,.553)]),
             [.25,.76,1.16,1.07,.64,.58,.72,.7,.58,.2],willow,PAINT,5)
        tube(path([(.41,.37),(.49,.49),(.53,.614),(.499,.715),(.407,.748),(.329,.67),
                   (.226,.555)]),[.33,.73,1.06,1.34,1.47,.94,.18],ochre,PAINT,5)
        tube(path([(.56,.25),(.71,.307),(.83,.476),(.913,.64)]),
             [.33,.52,.61,.21],metal,GILT,5)


def _ang(start,end,high,low,width,height,flip=False):
    # Continuous sloped cheek and oblique end cut. A separate band with
    # two worn arrises marks the working end of the timber.
    def base(t):return high+(low-high)*t
    rings=[]
    for t,w,h,nose in [(0,.89,.89,0),(.014,1,1,0),(.77,1,1,0),(.83,.99,1,0),
                       (.86,1.04,1.04,0),(.88,1,1,0),(.926,1,.97,0),
                       (.968,.88,.88,.213),(1,.66,.62,.52)]:
        rings.append([(-u,start+(end-start)*t-v*nose,base(t)+v)
                      for u,v in _section(width*.5*w,height*h)])
    def shade(i):
        if i>=64:return endgrain
        j,k=divmod(i,8)
        if j==3:return ochre
        if j==4:return soot
        if j==7:return earth
        return _dye((pine if flip else blue,ochre,claret,lake,walnut,pine,earth,ochre)[k],low)
    solid(rings,shade,WOOD)
    for sign in (-1,1):
        tube([(width*.5*sign,start+t*(end-start),base(t)+height*.39)
              for t in (.17,.3,.46,.63,.77,.823)],
             [.18,.87,.95,.86,.78,.14],ochre,PAINT,5)


def _finial():
    # A split swallow tail on the central bearing and two folded leaves.
    rows=[]
    for y,w,h,rise in ((142,15,24,0),(180,15,24,0),(195,15,23,1),
                       (203,14,22,2),(209,12,21,3),(217,11,17,7),(224,8,13,11),(228,6,7,17)):
        rows.append([(-u,y,143+rise+v) for u,v in _section(w,h)])
    solid(rows,lambda i:_dye((earth,ochre,blue,lake,walnut,pine,blue,ochre)[i%8]),PAINT)
    for s in (-1,1):
        tube([(s*x,y,z) for x,y,z in ((11,173,144),(11,187,141),(9,201,141),
              (6,213,147),(4,222,154),(3,227,161))],
             [.56,2.2,2.91,2.44,1.68,.51],metal,GILT,6)


def build():
    joint('AltarBent',(0,0,0))
    _block(0,0,-16,82,80,42,True)
    _gong(0,0,20,83,34,28,lake)
    _ang(-42,110,64,30,28,26)
    for x in (-58,58):
        _block(x,0,46,39,38,23)
        _gong(x,29,66,73,24,24,pine,True)
    _block(0,68,53,39,42,20)
    _gong(0,68,70,103,31,27,blue)
    _gong(0,0,68,122,30,26,pine)
    for x in (-80,80):
        _block(x,68,95,38,36,20)
        _block(x,0,92,36,35,23)
        _gong(x,63,113,107,26,26,lake,True)
    _ang(-45,187,130,74,29,27,True)
    _block(0,141,104,42,43,20)
    _gong(0,141,122,127,30,26,lake)
    for x in (-101,0,101):
        _block(x,141,146,39,36,19)
        _gong(x,138,163,78,26,25,blue,True)
    _gong(0,185,174,137,32,26,pine)
    _finial()
