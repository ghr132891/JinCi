"""Check that the saved gauge material ships with the matching stone shader."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class GaugeStone(unittest.TestCase):
    def test_material(self):
        graph=ast.parse((ROOT/'Tools/huimo_import.py').read_text())
        source,=[ast.literal_eval(node.value) for node in graph.body if isinstance(node,ast.Assign)
                 and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='source']
        package=(ROOT/'Content/Quming/M_HuimoGauge.uasset').read_bytes()
        self.assertIn(source.encode(),package)
        for parameter in (b'Clean',b'Rise',b'Limestone_C',b'Limestone_N'):
            self.assertIn(parameter,package)

    def test_cooked_location(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Quming")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Quming/M_HuimoGauge.M_HuimoGauge',
                      (ROOT/'Source/JinCi/TempleWalk.cpp').read_text())
