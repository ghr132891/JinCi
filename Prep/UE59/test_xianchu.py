"""Keep the front sockets separate from the two existing ground-cover batches."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
from check_playtest import inspect_xianchu, inspect_xianhuan

ZONE='JC_GARDEN_ZONE zone=walk batches=40 triangles=2419932 ready=1\n'
BUILD='JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
BASE='JC_XIANCHU bases=4 faces=10944 radius=63.41 invalid=0 stone=M_XiliBank collision=0\n'
FERNS=''.join(f'JC_XIANCHU_FERN side={s} tufts=3 faces=8310 extent=6665.3 high=37.7 wall=2.05 invalid=0\n'
              for s in (-1,1))
LOG=ZONE+BUILD+BASE+FERNS


class XianchuTests(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(inspect_xianchu('gate',LOG*2,active=True),16620)
        for bad in (ZONE, ZONE+BASE, ZONE+FERNS, LOG+ZONE, LOG.replace('bases=4','bases=3'),
                    LOG.replace('side=-1','side=1'),LOG.replace('8310','83100'),LOG.replace('10944','10943')):
            with self.assertRaises(ValueError):
                inspect_xianchu('gate',bad,active=True)

    def test_hardware(self):
        stamp=('JC_XIANHUAN plates=2 studs=64 diamonds=14 bronze=18688 timber=600 invalid=0 '
               'materials=M_TongxiuBronze,M_TongxiuLacquer collision=0\n')
        inspect_xianhuan('new',(stamp+BUILD)*2,active=True)
        inspect_xianhuan('control','-JinCiOldXianhuan '+BUILD,active=False)
        for broken in (BUILD,stamp,stamp+BUILD*2,stamp+stamp+BUILD,
                       stamp.replace('64','63')+BUILD,stamp.replace('invalid=0','invalid=1')+BUILD,
                       stamp.replace('collision=0','collision=1')+BUILD,
                       stamp.replace('18688','13568')+BUILD,stamp.replace('Lacquer','Stone')+BUILD):
            with self.assertRaises(ValueError):
                inspect_xianhuan('new',broken,active=True)

    def test_repeated_entry(self):
        reloaded=LOG+(BUILD+BASE)*10
        self.assertEqual(inspect_xianchu('return',reloaded,active=True),16620)
        for bad in (reloaded+BUILD, reloaded+BASE, reloaded+FERNS):
            with self.assertRaises(ValueError):
                inspect_xianchu('return',bad,active=True)

    def test_clearance(self):
        for old,new in [('63.41','64.1'),('collision=0','collision=1'),('2.05','-5.45'),
                        ('2.05','0.56'),('6665.3','6724.0'),('37.7','75.2'),('invalid=0','invalid=1')]:
            with self.assertRaises(ValueError):
                inspect_xianchu('gate',LOG.replace(old,new,1))

    def test_legacy_control(self):
        old='-JinCiOldXianchu\n'+ZONE.replace('2419932','2403312')
        self.assertEqual(inspect_xianchu('legacy',old),0)
        self.assertEqual(inspect_xianchu('control',old,active=False),0)
        for bad in (old+BASE,old+FERNS,ZONE):
            with self.assertRaises(ValueError):
                inspect_xianchu('control',bad,active=False)
