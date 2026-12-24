"""Check the western bank's public package, shader bindings and original fallback."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class WestRush(unittest.TestCase):
    def test_materials(self):
        old = (ROOT/'Content/Chuiman/SM_Chuiman4.uasset').read_bytes()
        new = (ROOT/'Content/Chuiman/Puxian/SM_Puxian4.uasset').read_bytes()
        self.assertIn(b'/Game/Chuiman/Puxian/SM_Puxian4', new)
        self.assertNotIn(b'SM_Puxian4', old)
        for data in (old, new):
            materials = set(re.findall(rb'/Game/[A-Za-z0-9_/]+/M_[A-Za-z0-9_]+', data))
            self.assertEqual(materials, {b'/Game/Chuiman/M_ChuimanLeaf', b'/Game/Yuzhao/M_YuZhaoWood',
                                         b'/Game/Taiting/M_TaitingStone'})

    def test_yanan(self):
        old = (ROOT/'Content/Chuiman/SM_Chuiman1.uasset').read_bytes()
        new = (ROOT/'Content/Chuiman/Yanan/SM_Yanan1.uasset').read_bytes()
        self.assertIn(b'/Game/Chuiman/Yanan/SM_Yanan1', new)
        self.assertNotIn(b'SM_Yanan1', old)
        corner = (ROOT/'Content/Chuiman/Jiaodun/SM_Jiaodun1.uasset').read_bytes()
        self.assertIn(b'/Game/Chuiman/Jiaodun/SM_Jiaodun1', corner)
        self.assertNotIn(b'SM_Jiaodun1', new)
        for data in (old, new, corner):
            materials = set(re.findall(rb'/Game/[A-Za-z0-9_/]+/M_[A-Za-z0-9_]+', data))
            self.assertEqual(materials, {b'/Game/Chuiman/M_ChuimanLeaf', b'/Game/Yuzhao/M_YuZhaoWood',
                                         b'/Game/Taiting/M_TaitingStone'})

    def test_sector(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Chuiman")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        source = (ROOT/'Source/JinCi/Court.cpp').read_text()
        self.assertIn('/Game/Chuiman/Puxian/SM_Puxian4.SM_Puxian4', source)
        self.assertIn('if (Rush && I==4)', source)
        self.assertIn('/Game/Chuiman/Jiaodun/SM_Jiaodun1.SM_Jiaodun1', source)
        self.assertIn('/Game/Chuiman/Yanan/SM_Yanan1.SM_Yanan1', source)
        self.assertIn('if (Rush && I==1 && JinCiGarden::Variant().Yanan)', source)
        self.assertTrue((ROOT/'Art/JinCi_Chuiman.blend').is_file())
