"""One continuous tapered shaft and three ring profiles. Origin at the
top of the inverted bowl. Lacquer wear follows long vertical fibres.
"""
from math import cos, sin, tau
from pilgrim_shapes import colour, joint, solid, value


def build():
    joint('QiguangPost',(0,0,0))
    red, dark, gilt, green, bronze = map(colour,'893D30 431E1B C99551 236364 926439'.split())
    profile=[(-1.,42.,dark)]
    for z in (0.,333.,362.):
        profile.extend((z+h,r,dye) for h,r,dye in (
            (0.,44.,dark),(.56,46.,bronze),(1.22,46.72,gilt),
            (2.27,46.72,bronze),(2.92,45.98,green),
            (14.93,45.98,bronze),(15.53,46.83,gilt),
            (17.87,46.83,bronze),(18.77,46.,dark),
            (19.34,43.65,dark),(20.12,42.98,red)))
        if not z:
            profile.extend(((103.,43.1,red),(228.,42.8,red),(330.,42.9,dark)))
    profile.append((403.,42.6,dark))
    n=44
    def ring(z,r):
        return [(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)]
    def tint(index):
        h,sector=divmod(index,n)
        dye=profile[h][2]
        return value(dye, .956+.038*sin(sector*.86)+.033*cos(sector*2.22))
    solid([ring(h,r) for h,r,_ in profile],tint,'Lacquer')
