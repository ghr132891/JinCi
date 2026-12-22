from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_shuguang


class AvenueShadows(unittest.TestCase):
    def test_light_and_quality(self):
        hd = ('JC_SHUGUANG cascades=3 range=14600 exponent=3.18 fast=0\n'
              'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68\n')
        low = ('JC_SHUGUANG cascades=2 range=9800 exponent=1.85 fast=1\n'
               'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=9800 ao=68\n')
        inspect_shuguang('reentry', hd+low+hd)
        old = hd.replace('3.18', '2.36')
        inspect_shuguang('rollback', '-JinCiOldShuguang '+old+low, False)
        for bad in ('', old, hd.splitlines()[1], hd.replace('3.18', '3.10'),
                    low.replace('1.85', '3.18'), hd.replace('14600', '9800'),
                    hd.replace('9.05', '9.10'), hd.replace('fast=0', 'fast=1'),
                    '-JinCiOldShuguang '+hd, hd+'JC_SHUGUANG cascades=3'):
            with self.assertRaises(ValueError):
                inspect_shuguang('changed', bad)
