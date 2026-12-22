"""Match pool shader, gameplay parameters and the tracked bridge seats."""
from pathlib import Path
import sys
import unittest
import math

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
import chihen
import nizong
import gongying
import check_playtest


class Chihen(unittest.TestCase):
    def test_asset(self):
        folder=ROOT/'Content/Gongying'
        old=(folder/'M_NizongBed.uasset').read_bytes()
        new=(folder/'M_ChihenBed.uasset').read_bytes()
        for body in (chihen.bank,chihen.glint):
            self.assertIn(body.encode(),new)
            self.assertNotIn(body.encode(),old)
        self.assertIn(nizong.contact.encode(),new)
        self.assertIn(gongying.reflection.encode(),new.replace(chihen.glint.encode(),b''))
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Gongying")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())

    def test_seats(self):
        self.assertIn('SPINE = (255, 743, 1160, 1800, 2280, 2740)',
                      (ROOT/'Tools/yuzhao_piers.py').read_text())
        self.assertAlmostEqual(84*math.cos(math.pi/8),77.606,places=3)
        self.assertIn(')-77.606',chihen.seat)
        for a,b in ((743,1160),(1160,1800),(1800,2280),(2280,2740)):
            self.assertIn('<'+str((a+b)*.5).rstrip('0')+' ?',chihen.seat)
            self.assertGreater((b-a)*.5,84+107)

    def test_binding(self):
        good='JC_CHIHEN bed=M_ChihenBed\nJC_ZEMAI bed=M_ChihenBed top=-700.0 walkable=1 bound=1\n'
        check_playtest.inspect_zemai('pool',good,arch=True,tracks=True)
        for bad in ('-JinCiOldChihen\n'+good,good.replace('bound=1','bound=0'),
                    good.replace('JC_CHIHEN bed=M_ChihenBed','JC_CHIHEN bed=None')):
            with self.assertRaises(ValueError):
                check_playtest.inspect_zemai('invalid',bad,arch=True,tracks=True)
