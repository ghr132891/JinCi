from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_baiyi


class EastCypress(unittest.TestCase):
    def test_crown_slots(self):
        trees = 'JC_QINGBO_TREES model=SM_BaiyinCypress\nJC_BAIYIN_TREES count=20 nonblocking=20\n'
        binding = 'JC_BAIYI mask=49200 material=M_BaiyiSpray lods=3\n'
        inspect_baiyi('reload', (trees+binding)*2)
        inspect_baiyi('baseline', trees+'-JinCiOldBaiyi\nJC_BAIYI mask=0 material=None lods=3\n', active=False)
        for bad in ('', binding*2, binding.replace('49200', '49201'), binding+'-JinCiOldBaiyi',
                    binding.replace('M_BaiyiSpray', 'M_BaiyinSpray'), binding.replace('lods=3', 'lods=1')):
            with self.assertRaises(ValueError):
                inspect_baiyi('bad', trees+bad)
