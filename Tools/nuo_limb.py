"""Twin fluted staves and peened joint covers for the hanging puppet.

The ends register on the same pair of axes as the first puppet (0 and
100 cm). The modest waist exposes an open mortise from either side.
"""
from math import cos, sin, tau
from pilgrim_shapes import joint, colour, value, tube, loom, ell, solid
from muling_limb import streak

wood, iron, salt, shell, bright, axle, patina, shadow, dark = map(colour,
    '987959 463326 D7B98A B59055 E5C08A 79523A 497E70 241D1D 654735'.split())
M, W = 'Bronze','Carving'


def hinge(z,d):
    # A worn cap sits proud of a recessed sea-green washer. Four short
    # raised studs on its face catch grazing light as the arm rotates.
    scale = 1. if d==1 else .86
    ell((0,0,z),tuple(scale*v for v in (9.4,11.7,11.7)),streak(iron,12),W,12,6)
    profile=[(3.8,10.6,axle),(6.7,11.8,patina),(8.6,11.5,shell),
             (9.76,10.4,bright),(10.12,9.76,axle),(10.5,8.1,patina),
             (10.24,7.04,shadow),(10.17,5.5,shell),(11.25,5.,shell),
             (12.95,3.14,bright),(13.06,1.79,iron)]
    n=14
    def tint(i):
        j=min(i//n,len(profile)-1)
        c=profile[j][2]
        if j in (2,4,7) and (i*3+j*d)%17<=2: c=patina
        return value(c,.97+.14*sin(i*1.44))
    for s in (-1,1):
        rings=[[(s*scale*x,scale*r*cos(j*tau/n),z+s*scale*r*sin(j*tau/n))
                for j in range(n)] for x,r,_ in profile]
        solid(rings,tint,M)
        for j in range(4):
            a=tau*(j+.5)/4
            tube([(s*x*scale,7.3*scale*cos(a),z+scale*7.3*sin(a)) for x in (9.9,11.1)],
                 [1.02,.67],shell,M,5)
    # A dark wooden neck exposed between the binding and the pin.
    def lathe(rows,c,m):
        loom(sorted((z+h*d,r,r) for h,r in rows),c,m,12)
    lathe([(6,7.8),(10,9.5),(12,9.8),(21,8.8)],streak(dark,12),W)
    lathe([(10.8,9.8),(11.8,11.27),(12.9,11.23),(13.8,10.75),
           (16.7,10.28),(17.4,10.72),(18.2,10.38),(18.76,9.13)],
          lambda i:[axle,bright,axle,patina,axle,shell,bright,iron][min(7,i//12)],M)
    lathe([(19,9.72),(20.6,9.61)],axle,M)


def link():
    joint('NuoLink',(0,0,0))
    hinge(0,1)
    hinge(100,-1)
    # Paired carved strips form a tapered eye. Dark channels border
    # the exposed fibre and a curl of leaf at each end of the groove.
    profile=[(16.,3.67,5.88,5.21),(21,4.71,6.58,4.98),(27,5.23,6.96,4.7),
             (35,7.12,6.33,4.02),(45,7.34,5.36,3.25),(55,6.94,5.15,3.24),
             (65,6.11,5.46,3.62),(74,5.2,6.08,4.19),(80,4.48,6.42,4.5),(84,3.95,5.83,4.75)]
    for side in (-1,1):
        ns=14
        def tint(i):
            angle=i%ns
            c=[wood,dark,salt,wood,wood,dark,iron,wood,dark,salt,wood,wood,dark,iron][angle]
            return value(c,.94+.16*cos(1.4*i)+.08*sin(i//ns))
        loom([(z,rx,ry,0,side*y) for z,y,rx,ry in profile],tint,W,ns)
        for s in (-1,1):
            tube([(s*rx*.963,side*(y+.21*sin(.2*z)),z) for z,y,rx,ry in profile],
                 [.23,1.5,1.34,.88,.43,.63,1.,1.21,.99,.33],streak(salt,6),W,6)
            tube([(s*rx*.82,side*(y-.52*ry),z) for z,y,rx,ry in profile],
                 [.21,.77,.89,.54,.38,.36,.45,.86,.61,.21],shell,M,5)
            for a in (-1,1):
                tube([(s*x,side*y,50+a*q) for x,y,q in
                      [(5.86,4.7,29),(6.9,5.08,26),(6.72,6.74,24),(5.53,8.2,25),(5.69,8.44,27)]],
                     [.88,1.16,.88,.58,.16],axle,M,5)
    for z in (26,74):
        tube([(0,-6,z),(0,6,z)],1.82,axle,M,8)
    # A fine tension cord inside the open centre. No central opaque hub.
    tube([(0,0,26),(0,.56,52),(0,0,74)],.64,iron,W,5)
    for z,c in [(42,patina),(46,shell),(57,shell)]:
        ell((0,.41,z),(1.65,1.65,2.12),c,M,7,4)
