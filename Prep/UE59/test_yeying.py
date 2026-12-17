"""Validate the bank impostor coordinates and primary water selection."""
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Tools"))
import check_playtest as qa
import yeying_rays


class BankTest(unittest.TestCase):
    def test_order_and_split(self):
        header=(ROOT/"Source/JinCi/NorthBank.h").read_text()
        code=yeying_rays.shader(header)
        positions=re.findall(r"{(-?\d+), (-?\d+), \d+, \d+, -?1}",header)
        self.assertEqual(len(positions),8)
        for row,(x,y) in enumerate(positions):
            self.assertEqual(code.count(f"float3({x}.,{y}.,{row}.)"),1)
            self.assertEqual(int(y)>0,row<4)
            if row%4:
                previous=int(positions[row-1][0])
                self.assertGreater(int(x)-previous,256)
                self.assertIn(f"bankX<{(int(x)+previous)*.5}?",code)
        self.assertEqual(code.count("Texture2DSampleLevel(Bank,"),4)
        with self.assertRaises(AssertionError):
            yeying_rays.shader(header.replace(positions[0][0],"missing"))

    def test_water(self):
        log="JC_TEMPLE_WALK pieces=4419\nJC_XINGYING pond=1 material=M_YeyingWater\n"
        qa.inspect_xingying("bank",log,yeying=True)
        for bad in (log.replace('Yeying','Suibo'),log.replace("pond=1","pond=2"),log+log.splitlines()[1]):
            with self.assertRaises(ValueError):
                qa.inspect_xingying("bank",bad,yeying=True)
        for name in ("M_YeyingWater","T_YeyingBank"):
            self.assertTrue((ROOT/"Content/Xingying"/(name+".uasset")).is_file())
