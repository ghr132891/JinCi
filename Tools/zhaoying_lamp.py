"""A twelve-panel silk light for the fictional hall, centred on the shade.

Sculpt dimensions are in centimetres. The top pin meets the beam at z=105.
Twist the whole assembly about its vertical axis for the adjacent bays.
"""
from math import atan2, cos, pi, sin, tau

from pilgrim_shapes import colour, joint, loom, solid, tube, value


# Height, radius at the middle of a silk panel, colour seen through the lining.
_SHAPE = (
    (-26.0, 10.8, '7D2720'), (-23., 15.0, '9E3021'),
    (-18.0, 19.7, 'AE3724'), (-12., 22.9, 'C94F27'),
    (-6.0, 24.5, 'DA5E2B'), (0., 24.9, 'E26631'),
    (6.0, 24.5, 'DD612D'), (12., 22.9, 'C44A26'),
    (18.0, 19.7, 'A93921'), (23., 15.0, '9E3021'),
    (26.0, 10.8, '7D2720'))
_RIBS = 12
_WOOD, _GILT, _THREAD = 'Lacquer', 'Bronze', 'Silk'
_oxblood, _plum, _earth, _honey, _gilt, _green, _wine, _scarlet = map(
    colour, '592620 381F1C 955932 BF8542 DEAC58 35615C 7B1F20 BF3522'.split())


def _point(a, r, z):
    return (r*cos(a), r*sin(a), z)


def _turned(profile, dye, channel, n=12):
    loom([(z, r, r) for z, r in profile], dye, channel, n)


def _shade():
    """Pinch the silk at the split bamboo ribs, darkening their shadows."""
    n = _RIBS*4
    rings = []
    tones = {}
    for z, r, paint in _SHAPE:
        tones[z] = colour(paint)
        rings.append([_point(tau*i/n, r*(1.-.048*cos(pi*i*.25)**8), z) for i in range(n)])

    def backlit(x, y, z):
        a = atan2(y, x)
        crease = (.5+.5*cos(_RIBS*a))**2
        flame = 1.+.042*cos(a*3.-.029*z)+.031*sin(a*5.+.074*z)
        return value(tones[z], (.99-.46*crease)*flame)

    solid(rings, lambda i: backlit, 'Paper')
    for i in range(_RIBS):
        a = tau*i/_RIBS
        spine = [_point(a, r*.952+.165, z) for z, r, _ in _SHAPE]
        tube(spine, .42, _oxblood, _WOOD, 3)


def _collars():
    # Flared lacquer rims. The two raised gold edges catch the window light.
    for side in (-1, 1):
        def rim(rows, tone, channel, n=16):
            _turned(sorted((z*side,r) for z,r in rows), tone, channel, n)
        rim([(24.5,13.3),(25.4,15.),(26.3,14.7),(27.4,11.7),
             (29.,10.9),(30.7,9.4)], _oxblood, _WOOD)
        rim([(25.,14.55),(25.5,15.3),(25.93,15.)], _honey, _GILT)
        rim([(28.36,11.4),(28.96,11.82),(29.41,10.7)], _gilt, _GILT)
        # Applied drop-shaped brass leaves run between alternate ribs.
        for i in range(_RIBS):
            a = tau*(i+.5)/_RIBS
            tip = 18. if i%2 else 20.5
            def leaf(z, radius, width):
                return [_point(a+t*width, radius+dr, z*side)
                        for dr, t in ((-.66,-1),(.5,-1),(.5,1),(-.66,1))]
            rings = [leaf(tip, 19.7-(tip-18.)*.94, .011),
                     leaf(22.7,15.38,.121),leaf(25.2,12.21,.059)]
            solid(rings[::side], _honey if i%2 else _earth, _GILT)


def _hanger():
    # The negative spaces in the crown stay open all the way through.
    for i in range(8):
        a = tau*(i+.5)/8
        tube([_point(a,r,z) for r,z in ((8.8,30.),(8.,33.9),(4.2,36.))],
             [1.35,.81,1.17], _earth, _GILT, 4)
    _turned([(34.3,5.8),(35.1,8.6),(35.8,7.8),(37.2,4.7),
             (38.4,3.5),(38.8,2.8)], _plum, _WOOD)
    _turned([(35.17,8.58),(35.57,8.57),(35.9,7.77)], _honey, _GILT)
    _turned([(38.,2.),(39.5,3.5),(41.6,2.9),(42.5,1.7)], _honey, _GILT, 10)
    _turned([(41.,.95),(105.,.95)], _plum, _THREAD, 8)
    for z in (43.5,101.):
        _turned([(z-1.3,1.15),(z-.5,1.6),(z+1.3,1.41)], _earth, _GILT, 9)


def _fringe():
    _turned([(-35.,2.),(-33.5,5.),(-32.1,7.3),(-31.,8.5),(-30.,9.)], _plum, _WOOD)
    _turned([(-35.3,2.8),(-34.1,5.2),(-33.4,5.6)], _gilt, _GILT, 12)
    _turned([(-46.,.91),(-34.,.91)], _wine, _THREAD, 7)
    _turned([(-44.,1.2),(-42.,3.45),(-39.,3.45),(-37.2,1.3)], _green, _WOOD, 9)
    for z in (-44.2,-36.85):
        _turned([(z-.82,1.44),(z,2.24),(z+.82,1.44)], _honey, _GILT, 9)
    # The tassel separates into uneven locks under a narrow binding.
    _turned([(-53.,3.2),(-50.,4.05),(-48.,4.55),(-45.1,1.7)], _scarlet, _THREAD, 12)
    _turned([(-53.,3.7),(-51.,4.2),(-50.,4.25)], _gilt, _GILT, 12)
    for i in range(9):
        a = tau*i/9
        length = 80.3+2.57*sin(3*a+.49)+1.16*cos(a+.3)
        tube([_point(a+.14,2.35,-51.9), _point(a,2.6,-61.),
              _point(a-.09,3.2,-73.7), _point(a-.13,4.6+.59*cos(4.*a),-length)],
             [1.22,1.46,1.56,1.69], _wine if i%3==1 else _scarlet, _THREAD, 4)


def build():
    joint('ZhaoyingLamp',(0,0,0))
    _shade()
    _collars()
    _hanger()
    _fringe()
