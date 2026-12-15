"""Numerical check of the two-sample reflected horizon against crest segments.

Run directly for the angular errors or with the UE59 unittest suite.
"""
import math
import struct
import unittest

# Pool centres and full widths from TempleWalk::Build. Coordinates are in cm.
POOLS = [(-22600, 1020*s, 2780, 610) for s in (-1, 1)]
POOLS += [(-12650, 1110*s, 4410, 845) for s in (-1, 1)]
POOLS += [(-12650, 3970, 3610, 1570), (-12650, -4000, 3810, 1460)]
POOLS += [(-12650+1570*j, -6940, 1460, 1840) for j in (-1, 0, 1)]
LEVEL = 3603.2
COLUMNS = 1280


def smooth(a, b, value):
    t = min(1., max(0., (value-a)/(b-a)))
    return t*t*(3.-2.*t)


def half(x):
    return struct.unpack("<e", struct.pack("<e", x))[0]


def geometry(layer):
    # Reference crest positions at J=Rows in DistantRange.cpp.
    from math import sin, cos
    radius = 41600. + layer*23100.
    phase = 7.21*layer
    mesh, texels = [], []
    for i in range(COLUMNS+1):
        a = 5.52*(i/COLUMNS-.5)
        west = smooth(-.66, .97, cos(a))
        fade = smooth(-.92, -.34, cos(a))
        b = a*(.79+.161*layer)+.17*layer+.035*sin(a*8.1+phase)
        broad = .031*sin(b*5.+phase)+.018*sin(b*13.4-.8*phase)
        spine = (.012*sin(27.*b-phase)+.006*cos(63.*b+phase)
                 +.003*cos(127.*b)+.0017*sin(i*2.41+phase))
        slope = .051+.034*layer+(.069+.01*layer)*west+broad*.81+spine*.78
        r = radius*(1.+.034*cos(9.*b)+.022*sin(21.*b+phase))
        z = -2650.+fade*(6160.+r*slope)
        mesh.append((r*cos(a), r*sin(a), z))
        texels.append((half(r/radius)*radius, half(z/radius)*radius))
    return radius, mesh, texels


def sample(table, azimuth):
    col = COLUMNS*min(1., max(0., .5+azimuth/5.52))
    i = min(COLUMNS-1, int(col))
    t = col-i
    a, b = table[i], table[i+1]
    return a[0]*(1.-t)+b[0]*t, a[1]*(1.-t)+b[1]*t


def horizon_errors():
    errors = []
    for layer in range(3):
        radius, mesh, table = geometry(layer)
        for i in range(0, COLUMNS, 4):
            # Project a real point inside a mesh edge, not a texel centre.
            x, y, z = [(a+b)*.5 for a, b in zip(mesh[i], mesh[i+1])]
            if z <= LEVEL:
                continue
            for cx, cy, w, h in POOLS:
                for fx, fy in ((0,0),(-1,1),(1,1),(1,-1),(-1,-1)):
                    px = cx + 11700 + fx*(w*.5-22)
                    py = cy + fy*(h*.5-22)
                    dx, dy = x-px, y-py
                    length = math.hypot(dx, dy)
                    direction = math.atan2(dy, dx)
                    lateral = (dx*py-dy*px)/length
                    along = (dx*px+dy*py)/length
                    first, _ = sample(table, direction+math.asin(lateral/radius))
                    r, summit = sample(table, direction+math.asin(lateral/first))
                    run = math.sqrt(r*r-lateral*lateral)-along
                    actual = math.atan2(summit-LEVEL, run)
                    expected = math.atan2(z-LEVEL, length)
                    errors.append(abs(math.degrees(actual-expected)))
    return sorted(errors)


class HorizonTest(unittest.TestCase):
    def test_oblique_rays(self):
        errors = horizon_errors()
        self.assertGreater(len(errors), 25000)
        self.assertLess(errors[int(.95*len(errors))], .02)
        self.assertLess(errors[-1], .15)

    def test_open_east(self):
        for layer in range(3):
            _, _, table = geometry(layer)
            for azimuth in (-math.pi, math.pi):
                self.assertLess(sample(table, azimuth)[1], LEVEL)


if __name__ == "__main__":
    errors = horizon_errors()
    print(f"JC_YUNBO_RAYS n={len(errors)} p95_deg={errors[int(.95*len(errors))]:.5f} max_deg={errors[-1]:.5f}")
    unittest.main()
