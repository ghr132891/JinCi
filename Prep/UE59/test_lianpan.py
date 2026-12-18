"""South pad placement and stored UE material regression checks."""
from itertools import combinations
import math
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
import lianpan_water as water


class Lianpan(unittest.TestCase):
    header=(ROOT/'Source/JinCi/SouthPads.h').read_text()

    def test_spacing(self):
        pads,rafts,turn=water.layout(self.header)
        for pool in range(3):
            hand=1 if pool==1 else -1
            discs=[]
            for offset,world_y,rotation in rafts:
                theta=math.radians(pool*turn+rotation)
                sn,cs=math.sin(theta),math.cos(theta)
                for x,y,r,spin,age in pads:
                    centre=(hand*offset+cs*x-sn*y,world_y+sn*x+cs*y)
                    # Entire leaf (even its longest possible lobe) stays over the pool.
                    extent=1.054*r
                    self.assertLess(abs(centre[0])+extent,730-21.5)
                    self.assertLess(abs(centre[1]+6940)+extent,920-21.5)
                    self.assertAlmostEqual(cs*(centre[0]-hand*offset)+sn*(centre[1]-world_y),x)
                    self.assertAlmostEqual(cs*(centre[1]-world_y)-sn*(centre[0]-hand*offset),y)
                    discs.append((centre,extent))
            self.assertEqual(len(discs),14)
            for (a,r),(b,s) in combinations(discs,2):
                self.assertGreater(math.dist(a,b)-r-s,1.)

    def test_saved_contact(self):
        folder=ROOT/'Content/Pujing'
        previous=(folder/'M_PuqingWater.uasset').read_bytes()
        current=(folder/'M_LianpanWater.uasset').read_bytes()
        self.assertEqual(previous.count(water.ORIGINAL.encode()),1)
        self.assertNotIn(water.ORIGINAL.encode(),current)
        self.assertEqual(current.count(water.contact(self.header).encode()),1)
        self.assertIn(b'/Game/Pujing/T_PujingBank',current)
        self.assertEqual(current.count(b'Texture2DSampleLevel(Bank,BankSampler'),4)

    def test_overlap_is_rejected(self):
        first,second=self.header.split('SouthPads[]={')[1].splitlines()[1:3]
        with self.assertRaises(AssertionError):
            water.layout(self.header.replace(second,first))
