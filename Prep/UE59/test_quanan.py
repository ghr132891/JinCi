"""South table must follow the cup component through each approach rebuild."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from check_playtest import inspect_chixi, inspect_quanan


class SpringTable(unittest.TestCase):
    cups = 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater_Guanquan\n'
    seat = 'JC_QUANAN trays=2 tris=21312 invalid=0 collision=0\n'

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
