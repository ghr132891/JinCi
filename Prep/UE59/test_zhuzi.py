"""Check the actual cast profile for folded joins, escaped points and stretched UVs."""
import math
from pathlib import Path
import re
import unittest


def unit(x, y):
    n = math.hypot(x, y)
    return x/n, y/n


def projected(points, width):
    segments = [unit(b[0]-a[0], b[1]-a[1]) for a, b in zip(points, points[1:]+points[:1])]
    out = []
    for i, (x, y) in enumerate(points):
        a, b = segments[i-1], segments[i]
        dx, dy = unit(a[0]+b[0], a[1]+b[1])
        run = width / max(.63, dx*a[0]+dy*a[1])
        out.append((x+dy*run, y-dx*run))
    return out


class CastTest(unittest.TestCase):
    def test_sections(self):
        source = (Path(__file__).resolve().parents[2]/"Source/JinCi/TempleWalk.cpp").read_text()
        outlines = source.split("Outlines[]={", 1)[1].split("};", 1)[0]
        profiles = source.split("FProfile Rings[]=", 1)[1].split(";", 1)[0]
        rings = [tuple(map(float, row.split(","))) for row in re.findall(r"\{([\d.,]+)\}", profiles)]
        self.assertEqual(len(rings), 4)
        self.assertLess(rings[0][1], 16.5)
        self.assertGreater(rings[1][1], 16.5)
        self.assertLess(rings[-1][1], 19.6)
        for a, b in zip(rings, rings[1:]):
            self.assertAlmostEqual(math.hypot(a[0]-b[0],a[1]-b[1]), a[3]-b[3], delta=.002)
        shapes = re.split(r"\}\s*,\s*\{\s*\n", outlines.strip())
        self.assertEqual(len(shapes), 3)
        for shape in shapes:
            points = [(float(x), float(y)) for x,y in re.findall(r"\{([-\d.]+),([-\d.]+)\}", shape)]
            self.assertGreater(len(points), 10)
            for width, _, _, run in rings:
                for d in (width, run):
                    rim = projected(points, d)
                    for i, (x,y) in enumerate(rim):
                        self.assertLess(abs(x), 90.5-8)
                        self.assertLess(abs(y), 93-8)
                        u,v = points[i-1]
                        # Every projected segment must still follow the original edge.
                        self.assertGreater((x-rim[i-1][0])*(points[i][0]-u) +
                                           (y-rim[i-1][1])*(points[i][1]-v), 0)
