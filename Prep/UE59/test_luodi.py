"""Keep the road material graph and the packaged UE shader in sync."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class RoadFlight(unittest.TestCase):
    def test_fan_table(self):
        package=(ROOT/'Content/Tingwa/M_LuodiFan.uasset').read_bytes()
        for name,field in (('luodi','motion'),('tingqiu','colour')):
            graph=ast.parse((ROOT/f'Tools/{name}_import.py').read_text())
            code=next(ast.literal_eval(node.value) for node in graph.body
                      if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
                      and node.targets[0].id==field)
            self.assertIn(code.encode(),package)
        self.assertIn(b'LeafFlight',package)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Tingwa")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Tingwa/M_LuodiFan.M_LuodiFan',(ROOT/'Source/JinCi/Tingqiu.cpp').read_text())
