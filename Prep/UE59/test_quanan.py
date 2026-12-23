"""South table must follow the cup component through each approach rebuild."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from check_playtest import inspect_chixi, inspect_quanan, inspect_tingyu, inspect_xingwan


class SpringTable(unittest.TestCase):
    cups = 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater_Guanquan\n'
    seat = 'JC_QUANAN trays=2 tris=21312 invalid=0 collision=0\n'

    def test_south_ginkgos(self):
        crown = ' bark=17226 grove=26540 sprays=6720 low=297.7 high=907.3 axes=0 invalid=0\n'
        a = 'JC_XINGWAN x=-9945 y=-4650'+crown
        b = 'JC_XINGWAN x=-8520 y=-7120'+crown
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2288974 ready=1\n'
        pair = a+b+zone
        self.assertEqual(inspect_xingwan('old',zone,active=False),0)
        self.assertEqual(inspect_xingwan('repeat',pair+b+a+zone,active=True),50708)
        for wrong in (zone,a+zone,a+a+zone,pair+'-JinCiOldXingwan',
                      pair.replace('297.7','180'),pair.replace('axes=0','axes=1'),
                      pair.replace('invalid=0','invalid=1'),pair.replace('26540','9950')):
            with self.assertRaises(ValueError):
                inspect_xingwan('bad',wrong,active=True)

    def test_arch_shallows(self):
        bed = 'JC_TINGYU sites=8 tris=5060 low=-2.00 high=102.45 front=-6014.15 invalid=0\n'
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2238266 ready=1\n'
        self.assertEqual(inspect_tingyu('old',zone,active=False),0)
        self.assertEqual(inspect_tingyu('loaded',(bed+zone)*2,active=True),5060)
        for wrong in (zone,bed,bed+bed+zone,bed+zone+'-JinCiOldTingyu',
                      (bed+zone).replace('5060','5000'),(bed+zone).replace('-2.00','4.00'),
                      (bed+zone).replace('102.45','118'),(bed+zone).replace('-6014.15','-5870'),
                      (bed+zone).replace('invalid=0','invalid=1')):
            with self.assertRaises(ValueError):
                inspect_tingyu('bad',wrong,active=True)

    def test_gauge_joints(self):
        line = 'JC_CHIXI joints=12 stems=48 tris=8460 low=11.45 invalid=0\n'
        self.assertEqual(inspect_chixi('old', '-JinCiOldChixi'), 0)
        self.assertEqual(inspect_chixi('new', line), 8460)
        for bad in (line.replace('8460', '0'), line.replace('invalid=0', 'invalid=1'),
                    line.replace('11.45', '3.2'), line+'-JinCiOldChixi'):
            with self.assertRaises(ValueError):
                inspect_chixi('bad', bad)

    def test_placement(self):
        inspect_quanan('control', '-JinCiOldQuanan\n'+self.cups, False)
        inspect_quanan('repeat', (self.seat+self.cups)*3)

    def test_incomplete_or_unsafe(self):
        for part in ('', self.seat*2, self.seat.replace('21312', '0'), self.seat.replace('invalid=0', 'invalid=1'),
                     self.seat.replace('collision=0', 'collision=2'), self.seat+'-JinCiOldQuanan\n'):
            with self.assertRaises(ValueError):
                inspect_quanan('bad', part+self.cups)
        with self.assertRaises(ValueError):
            inspect_quanan('wrong water', self.seat+self.cups.replace('_Guanquan', ''))
