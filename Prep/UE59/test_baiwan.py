from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_baiwan


class CypressBank(unittest.TestCase):
    def test_clearance_and_count(self):
        walk = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2158764 ready=1 build_ms=1.5\n'
        north = 'JC_BAIWAN bank=1 tris=22074 nearest=1515.5 gap=106.6 height=161.0 invalid=0\n'
        south = 'JC_BAIWAN bank=-1 tris=22074 nearest=1534.0 gap=109.0 height=139.8 invalid=0\n'
        pair = north + south
        self.assertEqual(inspect_baiwan('previous', walk), 0)
        self.assertEqual(inspect_baiwan('parallel', south+north+walk), 44148)
        self.assertEqual(inspect_baiwan('reload', (pair+walk)*2), 44148)
        for bad in (north, south, pair+north, north*2, pair.replace('22074', '22073'),
                    pair.replace('1515.5', '1452.0'), pair.replace('106.6', '67.5'),
                    pair.replace('161.0', '199.0'), pair.replace('invalid=0', 'invalid=1'),
                    pair+'-JinCiOldBaiwan', pair+'-JinCiOldChiwen'):
            with self.assertRaises(ValueError):
                inspect_baiwan('bank', walk+bad)
