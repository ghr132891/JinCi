"""Check the packaged dependencies and exact saved south-bank shader."""
import ast
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
import lianxi_water
import pujing_rays
import puqing_water


class Pujing(unittest.TestCase):
    def test_dependencies(self):
        cook=(ROOT/'Config/DefaultGame.ini').read_text().splitlines()
        for package in ('Quanyi','Lianxi','Pujing'):
            self.assertEqual(cook.count(f'+DirectoriesToAlwaysCook=(Path="/Game/{package}")'),1)
            self.assertTrue((ROOT/f'Content/{package}/M_{package}Water.uasset').is_file())
        self.assertTrue((ROOT/'Content/Pujing/T_PujingBank.uasset').is_file())

    def test_south_material(self):
        saved=(ROOT/'Content/Pujing/M_PuqingWater.uasset').read_bytes()
        self.assertIn(b'/Game/Pujing/T_PujingBank',saved)
        self.assertIn(puqing_water.PROJECTION.strip().encode(),saved)
        self.assertEqual(saved.count(b'Texture2DSampleLevel(Bank,BankSampler'),4)
        self.assertIn(b'if(weight<1. && Plants>.01',saved)
        for key,_,count in puqing_water.SELECTORS:
            with self.subTest(selector=key):
                self.assertNotIn(key.encode(),saved)
                prior=(ROOT/'Content/Pujing/M_PujingWater.uasset').read_bytes()
                self.assertEqual(prior.count(key.encode()),count)
        self.assertIn(b'float pool=clamp(round((Box.x+14220.)/1570.),0.,2.);',saved)

    def test_material(self):
        tree=ast.parse((ROOT/'Tools/quanyi_import.py').read_text())
        fans,=[ast.literal_eval(a.value) for a in tree.body if isinstance(a,ast.Assign)
               and isinstance(a.targets[0],ast.Name) and a.targets[0].id=='rushes']
        previous=(ROOT/'Content/Lianxi/M_LianxiWater.uasset').read_bytes()
        saved=(ROOT/'Content/Pujing/M_PujingWater.uasset').read_bytes()
        self.assertEqual(previous.count(fans.strip().encode()),1)
        self.assertEqual(saved.count(pujing_rays.shader(fans).strip().encode()),1)
        self.assertIn(b'/Game/Pujing/T_PujingBank',saved)
        self.assertNotIn(b'/Game/Pujing/',previous)
        for piece in (lianxi_water.outline,lianxi_water.meniscus,lianxi_water.rim,lianxi_water.stalk):
            self.assertEqual(saved.count(piece.strip().encode()),1)
