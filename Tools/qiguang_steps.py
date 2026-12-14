"""Stone treads beside the lotus, in centimetres. Rise towards local +Y.

Both courses have the same footprint along X. The plain stone nose, joint
bevels, inset bronze guide and dark drip edge are part of the same shell.
The contact height stays at zero. Gameplay uses the existing slab boxes.
"""
from math import sin, cos
from pilgrim_shapes import colour, joint, solid, value


COPPER = colour('BB843B')


def _ashlar(left, right, depth, height, stone, seed):
    # Walk counterclockwise through YZ, from the bottom of the back face.
    # The last value shades the face extending towards the next point.
    # None marks the narrow metal band. A groove hides its two edges.
    profile = [
        (depth, -height-.30, .38),
        (depth, -.19, .59),
        (depth-.82, 0, .97),
        (10.18, 0, .46),
        (9.95, -.11, None),
        (8.15, -.11, .48),
        (7.92, 0, 1.04),
        (1.27, -.06, 1.17),
        (.02, -.48, 1.09),
        (-.79, -1.51, .91),
        (-.79, -3.62, .71),
        (-.34, -4.16, .43),
        (.78, -4.55, .58),
        (1.02, -5.57, .77),
        (.88, 3.14-height, .90),
        (.13, 2.35-height, .66),
        (.13, .82-height, .47),
        (-.67, -height-.30, .33),
    ]
    if height > 20:
        # A double rebate distinguishes the landing above the four low
        # treads. It sits below the overhang and continues around the bay.
        profile[14:14] = [(1.02, -6.91, .48), (1.64, -7.64, .40),
                          (1.64, -8.66, 1.07), (1.01, -9.30, .77)]
    width = right-left
    n = len(profile)
    rings = []
    for along in (0, .81, width*(.29+.07*sin(seed)), width*(.61+.08*cos(seed)), width-.77, width):
        x = left+along
        end = along in (0, width)
        wear = (.5+.5*sin(.163*x+seed))**2
        bevel = (.38+.37*wear) if end else 0.
        section = []
        for y, z, _ in profile:
            # Chip away a little more stone at isolated spots on the outer
            # roll, tapering back to a straight line before the metal strip.
            lip = max(0., 1.-abs(z+1.7)/3.2) if y < 2 else 0.
            dy = lip*(wear*.44 + .37*bevel)
            if y < 2 and z > -height:
                dy += bevel*.64
            dz = -bevel*max(0., 1.+z/5.) - lip*wear*.35
            # Let the heel catch the toe of the next tread even at a
            # chipped end joint. Their faces cross below walking height.
            if y > depth-1:
                dz *= .26
            section.append((x, y+dy, z+dz))
        rings.append(section)

    def paint(face):
        if face >= n*(len(rings)-1):
            return value(stone, .37)
        edge = profile[face % n][2]
        if edge is None:
            return COPPER

        def pigment(x, y, z):
            fade = .97+.053*sin(.14*x+seed+.27*y)+.043*cos(.29*x-.53*z)
            # Weathered mortar joints are darker than the worn face.
            if min(x-left,right-x) < .01:
                fade *= .43
            return value(stone, edge*fade)
        return pigment

    solid(rings, paint, 'Skin')


def build():
    joint('QiguangStep', (0, 0, 0))
    _ashlar(-155, -46, 55, 14, colour('A5A39C'), .37)
    _ashlar(-46, 44, 55, 14, colour('96958E'), 1.73)
    _ashlar(44, 155, 55, 14, colour('9C9D98'), 5.84)

    joint('QiguangLanding', (0, 0, 0))
    _ashlar(-155, -78, 30, 24, colour('9F9E98'), 2.14)
    _ashlar(-78, 29, 30, 24, colour('ABA9A1'), .97)
    _ashlar(29, 155, 30, 24, colour('A3A49D'), 4.63)
