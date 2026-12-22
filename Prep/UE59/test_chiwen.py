from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_chiwen


class LongPools(unittest.TestCase):
    def test_profile_binding(self):
        baseline = ('JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
                    'JC_XINGYING pond=1 material=M_YeyingWater\n'
                    'JC_QUANYI gauges=3 others=6 material=M_LianyaoWater\n'
                    'JC_QIUYING pools=9 profile=1281x3 material=M_QiuyingWater\n')
        pools = ''.join(f'JC_CHIWEN x={x} y={y*s} size={size} material=M_ChiwenWater collision=0\n'
                        for x, y, size in ((-12650,1110,'4410x845'),(-22600,1020,'2780x610'))
                        for s in (-1,1))
        ok = baseline+pools
        inspect_chiwen('control', '-JinCiOldChiwen '+baseline, False)
        inspect_chiwen('return', ok*2)
        for bad in (baseline, ok+pools, ok.replace('y=-1020', 'y=1020'), ok.replace('1110','3970'),
                    ok.replace('1281x3', '1281x2'), ok.replace('M_YeyingWater', 'M_ChiwenWater'),
                    ok.replace('collision=0', 'collision=3'), ok+'-JinCiOldChiwen'):
            with self.assertRaises(ValueError):
                inspect_chiwen('bad', ok+bad)
