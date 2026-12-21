"""Verify the exact UE foliage graph and cook path without opening a player slot."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class ListeningFans(unittest.TestCase):
    def test_fan_material(self):
        graph=ast.parse((ROOT/'Tools/tingqiu_import.py').read_text())
        source={node.targets[0].id:ast.literal_eval(node.value) for node in graph.body
                if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)}
        package=(ROOT/'Content/Tingwa/M_TingqiuFan.uasset').read_bytes()
        for label in ('motion','colour'):
            self.assertIn(source[label].encode(),package)
        for index in range(6):
            self.assertIn(f'Step{index}'.encode(),package)

    def test_cooked_location(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Tingwa")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Tingwa/M_TingqiuFan.M_TingqiuFan',
                      (ROOT/'Source/JinCi/Tingqiu.cpp').read_text())
