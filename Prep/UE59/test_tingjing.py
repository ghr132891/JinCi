"""Each playable walk needs one pair of pond edges with clear paving."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
from check_playtest import inspect_tingjing

ZONE='JC_GARDEN_ZONE zone=walk batches=40 triangles=2403312 ready=1\n'
LOG=ZONE+''.join(f'JC_TINGJING bank={side} sites=8 tris=6320 wet=328 '
                 'inside=692.0 outside=812.6 high=88.6 invalid=0\n' for side in (-1,1))


class TingjingTests(unittest.TestCase):
    def test_paired_banks(self):
        self.assertEqual(inspect_tingjing('walk',LOG*2,active=True),12640)
        for bad in [ZONE, LOG+ZONE, LOG.replace('bank=-1','bank=1'), LOG.replace('sites=8','sites=7'),
                    LOG.replace('invalid=0','invalid=1'), LOG.replace('tris=6320','tris=6300')]:
            with self.assertRaises(ValueError):
                inspect_tingjing('walk',bad,active=True)

    def test_clearance(self):
        for source,bad in [('wet=328','wet=0'),('692.0','683.0'),('692.0','711.0'),
                           ('812.6','920.0'),('88.6','140.0')]:
            with self.assertRaises(ValueError):
                inspect_tingjing('walk',LOG.replace(source,bad,1))

    def test_control_and_archive(self):
        control='-JinCiOldTingjing\n'+ZONE.replace('2403312','2390672')
        self.assertEqual(inspect_tingjing('control',control,active=False),0)
        self.assertEqual(inspect_tingjing('archive',ZONE),0)
        for bad in [control+LOG,control+'M_TingjingWater',ZONE]:
            with self.assertRaises(ValueError):
                inspect_tingjing('control',bad,active=False)
