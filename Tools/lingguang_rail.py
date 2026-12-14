"""Suspended elm grip, +X along the rail. All measurements are cm."""
from math import tau, cos, sin, exp, hypot
from pilgrim_shapes import colour, value, joint, solid

elm, bark, honey, cut, crack, copper, edge, green, gold, flax, twist, red = map(
    colour, '865337 593922 B07948 B58759 2E1F19 956A3D C69A57 38645B '
            'D9B66E B79562 806041 8C3825'.split())


def _timber():
    # Sweep outwards over one sawn end, along the grip, then back in. Only
    # the angular spacing changes on the shaft, keeping every vertex at R12.
    n=40
    rings=[]
    paints=[]
    def end(s,k):
        row=[]
        for j in range(n):
            a=tau*j/n
            r=(.55+k*.91)*(1+.045*sin(3*a+s)+.025*sin(5*a+.43*k))
            row.append((251*s,r*cos(a)+.68*s,r*sin(a)-.6))
        rings.append(row)
    for k in range(11):
        end(-1,k)
        paints.append([crack if j==13 and k>2 or j==33 and k>6
                       else value(cut,.62 if k%2 else 1.) for j in range(n)])
    for x in (-250,-248,-226,-200,-169,-150,-125,-108,-95,-88,-80,-73,-64,
              -42,-20,0,28,51,63,70,78,86,97,114,134,150,169,200,226,248,250):
        row=[]
        tints=[]
        r=11.5 if abs(x)==250 else 12
        for j in range(n):
            a=tau*j/n
            grain=a+.045*sin(.03*x+2*a)+.02*cos(.11*x-a)
            for centre,u in ((-80,2.4),(76,4.9)):
                grain+=.24*exp(-((x-centre)/14)**2)*sin(3*(a-u))
            row.append((x,r*cos(grain),r*sin(grain)))
            light=1+.21*sin(j*4.37+x*.009)+.14*cos(j*2.1+x*.016)
            base=honey if j in (4,17,36) else bark if j in (7,14,27,31) else elm
            if abs(x)>180:
                light*=.72
            tints.append(value(base,light))
        rings.append(row)
        paints.append(tints if x!=250 else [cut]*n)
    for k in reversed(range(11)):
        end(1,k)
        paints.append([crack if j==7 and k>3 or j==25 and k>6
                       else value(cut,.62 if k%2 else 1.) for j in range(n)])
    solid(rings,lambda i:paints[i//n][i%n],'Carving')


def _binding(x):
    n=24
    levels=[(-6,11.85,bark),(-5.6,13.65,edge),(-4.6,14,green),(-3.8,13.6,copper),
            (3.8,13.6,green),(4.6,14,edge),(5.6,13.65,copper),(6,11.85,bark)]
    rings=[[(x+d,r*cos(tau*j/n),r*sin(tau*j/n)) for j in range(n)] for d,r,c in levels]
    solid(rings,lambda i:value(levels[i//n][2],.92+.15*cos(i*1.8)),'Bronze')
    for k in range(8):
        a=tau*k/8
        rings=[]
        for d,r in ((13,1.64),(14.4,1.57),(15.1,.87)):
            rings.append([(x+r*cos(tau*j/6),d*cos(a)-r*sin(tau*j/6)*sin(a),
                           d*sin(a)+r*sin(tau*j/6)*cos(a)) for j in reversed(range(6))])
        solid(rings,lambda i:(copper,edge,gold)[i//6],'Bronze')


def _sling(x):
    # A three-strand lay along the original diagonal from the grip to
    # the roof socket. Keep both end centres fixed even on the rotated copy.
    length=hypot(166,397)
    c,s=397/length,166/length
    def point(d,u,v):
        return (x+u,-s*d+c*v,c*d+s*v)
    rings=[]
    for k in range(85):
        row=[]
        for j in range(12):
            a=tau*(j/12+k/9)
            r=(2.85,3.52,3.84,3.52)[j%4]
            row.append(point(length*k/84,r*cos(a),r*sin(a)))
        rings.append(row)
    solid(rings,lambda i:(twist,flax,honey,twist)[i%4],'Carving')
    # Three touching turns, trapped under a doubled red whipping.
    rings=[]
    for k in range(61):
        a=tau*k/20
        row=[]
        for j in range(7):
            b=tau*j/7
            r=14.74+3.2*cos(b)
            row.append(point(r*cos(a),(k-30)*.306+3.2*sin(b),r*sin(a)))
        rings.append(row)
    solid(rings,lambda i:value(flax,.65+.34*cos(i%7*1.8+i//7*.88)),'Carving')
    for d in (21,27):
        rings=[]
        for h,r in ((-3,3.1),(-2,4.85),(1.9,4.85),(3,3.1)):
            rings.append([point(d+h,r*cos(tau*j/12),r*sin(tau*j/12)) for j in range(12)])
        solid(rings,lambda i:(bark,red,honey,bark)[i//12],'Lacquer')


def build():
    joint('LingguangRail',(0,0,0))
    _timber()
    for sign in (-1,1):
        _binding(sign*185)
        _binding(sign*239)
        _sling(sign*213)
