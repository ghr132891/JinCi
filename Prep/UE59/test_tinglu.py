from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_tinglu


class EastBank(unittest.TestCase):
    def test_both_banks(self):
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2205438 ready=1 build_ms=1.7\n'
        north = 'JC_TINGLU bank=1 tris=23337 nearest=1643.9 gap=176.8 height=128.5 invalid=0\n'
        south = 'JC_TINGLU bank=-1 tris=23337 nearest=1656.6 gap=232.6 height=133.3 invalid=0\n'
        banks = north + south
        self.assertEqual(inspect_tinglu('baseline', zone), 0)
        self.assertEqual(inspect_tinglu('reload', south+north+zone+banks+zone), 46674)
        for bad in (north, north*2, banks+south, banks.replace('23337', '23338'),
                    banks.replace('1643.9', '1599.9'), banks.replace('176.8', '97.0'),
                    banks.replace('128.5', '241.0'), banks.replace('invalid=0', 'invalid=1'),
                    banks+'-JinCiOldLianqu', banks+'-JinCiOldTinglu'):
            with self.assertRaises(ValueError):
                inspect_tinglu('invalid', zone+bad)
