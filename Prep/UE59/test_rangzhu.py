"""Gate masks must be isolated from the shared Pilgrim finishes."""
import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class GateSight(unittest.TestCase):
    def test_commander_siblings(self):
        names = {'M_Pilgrim_Bronze','M_Pilgrim_Lacquer','M_Pilgrim_Silk',
                 'M_Ritual_Carving','M_Ritual_Inlay'}
        source = ast.parse((ROOT/'Tools/rangzhu_import.py').read_text())
        mask = next(ast.literal_eval(n.value).encode() for n in source.body if isinstance(n,ast.Assign)
                    and getattr(n.targets[0],'id',None)=='mask')
        self.assertIn(b'SHADOW_DEPTH_SHADER',mask)
        self.assertIn(b't>=1.',mask)
        for name in names:
            with self.subTest(name=name):
                data=(ROOT/'Content/Rangzhu'/(name+'.uasset')).read_bytes()
                self.assertIn(mask,data)
                self.assertIn(b'SightTarget',data)
                self.assertNotIn(mask,(ROOT/'Content/Pilgrim'/(name+'.uasset')).read_bytes())
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Rangzhu")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
