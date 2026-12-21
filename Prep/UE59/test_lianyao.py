"""Shared UE time and motion envelope of the unflowered south pads."""
from itertools import combinations
import math
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
import lianpan_water
import lianyao_wave as wave


class Lianyao(unittest.TestCase):
    def test_same_motion_graph(self):
        folder=ROOT/'Content/Pujing'
        leaf=(folder/'M_LianyaoLeaf.uasset').read_bytes()
        surface=(folder/'M_LianyaoWater.uasset').read_bytes()
        for asset in (leaf,surface):
            self.assertEqual(asset.count(wave.WAVE.encode()),1)
        self.assertIn(wave.LEAF.encode(),leaf)
        self.assertIn(wave.CONTACT.encode(),surface)
        self.assertIn(b'PadClock',surface)
        self.assertIn(b'/Game/Pujing/T_PujingBank',surface)
        for source in ('Content/Yeju/M_YejuLeaf.uasset','Content/Pujing/M_LianpanWater.uasset'):
            self.assertNotIn(wave.WAVE.encode(),(ROOT/source).read_bytes())

    def test_motion_clearance(self):
        pads,rafts,turn=lianpan_water.layout((ROOT/'Source/JinCi/SouthPads.h').read_text())
        # Orthogonal axes have the same length. Bound every phase, including
        # two neighbours moving fully towards one another. Offsets are in cm.
        scale=math.hypot(.39,.92)
        drift=scale*math.hypot(.54,.31)
        slope=scale*math.hypot(.011,.007)
        self.assertLess(drift,.63)
        self.assertLess(.078+.037+21.1*slope,.40)
        self.assertIn('course*(.54*cos(longPhase))+crosswind*(.31*cos(shortPhase))',wave.WAVE)
        self.assertIn('max(lift,-.92*freeboard)',wave.LEAF)
        for pool in range(3):
            hand=1 if pool==1 else -1
            discs=[]
            for offset,world_y,rotation in rafts:
                theta=math.radians(pool*turn+rotation)
                sn,cs=math.sin(theta),math.cos(theta)
                for x,y,r,_,_ in pads:
                    px=cs*x-sn*y
                    py=sn*x+cs*y
                    reach=1.054*r+drift
                    # The shader's local contact branch ends at 77 cm.
                    self.assertLess(math.hypot(px,py)+reach+5.8,77)
                    discs.append(((hand*offset+px,world_y+py),reach))
            for (a,r),(b,s) in combinations(discs,2):
                self.assertGreater(math.dist(a,b)-r-s,.74)
