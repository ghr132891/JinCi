"""Regression for court layout markers and west-bank planting constraints."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from check_playtest import inspect_xiyin, inspect_wanting


class Xiyin(unittest.TestCase):
    def test_preserve_historic_court(self):
        self.assertEqual(inspect_xiyin('old', '-JinCiOldXiyin'), 126108)

    def test_west_coping(self):
        under = 'JC_XIYIN plants=10 tris=44796 east=-3544.41 invalid=0\n'
        shore = 'JC_WANTING joints=9 tris=11388 west=-3027.72 east=-2888.20 invalid=0'
        self.assertEqual(inspect_wanting('old', under), 170904)
        self.assertEqual(inspect_wanting('new', under+shore), 182292)
        for bad in (shore, under+shore+shore, under+shore.replace('11388', '0'),
                    under+shore.replace('joints=9', 'joints=0'), under+shore.replace('invalid=0', 'invalid=1'),
                    under+shore.replace('-3027', '-3220'), under+shore.replace('-2888', '-2869'),
                    '-JinCiOldWanting\n'+under+shore):
            with self.assertRaises(ValueError):
                inspect_wanting('invalid', bad)

    def test_clearance_and_generation(self):
        mark = 'JC_XIYIN plants=10 tris=44796 east=-3550.00 invalid=0'
        self.assertEqual(inspect_xiyin('west', mark), 126108+44796)
        for bad in (mark.replace('plants=10', 'plants=9'), mark.replace('44796', '0'),
                    mark.replace('invalid=0', 'invalid=1'), mark.replace('-3550', '-3498'),
                    mark + '\n' + mark, '-JinCiOldDiaojie\n' + mark, '-JinCiOldXiyin\n' + mark):
            with self.assertRaises(ValueError):
                inspect_xiyin('west', bad)
