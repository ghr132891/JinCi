"""Audit the isolated metal material without loading UE or touching saves."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class GuilianAsset(unittest.TestCase):
    def test_relief_uses_separate_bronze(self):
        graph=ast.parse((ROOT/'Tools/guilian_import.py').read_text())
        source,=[ast.literal_eval(n.value) for n in graph.body if isinstance(n,ast.Assign)
                 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='source']
        bronze=(ROOT/'Content/Yurun/M_GuilianBronze.uasset').read_bytes()
        old=(ROOT/'Content/Yuzhao/M_YuZhaoBronze.uasset').read_bytes()
        for k in (b'ReturnSeal',source.encode()):
            self.assertIn(k,bronze)
            self.assertNotIn(k,old)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Yurun")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Yurun/M_GuilianBronze.M_GuilianBronze',
                      (ROOT/'Source/JinCi/Fengsui.cpp').read_text())
