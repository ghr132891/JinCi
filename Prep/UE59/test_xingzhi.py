"""Check continuity metrics and the permitted first-channel geometry changes."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from xingzhi_check import check_beds, gap_length


class GinkgoTests(unittest.TestCase):
    def test_gaps(self):
        self.assertEqual(gap_length([True]*18), 18)
        self.assertEqual(gap_length([False]*18), 0)
        self.assertEqual(gap_length([True]*2 + [False]*4 + [True]*3), 3)

    def test_scope_and_clearance(self):
        def row(count, key, height='4037.970', indices='83616'):
            bounds = f'centre=X=-28496.702 Y=-1566.214 Z={height} radius=2710.1202 collision=0'
            return str(count), indices, key, bounds
        before = [row(26826, 'old')]*40
        after = before.copy()
        after[1] = row(26826, 'leaves')
        after[3] = row(25962, 'bark', '4037.989')
        check_beds(before, after)
        for index, item in ((3, row(25962, 'bark', '4038.500')),
                            (3, row(25962, 'bark', indices='83619')),
                            (3, row(25963, 'bark')), (1, before[1]),
                            (0, row(26826, 'changed'))):
            bad = after.copy()
            bad[index] = item
            with self.assertRaises(ValueError):
                check_beds(before, bad)
