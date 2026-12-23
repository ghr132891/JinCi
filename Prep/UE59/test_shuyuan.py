"""The two gate rims must not be counted as legacy seam grass."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
from check_playtest import inspect_shuyuan
from taiyin_check import beds

ZONE='JC_GARDEN_ZONE zone=walk batches=40 triangles=2390672 ready=1\n'
LOG=ZONE+''.join(f'JC_SHUYUAN side={side} grains=264\n'
                 f'JC_TAIYIN_BED side={side} inside=721.4 lamp=169.1 span=932.4 height=145.3\n'
                 for side in (-1,1))


class ShuyuanTests(unittest.TestCase):
    def test_budget(self):
        beds(LOG,True)
        self.assertEqual(inspect_shuyuan('test',LOG*2),3168)
        for bad in [LOG.replace('2390672','2387504'),LOG.replace('side=-1 grains','side=1 grains'),
                    LOG.replace('264','263',1),LOG.replace('264','2640')]:
            with self.assertRaises(ValueError):
                beds(bad,True)

    def test_control(self):
        old='-JinCiOldShuyuan\n'+ZONE.replace('2390672','2387504')
        self.assertEqual(inspect_shuyuan('old',old,active=False),0)
        for text in [old+LOG,old+'JC_SHUYUAN_WARM pads=M_LianyaoLeaf queued=1']:
            with self.assertRaises(ValueError):
                inspect_shuyuan('old',text,active=False)
