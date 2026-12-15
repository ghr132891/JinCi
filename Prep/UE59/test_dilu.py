"""Geometry and time constraints for the game water material (no UE needed)."""
from math import hypot, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools'))
import dilu


class Dilu(unittest.TestCase):
    def test_rims_and_open_water(self):
        events = dilu.impacts()
        self.assertEqual(len(events),len(dilu.DRIFTS))
        for (cx,cy,*_), (x,y,u,v,z) in zip(dilu.DRIFTS,events):
            self.assertLess(hypot(cx-x,cy-y),120.)
            self.assertAlmostEqual(hypot(x-u,y-v),1.8)
            self.assertTrue(.03 < sqrt(2*z/980) < .09)
            self.assertLess(max(abs(x),abs(y))+dilu.RADIUS,2956.)
            self.assertGreater(min(abs(x),abs(y))-dilu.RADIUS,700.)

    def test_no_wave_crosses_partition(self):
        # The radial packet always finishes before its outer edge can
        # meet another pixel partition, even for the two closest clusters.
        self.assertGreater(dilu.RADIUS,1.76*31+6)
        def visit(ids):
            if len(ids) == 1:
                return
            axis, cut, left, right = dilu.split(ids)
            self.assertEqual(sorted(ids),sorted(left+right))
            for group,sign in ((left,-1),(right,1)):
                for i in group:
                    self.assertGreater(sign*(dilu.impacts()[i][axis]-cut),dilu.RADIUS)
                visit(group)
        visit(range(len(dilu.impacts())))

    def test_matching_clocks(self):
        bead, waves = dilu.release(), dilu.packet()
        self.assertEqual(len(dilu.TIMES),len(dilu.impacts()))
        for (x,y,*_), (period,first) in zip(dilu.impacts(),dilu.TIMES):
            self.assertGreater(period,1.76+1.09)
            key = f'drop=float4({x:.4f},{y:.4f},{period:.3f},{first:.3f});'
            for code in (bead,waves):
                self.assertEqual(code.count(key),1)
                self.assertIn('frac((Sec-drop.w)/drop.z)*drop.z',code)
