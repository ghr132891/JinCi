"""Regression for court layout markers and west-bank planting constraints."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from check_playtest import inspect_xiyin, inspect_wanting, inspect_chengjie, inspect_beiyin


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

    def test_north_landing(self):
        court = ('JC_XIYIN plants=10 tris=44796 east=-3544.41 invalid=0\n'
                 'JC_WANTING joints=9 tris=11388 west=-3027.72 east=-2888.20 invalid=0\n'
                 'JC_CHENGJIE steps=8 walls=2 tris=18944 east=-3416.00 invalid=0 collision=0\n'
                 'JC_CHENGJIE_FOOT beds=12 tris=6792 east=-3495.46 invalid=0\n')
        beds = 'JC_BEIYIN beds=6 tris=10956 margin=142.00 low=42.23 invalid=0\n'
        self.assertEqual(inspect_beiyin('prior', court), 189084)
        self.assertEqual(inspect_beiyin('north', court+beds), 200040)
        for bad in (beds+beds, beds.replace('10956', '0'), beds.replace('142.', '35.'),
                    beds.replace('42.', '-7.'), beds.replace('invalid=0', 'invalid=1'),
                    '-JinCiOldBeiyin\n'+beds):
            with self.assertRaises(ValueError):
                inspect_beiyin('invalid', court+bad)
        with self.assertRaises(ValueError):
            inspect_beiyin('early', beds, court=False)

    def test_terrace_clearance(self):
        base = ('JC_XIYIN plants=10 tris=44796 east=-3544.41 invalid=0\n'
                'JC_WANTING joints=9 tris=11388 west=-3027.72 east=-2888.20 invalid=0\n')
        wall = 'JC_CHENGJIE steps=8 walls=2 tris=18944 east=-3416.00 invalid=0 collision=0\n'
        foot = 'JC_CHENGJIE_FOOT beds=12 tris=6792 east=-3495.46 invalid=0\n'
        self.assertEqual(inspect_chengjie('old', base), 182292)
        self.assertEqual(inspect_chengjie('walk', wall, court=False), 126108)
        for early in (wall+foot, base+wall, wall+wall, wall.replace('collision=0', 'collision=1')):
            with self.assertRaises(ValueError):
                inspect_chengjie('walk', early, court=False)
        self.assertEqual(inspect_chengjie('terrace', base+wall+foot), 189084)
        stone = wall.replace('18944', '32874') + 'JC_QITAI runs=5 courses=5 blocks=199\n'
        self.assertEqual(inspect_chengjie('returns', base+stone+foot), 189084)
        north = 'JC_BEIYIN beds=6 tris=10956 margin=142.00 low=42.23 invalid=0\n'
        fern = 'JC_JIEJUE beds=7 fronds=35 tris=8638 invalid=0\n'
        self.assertEqual(inspect_beiyin('fern', base+stone+foot+north+fern), 208678)
        rim = 'JC_SHUIAN seams=6 tris=11700 west=-3040.14 east=-2911.34 submerged=28 invalid=0\n'
        shore = base+stone+foot+north+fern+rim
        self.assertEqual(inspect_beiyin('shore',shore),220378)
        moss = 'JC_TAIXI beds=16 tris=4752 invalid=0\n'
        self.assertEqual(inspect_beiyin('south',shore+moss),225130)
        leaves = 'JC_JIYE sites=12 fans=24 tips=72 tris=3504 gap=69.57 height=1.843 invalid=0\n'
        self.assertEqual(inspect_beiyin('leaves',shore+moss+leaves),228634)
        for fault in (leaves*2, leaves.replace('invalid=0','invalid=1'), leaves.replace('3504','3503'),
                      leaves.replace('69.57','2.4'), leaves.replace('1.843','18.43'),
                      leaves.replace('tips=72','tips=71'), leaves+'-JinCiOldJiye'):
            with self.assertRaises(ValueError):
                inspect_beiyin('leaves',shore+moss+fault)
        with self.assertRaises(ValueError):
            inspect_beiyin('leaves',shore+leaves)
        for fault in (moss*2, moss.replace('invalid=0','invalid=1'), moss.replace('4752','2700'),
                      moss.replace('16','15'), moss+'-JinCiOldTaixi'):
            with self.assertRaises(ValueError):
                inspect_beiyin('south',shore+fault)
        with self.assertRaises(ValueError):
            inspect_beiyin('shore',base+stone+foot+rim)
        for broken in (rim*2, rim.replace('28','0'), rim.replace('3040','3130'), rim.replace('2911','2960'),
                       rim.replace('11700','0'), rim+'-JinCiOldShuian',rim.replace('invalid=0','invalid=2')):
            with self.assertRaises(ValueError):
                inspect_beiyin('shore',base+stone+foot+north+fern+broken)
        for bad in (fern, north+fern*2, north+fern.replace('8638', '3000'),
                    north+fern.replace('invalid=0', 'invalid=1'), north+fern+'-JinCiOldJiejue'):
            with self.assertRaises(ValueError):
                inspect_beiyin('fern', base+stone+foot+bad)
        for bad in (stone.replace('199', '198'), stone.replace('32874', '18944'),
                    stone.replace('invalid=0', 'invalid=1'), stone+'-JinCiOldQitai'):
            with self.assertRaises(ValueError):
                inspect_chengjie('invalid', base+bad+foot)
        for bad in (wall, foot, wall+foot+foot, wall+wall+foot, wall.replace('collision=0', 'collision=1')+foot,
                    wall+foot.replace('-3495', '-3381'), wall+foot.replace('invalid=0', 'invalid=2'),
                    wall+foot.replace('beds=12', 'beds=10'), '-JinCiOldChengjie\n'+wall+foot):
            with self.assertRaises(ValueError):
                inspect_chengjie('invalid', base+bad)

    def test_clearance_and_generation(self):
        mark = 'JC_XIYIN plants=10 tris=44796 east=-3550.00 invalid=0'
        self.assertEqual(inspect_xiyin('west', mark), 126108+44796)
        for bad in (mark.replace('plants=10', 'plants=9'), mark.replace('44796', '0'),
                    mark.replace('invalid=0', 'invalid=1'), mark.replace('-3550', '-3498'),
                    mark + '\n' + mark, '-JinCiOldDiaojie\n' + mark, '-JinCiOldXiyin\n' + mark):
            with self.assertRaises(ValueError):
                inspect_xiyin('west', bad)
