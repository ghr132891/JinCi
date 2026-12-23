"""Validate the stage planting clearance and regression gates without UE."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
from taiyin_check import beds

ZONE='JC_GARDEN_ZONE zone=walk batches=40 triangles=2387504 ready=1\n'
LOG=ZONE+''.join(f'JC_TAIYIN_BED side={side} inside=721.4 lamp=169.1 span=932.4 height=145.3\n'
                 for side in (-1,1))


class TaiyinTest(unittest.TestCase):
    def test_two_banks(self):
        beds(ZONE,False)
        beds(LOG,True)
        for text,new in ((LOG,False),(ZONE,True),(LOG.replace('side=-1','side=1'),True)):
            with self.assertRaises(ValueError):
                beds(text,new)

    def test_clearance_and_budget(self):
        for key,bad in [('721.4','694.9'),('169.1','149.9'),('932.4','999.0'),
                        ('145.3','0.0'),('40 triangles','42 triangles'),('2387504','2387505')]:
            with self.subTest(field=key),self.assertRaises(ValueError):
                beds(LOG.replace(key,bad,1),True)
