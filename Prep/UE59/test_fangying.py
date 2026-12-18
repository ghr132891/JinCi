"""Check fallback, shadow ownership and frame-tail reporting."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools'))
from fangying_check import check_cast,summary,walk_cost

VISIBLE='''JC_CAIFANG x=-29300 beams=4 flowers=212 faces=2626 invalid=0 material=M_Scroll collision=0 shadow=1
JC_CAIFANG x=-18800 beams=5 flowers=319 faces=3710 invalid=0 material=M_Scroll collision=0 shadow=1
JC_TEMPLE_WALK pieces=4303 supports=136 ready=1
JC_GARDEN_ZONE zone=walk batches=40 triangles=1986130 ready=1
'''
PROXIES='''JC_FANGYING x=-29300 cores=4 faces=192 hidden=1 cast=1 collision=0
JC_FANGYING x=-18800 cores=5 faces=240 hidden=1 cast=1 collision=0
'''
FAST=PROXIES+VISIBLE.replace('shadow=1','shadow=0')


class FriezeShadows(unittest.TestCase):
    def test_single_owner(self):
        check_cast(VISIBLE,False)
        check_cast(FAST,True)
        for variant in (PROXIES+VISIBLE,PROXIES+FAST,VISIBLE.replace('shadow=1','shadow=0')):
            for flag in (False,True):
                with self.subTest(flag=flag),self.assertRaises(ValueError):
                    check_cast(variant,flag)

    def test_shadow_contract(self):
        for key in ('cast=1','hidden=1','collision=0','faces=240','cores=4',
                    'flowers=212','M_Scroll','pieces=4303','supports=136','invalid=0'):
            with self.subTest(key=key),self.assertRaises(ValueError):
                check_cast(FAST.replace(key,'?'),True)

    def test_garden_timing(self):
        log=('JC_GARDEN_COST zone=walk generate_ms=0.245 copy_ms=3.071 '
             'register_ms=97.492 other_ms=3.485\nJC_LINTING_WALK jobs=10 ready_at_entry=9\n')
        self.assertEqual(walk_cost(log,104.292),'ready=9/10 register=97.492 share=93.5%')
        for sample,total in ((log,100),(log,0),(log+log,104.293),
                             (log.replace('entry=9','entry=11'),104.293)):
            with self.subTest(sample=sample,total=total),self.assertRaises(ValueError):
                walk_cost(sample,total)

    def test_nearest_rank_and_slow_frames(self):
        values=[20]*18+[50,130]
        self.assertIn('p95=50.000 peak=130.000 over50=1',summary(values[::-1]))
